"""rclpy · Qt 없이 도는 시험: 27점 좌표, 그리퍼 환산, 메시지 변환."""

import math
from types import SimpleNamespace as NS

from seat_ui.constants import (
    grip_joint, grip_width_mm, POINTS, POINTS_ROBOT, to_robot, to_sheet,
)
from seat_ui.convert import Converter, seconds, StiffnessEstimator

# 팀 27점 표 (로봇 베이스 mm, z = 374). seat_motion 시험과 같은 표.
REFERENCE = [
    (335, -97.5), (395, -97.5), (455, -97.5), (515, -97.5), (575, -97.5),
    (365, -49.5), (425, -49.5), (485, -49.5), (545, -49.5),
    (335, -1.5), (395, -1.5), (455, -1.5), (515, -1.5), (575, -1.5),
    (365, 46.5), (425, 46.5), (485, 46.5), (545, 46.5),
    (335, 94.5), (395, 94.5), (455, 94.5), (515, 94.5), (575, 94.5),
    (365, 142.5), (425, 142.5), (485, 142.5), (545, 142.5),
]


def test_points_match_team_table():
    assert len(POINTS_ROBOT) == 27
    for (x, y), (rx, ry) in zip(POINTS_ROBOT, REFERENCE):
        assert abs(x - rx) < 1e-9 and abs(y - ry) < 1e-9


def test_edge_and_inner_groups():
    assert sum(1 for p in POINTS if p[2]) == 13
    assert sum(1 for p in POINTS if not p[2]) == 14


def test_sheet_robot_round_trip():
    for x, y in ((30.0, 30.0), (150.0, 126.0), (270.0, 222.0)):
        bx, by = to_robot(x, y)
        sx, sy = to_sheet(bx, by)
        assert abs(sx - x) < 1e-9 and abs(sy - y) < 1e-9


def test_gripper_width_round_trip():
    for w in (10.0, 45.0, 85.0, 100.0):
        assert abs(grip_width_mm(grip_joint(w)) - w) < 1e-6


def test_estimator_needs_ten_points_then_signs():
    est = StiffnessEstimator()
    values = [est.add(1, i, 24.0) for i in range(9)]
    assert all(math.isnan(v) for v in values)
    assert est.add(1, 9, 24.0) == 0.0
    assert est.add(1, 10, 20.0) > 0        # 덜 들어감 = 단단함 (+)
    assert est.add(1, 11, 28.0) < 0        # 더 들어감 = 무름 (-)
    est.clear(1)
    assert math.isnan(est.add(1, 12, 24.0))


def _point(**kw):
    base = {'item_id': 3, 'kind': 0, 'point_idx': 1, 'zone': 0, 'x_mm': 335.0, 'y_mm': -97.5,
            'contact_z_mm': 60.1, 'depth_mm': 24.0, 'force_n': 25.0, 'tool': 1, 'ok': True,
            'curve_disp_mm': [], 'curve_f_n': []}
    base.update(kw)
    return NS(**base)


def test_point_without_stiffness_field_is_estimated():
    conv = Converter()
    d = conv.point(_point())
    assert d['stiffness_estimated'] and math.isnan(d['stiffness_pct'])
    assert d['x_mm'] == 335.0 and d['ok']


def test_point_with_stiffness_field_is_used():
    d = Converter().point(_point(stiffness_pct=-12.5))
    assert d['stiffness_pct'] == -12.5 and not d['stiffness_estimated']


def test_failed_point_has_no_depth():
    d = Converter().point(_point(ok=False, depth_mm=0.0, contact_z_mm=0.0))
    assert math.isnan(d['depth_mm']) and math.isnan(d['contact_z_mm'])


def test_result_takes_curve_from_curve_point():
    conv = Converter()
    conv.point(_point(kind=3, point_idx=-1, curve_disp_mm=[0.0, 10.0], curve_f_n=[0.0, 9.0]))
    mark = NS(symbol=1, x_mm=401.0, y_mm=4.5, size_mm=28.0, drawn=0)
    r = NS(item_id=3, grade=1, defect_type=1, defect_x_mm=401.0, defect_y_mm=4.5,
           defect_d_mm=28.0, defect_depth_mm=38.0, defect_side=1,
           thickness_map=[60.0] * 27, stiffness_map=[0.0] * 27, marks=[mark],
           step_times=[-1.0] * 11, cycle_time_s=0.0, note='')
    d = conv.result(r)
    assert d['curve'] == ([0.0, 10.0], [0.0, 9.0])
    assert d['marks'] == [(1, 401.0, 4.5, 28.0)] and d['marks_drawn'] == [0]


def test_cell_state_without_step_start_uses_first_seen_time():
    conv = Converter(clock=lambda: 100.0)
    zero = NS(sec=0, nanosec=0)
    m = NS(stamp=NS(sec=5, nanosec=500000000), step=4, step_name='x', state=1, item_id=2,
           slot=1, step_start=zero, detail='', count_pass=0, count_rework=0, count_fail=0,
           count_manual=0, speed_pct=70)
    d = conv.cell_state(m)
    assert d['step_start'] == 100.0 and d['stamp'] == 5.5 and d['speed_pct'] == 70
    assert seconds(NS(sec=1, nanosec=250000000)) == 1.25
