"""단일 지점의 힘과 TCP 높이를 측정하고 접촉 높이와 압축 특성을 계산한다."""

from statistics import median
from time import monotonic


# 지정한 두 압축 깊이 사이의 변위 차이를 힘 차이로 나눠 mm/N 값을 구한다.
def compliance_at_depths(samples, start, end):
    """Compute Δdepth/Δforce from the first loading pass through the interval."""
    # 목표 깊이를 사이에 둔 두 샘플로 힘을 선형 보간한다.
    def force_at(depth):
        """Interpolate the force at a depth bracketed by loading samples."""
        if samples[0]['depth_mm'] == depth:
            return samples[0]['force_n']
        for first, second in zip(samples, samples[1:]):
            lower, upper = first['depth_mm'], second['depth_mm']
            if lower <= depth <= upper and upper > lower:
                ratio = (depth - lower) / (upper - lower)
                return first['force_n'] + ratio * (second['force_n'] - first['force_n'])
        return None

    first, last = force_at(start), force_at(end)
    if first is None or last is None or last - first <= 1e-6:
        return None
    return (end - start) / (last - first)


class ForceLimitError(RuntimeError):
    """A measurement exceeded its permitted force (EX-06)."""


# 한 지점에서 기준 힘을 잡고 순응 하강하며 접촉 및 목표 힘 높이를 기록한 뒤 이동 높이로 복귀한다.
def measure_point(driver, settings, point, scan_zero, hover):
    """Measure contact and loading, then return to the approach height."""
    pose = point['target_pose']
    floor_z = pose[2] - settings['descent_depth_mm']
    target_force = settings['target_force_n']
    maximum_force = settings['max_force_n']

    # 현재 BASE Z 힘을 읽고 스캔 시작 기준 대비 과부하를 검사한다.
    def check_force():
        raw = driver.force_z()
        if abs(raw - scan_zero) >= maximum_force:
            raise ForceLimitError('Scan force limit reached')
        return raw

    samples = point['samples'] = []
    point.update(status='IN_PROGRESS', ok=False, contact_z_mm=None, depth_mm=None,
                 force_n=None, contact_base_z_mm=None, read_base_z_mm=None,
                 compliance_mm_per_n=None)
    # run_scan already positioned the TCP at this point before the stroke.
    check_force()
    zero = median(check_force() for _ in range(3))
    point['baseline_fz_n'] = zero

    # 순응제어 전환 중 측정 하강 전에 이미 목표 힘에 도달했는지 검사한다.
    def check_transition():
        if abs(check_force() - zero) >= target_force:
            raise RuntimeError('Target force reached before the measurement stroke')

    driver.enable_compliance(check_transition)
    started = monotonic()
    contact_index = None
    depth_limit = floor_z
    limit_reached = False

    # 하강 샘플을 수집하고 첫 접촉, 목표 힘 통과 높이, 허용 압축 깊이를 갱신한다.
    def record_loading():
        nonlocal contact_index, depth_limit, limit_reached
        raw = check_force()
        z = driver.position()[2]
        force = abs(raw - zero)
        if z > pose[2]:
            if force >= target_force:
                raise RuntimeError('Target force reached above measurement start height')
            return
        previous = samples[-1] if samples else None
        sample = {'time_s': monotonic() - started, 'z_mm': z, 'force_z_raw_n': raw,
                  'force_n': force, 'phase': 'approach', 'depth_mm': 0.0}
        samples.append(sample)
        if force >= maximum_force:
            raise ForceLimitError('Point force limit reached')

        if point['contact_base_z_mm'] is None:
            if force < settings['contact_force_n']:
                contact_index = None
            else:
                if contact_index is None:
                    contact_index = len(samples) - 1
                if contact_index < len(samples) - 1 or force >= target_force:
                    contact_z = samples[contact_index]['z_mm']
                    point['contact_base_z_mm'] = contact_z
                    board_z = settings['board_z_mm']
                    if board_z is not None:
                        point['contact_z_mm'] = contact_z - board_z
                    depth_limit = max(floor_z, contact_z - settings['max_compliance_depth_mm'])
        if point['contact_base_z_mm'] is not None:
            sample.update(phase='compression', depth_mm=point['contact_base_z_mm'] - z)
        if point['read_base_z_mm'] is None and force >= target_force:
            crossing_z = z
            if previous is not None and previous['force_n'] < target_force:
                fraction = (target_force - previous['force_n']) / (force - previous['force_n'])
                crossing_z = previous['z_mm'] + fraction * (z - previous['z_mm'])
            point['read_base_z_mm'] = crossing_z
            # The interpolated height and force describe the same threshold crossing.
            point['force_n'] = target_force
            point['depth_mm'] = point['contact_base_z_mm'] - crossing_z

        # Stop on measured depth, including the contact-relative compression limit.
        if z <= depth_limit + 0.1:
            limit_reached = True
        if z < depth_limit - 0.5:
            raise RuntimeError(f'Exceeded depth limit: Z={z:.2f}, limit={depth_limit:.2f}')

    # Hold the settled XY and orientation; only change base Z for this stroke.
    target = driver.position()
    target[2] = floor_z
    driver.move(
        target, probe=True, monitor=record_loading,
        stop_when=lambda: point['read_base_z_mm'] is not None or limit_reached,
    )
    driver.disable_compliance()
    if point['read_base_z_mm'] is not None:
        point['status'] = 'OK' if point['depth_mm'] > 0 else 'INVALID_DEPTH'
    elif limit_reached:
        point['status'] = ('NO_CONTACT' if point['contact_base_z_mm'] is None
                           else 'TARGET_NOT_REACHED')
    else:
        raise RuntimeError('Probe stopped before target force or depth limit')
    if point['contact_base_z_mm'] is not None:
        point['compliance_mm_per_n'] = compliance_at_depths(
            samples[contact_index:],
            settings['depth_range_start_mm'], settings['depth_range_end_mm'],
        )

    if point['contact_z_mm'] is not None and point['contact_z_mm'] <= 0:
        point['status'] = 'INVALID_HEIGHT'
    driver.move(hover, monitor=check_force)
    point['ok'] = point['status'] == 'OK'
    return point


# 지정 깊이까지 한 번 하강해 힘 변화량의 최댓값과 끝점 값을 기록하고 복귀한다.
def measure_force_test(driver, settings, point, zero):
    """Record a single fixed-depth loading stroke and the force at its endpoint."""
    start = point['target_pose']
    target = start.copy()
    target[2] -= settings['descent_depth_mm']
    started = monotonic()
    samples = point['samples'] = []
    point.update(baseline_fz_n=zero, peak_delta_fz_n=0.0, status='IN_PROGRESS')

    # 현재 높이와 기준 대비 힘을 기록하고 단일점 테스트의 힘 상한을 검사한다.
    def sample():
        raw = driver.force_z()
        z = driver.position()[2]
        delta = abs(raw - zero)
        samples.append({'time_s': monotonic() - started, 'z_mm': z, 'depth_mm': start[2] - z,
                        'force_z_raw_n': raw, 'force_n': delta})
        point['peak_delta_fz_n'] = max(point['peak_delta_fz_n'], delta)
        if delta >= settings['max_force_n']:
            raise RuntimeError(f'Force test stopped at Z={z:.2f} mm, ΔFz={delta:.2f} N')

    driver.move(target, probe=True, monitor=sample)
    point['end_delta_fz_n'] = samples[-1]['force_n']
    driver.node.get_logger().info(
        f"Z={samples[-1]['z_mm']:.2f} mm, end ΔFz={point['end_delta_fz_n']:.2f} N, "
        f"peak ΔFz={point['peak_delta_fz_n']:.2f} N",
    )

    # 단일점 측정 후 복귀할 때에도 힘 상한을 감시한다.
    def monitor_return():
        if abs(driver.force_z() - zero) >= settings['max_force_n']:
            raise RuntimeError('Force limit reached on return')

    driver.move(start, probe=True, monitor=monitor_return)
    point['status'] = 'OK'
