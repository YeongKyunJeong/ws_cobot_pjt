"""
task_manager: runs the 11-step cell, handles the 5 buttons, publishes state.

Threads
- The rclpy executor thread serves the 5 button services, the 5 Hz state timer,
  and Action / service futures.
- One worker thread runs the cell as plain sequential code: load -> measure
  (scan + evaluate, repeated until DONE) -> mark -> unload -> report.
  It blocks on futures and stops at once when a button interrupts it.

Pause / resume / reset / emergency stop
- pause: cancel the running Action (motion_server lifts the hand), PAUSED.
  The sheet, its step and its measurements are kept.
- resume: re-run the paused phase from its start; earlier measurements stay.
- reset: send the robot home (/motion/home), drop the sheet's measurements,
  then READY. On the next start the same
  sheet is inspected from scratch (from PRESS27 if it is on the bed, from
  load if it was not picked yet).
- emergency_stop: cancel every Action, ESTOP, alarm EX-13. The state is
  published at once so motion_server can halt in place.
"""

import threading
import time

from action_msgs.msg import GoalStatus
import rclpy
from rclpy.action import ActionClient
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from seat_interfaces.action import Home, Load, Scan, Unload
from seat_interfaces.action import Mark as MarkAction
from seat_interfaces.msg import Alarm, CellState, InspectionResult, Mark, MeasurePoint
from seat_interfaces.srv import Evaluate
from seat_task.grid import grid27
from seat_task.steps import (LOAD_STAGE_STEP, ON_BED_STAGES, scan_step,
                             STEP_NAMES, UNLOAD_STAGE_STEP)
from std_srvs.srv import Trigger

R = InspectionResult
DONE = Evaluate.Response.DONE
NEXT_KINDS = (MeasurePoint.CHECK9, MeasurePoint.DETAIL, MeasurePoint.CURVE)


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
        self.clear_measurements()
        self.phase = 'load'

    def clear_measurements(self):
        self.points = []          # every MeasurePoint of this sheet, in order
        self.pending = None       # next scan: (kind, zone, xs, ys)
        self.awaiting_eval = None  # (kind, zone) scanned but not evaluated yet
        self.rounds = 0
        self.final = None         # Evaluate.Response with next_step == DONE
        self.grade = None
        self.marks = []
        self.note = ''
        self.sort_slot = 0
        self.detail = ''

    def start_measure(self, grid):
        """Queue the PRESS27 scan."""
        xs = [p[0] for p in grid]
        ys = [p[1] for p in grid]
        self.pending = (MeasurePoint.PRESS27, 0, xs, ys)
        self.phase = 'measure'

    def restart_on_bed(self, grid):
        """Inspect again from PRESS27 (the sheet stays on the bed)."""
        self.clear_measurements()
        self.step_times = [-1.0] * 11
        self.t0 = time.monotonic()
        self.start_measure(grid)


class TaskManager(Node):

    def __init__(self):
        super().__init__('task_manager')
        p = self.declare_parameter
        self.slot_count = p('slot_count', 5).value
        self.next_item_id = p('first_item_id', 1).value
        self.load_retries = p('load_retries', 2).value
        self.unload_retries = p('unload_retries', 2).value
        self.eval_timeout = p('eval_timeout_s', 10.0).value
        self.action_timeout = p('action_timeout_s', 180.0).value
        self.server_wait = p('server_wait_s', 5.0).value
        self.max_rounds = p('max_measure_rounds', 40).value
        self.grid = grid27(p('sheet_w_mm', 300.0).value,
                           p('sheet_h_mm', 300.0).value,
                           p('grid_margin_mm', 30.0).value)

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
        self._sheet = None
        self._slot = 1
        self._counts = {R.PASS: 0, R.REWORK: 0, R.FAIL: 0, R.MANUAL: 0}

        best_effort = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        reliable = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        self.pub_state = self.create_publisher(CellState, '/cell/state', best_effort)
        self.pub_alarm = self.create_publisher(Alarm, '/cell/alarm', reliable)
        self.pub_result = self.create_publisher(InspectionResult, '/inspection/result', reliable)

        self.ac_load = ActionClient(self, Load, '/motion/load', callback_group=cb)
        self.ac_scan = ActionClient(self, Scan, '/motion/scan', callback_group=cb)
        self.ac_mark = ActionClient(self, MarkAction, '/motion/mark', callback_group=cb)
        self.ac_unload = ActionClient(self, Unload, '/motion/unload', callback_group=cb)
        self.cli_eval = self.create_client(Evaluate, '/inspection/evaluate', callback_group=cb)
        self.ac_home = ActionClient(self, Home, '/motion/home', callback_group=cb)

        for name, fn in (('start', self._on_start), ('pause', self._on_pause),
                         ('resume', self._on_resume), ('reset', self._on_reset),
                         ('emergency_stop', self._on_estop)):
            self.create_service(Trigger, '/cell/' + name, fn, callback_group=cb)

        self.create_timer(0.2, self._publish_state, callback_group=cb)
        self._worker = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker.start()
        self.get_logger().info('task_manager ready (READY)')

    # ------------------------------------------------------------------ buttons

    def _on_start(self, req, res):
        with self._lock:
            if self._state != CellState.READY:
                return self._answer(res, False, 'start: READY에서만')
            self._interrupt = None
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
        if not self._worker_idle.wait(3.0):
            return self._answer(res, False, '아직 멈추는 중, 잠시 후 다시')
        with self._lock:
            self._interrupt = None
            self._set_state(CellState.RUNNING)
        self._wake.set()
        return self._answer(res, True, 'RUNNING (멈춘 단계부터)')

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
            self._interrupt = None
            self._homing = True
            self._set_step(0)
        self._detail('리셋: 홈으로 가는 중')
        self._wake.set()
        return self._answer(res, True, '홈 이동 후 READY')

    def _on_estop(self, req, res):
        with self._lock:
            self._interrupt = 'estop'
            self._set_state(CellState.ESTOP)
            self._cancel_goals()
        self._alarm('EX-13', Alarm.ERROR, '비상정지: 확인 후 리셋')
        return self._answer(res, True, 'ESTOP')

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
            raise CellError('EX-11', f'{name}: motion_server 응답 없음')
        self._check()
        send = client.send_goal_async(goal, feedback_callback=feedback)
        try:
            gh = self._wait(send, 10.0)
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
            res = self._wait(gh.get_result_async(), self.action_timeout)
        except Interrupted:
            gh.cancel_goal_async()
            raise
        except TimeoutError:
            gh.cancel_goal_async()
            raise StepFailed(f'{name}: 시간 초과')
        finally:
            if gh in self._goals:
                self._goals.remove(gh)
        if res.status == GoalStatus.STATUS_CANCELED and self._interrupt:
            raise Interrupted(self._interrupt)
        if res.status != GoalStatus.STATUS_SUCCEEDED:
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
            sheet = self._sheet
            if sheet is not None:
                if sheet.on_bed:
                    # TODO(PM): the contract says "from step 3 (align)", but
                    # Load has no align-only goal yet, so this re-measures
                    # from PRESS27 without re-aligning.
                    sheet.restart_on_bed(self.grid)
                else:
                    self._sheet = None   # same slot, from step 1
            self._homing = False
            self._set_state(CellState.READY)
        self._detail('')
        self._alarm('', Alarm.INFO, '리셋 끝: 홈 도착, 지금 시트는 처음부터 다시 검사')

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

    def _run_cell(self):
        while self._slot <= self.slot_count:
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
        phases = {'load': self._phase_load, 'measure': self._phase_measure,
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
            if stage in LOAD_STAGE_STEP:
                self._set_step(LOAD_STAGE_STEP[stage])

        goal = Load.Goal(item_id=s.item_id, slot=s.slot)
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
                s.start_measure(self.grid)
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

    # measure (steps 4-6): scan, then evaluate, until next_step == DONE
    def _phase_measure(self, s):
        if s.awaiting_eval is None:
            kind, zone, xs, ys = s.pending
            self._set_step(scan_step(kind))
            goal = Scan.Goal(item_id=s.item_id, kind=kind, zone=zone,
                             xs=[float(x) for x in xs], ys=[float(y) for y in ys],
                             tool=MeasurePoint.FINGER, target_n=0.0)
            try:
                r = self._run_action(self.ac_scan, goal, 'scan')
            except StepFailed as e:
                return self._to_manual(s, 'EX-05', f'scan 실패: {e}')
            if not r.ok:
                return self._to_manual(s, 'EX-05', f'scan 중단: {r.message}')
            s.points.extend(r.points)
            s.awaiting_eval = (kind, zone)
            s.rounds += 1

        kind, zone = s.awaiting_eval
        ev = self._evaluate(s, kind, zone)
        s.awaiting_eval = None
        if ev.detail:
            self._detail(ev.detail)
        if ev.next_step == DONE:
            s.final = ev
            s.grade = ev.grade
            s.marks = list(ev.marks)
            s.phase = 'mark' if s.marks else 'unload'
            return
        if ev.next_step not in NEXT_KINDS or not ev.next_x \
                or len(ev.next_x) != len(ev.next_y):
            return self._to_manual(s, '', f'evaluate 응답 이상 (next_step={ev.next_step})')
        if s.rounds >= self.max_rounds:
            return self._to_manual(s, '', f'측정 {s.rounds}회 넘음: 수작업 대기')
        s.pending = (ev.next_step, ev.next_zone, list(ev.next_x), list(ev.next_y))

    def _evaluate(self, s, kind, zone):
        if not self.cli_eval.wait_for_service(timeout_sec=self.server_wait):
            raise CellError('EX-11', 'evaluate: inspection_node 응답 없음')
        req = Evaluate.Request(item_id=s.item_id, step=kind, zone=zone, points=s.points)
        for attempt in range(2):
            try:
                return self._wait(self.cli_eval.call_async(req), self.eval_timeout)
            except TimeoutError:
                self._alarm('', Alarm.WARN, f'evaluate 시간 초과 ({attempt + 1}회)')
        raise CellError('EX-11', 'evaluate: inspection_node 응답 없음')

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
            if stage in UNLOAD_STAGE_STEP:
                self._set_step(UNLOAD_STAGE_STEP[stage])

        goal = Unload.Goal(item_id=s.item_id, grade=s.grade)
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
        m = InspectionResult()
        m.stamp = self.get_clock().now().to_msg()
        m.item_id = s.item_id
        m.grade = s.grade
        ev = s.final
        if ev is not None:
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
        m.note = s.note
        self.pub_result.publish(m)
        with self._lock:
            self._counts[s.grade] = self._counts.get(s.grade, 0) + 1
        self.get_logger().info(
            f'item {s.item_id}: grade {s.grade} → 칸 {s.sort_slot}, {m.cycle_time_s:.1f}s')
        s.phase = 'done'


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
