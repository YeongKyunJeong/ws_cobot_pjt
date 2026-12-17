"""One-sheet CHECK9 search. Coordinates and offsets are in BASE millimetres."""

from math import hypot, isclose

from .bands import score_extra
from .parameters import value
from .stiffness import point_stiffness


NEIGHBORS = [(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j]


def expansion_offsets(i, j):
    """Return three outward offsets relative to the original PRESS27 center."""
    if (i, j) not in NEIGHBORS:
        raise ValueError('Expected one of eight neighboring directions')
    if i and j:
        return [(i, 2 * j), (2 * i, 2 * j), (2 * i, j)]
    if i:
        return [(2 * i, k) for k in (-1, 0, 1)]
    return [(k, 2 * j) for k in (-1, 0, 1)]


def distance(a, b):
    return hypot(a['x_mm'] - b['x_mm'], a['y_mm'] - b['y_mm'])


def duplicate(candidate, region, settings):
    """Require independent off-center evidence before suppressing another check."""
    peak = region['peak']
    d = distance(candidate, peak)
    if d > settings['check9_overlap_mm']:
        return None
    shared = set(peak['check9_reasons']) & set(candidate['check9_reasons'])
    for sample in region['samples']:
        # A PRESS27 point reused in an extension cannot corroborate itself.
        if 'point_idx' in sample or not sample['check9_reasons']:
            continue
        near = settings['check9_merge_mm']
        if d <= near and distance(sample, peak) <= near:
            return 'near_peak'
        if (shared.intersection(sample['check9_reasons']) and distance(sample, peak) <= near
                and distance(sample, candidate) <= near):
            return 'shared_anomaly'
    return None


def repeat_reasons(center, again):
    """Suspect metrics the second press of the center shows again (thickness aside)."""
    return sorted((set(center['reasons']) & set(again['reasons'])) - {'HIGH', 'LOW'})


def run_check9(analysis, measure, *, settings=None, regions=None, log=None, on_region=None):
    """
    Call measure(x, y, parent_idx, phase) only on a cache miss in this scan.

    check9_center_repeat: when the ring is NORMAL, press the suspect center once more
    (phase 'center'). The same suspect metric again makes the region an ANOMALY of
    one point: a void smaller than the ring spacing.
    on_region(region) runs once each region has its status.
    """
    if analysis['layout'] != 'PRESS27' or analysis['stiffness_status'] != 'READY':
        raise ValueError('CHECK9 requires PRESS27 and a good-sheet reference')
    step = value(settings or {}, 'check9_step_mm')
    half_sheet = value(settings or {}, 'sheet_side_mm') / 2
    adaptive = analysis.get('method') == 'bands'
    sx = settings['check9_step_x_mm'] if adaptive else step
    sy = settings['check9_step_y_mm'] if adaptive else step
    bound_x = half_sheet - (settings['gripper_footprint_x_mm'] / 2 if adaptive else 0)
    bound_y = half_sheet - (settings['gripper_footprint_y_mm'] / 2 if adaptive else 0)
    ref = analysis['reference']
    # Keys are nominal BASE coordinates, never measured TCP positions or nearest cells.
    cache = {(p['x_mm'], p['y_mm']): p for p in analysis['points']}
    if len(cache) != 27:
        raise ValueError('Expected 27 distinct PRESS27 coordinates')
    xs, ys = zip(*cache)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    if regions is None:
        regions = []
    pending = list(analysis['suspects'])
    if adaptive:
        indexed = {p['point_idx']: p for p in analysis['points']}
        pending = [indexed[i] for i in analysis['check9_queue']]

    def small_void(region, center, x0, y0, parent):
        raw = measure(x0, y0, parent, 'center')
        again = score_extra(raw, ref, settings)
        raw.update(again)
        region['samples'].append({**again, 'phase': 'center', 'reused': False})
        region['center_repeat_reasons'] = repeat_reasons(center, again)
        if region['center_repeat_reasons']:
            region.update(status='ANOMALY', small=True,
                          peak=dict(again, check9_score=again['score']))
        if log:
            log(f"CHECK9 #{parent} center again: score={again['score']:.3f}, "
                f"reasons={again['reasons']}, small void={bool(region.get('small'))}")

    while pending:
        center = pending.pop(0)
        parent = center['point_idx']
        x0, y0 = center['x_mm'], center['y_mm']
        region = {'parent_idx': parent, 'samples': [], 'skipped_outside_mm': []}
        regions.append(region)
        if log:
            log(f'CHECK9 #{parent} starting, {len(pending)} candidates pending')
        readings = {(0, 0): center}

        def sample(offset, phase):
            i, j = offset
            x, y = x0 + i * sx, y0 + j * sy
            if abs(x - cx) > bound_x or abs(y - cy) > bound_y:
                region['skipped_outside_mm'].append([x, y])
                return
            reused = (x, y) in cache
            if not reused:
                raw = measure(x, y, parent, phase)
                if adaptive:
                    cache[x, y] = score_extra(raw, ref, settings)
                    raw.update(cache[x, y])
                else:
                    k, _ = point_stiffness(raw, ref['contact_force_n'])
                    if not isclose(raw['force_n'], ref['target_force_n']):
                        raise ValueError('CHECK9 force does not match calibration')
                    cache[x, y] = {
                        'x_mm': x, 'y_mm': y, 'stiffness_n_per_mm': k,
                        'relative_stiffness_pct': 100 * (k / ref['mean_n_per_mm'] - 1),
                    }
            readings[offset] = cache[x, y]
            region['samples'].append({**cache[x, y], 'phase': phase, 'reused': reused})

        for offset in NEIGHBORS:
            sample(offset, 'ring')

        # A tie leaves the center first.
        reasons = center['reasons']
        sign = -1 if 'SOFT' in reasons else 1 if 'HARD' in reasons else 0

        def score(offset):
            if adaptive:
                return readings[offset]['check9_score']
            return sign * readings[offset]['relative_stiffness_pct']

        direction = max(readings, key=score)
        if adaptive:
            region['ring_max_score'] = score(direction)
            if score(direction) < 1:
                status = ('NORMAL' if all(p['check9_evaluable'] for p in readings.values())
                          else 'INCONCLUSIVE')
                region.update(status=status, direction=[0, 0], peak=None)
                if status == 'NORMAL' and (settings or {}).get('check9_center_repeat'):
                    small_void(region, center, x0, y0, parent)
                if log:
                    log(f"CHECK9 #{parent} {region['status']}, score={score(direction):.3f}, "
                        'no extension')
                if on_region:
                    on_region(region)
                continue
            region['status'] = 'ANOMALY'
        if direction != (0, 0):
            for offset in expansion_offsets(*direction):
                sample(offset, 'extension')
        region['direction'] = list(direction)
        region['peak'] = readings[max(readings, key=score)] if adaptive or sign else None
        if adaptive:
            peak = region['peak']
            keep = []
            for candidate in pending:
                reason = (None if settings['check9_targeted'] else
                          duplicate(candidate, region, settings))
                if reason:
                    analysis['skipped_candidates'].append(dict(
                        point_idx=candidate['point_idx'], parent_idx=parent,
                        distance_mm=distance(candidate, peak), reason=reason))
                else:
                    keep.append(candidate)
            if log:
                log(f"CHECK9 #{parent} peak BASE ({peak['x_mm']}, {peak['y_mm']}), "
                    f"ANOMALY score={peak['check9_score']:.3f}, skipped={len(pending)-len(keep)}, "
                    f"remaining={len(keep)}")
            pending = keep
        if on_region:
            on_region(region)
    return regions
