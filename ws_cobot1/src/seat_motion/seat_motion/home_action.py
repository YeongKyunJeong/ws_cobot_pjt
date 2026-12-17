"""
/motion/home: lift, go home, confirm home, then clear the motion server's uncertain state.

task_manager sends it on reset, after the operator has put the sheet, pen and
tools back. It runs inside motion_server (same busy lock as Load and Unload),
so a confirmed home is what lets the next Load start again without restarting
the server.

1. lift: if not at home and the TCP is below lift_z_mm, move straight up to it.
2. move: the same home move Load and Unload use (MotionServer.move_home).
3. verify_home (joints within 1 degree of HOME_JOINTS).
4. real robot: open the RG2 to 96 mm (Load starts only with the empty RG2 open).
   It refuses while the RG2 reports a grip, so a held part is never dropped.
5. uncertain = False.
"""
from dsr_msgs2.srv import GetCurrentPosj, GetCurrentPosx, MoveJoint, MoveLine
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from seat_interfaces.action import Home

from .motion_server_VR19 import HOME_JOINTS

OPEN_MM = 96               # RG2 open width Load checks
LIFT_Z_MM = 300.0           # above the sheet (174.7) + pen (55) and the pen post
# Limits stay inside the joint speeds and accelerations of the robot-tested
# fast Load / Unload (max 58-80 deg/s, 93-169 deg/s^2 per joint, cell_runs
# 2026-12-17 bags). Joint torque is not recorded (joint_states effort is NaN).
LIFT_VEL = [150.0, 30.0]    # mm/s, deg/s (was 50, 20): straight up in the air
LIFT_ACC = [200.0, 40.0]    # (was 50, 20)
# Joint move to HOME_JOINTS on the robot, instead of the controller's MoveHome
# (fixed speed, about 7 s from the lift height; J3 peaked at 27 deg/s). Same
# joint-space path.
HOME_VEL = 50.0             # deg/s, under the 58 deg/s lowest joint peak above
HOME_ACC = 90.0             # deg/s^2, under the 93 deg/s^2 lowest joint peak above


class HomeServer:
    def __init__(self, node):
        self.node = node
        self.lift_z = node.declare_parameter('home_lift_z_mm', LIFT_Z_MM).value
        self.action = ActionServer(
            node, Home, '/motion/home', self.execute,
            callback_group=ReentrantCallbackGroup(), goal_callback=self.goal,
            cancel_callback=lambda _: CancelResponse.ACCEPT)

    def goal(self, request):
        return GoalResponse.REJECT if self.node.busy.locked() else GoalResponse.ACCEPT

    def execute(self, handle):
        n = self.node
        result = Home.Result()
        if not n.busy.acquire(False):
            handle.abort()
            result.message = '로봇 사용 중'
            return result
        try:
            n.cancel_requested.clear()      # a reset is a fresh start
            n.check_mode()
            handle.publish_feedback(Home.Feedback(stage='lift'))
            pose = self.current_pose()
            if not self.at_home() and pose[2] < self.lift_z:
                n.call_driver(n.line, MoveLine.Request(
                    pos=[*pose[:2], self.lift_z, *pose[3:]], ref=0, vel=LIFT_VEL, acc=LIFT_ACC))
            if handle.is_cancel_requested:
                raise RuntimeError('홈 이동 취소')
            handle.publish_feedback(Home.Feedback(stage='move'))
            if getattr(n, 'real', False) and not self.at_home():
                n.call_driver(n.axes, MoveJoint.Request(
                    pos=list(HOME_JOINTS), mode=0, vel=HOME_VEL, acc=HOME_ACC,
                    radius=0., sync_type=0))
            n.move_home()                   # at home now: only verify_home()
            unload = getattr(n, 'unload', None)     # real only: direct RG2 connection
            if unload is not None:
                unload.gripper.move(OPEN_MM, initial=True)
            n.uncertain = False
            handle.succeed()
            result.ok = True
            result.message = '홈 확인'
        except Exception as exc:
            result.message = str(exc)
            n.get_logger().error(f'홈 이동 실패: {exc}')
            if handle.is_cancel_requested:
                handle.canceled()
            else:
                handle.abort()
        finally:
            n.busy.release()
        return result

    def at_home(self):
        q = self.node.call_driver(self.node.joints, GetCurrentPosj.Request()).pos
        return all(abs(a - b) <= 1.0 for a, b in zip(q, HOME_JOINTS))

    def current_pose(self):
        r = self.node.call_driver(self.node.position, GetCurrentPosx.Request(ref=0))
        if not r.task_pos_info:
            raise RuntimeError('TCP 위치 응답 누락')
        return list(r.task_pos_info[0].data[:6])
