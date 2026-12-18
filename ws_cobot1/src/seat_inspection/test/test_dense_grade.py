"""dense.grade: REWORK / FAIL by the void's span (12-18 17:05)."""

from seat_interfaces.msg import InspectionResult as R, Mark

from seat_inspection import dense


def rows():
    out = []
    for r in range(dense.NY):
        for c in range(dense.NX):
            out.append({'idx': r * dense.NX + c + 1, 'row': r, 'col': c, 'x': 300 + 24 * r,
                        'y': -120 + 24 * c, 'contact': 80.0, 'valid': True,
                        'loss_pct': 0.0, 'curve_pct': 0.0})
    return out


def void(size, span):
    return {'size': size, 'span': span, 'x': 400.0, 'y': 0.0, 'points': [1, 2],
            'curve_pct': 20.0}


PRESS27 = [{'x_mm': 300.0, 'y_mm': 0.0}] * 27


def test_two_small_voids_are_rework():
    # 12-18 16:57 test sheet: [63, 64, 70] (an L of 3 points, 2 rows) and [30, 37]
    out = dense.grade(rows(), [void('SMALL', 2), void('SMALL', 2)], PRESS27)
    assert out['grade'] == R.REWORK
    assert [m.symbol for m in out['marks']] == [Mark.TRI, Mark.TRI]
    assert out['reasons'][0].startswith('재작업: 작은 기공 2곳')


def test_a_large_void_is_fail():
    out = dense.grade(rows(), [void('LARGE', 4), void('SMALL', 2)], PRESS27)
    assert out['grade'] == R.FAIL and out['reasons'][0].startswith('불합격: 큰 기공 1곳')
    assert [m.symbol for m in out['marks']] == [Mark.X, Mark.TRI]     # each void its own


def test_size_is_the_span_not_the_point_count():
    r = rows()
    soft = {(5, 5): 30.0, (5, 6): 30.0, (6, 5): 30.0}       # L of 3 points: 2 x 2
    for p in r:
        p['curve_pct'] = soft.get((p['row'], p['col']), 0.0)
    voids = pair_voids(r)
    assert len(voids) == 1 and voids[0]['size'] == 'SMALL' and voids[0]['span'] == 2
    soft = {(2, 7): 30.0, (3, 6): 30.0, (3, 7): 30.0, (3, 8): 30.0}   # 17:18 T: small
    for p in r:
        p['curve_pct'] = soft.get((p['row'], p['col']), 0.0)
    voids = pair_voids(r)
    assert voids[0]['size'] == 'SMALL' and voids[0]['span'] == 3
    soft = {(5, c): 30.0 for c in range(3, 7)}              # 4 in a row: 72 mm
    for p in r:
        p['curve_pct'] = soft.get((p['row'], p['col']), 0.0)
    assert pair_voids(r)[0]['size'] == 'LARGE'
    soft = {(5, 5): 30.0, (5, 6): 30.0, (6, 5): 30.0, (6, 6): 30.0, (4, 5): 30.0}   # 5 points
    for p in r:
        p['curve_pct'] = soft.get((p['row'], p['col']), 0.0)
    assert pair_voids(r)[0]['size'] == 'LARGE'


def pair_voids(r):
    """Run the pair / grouping part of dense.judge on given curve_pct."""
    return dense.group_voids(r)
