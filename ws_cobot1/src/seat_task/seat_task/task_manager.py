"""
task_manager: runs the 11-step cell, handles the 5 buttons, publishes state.

Speed: /cell/set_speed (1-100 %, READY or PAUSED only; 0 % is refused) is
stored and applied at the next start / resume, then published as
CellState.speed_pct. Each node reads it when an Action starts.

Threads
- The rclpy executor thread serves the 5 button services, the 5 Hz state timer,
  and Action / service futures.
- One worker thread runs the cell as plain sequential code, one Action at a
  time, each starting and ending with the robot at home:
  load (motion_server, steps 1-3) -> inspect (inspection_node moves the robot
  itself, steps 4-6) -> mark (motion_server, 7-9) -> unload (motion_server,
  10-11) -> report. It stops at once when a button interrupts it.

Pause / resume / reset / emergency stop
- pause: cancel the running Action (its server lifts the hand), PAUSED.
- resume: send the paused phase's goal again (same item_id).
- reset: before pressing it a person puts the sheet back in its input slot,
  the pen and the indenter back in their holders. Reset sends the robot home
  (/motion/home), then READY. On the next start the same sheet (same slot,
  same item_id) is inspected again from step 1.
- emergency_stop: cancel every Action, ESTOP, alarm EX-13. The state is
  published at once so motion_server and inspection_node can halt in place.
- collision (12-18): while RUNNING the robot state is read 5 times a second; a
  safety stop (SAFE_STOP / SAFE_OFF, what the controller does on a collision) or
  a failed Action with the robot in one -> PAUSED like the pause button, alarm
  EX-10. Resume first clears the safety stop (set_robot_control), then goes on.
"""

import re
import threading
import time

from action_msgs.msg import GoalStatus
import rclpy
from rclpy.action import ActionClient
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rcl_interfaces.msg import SetParametersResult
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from seat_interfaces.action import Home, Inspect, Load, Unload
from seat_interfaces.action import Mark as MarkAction
from seat_interfaces.msg import Alarm, CellState, InspectionResult, Mark
from seat_interfaces.srv import SetSpeed
from seat_task.steps import (INSPECT_STAGE_STEP, LOAD_STAGE_STEP, ON_BED_STAGES,
                             STEP_NAMES, UNLOAD_STAGE_STEP)
from std_srvs.srv import Trigger
try:
    from dsr_msgs2.srv import GetRobotState, SetRobotControl
except ImportError:             # no Doosan packages: no collision watch
    GetRobotState = SetRobotControl = None

# Doosan robot_state after a collision (protective stop) -> set_robot_control to clear it
SAFETY_STOP = {3: ('SAFE_OFF', [3]), 5: ('SAFE_STOP', [2]), 9: ('SAFE_STOP2', [4, 7]),
               10: ('SAFE_OFF2', [5, 7])}
STANDBY = 1


def resume_blocked(sheet, held=None):
    """
    Why resume cannot go on from where the pause cut the sheet ('' = it can).

    held: does the RG2 hold something now (True / False / None = unknown). 12-18:
    a Load cut while carrying resumes once the RG2 is empty (the person opened it,
    put the sheet back in its slot and sent the robot home): Load starts again
    from the pick.
    """
    if sheet is None:
        return ''
    if sheet.phase == 'load' and sheet.stage in ('carry', 'place'):
        if held is False:
            return ''
        why = '로봇이 시트를 들고 있어요' if held else 'RG2가 비었는지 확인하지 못했어요'
        return (f'재개 불가: {why}. 수동 조작에서 시트를 받친 채 RG2를 열어 빼고 '
                f'투입대 {sheet.slot}번 칸에 넣은 뒤 홈 위치로 → 재개 (1단계부터 다시 집음). '
                '또는 리셋.')
    if sheet.phase == 'load' and sheet.stage in ('align', 'home'):
        return (f'재개 불가: 시트가 이미 검사대 위에 있어요. 시트를 투입대 {sheet.slot}번 칸에 '
                '돌려놓고 리셋한 뒤 시작하세요.')
    if sheet.phase == 'unload' and sheet.stage == 'place':
        return ('재개 불가: 로봇이 시트를 들고 있어요. 시트를 받친 채 RG2를 열어 빼고 '
                '등급 칸(1 합격 · 2 재작업 · 3 불합격/수작업)에 둔 뒤 리셋하세요.')
    return ''


# RG2 opened at least this wide and no grip detected = it holds nothing (open = 96 mm)
GRIP_EMPTY_MM = 50.0

# Phases after which resume sends the robot home before going on
RESUME_HOME_PHASES = ('load', 'inspect', 'unload')

R = InspectionResult


class Interrupted(Exception):
    """A button stopped the worker (pause / reset / estop)."""


class StepFailed(Exception):
    """An Action or service did not succeed."""


class CellError(Exception):
    """The whole cell must stop until a reset."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class Sheet:
    """Everything task_manager remembers about the sheet in progress."""

    def __init__(self, item_id, slot):
        self.item_id = item_id
        self.slot = slot
        self.on_bed = False
        self.t0 = time.monotonic()
        self.step_times = [-1.0] * 11
        self.final = None         # Inspect.Result
        self.grade = None
        self.marks = []
        self.note = ''
        self.sort_slot = 0
        self.detail = ''
        self.phase = 'load'
        self.stage = ''           # last Load / Unload feedback stage (for resume)


class TaskManager(Node):

    def __init__(self):
        super().__init__('task_manager')
        p = self.declare_parameter
        self.slot_count = p('slot_count', 2).value     # feeder slots taught on the robot
        self.next_item_id = p('first_item_id', 1).value
        self.load_retries = p('load_retries', 2).value
        self.unload_retries = p('unload_retries', 2).value
        self.server_wait = p('server_wait_s', 15.0).value

        cb = ReentrantCallbackGroup()
        self._lock = threading.RLock()
        self._state = CellState.READY
        self._step = 0
        self._step_start = self.get_clock().now()
        self._step_t = None
        self._interrupt = None      # None / 'pause' / 'reset' / 'estop'
        self._goals = []            # active ClientGoalHandles (not hashable)
        self._worker_idle = threading.Event()
        self._worker_idle.set()
        self._wake = threading.Event()
        self._homing = False        # reset accepted, worker is sending the robot home
        self._home_first = False    # start accepted: confirm home before the first load
        self._sheet = None
        self._slot = 1
        self._counts = {R.PASS: 0, R.REWORK: 0, R.FAIL: 0, R.MANUAL: 0}
        speed = p('speed_pct', 100).value     # start value; /cell/set_speed changes it
        self._speed_set = speed     # from /cell/set_speed, applied at start / resume
        self._speed = speed         # applied now (CellState.speed_pct)

        best_effort = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        reliable = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        self.pub_state = self.create_publisher(CellState, '/cell/state', best_effort)
        self.pub_alarm = self.create_publisher(Alarm, '/cell/alarm', reliable)
        self.pub_result = self.create_publisher(InspectionResult, '/inspection/result', reliable)
        # Same message as soon as inspect is judged (before mark / unload), for the screen.
        self.pub_judged = self.create_publisher(InspectionResult, '/inspection/judged', reliable)

        self.create_subscription(Alarm, '/motion/weight_fault', self._weight_fault,
                                 reliable, callback_group=cb)
        self.grip_status = self.create_client(
            Trigger, '/motion_server/grip_status', callback_group=cb)
        self.weight_ready = self.create_client(
            Trigger, '/motion_server/check_weight_ready', callback_group=cb
        ) if p('require_weight_check', True).value else None
        self.ac_load = ActionClient(self, Load, '/motion/load', callback_group=cb)
        self.ac_mark = ActionClient(self, MarkAction, '/motion/mark', callback_group=cb)
        self.ac_unload = ActionClient(self, Unload, '/motion/unload', callback_group=cb)
        self.ac_inspect = ActionClient(self, Inspect, '/inspection/inspect', callback_group=cb)
        self.ac_home = ActionClient(self, Home, '/motion/home', callback_group=cb)

        for name, fn in (('start', self._on_start), ('pause', self._on_pause),
                         ('resume', self._on_resume), ('reset', self._on_reset),
                         ('emergency_stop', self._on_estop)):
            self.create_service(Trigger, '/cell/' + name, fn, callback_group=cb)
        self.create_service(SetSpeed, '/cell/set_speed', self._on_set_speed, callback_group=cb)
        # 12-18: the HMI picks which feeder slots this run uses (e.g. [2]: skip 1)
        # by setting run_slots before 작업 시작. max_slots = pick offsets taught.
        self.max_slots = p('max_slots', 2).value
        self.run_slots = list(range(1, self.slot_count + 1))
        p('run_slots', self.run_slots)
        self.add_on_set_parameters_callback(self._on_params)

        self.create_timer(0.2, self._publish_state, callback_group=cb)
        # 12-18: a collision (robot safety stop) pauses the cell instead of an error
        self._robot_state = self._robot_control = None
        self._state_call = None
        if p('collision_pause', True).value and GetRobotState is not None:
            prefix = p('robot_prefix', '/dsr01/dsr_controller2/').value
            self._robot_state = self.create_client(
                GetRobotState, prefix + 'system/get_robot_state', callback_group=cb)
            self._robot_control = self.create_client(
                SetRobotControl, prefix + 'system/set_robot_control', callback_group=cb)
            self.create_timer(0.2, self._watch_robot, callback_group=cb)
        self._worker = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker.start()
        self.get_logger().info('task_manager ready (READY)')

    # ------------------------------------------------------------------ buttons

    def _weight_problem(self):
        if self.weight_ready is None:
            return ''
        try:
            if not self.weight_ready.wait_for_service(timeout_sec=.5):
                return '하중 확인 서비스 연결 필요'
            reply = self.weight_ready.call(Trigger.Request(), timeout_sec=1.)
            if not reply:
                return '하중 확인 응답 없음'
            return '' if reply.success else reply.message or '하중 확인 실패'
        except Exception as exc:
            return f'하중 확인 실패 {exc}'

    def _on_start(self, req, res):
        with self._lock:
            if self._state != CellState.READY:
                return self._answer(res, False, 'start: READY에서만')
        problem = self._weight_problem()
        if problem:
            message = f'시작 차단 · {problem}'
            self._alarm('EX-02', Alarm.WARN, message)
            return self._answer(res, False, message)
        with self._lock:
            if self._state != CellState.READY:
                return self._answer(res, False, 'start: READY에서만')
            if self._speed_set == 0:
                return self._answer(res, False, 'start: 속도 0%')
            self._speed = self._speed_set
            self._interrupt = None
            self._home_first = True
            self._set_state(CellState.RUNNING)
        self._wake.set()
        return self._answer(res, True, 'RUNNING')

    def _on_pause(self, req, res):
        with self._lock:
            if self._state != CellState.RUNNING:
                return self._answer(res, False, 'pause: RUNNING에서만')
            self._interrupt = 'pause'
            self._set_state(CellState.PAUSED)
            self._cancel_goals()
        return self._answer(res, True, 'PAUSED')

    def _on_resume(self, req, res):
        with self._lock:
            if self._state != CellState.PAUSED:
                return self._answer(res, False, 'resume: PAUSED에서만')
            if self._homing:
                return self._answer(res, False, 'resume: 리셋 중 (홈으로 가는 중)')
            if self._speed_set == 0:
                return self._answer(res, False, 'resume: 속도 0%')
        if not self._worker_idle.wait(3.0):
            return self._answer(res, False, '아직 멈추는 중, 잠시 후 다시')
        why = self._clear_safety_stop()
        if why:
            return self._answer(res, False, why)
        with self._lock:
            # A reset or emergency stop may have come in while waiting: do not
            # overwrite it (a finished reset would otherwise start a new sheet).
            if self._state != CellState.PAUSED or self._homing:
                return self._answer(res, False, 'resume: 기다리는 동안 상태가 바뀜, 재개 안 함')
            sheet = self._sheet
        held = None
        if (sheet is not None and sheet.phase == 'load'
                and sheet.stage in ('carry', 'place')):
            held = self._gripper_held()               # outside the lock: RG2 over TCP
        with self._lock:
            if self._state != CellState.PAUSED or self._homing:
                return self._answer(res, False, 'resume: 기다리는 동안 상태가 바뀜, 재개 안 함')
            why = resume_blocked(self._sheet, held)
            if why:
                return self._answer(res, False, why)
            self._speed = self._speed_set
            self._interrupt = None
            # A Load / Unload cut off mid-motion leaves motion_server 'uncertain'
            # (it refuses Load / Unload until a home), and a cut inspection leaves
            # the RG2 low and closed: home first. Not for mark: the pen is held.
            phase = self._sheet.phase if self._sheet is not None else None
            if phase in RESUME_HOME_PHASES:
                self._home_first = True
            self._set_state(CellState.RUNNING)
        self._wake.set()
        return self._answer(res, True, 'RUNNING (멈춘 단계부터)')

    def _gripper_held(self):
        """RG2 holds something now: True / False / None (motion_server grip_status)."""
        c = self.grip_status
        try:
            if c is None or not c.wait_for_service(timeout_sec=.5):
                return None
            reply = c.call(Trigger.Request(), timeout_sec=6.)
        except Exception:
            return None
        if not reply or not reply.success:
            return None
        m = re.search(r'폭 ([\d.]+) mm.*파지 감지=(True|False)', reply.message)
        if not m:
            return None
        return m.group(2) == 'True' or float(m.group(1)) < GRIP_EMPTY_MM

    def _on_reset(self, req, res):
        with self._lock:
            if self._state not in (CellState.PAUSED, CellState.ERROR, CellState.ESTOP):
                return self._answer(res, False, 'reset: PAUSED · ERROR · ESTOP에서만')
            if self._homing:
                return self._answer(res, False, '이미 홈으로 가는 중')
            self._interrupt = 'reset'
            self._cancel_goals()
        if not self._worker_idle.wait(3.0):
            return self._answer(res, False, '아직 멈추는 중, 잠시 후 다시')
        with self._lock:
            if (self._state not in (CellState.PAUSED, CellState.ERROR, CellState.ESTOP)
                    or self._homing):
                return self._answer(res, False, 'reset: 기다리는 동안 상태가 바뀜, 리셋 안 함')
            self._interrupt = None
            self._homing = True
            self._set_step(0)
        self._detail('리셋: 홈으로 가는 중')
        self._wake.set()
        return self._answer(res, True, '홈 이동 후 READY')

    def _on_estop(self, req, res):
        self._estop('비상정지: 시트는 투입대 그 칸, 펜 · 압자는 거치대에 두고 리셋')
        return self._answer(res, True, 'ESTOP')

    def _weight_fault(self, alarm):
        self._estop(alarm.message)

    def _estop(self, message):
        with self._lock:
            self._interrupt = 'estop'
            self._set_state(CellState.ESTOP)
            self._cancel_goals()
        self._alarm('EX-13', Alarm.ERROR, message)

    # ------------------------------------------------------------ collision

    def _watch_robot(self):
        """5 Hz while RUNNING: a safety stop of the robot = collision -> pause."""
        if self._state != CellState.RUNNING or self._homing or self._state_call is not None:
            return
        if not self._robot_state.service_is_ready():
            return
        self._state_call = self._robot_state.call_async(GetRobotState.Request())

        def done(f):
            self._state_call = None
            try:
                st = f.result().robot_state
            except Exception:
                return
            if st in SAFETY_STOP:
                self._collision(st)
        self._state_call.add_done_callback(done)

    def _read_robot_state(self, timeout=1.0):
        """robot_state now, or None (no service / no answer). Not for the executor thread."""
        c = self._robot_state
        if c is None or not c.wait_for_service(timeout_sec=0.3):
            return None
        f = c.call_async(GetRobotState.Request())
        end = time.monotonic() + timeout
        while not f.done():
            if time.monotonic() > end:
                return None
            time.sleep(0.02)
        try:
            return f.result().robot_state
        except Exception:
            return None

    def _collision(self, st):
        """Robot safety stop while RUNNING: PAUSED like the button (resume clears it)."""
        with self._lock:
            if self._state != CellState.RUNNING:
                return False
            self._interrupt = 'pause'
            self._set_state(CellState.PAUSED)
            self._cancel_goals()
        name = SAFETY_STOP.get(st, (str(st),))[0]
        self._alarm('EX-10', Alarm.WARN,
                    f'로봇 충돌 감지 (안전 정지 {name}) → 일시정지. 주변을 확인하고 재개하세요 '
                    '(재개하면 안전 정지를 풀고 이어서 함)')
        return True

    def _clear_safety_stop(self):
        """Before resume: clear a robot safety stop. '' = OK, else why not."""
        st = self._read_robot_state()
        if st is None or st not in SAFETY_STOP:
            return ''
        name, steps = SAFETY_STOP[st]
        c = self._robot_control
        if c is None or not c.wait_for_service(timeout_sec=0.5):
            return f'재개 불가: 로봇 안전 정지({name}) 해제 서비스 없음 (티치 펜던트에서 해제)'
        for code in steps:
            f = c.call_async(SetRobotControl.Request(robot_control=code))
            end = time.monotonic() + 2.0
            while not f.done() and time.monotonic() < end:
                time.sleep(0.02)
        end = time.monotonic() + 3.0
        while time.monotonic() < end:
            if self._read_robot_state() == STANDBY:
                self._alarm('', Alarm.INFO, f'로봇 안전 정지({name}) 해제')
                return ''
            time.sleep(0.2)
        return f'재개 불가: 로봇 안전 정지({name})가 풀리지 않음 (티치 펜던트에서 해제 후 재개)'

    def _on_set_speed(self, req, res):
        with self._lock:
            if self._state not in (CellState.READY, CellState.PAUSED):
                return self._answer(res, False, 'set_speed: READY · PAUSED에서만')
            if not 1 <= req.speed_pct <= 100:
                return self._answer(res, False, 'set_speed: 1~100%')
            self._speed_set = req.speed_pct
        return self._answer(res, True, f'{req.speed_pct}% 저장 (다음 start · resume 때 적용)')

    @staticmethod
    def _answer(res, ok, msg):
        res.success = ok
        res.message = msg
        return res

    # ----------------------------------------------------------- state output

    def _set_state(self, state):
        with self._lock:
            if state == self._state:
                return
            self._close_step_time()
            self._state = state
            if state == CellState.RUNNING:
                self._step_t = time.monotonic()
        self._publish_state()   # at once, so motion_server sees ESTOP without delay

    def _set_step(self, step):
        with self._lock:
            if step == self._step:
                return
            self._close_step_time()
            self._step = step
            self._step_start = self.get_clock().now()
            self._step_t = time.monotonic() if step else None

    def _close_step_time(self):
        """Add the time spent in the current step to the sheet's step_times."""
        if self._sheet and self._step and self._step_t is not None \
                and self._state == CellState.RUNNING:
            i = self._step - 1
            spent = time.monotonic() - self._step_t
            st = self._sheet.step_times
            st[i] = spent if st[i] < 0 else st[i] + spent
        self._step_t = time.monotonic()

    def _publish_state(self):
        with self._lock:
            m = CellState()
            m.stamp = self.get_clock().now().to_msg()
            m.step = self._step
            m.step_name = STEP_NAMES[self._step]
            m.state = self._state
            m.item_id = self._sheet.item_id if self._sheet else 0
            m.slot = self._sheet.slot if self._sheet else self._slot
            m.step_start = self._step_start.to_msg()
            m.detail = self._sheet.detail if self._sheet else ''
            m.count_pass = self._counts[R.PASS]
            m.count_rework = self._counts[R.REWORK]
            m.count_fail = self._counts[R.FAIL]
            m.count_manual = self._counts[R.MANUAL]
            m.speed_pct = self._speed
        self.pub_state.publish(m)

    def _alarm(self, code, level, message):
        a = Alarm()
        a.stamp = self.get_clock().now().to_msg()
        a.item_id = self._sheet.item_id if self._sheet else 0
        a.code = code
        a.level = level
        a.message = message
        self.pub_alarm.publish(a)
        # rclpy needs a fixed severity per call site, so one call per level
        text = f'[{code}] {message}'
        if level == Alarm.ERROR:
            self.get_logger().error(text)
        elif level == Alarm.WARN:
            self.get_logger().warn(text)
        else:
            self.get_logger().info(text)

    def _detail(self, text):
        if self._sheet:
            self._sheet.detail = text

    # ------------------------------------------------------------ waiting

    def _check(self):
        if self._interrupt:
            raise Interrupted(self._interrupt)

    def _wait(self, future, timeout=None):
        end = None if timeout is None else time.monotonic() + timeout
        while not future.done():
            self._check()
            if end is not None and time.monotonic() > end:
                raise TimeoutError
            time.sleep(0.02)
        return future.result()

    def _cancel_goals(self):
        for gh in list(self._goals):
            gh.cancel_goal_async()

    def _run_action(self, client, goal, name, feedback=None):
        """Send a goal and wait for its result; raise on anything but success."""
        if not client.wait_for_server(timeout_sec=self.server_wait):
            server = 'inspection_node' if name == 'inspect' else 'motion_server'
            raise CellError('EX-11', f'{name}: {server} 응답 없음')
        if name in ('load', 'unload'):
            problem = self._weight_problem()
            self._check()
            if problem:
                raise CellError('EX-02', f'{name} 작업 전 하중 확인 실패 · {problem}')
        self._check()
        send = client.send_goal_async(goal, feedback_callback=feedback)
        try:
            gh = self._wait(send, 30.0)
        except Interrupted:
            # the goal may still be accepted after we stop waiting: cancel it then
            send.add_done_callback(
                lambda f: f.result().cancel_goal_async() if f.result().accepted else None)
            raise
        except TimeoutError:
            raise StepFailed(f'{name}: goal 응답 없음')
        if not gh.accepted:
            raise StepFailed(f'{name}: goal 거절')
        self._goals.append(gh)
        try:
            # No time limit: motion is not tuned for speed yet. Stop with pause / E-stop.
            res = self._wait(gh.get_result_async())
        except Interrupted:
            gh.cancel_goal_async()
            raise
        finally:
            if gh in self._goals:
                self._goals.remove(gh)
        self._check()  # A simultaneous abort must not trigger a retry after ESTOP.
        if res.status != GoalStatus.STATUS_SUCCEEDED:
            st = self._read_robot_state() if self._robot_state is not None else None
            if st in SAFETY_STOP and self._collision(st):
                raise Interrupted('pause')         # collision: pause, not a retry / error
            raise StepFailed(f'{name}: status {res.status}')
        return res.result

    def _do_home(self):
        """Reset, part 2: send the robot home, then READY."""
        try:
            self._run_action(self.ac_home, Home.Goal(), 'home')
        except Interrupted:
            with self._lock:
                self._homing = False    # emergency stop during homing: stay in ESTOP
            return
        except (StepFailed, CellError) as e:
            with self._lock:
                self._homing = False
                self._set_state(CellState.ERROR)
            self._alarm(getattr(e, 'code', ''), Alarm.ERROR, f'리셋 실패, 홈 이동 안 됨: {e}')
            return
        with self._lock:
            # The person has put the sheet back in its slot: same slot and
            # item_id, from step 1 (next_item_id only moves on when done).
            self._sheet = None
            self._homing = False
            self._set_state(CellState.READY)
        self._detail('')
        self._alarm('', Alarm.INFO, '리셋 끝: 홈 도착, 그 시트를 1단계부터 다시 검사')

    # ------------------------------------------------------------ worker

    def _worker_loop(self):
        while rclpy.ok():
            self._wake.wait(0.2)
            self._wake.clear()
            if self._homing:
                self._worker_idle.clear()
                try:
                    self._do_home()
                finally:
                    self._worker_idle.set()
                continue
            if self._state != CellState.RUNNING:
                continue
            self._worker_idle.clear()
            try:
                self._run_cell()
            except Interrupted as e:
                self.get_logger().info(f'worker stopped: {e}')
            except CellError as e:
                with self._lock:
                    self._set_state(CellState.ERROR)
                    self._cancel_goals()
                self._alarm(e.code, Alarm.ERROR, str(e))
            except Exception as e:   # never let the worker die silently
                with self._lock:
                    self._set_state(CellState.ERROR)
                    self._cancel_goals()
                self._alarm('', Alarm.ERROR, f'task_manager 내부 오류: {e!r}')
            finally:
                self._worker_idle.set()

    def _on_params(self, params):
        with self._lock:
            busy = self._slot > 1 or self._sheet is not None
        for prm in params:
            if prm.name == 'run_slots':
                v = sorted(set(int(k) for k in prm.value or []))
                if not v or v[0] < 1 or v[-1] > self.max_slots:
                    return SetParametersResult(
                        successful=False, reason=f'투입대 칸은 1~{self.max_slots}번에서 1개 이상')
                if busy:
                    return SetParametersResult(successful=False,
                                               reason='작업 중에는 칸을 바꿀 수 없음')
                self.run_slots = v
                self.slot_count = v[-1]
                self.get_logger().info(f'이번 작업 투입대 칸: {v}')
            elif prm.name == 'slot_count':
                n = prm.value
                if type(n) is not int or not 1 <= n <= self.max_slots:
                    return SetParametersResult(
                        successful=False, reason=f'시트 수는 1~{self.max_slots}장')
                if busy:
                    return SetParametersResult(successful=False,
                                               reason='작업 중에는 시트 수를 바꿀 수 없음')
                self.slot_count = n
                self.run_slots = list(range(1, n + 1))
                self.get_logger().info(f'이번 작업 시트 수: {n}장')
        return SetParametersResult(successful=True)

    def _run_cell(self):
        if self._home_first:
            # Load starts only from home: /motion/home lifts and goes home if the
            # robot is elsewhere, and only confirms it if it is already there.
            self._detail('시작 전 홈 확인')
            try:
                self._run_action(self.ac_home, Home.Goal(), 'home')
            except StepFailed as e:
                raise CellError('EX-11', f'시작 전 홈 이동 실패: {e}')
            self._home_first = False
        while True:
            todo = [k for k in self.run_slots if k >= self._slot]
            if not todo:
                break
            if self._sheet is None:
                self._slot = todo[0]                  # skip the slots not picked
            self._check()
            if self._sheet is None:
                with self._lock:
                    self._sheet = Sheet(self.next_item_id, self._slot)
            self._run_sheet(self._sheet)
            with self._lock:
                if self._sheet.phase == 'done':
                    self.next_item_id += 1
                self._sheet = None
                self._slot += 1
        self._alarm('EX-01', Alarm.WARN, '투입대가 비었습니다: 보충 후 시작')
        with self._lock:
            self._slot = 1
            self._set_step(0)
            self._set_state(CellState.READY)

    def _run_sheet(self, s):
        phases = {'load': self._phase_load, 'inspect': self._phase_inspect,
                  'mark': self._phase_mark, 'unload': self._phase_unload,
                  'report': self._phase_report}
        while s.phase not in ('done', 'skipped'):
            self._check()
            phases[s.phase](s)

    # load (steps 1-3)
    def _phase_load(self, s):
        last_stage = {'v': ''}

        def fb(msg):
            stage = msg.feedback.stage
            last_stage['v'] = stage
            s.stage = stage
            if stage in LOAD_STAGE_STEP:
                self._set_step(LOAD_STAGE_STEP[stage])

        goal = Load.Goal(item_id=s.item_id, slot=s.slot)
        s.stage = ''
        self._publish_state()     # Load checks /cell/state's slot: send the new one first
        for attempt in range(self.load_retries + 1):
            self._set_step(1)
            self._detail(f'{s.slot}번 칸 집기' + (f' (재시도 {attempt})' if attempt else ''))
            try:
                r = self._run_action(self.ac_load, goal, 'load', fb)
            except StepFailed as e:
                r = None
                msg = str(e)
            if r is not None and r.code == Load.Result.OK:
                s.on_bed = True
                s.phase = 'inspect'
                return
            if r is not None and r.code == Load.Result.EMPTY:
                self._alarm('EX-01', Alarm.INFO, f'{s.slot}번 칸 비어 있음, 다음 칸')
                s.phase = 'skipped'
                return
            msg = r.message if r is not None else msg
            self._alarm('EX-02', Alarm.WARN, f'load 실패 ({attempt + 1}회): {msg}')
            if last_stage['v'] in ON_BED_STAGES:
                break   # the sheet is on the bed; picking it again would not help
        if last_stage['v'] in ON_BED_STAGES:
            s.on_bed = True
            self._to_manual(s, 'EX-04', 'load 실패 (검사대 위): 수작업 대기')
        else:
            self._alarm('EX-02', Alarm.WARN, f'{s.slot}번 칸 건너뜀')
            s.phase = 'skipped'

    # inspect (steps 4-6): inspection_node does all of it and moves the robot
    def _phase_inspect(self, s):
        def fb(msg):
            f = msg.feedback
            if f.stage in INSPECT_STAGE_STEP:
                self._set_step(INSPECT_STAGE_STEP[f.stage])
            if f.detail:
                self._detail(f.detail)

        self._set_step(4)
        self._detail('측정 시작')
        try:
            r = self._run_action(self.ac_inspect, Inspect.Goal(item_id=s.item_id), 'inspect', fb)
        except StepFailed as e:
            # The robot may be anywhere with the indenter in hand: stop the cell.
            raise CellError('EX-05', f'inspect 실패: {e}')
        if not r.ok:
            return self._to_manual(s, 'EX-05', f'측정 못 끝냄: {r.note or "이유 없음"}')
        s.final = r
        s.grade = r.grade
        s.marks = list(r.marks)
        self.pub_judged.publish(self._result_msg(s))
        s.phase = 'mark' if s.marks else 'unload'

    # mark (steps 7-9)
    def _phase_mark(self, s):
        self._set_step(7)
        self._detail(f'기호 {len(s.marks)}개 그리기')

        def fb(msg):
            self._set_step(8)

        try:
            r = self._run_action(self.ac_mark, MarkAction.Goal(item_id=s.item_id, marks=s.marks),
                                 'mark', fb)
            self._set_step(9)
            s.marks = list(r.marks)
            skipped = [m for m in s.marks if m.drawn != Mark.OK]
            if not r.ok or skipped:
                self._alarm('EX-08', Alarm.WARN, f'미표시 {len(skipped)}개 (기록만)')
        except StepFailed as e:
            for m in s.marks:
                m.drawn = Mark.SKIPPED
            self._alarm('EX-08', Alarm.WARN, f'mark 실패, 미표시로 기록: {e}')
        s.phase = 'unload'

    # unload (steps 10-11)
    def _phase_unload(self, s):
        def fb(msg):
            stage = msg.feedback.stage
            s.stage = stage
            if stage in UNLOAD_STAGE_STEP:
                self._set_step(UNLOAD_STAGE_STEP[stage])

        goal = Unload.Goal(item_id=s.item_id, grade=s.grade)
        s.stage = ''
        last = ''
        for attempt in range(self.unload_retries + 1):
            self._set_step(10)
            try:
                r = self._run_action(self.ac_unload, goal, 'unload', fb)
                if r.ok:
                    s.sort_slot = r.sort_slot
                    s.on_bed = False
                    s.phase = 'report'
                    return
                last = 'ok=false'
            except StepFailed as e:
                last = str(e)
            self._alarm('EX-02', Alarm.WARN, f'unload 실패 ({attempt + 1}회): {last}')
        raise CellError('EX-02', f'unload 실패, 시트가 검사대에 남음: {last}')

    def _to_manual(self, s, code, why):
        self._alarm(code, Alarm.WARN, why)
        s.grade = R.MANUAL
        s.note = why
        s.marks = []
        s.phase = 'unload' if s.on_bed else 'skipped'

    # report (step 11 end)
    def _phase_report(self, s):
        with self._lock:
            self._close_step_time()
            self._step_t = None   # the next sheet must not inherit this step's time
        m = self._result_msg(s)
        self.pub_result.publish(m)
        with self._lock:
            self._counts[s.grade] = self._counts.get(s.grade, 0) + 1
        self.get_logger().info(
            f'item {s.item_id}: grade {s.grade} → 칸 {s.sort_slot}, {m.cycle_time_s:.1f}s')
        s.phase = 'done'

    def _result_msg(self, s):
        """Build the sheet's InspectionResult so far (on /inspection/judged: marks PENDING)."""
        m = InspectionResult()
        m.stamp = self.get_clock().now().to_msg()
        m.item_id = s.item_id
        m.grade = s.grade
        ev = s.final
        if ev is not None:
            m.note = ev.note
            m.defect_type = ev.defect_type
            m.defect_x_mm = ev.defect_x_mm
            m.defect_y_mm = ev.defect_y_mm
            m.defect_d_mm = ev.defect_d_mm
            m.defect_depth_mm = ev.defect_depth_mm
            m.defect_side = ev.defect_side
            m.thickness_map = [float(v) for v in ev.thickness_map]
            m.stiffness_map = [float(v) for v in ev.stiffness_map]
        else:
            m.defect_type = R.NONE
            m.defect_side = R.UNKNOWN
        m.marks = s.marks
        m.step_times = [float(t) for t in s.step_times]
        m.cycle_time_s = float(time.monotonic() - s.t0)
        m.note = s.note or m.note
        return m


def main(args=None):
    rclpy.init(args=args)
    node = TaskManager()
    ex = MultiThreadedExecutor()
    ex.add_node(node)
    try:
        ex.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
