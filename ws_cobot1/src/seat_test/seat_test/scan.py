"""격자 경로와 측정 순서, 지점 간 이동, 사용자 홈 복귀를 관리한다."""

from pathlib import Path
from statistics import median
from uuid import uuid4

from seat_test.dsr_driver import DsrDriver
from seat_test.measurement import measure_force_test, measure_point
from seat_test.results import write_results


# 열마다 행의 순서를 뒤집어 인접 지점끼리 이어지는 BASE 좌표 목록을 만든다.
def measurement_points(settings):
    """Visit adjacent rows in alternating directions down each grid column."""
    x, y, z, *orientation = settings['start_pose']
    rows = range(settings['count_y'])
    return [
        {
            'row': row, 'col': col, 'status': 'NOT_MEASURED',
            'target_pose': [
                x + col * settings['spacing_x_mm'],
                y + row * settings['spacing_y_mm'],
                z, *orientation,
            ],
        }
        for col in range(settings['count_x'])
        for row in (rows if col % 2 == 0 else reversed(rows))
    ]


# 측정점을 순서대로 실행하고 정상 종료 시 사용자 홈으로 복귀한다. 중단돼도 부분 결과를 저장한다.
def save_scan(node, settings, points):
    """Run the scan, then save and print the complete or partial result."""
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
    driver = DsrDriver(node, settings)
    try:
        driver.wait_until_ready()
        node.get_logger().info('Positioning the robot at the first measurement point')
        first = points[0]['target_pose'].copy()
        grid_hovers = []
        if not settings['force_test']:
            first[2] += 20.0
            for point in points:
                hover = point['target_pose'].copy()
                hover[2] = first[2]
                grid_hovers.append(hover)
        driver.move_to_scan_start(first, grid_hovers=grid_hovers)
        scan_zero = median(driver.force_z() for _ in range(3))
        node.get_logger().info(f'Starting measurement at {len(points)} point(s)')
        try:
            for index, point in enumerate(points):
                if settings['force_test']:
                    measure_force_test(driver, settings, point, scan_zero)
                else:
                    hover = grid_hovers[index]
                    if index:
                        # 쿠션 위에서 다음 지점으로 수평 이동할 때 전체 스캔의 힘 상한을 감시한다.
                        def monitor_transfer():
                            if abs(driver.force_z() - scan_zero) >= settings['max_force_n']:
                                raise RuntimeError('Force limit reached during transfer')

                        driver.move(hover, monitor=monitor_transfer)
                    measure_point(driver, settings, point, scan_zero, hover)
                    node.get_logger().info(
                        f"[{point['row'] + 1}, {point['col'] + 1}] {point['status']} "
                        f"contact Z={point['contact_height_mm']}, 10 N Z={point['height_at_10n_mm']}",
                    )
        except (Exception, KeyboardInterrupt):
            point['status'] = 'ABORTED'
            driver.abort()
            raise
        if not settings['force_test']:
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
