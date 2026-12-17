"""격자 경로와 측정 순서, 지점 간 이동, 사용자 홈 복귀를 관리한다."""

import math
from pathlib import Path
from statistics import median
from time import monotonic
from uuid import uuid4

from rclpy.qos import QoSProfile, ReliabilityPolicy

from .bands import analyze_bands, score_extra, validate_bands
from .check9 import run_check9
from .dsr_driver import DsrDriver
from .measurement import ForceLimitError, measure_force_test, measure_point
from .point_data import MeasurePoint, new_point, to_live_point, to_measure_point
from .results import write_results
from .stiffness import analyze_scan

LIVE_HZ = 25.0      # /inspection/live: samples of the stroke in progress (HMI graphs)


def measurement_points(settings, item_id=None):
    """Scan each row in +X, shifting every second row by half a pitch."""
    if item_id is None:
        item_id = settings.get('item_id', 0)
    x, y, z, *orientation = settings['start_pose']
    points = []
    for row in range(settings['count_y']):
        stagger = row % 2 if settings['count_x'] > 1 else 0
        for col in range(settings['count_x'] - stagger):
            pose = [x + (col + 0.5 * stagger) * settings['spacing_x_mm'],
                    y + row * settings['spacing_y_mm'], z, *orientation]
            point = new_point(pose, item_id=item_id, kind=MeasurePoint.PRESS27,
                              point_idx=len(points) + 1)
            edge = row in (0, settings['count_y'] - 1) or (
                not stagger and col in (0, settings['count_x'] - 1))
            point.update(row=row, col=col, group='EDGE' if edge else 'INNER')
            points.append(point)
    return points


class Check9Incomplete(Exception):
    """A CHECK9 stroke finished without a valid reading."""


def run_scan(driver, settings, points, *, on_point=None, result=None, log=None, on_start=None,
             on_event=None, on_sample=None):
    """
    Run one set of points without returning home or writing files.

    on_start(point) runs before each point is pressed, on_point(point) after it.
    on_event('suspects', [point_idx, ...]) after PRESS27, on_event('region', region)
    after each CHECK9 region.
    on_sample(point, sample) runs for each loading sample during the stroke (live view).
    """
    if not settings['execute']:
        raise ValueError('Motion disabled (execute=false)')
    direct = settings.get('gripper_scan', False)
    adaptive = direct and settings.get('gripper_check9', False) and not settings['force_test']
    if adaptive:
        validate_bands(settings)
        if (settings['count_x'], settings['count_y']) != (5, 6) or len(points) != 27:
            raise ValueError('Gripper CHECK9 requires the PRESS27 grid')
    if direct:
        for point in points:
            point['tool'] = MeasurePoint.FINGER
    first = points[0]['target_pose'].copy()
    hovers = []
    if not settings['force_test']:
        hovers = [point['target_pose'].copy() for point in points]
        first = hovers[0]
    driver.move_to_scan_start(first, grid_hovers=hovers)
    scan_zero = median(driver.force_z() for _ in range(3))

    def monitor_transfer():
        if abs(driver.force_z() - scan_zero) >= settings['max_force_n']:
            raise ForceLimitError('Force limit reached during transfer')

    retries = settings.get('point_retries', 0)

    def press(point, hover, transfer):
        attempt = 0
        if on_start:
            on_start(point)
        while True:
            try:
                if settings['force_test']:
                    measure_force_test(driver, settings, point, scan_zero)
                    point['ok'] = True
                else:
                    if transfer:
                        driver.move(hover, monitor=monitor_transfer)
                    live = {'on_sample': on_sample} if on_sample else {}
                    measure_point(driver, settings, point, scan_zero, hover, **live)
                break
            except (Exception, KeyboardInterrupt) as error:
                driver.abort()
                status = 'FORCE_LIMIT' if isinstance(error, ForceLimitError) else 'ABORTED'
                point.update(status=status, ok=False, error=str(error))
                if retry_point(point, hover, error, attempt):
                    attempt += 1
                    transfer = False
                    continue
                if on_point and status == 'FORCE_LIMIT':
                    on_point(point)
                raise
        if on_point:
            on_point(point)
        return point['ok']

    def retry_point(point, hover, error, attempt):
        """
        Press a failed point once more (point_retries): lift to its hover first.

        Never after a force limit, a pause or stop (check_interrupt raises), or in
        force_test mode. If the lift itself fails, the first error stands.
        """
        if (attempt >= retries or isinstance(error, (ForceLimitError, KeyboardInterrupt))
                or settings['force_test'] or hover is None):
            return False
        interrupted = getattr(driver, 'check_interrupt', None)
        if interrupted:
            interrupted()
        if log:
            log(f"#{point.get('point_idx')} 측정 실패, 다시 누름 ({attempt + 1}/{retries}): {error}")
        try:
            driver.move(hover, monitor=monitor_transfer)
        except Exception:
            driver.abort()
            return False
        point.setdefault('retry_errors', []).append(str(error))
        return True

    for index, point in enumerate(points):
        if not press(point, hovers[index] if hovers else None, index > 0):
            return False

    legacy = not direct and settings['stiffness_reference_file'] and not settings['force_test']
    if len(points) == 27 and (adaptive or legacy):
        if result is None:
            result = {}
        analyze = analyze_bands if adaptive else analyze_scan
        analysis = analyze({'settings': settings, 'points': points, 'status': 'COMPLETE'})
        result['analysis'] = analysis
        extra = result['check9_points'] = []

        if log:
            queue = (analysis['check9_queue'] if adaptive else
                     [p['point_idx'] for p in analysis['suspects']])
            log(f"CHECK9 {analysis.get('selection', 'legacy')} priority: {queue}")
        if on_event:
            on_event('suspects', list(analysis.get('check9_queue')
                                      or [p['point_idx'] for p in analysis['suspects']]))

        def measure(x, y, parent, phase):
            pose = [x, y, *settings['start_pose'][2:]]
            point = new_point(pose, item_id=points[0]['item_id'], kind=MeasurePoint.CHECK9)
            point.update(parent_idx=parent, phase=phase, zone=parent)
            if direct:
                point['tool'] = MeasurePoint.FINGER
            extra.append(point)
            if not press(point, pose, True):
                raise Check9Incomplete
            return point

        try:
            result['check9_regions'] = []
            run_check9(analysis, measure, settings=settings, regions=result['check9_regions'],
                       log=log, on_region=(lambda r: on_event('region', r)) if on_event else None)
        except Check9Incomplete:
            return False
    return True


# 측정점을 순서대로 실행하고 정상 종료 시 사용자 홈으로 복귀한다. 중단돼도 부분 결과를 저장한다.
def save_scan(node, settings, points, *, driver=None, after_scan=None, on_point=None,
              on_start=None, on_event=None):
    """Run the scan, save and print the result, return it (on_point: per finished point)."""
    scan_id = uuid4().hex
    result = {
        'scan_id': scan_id,
        'frame': 'robot_base',
        'started_unix_ns': node.get_clock().now().nanoseconds,
        'settings': settings,
        'points': points,
        'status': 'ABORTED',
    }
    directory = Path(settings['output_dir']).expanduser()
    directory.mkdir(parents=True, exist_ok=True)
    output = directory / f'{scan_id}.json'
    if driver is None:
        driver = DsrDriver(node, settings)
    try:
        driver.wait_until_ready()

        publisher = live_publisher = None
        uncalibrated = settings.get('board_z_mm') is None
        if not settings['force_test']:
            qos = QoSProfile(depth=50, reliability=ReliabilityPolicy.RELIABLE)
            publisher = node.create_publisher(MeasurePoint, '/inspection/point', qos)
            live_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
            live_publisher = node.create_publisher(MeasurePoint, '/inspection/live', live_qos)
            if uncalibrated:
                node.get_logger().warning('board_z_mm unset: contact_z_mm will be NaN')

        def scored(point):
            # CHECK9 points are published before run_check9 scores them; score a copy
            # against the PRESS27 reference so stiffness_pct is known. PRESS27 points
            # stay NaN: the reference needs all 27.
            analysis = result.get('analysis') or {}
            if (point['kind'] != MeasurePoint.CHECK9 or not point['ok']
                    or analysis.get('method') != 'bands' or 'physical_loss_pct' in point):
                return point
            try:
                return {**point, **score_extra(point, analysis['reference'], settings)}
            except (KeyError, ValueError):
                return point

        relative = {}

        def thickness(point):
            # No board_z_mm: send the contact height relative to the sheet's first
            # measured point (mm, + = thicker), so the live map still shows it.
            # The final thickness_map is relative to the group median instead.
            z = point.get('contact_base_z_mm')
            if not uncalibrated or not point['ok'] or z is None or not math.isfinite(z):
                return point
            ref = relative.setdefault('z', z)
            return {**point, 'contact_z_mm': z - ref}

        def log_point(point):
            if publisher is not None:
                try:
                    publisher.publish(to_measure_point(thickness(scored(point)),
                                                       uncalibrated=uncalibrated))
                except (ValueError, RuntimeError, AssertionError) as exc:
                    node.get_logger().error(f'/inspection/point publish failed: {exc}')
            label = (f"CHECK9 #{point['parent_idx']} {point['phase']} "
                     f"({point['x_mm']}, {point['y_mm']})" if 'parent_idx' in point
                     else f"#{point['point_idx']}")
            node.get_logger().info(
                f"{label} {point['status']} "
                f"BASE Z={point.get('contact_base_z_mm')}, depth={point.get('depth_mm')}"
            )
            if on_point is not None:
                on_point(point)

        last_live = {'point': None, 't': 0.0}

        def live(point, sample):
            # The stroke in progress for the HMI, at most LIVE_HZ per point. Never let a
            # publish problem disturb the measurement.
            now = monotonic()
            if live_publisher is None or (last_live['point'] is point
                                          and now - last_live['t'] < 1.0 / LIVE_HZ):
                return
            last_live.update(point=point, t=now)
            try:
                live_publisher.publish(to_live_point(point, sample))
            except Exception:  # noqa: B902
                pass

        complete = run_scan(driver, settings, points, on_point=log_point, result=result,
                            log=node.get_logger().info, on_start=on_start, on_event=on_event,
                            on_sample=live)
        if not complete:
            result['status'] = 'INCOMPLETE'
            attempted = points + result.get('check9_points', [])
            failed = next(point for point in attempted if not point['ok'])
            idx = failed.get('parent_idx', failed['point_idx'])
            raise RuntimeError(f"Point {idx}: {failed['status']}")
        if after_scan is not None:
            last = (result.get('check9_points') or points)[-1]
            after_scan(last['target_pose'].copy())
        elif not settings['force_test'] and not settings.get('gripper_scan'):
            try:
                driver.return_to_user_home()
            except (Exception, KeyboardInterrupt):
                driver.abort()
                raise
        result['status'] = 'COMPLETE'
    except (Exception, KeyboardInterrupt) as error:
        result['error'] = str(error) or type(error).__name__
        raise
    finally:
        write_results(node, result, output)
    return result
