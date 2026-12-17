"""단일 지점의 힘과 TCP 높이를 측정하고 접촉 높이와 압축 특성을 계산한다."""

from statistics import median
from time import monotonic, sleep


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


def crossing_height(samples, index, threshold):
    """Interpolate the rising crossing without extrapolating a missing lower sample."""
    high = samples[index]
    if high['force_n'] == threshold:
        return high['z_mm']
    if index == 0:
        return None
    low = samples[index - 1]
    if not low['force_n'] < threshold < high['force_n']:
        return None
    fraction = (threshold - low['force_n']) / (high['force_n'] - low['force_n'])
    return low['z_mm'] + fraction * (high['z_mm'] - low['z_mm'])


class ForceLimitError(RuntimeError):
    """A measurement exceeded its permitted force (EX-06)."""


# 한 지점에서 기준 힘을 잡고 순응 하강하며 접촉 및 목표 힘 높이를 기록한 뒤 이동 높이로 복귀한다.
def measure_point(driver, settings, point, scan_zero, hover, on_sample=None):
    """
    Measure contact and loading, then return to the approach height.

    on_sample(point, sample): called for each loading sample below the start height
    (force_n and depth_mm so far), e.g. to show the stroke live on the HMI.
    """
    pose = point['target_pose']
    floor_z = pose[2] - settings['descent_depth_mm']
    target_force = settings['target_force_n']
    maximum_force = settings['probe_max_force_n']

    # 현재 BASE Z 힘을 읽고 스캔 시작 기준 대비 과부하를 검사한다.
    def check_force(*, loading=False):
        raw = driver.force_z()
        limit = maximum_force if loading else settings['max_force_n']
        if abs(raw - scan_zero) >= limit:
            raise ForceLimitError('Scan force limit reached')
        return raw

    samples = point['samples'] = []
    point.update(status='IN_PROGRESS', ok=False, contact_z_mm=None, depth_mm=None,
                 force_n=None, contact_base_z_mm=None, read_base_z_mm=None,
                 compliance_mm_per_n=None)
    # Pre-transition readings protect the transition only, not the contact calculation.
    before = float(median(check_force() for _ in range(3)))
    point.update(pre_compliance_fz_n=before, scan_reference_fz_n=float(scan_zero),
                 baseline_method='command_fallback')

    def check_transition():
        raw = check_force()
        if abs(raw - before) >= target_force:
            raise RuntimeError('Target force reached before the measurement stroke')
        return raw

    driver.enable_compliance(check_transition)
    sleep(settings['probe_start_delay_s'])

    stream = driver.probe_stream
    point['sample_source'] = stream.topic

    # Use the same RT snapshot for the command reference and the starting Z.
    def start_loading(start):
        nonlocal started
        stamp, start_z, zero = stream.read(fresh=True)
        if abs(zero - scan_zero) >= settings['max_force_n']:
            raise ForceLimitError('Scan force limit reached before descent')
        if abs(zero - before) >= target_force:
            raise RuntimeError('Target force reached before the measurement stroke')
        point['command_fz_n'] = point['baseline_fz_n'] = zero
        point['baseline_z_mm'] = start_z
        samples.append({'time_s': 0.0, 'force_time_s': 0.0, 'z_mm': start_z,
                        'rt_time_stamp': stamp, 'processed_s': 0.0,
                        'force_z_raw_n': zero, 'force_n': 0.0,
                        'phase': 'command', 'depth_mm': 0.0})
        if min(start[2], start_z) <= floor_z + 0.1:
            raise RuntimeError('Already at measurement depth limit before descent')
        started = monotonic()

    started = None
    seeking_descent = True
    contact_index = None
    depth_limit = floor_z
    limit_reached = False

    # 하강 샘플을 수집하고 첫 접촉, 목표 힘 통과 높이, 허용 압축 깊이를 갱신한다.
    def record_loading():
        nonlocal contact_index, depth_limit, limit_reached, seeking_descent
        stamp, z, raw = stream.read()
        received_s = monotonic() - started
        force_time = stamp - samples[0]['rt_time_stamp']
        command_delta = abs(raw - point['command_fz_n'])
        # Confirm two falling Z readings, then use the FIRST one, not the confirmation.
        # Never zero against a sample already below the known free-space height.
        if seeking_descent and len(samples) >= 2:
            prior, first = samples[-2:]
            if prior['z_mm'] > first['z_mm'] > z and first['z_mm'] >= pose[2]:
                seeking_descent = False
                point.update(baseline_method='first_descending_fz',
                             baseline_fz_n=first['force_z_raw_n'], baseline_z_mm=first['z_mm'],
                             baseline_time_s=first['time_s'])
                first.update(phase='descent_start', force_n=0.0)
        if z <= pose[2]:
            seeking_descent = False
        force = abs(raw - point['baseline_fz_n'])
        sample = {'time_s': force_time, 'force_time_s': force_time, 'rt_time_stamp': stamp,
                  'processed_s': received_s, 'z_mm': z, 'force_z_raw_n': raw, 'force_n': force,
                  'phase': 'approach', 'depth_mm': 0.0}
        samples.append(sample)
        if abs(raw - scan_zero) >= maximum_force:
            raise ForceLimitError('Scan force limit reached')
        if max(force, command_delta) >= maximum_force:
            raise ForceLimitError('Point force limit reached')
        if z > pose[2]:
            sample['phase'] = 'above_start'
            if max(force, command_delta) >= target_force:
                raise RuntimeError('Target force reached above measurement start height')
            contact_index = None
            return

        if point['contact_base_z_mm'] is None:
            if force < settings['contact_force_n']:
                contact_index = None
            else:
                if contact_index is None:
                    contact_index = len(samples) - 1
                if contact_index < len(samples) - 1 or force >= target_force:
                    contact_z = crossing_height(
                        samples, contact_index, settings['contact_force_n'])
                    if contact_z is None or contact_z > pose[2]:
                        raise RuntimeError('Missing sample below contact force at stroke start')
                    first = samples[contact_index]
                    first.update(phase='compression', depth_mm=contact_z - first['z_mm'])
                    point['contact_base_z_mm'] = contact_z
                    board_z = settings['board_z_mm']
                    if board_z is not None:
                        point['contact_z_mm'] = contact_z - board_z
                    depth_limit = max(floor_z, contact_z - settings['max_compliance_depth_mm'])
        if point['contact_base_z_mm'] is not None:
            sample.update(phase='compression', depth_mm=point['contact_base_z_mm'] - z)
        if point['read_base_z_mm'] is None and force >= target_force:
            crossing_z = crossing_height(samples, len(samples) - 1, target_force)
            if crossing_z is None:
                raise RuntimeError('Missing sample below target force')
            point['read_base_z_mm'] = crossing_z
            # The interpolated height and force describe the same threshold crossing.
            point['force_n'] = target_force
            point['depth_mm'] = point['contact_base_z_mm'] - crossing_z
        if on_sample is not None:
            on_sample(point, sample)

        # Stop on measured depth, including the contact-relative compression limit.
        if z <= depth_limit + 0.1:
            limit_reached = True
        if z < depth_limit - 0.5:
            raise RuntimeError(f'Exceeded depth limit: Z={z:.2f}, limit={depth_limit:.2f}')

    # Hold the settled XY and orientation; only change base Z for this stroke.
    target = driver.position()
    target[2] = floor_z
    driver.move(
        target, probe=True, monitor=record_loading, on_probe_start=start_loading,
        stop_when=lambda: point['read_base_z_mm'] is not None or limit_reached,
    )
    driver.disable_compliance()
    if point['read_base_z_mm'] is not None:
        # A single jump across both thresholds still lacks an independent loading sample.
        valid = point['depth_mm'] > 0 and samples[contact_index]['force_n'] < target_force
        point['status'] = 'OK' if valid else 'INVALID_DEPTH'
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
    # Initial release can still carry the full probe load. Restore the transfer
    # limit as soon as the cushion unloads and before any lateral travel.
    loaded = True

    def monitor_release():
        nonlocal loaded
        raw = check_force(loading=loaded)
        if abs(raw - point['baseline_fz_n']) >= maximum_force:
            raise ForceLimitError('Point force limit reached during unloading')
        if abs(raw - scan_zero) < settings['max_force_n']:
            loaded = False

    driver.move(hover, monitor=monitor_release)
    check_force()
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
