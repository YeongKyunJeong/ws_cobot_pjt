"""Same-sheet loading curves. Freeze all references before the first CHECK9."""

from math import isfinite
from statistics import median

import numpy as np
from scipy.stats import binned_statistic

from .stiffness import _measurements


def validate_bands(s):
    for key in ('check9_step_x_mm', 'check9_step_y_mm', 'gripper_footprint_x_mm',
                'gripper_footprint_y_mm', 'check9_merge_mm', 'check9_overlap_mm',
                'height_deviation_mm', 'sample_bin_mm', 'slope_grid_mm',
                'press_scale_multiplier', 'check9_scale_multiplier'):
        if not isfinite(s[key]) or s[key] <= 0:
            raise ValueError(f'Invalid {key}')
    for key, length in [('band_forces_n', 5), ('air_z_mm', 2), ('work_depths_mm', 3),
                        ('inner_scale_pct', 4), ('edge_scale_pct', 4),
                        ('inner_normal_max_pct', 4), ('edge_normal_max_pct', 4)]:
        if len(s[key]) != length or not all(isfinite(v) and v > 0 for v in s[key]):
            raise ValueError(f'Invalid {key}')
    depths = s['work_depths_mm']
    if (any(b-a < s['slope_grid_mm'] for a, b in zip([0.] + depths, depths))
            or s['check9_scale_multiplier'] < s['press_scale_multiplier']):
        raise ValueError('Invalid work intervals or CHECK9 multiplier')
    targets = s['check9_targets']
    if s['check9_targeted'] and (not targets or len(set(targets)) != len(targets)
                                 or any(type(i) is not int or not 1 <= i <= 27 for i in targets)):
        raise ValueError('check9_targets requires distinct PRESS27 IDs from 1 to 27')
    forces = s['band_forces_n']
    low, high = s['air_z_mm']
    if (any(a >= b for a, b in zip(forces, forces[1:])) or forces[-1] > s['target_force_n']
            or not s['start_pose'][2] - s['descent_depth_mm'] < low < high < s['start_pose'][2]
            or s['check9_merge_mm'] > s['check9_overlap_mm']
            or not isfinite(s['height_slope_x']) or s['sample_bin_mm'] > high - low):
        raise ValueError('Invalid CHECK9 bands, baseline window or distances')


METRICS = ('late_k', 'early_work', 'total_work', 'slope_gain')


def loading_metrics(z, force, origin, s):
    """Integrate measured force from the 3 N crossing. Never extrapolate missing depth."""
    x = origin - z
    energies, slopes = [], []
    lo = 0.
    for hi in s['work_depths_mm']:
        if x[-1] < hi:
            energies.append(None)
            slopes.append(None)
        else:
            inside = (x > 0) & (x < hi)
            f = np.r_[s['band_forces_n'][1], force[inside], np.interp(hi, x, force)]
            dx = np.diff(np.r_[0., x[inside], hi])
            energies.append(float(dx @ ((f[:-1] + f[1:]) / 2)))
            grid = np.linspace(lo, hi, 1 + round((hi-lo) / s['slope_grid_mm']))
            slopes.append(float(np.polyfit(grid, np.interp(grid, x, force), 1)[0]))
        lo = hi
    gain = slopes[-1] - slopes[0] if slopes[-1] is not None else None
    return dict(work_mj=energies, slopes_n_per_mm=slopes, gain_n_per_mm=gain)


def features(raw, s, cx):
    """Bin by descending BASE Z and interpolate the first loading crossings."""
    samples = raw['samples']
    z = np.array([v['z_mm'] for v in samples])
    f = np.array([v['force_z_raw_n'] for v in samples])
    valid = np.isfinite(z) & np.isfinite(f)
    step = s['sample_bin_mm']
    low, high = s['air_z_mm']
    if not valid.any():
        raise ValueError('No finite loading samples')
    centers = np.arange(np.floor(z[valid].min() / step), np.ceil(high / step) + 1) * step
    if len(centers) < 2:
        raise ValueError('No loading samples below baseline window')
    edges = np.r_[centers - step / 2, centers[-1] + step / 2]
    bins = binned_statistic(z[valid], f[valid], statistic='median', bins=edges).statistic
    keep = np.isfinite(bins)
    heights, forces = centers[keep][::-1], bins[keep][::-1]
    air = forces[(heights >= low) & (heights <= high)]
    if not len(air):
        raise ValueError('No samples in air_z_mm')
    bias = float(np.median(air))
    levels = s['band_forces_n']
    crossings = np.interp(levels, np.maximum.accumulate(forces - bias), heights,
                          left=np.nan, right=np.nan)
    # 1-3, 3-7, 7-15, 1-7, 7-22 N. Compute long secants from heights directly.
    intervals = [(0, 1), (1, 2), (2, 3), (0, 2), (2, 4)]
    depth = np.array([crossings[i] - crossings[j] for i, j in intervals])
    if not np.isfinite(crossings[:4]).all() or np.any(depth[:4] <= 0):
        raise ValueError('Incomplete loading bands')
    spans = np.array([levels[j] - levels[i] for i, j in intervals])
    # The air correction can put the final sample below 22 N. Never extrapolate it.
    k = (spans[:4] / depth[:4]).tolist()
    late_ok = bool(np.isfinite(depth[4]) and depth[4] > 0)
    k.append(float(spans[4] / depth[4]) if late_ok else None)
    heights_at_force = crossings[:4].tolist() + [float(crossings[4]) if late_ok else None]
    metrics = loading_metrics(heights, forces - bias, crossings[1], s)
    return dict(**metrics, band_k=k, band_z_mm=heights_at_force,
                air_fz_n=bias, corrected_z_mm=float(crossings[1]) -
                s['height_slope_x'] * (raw['x_mm'] - cx))


def physical_values(p):
    return [p['band_k'][-1], p['work_mj'][0], p['work_mj'][-1], p['gain_n_per_mm']]


def score_point(point, ref, s):
    """Screen any loss, then require force response and work loss at the same XY."""
    group = point['group']
    prefix = group.lower()
    delta = point['corrected_z_mm'] - ref['height_mm']
    losses, screen, confirm = {}, {}, {}
    for key, v, base, scale, floor in zip(
            METRICS, physical_values(point), ref['physical'][group],
            s[prefix + '_scale_pct'], s[prefix + '_normal_max_pct']):
        if v is None or base is None or base <= 1e-9:
            losses[key] = None
            continue
        loss = 100 * (1 - v / base)
        losses[key] = loss
        screen[key] = loss / max(floor, scale * s['press_scale_multiplier'])
        confirm[key] = loss / max(floor, scale * s['check9_scale_multiplier'])
    screen['HIGH' if delta > 0 else 'LOW'] = abs(delta) / s['height_deviation_mm']
    response = max(0., confirm.get('late_k', 0.), confirm.get('slope_gain', 0.))
    work = max(0., confirm.get('early_work', 0.), confirm.get('total_work', 0.))
    joint = min(response, work)
    bands = [100 * (1 - v / base) if v is not None and base is not None else None
             for v, base in zip(point['band_k'], ref[group])]
    point.update(band_loss_pct=bands, late_band_available=bands[-1] is not None,
                 physical_loss_pct=losses, thickness_delta_mm=delta,
                 reasons=[k for k, v in screen.items() if v >= 1],
                 score=max(screen.values()), check9_score=joint,
                 check9_evaluable=bool({'late_k', 'slope_gain'} & confirm.keys()
                                       and {'early_work', 'total_work'} & confirm.keys()),
                 check9_reasons=[k for k, v in confirm.items() if v >= 1 and joint >= 1])
    return point


def analyze_bands(scan):
    s = scan['settings']
    rows, _, _ = _measurements(scan)
    raw = {p['point_idx']: p for p in scan['points']}
    cx, cy = [sum((min(v), max(v))) / 2 for v in
              ([p[key] for p in rows] for key in ('x_mm', 'y_mm'))]
    for p in rows:
        try:
            p.update(features(raw[p['point_idx']], s, cx))
        except ValueError as exc:
            raise ValueError(f"PRESS27 #{p['point_idx']}: {exc}") from exc
    ref = dict(cx=cx, cy=cy, height_mm=median(p['corrected_z_mm'] for p in rows),
               edge_mm=max(abs(p['x_mm'] - cx) for p in rows))
    ref['physical'] = {}
    for group in ('INNER', 'EDGE'):
        ref['physical'][group] = []
        for vs in zip(*(physical_values(p) for p in rows if p['group'] == group)):
            valid = [v for v in vs if v is not None]
            ref['physical'][group].append(median(valid) if valid else None)
        ref[group] = []
        for band in zip(*(p['band_k'] for p in rows if p['group'] == group)):
            values = [v for v in band if v is not None]
            ref[group].append(median(values) if values else None)
    for p in rows:
        score_point(p, ref, s)
    suspects = sorted((p for p in rows if p['reasons']), key=lambda p: -p['score'])
    targets = (list(s['check9_targets']) if s['check9_targeted']
               else [p['point_idx'] for p in suspects])
    return dict(criterion='physical_v1', metric_order=list(METRICS),
                check9_queue=targets, selection='targeted' if s['check9_targeted'] else 'blind',
                layout='PRESS27', stiffness_status='READY', method='bands', points=rows,
                reference=ref, suspects=suspects, skipped_candidates=[])


def score_extra(raw, ref, s):
    x, y = raw['x_mm'], raw['y_mm']
    edge = max(abs(x - ref['cx']), abs(y - ref['cy'])) >= ref['edge_mm']
    p = dict(x_mm=x, y_mm=y, group='EDGE' if edge else 'INNER')
    p.update(features(raw, s, ref['cx']))
    return score_point(p, ref, s)
