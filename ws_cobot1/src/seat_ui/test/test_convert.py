"""rclpy · Qt 없이 도는 시험: 27점 좌표, 그리퍼 환산, 메시지 변환."""

import math
from types import SimpleNamespace as NS

from seat_ui.constants import (
    grip_joint, grip_width_mm, POINTS, POINTS_ROBOT, to_robot, to_sheet,
)
from seat_ui.convert import (
    Converter, estimate_stiffness, force_text, joint_order, joint_torques, place_torques, seconds,
    speed_text, tcp_speed, tool_force,
)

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


def test_estimate_needs_ten_points_then_fills_earlier_points():
    depths = {i: 24.0 for i in range(9)}
    assert estimate_stiffness(depths) == {}           # 9점: 아직 없음
    depths[9] = 24.0
    est = estimate_stiffness(depths)
    assert sorted(est) == list(range(10))             # 10점이 되면 1~10번 모두 값이 생김
    assert all(v == 0.0 for v in est.values())
    depths.update({10: 20.0, 11: 28.0})
    est = estimate_stiffness(depths)
    assert est[10] > 0 and est[11] < 0                # 덜 들어감 = 단단함 (+), 더 = 무름 (-)
    assert math.isfinite(est[0])


def _point(**kw):
    base = {'item_id': 3, 'kind': 0, 'point_idx': 1, 'zone': 0, 'x_mm': 335.0, 'y_mm': -97.5,
            'contact_z_mm': 60.1, 'depth_mm': 24.0, 'force_n': 25.0, 'tool': 1, 'ok': True}
    base.update(kw)
    return NS(**base)


def test_point_without_stiffness_field_is_nan():
    conv = Converter()
    d = conv.point(_point())
    assert math.isnan(d['stiffness_pct'])
    assert d['x_mm'] == 335.0 and d['ok']


def test_point_with_stiffness_field_is_used():
    d = Converter().point(_point(stiffness_pct=-12.5))
    assert d['stiffness_pct'] == -12.5


def test_failed_point_has_no_depth():
    d = Converter().point(_point(ok=False, depth_mm=0.0, contact_z_mm=0.0))
    assert math.isnan(d['depth_mm']) and math.isnan(d['contact_z_mm'])


def test_result_converts_marks():
    mark = NS(symbol=1, x_mm=401.0, y_mm=4.5, size_mm=28.0, drawn=0)
    r = NS(item_id=3, grade=1, defect_type=1, defect_x_mm=401.0, defect_y_mm=4.5,
           defect_d_mm=28.0, defect_depth_mm=38.0, defect_side=1,
           thickness_map=[60.0] * 27, stiffness_map=[0.0] * 27, marks=[mark],
           step_times=[-1.0] * 11, cycle_time_s=0.0, note='')
    d = Converter().result(r)
    assert d['marks'] == [(1, 401.0, 4.5, 28.0)] and d['marks_drawn'] == [0]


def test_cell_state_without_step_start_uses_first_seen_time():
    conv = Converter(clock=lambda: 100.0)
    zero = NS(sec=0, nanosec=0)
    m = NS(stamp=NS(sec=5, nanosec=500000000), step=4, step_name='x', state=1, item_id=2,
           slot=1, step_start=zero, detail='', count_pass=0, count_rework=0, count_fail=0,
           count_manual=0, speed_pct=70)
    d = conv.cell_state(m)
    assert d['step_start'] == 100.0 and d['stamp'] == 5.5
    assert 'speed_pct' not in d             # 속도는 화면에서 쓰지 않음
    assert seconds(NS(sec=1, nanosec=250000000)) == 1.25


# ------------------------------------------------------------ 관절 토크 (두산 드라이버는 effort = NaN)
NAN = float('nan')
JOINTS6 = [f'joint_{i}' for i in range(1, 7)]
FINGERS = ['rg2_finger_joint', 'rg2_left_inner_knuckle_joint']


def test_torques_all_nan_means_missing():
    assert joint_torques({'name': JOINTS6, 'effort': [NAN] * 6}) is None


def test_torques_all_zero_or_short_or_empty_means_missing():
    assert joint_torques({'name': JOINTS6, 'effort': [0.0] * 6}) is None
    assert joint_torques({'name': JOINTS6, 'effort': [1.0] * 5}) is None
    assert joint_torques({'name': JOINTS6, 'effort': []}) is None
    assert joint_torques({}) is None


def test_torques_partial_nan_only_that_joint_missing():
    tau = joint_torques({'name': JOINTS6, 'effort': [3.6, 54.5, NAN, 2.3, float('inf'), 1.1]})
    assert tau == [3.6, 54.5, None, 2.3, None, 1.1]


def test_torques_follow_joint_names_with_fingers_mixed_in():
    # 실제 /dsr01/joint_states처럼 손가락 관절이 섞이고 순서가 바뀌어도 이름으로 찾음
    names = FINGERS[:1] + list(reversed(JOINTS6)) + FINGERS[1:]
    effort = [0.0] + [6.0, 5.0, 4.0, 3.0, 2.0, 1.0] + [0.0]
    assert joint_torques({'name': names, 'effort': effort}) == [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    # 손가락 effort만 값이 있고 관절은 NaN이면 토크 없음
    effort = [9.0] + [NAN] * 6 + [9.0]
    assert joint_torques({'name': names, 'effort': effort}) is None


def test_joint_order_without_names_uses_first_six():
    assert joint_order(None) == [0, 1, 2, 3, 4, 5]
    assert joint_order(['a', 'b']) == [0, 1, 2, 3, 4, 5]


def test_place_service_torques_in_message_order():
    names = FINGERS[:1] + list(reversed(JOINTS6))
    m = {'name': names, 'effort': [NAN] * 7}
    eff = place_torques(m, [11.0, 22.0, 33.0, 4.0, 5.0, 6.0])
    assert len(eff) == 7 and math.isnan(eff[0])
    assert joint_torques({'name': names, 'effort': eff}) == [11.0, 22.0, 33.0, 4.0, 5.0, 6.0]


def test_motion_readouts():
    assert tcp_speed([3.0, 4.0, 0.0, 90.0, 0.0, 0.0]) == 5.0     # 회전(deg/s)은 뺌
    assert tcp_speed([]) is None and tcp_speed([float('nan')] * 6) is None
    mag, fz = tool_force([0.0, 3.0, -4.0, 1.0, 1.0, 1.0])
    assert mag == 5.0 and fz == -4.0
    assert tool_force([1.0, float('nan'), 0.0]) is None and tool_force(None) is None
    assert speed_text(None) == '-' and speed_text(4.04) == '4.0 mm/s'
    assert speed_text(250.4) == '250 mm/s' and speed_text(1250.0) == '1.25 m/s'
    assert force_text(None) == '-' and force_text(12.34) == '12.3 N'
