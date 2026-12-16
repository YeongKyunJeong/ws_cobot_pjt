"""Collect one labelled PRESS27 scan per invocation and summarize a 16-scan set."""

import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
from statistics import mean, stdev
import subprocess

from .parameters import config_path, DEFAULTS
from .stiffness import _measurements, calibrate


LABELS = [f'{sheet}_{face}_{angle:03d}' for sheet in 'AB' for face in ('front', 'back')
          for angle in (0, 90, 180, 270)]


def folder(root, number):
    return root / f'{number:02d}_{LABELS[number-1]}'


def latest(root, number):
    """Choose only the latest valid attempt for this slot, retaining every raw file."""
    for path in sorted(folder(root, number).glob('*/*.json'), reverse=True):
        try:
            data = json.loads(path.read_text())
            rows, _, _ = _measurements(data)
            if (len(rows) == 27 and data['scan_id'] and data['settings']['item_id'] == number
                    and not data['settings'].get('stiffness_reference_file')
                    and all(p['item_id'] == number for p in data['points'])):
                return path, data
        except (KeyError, ValueError, TypeError, IndexError):
            continue
    return None


def summarize(root):
    """Write summaries only when all sixteen distinct orientations are complete."""
    selected = [latest(root, n) for n in range(1, 17)]
    missing = [i for i, record in enumerate(selected, 1) if record is None]
    if missing:
        print(f'완료 {16-len(missing)}/16 · 남은 회차 {missing}')
        return
    paths, scans = zip(*selected)
    reference = calibrate(*scans)
    for key in ('start_pose', 'probe_velocity_mm_s', 'compliance_stiffness'):
        if any(s['settings'][key] != scans[0]['settings'][key] for s in scans):
            raise ValueError(f'회차별 설정이 다릅니다: {key}')
    reference['sources'] = {k: str(p.relative_to(root)) for k, p in zip(LABELS, paths)}
    grids = [_measurements(s)[0] for s in scans]
    depth = [{p['point_idx']: p['depth_mm'] for p in s['points']} for s in scans]
    table = root / 'normal_27.csv'
    with table.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['point_idx', 'x_mm', 'y_mm', 'group', 'mean_depth_mm', 'sd_depth_mm',
                         'mean_n_per_mm', 'sd_n_per_mm', *[k + '_n_per_mm' for k in LABELS]])
        for site in zip(*grids):
            p = site[0]
            values = [r['stiffness_n_per_mm'] for r in site]
            depths = [d[p['point_idx']] for d in depth]
            writer.writerow([p['point_idx'], p['x_mm'], p['y_mm'], p['group'],
                             mean(depths), stdev(depths), mean(values), stdev(values), *values])
    output = root / 'normal_reference.json'
    temporary = output.with_suffix('.tmp')
    temporary.write_text(json.dumps(reference, indent=2, allow_nan=False) + '\n')
    temporary.replace(output)
    print(f"완료 16/16 · 432점 평균 {reference['mean_n_per_mm']:.4f} N/mm")
    print(table, output, sep='\n')


def main():
    """Preview by default. No automatic next run, retry or motion on status checks."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('number', type=int, nargs='?', choices=range(1, 17))
    parser.add_argument('--root', type=Path, default=Path(DEFAULTS['output_dir']))
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    root = args.root.expanduser().resolve()
    n = args.number
    if n is None:
        if args.execute:
            parser.error('실행할 회차 번호를 입력하세요.')
        for i, label in enumerate(LABELS, 1):
            print(f"{i:02d} {label} {'완료' if latest(root, i) else '대기'}")
        summarize(root)
        return

    config = config_path()
    params = DEFAULTS
    if params.get('stiffness_reference_file') or params.get('force_test'):
        parser.error('정상 수집은 기준 파일 없이 PRESS27 모드로 실행하세요.')
    attempt = folder(root, n) / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    print(f'{n:02d} {LABELS[n-1]} → {attempt}', flush=True)
    if args.execute:
        attempt.mkdir(parents=True)
    command = ['ros2', 'run', 'seat_inspection', 'inspection_node', '--ros-args',
               '--params-file', str(config), '-p', 'pickup_scan_return:=true',
               '-p', f'item_id:={n}', '-p', f'output_dir:={attempt}',
               '-p', 'execute:=' + str(args.execute).lower()]
    code = subprocess.run(command, check=False).returncode
    if args.execute:
        chosen = latest(root, n)
        if not chosen or chosen[0].parent != attempt:
            print(f'{n}회차 이번 시도 제외. 이전 정상 기록은 유지됩니다.')
            raise SystemExit(code or 1)
        print(f'{n}회차 저장 완료: {chosen[0]}')
        summarize(root)
    raise SystemExit(code)


if __name__ == '__main__':
    main()
