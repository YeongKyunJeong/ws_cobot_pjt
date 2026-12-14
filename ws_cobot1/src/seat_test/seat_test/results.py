"""측정 순서와 무관하게 지점별 결과를 실제 행·열 위치에 맞춰 저장한다."""

import csv
import json
from datetime import datetime
from zoneinfo import ZoneInfo


# 원시 샘플은 JSON에, 격자 요약은 CSV와 한국 시간 기준 이름의 히트맵에 저장한다.
def write_results(node, result, output):
    settings = result["settings"]
    points = result["points"]
    temporary = output.with_suffix(".tmp")
    width = settings['count_x']
    spatial_order = sorted(points, key=lambda point: (point['row'], point['col']))
    result['grid'] = [
        [
            {
                'status': point['status'],
                'contact_height_mm': point.get('contact_height_mm'),
                'height_at_10n_mm': point.get('height_at_10n_mm'),
                'compliance_mm_per_n': point.get('compliance_mm_per_n'),
            }
            for point in spatial_order[offset:offset + width]
        ]
        for offset in range(0, len(points), width)
    ]
    payload = json.dumps(result, indent=2, allow_nan=False)
    temporary.write_text(payload + '\n', encoding='utf-8')
    temporary.replace(output)
    if not settings['force_test']:
        table = output.with_suffix('.csv')
        with table.open('w', newline='', encoding='utf-8') as stream:
            writer = csv.writer(stream)
            writer.writerow(('row', 'col', 'x_mm', 'y_mm', 'contact_z_mm', 'z_at_10n_mm', 'status'))
            for point in spatial_order:
                writer.writerow((point['row'] + 1, point['col'] + 1, *point['target_pose'][:2],
                                 point.get('contact_height_mm'), point.get('height_at_10n_mm'),
                                 point['status']))
        node.get_logger().info(f'Point heights: {table.resolve()}')
        from seat_test.heatmap import save_compression_heatmap

        started = datetime.fromtimestamp(
            result['started_unix_ns'] // 1_000_000_000, tz=ZoneInfo('Asia/Seoul'),
        )
        heatmap = output.with_name(f'{started:%Y_%m_%d_%H_%M_%S}_heatmap.png')
        save_compression_heatmap(result['grid'], heatmap)
        node.get_logger().info(f'Compression heatmap: {heatmap.resolve()}')
    node.get_logger().info(f'Scan result: {output.resolve()}')
    print(payload, flush=True)
