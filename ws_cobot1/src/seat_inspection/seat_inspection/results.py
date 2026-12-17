"""측정 순서와 무관하게 지점별 결과를 실제 행·열 위치에 맞춰 저장한다."""

import csv
from datetime import datetime
from itertools import groupby
import json
from zoneinfo import ZoneInfo

from .stiffness import analyze_scan


# 원시 샘플은 JSON에, 격자 요약은 CSV와 한국 시간 기준 이름의 히트맵에 저장한다.
POINT_FIELDS = (
    'item_id', 'kind', 'point_idx', 'zone', 'tool', 'group', 'x_mm', 'y_mm',
    'contact_base_z_mm', 'read_base_z_mm', 'contact_z_mm', 'depth_mm',
    'force_n', 'compliance_mm_per_n', 'ok', 'status',
)


def write_results(node, result, output):
    settings = result['settings']
    points = result['points']
    temporary = output.with_suffix('.tmp')
    x0, y0 = settings['start_pose'][:2]
    spatial_order = sorted(points, key=lambda point: (point['row'], point['col']))
    result['grid'] = [
        [
            {
                **{key: point.get(key) for key in POINT_FIELDS},
                'x_offset_mm': point['x_mm'] - x0,
                'y_offset_mm': point['y_mm'] - y0,
            }
            for point in row
        ]
        for _, row in groupby(spatial_order, key=lambda point: point['row'])
    ]
    if (result['status'] == 'COMPLETE' and len(points) == 27 and not settings['force_test']
            and 'analysis' not in result):
        try:
            result['analysis'] = analyze_scan(result)
        except (OSError, ValueError, KeyError, TypeError) as error:
            # Preserve the raw measurements even if analysis rejects their metadata.
            result['analysis_error'] = str(error)
            node.get_logger().error(f'PRESS27 analysis skipped: {error}')
    payload = json.dumps(result, indent=2, allow_nan=False)
    temporary.write_text(payload + '\n', encoding='utf-8')
    temporary.replace(output)
    if not settings['force_test']:
        table = output.with_suffix('.csv')
        with table.open('w', newline='', encoding='utf-8') as stream:
            writer = csv.writer(stream)
            analysis = result.get('analysis')
            extra = ('stiffness_n_per_mm', 'inverse_compliance_n_per_mm',
                     'relative_stiffness_pct', 'threshold_pct', 'thickness_delta_mm')
            status = analysis['stiffness_status'] if analysis else 'NOT_ANALYZED'
            writer.writerow(('row', 'col', *POINT_FIELDS, *extra, 'stiffness_status',
                             'suspect_reasons'))
            for point in spatial_order:
                data = analysis['points'][point['point_idx'] - 1] if analysis else {}
                writer.writerow((point['row'] + 1, point['col'] + 1,
                                 *(point.get(key) for key in POINT_FIELDS),
                                 *(data.get(key) for key in extra), status,
                                 '|'.join(data.get('reasons', []))))
        node.get_logger().info(f'Point heights: {table.resolve()}')
        from .heatmap import save_compression_heatmap

        started = datetime.fromtimestamp(
            result['started_unix_ns'] // 1_000_000_000, tz=ZoneInfo('Asia/Seoul'),
        )
        heatmap = output.with_name(f'{started:%Y_%m_%d_%H_%M_%S}_heatmap.png')
        save_compression_heatmap(result['grid'], heatmap, settings['contact_force_n'],
                                 settings['target_force_n'], settings['sheet_side_mm'])
        node.get_logger().info(f'Compression heatmap: {heatmap.resolve()}')
    node.get_logger().info(f'Scan result: {output.resolve()}')
    if settings.get('print_result', True):     # off in the integrated cell (cell.launch)
        print(payload, flush=True)
