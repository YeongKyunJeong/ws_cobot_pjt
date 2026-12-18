"""Run one VR19 slot per task_manager goal, sharing the motion lock."""
import socket
from time import monotonic, sleep

from .grip_weight import WeightFault
from dsr_msgs2.srv import GetRobotState
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from seat_interfaces.action import Load

from .motion_server_VR19 import OPEN, RG2, PLACE_STEP


class LoadServer:
    def __init__(self, node):
        self.node = node
        self.action = ActionServer(
            node, Load, '/motion/load', self.execute,
            callback_group=ReentrantCallbackGroup(), goal_callback=self.goal,
            cancel_callback=lambda _: CancelResponse.ACCEPT)

    def goal(self, request):
        n = self.node
        if n.uncertain or n.busy.locked() or not 1 <= request.slot <= len(n.offsets):
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def execute(self, handle):
        n = self.node
        result = Load.Result(code=Load.Result.FAIL)
        if not n.busy.acquire(False):
            handle.abort()
            result.message = '로봇 사용 중'
            return result
        pose = f'load_{handle.request.slot}'
        started = False
        try:
            if n.uncertain:
                raise RuntimeError('로봇 상태 확인 필요')
            with n.cycle_lock:
                n.cancel_requested.clear()
                n.cycle_active = True

            def report(stage):
                handle.publish_feedback(Load.Feedback(stage=stage))

            def progress(label):
                n.unload.running(handle)
                stage = {'RG2 열기': 'pick', '수직 인양 (+Z 70 mm)': 'carry',
                         PLACE_STEP: 'place', '정렬용 닫기': 'align'}.get(label)
                if stage:
                    report(stage)

            load_start = monotonic()
            report('slot_check')
            # State is published at 5 Hz, the goal may arrive first.
            deadline = monotonic() + 1.5
            while monotonic() < deadline:
                cell = n.unload.cell
                if cell and cell[1].item_id == handle.request.item_id:
                    break
                if handle.is_cancel_requested:
                    raise RuntimeError('투입 취소')
                n.check_cancel()
                sleep(0.025)
            scale = n.unload.running(handle)
            if n.unload.cell[1].slot != handle.request.slot:
                raise RuntimeError('투입대 칸 불일치')
            n.check_mode()
            tcp = n.get_parameter('taught_tcp').value.strip()
            offset = n.offsets[handle.request.slot-1]
            steps, = n.checked_path(tcp, offsets=(offset,))
            baseline = n.weight.prepare(pose)
            n.verify_home()
            if n.call_driver(n.state, GetRobotState.Request()).robot_state != 1:
                raise RuntimeError('로봇 대기 상태 확인 필요')
            with socket.create_connection((n.rg_ip, 502), timeout=5) as stream:
                grip = RG2(stream, n.unit)
                grip.before_write = lambda: n.unload.running(handle)
                flags, width = grip.status()
                if flags & 3 or width < OPEN - 2:
                    raise RuntimeError('투입 전 빈 그리퍼 96mm 개방 필요')
                n.unload.running(handle)
                started = True
                n.execute_cycle(
                    grip, steps, tcp, scale=scale, progress=progress,
                    after_lift=lambda: n.weight.check(
                        pose, baseline, lambda: n.unload.running(handle)))
            n.unload.running(handle)
            report('home')
            n.move_home()
            n.unload.running(handle)
            n.get_logger().info(
                f'Load 완료 slot={handle.request.slot} UI={scale:.0%} '
                f'소요={monotonic() - load_start:.2f}초')
            handle.succeed()
            result.code = Load.Result.OK
            result.message = '정렬 및 홈 복귀 완료'
        except Exception as exc:
            if started and isinstance(exc, WeightFault):
                n.weight.trip(handle.request.item_id, pose, exc)
            if started:
                n.uncertain = True
            result.message = str(exc)
            n.get_logger().error(result.message)
            if handle.is_cancel_requested:
                handle.canceled()
            else:
                handle.abort()
        finally:
            with n.cycle_lock:
                n.cycle_active = False
                n.cancel_requested.clear()
            n.busy.release()
        return result
