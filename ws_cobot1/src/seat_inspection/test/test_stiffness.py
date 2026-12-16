"""Offline tests for PRESS27 relative stiffness and candidate screening."""

import json

import pytest
from seat_inspection.stiffness import analyze_scan, calibrate


def sheet():
    edges = {1, 2, 3, 4, 5, 10, 14, 19, 23, 24, 25, 26, 27}
    points = []
    for r in range(6):
        for c in range(5 - r % 2):
            idx = len(points) + 1
            points.append({
                'point_idx': idx, 'row': r, 'col': c, 'kind': 0,
                'group': 'EDGE' if idx in edges else 'INNER',
                'status': 'OK', 'ok': True, 'force_n': 10., 'contact_z_mm': 60.,
                'target_pose': [335. + 30 * (r % 2) + 60 * c, -97.5 + 48 * r],
                'depth_mm': 10. if idx in edges else 8., 'compliance_mm_per_n': 2.,
            })
    return {'status': 'COMPLETE', 'settings': {'contact_force_n': 2.}, 'points': points}


def uniform(k=1.):
    scan = sheet()
    for point in scan['points']:
        point['depth_mm'] = 8 / k
    return scan


def test_mean_over_all_54_points():
    reference = calibrate(sheet(), uniform(1.2))
    assert reference['count'] == 54
    assert reference['mean_n_per_mm'] == pytest.approx((13 * .8 + 14 + 27 * 1.2) / 54)
    assert reference['group_means_n_per_mm'] == pytest.approx({'EDGE': 1., 'INNER': 1.1})


def test_same_reference_everywhere(tmp_path):
    reference = calibrate(uniform(.95), uniform(1.05))
    path = tmp_path / 'ref.json'
    path.write_text(json.dumps(reference))
    scan = uniform(.7)
    scan['settings']['stiffness_reference_file'] = str(path)
    scan['points'].reverse()
    report = analyze_scan(scan)
    assert report['stiffness_map'] == pytest.approx([-30.] * 27)
    assert len(report['suspects']) == 27
    assert report['points'][0]['point_idx'] == 1
    assert report['points'][0]['threshold_pct'] == pytest.approx(3 * 1.4826 * 5)


def test_candidates_and_boundary():
    scan = uniform()
    scan['points'][11].update(depth_mm=8 / 0.65, contact_z_mm=58.)
    scan['points'][0].update(depth_mm=8 / 1.2, contact_z_mm=62.)
    scan['points'][1]['depth_mm'] = 8 / 1.1
    scan['points'][2]['depth_mm'] = 8 / .9
    report = analyze_scan(scan, reference=calibrate(uniform(), uniform()))
    hard, soft = report['suspects']
    assert hard['point_idx'] == 1 and hard['reasons'] == ['HARD', 'THICK']
    assert soft['point_idx'] == 12 and soft['reasons'] == ['SOFT', 'THIN']
    assert report['stiffness_map'][11] == pytest.approx(-35.)
    assert soft['x_mm'] == 455. and soft['y_mm'] == -1.5


def test_missing_reference():
    scan = sheet()
    for p in scan['points']:
        p.update(force_n=6., contact_z_mm=None, compliance_mm_per_n=None)
    report = analyze_scan(scan)
    assert report['median_thickness_mm'] is None
    assert report['stiffness_status'] == 'REFERENCE_REQUIRED'
    assert report['stiffness_map'] is None
    assert report['points'][0]['inverse_compliance_n_per_mm'] is None


def test_incompatible_scans():
    first = sheet()
    with pytest.raises(ValueError):
        calibrate(first, first)
    other = sheet()
    for p in other['points']:
        p['force_n'] = 6.
    with pytest.raises(ValueError):
        calibrate(first, other)
    with pytest.raises(ValueError):
        analyze_scan(other, reference=calibrate(first, sheet()))


@pytest.mark.parametrize('changes', [
    {'ok': False}, {'depth_mm': 0}, {'depth_mm': float('nan')}, {'force_n': 2.},
    {'point_idx': 2}, {'group': 'INNER'}, {'kind': 1}, {'col': 1},
])
def test_bad_scan_never_passes(changes):
    scan = sheet()
    scan['points'][0].update(changes)
    with pytest.raises(ValueError):
        analyze_scan(scan)
