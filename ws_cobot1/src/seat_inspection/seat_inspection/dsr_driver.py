"""두산 로봇의 ROS 2 서비스를 사용해 측정 동작을 제어한다."""

import math
from statistics import median
from threading import Event
from time import monotonic, sleep

from dsr_msgs2.srv import (
    CheckMotion,
    GetCurrentPosx,
    GetRobotState,
    GetToolForce,
    MoveHome,
    MoveLine,
    MoveStop,
    ReleaseComplianceCtrl,
    ReleaseForce,
    SetDesiredForce,
    TaskComplianceCtrl,
)
import rclpy
from rclpy.callback_groups import ReentrantCallbackGroup

from .parameters import value


SERVICES = {
    'motion/check_motion': CheckMotion,
    'system/get_robot_state': GetRobotState,
    'motion/move_home': MoveHome,
    'motion/move_line': MoveLine,
    'motion/move_stop': MoveStop,
    'aux_control/get_current_posx': GetCurrentPosx,
    'aux_control/get_tool_force': GetToolForce,
    'force/task_compliance_ctrl': TaskComplianceCtrl,
    'force/release_compliance_ctrl': ReleaseComplianceCtrl,
}


# 두산 서비스 호출과 TCP 이동, 순응제어, 정지를 한곳에서 담당한다.
class DsrDriver:
    """Issue monitored Cartesian moves in the robot base frame."""

    # 로봇 네임스페이스와 모드에 맞춰 필요한 ROS 서비스 클라이언트를 준비한다.
    def __init__(self, node, settings, *, check_interrupt=None):
        self.node = node
        self.settings = settings
        self.check_interrupt = check_interrupt
        self.client_group = ReentrantCallbackGroup()
        namespace = settings['robot_namespace'].strip('/')
        controller = settings['controller_name'].strip('/')
        prefix = '/'.join(part for part in (namespace, controller) if part)
        self.service_prefix = f'/{prefix}/' if prefix else '/'
        services = SERVICES.copy()
        if settings.get('seating_force_control'):
            services['force/set_desired_force'] = SetDesiredForce
            services['force/release_force'] = ReleaseForce
        self.force_active = False
        self.clients = {
            path: node.create_client(service, self.service_prefix + path,
                                     callback_group=self.client_group)
            for path, service in services.items()
            if (path != 'motion/move_home' or not settings['force_test'])
            and (path != 'system/get_robot_state' or settings.get('pickup_home_pose') is not None)
        }
        self.compliance_active = False

    # 첫 이동 전에 사용할 서비스들이 응답 가능한지 확인한다.
    def wait_until_ready(self):
        """Check that every required service is available before motion."""
        for path, client in self.clients.items():
            if not client.wait_for_service(timeout_sec=self.settings['service_timeout_s']):
                raise RuntimeError(f'Doosan service unavailable: {self.service_prefix}{path}')

    # 서비스 요청을 전송하고 제한 시간 안에 성공 응답이 왔는지 확인한다.
    def request(self, path, *, timeout_sec=None, **fields):
        """Call a service with a bounded wait and require a successful response."""
        # Never block stop and compliance cleanup on a cancellation request.
        cleanup = ('motion/move_stop', 'force/release_force', 'force/release_compliance_ctrl')
        if self.check_interrupt and path not in cleanup:
            self.check_interrupt()
        client = self.clients.get(path)
        if client is None:
            raise RuntimeError(f'Doosan service not configured: {self.service_prefix}{path}')
        request = client.srv_type.Request(**fields)
        future = client.call_async(request)
        try:
            timeout = self.settings['service_timeout_s'] if timeout_sec is None else timeout_sec
            if self.node.executor is None:
                rclpy.spin_until_future_complete(self.node, future, timeout_sec=timeout)
            else:
                # When an executor already owns the node, run scans in a worker thread.
                done = Event()
                future.add_done_callback(lambda _: done.set())
                done.wait(timeout)
        finally:
            if not future.done():
                future.cancel()
        if future.cancelled():
            raise RuntimeError(f'Doosan service timed out: {path}')
        response = future.result()
        if response is None or not response.success:
            raise RuntimeError(f'Doosan service failed: {path}')
        return response

    # 컨트롤러에 저장된 사용자 홈으로 복귀한다.
    def robot_state(self):
        """Read the controller state separately from the Cartesian motion queue."""
        return self.request('system/get_robot_state').robot_state

    def return_to_user_home(self):
        """Request user-home joint motion. The response may precede arrival."""
        self.node.get_logger().info('Returning to user home')
        self.request('motion/move_home', target=1, timeout_sec=self.settings['motion_timeout_s'])

    # BASE 기준 외력의 Z 성분을 뉴턴 단위로 읽는다.
    def force_z(self):
        """Read the base-frame external Z force in newtons."""
        force = self.request('aux_control/get_tool_force', ref=0).tool_force[2]
        if not math.isfinite(force):
            raise RuntimeError('Doosan returned an invalid Z force')
        return force

    # 활성 TCP의 BASE 기준 위치와 자세를 읽는다.
    def position(self):
        """Read the active TCP pose in the base frame."""
        fields = self.request('aux_control/get_current_posx', ref=0).task_pos_info
        pose = list(fields[0].data[:6]) if fields else []
        if len(pose) != 6 or not all(map(math.isfinite, pose)):
            raise RuntimeError('Doosan returned an invalid TCP pose')
        return pose

    # 현재 위치에 따라 경유점을 정해 첫 측정점 위로 접근한다.
    def move_to_scan_start(self, target, *, grid_hovers=()):
        """Approach the first point via the configured base-frame transfer height."""
        if self.request('motion/check_motion').status != 0:
            raise RuntimeError('The robot is already moving')
        current = self.position()
        if pose_matches(current, target):
            return

        transfer_z = max(current[2], self.settings['transfer_z_mm'])
        raised = current[:2] + [transfer_z] + current[3:]
        above_start = target[:2] + [transfer_z]
        waypoints = []
        directly_above = target[:2] + [current[2]] + target[3:]
        grid_hover = next((hover for hover in grid_hovers
                           if current[2] <= hover[2] + 1.0 and
                           pose_matches(current, hover[:2] + [current[2]] + hover[3:])), None)
        if grid_hover is not None:
            waypoints.append(('raise to grid clearance', grid_hover))
        elif current[2] < target[2] or not pose_matches(current, directly_above):
            waypoints.extend([
                ('raise TCP', raised),
                ('move above scan start', above_start + current[3:]),
                ('align tool', above_start + target[3:]),
            ])
        stage_name = ('return across grid at clearance' if grid_hover is not None
                      else 'move to scan start')
        waypoints.append((stage_name, target))
        zero = median(self.force_z() for _ in range(3))

        # 초기 경유점 사이를 이동할 때 기준 힘 대비 변화를 감시한다.
        def check_approach_force():
            raw_force = self.force_z()
            force = abs(raw_force - zero)
            if force >= self.settings['max_force_n']:
                raise RuntimeError(
                    f'{stage}: force limit reached ({force:.2f} N, baseline {zero:.2f} N)',
                )

        try:
            for stage, waypoint in waypoints:
                if pose_matches(self.position(), waypoint):
                    continue
                self.node.get_logger().info(f'{stage}: target Z={waypoint[2]:.1f} mm')
                self.move(waypoint, monitor=check_approach_force)
        except (Exception, KeyboardInterrupt):
            self.abort()
            raise

    # 비동기 직선 이동 중 측정 콜백을 실행하고 목표 도달, 조기 정지, 시간 초과를 판정한다.
    def move(self, target, *, probe=False, monitor, stop_when=None, speed_limit=None,
             pickup_lift=False, seating=False, precision=False):
        """Monitor a linear move and optionally request a soft stop on contact."""
        if seating and not (probe and self.compliance_active and stop_when is not None):
            raise ValueError('Timed seating requires a monitored compliant probe')
        velocity = self.settings['probe_velocity_mm_s' if probe else 'travel_velocity_mm_s']
        if pickup_lift:
            velocity = min(velocity, self.settings['pickup_lift_mm_s'])
        if speed_limit is not None:
            if not math.isfinite(speed_limit) or speed_limit <= 0:
                raise ValueError('Invalid motion speed limit')
            velocity = min(velocity, speed_limit)
        acceleration = self.settings['acceleration_mm_s2']
        if not probe:
            travel_acc = self.settings.get('travel_acceleration_mm_s2') or acceleration
            acceleration = min(acceleration, travel_acc) if precision else travel_acc
        monitor()
        if stop_when is not None and stop_when():
            return
        start = self.position()
        distance = math.dist(start[:3], target[:3])
        # Match DSR_ROBOT2.amovel's scalar speed/acceleration for a probing stroke.
        auto_rotation = -10000.0  # DR_COND_NONE
        rotation_speed = min(velocity, value(self.settings, 'travel_rotation_deg_s'))
        self.request(
            'motion/move_line', pos=target,
            vel=[velocity, auto_rotation if self.compliance_active else rotation_speed],
            acc=[acceleration, auto_rotation if self.compliance_active else acceleration],
            ref=0, sync_type=1,
        )
        expected_duration = distance / velocity + velocity / acceleration
        deadline = monotonic() + expected_duration + self.settings['motion_timeout_s']
        start_deadline = monotonic() + self.settings['service_timeout_s']
        stopped_early = False
        saw_motion = False
        while True:
            monitor()
            if stop_when is not None and not stopped_early and stop_when():
                self.request('motion/move_stop', stop_mode=2)
                stopped_early = True
            status = self.request('motion/check_motion').status
            if status == 0:
                if seating and (saw_motion or stopped_early):
                    # The stroke bounds displacement. Check controller health instead.
                    if self.robot_state() != 1:
                        raise RuntimeError('Controller not in standby after seating')
                    monitor()
                    return
                actual = self.position()
                # Sub-millimetre seating strokes can be inside the ordinary 1 mm
                # pose tolerance even before the asynchronous move starts.
                arrived = pose_matches(actual, target)
                if speed_limit is not None and not saw_motion:
                    arrived = arrived and math.dist(actual[:3], target[:3]) < distance * 0.1
                if stopped_early or arrived:
                    monitor()
                    return
                if saw_motion:
                    raise RuntimeError('The linear move stopped before its target')
                if monotonic() >= start_deadline:
                    raise RuntimeError(
                        f'No active motion reported; start Z={start[2]:.2f}, '
                        f'actual Z={actual[2]:.2f}, target Z={target[2]:.2f} mm, '
                        f'control={"compliance" if self.compliance_active else "position"}',
                    )
            else:
                saw_motion = True
            if monotonic() >= deadline:
                raise RuntimeError('Linear move timed out')
            sleep(value(self.settings, 'motion_poll_s'))

    # 설정한 강성으로 순응제어를 켜고 전환 중에도 힘을 감시한다.
    def enable_compliance(self, monitor):
        """Enable task-space compliance in the base frame."""
        self.compliance_active = True
        self.request(
            'force/task_compliance_ctrl', stx=self.settings['compliance_stiffness'],
            ref=0, time=value(self.settings, 'compliance_transition_s'),
        )
        ready_at = monotonic() + value(self.settings, 'compliance_transition_s')
        while monotonic() < ready_at:
            monitor()
            sleep(value(self.settings, 'motion_poll_s'))

    def start_seating_force(self, target):
        """Ramp relative BASE -Z force immediately after entering compliance."""
        if not 0 < target <= 5.0 or self.compliance_active:
            raise ValueError('Invalid seating force or active compliance')
        self.compliance_active = True
        self.request('force/task_compliance_ctrl', stx=self.settings['compliance_stiffness'],
                     ref=0, time=0.0)
        self.force_active = True
        self.request('force/set_desired_force', fd=[0., 0., -target, 0., 0., 0.],
                     dir=[0, 0, 1, 0, 0, 0], ref=0,
                     time=value(self.settings, 'compliance_transition_s'), mod=1)

    def release_seating_force(self):
        """Remove the force command before leaving compliance."""
        if self.force_active:
            self.request('force/release_force', time=0.0)
            self.force_active = False

    # 순응제어를 해제해 위치 제어로 돌아간다.
    def disable_compliance(self):
        """Restore position control after loading."""
        self.request('force/release_compliance_ctrl')
        self.compliance_active = False

    # 오류나 사용자 중단 시 정지를 요청하고 진행 중인 순응제어를 해제한다.
    def abort(self):
        """Request a quick stop and attempt to release active compliance."""
        try:
            self.request('motion/move_stop', stop_mode=1)
        except Exception as error:
            self.node.get_logger().error(f'Robot stop was not confirmed: {error}')
        if self.force_active:
            try:
                self.release_seating_force()
            except Exception as error:
                self.node.get_logger().error(f'Force release was not confirmed: {error}')
        if self.compliance_active:
            try:
                self.disable_compliance()
            except Exception as error:
                self.node.get_logger().error(f'Compliance release was not confirmed: {error}')


# 위치 오차와 회전행렬 차이가 허용 범위 안인지 비교한다.
def pose_matches(actual, target):
    """Compare TCP translation and equivalent ZYZ rotations."""
    actual_rotation, target_rotation = map(zyz_axes, (actual[3:], target[3:]))
    return (
        math.dist(actual[:3], target[:3]) <= 1.0
        and math.dist(actual_rotation, target_rotation) <= 0.05
    )


# 동등한 TCP 자세를 비교할 수 있게 ZYZ 각도를 회전행렬 원소로 변환한다.
def zyz_axes(orientation):
    """Return rotation-matrix elements for equivalent Doosan ZYZ poses."""
    alpha, beta, gamma = map(math.radians, orientation)
    ca, cb, cg = map(math.cos, (alpha, beta, gamma))
    sa, sb, sg = map(math.sin, (alpha, beta, gamma))
    return (
        ca * cb * cg - sa * sg, -ca * cb * sg - sa * cg, ca * sb,
        sa * cb * cg + ca * sg, -sa * cb * sg + ca * cg, sa * sb,
        -sb * cg, sb * sg, cb,
    )
