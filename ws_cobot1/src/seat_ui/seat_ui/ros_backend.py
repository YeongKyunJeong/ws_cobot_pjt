"""
ui_bridge의 ROS 쪽: rclpy 노드를 뒤쪽 스레드에서 돌리고, 받은 메시지를 Qt 시그널로 넘깁니다.

SimBackend(데모)와 같은 시그널 · 메서드라서 화면 코드는 어느 쪽이든 그대로 씁니다.

    시그널            토픽                       타입 / QoS
    state            /cell/state                CellState, best effort (task_manager 5 Hz)
    alarm            /cell/alarm                Alarm, reliable 10
    point            /inspection/point          MeasurePoint, reliable 10
    judged           /inspection/judged         InspectionResult, reliable 10 (발행되면 받음)
    result           /inspection/result         InspectionResult, reliable 10
    joints           /dsr01/joint_states        JointState, sensor data (effort가 비거나 0 · NaN뿐이면
                                                토크 서비스)
    gripper          /onrobot_joint_states      JointState, sensor data
    motion           (서비스, motion_poll_hz)   손끝 속도 · 툴 외력: 두산 aux_control의
                                                get_current_velx · get_tool_force (base 기준)

    메서드            서비스
    start · pause · resume · reset · emergency_stop   /cell/<이름>   std_srvs/Trigger
    (/cell/set_speed는 부르지 않습니다. 속도는 화면에서 보여 주지도 바꾸지도 않음)

토픽 · 서비스 이름은 ROS 파라미터로 바꿀 수 있습니다 (README 참고).
"""

import threading
import time

from PyQt5.QtCore import pyqtSignal, QObject
from PyQt5.QtWidgets import QApplication
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data, QoSProfile, ReliabilityPolicy
from seat_interfaces.msg import Alarm, CellState, InspectionResult, MeasurePoint
from sensor_msgs.msg import JointState
from std_srvs.srv import Trigger

from .constants import READY, STEP_NAMES
from .convert import Converter, joint_torques, place_torques, tcp_speed, tool_force

try:
    from dsr_msgs2.srv import GetCurrentVelx, GetJointTorque, GetToolForce
except ImportError:                 # 두산 패키지가 없는 PC (토크 서비스 대신 effort만, 속도 · 외력 없음)
    GetCurrentVelx = GetJointTorque = GetToolForce = None

TRIGGERS = {'start': '작업 시작', 'pause': '일시정지', 'resume': '재개', 'reset': '리셋',
            'emergency_stop': '비상정지'}

TORQUE_CALL_TIMEOUT_S = 1.0   # 이보다 오래 응답이 없으면 다시 묻는다
TORQUE_KEEP_S = 3.0           # 마지막 토크 값을 보여 주는 시간


class RosBackend(QObject):
    """rclpy 노드 ui_bridge. 서비스 호출은 화면을 멈추지 않고 응답을 기다립니다."""

    state = pyqtSignal(dict)
    point = pyqtSignal(dict)
    live = pyqtSignal(dict)         # 지금 누르는 점 (힘 · 깊이 실시간)
    judged = pyqtSignal(dict)
    result = pyqtSignal(dict)
    alarm = pyqtSignal(object)
    joints = pyqtSignal(dict)
    gripper = pyqtSignal(dict)
    sheet_cleared = pyqtSignal(int)
    motion = pyqtSignal(dict)       # {'speed_mm_s'} 또는 {'force_n', 'fz_n'} (오는 대로 따로)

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
            'torque_poll_hz': 5.0,          # effort가 비었을 때(0 · NaN 포함) 토크 서비스 빈도
            'velx_service': '/dsr01/dsr_controller2/aux_control/get_current_velx',
            'tool_force_service': '/dsr01/dsr_controller2/aux_control/get_tool_force',
            'motion_poll_hz': 5.0,          # 손끝 속도 · 툴 외력 서비스 빈도 (0이면 안 읽음)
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

        best_effort = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        reliable = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        cell = self.params['cell_ns'].rstrip('/')
        n.create_subscription(CellState, cell + '/state', self._on_state, best_effort)
        n.create_subscription(Alarm, cell + '/alarm', self._on_alarm, reliable)
        n.create_subscription(MeasurePoint, '/inspection/point', self._on_point, reliable)
        n.create_subscription(MeasurePoint, '/inspection/live', self._on_live, best_effort)
        n.create_subscription(InspectionResult, '/inspection/judged', self._on_judged, reliable)
        n.create_subscription(InspectionResult, '/inspection/result', self._on_result, reliable)
        n.create_subscription(JointState, self.params['joint_states_topic'], self._on_joints,
                              qos_profile_sensor_data)
        n.create_subscription(JointState, self.params['gripper_topic'], self._on_gripper,
                              qos_profile_sensor_data)

        self.clients = {name: n.create_client(Trigger, f'{cell}/{name}') for name in TRIGGERS}
        self.torque_client = None
        if GetJointTorque is not None:
            self.torque_client = n.create_client(GetJointTorque,
                                                 self.params['joint_torque_service'])
            n.create_timer(1.0 / max(1.0, float(self.params['torque_poll_hz'])),
                           self._poll_torque)
        self.motion_polls = []
        hz = float(self.params['motion_poll_hz'])
        if GetCurrentVelx is not None and hz > 0:
            self.motion_polls = [
                _Poll(n.create_client(GetCurrentVelx, self.params['velx_service']),
                      lambda: GetCurrentVelx.Request(ref=0), self._on_velx),
                _Poll(n.create_client(GetToolForce, self.params['tool_force_service']),
                      lambda: GetToolForce.Request(ref=0), self._on_force)]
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

    def emergency_stop(self):
        ok, message = self._trigger('emergency_stop')
        if not ok:
            message += ' · 컨트롤러의 비상정지 버튼을 누르세요'
        return ok, message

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
        return bool(res.success), res.message or ('성공' if res.success else '실패')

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
        self.point.emit(self.conv.point(m))

    def _on_live(self, m):
        self.live.emit(self.conv.live(m))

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

    def _on_force(self, res):
        f = tool_force(getattr(res, 'tool_force', None))
        if f is not None:
            self.motion.emit({'force_n': f[0], 'fz_n': f[1]})

    def _poll_torque(self):
        """joint_states의 effort가 비었거나 0 · NaN뿐일 때만 두산 토크 서비스를 읽습니다 (계약서)."""
        if self._effort_empty_t is None:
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
