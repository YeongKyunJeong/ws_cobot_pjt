"""Unload action hosted by the existing motion server: slot 1/2/3 by grade."""
import math
import socket
from time import monotonic

from ..grip_weight import WeightFault
from dsr_msgs2.srv import (GetCurrentPosj, GetRobotState, GetSolutionSpace, Ikin,
                           MoveJoint, MoveJointx, MoveLine)
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.qos import qos_profile_sensor_data
from seat_interfaces.action import Unload
from seat_interfaces.msg import CellState
from std_srvs.srv import Trigger

from ..motion_server_VR19 import HOME_JOINTS, RG2, check_joint_step, pose_error
from .path import pass_plan, POINTS, PUSH_END, SLOT_OF_GRADE


def unload_limits(step, scale, fast):
    """Return translation or joint speed and acceleration at the UI scale."""
    if step.command == 'line':
        limits = (22.5, 7.5)
        if fast:
            if step.reference == 'push':
                limits = (80., 60.)
            elif step.target == PUSH_END:
                limits = (26., 20.)  # Cushion contact
            else:
                limits = (80., 40.)  # Retreat
    elif step.command == 'jx':
        limits = (9., 3.75)
        if fast:
            limits = {
                # 12-18: about +25 % acceleration off the contact moves
                # (was push 50, clear 65, grasp 40, lift 32, transfer 65, pass 45).
                'push': (80., 62.), 'push_end': (80., 30.),
                'clear': (80., 80.), 'grasp': (80., 50.),
                'lift': (80., 40.), 'transfer': (80., 80.), 'pass': (80., 56.),
            }[step.reference]
            if step.reference == 'grasp' and step.target == POINTS['grasp'][0]:
                limits = (80., 15.)
    else:
        raise ValueError(step.command)
    return limits[0] * scale, limits[1] * scale


def match(label, actual, expected):
    if len(actual) != 6 or not all(map(math.isfinite, actual)):
        raise RuntimeError(f'{label} 위치 응답 오류')
    distance, angle = pose_error(actual, expected)
    if not (distance <= 3 and angle <= 3):
        raise RuntimeError(f'{label} 티칭 오차 {distance:.1f} mm, {angle:.1f}도')


def verify_joints(actual, expected):
    check_joint_step('push', actual, expected)
    if max(abs(a-b) for a, b in zip(actual, expected)) > 3.:
        raise RuntimeError('push 관절각 또는 손목 회전 방향 불일치')


def continuous_j6(previous, q):
    if len(q) != 6 or not all(map(math.isfinite, q)):
        raise RuntimeError('배출 관절각 응답 오류')
    return (*q[:5], previous[5] + math.remainder(q[5] - previous[5], 360.))


def validate(node, slot=1):
    node.check_mode()
    node.verify_task_tcp('GripperDA_v1')
    solutions = {}
    for name, (pose, joints) in POINTS.items():
        match(name, node.forward_pose(joints), pose)
        solutions[name] = node.call_driver(
            node.solution, GetSolutionSpace.Request(pos=list(joints))).sol_space
    moves = {}
    previous = HOME_JOINTS
    for step in pass_plan(slot):
        if not step.reference:
            continue
        sol = solutions[step.reference]
        q = node.call_driver(node.ik, Ikin.Request(
            pos=list(step.target), sol_space=sol, ref=0)).conv_posj
        q = continuous_j6(previous, q)
        check_joint_step(step.reference, previous, q)
        moves[step] = (sol, previous, q)
        match(step.reference, node.forward_pose(q), step.target)
        previous = q
    return moves


class DirectGripper:
    """Direct RG2 control using the VR19 connection and status checks."""

    def __init__(self, node):
        self.node = node

    def move(self, width, *, initial=False):
        n = self.node
        with socket.create_connection((n.rg_ip, 502), timeout=5.) as stream:
            rg = RG2(stream, n.unit)
            rg.before_write = n.check_cancel
            if initial:
                flags, current = rg.status()
                if flags & 3:
                    raise RuntimeError('RG2 초기 동작 또는 파지 상태 확인 필요')
                if abs(current - 96.) <= 2.:
                    return current
            return rg.set_width(int(width), grip_force_n=40, close_force_n=40)


class UnloadServer:
    def __init__(self, node):
        self.node = node
        self.cell = None
        group = ReentrantCallbackGroup()
        node.create_service(Trigger, '~/check_unload', self.check, callback_group=group)
        node.create_subscription(CellState, '/cell/state', self.update, qos_profile_sensor_data,
                                 callback_group=group)
        self.gripper = DirectGripper(node)
        self.action = ActionServer(
            node, Unload, '/motion/unload', self.execute, callback_group=group,
            goal_callback=self.goal, cancel_callback=lambda _: CancelResponse.ACCEPT)

    def update(self, msg):
        self.cell = (monotonic(), msg)

    def goal(self, request):
        if (self.node.uncertain or self.node.busy.locked()
                or request.grade not in SLOT_OF_GRADE):
            self.node.get_logger().warning('배출 거부: 등급, 로봇 상태 확인')
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def check(self, _, response):
        if not self.node.busy.acquire(False):
            response.message = '작업 중'
            return response
        try:
            validate(self.node)
            response.success = True
            response.message = '정상 배출 목표점 검증 완료. 경로 간섭 미검증'
        except Exception as exc:
            response.message = str(exc)
        finally:
            self.node.busy.release()
        return response

    def running(self, handle):
        self.node.check_cancel()
        if handle.is_cancel_requested:
            raise RuntimeError('배출 취소 요청')
        if not self.cell or monotonic() - self.cell[0] > 5.:  # was 2 s
            raise RuntimeError('최신 /cell/state 필요')
        msg = self.cell[1]
        if (msg.item_id != handle.request.item_id or msg.state != CellState.RUNNING
                or not 1 <= msg.speed_pct <= 100):
            raise RuntimeError('배출 작업 번호, 운전 상태 또는 속도 불일치')
        return msg.speed_pct / 100.

    def execute(self, handle):
        n = self.node
        result = Unload.Result()
        if not n.busy.acquire(False):
            handle.abort()
            return result
        pose = 'unload'
        started = False
        try:
            if n.uncertain or handle.request.grade not in SLOT_OF_GRADE:
                raise RuntimeError('배출 불가')
            slot = SLOT_OF_GRADE[handle.request.grade]
            with n.cycle_lock:
                n.cancel_requested.clear()
                n.cycle_active = True
            scale = self.running(handle)
            start = monotonic()
            solutions = validate(n, slot)
            baseline = n.weight.prepare(pose)
            n.verify_home()
            stage = None
            steps = pass_plan(slot)
            if sum(step.reference == 'lift' for step in steps) != 1:
                raise WeightFault('배출 인양 단계 누락')
            for step in steps:
                if n.call_driver(n.state, GetRobotState.Request()).robot_state != 1:
                    raise RuntimeError('로봇 대기 상태 확인 필요')
                self.running(handle)
                if stage != step.stage:
                    stage = step.stage
                    n.get_logger().info(f'배출 칸 {slot} {stage}')
                    handle.publish_feedback(Unload.Feedback(stage=stage))
                started = True
                self.perform(step, solutions, scale)
                if step.reference == 'lift':
                    n.weight.check(pose, baseline, lambda: self.running(handle))
            self.running(handle)
            n.get_logger().info(
                f'Unload 완료 slot={slot} UI={scale:.0%} 소요={monotonic()-start:.2f}초')
            handle.succeed()
            result.ok = True
            result.sort_slot = slot
        except Exception as exc:
            if started and isinstance(exc, WeightFault):
                n.weight.trip(handle.request.item_id, pose, exc)
            if started:
                n.uncertain = True
            n.get_logger().error(f'정상 배출 중단: {exc}')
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

    def perform(self, step, solutions, scale):
        n = self.node
        target = step.target
        if step.command == 'width':
            if step.stage == 'push':
                self.gripper.move(target, initial=True)
            else:
                self.gripper.move(target)
            return
        if step.command == 'home':
            n.move_home()
            return
        velocity, acceleration = unload_limits(step, scale, n.fast_motion)
        sol, previous, goal = solutions[step]
        if step.reference in ('push', 'push_end'):
            actual = n.call_driver(n.joints, GetCurrentPosj.Request()).pos
            verify_joints(actual, previous)
        if step.command == 'line':
            n.call_driver(n.line, MoveLine.Request(
                pos=list(target), ref=0,
                # 12-18: tool turn 7.5 deg/s, 5 deg/s^2 -> 15, 10 with fast_motion
                vel=[velocity, (15. if n.fast_motion else 7.5)*scale],
                acc=[acceleration, (10. if n.fast_motion else 5.)*scale]))
        elif step.command == 'jx' and step.reference in ('push', 'push_end'):
            # Explicit joint targets preserve the taught positive wrist turn.
            n.call_driver(n.axes, MoveJoint.Request(
                pos=list(goal), mode=0, vel=velocity, acc=acceleration,
                radius=0., sync_type=0))
        elif step.command == 'jx':
            n.call_driver(n.joint, MoveJointx.Request(
                pos=list(target), ref=0, sol=sol,
                vel=velocity, acc=acceleration))
        else:
            raise RuntimeError('알 수 없는 배출 명령')
        n.verify_pose(step.reference, target)
        if step.reference in ('push', 'push_end'):
            verify_joints(n.call_driver(n.joints, GetCurrentPosj.Request()).pos, goal)
