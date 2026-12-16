"""Offline PRESS27 analysis. Run python3 -m seat_inspection.stiffness scan.json."""

import argparse
import json
from math import isclose, isfinite
from numbers import Real
from pathlib import Path
from statistics import mean, median

from .parameters import value as setting


def _number(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def _layout(legacy):
    """Assign IDs in spatial order, independently of acquisition order."""
    for row in range(5 if legacy else 6):
        stagger = not legacy and row % 2
        for col in range(5 - stagger):
            edge = row in (0, 4 if legacy else 5) or (not stagger and col in (0, 4))
            yield (row, col), 'EDGE' if edge else 'INNER'


def point_stiffness(point, contact, legacy=False):
    """Return secant stiffness and optional inverse compliance in N/mm."""
    if point.get('status') != 'OK' or not point.get('ok', legacy):
        raise ValueError('Invalid measurement status')
    if legacy:
        z, loaded = point.get('contact_height_mm'), point.get('height_at_10n_mm')
        if not _number(z) or not _number(loaded):
            raise ValueError('Missing legacy heights')
        depth, force = z - loaded, 10.0
    else:
        depth, force = point.get('depth_mm'), point.get('force_n')
    if not _number(depth) or depth <= 0 or not _number(force) or force <= contact:
        raise ValueError('Invalid depth or force')
    compliance = point.get('compliance_mm_per_n')
    inverse = 1 / compliance if _number(compliance) and compliance > 0 else None
    stiffness = (force - contact) / depth
    if not isfinite(stiffness) or stiffness <= 0:
        raise ValueError('Invalid stiffness')
    return stiffness, inverse


def _measurements(scan):
    """Extract ordered readings independently of any reference or previous analysis."""
    if scan.get('status') != 'COMPLETE' or scan['settings'].get('force_test'):
        raise ValueError('A complete inspection scan is required')
    points = scan['points']
    legacy = len(points) == 25 and all('height_at_10n_mm' in p for p in points)
    layout = dict(_layout(legacy))
    indexed = {(p['row'], p['col']): p for p in points}
    if len(points) != len(layout) or indexed.keys() != layout.keys():
        raise ValueError('Missing, duplicate or unexpected grid locations')
    contact = scan['settings']['contact_force_n']
    if not _number(contact) or contact <= 0:
        raise ValueError('Contact force and thresholds must be positive and finite')

    rows = []
    for idx, (site, group) in enumerate(layout.items(), 1):
        point = indexed[site]
        if not legacy and (point.get('point_idx') != idx or point.get('group') != group
                           or point.get('kind') != 0):
            raise ValueError(f'Inconsistent PRESS27 metadata at point {idx}')
        try:
            stiffness, inverse = point_stiffness(point, contact, legacy)
        except ValueError as error:
            raise ValueError(f'Point {idx}: {error}') from error
        x, y = point['target_pose'][:2]
        rows.append({
            'point_idx': idx, 'group': group, 'x_mm': x, 'y_mm': y,
            'stiffness_n_per_mm': stiffness, 'inverse_compliance_n_per_mm': inverse,
        })

    ordered = [indexed[site] for site in layout]
    forces = [10.0 if legacy else p['force_n'] for p in ordered]
    if any(not isclose(f, forces[0]) for f in forces):
        raise ValueError('Inconsistent read forces')
    return rows, [p.get('contact_z_mm') for p in ordered], (contact, forces[0])


def calibrate(*scans):
    """Calculate a global reference from two or sixteen complete good scans."""
    ids = [scan.get('scan_id') for scan in scans]
    present = [sid for sid in ids if sid]
    if (len(scans) not in (2, 16) or len(set(map(id, scans))) != len(scans)
            or len(set(present)) != len(present)):
        raise ValueError('Use 2 or 16 distinct reference scans')
    rows = []
    forces = None
    for scan in scans:
        points, _, pair = _measurements(scan)
        if len(points) != 27 or (forces is not None and pair != forces):
            raise ValueError('Require PRESS27 scans with identical force settings')
        if rows and any((a['x_mm'], a['y_mm']) != (b['x_mm'], b['y_mm'])
                        for a, b in zip(rows, points)):
            raise ValueError('Reference grid coordinates differ')
        forces = pair
        rows.extend(points)
    values = [p['stiffness_n_per_mm'] for p in rows]
    center = mean(values)
    mid = median(values)
    mad_pct = 100 * median(abs(v - mid) for v in values) / center
    return {
        'count': len(values), 'mean_n_per_mm': center, 'mad_pct': mad_pct,
        'spread_pct': 1.4826 * mad_pct, 'contact_force_n': forces[0],
        'target_force_n': forces[1], 'scan_ids': ids,
        'group_means_n_per_mm': {
            group: mean(p['stiffness_n_per_mm'] for p in rows if p['group'] == group)
            for group in ('EDGE', 'INNER')
        },
    }


def analyze_scan(scan, *, reference=None, min_pct=None, mad_multiplier=None, thickness_mm=None):
    """Compare against a frozen good-sheet reference. Never normalize to the test sheet."""
    rows, heights, forces = _measurements(scan)
    settings = scan['settings']
    if min_pct is None:
        min_pct = setting(settings, 'stiffness_min_pct')
    if mad_multiplier is None:
        mad_multiplier = setting(settings, 'stiffness_mad_multiplier')
    if thickness_mm is None:
        thickness_mm = setting(settings, 'thickness_threshold_mm')
    if not all(_number(v) and v > 0 for v in (min_pct, mad_multiplier, thickness_mm)):
        raise ValueError('Thresholds must be positive and finite')
    path = scan['settings'].get('stiffness_reference_file')
    if reference is None and path:
        reference = json.loads(Path(path).expanduser().read_text(encoding='utf-8'))
        if not isinstance(reference, dict):
            raise ValueError('Invalid stiffness reference file')
    for point in rows:
        point['reasons'] = []
    if reference is not None:
        center = reference['mean_n_per_mm']
        spread = reference['spread_pct']
        if (reference['count'] not in (54, 432) or not _number(center) or center <= 0
                or not _number(spread) or spread < 0):
            raise ValueError('Invalid PRESS27 calibration')
        if (reference['contact_force_n'], reference['target_force_n']) != forces:
            raise ValueError('Reference force settings differ from the scan')
        threshold = max(min_pct, mad_multiplier * spread)
        for p in rows:
            value = 100 * (p['stiffness_n_per_mm'] / center - 1)
            p.update(relative_stiffness_pct=value, threshold_pct=threshold)
            if abs(value) > threshold and not isclose(abs(value), threshold, rel_tol=1e-12):
                p['reasons'].append('SOFT' if value < 0 else 'HARD')

    thickness = None
    if all(_number(h) and h > 0 for h in heights):
        thickness = median(heights)
        for p, h in zip(rows, heights):
            delta = h - thickness
            p['thickness_delta_mm'] = delta
            if abs(delta) >= thickness_mm:
                p['reasons'].append('THIN' if delta < 0 else 'THICK')

    return {
        'layout': 'LEGACY25' if len(rows) == 25 else 'PRESS27',
        'stiffness_status': 'READY' if reference else 'REFERENCE_REQUIRED',
        'reference': reference,
        'median_thickness_mm': thickness,
        'thickness_threshold_mm': thickness_mm,
        'stiffness_map': [p['relative_stiffness_pct'] for p in rows] if reference else None,
        'points': rows, 'suspects': [p for p in rows if p['reasons']],
    }


def main():
    """Read a saved scan without modifying it or loading ROS."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scan', type=Path, nargs='?')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--calibrate', type=Path, nargs='+', metavar='GOOD')
    mode.add_argument('--reference', type=Path)
    args = parser.parse_args()
    try:
        if args.calibrate and args.scan is None:
            report = calibrate(*(json.loads(p.read_text()) for p in args.calibrate))
        elif args.scan and not args.calibrate:
            ref = json.loads(args.reference.read_text()) if args.reference else None
            report = analyze_scan(json.loads(args.scan.read_text()), reference=ref)
        else:
            parser.error('Specify one scan or --calibrate with 2 or 16 scans')
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
