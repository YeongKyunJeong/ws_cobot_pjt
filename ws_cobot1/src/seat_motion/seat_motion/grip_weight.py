"""Stationary lift check using the same RT frames as seat inspection."""
import json
from collections import deque
import math
from pathlib import Path
from statistics import median
from time import monotonic, sleep, time

from ament_index_python.packages import get_package_share_directory
from dsr_msgs2.srv import GetCurrentPosx, GetRobotState
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.qos import QoSProfile, ReliabilityPolicy
from seat_interfaces.msg import Alarm, CellState
from std_msgs.msg import Float64MultiArray
from std_srvs.srv import Trigger

LOCAL_PATH = '~/.ros_cobot_real/grip_weight.json'


def calibration_source(path):
    local = Path(path).expanduser()
    if path == LOCAL_PATH and not local.exists() and not local.is_symlink():
        return Path(get_package_share_directory('seat_motion')) / 'config' / 'grip_weight.json'
    return local


TOPIC = '/rt_topic/seat_probe'
POSES = ('load_1', 'load_2', 'unload')
REF_G = 120             # the calibration weight (ref120_n)
MIN_G = 80              # 12-18: pass mark. Held cushions read 104.8-140 g (unload low,
                        # off-centre), empty ~6 g: 80 g keeps a wide margin both ways
MAX_AGE = .15
SETTLE_MAX_S = 2.2      # 12-18: stop sliding the window after this (3 s limit)


class WeightFault(RuntimeError):
    pass


def calibration(path, pose):
    try:
        entry = json.loads(Path(path).expanduser().read_text())[pose]
        empty, ref = entry['empty_n'], entry['ref120_n']
        if (pose not in POSES or any(type(v) not in (float, int) or
                not math.isfinite(v) for v in (empty, ref))
                or not .8 <= abs(ref - empty) <= 1.55):
            raise ValueError('빈 그리퍼와 120g 기준의 Fz 차이 확인 필요')
        return empty, ref
    except (OSError, KeyError, ValueError, TypeError, OverflowError) as exc:
        raise WeightFault(f'{pose} 하중 보정 필요 ({path}) {exc}') from exc


def judge(fz, empty, ref):
    # Preserve direction. An upward contact must not look like a payload.
    grams = REF_G * ((fz - empty) / (ref - empty))
    if not math.isfinite(grams) or grams < MIN_G:
        raise WeightFault(f'추정 {grams:.2f} g, 기준 {MIN_G} g 미달 (Fz {fz:.3f} N)')
    return grams


class GripWeight:
    def __init__(self, node):
        self.node = node
        self.path = node.declare_parameter(
            'weight_calibration', LOCAL_PATH).value
        node.get_logger().info(f'하중 보정 파일 {calibration_source(self.path)}')
        self.frame = None
        self.sub = node.create_subscription(
            Float64MultiArray, TOPIC, self.receive,
            QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT),
            callback_group=MutuallyExclusiveCallbackGroup())
        self.fault = node.create_publisher(Alarm, '/motion/weight_fault', 10)
        self.stop = node.create_client(Trigger, '/cell/emergency_stop')
        node.create_service(Trigger, '~/sample_lift_fz', self.sample_service,
                            callback_group=MutuallyExclusiveCallbackGroup())

        node.create_service(Trigger, '~/check_weight_ready', self.ready,
                            callback_group=MutuallyExclusiveCallbackGroup())

    def ready(self, req, res):
        try:
            for pose in POSES:
                calibration(calibration_source(self.path), pose)
            first = self.wait_fresh()[0]
            sleep(.05)
            self.wait_fresh(first)
            res.success = True
            res.message = '세 자세 보정 및 Fz 수신 확인'
        except WeightFault as exc:
            res.message = str(exc)
        return res

    def receive(self, msg):
        self.frame = tuple(msg.data)

    def fresh(self, previous=0.):
        frame = self.frame
        if (not frame or len(frame) != 3 or not all(map(math.isfinite, frame))
                or not 0 <= time() - frame[0] <= MAX_AGE or frame[0] <= previous):
            raise WeightFault(f'{TOPIC} 최신 Fz 데이터 없음 또는 유효하지 않음')
        return frame

    def wait_fresh(self, previous=0.):
        # Allow DDS scheduling jitter without relaxing the age or ordering checks.
        deadline = monotonic() + MAX_AGE
        while True:
            try:
                return self.fresh(previous)
            except WeightFault:
                if monotonic() >= deadline:
                    frame = self.frame
                    if not frame or len(frame) != 3 or not all(map(math.isfinite, frame)):
                        raise WeightFault(f'{TOPIC} 프레임 누락 또는 형식 오류') from None
                    raise WeightFault(
                        f'{TOPIC} 새 프레임 대기 초과, 지연 {(time()-frame[0])*1000:.1f} ms, '
                        f'이전 대비 {(frame[0]-previous)*1000:.1f} ms'
                        if previous else f'{TOPIC} 수신 지연 {(time()-frame[0])*1000:.1f} ms'
                    ) from None
                sleep(.005)

    def prepare(self, pose):
        baseline = calibration(calibration_source(self.path), pose)
        if pose != 'unload':
            calibration(calibration_source(self.path), 'unload')
        self.fresh()
        return baseline

    def sample(self, running):
        n = self.node

        def idle():
            try:
                reply = n.state.call(GetRobotState.Request(), timeout_sec=1.)
                if not reply or not reply.success:
                    raise RuntimeError('상태 응답 없음')
                state = reply.robot_state
            except Exception as exc:
                raise WeightFault('로봇 정지 상태 조회 실패') from exc
            if state != 1:
                raise WeightFault('인양 후 로봇 정지 미확인')

        running()
        idle()
        sleep(.30)
        start = time()
        stamp = start
        # 12-18: a sliding window of the last 10 frames. The cell lifts faster
        # than the 80 % calibration and the cushion swung +-0.3 N for ~1 s after the
        # stop (12-18 11:56 run, Fz range 0.585 N): wait until one window is steady,
        # up to the same 3 s limit. Same limits; a steady first window is unchanged.
        window = deque(maxlen=10)
        while True:
            sleep(.05)
            running()
            stamp, height, force = self.wait_fresh(stamp)
            window.append((stamp, height, force))
            if len(window) < 10:
                continue
            z = [w[1] for w in window]
            forces = [w[2] for w in window]
            if ((stamp - window[0][0] >= .40 and max(z) - min(z) <= .5
                    and max(forces) - min(forces) <= .50) or time() - start > SETTLE_MAX_S):
                break
        first = window[0][0]
        idle()
        running()
        if (time() - start > 3.0 or stamp - first < .40 or time() - stamp > MAX_AGE
                or max(z) - min(z) > .5 or max(forces) - min(forces) > .50):
            raise WeightFault(f'인양 측정 불안정 · Z 편차 {max(z)-min(z):.3f} mm, '
                              f'Fz 편차 {max(forces)-min(forces):.3f} N, '
                              f'경과 {time()-start:.3f}초, 표본 구간 {stamp-first:.3f}초, '
                              f'마지막 수신 지연 {time()-stamp:.3f}초')
        return median(forces)

    def check(self, pose, baseline, running):
        fz = self.sample(running)
        grams = judge(fz, *baseline)
        self.node.get_logger().info(f'{pose} 인양 하중 {grams:.2f} g (Fz {fz:.3f} N)')

    def lift_pose(self):
        from .motion_server_VR19 import gripper_tcp, LIFT_STEP, plan, pose_error
        from .unload.path import POINTS

        n = self.node
        n.verify_task_tcp(n.get_parameter('taught_tcp').value.strip())
        actual = n.call_driver(n.position, GetCurrentPosx.Request(ref=0))
        xyzabc = actual.task_pos_info[0].data[:6]
        targets = {'unload': POINTS['lift'][0]}
        for i, offset in enumerate(n.offsets[:2], 1):
            targets[f'load_{i}'] = next(gripper_tcp(p) for label, p, _ in
                                        plan(offset_mm=offset) if label == LIFT_STEP)
        if len(xyzabc) == 6 and all(map(math.isfinite, xyzabc)):
            for name, target in targets.items():
                mm, deg = pose_error(xyzabc, target)
                if mm <= 3 and deg <= 3:
                    return name
        raise WeightFault('지정된 투입 또는 분류 인양 자세에서만 보정 가능')

    def sample_service(self, req, res):
        if not self.node.busy.acquire(False):
            res.message = '로봇 사용 중'
            return res
        try:
            pose = self.lift_pose()
            value = self.sample(lambda: None)
            if self.lift_pose() != pose:
                raise WeightFault('보정 중 자세 변경')
            res.message = f'{pose} Fz {value:.6f} N'
            res.success = True
        except Exception as exc:
            res.message = str(exc)
        finally:
            self.node.busy.release()
        return res

    def trip(self, item, pose, exc):
        n = self.node
        n.uncertain = True
        reason = f'인양 하중 오류 [{pose}] {exc}'
        n.get_logger().error(reason)
        try:
            self.fault.publish(Alarm(item_id=item, code='EX-13', level=Alarm.ERROR,
                                     message=reason, stamp=n.get_clock().now().to_msg()))
            deadline = monotonic() + 1.
            while monotonic() < deadline:
                if n.unload.cell and n.unload.cell[1].state == CellState.ESTOP:
                    return
                sleep(.02)
            # Older task_manager or missing state feedback.
            if self.stop.service_is_ready() and self.stop.call(
                    Trigger.Request(), timeout_sec=1.).success:
                return
        except Exception as error:
            n.get_logger().error(str(error))
        n.get_logger().error('UI ESTOP 응답 없음. 모션 차단 유지, 현장 확인 필요')
