"""
/motion/mark: draw the marks with marking.py (steps 7 to 9).

A node of its own: DSR_ROBOT2 needs a node that no executor spins
(dsr_node), so marking cannot live inside motion_server. task_manager sends
Mark only between Inspect and Unload, so the two never move the robot at once.

- speed: CellState.speed_pct when the goal starts.
- pause / emergency stop: task_manager cancels the goal; /cell/state says
  which one (ESTOP = stop in place, otherwise lift the pen and keep it).
- result: marks with drawn filled, the measured pen tip length, ok.
"""
import os
import threading

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from seat_interfaces.action import Mark as MarkAction
from seat_interfaces.msg import CellState

from .gripper import Gripper
from .marking import init_dsr, Marking, Stopped
from .marking_log import MarkingLog


def load_surface(item_id):
    """
    Return the inspection's absolute contact heights of this item, or None.

    12-18: from the newest dense judge file in $SCAN_DIR (cell_run.sh sets
    it): [(x, y, contact_z)]. None: marking starts from its fixed height.
    """
    import glob
    import json
    folder = os.environ.get('SCAN_DIR')
    if not folder:
        return None
    files = sorted(glob.glob(os.path.join(folder, f'dense_*_item{int(item_id)}_judge.json')))
    if not files:
        return None
    try:
        points = json.load(open(files[-1]))['points']
        out = [(p['x'], p['y'], p['contact']) for p in points
               if p.get('valid') and p.get('contact') is not None]
        return out or None
    except Exception:
        return None


class MarkServer:
    def __init__(self, node, marking):
        self.node = node
        self.marking = marking
        self.cell = None
        self.busy = threading.Lock()
        group = ReentrantCallbackGroup()
        node.create_subscription(CellState, '/cell/state', self._on_cell,
                                 qos_profile_sensor_data, callback_group=group)
        self.action = ActionServer(
            node, MarkAction, '/motion/mark', self.execute, callback_group=group,
            goal_callback=self.goal, cancel_callback=lambda _: CancelResponse.ACCEPT)

    def _on_cell(self, msg):
        self.cell = msg

    def goal(self, request):
        return GoalResponse.REJECT if self.busy.locked() else GoalResponse.ACCEPT

    def speed(self):
        pct = self.cell.speed_pct if self.cell is not None else 0
        return pct if 1 <= pct <= 100 else 50

    def execute(self, handle):
        result = MarkAction.Result(marks=list(handle.request.marks))
        if not self.busy.acquire(False):
            handle.abort()
            return result

        def should_stop():
            if self.cell is not None and self.cell.state == CellState.ESTOP:
                return 'estop'
            if handle.is_cancel_requested or (
                    self.cell is not None and self.cell.state == CellState.PAUSED):
                return 'pause'
            return None

        def feedback(index, force):
            handle.publish_feedback(MarkAction.Feedback(index=index, force_n=float(force)))

        surface = load_surface(handle.request.item_id)
        try:
            marks, tip, ok = self.marking.run(
                list(handle.request.marks), feedback=feedback, should_stop=should_stop,
                note=f'item {handle.request.item_id}', speed_pct=self.speed(),
                **({'surface': surface} if surface else {}))
            result.marks, result.ok = list(marks), bool(ok)
            result.pen_tip_z_mm = float(tip) if tip is not None else float('nan')
            handle.succeed()
        except Stopped as e:
            self.node.get_logger().warning(f'표시 멈춤: {e}')
            if handle.is_cancel_requested:
                handle.canceled()
            else:
                handle.abort()
        except Exception as e:          # MarkingError or a robot call
            self.node.get_logger().error(f'표시 실패: {e}')
            handle.abort()
        finally:
            self.busy.release()
        return result


def main(args=None):
    rclpy.init(args=args)
    node = rclpy.create_node('mark_server')
    virtual = node.declare_parameter('virtual', False).value
    dsr_node = rclpy.create_node('mark_server_dsr', namespace='dsr01')    # never spun
    ex = MultiThreadedExecutor(num_threads=3)
    ex.add_node(node)
    try:
        dr = init_dsr(dsr_node)
        marking = Marking(dr, dsr_node, Gripper(node, virtual=virtual),
                          settings={'virtual_touch': virtual}, logger=MarkingLog(),
                          log=node.get_logger().info)
        MarkServer(node, marking)
        node.get_logger().info('/motion/mark 대기 중' + (' (virtual)' if virtual else ''))
        ex.spin()
    except KeyboardInterrupt:
        pass
    finally:
        ex.shutdown()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
