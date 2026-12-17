import math

from seat_inspection.grading import grade, span
from seat_interfaces.msg import InspectionResult as R, Mark

S = {'check9_step_x_mm': 30.0, 'check9_step_y_mm': 24.0, 'height_deviation_mm': 2.5}


def analysis():
    pts = []
    for i in range(1, 28):
        pts.append({'point_idx': i, 'x_mm': 335. + (i % 5) * 60, 'y_mm': -97.5 + (i // 5) * 48,
                    'physical_loss_pct': {'late_k': 1.0}, 'check9_reasons': [],
                    'thickness_delta_mm': 0.1})
    pts[12]['check9_reasons'] = ['late_k']
    return {'method': 'bands', 'points': pts}


def region(parent, cells, status='ANOMALY'):
    """cells: (i, j) lattice offsets of anomalous ring / extension readings."""
    c = analysis()['points'][parent - 1]
    samples = [{'x_mm': c['x_mm'] + i * 30., 'y_mm': c['y_mm'] + j * 24.,
                'check9_reasons': ['late_k'], 'check9_score': 1.5} for i, j in cells]
    return {'parent_idx': parent, 'status': status, 'samples': samples,
            'peak': samples[0] if samples else dict(c, check9_score=1.2)}


RAW = [{'contact_z_mm': 60.0}] * 27


def test_pass_when_no_anomaly():
    g = grade(analysis(), [region(13, [], 'NORMAL')], S, RAW)
    assert g['grade'] == R.PASS and g['marks'] == [] and g['defect_type'] == R.NONE
    assert g['stiffness_map'][0] == -1.0 and g['thickness_map'][0] == 60.0


def test_small_region_is_rework_with_triangle():
    g = grade(analysis(), [region(13, [(1, 0)])], S, RAW)          # center + 1 = 2 columns
    assert g['grade'] == R.REWORK and g['defect_type'] == R.VOID
    assert [m.symbol for m in g['marks']] == [Mark.TRI]
    assert (g['defect_x_mm'], g['defect_y_mm']) == (g['marks'][0].x_mm, g['marks'][0].y_mm)


def test_wide_region_or_two_regions_fail():
    wide = grade(analysis(), [region(13, [(1, 0), (2, 0)])], S, RAW)     # 3 columns
    assert wide['grade'] == R.FAIL and [m.symbol for m in wide['marks']] == [Mark.X]
    two = grade(analysis(), [region(13, [(1, 0)]), region(3, [(0, 1)])], S, RAW)
    assert two['grade'] == R.FAIL and len(two['marks']) == 2


def test_thickness_plus_3_rework_minus_3_fail_no_mark():
    a = analysis()
    a['points'][4]['thickness_delta_mm'] = 3.2
    g = grade(a, [], S, RAW)
    assert g['grade'] == R.REWORK and g['defect_type'] == R.THICK and g['marks'] == []
    a['points'][4]['thickness_delta_mm'] = -3.2
    g = grade(a, [], S, RAW)
    assert g['grade'] == R.FAIL and g['defect_type'] == R.THIN and g['marks'] == []
    a['points'][4]['thickness_delta_mm'] = 2.8           # suspect only
    assert grade(a, [], S, RAW)['grade'] == R.PASS
    a['points'][4]['thickness_delta_mm'] = -3.2           # thin + small void: worst wins
    g = grade(a, [region(13, [(1, 0)])], S, RAW)
    assert g['grade'] == R.FAIL and [m.symbol for m in g['marks']] == [Mark.X]


def test_inconclusive_or_no_analysis_is_manual():
    assert grade(analysis(), [region(13, [], 'INCONCLUSIVE')], S, RAW)['grade'] == R.MANUAL
    g = grade(None, [], S, RAW)
    assert g['grade'] == R.MANUAL and math.isnan(g['stiffness_map'][0])


def test_span_counts_center_once():
    c = analysis()['points'][12]
    assert span(region(13, [(1, 1), (-1, 1)]), c, 30., 24.) == (3, 2)


def test_real_scan_with_normal_check9_regions_passes():
    import json
    from pathlib import Path
    f = (Path(__file__).resolve().parents[3] / 'seat_test_results' / 'abnormal_01'
         / '628f3ac14985435ba02951f745132cca.json')
    if not f.exists():
        return
    scan = json.loads(f.read_text())
    g = grade(scan['analysis'], scan['check9_regions'], scan['settings'], scan['points'])
    assert g['grade'] == R.PASS                   # both suspects were NORMAL in CHECK9
    assert sum(not math.isnan(v) for v in g['stiffness_map']) >= 20


def test_no_board_height_gives_the_relative_thickness_map():
    raw = [{'contact_z_mm': None}] * 27
    g = grade(analysis(), [region(13, [], 'NORMAL')], S, raw)
    assert g['thickness_map'] == [0.1] * 27        # thickness_delta_mm vs the group median


def test_small_void_from_the_center_repeat_is_rework():
    a = analysis()
    c = a['points'][8]
    small = {'parent_idx': 9, 'status': 'ANOMALY', 'small': True,
             'samples': [{'x_mm': c['x_mm'] + 30., 'y_mm': c['y_mm'], 'check9_reasons': []},
                         dict(c, phase='center', check9_reasons=[])],
             'peak': dict(c, check9_score=1.2)}
    g = grade(a, [small], S, RAW)
    assert g['grade'] == R.REWORK and g['defect_type'] == R.VOID
    assert [(m.x_mm, m.y_mm) for m in g['marks']] == [(c['x_mm'], c['y_mm'])]
