"""VR6: M0609 multi-cushion handling and virtual scan preview."""

from contextlib import nullcontext
import math
import socket
import struct
from threading import Event, Lock
from time import monotonic, sleep

from dsr_msgs2.srv import (
    GetCurrentPosj, GetCurrentPosx, GetCurrentTcp, GetCurrentToolFlangePosx,
    Fkin, GetRobotState, GetRobotSystem, Ikin, MoveHome, MoveJoint,
    MoveJointx, MoveLine,
)
import rclpy
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from seat_inspection.scan import measurement_points
from seat_inspection.settings import DEFAULTS
from std_srvs.srv import Trigger


HOME_JOINTS = (-0.01, 0.03, 90.04, -0.01, 89.99, 179.96)
HOME_FLANGE = (367.46, 6.14, 422.89, 167.33, 179.94, -12.69)

# BASE XY가 바닥이고 그리퍼 길이 방향이 TCP +Z일 때의 하향 기울기.
PLACE_TILT_DEG = 30.0
PLACE_STEP = '초록판 배치'
# 2026-12-15 21:55:43 real run released after a 100 mm drop.
PREVIEW_DROP_MM = 100.0
FINAL_APPROACH_MM = 20.0
FINAL_SPEED = 2.0
APPROACH_STEP = '초록판 저속 하강 준비'
PLACE_X_MM = 20.0
# BASE X offsets relative to the first pick. Add one offset per cushion.
PICK_OFFSETS_MM = (0.0, -90.0)
LIFT_MM = 70.0
PICK_FLOOR_DEG = 30.0
SHIFT_STEP = '쿠션 이동 (+Y 100 mm)'


# 기존 경로는 BASE에서 본 플랜지 자세다 (mm, ZYZ deg).
PICK_JOINTS = (-55.53, 25.81, 46.58, -1.36, 105.89, 123.6)
GRIPPER_TCP_Z_MM = 208.0
SOLUTION = 2
P = {
    'pick': (304.33, -437.31, 493.85, 87.82, -177.86, -92.64),
    'place': (198.04, 27.05, 330.38, 170.06, -90.0 - PLACE_TILT_DEG, -17.87),
    'x0': (228.91, 24.24, 294.92, 1.81, -178.95, 91.51),
    'x1': (303.74, 27.89, 291.51, 11.33, -178.73, 101.29),
    'y0': (472.21, -187.13, 304.58, 172.85, 176.61, -8.51),
    'y1': (479.06, -142.19, 308.18, 134.12, 177.37, -47.8),
}
# 추가한 경유 높이. 실제 설비에서 확인 후 수정. 모두 BASE 절대 Z.
# 실물과 가상 모두 동일한 BASE 높이로 이송한다.
CARRY_Z = 540.0
ALIGN_Z = 440.0
OPEN, CLOSE = 96, 20
GRIP_FORCE_N = 40
OPEN_FORCE_N = 20
MIN_GRIP_WIDTH_MM = 20.3


def above(key, z):
    p = P[key]
    if not math.isfinite(z) or z <= p[2]:
        raise ValueError('경유 높이를 확인하세요.')
    return (*p[:2], z, *p[3:])


def alignment_steps(label, start_key, end_key):
    start, end = P[start_key], P[end_key]
    # 작업판과의 높이를 유지하며 밀었던 수평 방향의 반대로 10 mm 후퇴한다.
    dx, dy = start[0] - end[0], start[1] - end[1]
    distance = math.hypot(dx, dy)
    if distance < 10.0:
        raise ValueError(f'{label} 정렬 거리가 후퇴 거리보다 짧습니다.')
    x = end[0] + 10.0 * dx / distance
    y = end[1] + 10.0 * dy / distance
    return [
        (f'{label} 상공', above(start_key, ALIGN_Z), 25),
        (f'{label} 시작', start, 15),
        (f'{label} 밀기', end, 8),
        (f'{label} 후퇴 10 mm', (x, y, *end[2:]), 8),
        (f'{label} 이탈', (x, y, ALIGN_Z, *end[3:]), 15),
    ]


def plan(carry_z=CARRY_Z, *, drop_mm=PREVIEW_DROP_MM, offset_mm=0.0,
         release_z=None, release_angle=25.0):
    # 배치 대각선 하강은 MoveLine (mm/s). 속도 0은 그리퍼 동작.
    if not math.isfinite(drop_mm) or not 0 < drop_mm <= 150:
        raise ValueError('배치 하강량은 0 mm 초과 150 mm 이하로 확인하세요.')
    x, y, z, a, b, c = P['pick']
    x += offset_mm
    pick = (x, y, z, a, b, c)
    high = (x, y, carry_z, a, b, c)
    lifted = (x, y, z + LIFT_MM, a, b, c)
    # ZYZ: local +Z points toward BASE -Y and down. Preserve A-C near B=-180.
    # Sample the TCP arc around the lifted flange in <=10 degree increments.
    end_b = -90.0 - PICK_FLOOR_DEG
    count = max(1, math.ceil(abs(end_b - b) / 10.0))
    tilt = []
    for i in range(1, count + 1):
        fraction = i / count
        da = (90.0 - a) * fraction
        pose = (*lifted[:3], a + da, b + (end_b - b) * fraction, c + da)
        tilt.append((f'BASE -Y 바닥각 {abs(pose[4])-90:.1f}도', pose, 20))
    shifted = (pose[0], pose[1] + 100.0, *pose[2:])
    # Complete lateral travel before the last vertical segment.
    approach = above('place', carry_z - drop_mm + min(FINAL_APPROACH_MM, drop_mm / 2))
    approach = (approach[0] + PLACE_X_MM, *approach[1:])
    # Hold TCP XY while lowering. Invert the 208 mm offset for each new B.
    tx, ty, start_z, a, b, c = gripper_tcp(approach)
    if release_z is None:
        # Use the BASE TCP height at transfer, not the tilted flange Z.
        release_z = gripper_tcp(above('place', carry_z))[2] - drop_mm
    if not 20 <= release_angle <= 30 or not 0 < release_z < start_z:
        raise ValueError('배치 각도 20~30도 및 접근점 아래의 TCP Z 확인 필요')
    def flange_at(z, beta):
        dx, dy, dz, *_ = gripper_tcp((0., 0., 0., a, beta, c))
        return (tx-dx, ty-dy, z-dz, a, beta, c)
    end_b = -90.0 - release_angle
    settle = []
    n = max(2, math.ceil((start_z-release_z)/10), math.ceil(abs(end_b-b)/2))
    for k in range(1, n+1):
        f = k/n
        point = flange_at(start_z + f*(release_z-start_z), b + f*(end_b-b))
        label = PLACE_STEP if k == n else f'쿠션 눕히기 {k}/{n}'
        settle.append((label, point, FINAL_SPEED))
    clear_z = max(start_z, release_z + 30.)
    return [
        ('RG2 열기', OPEN, 0),
        ('픽 상공', high, 30),
        ('쿠션 접근', pick, 15),
        ('파지', CLOSE, 0),
        ('수직 인양 (+Z 70 mm)', lifted, 20),
        *tilt,
        (SHIFT_STEP, shifted, 20),
        ('배치 상공 이송', above('place', carry_z), 30),
        (APPROACH_STEP, approach, 5.0),
        *settle,
        ('놓기', OPEN, 0),
        ('배치 후 상승', flange_at(clear_z, end_b), 15),
        ('배치 자세 복원', flange_at(clear_z, b), 5),
        *alignment_steps('1차', 'x0', 'x1'),
        *alignment_steps('2차', 'y0', 'y1'),
    ]


def gripper_tcp(flange):
    """Apply the GripperDA_v1 translation along local Z in BASE coordinates."""
    x, y, z, a, b, c = flange
    azimuth, tilt = math.radians(a), math.radians(b)
    radial = GRIPPER_TCP_Z_MM * math.sin(tilt)
    return (x + radial * math.cos(azimuth), y + radial * math.sin(azimuth),
            z + GRIPPER_TCP_Z_MM * math.cos(tilt), a, b, c)


def quaternion(p):
    a, b, c = (math.radians(x)/2 for x in p[3:])
    return (math.cos(b)*math.cos(a+c), -math.sin(b)*math.sin(a-c),
            math.sin(b)*math.cos(a-c), math.cos(b)*math.sin(a+c))


def pose_error(p, q):
    if any(len(t)!=6 or not all(map(math.isfinite, t)) for t in (p, q)):
        raise RuntimeError('좌표 오류')
    dot = abs(sum(x*y for x, y in zip(quaternion(p), quaternion(q))))
    return math.dist(p[:3], q[:3]), math.degrees(2*math.acos(min(1., dot)))


class RG2:
    """OnRobot Compute Box Modbus TCP, offset-corrected widths."""

    def __init__(self, connection, unit):
        self.connection = connection
        self.unit = unit
        self.transaction = 0

    def receive(self, size):
        data = bytearray()
        while len(data) < size:
            chunk = self.connection.recv(size - len(data))
            if not chunk:
                raise ConnectionError('RG2 연결 종료')
            data.extend(chunk)
        return data

    def exchange(self, payload):
        self.transaction = (self.transaction + 1) % 65536
        header = struct.pack('>HHHB', self.transaction, 0, len(payload) + 1, self.unit)
        self.connection.sendall(header + payload)
        tid, protocol, length, unit = struct.unpack('>HHHB', self.receive(7))
        if (tid, protocol, unit) != (self.transaction, 0, self.unit) or not 2 <= length <= 254:
            raise RuntimeError('RG2 Modbus 헤더 오류')
        reply = self.receive(length - 1)
        if reply[0] != payload[0]:
            raise RuntimeError(f'RG2 Modbus 오류: {reply.hex()}')
        return reply

    def status(self):
        # Register 268 is a bit field. Register 275 includes fingertip offset.
        reply = self.exchange(struct.pack('>BHH', 3, 268, 8))
        if len(reply) != 18 or reply[1] != 16:
            raise RuntimeError('RG2 상태 응답 오류')
        flags = int.from_bytes(reply[2:4], 'big')
        if flags & 0x7c:
            raise RuntimeError(f'RG2 안전 스위치 또는 장치 오류: {flags}')
        return flags, int.from_bytes(reply[-2:], 'big') / 10

    def set_width(self, width_mm, *, grip_force_n=GRIP_FORCE_N):
        flags, current = self.status()
        if flags & 1 or (width_mm == CLOSE and (flags & 2 or current < OPEN - 2)):
            raise RuntimeError(f'RG2 초기 상태 확인 필요: {current:.1f} mm, 상태=0x{flags:04x}')
        # RG2 registers use tenths of a newton and tenths of a millimetre.
        force_n = grip_force_n if width_mm == CLOSE else OPEN_FORCE_N
        command = struct.pack('>BHHBHHH', 16, 0, 3, 6, force_n * 10, width_mm * 10, 16)
        if self.exchange(command) != command[:5]:
            raise RuntimeError('RG2 명령 응답 오류')
        deadline = monotonic() + 6
        stable = 0
        while monotonic() < deadline:
            sleep(0.1)
            flags, current = self.status()
            if width_mm == CLOSE:
                if flags & 3 == 2 and MIN_GRIP_WIDTH_MM <= current <= OPEN:
                    stable += 1
                    if stable >= 3:
                        return current
                else:
                    stable = 0
            elif flags & 3 == 0 and abs(current - OPEN) <= 2:
                return current
        action = '파지' if width_mm == CLOSE else '개방'
        raise RuntimeError(
            f'RG2 {action} 확인 시간 초과: 목표 {width_mm} mm, 측정 {current:.1f} mm, '
            f'상태=0x{flags:04x}, 동작 중={bool(flags & 1)}, 파지 감지={bool(flags & 2)}'
        )


def cushion_path(settings, pick_xy):
    """Generate BASE poses in mm for a 300 x 300 x 50 mm cushion."""
    points = measurement_points(settings)
    x, y, surface, *angles = settings['start_pose']
    x += (settings['count_x'] - 1) * settings['spacing_x_mm'] / 2
    y += (settings['count_y'] - 1) * settings['spacing_y_mm'] / 2
    high = settings['transfer_z_mm']
    side = surface - 25.0

    yield '파지 접근', [*pick_xy, high, *angles]
    yield '파지 모사', [*pick_xy, surface, *angles]
    yield '들기', [*pick_xy, high, *angles]
    yield '이송', [x, y, high, *angles]
    yield '해제 모사', [x, y, surface, *angles]
    yield '상승', [x, y, high, *angles]

    for label, direction in [('왼쪽', 1), ('오른쪽', -1)]:
        edge = y + direction * 150.0
        outside = edge + direction * 30.0
        yield label + ' 접근', [x, outside, high, *angles]
        yield label + ' 하강', [x, outside, side, *angles]
        yield label + ' 밀기', [x, edge, side, *angles]
        yield label + ' 후퇴', [x, outside, side, *angles]
        yield label + ' 상승', [x, outside, high, *angles]

    for index, point in enumerate(points, start=1):
        pose = point['target_pose']
        hover = pose.copy()
        hover[2] += 15.0
        yield '측정 접근', hover
        yield f'측정 모사 {index}/{len(points)}', pose
        yield '측정 후 상승', hover
    yield '종료', [*pose[:2], high, *angles]


class MotionServer(Node):
    def __init__(self):
        super().__init__('motion_server')
        self.busy = Lock()
        self.plate_lock = Lock()
        self.plate_ready = Event()
        self.waiting_for_plate = False
        self.offsets = tuple(self.declare_parameter('pick_offsets_mm', list(PICK_OFFSETS_MM)).value)
        if (not self.offsets or not all(map(math.isfinite, self.offsets))
                or len(set(self.offsets)) != len(self.offsets)):
            raise ValueError('pick_offsets_mm에 중복 없는 유한한 X 오프셋을 입력하세요.')
        self.uncertain = False
        self.pick = self.declare_parameter('pick_xy', [350.0, -310.0]).value
        if len(self.pick) != 2:
            raise ValueError('pick_xy requires two coordinates in mm')
        prefix = '/dsr01/dsr_controller2/'
        self.system = self.create_client(GetRobotSystem, prefix + 'system/get_robot_system')
        self.joint = self.create_client(MoveJointx, prefix + 'motion/move_jointx')
        self.real = self.declare_parameter('real', False).value
        self.rg_ip = self.declare_parameter('rg2_ip', '').value
        self.unit = self.declare_parameter('rg2_unit', 65).value
        self.grip_force = self.declare_parameter('grip_force_n', GRIP_FORCE_N).value
        if not 3 <= self.grip_force <= 40:
            raise ValueError('RG2 grip_force_n 범위: 3~40 N')
        if self.real and (not self.rg_ip or not 1 <= self.unit <= 247):
            raise ValueError('rg2_ip 및 rg2_unit 확인 필요')
        self.position = self.create_client(GetCurrentPosx, prefix + 'aux_control/get_current_posx')
        self.fk = self.create_client(Fkin, prefix + 'motion/fkin')
        self.ik = self.create_client(Ikin, prefix + 'motion/ikin')
        self.line = self.create_client(MoveLine, prefix + 'motion/move_line')
        if self.real:
            self.create_service(Trigger, '~/plate_clear', self.plate_clear,
                                callback_group=ReentrantCallbackGroup())
            self.declare_parameter('taught_tcp', 'GripperDA_v1')
            self.declare_parameter('place_drop_mm', PREVIEW_DROP_MM)
            self.declare_parameter('release_tcp_z_mm', 0.0)
            self.declare_parameter('release_angle_deg', 25.0)
            self.create_service(Trigger, '~/check_path', self.check_path,
                                callback_group=ReentrantCallbackGroup())
            self.tcp_name = self.create_client(GetCurrentTcp, prefix + 'tcp/get_current_tcp')
            self.flange = self.create_client(
                GetCurrentToolFlangePosx, prefix + 'aux_control/get_current_tool_flange_posx')
            self.home = self.create_client(MoveHome, prefix + 'motion/move_home')
            self.state = self.create_client(GetRobotState, prefix + 'system/get_robot_state')
        else:
            self.home = self.create_client(MoveJoint, prefix + 'motion/move_joint')
        self.joints = self.create_client(GetCurrentPosj, prefix + 'aux_control/get_current_posj')
        self.create_service(Trigger, '~/run', self.run, callback_group=ReentrantCallbackGroup())
        self.create_service(Trigger, '~/grip_status', self.grip_status,
                            callback_group=ReentrantCallbackGroup())
        self.create_service(Trigger, '~/open_grip', self.open_grip,
                            callback_group=ReentrantCallbackGroup())
        self.create_service(Trigger, '~/test_grip', self.test_grip,
                            callback_group=ReentrantCallbackGroup())
        self.create_service(Trigger, '~/pick_align', self.pick_align,
                            callback_group=ReentrantCallbackGroup())
        self.get_logger().info(f'VR6 /motion_server/pick_align 대기 중 (real={self.real}, X={self.offsets})')

    def call_driver(self, client, request):
        if not client.wait_for_service(timeout_sec=3.0):
            raise RuntimeError(f'서비스 연결 실패: {client.srv_name}')
        try:
            result = client.call(request, timeout_sec=90.0)
            if result is None:
                raise TimeoutError
        except TimeoutError:
            self.uncertain = True
            raise RuntimeError('응답 시간 초과. 로봇 상태 확인 후 서버를 재시작하세요.')
        if not result.success:
            raise RuntimeError(f'명령 실패: {client.srv_name}')
        return result

    def check_mode(self):
        system = self.call_driver(self.system, GetRobotSystem.Request())
        if system.robot_system != (0 if self.real else 1):
            raise RuntimeError('컨트롤러 모드와 real 파라미터가 다릅니다.')

    def verify_pose(self, label, target):
        result = self.call_driver(self.position, GetCurrentPosx.Request(ref=0))
        if not result.task_pos_info:
            raise RuntimeError(f'{label}: TCP 위치 응답 누락')
        actual = result.task_pos_info[0].data[:6]
        distance, angle = pose_error(actual, target)
        if distance > 3.0 or angle > 3.0:
            raise RuntimeError(f'{label}: TCP 오차 {distance:.1f} mm, {angle:.1f}도')

    def verify_task_tcp(self, taught_tcp):
        active = self.call_driver(self.tcp_name, GetCurrentTcp.Request()).info.strip()
        if not taught_tcp or active != taught_tcp:
            raise RuntimeError(
                f'작업점 티칭 TCP 확인 필요: 현재={active}, taught_tcp={taught_tcp or "미지정"}')

    def forward_pose(self, joints):
        result = self.call_driver(self.fk, Fkin.Request(pos=list(joints), ref=0))
        return result.conv_posx

    def checked_path(self, taught_tcp):
        drop = self.get_parameter('place_drop_mm').value
        if not math.isfinite(drop) or not 0 < drop <= 150:
            raise RuntimeError('실물 배치 하강량 place_drop_mm 확인 필요 (0 초과 150 이하)')
        self.verify_task_tcp(taught_tcp)
        # Confirm both reference poses before applying a tool offset to the path.
        for label, joints, flange in (('홈', HOME_JOINTS, HOME_FLANGE),
                                      ('픽업', PICK_JOINTS, P['pick'])):
            distance, angle = pose_error(self.forward_pose(joints), gripper_tcp(flange))
            if distance > 3.0 or angle > 3.0:
                raise RuntimeError(f'{label} 공구 보정 불일치: {distance:.1f} mm, {angle:.1f}도')
        z = self.get_parameter('release_tcp_z_mm').value
        angle = self.get_parameter('release_angle_deg').value
        paths = [self.checked_steps(drop, offset, z or None, angle) for offset in self.offsets]
        target = next(p for label, p, _ in paths[0] if label == PLACE_STEP)
        source = '직접 지정' if z else '상공 TCP 기준 하강'
        self.get_logger().info(f'VR6 개방점 {source}, TCP Z={target[2]:.1f} mm, 바닥각={angle:.1f}도')
        return paths

    def checked_steps(self, drop, offset, z=None, angle=25.0):
        steps = []
        for label, pose, speed in plan(drop_mm=drop, offset_mm=offset, release_z=z, release_angle=angle):
            if speed:
                if self.real:
                    pose = gripper_tcp(pose)
                result = self.call_driver(self.ik, Ikin.Request(
                    pos=list(pose), sol_space=SOLUTION, ref=0))
                if not all(map(math.isfinite, result.conv_posj)):
                    raise RuntimeError(f'{label}: 역기구학 응답 오류')
                distance, angle = pose_error(self.forward_pose(result.conv_posj), pose)
                if distance > 3.0 or angle > 3.0:
                    raise RuntimeError(f'{label}: 역기구학 검증 실패 {distance:.1f} mm, {angle:.1f}도')
            steps.append((label, pose, speed))
        return steps

    def check_path(self, request, response):
        """Compute waypoint solutions without commanding the arm or gripper."""
        if not self.busy.acquire(blocking=False):
            return Trigger.Response(success=False, message='이미 실행 중입니다.')
        try:
            self.check_mode()
            paths = self.checked_path(self.get_parameter('taught_tcp').value.strip())
            count = sum(1 for path in paths for _, _, speed in path if speed)
            place = next(p for label, p, _ in paths[0] if label == PLACE_STEP)
            note = f'바닥각 {abs(place[4])-90:.1f}도, '
            response.message = f'{note}{len(paths)}개 쿠션, {count}개 목표점 계산 통과, 배치 TCP X={place[0]:.1f}, Z={place[2]:.1f} mm (간섭 미검증)'
            response.success = True
        except (RuntimeError, ValueError) as error:
            response.message = str(error)
        finally:
            self.busy.release()
        return response

    def execute_cycle(self, gripper, steps, taught_tcp):
        if self.real:
            self.verify_task_tcp(taught_tcp)

        last_pose = None
        holding = False
        first_move = True
        for label, target, speed in steps:
            self.check_mode()
            self.get_logger().info(f'{label}: {target}')
            if gripper and holding:
                flags, width = gripper.status()
                if flags & 3 != 2 or width < MIN_GRIP_WIDTH_MM:
                    raise RuntimeError(f'{label}: 파지 유지 미확인 ({width:.1f} mm)')
            if speed == 0:
                if gripper:
                    if holding and target == OPEN:
                        if last_pose is None:
                            raise RuntimeError('배치 위치 확인 전 개방 금지')
                        sleep(0.6)
                        self.verify_pose(PLACE_STEP, last_pose)
                        flags, width = gripper.status()
                        if flags & 3 != 2 or width < MIN_GRIP_WIDTH_MM:
                            raise RuntimeError('개방 직전 파지 유지 미확인')
                    gripper.set_width(target, grip_force_n=self.grip_force)
                    if holding and target == OPEN:
                        sleep(0.8)
                holding = target == CLOSE
                continue

            if self.real and label in (APPROACH_STEP, PLACE_STEP):
                current = self.call_driver(self.position, GetCurrentPosx.Request(ref=0))
                if not current.task_pos_info or len(current.task_pos_info[0].data) < 7:
                    raise RuntimeError('배치 상공 관절 구성 확인 불가')
                if current.task_pos_info[0].data[6] != SOLUTION:
                    raise RuntimeError('배치 상공 관절 구성과 목표 구성 불일치')
            if first_move:
                velocity = 10.0
                self.call_driver(self.joint, MoveJointx.Request(
                    pos=list(target), sol=SOLUTION, vel=velocity, acc=2.0 * velocity))
                first_move = False
            else:
                self.call_driver(self.line, MoveLine.Request(
                    pos=list(target), ref=0, vel=[float(speed), 10.0], acc=[30.0, 20.0]))
            self.verify_pose(label, target)
            last_pose = target if label == PLACE_STEP else None

    def verify_home(self):
        actual = self.call_driver(self.joints, GetCurrentPosj.Request()).pos
        for index, (angle, target) in enumerate(zip(actual, HOME_JOINTS), start=1):
            if not math.isfinite(angle) or abs(angle - target) > 1.0:
                raise RuntimeError(f'홈 J{index} 오차: 현재 {angle:.2f}°, 목표 {target:.2f}°')
        if self.real:
            flange = self.call_driver(self.flange, GetCurrentToolFlangePosx.Request(ref=0))
            distance, angle = pose_error(flange.pos, HOME_FLANGE)
            if distance > 3.0 or angle > 3.0:
                raise RuntimeError(f'홈 플랜지 오차 {distance:.1f} mm, {angle:.1f}도')
            self.get_logger().info('홈 관절각 및 BASE 플랜지 확인 완료')
        else:
            self.verify_pose('홈', HOME_FLANGE)

    def wait_for_home(self):
        # MoveHome may acknowledge before homing starts, even at the target pose.
        deadline = monotonic() + 90.0
        started = False
        while monotonic() < deadline:
            state = self.call_driver(self.state, GetRobotState.Request()).robot_state
            if state in (2, 7):  # MOVING or HOMMING
                started = True
            elif state == 1:  # STANDBY
                if started:
                    return
            else:
                raise RuntimeError(f'홈 이동 중 로봇 상태 이상: {state}')
            sleep(0.1)
        raise RuntimeError('홈 이동 시작 및 대기 상태 복귀를 확인하지 못했습니다.')

    def move_home(self):
        self.check_mode()
        self.get_logger().info('티칭한 홈으로 이동 중')
        if self.real:
            if self.call_driver(self.state, GetRobotState.Request()).robot_state != 1:
                raise RuntimeError('홈 명령 전 로봇 대기 상태 확인 필요')
            joints = self.call_driver(self.joints, GetCurrentPosj.Request()).pos
            if not all(map(math.isfinite, joints)):
                raise RuntimeError('홈 이동 전 관절각 응답 오류')
            if all(abs(a - b) <= 1.0 for a, b in zip(joints, HOME_JOINTS)):
                self.verify_home()
                return
            result = self.call_driver(self.home, MoveHome.Request(target=1))
            if result.res != 0:
                raise RuntimeError(f'사용자 홈 이동 실패: {result.res}')
            self.wait_for_home()
        else:
            self.call_driver(self.home, MoveJoint.Request(
                pos=list(HOME_JOINTS), vel=10.0, acc=20.0))
        self.verify_home()

    def test_grip(self, request, response):
        """Close an open RG2 at its current location without moving the arm."""
        return self.gripper_request(response, CLOSE)

    def grip_status(self, request, response):
        return self.gripper_request(response, None)

    def open_grip(self, request, response):
        return self.gripper_request(response, OPEN)

    def gripper_request(self, response, target):
        if not self.busy.acquire(blocking=False):
            return Trigger.Response(success=False, message='이미 실행 중입니다.')
        try:
            if not self.real or (target is not None and self.uncertain):
                raise RuntimeError('실물 모드 및 장치 상태 확인 필요')
            self.check_mode()
            if target is not None:
                if self.call_driver(self.state, GetRobotState.Request()).robot_state != 1:
                    raise RuntimeError('로봇 대기 상태 확인 필요')
            with socket.create_connection((self.rg_ip, 502), timeout=2) as stream:
                gripper = RG2(stream, self.unit)
                if target is None:
                    flags, width = gripper.status()
                    response.message = (
                        f'폭 {width:.1f} mm, 동작 중={bool(flags & 1)}, '
                        f'파지 감지={bool(flags & 2)}, 파지 설정 {self.grip_force} N')
                elif target == OPEN:
                    width = gripper.set_width(OPEN)
                    response.message = f'개방 완료: {width:.1f} mm'
                else:
                    width = gripper.set_width(CLOSE, grip_force_n=self.grip_force)
                    response.message = f'파지 감지: 설정 {self.grip_force} N, 측정 {width:.1f} mm'
            response.success = True
        except (RuntimeError, OSError, ValueError) as error:
            response.message = str(error)
            self.get_logger().error(response.message)
        finally:
            self.busy.release()
        return response

    def plate_clear(self, request, response):
        """Accept one operator confirmation only while stopped between cushions."""
        with self.plate_lock:
            if not self.waiting_for_plate or self.plate_ready.is_set():
                response.message = '현재 배치판 확인 대기 중이 아닙니다.'
                return response
            self.plate_ready.set()
        response.success = True
        response.message = '배치판 비움 확인 접수'
        return response

    def wait_for_plate(self):
        with self.plate_lock:
            self.plate_ready.clear()
            self.waiting_for_plate = True
        try:
            self.get_logger().info('홈 대기: 판을 비우고 작업 영역에서 나온 후 /motion_server/plate_clear 호출')
            deadline = monotonic() + 300.0
            while not self.plate_ready.wait(0.25):
                if not rclpy.ok() or monotonic() >= deadline:
                    raise RuntimeError('배치판 확인 대기 종료. 다음 쿠션 작업 중단')
        finally:
            with self.plate_lock:
                self.waiting_for_plate = False
        self.check_mode()
        if self.call_driver(self.state, GetRobotState.Request()).robot_state != 1:
            raise RuntimeError('다음 픽업 전 로봇 대기 상태 확인 필요')
        self.verify_home()

    def pick_align(self, request, response):
        if not self.busy.acquire(blocking=False):
            return Trigger.Response(success=False, message='이미 실행 중입니다.')
        cycle_started = False
        try:
            if self.uncertain:
                raise RuntimeError('로봇 상태 확인 후 서버를 재시작하세요.')
            clients = [self.system, self.line, self.position, self.home, self.joints, self.joint,
                       self.fk, self.ik]
            if self.real:
                clients.extend([self.flange, self.tcp_name, self.state])
            deadline = monotonic() + 20.0
            for client in clients:
                if not client.wait_for_service(timeout_sec=max(0.0, deadline - monotonic())):
                    raise RuntimeError(f'서비스 연결 실패: {client.srv_name}')
            self.check_mode()
            taught_tcp = self.get_parameter('taught_tcp').value.strip() if self.real else None
            paths = (self.checked_path(taught_tcp) if self.real else
                     [self.checked_steps(PREVIEW_DROP_MM, offset) for offset in self.offsets])
            if self.real:
                if self.call_driver(self.state, GetRobotState.Request()).robot_state != 1:
                    raise RuntimeError('로봇 대기 상태 확인 필요')
            for index, steps in enumerate(paths, start=1):
                if index > 1 and self.real:
                    self.wait_for_plate()
                connection = (socket.create_connection((self.rg_ip, 502), timeout=2)
                              if self.real else nullcontext())
                with connection as stream:
                    gripper = RG2(stream, self.unit) if self.real else None
                    if gripper:
                        flags, width = gripper.status()
                        if flags & 3 or width < OPEN - 2:
                            raise RuntimeError(f'픽업 전 RG2 개방 필요: {width:.1f} mm, 상태=0x{flags:04x}')
                    cycle_started = True
                    if index == 1:
                        self.move_home()
                    self.get_logger().info(f'쿠션 {index}/{len(paths)} 처리 시작')
                    self.execute_cycle(gripper, steps, taught_tcp)
                self.move_home()
            response.success = True
            response.message = f'쿠션 {len(paths)}개 정렬 및 홈 복귀 완료'
        except (RuntimeError, OSError, ValueError) as error:
            self.uncertain = self.uncertain or (cycle_started and self.real)
            response.message = str(error)
            self.get_logger().error(response.message)
        finally:
            self.busy.release()
        return response

    def run(self, request, response):
        if not self.busy.acquire(blocking=False):
            return Trigger.Response(success=False, message='이미 실행 중입니다.')
        try:
            if self.uncertain:
                raise RuntimeError('응답 시간 초과 후 재시작이 필요합니다.')
            if self.real:
                raise RuntimeError('가상 컨트롤러에서만 실행 가능합니다.')
            self.move_home()
            for index, (label, pose) in enumerate(cushion_path(DEFAULTS, self.pick)):
                mode = self.call_driver(self.system, GetRobotSystem.Request())
                if mode.robot_system != 1:
                    raise RuntimeError('가상 컨트롤러에서만 실행 가능합니다.')
                self.get_logger().info(f'{label} {pose[:3]}')
                if index == 0:
                    self.call_driver(self.joint, MoveJointx.Request(
                        pos=pose, sol=2, vel=30.0, acc=50.0))
                else:
                    self.call_driver(self.line, MoveLine.Request(
                        pos=pose, vel=[100.0, 30.0], acc=[200.0, 60.0]))
            self.move_home()
            response.success = True
            response.message = '측정 경로 모사 및 사용자 홈 복귀 완료'
        except RuntimeError as error:
            response.message = str(error)
            self.get_logger().error(response.message)
        finally:
            self.busy.release()
        return response


def main(args=None):
    rclpy.init(args=args)
    node = MotionServer()
    executor = MultiThreadedExecutor(num_threads=3)
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        executor.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()
