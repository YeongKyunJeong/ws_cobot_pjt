"""
ui_bridge의 ROS 쪽: rclpy 노드를 뒤쪽 스레드에서 돌리고, 받은 메시지를 Qt 시그널로 넘깁니다.

SimBackend(데모)와 같은 시그널 · 메서드라서 화면 코드는 어느 쪽이든 그대로 씁니다.

    시그널            토픽                       타입 / QoS
    state            /cell/state                CellState, best effort (task_manager 5 Hz)
    alarm            /cell/alarm                Alarm, reliable 10
    point            /inspection/point          MeasurePoint, reliable 10 (고밀도: 점마다 CHECK9)
    judged           /inspection/judged         InspectionResult, reliable 10 (발행되면 받음)
    result           /inspection/result         InspectionResult, reliable 10
    joints           /dsr01/joint_states        JointState, sensor data (effort가 비거나 0 · NaN뿐이면
                                                토크 서비스. 토크가 화면에 보일 때만 물음)
    gripper          /onrobot_joint_states      JointState, sensor data
    probe            /rt_topic/seat_probe       Float64MultiArray [시각, TCP Z, Fz], sensor data
                                                (두산 드라이버 패치 100 Hz, 검사 노드가 재는 값).
                                                4단계에서만 세어 지금 누르는 점의 최대 힘 · 누른
                                                깊이를 0.1초마다 넘김 (live.py)
    motion           (서비스, motion_poll_hz)   손끝 속도: 두산 aux_control get_current_velx (base 기준)

    메서드            서비스
    start · pause · resume · reset · emergency_stop   /cell/<이름>   std_srvs/Trigger
    (/cell/set_speed는 부르지 않습니다. 속도는 화면에서 보여 주지도 바꾸지도 않음)

    수동 조작 (점 상세 옆 탭, 대기 · 오류에서만. 화면이 막고, 여기서는 부르기만)
    move_joints        /dsr01/dsr_controller2/motion/move_joint   dsr_msgs2/MoveJoint
                       (절대 각도 °, 비동기 sync_type 1: 바로 돌아오고 로봇은 계속 움직임)
    stop_motion        /dsr01/dsr_controller2/motion/move_stop    dsr_msgs2/MoveStop (2 = 부드럽게)
    gripper_move       /onrobot/sendCommand                       onrobot_rg_msgs/SetCommand
                       (폭 mm → 0.1 mm 정수 글, gripper_virtual이면 손가락 관절각 rad 글)

토픽 · 서비스 이름은 ROS 파라미터로 바꿀 수 있습니다 (README 참고).

실제 셀에서 네트워크 · 두산 컨트롤러 부담을 줄이려고 /inspection/live(27점 방식의 실시간 힘)는
구독하지 않고, 토크 서비스는 메인 화면이 torque_wanted를 켰을 때(로봇 상태 창 · 웹 화면)만 부릅니다.
툴 외력(get_tool_force)은 부르지 않습니다: 누르는 힘은 검사 노드와 같은 RT 토픽에서 셉니다.
"""

import math
import threading
import time

from PyQt5.QtCore import pyqtSignal, QObject
from PyQt5.QtWidgets import QApplication
from rclpy.action import ActionClient
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data, QoSProfile, ReliabilityPolicy
from seat_interfaces.action import Home, Mark as MarkAction
from seat_interfaces.msg import Alarm, CellState, InspectionResult, MeasurePoint
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray
from std_srvs.srv import Trigger

from .constants import CHECK9, HOME_JOINTS_DEG, READY, STEP_NAMES
from .convert import Converter, gripper_command, joint_torques, place_torques, tcp_speed
from .live import LiveFeed

try:
    from dsr_msgs2.srv import (GetCurrentPosx, GetCurrentVelx, GetJointTorque, GetRobotState,
                               MoveJoint, MoveLine, MoveStop, SetRobotControl)
except ImportError:                 # 두산 패키지가 없는 PC (토크 대신 effort만, 속도 · 수동 관절 없음)
    GetCurrentPosx = GetCurrentVelx = GetJointTorque = MoveJoint = MoveLine = MoveStop = None
    GetRobotState = SetRobotControl = None
# 충돌 등 안전 정지 상태 → 풀 때 보낼 set_robot_control (task_manager와 같음)
SAFETY_STOP = {3: ('SAFE_OFF', [3]), 5: ('SAFE_STOP', [2]), 9: ('SAFE_STOP2', [4, 7]),
               10: ('SAFE_OFF2', [5, 7])}
try:
    from onrobot_rg_msgs.srv import SetCommand
except ImportError:                 # OnRobot 패키지가 없는 PC (수동 그리퍼 없음)
    SetCommand = None

TRIGGERS = {'start': '작업 시작', 'pause': '일시정지', 'resume': '재개', 'reset': '리셋',
            'emergency_stop': '비상정지'}

MOVE_ABS, SYNC_ASYNC, STOP_SOFT = 0, 1, 2     # MoveJoint.mode · sync_type, MoveStop.stop_mode
TORQUE_CALL_TIMEOUT_S = 1.0   # 이보다 오래 응답이 없으면 다시 묻는다
TORQUE_KEEP_S = 3.0           # 마지막 토크 값을 보여 주는 시간


PEN_DOWN_N = 0.3        # marking.py contact_lost_n: 그리는 중 이보다 작으면 펜이 시트에서 뜸


class RosBackend(QObject):
    """rclpy 노드 ui_bridge. 서비스 호출은 화면을 멈추지 않고 응답을 기다립니다."""

    state = pyqtSignal(dict)
    point = pyqtSignal(dict)
    judged = pyqtSignal(dict)
    result = pyqtSignal(dict)
    alarm = pyqtSignal(object)
    joints = pyqtSignal(dict)
    gripper = pyqtSignal(dict)
    sheet_cleared = pyqtSignal(int)
    motion = pyqtSignal(dict)       # {'speed_mm_s'}
    probe = pyqtSignal(dict)        # 지금 누르는 점의 값 (live.LivePress.snapshot)

    def __init__(self, node_name='ui_bridge'):
        super().__init__()
        self.node = Node(node_name)
        n = self.node
        p = {
            'cell_ns': '/cell',
            'joint_states_topic': '/dsr01/joint_states',
            'gripper_topic': '/onrobot_joint_states',
            'joint_torque_service': '/dsr01/dsr_controller2/aux_control/get_joint_torque',
            'service_timeout_s': 6.0,       # task_manager의 resume · reset은 3초까지 기다림
            'robot_rate_hz': 10.0,          # 관절 · 그리퍼를 화면에 넘기는 최대 빈도
            'torque_poll_hz': 5.0,          # effort가 비었을 때(0 · NaN 포함) 토크 서비스 빈도 (0이면 안 읽음)
            'velx_service': '/dsr01/dsr_controller2/aux_control/get_current_velx',
            'motion_poll_hz': 5.0,          # 손끝 속도 서비스 빈도 (0이면 안 읽음)
            'probe_rt_topic': '/rt_topic/seat_probe',   # 실시간 최대 힘 · 누른 깊이 ('' 이면 끔)
            'manual_control': True,         # 수동 조작 탭 (False면 관절 · 그리퍼를 움직이지 않음)
            'move_joint_service': '/dsr01/dsr_controller2/motion/move_joint',
            'move_stop_service': '/dsr01/dsr_controller2/motion/move_stop',
            'move_line_service': '/dsr01/dsr_controller2/motion/move_line',
            'posx_service': '/dsr01/dsr_controller2/aux_control/get_current_posx',
            'home_via_z_mm': 220.0,         # 홈 위치로: TCP z가 이보다 낮으면 이 높이로 수직 상승 후 홈
            'robot_state_service': '/dsr01/dsr_controller2/system/get_robot_state',
            'robot_control_service': '/dsr01/dsr_controller2/system/set_robot_control',
            'home_line_vel': 50.0,          # 그 수직 이동 mm/s (가속도는 두 배)
            'home_joint_vel': 30.0,         # 홈 관절 이동 °/s (가속도는 두 배)
            'gripper_service': '/onrobot/sendCommand',
            'gripper_virtual': False,       # 가상 그리퍼 노드면 True (command = 손가락 관절각 rad)
            'slot_count': 2,                # 투입대 칸 수 = 고를 수 있는 최대 시트 수 (task_manager max_slots)
            'web_port': 8080,               # 작업자용 웹 화면 포트 (0이면 끔)
        }
        self.params = {k: n.declare_parameter(k, v).value for k, v in p.items()}
        self.conv = Converter()
        self._last = self._default_state()
        self._lock = threading.Lock()
        self._robot_gap = 1.0 / max(1.0, float(self.params['robot_rate_hz']))
        self._joint_t = self._grip_t = 0.0
        self._torque, self._torque_t, self._torque_busy = None, 0.0, False
        self._torque_call_t = 0.0      # 마지막 토크 서비스 호출 시각 (걸린 호출을 1초 뒤 풀기)
        self._effort_empty_t = None
        self.torque_wanted = False      # 메인 화면이 켬: 토크가 화면(로봇 상태 창 · 웹)에 보일 때만
        self.live = LiveFeed(self.probe.emit)   # live.wanted: 메인 화면이 4단계(측정)에서만 켬

        best_effort = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        reliable = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        cell = self.params['cell_ns'].rstrip('/')
        n.create_subscription(CellState, cell + '/state', self._on_state, best_effort)
        n.create_subscription(Alarm, cell + '/alarm', self._on_alarm, reliable)
        n.create_subscription(MeasurePoint, '/inspection/point', self._on_point, reliable)
        n.create_subscription(InspectionResult, '/inspection/judged', self._on_judged, reliable)
        n.create_subscription(InspectionResult, '/inspection/result', self._on_result, reliable)
        n.create_subscription(JointState, self.params['joint_states_topic'], self._on_joints,
                              qos_profile_sensor_data)
        n.create_subscription(JointState, self.params['gripper_topic'], self._on_gripper,
                              qos_profile_sensor_data)
        # 마킹 중 펜 힘 (mark_server 피드백, 약 50 Hz): 웹 시뮬레이션이 실제로 그린 획만 잉크로 남김
        self.pen_down_t = 0.0
        n.create_subscription(MarkAction.Impl.FeedbackMessage, '/motion/mark/_action/feedback',
                              self._on_mark_feedback, reliable)
        if self.params['probe_rt_topic']:
            n.create_subscription(Float64MultiArray, self.params['probe_rt_topic'],
                                  self._on_probe, qos_profile_sensor_data)

        self.clients = {name: n.create_client(Trigger, f'{cell}/{name}') for name in TRIGGERS}
        self.torque_client = None
        if GetJointTorque is not None and float(self.params['torque_poll_hz']) > 0:
            self.torque_client = n.create_client(GetJointTorque,
                                                 self.params['joint_torque_service'])
            n.create_timer(1.0 / max(1.0, float(self.params['torque_poll_hz'])),
                           self._poll_torque)
        self.move_client = self.stop_client = self.grip_client = None
        self.line_client = self.posx_client = None
        self.state_client = self.control_client = None
        if self.params['manual_control']:
            if MoveJoint is not None:
                self.move_client = n.create_client(MoveJoint, self.params['move_joint_service'])
                self.stop_client = n.create_client(MoveStop, self.params['move_stop_service'])
                self.line_client = n.create_client(MoveLine, self.params['move_line_service'])
                self.posx_client = n.create_client(GetCurrentPosx, self.params['posx_service'])
                self.state_client = n.create_client(GetRobotState,
                                                    self.params['robot_state_service'])
                self.control_client = n.create_client(SetRobotControl,
                                                      self.params['robot_control_service'])
            if SetCommand is not None:
                self.grip_client = n.create_client(SetCommand, self.params['gripper_service'])
        # 수동 조작 · 홈 위치로: motion_server의 /motion/home (들어 올림 → 홈 → 확인 → RG2 열기)
        self.home_client = ActionClient(n, Home, '/motion/home') if self.params['manual_control'] \
            else None
        self.home_busy, self.home_note, self.home_abort = False, '', False
        self.motion_polls = []
        hz = float(self.params['motion_poll_hz'])
        if GetCurrentVelx is not None and hz > 0:
            self.motion_polls = [
                _Poll(n.create_client(GetCurrentVelx, self.params['velx_service']),
                      lambda: GetCurrentVelx.Request(ref=0), self._on_velx)]
            n.create_timer(1.0 / hz, self._poll_motion)

        # 파이썬 MultiThreadedExecutor는 메시지가 올 때마다(관절 약 110Hz + 그리퍼) 대기 목록을
        # 새로 만들어 CPU와 GIL을 오래 잡아서 화면이 0.7~3초씩 멈췄습니다 (12-17 bag 재생).
        # C++로 도는 EventsExecutor를 쓰고, 없으면 예전 방식으로.
        try:
            from rclpy.experimental import EventsExecutor
            self.executor = EventsExecutor()
        except ImportError:
            self.executor = MultiThreadedExecutor(num_threads=2)
        self.executor.add_node(n)
        self._spin = threading.Thread(target=self._spin_loop, daemon=True)
        self._spin.start()
        n.get_logger().info('ui_bridge ready')

    # ================================================================ 화면 쪽 API
    def snapshot(self):
        """지금 알고 있는 /cell/state (처음에는 대기 상태 기본값)."""
        with self._lock:
            return dict(self._last)

    def start(self):
        return self._trigger('start')

    def pause(self):
        return self._trigger('pause')

    def resume(self):
        return self._trigger('resume')

    def reset(self):
        before = self.snapshot()
        ok, message = self._trigger('reset')
        if ok:
            self.alarm.emit(None)                   # 리셋이 알람을 지움
            if before['item_id'] and before['step']:
                # task_manager는 그 시트를 같은 item_id로 1단계부터 다시 검사합니다
                self.sheet_cleared.emit(before['item_id'])
        return ok, message

    def set_run_slots(self, slots):
        """12-18: 이번 작업 투입대 칸 (task_manager run_slots 파라미터, 시작 전에만)."""
        from rcl_interfaces.msg import Parameter, ParameterType, ParameterValue
        from rcl_interfaces.srv import SetParameters
        if getattr(self, 'param_client', None) is None:
            self.param_client = self.node.create_client(SetParameters,
                                                        '/task_manager/set_parameters')
        req = SetParameters.Request(parameters=[Parameter(
            name='run_slots', value=ParameterValue(
                type=ParameterType.PARAMETER_INTEGER_ARRAY,
                integer_array_value=[int(k) for k in slots]))])
        if (not self.param_client.service_is_ready()
                and not self.param_client.wait_for_service(timeout_sec=0.5)):
            return False, '투입대 칸: task_manager 응답 없음'
        future = self.param_client.call_async(req)
        deadline = time.monotonic() + float(self.params['service_timeout_s'])
        while not future.done():
            if time.monotonic() > deadline:
                return False, '투입대 칸: 응답 시간 초과'
            app = QApplication.instance()
            if app is not None:
                app.processEvents()
            time.sleep(0.01)
        res = future.result().results[0]
        names = ', '.join(f'{k}번' for k in slots)
        return bool(res.successful), res.reason or f'투입대 {names} 칸으로 작업'

    def emergency_stop(self):
        ok, message = self._trigger('emergency_stop')
        if not ok:
            message += ' · 컨트롤러의 비상정지 버튼을 누르세요'
        return ok, message

    def manual_support(self):
        """수동 조작으로 움직일 수 있는 것 {'joints', 'gripper'}과, 못 하면 그 이유 'note'."""
        if not self.params['manual_control']:
            return {'joints': False, 'gripper': False,
                    'note': 'ui_bridge 파라미터 manual_control이 꺼져 있어요'}
        missing = [name for name, c in (('dsr_msgs2', self.move_client),
                                        ('onrobot_rg_msgs', self.grip_client)) if c is None]
        return {'joints': self.move_client is not None, 'gripper': self.grip_client is not None,
                'note': f'이 PC에 {" · ".join(missing)} 패키지가 없어요' if missing else ''}

    def move_joints(self, deg, vel, acc):
        """관절 6개를 절대 각도(°)로. 비동기라 보내면 바로 돌아오고, 움직임은 joint_states로 봅니다."""
        if self.move_client is None:
            return False, '관절 이동: 쓸 수 없음 (dsr_msgs2 없음 또는 manual_control 꺼짐)'
        req = MoveJoint.Request()
        req.pos = [float(v) for v in deg]
        req.vel, req.acc, req.time, req.radius = float(vel), float(acc), 0.0, 0.0
        req.mode, req.blend_type, req.sync_type = MOVE_ABS, 0, SYNC_ASYNC
        return self._call(self.move_client, req, '관절 이동')

    def stop_motion(self):
        self.home_abort = True              # 홈 위치로 도중이면 다음 단계로 안 감
        if self.stop_client is None:
            return False, '정지: 쓸 수 없음 (dsr_msgs2 없음 또는 manual_control 꺼짐)'
        return self._call(self.stop_client, MoveStop.Request(stop_mode=STOP_SOFT), '정지')

    def gripper_move(self, width_mm):
        if self.grip_client is None:
            return False, '그리퍼: 쓸 수 없음 (onrobot_rg_msgs 없음 또는 manual_control 꺼짐)'
        cmd = gripper_command(width_mm, bool(self.params['gripper_virtual']))
        return self._call(self.grip_client, SetCommand.Request(command=cmd), '그리퍼')

    def go_home(self):
        """
        홈 위치로 (12-18): (낮으면) z 220mm로 수직 상승, 홈 관절 이동, /motion/home 순서.

        먼저 로봇이 안전 정지(충돌)면 풉니다. TCP z가 home_via_z_mm보다 낮을 때만 그 높이로
        똑바로 올리고, 이미 높으면 그 자리에서 바로 홈 관절로 갑니다. /motion/home은 홈 확인 · RG2 열기 ·
        motion_server 불확실 풀기 (쥔 게 있으면 안 엶).

        뒤쪽 스레드에서 차례로 하고 바로 돌아옵니다. 끝은 home_status()로 봅니다. 정지를 누르면 멈춥니다.
        """
        if None in (self.home_client, self.line_client, self.posx_client, self.move_client):
            return False, '홈 위치로: 쓸 수 없음 (dsr_msgs2 없음 또는 manual_control 꺼짐)'
        if self.home_busy:
            return False, '홈 위치로: 이미 가는 중'
        self.home_busy, self.home_abort = True, False
        z = float(self.params['home_via_z_mm'])
        self.home_note = f'z {z:.0f}mm보다 낮으면 수직 상승 중'
        threading.Thread(target=self._home_worker, args=(z,), daemon=True).start()
        return True, f'홈으로 가요 (z {z:.0f}mm보다 낮으면 {z:.0f}mm로 수직 상승 → 홈 → RG2 열기)'

    def _wait_future(self, future, timeout):
        deadline = time.monotonic() + timeout
        while not future.done():
            if time.monotonic() > deadline:
                return None
            time.sleep(0.02)
        return future.result()

    def _clear_safety_stop(self):
        """충돌 등으로 로봇이 안전 정지면 풀고 대기(STANDBY)까지 기다림. 못 풀면 RuntimeError."""
        c = self.state_client
        if c is None or not c.wait_for_service(timeout_sec=0.5):
            return
        r = self._wait_future(c.call_async(GetRobotState.Request()), 2.0)
        st = r.robot_state if r is not None else None
        if st not in SAFETY_STOP:
            return
        name, steps = SAFETY_STOP[st]
        self.home_note = f'로봇 안전 정지({name}) 푸는 중'
        ctl = self.control_client
        if ctl is None or not ctl.wait_for_service(timeout_sec=0.5):
            raise RuntimeError(f'로봇 안전 정지({name}) — 티치 펜던트에서 해제하세요')
        for code in steps:
            self._wait_future(self.control_client.call_async(
                SetRobotControl.Request(robot_control=code)), 2.0)
        end = time.monotonic() + 3.0
        while time.monotonic() < end:
            r = self._wait_future(c.call_async(GetRobotState.Request()), 1.0)
            if r is not None and r.robot_state == 1:
                return
            time.sleep(0.2)
        raise RuntimeError(f'로봇 안전 정지({name})가 안 풀림 — 티치 펜던트에서 해제하세요')

    def _home_worker(self, z):
        try:
            p = self.params
            self._clear_safety_stop()
            req = GetCurrentPosx.Request(ref=0)
            res = self._wait_future(self.posx_client.call_async(req), 3.0)
            if res is None or not res.task_pos_info:
                raise RuntimeError('지금 위치를 못 읽음 (get_current_posx)')
            pos = list(res.task_pos_info[0].data[:6])
            if self.home_abort:
                raise RuntimeError('정지로 멈춤')
            if pos[2] < z:                       # 낮을 때만: z 220 높이로 똑바로 올림
                v = float(p['home_line_vel'])
                req = MoveLine.Request()
                req.pos = [pos[0], pos[1], z, pos[3], pos[4], pos[5]]   # 절대 높이 z (BASE)
                req.vel, req.acc = [v, 30.0], [2 * v, 60.0]
                req.time, req.radius, req.ref, req.mode, req.blend_type, req.sync_type = \
                    0.0, 0.0, 0, MOVE_ABS, 0, 0              # sync: 끝나면 응답
                r = self._wait_future(self.line_client.call_async(req), 60.0)
                if r is None or not r.success or self.home_abort:
                    raise RuntimeError('정지로 멈춤' if self.home_abort else
                                       f'z {pos[2]:.0f} → {z:.0f}mm 수직 상승 실패')
            self.home_note = '홈 관절로 이동 중'
            vj = float(p['home_joint_vel'])
            req = MoveJoint.Request()
            req.pos = [float(v) for v in HOME_JOINTS_DEG]
            req.vel, req.acc, req.time, req.radius = vj, 2 * vj, 0.0, 0.0
            req.mode, req.blend_type, req.sync_type = MOVE_ABS, 0, 0
            r = self._wait_future(self.move_client.call_async(req), 90.0)
            if r is None or not r.success or self.home_abort:
                raise RuntimeError('정지로 멈춤' if self.home_abort else '홈 관절 이동 실패')
            self.home_note = '홈 확인 · RG2 열기 중'
            c = self.home_client
            if not c.wait_for_server(timeout_sec=2.0):
                raise RuntimeError('/motion/home 응답 없음 (motion_server)')
            handle = self._wait_future(c.send_goal_async(Home.Goal()), 5.0)
            if handle is None or not handle.accepted:
                raise RuntimeError('/motion/home 거절됨 (로봇 사용 중)')
            out = self._wait_future(handle.get_result_async(), 60.0)
            r = out.result if out is not None else None
            if r is None or not r.ok:
                why = r.message if r is not None and r.message else ''
                raise RuntimeError('홈 확인 실패' + (f' · {why}' if why else ''))
            self.home_note = '홈 도착'
        except Exception as e:
            self.home_note = f'홈 이동 실패 · {e}'
        finally:
            self.home_busy = False

    def home_status(self):
        return self.home_busy, self.home_note

    def shutdown(self):
        try:
            self.executor.shutdown(timeout_sec=1.0)
        finally:
            self.node.destroy_node()

    # ================================================================ 서비스 호출
    def _trigger(self, name):
        return self._call(self.clients[name], Trigger.Request(), TRIGGERS[name])

    def _call(self, client, request, label):
        """
        서비스를 부르고 응답을 기다립니다. 기다리는 동안에도 화면 이벤트를 처리합니다.

        그래서 리셋 응답을 기다리는 중에도 비상정지 버튼은 눌립니다.
        """
        if not client.service_is_ready() and not client.wait_for_service(timeout_sec=0.3):
            return False, f'{label}: 서비스 응답 없음 ({client.srv_name})'
        future = client.call_async(request)
        deadline = time.monotonic() + float(self.params['service_timeout_s'])
        app = QApplication.instance()
        while not future.done():
            if time.monotonic() > deadline:
                client.remove_pending_request(future)
                return False, f'{label}: 응답 시간 초과 ({client.srv_name})'
            if app is not None:
                app.processEvents()
            time.sleep(0.01)
        res = future.result()
        if res is None:
            return False, f'{label}: 응답 없음'
        ok = bool(res.success)              # 두산 서비스는 message가 없음
        return ok, getattr(res, 'message', '') or f'{label}: {"성공" if ok else "실패"}'

    # ================================================================ 구독 (ROS 스레드)
    def _spin_loop(self):
        try:
            self.executor.spin()
        except Exception as e:     # 스레드가 조용히 죽지 않게 남김
            self.node.get_logger().error(f'executor 멈춤: {e!r}')

    @staticmethod
    def _default_state():
        return {'step': 0, 'step_name': STEP_NAMES[0], 'state': READY, 'item_id': 0, 'slot': 0,
                'step_start': time.time(), 'detail': '/cell/state 기다리는 중',
                'count_pass': 0, 'count_rework': 0, 'count_fail': 0, 'count_manual': 0}

    def _on_state(self, m):
        d = self.conv.cell_state(m)
        with self._lock:
            self._last = d
        self.state.emit(d)

    def _on_alarm(self, m):
        self.alarm.emit(self.conv.alarm(m))

    def _on_point(self, m):
        d = self.conv.point(m)
        if d['kind'] == CHECK9:
            # 이 점은 끝남: 다음 점을 셈 (같은 스레드라 순서 그대로). 곡선은 점 상세 그래프용
            d['trace'] = self.live.new_point()
        self.point.emit(d)

    def _on_mark_feedback(self, m):
        """펜이 시트에 닿아 있음 = 마킹 힘이 PEN_DOWN_N 이상 (marking contact_lost_n). 마지막 시각만 둠."""
        f = m.feedback.force_n
        if math.isfinite(f) and f >= PEN_DOWN_N:
            self.pen_down_t = time.monotonic()

    def _on_probe(self, m):
        """/rt_topic/seat_probe 100 Hz. live.wanted가 꺼져 있으면 바로 돌아갑니다."""
        d = m.data
        if self.live.wanted and len(d) == 3 and all(map(math.isfinite, d)):
            self.live.frame(d[0], d[1], d[2])

    def _on_judged(self, m):
        self.judged.emit(self.conv.result(m))

    def _on_result(self, m):
        self.result.emit(self.conv.result(m))

    def _on_joints(self, m):
        now = time.monotonic()
        if now - self._joint_t < self._robot_gap:
            return
        self._joint_t = now
        d = self.conv.joint_state(m)
        d['effort_source'] = 'topic'
        if joint_torques(d) is None:              # 비었거나 0 · NaN뿐 (두산 드라이버는 NaN)
            if self._effort_empty_t is None:
                self._effort_empty_t = now
            age = now - self._torque_t
            # 로봇이 움직이는 동안 두산 서비스 응답이 밀리면 마지막 값을 3초까지 보여 줍니다.
            if self._torque is not None and age < TORQUE_KEEP_S:
                d['effort'] = place_torques(d, self._torque)
                d['effort_source'] = 'service' if age < 1.0 else 'service_old'
                d['torque_age_s'] = age
        else:
            self._effort_empty_t = None
        self.joints.emit(d)

    def _on_gripper(self, m):
        now = time.monotonic()
        if now - self._grip_t < self._robot_gap:
            return
        self._grip_t = now
        self.gripper.emit(self.conv.joint_state(m))

    def _poll_motion(self):
        for poll in self.motion_polls:
            poll.call()

    def _on_velx(self, res):
        v = tcp_speed(getattr(res, 'vel', None))
        if v is not None:
            self.motion.emit({'speed_mm_s': v})

    def _poll_torque(self):
        """joint_states의 effort가 비었거나 0 · NaN뿐이고 토크가 화면에 보일 때만 두산 토크 서비스를 읽습니다."""
        if self._effort_empty_t is None or not self.torque_wanted:
            return
        if self._torque_busy:
            if time.monotonic() - self._torque_call_t < TORQUE_CALL_TIMEOUT_S:
                return
            self._torque_busy = False    # 응답 없이 걸린 호출: 버리고 다시 묻는다
        if not self.torque_client.service_is_ready():
            return
        self._torque_busy = True
        self._torque_call_t = time.monotonic()
        future = self.torque_client.call_async(GetJointTorque.Request())

        def done(f):
            self._torque_busy = False
            res = f.result()
            values = getattr(res, 'jts', None) if res is not None else None
            if not getattr(res, 'success', True):
                values = None                       # 실패 응답의 jts는 쓰지 않음
            if values is not None and len(values) >= 6:
                self._torque = [float(v) for v in values[:6]]
                self._torque_t = time.monotonic()

        future.add_done_callback(done)


class _Poll:
    """
    두산 서비스 하나를 주기적으로 묻습니다.

    응답을 기다리는 동안은 다시 묻지 않고, TORQUE_CALL_TIMEOUT_S 넘게 걸린 호출은 버리고 다시
    묻습니다. 실패 응답은 버립니다.
    """

    def __init__(self, client, request, on_result):
        self.client, self.request, self.on_result = client, request, on_result
        self.busy, self.t = False, 0.0

    def call(self):
        if self.busy and time.monotonic() - self.t < TORQUE_CALL_TIMEOUT_S:
            return
        if not self.client.service_is_ready():
            return
        self.busy, self.t = True, time.monotonic()
        self.client.call_async(self.request()).add_done_callback(self._done)

    def _done(self, f):
        self.busy = False
        res = f.result()
        if res is not None and getattr(res, 'success', True):
            self.on_result(res)
