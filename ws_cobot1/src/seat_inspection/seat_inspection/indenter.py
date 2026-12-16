"""Pick and gently seat the indenter at its holder, starting at taught home."""

import math
from statistics import median
from time import monotonic

from rclpy.parameter import Parameter
from seat_motion.gripper import MAX_WIDTH_MM

from .dsr_driver import pose_matches
from .measurement import ForceLimitError
from .scan import scan_hover


HOLDER_CLEARANCE_MM = 200.0
RELEASE_APPROACH_MM = 10.0
POSES = ('pickup_home_pose', 'indenter_pose')
SCALARS = ('indenter_grip_width_mm', 'seating_target_n', 'seating_limit_n',
           'seating_travel_mm', 'seating_velocity_mm_s', 'seating_timeout_s')


def read_pickup_settings(node):
    """Keep untaught quantities unset. Never substitute the scan pose or board Z."""
    params = {name: node.declare_parameter(name, False).value
              for name in ('pickup_only', 'pickup_to_start', 'pickup_scan_return')}
    for name, default in (('return_descent_mm_s', 15.0), ('return_final_mm_s', 5.0)):
        params[name] = node.declare_parameter(name, default).value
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
    width = settings['indenter_grip_width_mm']
    if not 0 < round(width * 10) < MAX_WIDTH_MM * 10:
        raise ValueError('Grip width must be between closed and fully open at RG2 resolution')
    # Software interlock only. Actual peak load must be checked on the robot.
    if not settings['seating_target_n'] < settings['seating_limit_n'] <= 2.0:
        raise ValueError('Require seating_target_n < seating_limit_n <= 2 N')
    if settings['seating_travel_mm'] > 1.0:
        raise ValueError('Seating travel must not exceed the initial 1 mm guard')
    if settings['seating_velocity_mm_s'] > settings['probe_velocity_mm_s']:
        raise ValueError('Seating speed exceeds probe speed')
    # Legacy six-value holder poses must never override the verified home orientation.
    if home is None:
        home = settings['pickup_home_pose']
    pose = list(settings['indenter_pose'][:3]) + list(home[3:])
    above = pose.copy()
    above[2] = round(pose[2] + HOLDER_CLEARANCE_MM, 9)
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


def seat_at_holder(driver, settings, baseline):
    """Use a bounded compliant Z stroke. Never keep pushing on a missed contact."""
    origin = driver.position()
    goal = origin.copy()
    goal[2] -= settings['seating_travel_mm']
    target = settings['seating_target_n']
    deadline = None
    touched = False

    def monitor():
        nonlocal touched
        load = abs(driver.force_z() - baseline)
        if load >= settings['seating_limit_n']:
            raise ForceLimitError('Indenter seating force limit reached')
        if deadline is None and load >= target:
            raise RuntimeError('Indenter already loaded before seating')
        if deadline is not None and monotonic() >= deadline:
            raise TimeoutError('Indenter seating timed out')
        z = driver.position()[2]
        if z < goal[2] or z > origin[2] + settings['seating_travel_mm']:
            raise RuntimeError('Indenter seating travel exceeded')
        if load >= target:
            touched = True

    monitor()
    driver.enable_compliance(monitor)
    # Only displace along BASE Z from the settled position. Never chase lateral drift.
    settled = driver.position()
    if settled[2] <= goal[2]:
        raise RuntimeError('No remaining seating travel after compliance transition')
    settled[2] = goal[2]
    deadline = monotonic() + settings['seating_timeout_s']
    driver.move(settled, probe=True, monitor=monitor, stop_when=lambda: touched,
                speed_limit=settings['seating_velocity_mm_s'])
    if not touched:
        raise RuntimeError('Seating travel exhausted without contact')
    driver.disable_compliance()


def transfer_path(settings, home=None):
    """Plan the vertical exit, XY transfer, alignment and two slow descents in BASE."""
    above, _ = pickup_path(settings, home)
    start = list(settings['start_pose'])
    hover = scan_hover(start)
    clearance = settings['transfer_z_mm']
    if not math.isfinite(clearance) or clearance <= hover[2]:
        raise ValueError('transfer_z_mm must exceed the scan hover height')
    clearance = max(above[2], clearance)
    lifted = above[:2] + [clearance] + above[3:]
    across = start[:2] + [clearance] + above[3:]
    aligned = start[:2] + [clearance] + start[3:]
    return [above, lifted, across, aligned, hover, start]


def move_to_inspection(driver, path, check_load, *, stop_at_hover=False):
    """Keep the grip closed and finish at the first point without a loading stroke."""
    if driver.compliance_active or driver.request('motion/check_motion').status != 0:
        raise RuntimeError('Transfer requires stationary position control')
    current = driver.position()
    above, lifted, across, aligned, hover, start = path
    # Seat compression may change Z slightly. Never correct lateral drift inside the holder.
    exit_pose = current[:2] + [above[2]] + current[3:]
    if current[2] >= above[2] or not pose_matches(exit_pose, above):
        raise RuntimeError('Unexpected position or orientation at holder')
    driver.move(exit_pose, monitor=check_load)
    if not pose_matches(driver.position(), above):
        raise RuntimeError('Holder clearance not reached')
    if lifted[2] > above[2]:
        driver.move(current[:2] + [lifted[2]] + current[3:], monitor=check_load)
    driver.move(across[:3] + current[3:], monitor=check_load)
    if not pose_matches(driver.position(), aligned):
        driver.move(aligned, monitor=check_load)
    driver.move(hover, probe=True, monitor=check_load)
    if not stop_at_hover:
        driver.move(start, probe=True, monitor=check_load)
    check_load()


def pick_indenter(driver, gripper, settings, *, stage=None):
    """Run from a worker with a spinning executor. Optionally transfer after seating."""
    if not settings['execute'] or settings['force_test']:
        raise ValueError('Pickup requires execution enabled and force_test disabled')
    pickup_path(settings)
    cycle = settings.get('pickup_scan_return', False)
    transfer = settings.get('pickup_to_start', False) or cycle
    if cycle:
        validate_return_speeds(settings)
    if (transfer and settings.get('pickup_only')) or (cycle and settings.get('pickup_to_start')):
        raise ValueError('Choose exactly one pickup mode')
    if transfer:
        transfer_path(settings)
    driver.wait_until_ready()
    if not gripper.ready():
        raise RuntimeError('RG2 driver unavailable')
    if driver.request('motion/check_motion').status != 0 or driver.compliance_active:
        raise RuntimeError('Pickup requires a stationary robot in position control')
    home = driver.position()
    if not pose_matches(home, settings['pickup_home_pose']):
        raise RuntimeError('Robot is not at the taught pickup home pose')
    above, pose = pickup_path(settings, home)
    path = transfer_path(settings, home) if transfer else None
    baseline = median(driver.force_z() for _ in range(3))

    def check_load():
        if abs(driver.force_z() - baseline) >= settings['seating_limit_n']:
            raise ForceLimitError('Unexpected load during pickup')

    try:
        if stage:
            stage('indenter_pick')
        for waypoint in approach_path(home, above):
            driver.move(waypoint, monitor=check_load)
        if not pose_matches(driver.position(), above):
            raise RuntimeError('Not above the indenter')
        check_load()
        gripper.open_full()
        check_load()
        # Reference the unloaded, open gripper before descent, never a preloaded grip.
        baseline = median(driver.force_z() for _ in range(3))
        driver.move(pose, probe=True, monitor=check_load)
        check_load()
        gripper.move(settings['indenter_grip_width_mm'])
        check_load()
        if stage:
            stage('level')
        seat_at_holder(driver, settings, baseline)
        if path:
            move_to_inspection(driver, path, check_load, stop_at_hover=cycle)
        return home
    except (Exception, KeyboardInterrupt):
        driver.abort()
        raise


def validate_return_speeds(settings):
    """Ensure the commanded final descent is slower even after travel speed limiting."""
    travel = settings['travel_velocity_mm_s']
    descent = settings['return_descent_mm_s']
    final = settings['return_final_mm_s']
    if (not all(map(math.isfinite, (travel, descent, final)))
            or not 0 < final < min(descent, travel)):
        raise ValueError('Require 0 < return_final_mm_s < both descent and travel speeds')


def return_path(settings, home, current):
    """Reverse the transfer from the last scan hover, then descend along holder Z."""
    above, release = pickup_path(settings, home)
    clearance = max(settings['transfer_z_mm'], above[2], current[2])
    raised = current[:2] + [clearance] + current[3:]
    aligned = raised[:3] + home[3:]
    across = above[:2] + [clearance] + home[3:]
    pause = release.copy()
    pause[2] = round(release[2] + RELEASE_APPROACH_MM, 9)
    return raised, aligned, across, above, pause, release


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
    raised, aligned, across, above, pause, release = return_path(settings, home, current)
    baseline = median(driver.force_z() for _ in range(3))
    descent = settings['return_descent_mm_s']

    def monitor():
        if abs(driver.force_z() - baseline) >= settings['seating_limit_n']:
            raise ForceLimitError('Unexpected load during indenter return')

    def require_stop(pose):
        if driver.request('motion/check_motion').status != 0 or not pose_matches(
                driver.position(), pose):
            raise RuntimeError(f'Unconfirmed stop at return Z={pose[2]:.2f}')
        monitor()

    try:
        for waypoint in (raised, aligned, across):
            if not pose_matches(driver.position(), waypoint):
                driver.move(waypoint, monitor=monitor)
        if not pose_matches(driver.position(), above):
            driver.move(above, monitor=monitor, speed_limit=descent)
        require_stop(above)
        driver.move(pause, monitor=monitor, speed_limit=descent)
        require_stop(pause)
        driver.move(release, monitor=monitor, speed_limit=settings['return_final_mm_s'])
        require_stop(release)
        gripper.open_full()
        # The weight on the wrist changes when the tool is released.
        baseline = median(driver.force_z() for _ in range(3))
        driver.move(above, monitor=monitor, speed_limit=descent)
        require_stop(above)
    except (Exception, KeyboardInterrupt):
        driver.abort()
        raise
