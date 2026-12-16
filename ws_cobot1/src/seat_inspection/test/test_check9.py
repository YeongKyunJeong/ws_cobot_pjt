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
