"""Geometry, cache and selection tests for one sheet at a time."""

import pytest
from seat_inspection.check9 import expansion_offsets, run_check9


def analysis(*indices):
    points = []
    for row in range(6):
        for col in range(5 - row % 2):
            idx = len(points) + 1
            points.append({
                'point_idx': idx, 'x_mm': 60 * col + 30 * (row % 2) - 120.,
                'y_mm': row * 48 - 96., 'relative_stiffness_pct': -20. if idx in indices else 0.,
                'reasons': ['SOFT'] if idx in indices else [],
            })
    return {
        'layout': 'PRESS27', 'stiffness_status': 'READY', 'points': points,
        'reference': {'contact_force_n': 2., 'target_force_n': 10., 'mean_n_per_mm': 1.},
        'suspects': [points[i - 1] for i in indices],
    }


def simulate(data, offsets):
    calls = []

    def measure(x, y, parent, phase):
        assert (x, y) not in calls
        calls.append((x, y))
        k = offsets.get((x, y), 1.)
        return {'ok': True, 'status': 'OK', 'force_n': 10., 'depth_mm': 8 / k}

    return run_check9(data, measure), calls


@pytest.mark.parametrize('dx,dy', [(1, 1), (-1, 1), (1, -1), (-1, -1)])
def test_diagonal_fan(dx, dy):
    offsets = {(20 * dx, 20 * dy): .6, (40 * dx, 40 * dy): .5}
    (region,), calls = simulate(analysis(12), offsets)
    assert calls[8:] == [(20 * dx, 40 * dy), (40 * dx, 40 * dy), (40 * dx, 20 * dy)]
    assert region['peak']['relative_stiffness_pct'] == -50.
    assert region['direction'] == [dx, dy]


@pytest.mark.parametrize('order', [(12, 13), (13, 12)])
def test_horizontal_shared_column_both_orders(order):
    data = analysis(*order)
    data['points'][12]['relative_stiffness_pct'] = -55.
    regions, calls = simulate(data, {(20, 0): .6, (40, 0): .5})
    assert len(calls) == 16
    assert sum(s['reused'] for r in regions for s in r['samples']) == 3
    assert {r['parent_idx']: r['peak']['x_mm'] for r in regions} == {12: 40, 13: 60}


def test_opposing_extensions_reuse_both_columns():
    regions, calls = simulate(analysis(12, 13), {(20, 0): .6, (40, 0): .6})
    assert len(calls) == 16
    assert [r['direction'] for r in regions] == [[1, 0], [-1, 0]]
    assert sum(s['reused'] for r in regions for s in r['samples']) == 6


def test_y_difference_is_not_merged():
    regions, calls = simulate(analysis(12, 16), {(0, 20): .6})
    assert [r['direction'] for r in regions] == [[0, 1], [0, 0]]
    assert (0, 20) in calls and (-10, 28) in calls
    assert len(calls) == 19


def test_center_tie_and_opposite_sign():
    (region,), calls = simulate(analysis(12), {(0, 20): .8, (20, 20): 1.6})
    assert region['direction'] == [0, 0] and len(calls) == 8


def test_hard_and_independent_sheets():
    data = analysis(12)
    data['suspects'][0].update(reasons=['HARD'], relative_stiffness_pct=20.)
    for _ in range(2):
        (region,), calls = simulate(data, {(0, -20): 1.5, (0, 20): .3})
        assert region['direction'] == [0, -1]
        assert calls[8:] == [(-20, -40), (0, -40), (20, -40)]


def test_outside_sheet():
    (region,), calls = simulate(analysis(1), {(-140, -96): .6})
    assert len(calls) == 8
    assert len(region['skipped_outside_mm']) == 3
    assert expansion_offsets(-1, 0) == [(-2, -1), (-2, 0), (-2, 1)]


def test_configurable_step_and_sheet_boundary():
    calls = []

    def measure(x, y, parent, phase):
        calls.append((x, y))
        return {'ok': True, 'status': 'OK', 'force_n': 10., 'depth_mm': 8.}

    run_check9(analysis(1), measure, settings={'check9_step_mm': 15., 'sheet_side_mm': 250.})
    assert (-105., -96.) in calls
    assert (-135., -96.) not in calls


def test_overlap_requires_shared_evidence():
    from seat_inspection.check9 import duplicate
    from seat_inspection.parameters import DEFAULTS

    peak = dict(x_mm=0., y_mm=0., check9_reasons=['K1'])
    sample = dict(x_mm=30., y_mm=0., check9_reasons=['K1'])
    region = dict(peak=peak, samples=[sample])
    candidate = dict(x_mm=60., y_mm=0., check9_reasons=['K2'])
    assert duplicate(candidate, region, DEFAULTS) is None
    candidate['check9_reasons'] = ['K1']
    assert duplicate(candidate, region, DEFAULTS) == 'shared_anomaly'
    candidate['x_mm'] = 60.01
    assert duplicate(candidate, region, DEFAULTS) is None
    candidate['x_mm'] = 35.
    sample['check9_reasons'] = []
    assert duplicate(candidate, region, DEFAULTS) is None


@pytest.mark.parametrize('losses, expected, confirmed', [
    ([0, 0, 0, 0], [], False),
    ([6, 0, 0, 0], ['late_k'], False),
    ([0, 8, 12, 0], ['early_work', 'total_work'], False),
    ([4, 5, 0, 0], ['late_k', 'early_work'], False),
    ([6, 0, 11, 0], ['late_k', 'total_work'], True),
    ([None, 7, 0, 35], ['early_work', 'slope_gain'], True),
])
def test_blind_candidates(losses, expected, confirmed):
    from seat_inspection.bands import score_point
    from seat_inspection.parameters import DEFAULTS

    k, early, total, gain = [None if v is None else 1-v/100 for v in losses]
    point = dict(group='INNER', corrected_z_mm=160., work_mj=[early, 1., total],
                 band_k=[1., 1., 1., 1., k], gain_n_per_mm=gain)
    ref = dict(INNER=[1.] * 5, physical={'INNER': [1.] * 4}, height_mm=160.)
    assert score_point(point, ref, DEFAULTS)['reasons'] == expected
    assert (point['check9_score'] >= 1) == confirmed


def test_linear_loading_work_and_missing_depth():
    import numpy as np
    from seat_inspection.bands import loading_metrics
    from seat_inspection.parameters import DEFAULTS

    x = np.arange(0., 12., .25)
    metrics = loading_metrics(160-x, 3 + 2*x, 160, DEFAULTS)
    assert metrics['work_mj'] == [40., 130., None]
    assert metrics['slopes_n_per_mm'][:2] == pytest.approx([2., 2.])
    assert metrics['gain_n_per_mm'] is None


def test_targeted_normal_never_extends_or_skips():
    from seat_inspection.parameters import DEFAULTS

    data = analysis()
    data.update(method='bands', check9_queue=[6, 21], skipped_candidates=[])
    for p in data['points']:
        p.update(check9_score=0., check9_evaluable=True)
    settings = dict(DEFAULTS, check9_targeted=True, height_slope_x=0.)
    data['reference'] = dict(cx=0, cy=24, edge_mm=120, height_mm=162.,
                             INNER=[1.] * 5, EDGE=[1.] * 5,
                             physical={g: [1., 27.5, 157.5, 0.] for g in ('INNER', 'EDGE')})

    def measure(x, y, parent, phase):
        assert phase == 'ring'
        return dict(x_mm=x, y_mm=y,
                    samples=[dict(z_mm=z, force_z_raw_n=max(0, 165-z)*.98)
                             for z in range(173, 140, -1)])

    regions = run_check9(data, measure, settings=settings)
    assert [r['parent_idx'] for r in regions] == [6, 21]
    assert all(r['status'] == 'NORMAL' and r['peak'] is None for r in regions)
    assert all(0 < r['ring_max_score'] < 1 for r in regions)
    assert not data['skipped_candidates']


@pytest.mark.parametrize('again, small', [(['late_k'], True), (['early_work'], False),
                                          (['HIGH'], False), ([], False)])
def test_center_repeat_confirms_a_small_void(monkeypatch, again, small):
    import seat_inspection.check9 as check9
    from seat_inspection.parameters import DEFAULTS

    data = analysis()
    data.update(method='bands', check9_queue=[6], skipped_candidates=[])
    for p in data['points']:
        p.update(check9_score=0., check9_evaluable=True, reasons=[], score=0.)
    data['points'][5].update(reasons=['late_k', 'HIGH'], score=1.3)
    data['reference'] = {}
    phases = []

    def measure(x, y, parent, phase):
        phases.append(phase)
        return {'x_mm': x, 'y_mm': y, 'phase': phase}

    def score(raw, ref, s):
        center = raw['phase'] == 'center'
        return {'x_mm': raw['x_mm'], 'y_mm': raw['y_mm'], 'check9_score': 0.,
                'check9_evaluable': True, 'check9_reasons': [],
                'reasons': again if center else [], 'score': 1.2 if center else 0.}

    monkeypatch.setattr(check9, 'score_extra', score)
    settings = dict(DEFAULTS, check9_center_repeat=True)
    region, = check9.run_check9(data, measure, settings=settings)
    assert phases.count('center') == 1 and phases[-1] == 'center'
    assert region['status'] == ('ANOMALY' if small else 'NORMAL')
    assert (region['peak'] is not None) == small
    if small:
        assert (region['peak']['x_mm'], region['peak']['y_mm']) == (
            data['points'][5]['x_mm'], data['points'][5]['y_mm'])
    # off: no second press
    phases.clear()
    check9.run_check9(data, measure, settings=dict(DEFAULTS))
    assert 'center' not in phases
