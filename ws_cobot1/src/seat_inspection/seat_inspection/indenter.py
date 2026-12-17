"""Pick and gently seat the indenter at its holder, starting at taught home."""

import math
from statistics import median
from time import monotonic, sleep

from rclpy.parameter import Parameter
from seat_motion.gripper import MAX_WIDTH_MM

from .dsr_driver import pose_matches
from .measurement import ForceLimitError
from .parameters import DEFAULTS, value
from .scan import measurement_points


POSES = ('pickup_home_pose', 'indenter_pose')
SCALARS = ('pickup_approach_limit_n', 'indenter_grip_width_mm', 'seating_target_n',
           'pickup_descent_mm_s', 'inspection_approach_mm_s', 'seating_relative_limit_n',
           'seating_travel_mm', 'seating_velocity_mm_s', 'seating_timeout_s')


def read_pickup_settings(node):
    """Keep untaught quantities unset. Never substitute the scan pose or board Z."""
    params = {name: node.declare_parameter(name, False).value
              for name in ('resume_to_start', 'pickup_only', 'pickup_to_start',
                           'pickup_scan_return', 'grip_only',
                           'release_at_holder_only', 'release_and_retreat')}
    params['seating_force_control'] = node.declare_parameter(
        'seating_force_control', False).value
    for name in ('pickup_lift_mm_s', 'seating_press_s', 'release_only_limit_n',
                 'return_descent_mm_s', 'return_final_mm_s', 'holder_clearance_mm',
                 'release_approach_mm', 'grip_settle_timeout_s', 'grip_feedback_wait_s',
                 'seating_release_timeout_s', 'pickup_tcp_offset_mm'):
        params[name] = node.declare_parameter(name, DEFAULTS[name]).value
    for name in POSES + SCALARS:
        kind = Parameter.Type.DOUBLE_ARRAY if name in POSES else Parameter.Type.DOUBLE
        params[name] = node.declare_parameter(name, kind).value
    return params


def pickup_path(settings, home=None):
    """Validate all pickup settings before any arm or gripper command."""
    missing = [name for name in POSES + SCALARS if settings.get(name) is None]
    if missing:
        raise ValueError('Unset pickup parameters: ' + ', '.join(missing))
    for name in POSES:
        lengths = (6,) if name == 'pickup_home_pose' else (3, 6)
        if len(settings[name]) not in lengths or not all(map(math.isfinite, settings[name])):
            raise ValueError(f'Invalid BASE coordinates for {name}')
    for name in SCALARS:
        if not math.isfinite(settings[name]) or settings[name] <= 0:
            raise ValueError(f'{name} must be positive and finite')
    clearance = value(settings, 'holder_clearance_mm')
    if not math.isfinite(clearance) or not 0 < value(settings, 'release_approach_mm') < clearance:
        raise ValueError('Require 0 < release_approach_mm < holder_clearance_mm')
    for key in ('grip_settle_timeout_s', 'grip_feedback_wait_s', 'seating_release_timeout_s'):
        if not math.isfinite(value(settings, key)) or value(settings, key) <= 0:
            raise ValueError(f'Invalid {key}')
    if not 0 < value(settings, 'pickup_lift_mm_s') <= 100.:
        raise ValueError('Invalid pickup lift speed')
    if settings['pickup_descent_mm_s'] > 40.0:
        raise ValueError('pickup_descent_mm_s must not exceed 40 mm/s')
    if settings['inspection_approach_mm_s'] > 100.0:
        raise ValueError('inspection_approach_mm_s must not exceed 100 mm/s')
    if settings['pickup_approach_limit_n'] > 5.0:
        raise ValueError('pickup_approach_limit_n must not exceed 5 N')
    width = settings['indenter_grip_width_mm']
    if not 0 < round(width * 10) < MAX_WIDTH_MM * 10:
        raise ValueError('Grip width must be between closed and fully open at RG2 resolution')
    # Software interlock only. Actual peak load must be checked on the robot.
    if not settings['seating_target_n'] < settings['seating_relative_limit_n'] <= 15.:
        raise ValueError('Invalid relative seating limit')
    if settings.get('seating_force_control') and settings['seating_target_n'] > 5.0:
        raise ValueError('Force seating target must not exceed 5 N')
    if not 0 < value(settings, 'seating_press_s') <= 2.:
        raise ValueError('Seating press duration must be positive and at most 2 s')
    if settings['seating_travel_mm'] > 5.0:
        raise ValueError('Seating travel must not exceed 5 mm')
    if settings['seating_velocity_mm_s'] > settings['probe_velocity_mm_s']:
        raise ValueError('Seating speed exceeds probe speed')
    # Legacy six-value holder poses must never override the verified home orientation.
    if home is None:
        home = settings['pickup_home_pose']
    pose = list(settings['indenter_pose'][:3]) + list(home[3:])
    above = pose.copy()
    above[2] = round(pose[2] + clearance, 9)
    return above, pose


def approach_path(home, above):
    """Separate BASE Z and XY travel, traversing at the higher of the two heights."""
    height = max(home[2], above[2])
    route = []
    if home[2] < height:
        route.append(home[:2] + [height] + home[3:])
    if home[:2] != above[:2]:
        route.append(above[:2] + [height] + above[3:])
    if height > above[2]:
        route.append(above)
    return route


def post_grip_reference(driver, settings, unloaded):
    """Wait at rest for a stable grip with room for the requested seating force."""
    limit = settings['seating_relative_limit_n']
    target = settings['seating_target_n']
    samples = []
    deadline = monotonic() + min(value(settings, 'grip_settle_timeout_s'),
                                 settings['seating_timeout_s'])
    while True:
        force = driver.force_z()
        if abs(force - unloaded) >= limit:
            raise ForceLimitError(
                f'gripper close: delta={force-unloaded:.3f} N, relative limit={limit:.3f} N')
        samples = (samples + [force])[-3:]
        if (len(samples) == 3 and max(samples) - min(samples) < min(1., target)
                and (settings.get('grip_only') or max(samples) - unloaded + target < limit)):
            return median(samples)
        if monotonic() >= deadline:
            raise ForceLimitError(
                f'No stable post-grip reference: Fz={force:.3f} N, delta={force-unloaded:.3f} N, '
                f'target=+{target:.3f} N, relative limit={limit:.3f} N')
        sleep(value(settings, 'standby_poll_s'))


def seat_at_holder(driver, settings, baseline, unloaded, grip_feedback=None,
                   confirm_missing=None):
    """Use a bounded compliant Z stroke. Never keep pushing on a missed contact."""
    origin = driver.position()
    goal = origin.copy()
    goal[2] -= settings['seating_travel_mm']
    target = settings['seating_target_n']
    deadline = None
    touched = False
    force_mode = settings.get('seating_force_control', False)
    high_z = low_z = origin[2]
    peak = delta = 0.
    detail = ''

    def monitor():
        nonlocal touched, high_z, low_z, peak, detail, delta
        force = driver.force_z()
        delta = force - baseline
        limit = settings['seating_relative_limit_n']
        if max(abs(delta), abs(force - unloaded)) >= limit:
            raise ForceLimitError(
                f'Relative seating overload: post-grip delta={delta:.3f} N, '
                f'total delta={force-unloaded:.3f} N, relative limit={limit:.3f} N')
        if deadline is None and abs(delta) >= target:
            raise RuntimeError('Indenter already loaded before seating')
        z = driver.position()[2]
        high_z, low_z = max(high_z, z), min(low_z, z)
        peak = max(peak, delta)
        detail = (f'Z start={origin[2]:.3f}, min={low_z:.3f}, max={high_z:.3f}, '
                  f'now={z:.3f} mm, Fz={force:.3f}, delta={delta:+.3f}, '
                  f'peak delta={peak:+.3f} N')
        if deadline is not None and not touched and monotonic() >= deadline:
            raise TimeoutError(f'Indenter seating timed out: {detail}')
        if force_mode and z > origin[2] + 0.5:
            raise RuntimeError(f'Unexpected upward displacement during seating: {detail}')
        if z < goal[2] or z > origin[2] + settings['seating_travel_mm']:
            raise RuntimeError(
                f'Indenter seating travel exceeded: start Z={origin[2]:.3f} mm, '
                f'actual Z={z:.3f} mm, delta Z={z-origin[2]:+.3f} mm, '
                f'limit={settings["seating_travel_mm"]:.3f} mm')
        if delta >= target:
            touched = True

    monitor()
    if force_mode:
        # No MoveLine while force control owns BASE Z.
        deadline = monotonic() + min(value(settings, 'seating_press_s'),
                                     settings['seating_timeout_s'])
        try:
            driver.start_seating_force(target)
            while not touched:
                monitor()
                if not touched:
                    sleep(value(settings, 'motion_poll_s'))
        finally:
            driver.release_seating_force()
        driver.disable_compliance()
        return
    driver.enable_compliance(monitor)
    # Only displace along BASE Z from the settled position. Never chase lateral drift.
    settled = driver.position()
    if settled[2] <= goal[2]:
        raise RuntimeError('No remaining seating travel after compliance transition')
    duration = value(settings, 'seating_press_s')
    speed = settings['seating_velocity_mm_s']
    # Bound the command itself even if a monitoring service responds late.
    settled[2] = max(goal[2], settled[2] - min(speed * duration, settings['seating_travel_mm']))
    started = monotonic()
    deadline = started + settings['seating_timeout_s']
    press_end = started + duration

    def stop_press():
        return touched or monotonic() >= press_end

    try:
        driver.move(settled, probe=True, monitor=monitor, stop_when=stop_press,
                    speed_limit=speed, seating=True)
    except RuntimeError as exc:
        if isinstance(exc, ForceLimitError):
            raise
        raise RuntimeError(f'Seating move failed ({exc}): {detail}') from exc
    # Once contact is detected, keep compliance on without further descent.
    while monotonic() < press_end:
        sleep(value(settings, 'motion_poll_s'))
        monitor()
    detected = grip_feedback() if grip_feedback else None
    if detected is False:
        raise RuntimeError(f'RG2 reports no grip after seating: {detail}')
    if detected is not True and touched and delta <= 0.:
        raise RuntimeError(f'Seating reaction lost before release: {detail}')
    if detected is None and not touched and grip_feedback is not None:
        driver.disable_compliance()
        retry_end = monotonic() + value(settings, 'grip_feedback_wait_s')
        while monotonic() < retry_end:
            sleep(value(settings, 'feedback_poll_s'))
            detected = grip_feedback()
            if detected is False:
                raise RuntimeError(f'RG2 reports no grip after seating: {detail}')
            if detected is True:
                return True
        if confirm_missing is not None:
            confirm_missing(detail)
            return None
    if detected is not True and not touched:
        raise RuntimeError(
            f'No fresh RG2 confirmation. Seating reaction below +{target:.3f} N: {detail}')
    driver.disable_compliance()
    return detected


def transfer_path(settings, home=None):
    """Exit vertically and move directly to the first measurement start pose."""
    above, _ = pickup_path(settings, home)
    start = list(settings['start_pose'])
    if len(start) != 6 or not all(map(math.isfinite, start)):
        raise ValueError('Invalid inspection start pose')
    return [above, start]


class RelativeLoad:
    """Keep a fixed signed BASE Fz reference through each motion and contact sequence."""

    def __init__(self, driver, limit, baseline, phase):
        self.driver = driver
        self.limit = limit
        self.baseline = baseline
        self.phase = phase

    def __call__(self):
        force = self.driver.force_z()
        delta = force - self.baseline
        if abs(delta) >= self.limit:
            raise ForceLimitError(
                f'Unexpected load during {self.phase}: Fz={force:.3f} N, '
                f'baseline={self.baseline:.3f} N, delta={delta:.3f} N, '
                f'limit={self.limit:.3f} N')
        return force

    def reference_at_clearance(self, phase):
        """Check every sample against the previous reference before updating it."""
        if self.driver.request('motion/check_motion').status != 0:
            raise RuntimeError(f'Cannot sample moving baseline before {phase}')
        samples = [self() for _ in range(3)]
        if max(samples) - min(samples) >= self.limit:
            raise ForceLimitError(f'Unstable Fz before {phase}: {samples}')
        self.baseline = median(samples)
        self.phase = phase


def move_to_inspection(driver, path):
    """Keep the grip closed and finish at the first point without a loading stroke."""
    if driver.compliance_active or driver.request('motion/check_motion').status != 0:
        raise RuntimeError('Transfer requires stationary position control')
    current = driver.position()
    above, start = path
    # Seat compression may change Z slightly. Never correct lateral drift inside the holder.
    exit_pose = current[:2] + [above[2]] + current[3:]
    if current[2] > above[2] + 1.0 or not pose_matches(exit_pose, above):
        raise RuntimeError('Unexpected position or orientation at holder')

    def check_controller():
        # DRFC STATE_STANDBY / STATE_MOVING. Never reset a controller stop.
        state = driver.robot_state()
        if state not in (1, 2):
            raise RuntimeError(f'Controller stopped during transfer: state={state}')

    if not pose_matches(current, above):
        driver.move(exit_pose, monitor=check_controller, pickup_lift=True)
    if not pose_matches(driver.position(), above):
        raise RuntimeError('Holder clearance not reached')
    driver.move(start, monitor=check_controller)
    check_controller()


def wait_for_pickup_home(driver, settings):
    """Wait for the controller, without comparing TCP coordinates to the preview pose."""
    driver.wait_home_motion()
    deadline = monotonic() + settings['motion_timeout_s']
    state = status = None
    while monotonic() < deadline:
        state = driver.robot_state()
        if state not in (1, 2, 7):
            raise RuntimeError(f'Controller not available for homing: state={state}')
        status = driver.request('motion/check_motion').status
        if status not in (0, 1, 2):
            raise RuntimeError(f'Unknown user home motion status: {status}')
        if state == 1 and status == 0:
            return
        sleep(value(settings, 'standby_poll_s'))
    raise TimeoutError(f'Controller still busy after home: state={state}, motion={status}')


def release_at_holder(driver, gripper, settings):
    """Open at the configured holder only. Never command arm motion or homing."""
    if not settings['execute'] or not settings.get('release_at_holder_only'):
        raise ValueError('Select release_at_holder_only')
    _, pose = pickup_path(settings)
    driver.wait_until_ready()
    if not gripper.ready() or driver.compliance_active:
        raise RuntimeError('Release requires RG2 and stationary position control')
    if driver.request('motion/check_motion').status != 0 or not pose_matches(
            driver.position(), pose):
        raise RuntimeError('Release requires a stationary TCP at the holder pose')
    # Standalone release has no stored unloaded reference. Keep its separate guard.
    limit = value(settings, 'release_only_limit_n')
    if not 0 < limit <= 15.0 or abs(driver.force_z()) >= limit:
        raise ForceLimitError('Overload at holder before release')
    gripper.open_full()


def recover_at_holder(driver, gripper, settings, log):
    """Recover at the holder with no homing or repeated pickup."""
    resume = settings.get('resume_to_start', False)
    if not settings['execute'] or bool(resume) == bool(settings.get('release_and_retreat')):
        raise ValueError('Choose one holder recovery mode')
    above, pose = pickup_path(settings)
    driver.wait_until_ready()
    if not gripper.ready():
        raise RuntimeError('RG2 driver unavailable')

    def stationary():
        if (driver.compliance_active or driver.robot_state() != 1
                or driver.request('motion/check_motion').status != 0):
            raise RuntimeError('Recovery requires stationary position control')
        return driver.position()

    def at_holder():
        current = stationary()
        expected = pose[:2] + [current[2]] + pose[3:]
        low = pose[2] - settings['seating_travel_mm']
        high = above[2] + 1.0 if resume else pose[2] + settings['seating_travel_mm']
        if not resume and pose_matches(current, above):
            high = above[2] + 1.0
        if not pose_matches(current, expected) or not low <= current[2] <= high:
            raise RuntimeError(f'Outside holder recovery range: BASE {current}, '
                               f'expected XY={pose[:2]}, Z={low:.2f}..{high:.2f} mm, home ABC')
        if resume:
            limit = settings['release_only_limit_n']
            if not 0 < limit <= 15.0 or abs(driver.force_z()) >= limit:
                raise ForceLimitError('Overload at holder during recovery')
        return current

    def monitor():
        state = driver.robot_state()
        if state not in (1, 2):
            raise RuntimeError(f'Controller stopped during holder return: state={state}')

    if not resume:
        current = stationary()
        # The transfer can slope down or up depending on the taught start height.
        at_grip = abs(current[2] - pose[2]) <= settings['seating_travel_mm']
        retrace = not at_grip and not pose_matches(current, above)
        if retrace:
            end = settings['start_pose']

            grid = measurement_points({**DEFAULTS, **settings})
            xs, ys = zip(*((p['x_mm'], p['y_mm']) for p in grid))
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            half = value(settings, 'sheet_side_mm') / 2

            def return_origin(actual):
                # Recovery over the sheet does not depend on matching a sample point.
                if (abs(actual[0] - cx) <= half and abs(actual[1] - cy) <= half
                        and end[2] - 1.0 <= actual[2] <= max(end[2], above[2])
                        and pose_matches(actual, actual[:3] + end[3:])):
                    return 'scan area'
                vector = [end[k] - above[k] for k in range(3)]
                length2 = sum(v*v for v in vector)
                along = sum((actual[k] - above[k])*vector[k] for k in range(3))
                if 0 < along < length2:
                    expected = [above[k] + vector[k]*along/length2 for k in range(3)] + above[3:]
                    if pose_matches(actual, expected):
                        return 'transfer line'
                return None

            origin = return_origin(current)
            if origin is None:
                sleep(value(settings, 'standby_poll_s'))
                current = stationary()
                origin = return_origin(current)
            if origin is None:
                raise RuntimeError(f'Outside holder return route after recheck: BASE {current}, '
                                   f'scan Z={end[2]}, holder clearance={above}')
            log(f'Return from {origin}')
            log(f'Return with grip closed: BASE {current} -> {above}')
        else:
            current = at_holder()
        descend = retrace or pose_matches(current, above)
        if descend:
            validate_return_speeds(settings)
        route = '거치대 상공 복귀 → ' if retrace else ''
        if descend:
            route += '수직 하강 → '
        route += '거치대에서 그리퍼 개방 → 수직 상승'
        log(route)
        confirmed = stationary()
        if not pose_matches(confirmed, current) or (retrace and not return_origin(confirmed)):
            raise RuntimeError('Pose changed before return')
        if retrace:
            if gripper.grip_detected() is False:
                raise RuntimeError('RG2 reports no grip before return')
            try:
                driver.move(above, monitor=monitor,
                            speed_limit=settings['inspection_approach_mm_s'])
                if not pose_matches(stationary(), above):
                    raise RuntimeError('Holder clearance not reached')
            except (Exception, KeyboardInterrupt):
                driver.abort()
                raise

    current = at_holder()
    log(f'Holder recovery: BASE {current}, target Z={above[2]:.2f} mm')
    if resume:
        path = transfer_path(settings, current)
        if gripper.grip_detected() is False:
            raise RuntimeError('RG2 reports no grip')
        answer = input('압자 파지, 위치제어 상태와 첫 측정점까지 경로를 확인했으면 YES 입력 > ')
        if answer.strip() != 'YES':
            raise RuntimeError('Transfer cancelled')
        if not pose_matches(at_holder(), current) or gripper.grip_detected() is False:
            raise RuntimeError('Holder pose changed or RG2 reports no grip')
        try:
            move_to_inspection(driver, path)
        except (Exception, KeyboardInterrupt):
            driver.abort()
            raise
        log('At inspection start. No measurement started.')
        return

    if descend:
        if not pose_matches(current, above):
            raise RuntimeError('Holder pose changed before descent')
        if gripper.grip_detected() is False:
            raise RuntimeError('RG2 reports no grip before descent')
        try:
            _, pause, release = return_path(settings, current)
            for waypoint, speed in ((pause, settings['return_descent_mm_s']),
                                    (release, settings['return_final_mm_s'])):
                target = current.copy()
                target[2] = waypoint[2]
                driver.move(target, monitor=monitor, speed_limit=speed,
                            precision=waypoint is release)
                if (driver.request('motion/check_motion').status != 0
                        or not pose_matches(driver.position(), target)):
                    raise RuntimeError(f'Unconfirmed return stop at Z={target[2]:.2f}')
                monitor()
            current = at_holder()
        except (Exception, KeyboardInterrupt):
            driver.abort()
            raise
    stopped = at_holder()
    if (not pose_matches(stopped, current)
            or abs(stopped[2] - pose[2]) > settings['seating_travel_mm']):
        raise RuntimeError('TCP moved before release')
    gripper.open_full()
    width = gripper.confirm_open()
    log(f'RG2 open: {width:.1f} mm')
    start = at_holder()
    target = start.copy()
    target[2] = above[2]
    try:
        driver.move(target, monitor=monitor)
        if driver.request('motion/check_motion').status or not pose_matches(
                driver.position(), target):
            raise RuntimeError('Holder retreat stop not confirmed')
        log(f'Recovery complete: stopped above holder at Z={target[2]:.2f} mm')
    except (Exception, KeyboardInterrupt):
        driver.abort()
        raise


def pick_indenter(driver, gripper, settings, *, stage=None):
    """Run from a worker with a spinning executor. Optionally transfer after seating."""
    if not settings['execute'] or settings['force_test']:
        raise ValueError('Pickup requires execution enabled and force_test disabled')
    pickup_path(settings)
    cycle = settings.get('pickup_scan_return', False)
    transfer = settings.get('pickup_to_start', False) or cycle
    if cycle:
        validate_return_speeds(settings)
    if sum(bool(settings.get(k)) for k in (
            'grip_only', 'pickup_only', 'pickup_to_start', 'pickup_scan_return')) > 1:
        raise ValueError('Choose exactly one pickup mode')
    if transfer:
        transfer_path(settings)
    driver.wait_until_ready()
    if not gripper.ready():
        raise RuntimeError('RG2 driver unavailable')
    state = driver.robot_state()
    if driver.compliance_active or state not in (1, 7):
        raise RuntimeError(f'Pickup requires standby or homing in position control: state={state}')
    if state == 1 and driver.request('motion/check_motion').status != 0:
        raise RuntimeError('Pickup cannot interrupt an active motion')
    limit = settings['pickup_approach_limit_n']
    try:
        if state == 1:
            if stage:
                stage('pickup_home: controller move_home(target=1), joint motion')
            driver.return_to_user_home()
        wait_for_pickup_home(driver, settings)
        if stage:
            stage('pickup_home: controller motion complete')
        home = driver.pickup_tcp_pose()
        baseline = median(driver.force_z() for _ in range(3))
        above, pose = pickup_path(settings, home)
        path = transfer_path(settings, home) if transfer else None
        if stage:
            stage(f'indenter_pick: position control, home Z={home[2]:.2f}, Fz0={baseline:.3f} N')
        check_load = RelativeLoad(driver, limit, baseline, 'pickup approach')
        for index, waypoint in enumerate(approach_path(home, above)):
            if index:
                check_load.reference_at_clearance(f'pickup approach {index + 1}')
            lift = index == 0 and waypoint[2] > home[2] and waypoint[:2] == home[:2]
            driver.move(waypoint, monitor=check_load, pickup_lift=lift)
        if not pose_matches(driver.position(), above):
            raise RuntimeError('Not above the indenter')
        check_load()
        gripper.open_full()
        check_load()
        # Reference the unloaded, open gripper before descent, never a preloaded grip.
        check_load.reference_at_clearance('holder descent')
        driver.move(pose, monitor=check_load, precision=True,
                    speed_limit=settings['pickup_descent_mm_s'])
        before = check_load()
        if driver.request('motion/check_motion').status != 0:
            raise RuntimeError('Arm moving before grip')
        gripper.move(settings['indenter_grip_width_mm'])
        if driver.request('motion/check_motion').status != 0:
            raise RuntimeError('Arm moving after grip')
        seating_zero = post_grip_reference(driver, settings, check_load.baseline)
        if stage:
            stage(f'grip: Fz before={before:.3f} N, after={seating_zero:.3f} N')
        if settings.get('grip_only'):
            return home
        if stage:
            stage(f'level: post-grip Fz={seating_zero:.3f} N')

        def confirm_missing(detail):
            def stationary_pose():
                if (driver.compliance_active or driver.robot_state() != 1
                        or driver.request('motion/check_motion').status != 0):
                    raise RuntimeError('Holder is not stationary in position control')
                current = driver.position()
                if (not pose_matches(current, pose[:2] + [current[2]] + pose[3:])
                        or abs(current[2] - pose[2]) > settings['seating_travel_mm']):
                    raise RuntimeError('TCP outside holder before confirmation')
                return current

            stopped = stationary_pose()
            print(f'RG2 신호 미확인, 목표 반력 미달. {gripper.grip_diagnostics()}\n{detail}')
            try:
                answer = input('압자 파지와 이동 경로를 직접 확인한 경우 YES 입력 '
                               '(수직 상승 후 첫 측정 위치까지 이동, 그 외 취소) > ')
            except EOFError:
                raise RuntimeError('No operator input. Transfer cancelled.') from None
            if answer.strip() != 'YES':
                raise RuntimeError('Operator cancelled transfer')
            if not pose_matches(stationary_pose(), stopped) or gripper.grip_detected() is False:
                raise RuntimeError('Holder pose changed or RG2 reports no grip')
            if stage:
                stage('level: operator confirmed grip')

        detected = seat_at_holder(
            driver, settings, seating_zero, check_load.baseline, gripper.grip_detected,
            confirm_missing if settings.get('pickup_to_start') else None)
        if stage and detected is True:
            stage('level: RG2 grip confirmed after press')
        # Check residual pressure at rest before starting the position-only transfer.
        deadline = monotonic() + value(settings, 'seating_release_timeout_s')
        while True:
            force = driver.force_z()
            change = max(abs(force - seating_zero), abs(force - check_load.baseline))
            if change >= settings['seating_relative_limit_n']:
                raise ForceLimitError(f'Relative overload at seating release: {change:.3f} N')
            if not path or abs(force - seating_zero) < limit:
                break
            if monotonic() >= deadline:
                raise ForceLimitError(f'Residual seating load: Fz={force:.3f} N, '
                                      f'post-grip baseline={seating_zero:.3f} N')
            sleep(value(settings, 'feedback_poll_s'))
        if path:
            move_to_inspection(driver, path)
        return home
    except (Exception, KeyboardInterrupt):
        driver.abort()
        raise


def validate_return_speeds(settings):
    """Allow equal speed limits on the two separately stopped return strokes."""
    travel = settings['travel_velocity_mm_s']
    descent = settings['return_descent_mm_s']
    final = settings['return_final_mm_s']
    if (not all(map(math.isfinite, (travel, descent, final)))
            or travel <= 0 or not 0 < final <= min(80., descent) or descent > 100.):
        raise ValueError('Invalid return speeds (final <= 80, descent <= 100 mm/s)')


def return_path(settings, home):
    """Go directly from the last scan hover to holder clearance, then descend vertically."""
    above, release = pickup_path(settings, home)
    pause = release.copy()
    pause[2] = round(release[2] + value(settings, 'release_approach_mm'), 9)
    return above, pause, release


def return_indenter(driver, gripper, settings, home, last_hover):
    """Release only after a verified stop at the taught pickup height."""
    if not settings['execute'] or settings['force_test']:
        raise ValueError('Return requires execution enabled and force_test disabled')
    validate_return_speeds(settings)
    if not gripper.ready():
        raise RuntimeError('Cannot return indenter without RG2 service')
    if driver.compliance_active or driver.request('motion/check_motion').status != 0:
        raise RuntimeError('Return requires stationary position control')
    current = driver.position()
    if not pose_matches(current, last_hover):
        raise RuntimeError('Not at last inspection hover')
    above, pause, release = return_path(settings, home)
    descent = settings['return_descent_mm_s']

    def monitor():
        state = driver.robot_state()
        if state not in (1, 2):
            raise RuntimeError(f'Controller stopped during automatic return: state={state}')

    def require_stop(pose):
        if driver.request('motion/check_motion').status != 0 or not pose_matches(
                driver.position(), pose):
            raise RuntimeError(f'Unconfirmed stop at return Z={pose[2]:.2f}')
        monitor()

    try:
        if not pose_matches(current, above):
            driver.move(above, monitor=monitor)
        require_stop(above)
        driver.move(pause, monitor=monitor, speed_limit=descent)
        require_stop(pause)
        driver.move(release, monitor=monitor, precision=True,
                    speed_limit=settings['return_final_mm_s'])
        require_stop(release)
        gripper.open_full()
        gripper.confirm_open()
        driver.move(above, monitor=monitor, speed_limit=descent)
        require_stop(above)
    except (Exception, KeyboardInterrupt):
        driver.abort()
        raise
