"""
/inspection/inspect: one gripper scan per goal, graded, robot back home.

Wraps the same scan inspection_node runs on its own (RG2 tip, PRESS27 then
CHECK9), so the measuring itself is unchanged:

1. checks (robot standing still, no compliance), close the RG2 to the scan width
2. save_scan: PRESS27 -> CHECK9; every point also goes to /inspection/point
3. /motion/home (motion_server: lift, home, confirm), open the RG2 to 96 mm
   (also after a failed scan; ok=False then, so the sheet goes to MANUAL)
4. grading.grade() -> Inspect.Result

Feedback stage: press27 / check9 / home; detail = progress line for the HMI.
Cancel (pause or emergency stop from task_manager): the next robot call raises,
the scan stops the robot where it is and the goal ends canceled. The robot is
not sent home: on reset task_manager sends /motion/home.
"""
import math
from threading import Event, Lock, Thread

import rclpy
from rclpy.action import ActionClient, ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor, SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from seat_interfaces.action import Home, Inspect
from seat_interfaces.msg import CellState, MeasurePoint
from seat_motion.gripper import Gripper, MAX_WIDTH_MM

from .bands import validate_bands
from .dsr_driver import DsrDriver
from .grading import grade
from .indenter import read_pickup_settings
from .parameters import DEFAULTS
from .rt_probe import ProbeStream
from .scan import measurement_points, save_scan
from .settings import read_settings

OPEN_MM = 96.0              # Load wants the empty RG2 open (>= 94 mm)


class Stop(Exception):
    """Pause or emergency stop while scanning."""


def read_scan_settings(node):
    settings = read_settings(node, validate_motion=True)
    settings.update(read_pickup_settings(node))
    for name in ('gripper_scan_width_mm',):
        settings[name] = node.declare_parameter(name, DEFAULTS[name]).value
    settings.update(execute=True, gripper_scan=True, use_indenter=False, force_test=False)
    # A point that fails (not on a force limit) is pressed once more before the scan stops.
    settings['point_retries'] = node.declare_parameter('point_retries', 1).value
    if settings['point_retries'] not in (0, 1, 2):
        raise ValueError('point_retries must be 0, 1 or 2')
    if not settings['gripper_check9']:
        raise ValueError('inspect_server needs gripper_check9 (PRESS27 -> CHECK9)')
    validate_bands(settings)
    if not 0 <= settings['gripper_scan_width_mm'] <= MAX_WIDTH_MM:
        raise ValueError('Invalid RG2 scan width')
    return settings


class RtProbe:
    """
    /rt_topic/seat_probe on its own node and thread, made once.

    On the robot the 4-thread main executor delivered it with pauses up to
    ~0.8 s (frames lost, then 'stale RT data'); a new DsrDriver per sheet also
    added one more 100 Hz subscription each time.
    """

    def __init__(self, settings):
        # Its own context = its own DDS participant and receive threads. With the
        # shared one, the stream still stopped for ~1 s mid-stroke on the robot
        # while the bag recorder got every frame.
        self.context = rclpy.Context()
        rclpy.init(context=self.context)
        self.node = Node('inspect_server_rt', context=self.context)
        self.executor = SingleThreadedExecutor(context=self.context)
        self.executor.add_node(self.node)
        self.stream = ProbeStream(self.node, settings)
        self.thread = Thread(target=self._spin, daemon=True)
        self.thread.start()

    def _spin(self):
        try:
            self.executor.spin()
        except Exception:           # context shut down at exit
            pass

    def close(self):
        self.executor.shutdown()
        self.thread.join(2.0)
        self.node.destroy_node()
        rclpy.try_shutdown(context=self.context)

    def attach(self, driver):
        """Swap the driver's own stream for this one, cleared for a new scan."""
        if driver.probe_stream is None:
            return
        driver.node.destroy_subscription(driver.probe_stream.subscription)
        with self.stream.changed:
            self.stream.frames.clear()
            self.stream.error = None
            self.stream.last_stamp = None
        driver.probe_stream = self.stream


class InspectServer:
    def __init__(self, node, settings, gripper, rt=None):
        self.node = node
        self.rt = rt
        self.settings = settings
        self.gripper = gripper
        self.cell = None
        self.busy = Lock()
        group = ReentrantCallbackGroup()
        node.create_subscription(CellState, '/cell/state', self._on_cell,
                                 qos_profile_sensor_data, callback_group=group)
        self.home = ActionClient(node, Home, '/motion/home', callback_group=group)
        self.action = ActionServer(
            node, Inspect, '/inspection/inspect', self.execute, callback_group=group,
            goal_callback=self.goal, cancel_callback=lambda _: CancelResponse.ACCEPT)

    def _on_cell(self, msg):
        self.cell = msg

    def goal(self, request):
        return GoalResponse.REJECT if self.busy.locked() else GoalResponse.ACCEPT

    def execute(self, handle):
        result = Inspect.Result(ok=False)
        if not self.busy.acquire(False):
            handle.abort()
            return result
        item = handle.request.item_id
        settings = dict(self.settings, item_id=item)
        count = {'n': 0}

        def interrupted():
            if handle.is_cancel_requested or (
                    self.cell is not None and self.cell.state == CellState.ESTOP):
                raise Stop('검사 중단 (일시정지 또는 비상정지)')

        def feedback(stage, detail):
            handle.publish_feedback(Inspect.Feedback(
                stage=stage, points_done=count['n'], detail=detail))

        def on_point(point):
            count['n'] += 1
            if point['kind'] == MeasurePoint.PRESS27:
                feedback('press27', f"PRESS27 {point['point_idx']}/27")
            else:
                feedback('check9', f"CHECK9 #{point.get('parent_idx')} "
                         f"({point['x_mm']:.0f},{point['y_mm']:.1f})")

        try:
            driver = DsrDriver(self.node, settings, check_interrupt=interrupted)
            rt = getattr(self, 'rt', None)
            if rt is not None:
                rt.attach(driver)
            driver.wait_until_ready()
            if not self.gripper.ready():
                raise RuntimeError('RG2 driver unavailable')
            if (driver.compliance_active or driver.robot_state() != 1
                    or driver.request('motion/check_motion').status != 0):
                raise RuntimeError('Direct scan requires stationary position control')
            driver.pickup_tcp_pose()
            feedback('press27', '측정 시작')
            self.gripper.move(settings['gripper_scan_width_mm'])
            scan = save_scan(self.node, settings, measurement_points(settings, item),
                             driver=driver, on_point=on_point)
            feedback('home', '홈 복귀')
            self.go_home()
            self.gripper.move(OPEN_MM)
            judged = grade(scan.get('analysis'), scan.get('check9_regions') or [],
                           settings, scan['points'])
            reasons = judged.pop('reasons')
            for key, value in judged.items():
                setattr(result, key, value)
            result.ok = True
            result.note = ', '.join(reasons)
            self.node.get_logger().info(f'item {item}: grade {result.grade} {result.note}')
            handle.succeed()
        except Exception as exc:        # Stop, a failed robot call or an incomplete scan
            result.note = str(exc) or type(exc).__name__
            self.node.get_logger().error(f'검사 실패: {result.note}')
            if handle.is_cancel_requested:
                handle.canceled()
            elif isinstance(exc, Stop) or not self.recover():
                handle.abort()          # robot not confirmed home: task_manager stops the cell
            else:
                handle.succeed()        # home again, ok=False: the sheet goes to MANUAL
        finally:
            self.busy.release()
        return result

    def recover(self):
        """After a failed scan: home and open the RG2. True if that worked."""
        try:
            self.go_home()
            self.gripper.move(OPEN_MM)
            return True
        except Exception as exc:
            self.node.get_logger().error(f'검사 실패 후 홈 복귀 실패: {exc}')
            return False

    def go_home(self):
        if not self.home.wait_for_server(timeout_sec=5.0):
            raise RuntimeError('/motion/home 응답 없음')
        done = Event()
        sent = self.home.send_goal_async(Home.Goal())
        sent.add_done_callback(lambda _: done.set())
        if not done.wait(10.0) or not sent.result().accepted:
            raise RuntimeError('/motion/home goal 거절')
        done.clear()
        res = sent.result().get_result_async()
        res.add_done_callback(lambda _: done.set())
        if not done.wait(120.0) or not res.result().result.ok:
            msg = res.result().result.message if res.done() else '시간 초과'
            raise RuntimeError(f'홈 복귀 실패: {msg}')


def main(args=None):
    rclpy.init(args=args)
    node = Node('inspect_server')
    ex = MultiThreadedExecutor(num_threads=4)
    ex.add_node(node)
    rt = None
    try:
        settings = read_scan_settings(node)
        group = ReentrantCallbackGroup()
        rt = RtProbe(settings)
        InspectServer(node, settings, Gripper(node, callback_group=group), rt)
        board = settings.get('board_z_mm')
        node.get_logger().info('/inspection/inspect 대기 중' + (
            '' if board is not None and math.isfinite(board) else ' (board_z_mm 없음: 두께 NaN)'))
        ex.spin()
    except KeyboardInterrupt:
        pass
    finally:
        if rt is not None:
            rt.close()
        ex.shutdown()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
