"""One-sheet CHECK9 search. Coordinates and offsets are in BASE millimetres."""

from math import isclose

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


def run_check9(analysis, measure, *, settings=None):
    """Call measure(x, y, parent_idx, phase) only on a cache miss in this scan."""
    if analysis['layout'] != 'PRESS27' or analysis['stiffness_status'] != 'READY':
        raise ValueError('CHECK9 requires PRESS27 and a good-sheet reference')
    step = value(settings or {}, 'check9_step_mm')
    half_sheet = value(settings or {}, 'sheet_side_mm') / 2
    ref = analysis['reference']
    # Keys are nominal BASE coordinates, never measured TCP positions or nearest cells.
    cache = {(p['x_mm'], p['y_mm']): p for p in analysis['points']}
    if len(cache) != 27:
        raise ValueError('Expected 27 distinct PRESS27 coordinates')
    xs, ys = zip(*cache)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    regions = []

    for center in analysis['suspects']:
        parent = center['point_idx']
        x0, y0 = center['x_mm'], center['y_mm']
        region = {'parent_idx': parent, 'samples': [], 'skipped_outside_mm': []}
        regions.append(region)
        readings = {(0, 0): center}

        def sample(offset, phase):
            i, j = offset
            x, y = x0 + i * step, y0 + j * step
            if abs(x - cx) > half_sheet or abs(y - cy) > half_sheet:
                region['skipped_outside_mm'].append([x, y])
                return
            reused = (x, y) in cache
            if not reused:
                raw = measure(x, y, parent, phase)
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

        # A tie leaves the center first. Thickness-only expansion is not specified.
        reasons = center['reasons']
        sign = -1 if 'SOFT' in reasons else 1 if 'HARD' in reasons else 0

        def score(offset):
            return sign * readings[offset]['relative_stiffness_pct']

        direction = max(readings, key=score)
        if direction != (0, 0):
            for offset in expansion_offsets(*direction):
                sample(offset, 'extension')
        region['direction'] = list(direction)
        region['peak'] = readings[max(readings, key=score)] if sign else None
    return regions
