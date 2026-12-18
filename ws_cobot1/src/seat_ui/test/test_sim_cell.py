"""웹 시뮬레이션 셀 (책상 · 스폰지 · 펜): 자리 값이 맞는지, 데모 팔 역기구학 · 누르기 · 마킹 경로, 웹 셀 값."""

import json
import math
import os
import re
import time

import numpy as np
import pytest
from seat_ui import sim_arm
from seat_ui.constants import (
    GRIP_RAW_CLOSED, grip_raw_joint, SHEET_MM, SHEET_OFFSET)

JS = os.path.join(os.path.dirname(sim_arm.__file__), 'web', 'static', 'robot3d.js')
HOME = [0.0, 0.0, 90.0, 0.0, 90.0, 0.0]


@pytest.fixture(scope='module')
def arm():
    return sim_arm.Arm()


@pytest.fixture
def qt(monkeypatch, tmp_path):
    monkeypatch.setenv('QT_QPA_PLATFORM', 'offscreen')
    monkeypatch.setenv('SEAT_HMI_DIR', str(tmp_path))
    from PyQt5.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def js_numbers(name):
    text = open(JS, encoding='utf-8').read()
    m = re.search(name + r':\s*\[([^\]]+)\]', text)
    return [float(v) for v in m.group(1).split(',')]


def js_value(name):
    text = open(JS, encoding='utf-8').read()
    return float(re.search(name + r':\s*([-\d.]+)', text).group(1))


def test_scene_places_match_the_cell_values():
    """
    robot3d.js의 스폰지 정렬 자리 · 윗면 · TCP · 펜꽂이 · 펜 길이 = seat_ui constants · sim_arm.

    윗면 = 실제 접촉 TCP 168 - 모델 손가락 끝 25.6. 펜 끝은 실제로 닿는 TCP z에서 윗면에 옴 (24° 기울기).
    """
    x0, y0, side = js_numbers('sheet')
    assert (x0 * 1000, y0 * 1000, side * 1000) == pytest.approx((*SHEET_OFFSET, SHEET_MM))
    assert js_value('top') * 1000 == pytest.approx(sim_arm.SIM_TOP)
    assert js_value('tcp') == pytest.approx(sim_arm.TCP_Z)
    assert js_numbers('penPick') == pytest.approx([*sim_arm.PEN_PICK, *sim_arm.PICK_ABC])
    tilt = math.radians(180.0 - sim_arm.PICK_ABC[1])
    drop = js_value('penTip') * 1000 * math.cos(tilt)
    assert drop == pytest.approx(sim_arm.PEN_TOUCH_Z - sim_arm.SIM_TOP, abs=0.5)


def test_scene_has_no_alignment_blocks_and_a_black_pen_holder():
    """12-18: 받침대 위 정렬 블록 · 세운 흰 판은 그리지 않고, 펜꽂이는 검정 (웹 범례도 같게)."""
    import re
    root = os.path.join(os.path.dirname(__file__), '..', 'seat_ui', 'web', 'static')
    js = open(os.path.join(root, 'robot3d.js')).read()
    props = js[js.index('const PROPS = ['):js.index('];', js.index('const PROPS = ['))]
    colors = re.findall(r"'(\w+)'\]", props)
    assert colors == ['deskTop', 'deskBody', 'mount', 'board', 'foam', 'plate']
    holder = re.findall(r"holder\([^)]*'(\w+)'\)", js)
    assert holder and set(holder) <= {'holder', 'holderBase'}
    for name in holder:
        rgb = [float(v) for v in re.search(name + r': \[([\d., ]+)\]', js).group(1).split(',')]
        assert max(rgb) < 0.25                              # 검정에 가까움
    html = open(os.path.join(root, 'index.html')).read()
    assert '레고' not in html and '펜꽂이' in html


def model_fingers(finger_q):
    """URDF 모델 홈 자세: TCP z (m) · 두 안쪽 손가락 꼭짓점 (base 좌표 m, 왼쪽 · 오른쪽)."""
    model = json.load(open(sim_arm.MODEL))
    blob = open(sim_arm.MODEL.replace('.json', '.bin'), 'rb').read()
    q = {f'joint_{k + 1}': math.radians(v) for k, v in enumerate([0, 0, 90, 0, 90, 180])}
    q['rg2_finger_joint'] = finger_q
    poses, kids = {}, {}
    for j in model['joints']:
        kids.setdefault(j['parent'], []).append(j)

    def value(j):
        if j.get('mimic'):
            return j['mimic']['mult'] * q.get(j['mimic']['joint'], 0.0) + j['mimic']['offset']
        return q.get(j['name'], 0.0)

    def go(link, m):
        poses[link] = m
        for j in kids.get(link, []):
            c = m @ sim_arm._h(sim_arm._rpy(*j['rpy']), j['xyz'])
            if j['type'] in ('revolute', 'continuous'):
                c = c @ sim_arm._h(sim_arm._axis(j['axis'], value(j)), (0, 0, 0))
            go(j['child'], c)

    go(model['root'], np.eye(4))
    tcp_z = (poses['link_6'] @ np.array([0, 0, sim_arm.TCP_Z, 1]))[2]
    out = []
    for link in ('rg2_left_inner_finger', 'rg2_right_inner_finger'):
        vs = []
        for shape in model['links'][link]:
            m = model['meshes'][shape['mesh']]
            v = np.frombuffer(blob, np.uint16, m['v_n'] * 3, m['v_off']).reshape(-1, 3)
            vs.append(v * m['step'] + np.array(m['lo']))
        out.append((poses[link][:3, :3] @ np.vstack(vs).T).T + poses[link][:3, 3])
    return tcp_z, out


def pad_gap_mm(left, right):
    """두 손가락 아래 20 mm (패드) 사이 틈: 손가락 중심을 잇는 수평 축 방향 (음수 = 겹침)."""
    axis = right.mean(0) - left.mean(0)
    axis[2] = 0.0
    axis /= np.linalg.norm(axis)
    low = min(left[:, 2].min(), right[:, 2].min())
    a, b = left[left[:, 2] < low + 0.02] @ axis, right[right[:, 2] < low + 0.02] @ axis
    return (b.min() - a.max()) * 1000


def test_model_fingertips_sit_below_the_tcp():
    """URDF 모델: 홈 자세 · 다 닫은 손가락의 가장 낮은 점이 TCP보다 FINGER_BELOW_TCP 아래."""
    tcp_z, fingers = model_fingers(grip_raw_joint(sim_arm.FINGER_TOUCH_MM))
    low = min(f[:, 2].min() for f in fingers)
    assert (tcp_z - low) * 1000 == pytest.approx(sim_arm.FINGER_BELOW_TCP, abs=0.5)


def test_closed_gripper_pads_touch_on_screen():
    """
    다 닫힌 RG2 (관절식 폭 GRIP_RAW_CLOSED, 팁 오프셋)를 화면은 패드가 딱 맞닿게 그림.

    모델 패드는 공식 폭 FINGER_TOUCH_MM에서 맞닿고 (더 좁으면 겹침), robot3d.js는 같은 값으로 오프셋을 뺌.
    """
    def gap(width_mm):
        return pad_gap_mm(*model_fingers(grip_raw_joint(width_mm))[1])

    touch = sim_arm.FINGER_TOUCH_MM
    assert gap(touch) == pytest.approx(0.0, abs=0.3)
    assert gap(touch - 3.0) < -2.0                              # 더 좁게 그리면 패드가 겹침
    assert gap(touch + 10.0) == pytest.approx(10.0, abs=1.0)
    text = open(JS, encoding='utf-8').read()
    closed, touch = re.search(r'RG2_CLOSED_MM = ([\d.]+), RG2_TOUCH_MM = ([\d.]+)', text).groups()
    assert float(closed) == GRIP_RAW_CLOSED and float(touch) == sim_arm.FINGER_TOUCH_MM
    # 펜을 쥔 폭 - 오프셋 = 화면 펜 굵기 (패드가 펜에 닿음)
    assert js_value('penR') * 2000 == pytest.approx(25.0 - GRIP_RAW_CLOSED, abs=0.4)


def test_demo_presses_with_the_gripper_fully_closed(qt):
    """데모 4단계: 실제처럼 0 mm로 다 닫고 누름 → 화면 폭 0 mm."""
    from seat_ui.constants import grip_width_mm, PAUSED, RUNNING
    from seat_ui.sim_backend import SimBackend
    b = SimBackend()
    b.timer.stop()
    b.beat.stop()
    got = []
    b.gripper.connect(got.append)
    b._new_sheet()
    b.idx = next(i for i, e in enumerate(b.plan) if e['step'] == 4)
    b.st, b.step, b.t = RUNNING, 4, 0.2
    for _ in range(20):
        b._robot_step()
    assert grip_width_mm(got[-1]['position'][0]) == pytest.approx(0.0, abs=1e-6)
    b.st = PAUSED                                       # 수동으로 0 mm를 보내도 같음
    assert b.gripper_move(60.0)[0]
    for _ in range(20):
        b._robot_step()
    assert grip_width_mm(got[-1]['position'][0]) == pytest.approx(60.0)
    assert b.gripper_move(0.0)[0]
    for _ in range(20):
        b._robot_step()
    assert grip_width_mm(got[-1]['position'][0]) == pytest.approx(0.0, abs=1e-6)


def test_fk_matches_the_team_home_flange(arm):
    """URDF 정기구학: 홈 관절에서 플랜지 = motion_server HOME_FLANGE (367.46, 6.14, 422.89)."""
    q = [-0.01, 0.03, 90.04, -0.01, 89.99, 179.96]
    flange = arm.tcp(q) @ np.array([0, 0, -sim_arm.TCP_Z, 1])
    assert flange[:3] * 1000 == pytest.approx([367.46, 6.14, 422.89], abs=2.0)
    assert arm.tcp(q)[2, 2] == pytest.approx(-1.0, abs=1e-3)      # 그리퍼는 아래를 봄


def test_ik_round_trip(arm):
    pick = sim_arm.doosan(*sim_arm.PEN_PICK, *sim_arm.PICK_ABC)
    q = arm.ik(pick, HOME)
    assert q is not None and np.abs(arm.tcp(q) - pick).max() < 1e-5
    assert arm.ik(sim_arm.doosan(2000.0, 0.0, 0.0, 0.0, 180.0, 0.0), HOME) is None   # 안 닿음


def test_mark_track_picks_the_pen_draws_and_puts_it_back(arm):
    marks = [(0, 420.0, 0.0, 30.0), (2, 520.0, 80.0, 30.0)]
    tr = sim_arm.mark_track(arm, HOME, 85.0, marks, HOME)
    assert set(tr.cuts) == {7, 8, 9} and tr.cuts[7] < tr.cuts[8] < tr.cuts[9]
    q, grip = tr.at(tr.cuts[7] - 0.01)
    assert grip == pytest.approx(sim_arm.PEN_GRIP)                # 7단계 끝: 펜을 쥐고 위로
    closed = [k for k in tr.keys if k[0] <= tr.cuts[7] and k[2] == sim_arm.PEN_GRIP]
    at_pick = arm.tcp(closed[0][1])[:3, 3] * 1000                 # 닫는 순간 = 펜꽂이 자세
    assert at_pick == pytest.approx(sim_arm.PEN_PICK, abs=0.5)
    touch = sim_arm.PEN_TOUCH_Z
    lows = [arm.tcp(k[1])[:3, 3] * 1000 for k in tr.keys
            if tr.cuts[7] < k[0] <= tr.cuts[8] and abs(arm.tcp(k[1])[2, 3] * 1000 - touch) < 0.1]
    for sym, cx, cy, size in marks:                               # 표시마다 그 자리에서 그림
        assert min(math.hypot(p[0] - cx, p[1] - cy) for p in lows) <= size / 2 + 0.5
    assert all(abs(math.hypot(p[0] - c[1], p[1] - c[2]) - c[3] / 2) < 0.6
               for p in lows if p[0] > 470 for c in [marks[1]])   # O는 반지름 15 mm 위
    q, grip = tr.at(tr.end[0])
    assert q == pytest.approx(HOME) and grip == pytest.approx(sim_arm.PEN_OPEN)
    for t in np.arange(0.0, tr.end[0], 0.05):                     # 책상 · 시트 속으로 안 들어감
        z = arm.tcp(tr.at(t)[0])[2, 3] * 1000
        assert z > sim_arm.PEN_PICK[2] - 5.0


def demo_at_scan(qt):
    """데모 백엔드를 한 시트의 4단계(측정)에 세워 둠 (타이머 없이)."""
    from seat_ui.constants import RUNNING
    from seat_ui.sim_backend import SimBackend
    b = SimBackend()
    b.timer.stop()
    b.beat.stop()
    b._new_sheet()
    b.idx = next(i for i, e in enumerate(b.plan) if e['step'] == 4)
    b.st, b.step = RUNNING, 4
    return b


def test_demo_presses_from_the_real_contact_height(qt):
    """데모 4단계: 점 위에서 접촉 TCP 168 위 12 mm부터 접촉 뒤 18 mm까지 누름 (화면 손가락이 스폰지에 안 묻힘)."""
    from seat_ui.constants import DENSE_GRID, to_robot
    b = demo_at_scan(qt)
    t0 = b.plan[b.idx]['scan'][0][0]
    zs = []
    for k in range(40):
        b.t = t0 + b.PRESS_S * k / 40
        q = b._press_q()
        m = b.arm.tcp(q)
        assert m[:2, 3] * 1000 == pytest.approx(to_robot(*DENSE_GRID[0][2:]), abs=0.1)
        zs.append(m[2, 3] * 1000)
    assert max(zs) == pytest.approx(sim_arm.PRESS_CONTACT_Z + 12.0, abs=0.1)
    assert min(zs) == pytest.approx(sim_arm.PRESS_CONTACT_Z - 18.0, abs=0.5)


def test_demo_points_carry_the_press_curve(qt):
    """실제 셀(ros_backend)처럼 데모 점 메시지에도 그 점의 깊이-힘 곡선(trace)이 붙어 점 상세 그래프가 나옴."""
    b = demo_at_scan(qt)
    b.live.wanted = True
    got = []
    b.point.connect(got.append)
    b.t = 0.0
    while len(got) < 2:
        b._tick()
    assert all(m['trace'] and max(f for _, f in m['trace']) > 10.0 for m in got)


def test_demo_reseats_after_points_44_66_88(qt):
    """
    dense.RESEAT_AFTER처럼 44 · 66 · 88번 점 뒤에 시트를 +x, +y로 다시 밀어 맞춤.

    그동안 detail은 '고밀도 44/121' 그대로(HMI는 이것으로 앎), 경로는 TCP z 128에서 x 269.2 → 299.2 ·
    x 472.4에서 y −165.3 → −135.3을 지나고, 끝나면 누르기 자세로 다음 점을 누름.
    """
    from seat_ui.constants import RESEAT_AFTER_POINTS, reseat_after
    b = demo_at_scan(qt)
    scan = b.plan[b.idx]['scan']
    assert [k + 1 for _, _, kind, k in scan if kind == 'reseat'] == list(RESEAT_AFTER_POINTS)
    ev = dict(b.plan[b.idx]['ev'])
    t0, t1, _, k = next(x for x in scan if x[2] == 'reseat')
    assert ev[t0].args == (k, True)                         # 44번 점을 보낸 뒤 시작
    before = [f for t, f in b.plan[b.idx]['ev'] if t <= t0][-1]
    assert before.func == b._dense_point
    b.detail = '고밀도 44/121'
    assert reseat_after(b.detail) == 44
    path = []
    for i in range(201):
        b.t = t0 + (t1 - t0) * i / 200
        path.append(b.arm.tcp(b._press_q())[:3, 3] * 1000)
    assert min(p[2] for p in path) == pytest.approx(128.0, abs=0.5)
    low = [b.arm.tcp(q)[:3, 3] * 1000 for _, q, _ in b._reseat_track(k).keys]
    low = [p for p in low if p[2] < 130.0]
    assert any(abs(p[0] - 299.2) < 1.0 and abs(p[1] - 27.0) < 1.0 for p in low)      # +x 끝
    assert any(abs(p[0] - 472.4) < 1.0 and abs(p[1] + 135.3) < 1.0 for p in low)     # +y 끝
    b.t = t1 + 0.001                                        # 45번 점: 누르기 자세에서 옆으로 옴
    rot = b.arm.tcp(b._press_q())[:3, :3]
    assert rot == pytest.approx(b.arm.tcp([0.0, 0.0, 90.0, 0.0, 90.0, 0.0])[:3, :3], abs=1e-4)


def test_demo_backend_follows_the_marking_track(qt):
    from seat_ui.constants import RUNNING
    from seat_ui.sim_backend import SimBackend
    b = SimBackend()
    b.timer.stop()
    b.beat.stop()
    b._new_sheet()
    b.sheet['res'] = {'marks': [(1, 450.0, 20.0, 30.0)]}
    b.plan = [{'step': 7, 'dur': 1.0, 'ev': []}, {'step': 8, 'dur': 1.5, 'ev': []},
              {'step': 9, 'dur': 0.8, 'ev': []}, {'step': 10, 'dur': 1.5, 'ev': []}]
    b.st = RUNNING
    b._enter(0)
    assert b.track is not None and b.plan[1]['dur'] > 3.0          # 그리는 길이에 맞춤
    while b.step == 7:
        b._tick()
    assert b.grip_mm == pytest.approx(sim_arm.PEN_GRIP)             # 펜을 쥐고 8단계로
    tcp = b.arm.tcp(b.q)[:3, 3] * 1000
    assert tcp[:2] == pytest.approx(sim_arm.PEN_PICK[:2], abs=1.0)
    low = math.inf
    while b.step == 8:                                              # 8단계도 같은 경로: 시트에 그림
        b._tick()
        tcp = b.arm.tcp(b.q)[:3, 3] * 1000
        if tcp[2] < low:
            low, at = tcp[2], tcp
    assert low == pytest.approx(sim_arm.SHEET_TOP + sim_arm.PEN_TIP - 2.0, abs=0.5)
    assert math.hypot(at[0] - 450.0, at[1] - 20.0) <= 15.5          # 삼각형 (반지름 15) 위
    assert b.step == 9 and b.track is not None


def test_web_cell_values(qt):
    from seat_ui.constants import RUNNING, STEP_NAMES
    from seat_ui.history_db import HistoryDB
    from seat_ui.main_page import MainPage
    from seat_ui.sim_backend import SimBackend
    b = SimBackend()
    b.timer.stop()
    b.beat.stop()
    p = MainPage(b, HistoryDB())
    assert p._web_cell() == {'state': 0, 'step': 0, 'item_id': 0, 'marks': [],
                             'manual': False, 'live': 'ready', 'reseat': 0}
    p.on_state(dict(b.snapshot(), state=RUNNING, step=8, step_name=STEP_NAMES[8], item_id=3))
    p.live_item = 3
    p.records[3] = {'result': {'marks': [(0, 420.04, -1.0, 30.0)]}}
    assert p._web_cell() == {'state': RUNNING, 'step': 8, 'item_id': 3,
                             'marks': [[0, 420.0, -1.0, 30.0]], 'manual': False, 'live': 'running',
                             'reseat': 0}


def test_hmi_shows_the_reseat_after_points_44_66_88(qt):
    """측정 중 detail '고밀도 44/121' = 시트 다시 밀어 맞춤: 로그 한 번, 위 띠 단계 글, 웹 cell.reseat."""
    from seat_ui.constants import RUNNING, STEP_NAMES
    from seat_ui.history_db import HistoryDB
    from seat_ui.main_page import MainPage
    from seat_ui.sim_backend import SimBackend
    b = SimBackend()
    b.timer.stop()
    b.beat.stop()
    p = MainPage(b, HistoryDB())
    lines = []
    p.log = lambda level, cat, text: lines.append((cat, text))
    base = dict(b.snapshot(), state=RUNNING, step=4, step_name=STEP_NAMES[4], item_id=2)
    p.on_state(dict(base, detail='고밀도 44/121 누르는 중'))
    assert p._web_cell()['reseat'] == 0 and not [t for c, t in lines if c == '측정']
    for _ in range(3):                                      # 5 Hz로 같은 값이 와도 로그는 한 번
        p.on_state(dict(base, detail='고밀도 44/121'))
    said = [t for c, t in lines if '다시 밀어 맞춰요' in t]
    assert len(said) == 1 and '44번 점 뒤' in said[0]
    assert p._web_cell()['reseat'] == 44 and '시트 다시 밀어 맞춤' in p.item_text.text()
    p.on_state(dict(base, detail='고밀도 45/121 누르는 중'))
    assert p._web_cell()['reseat'] == 0 and '밀어 맞춤' not in p.item_text.text()
    p.on_state(dict(base, detail='고밀도 45/121'))           # 다른 점 뒤에는 밀지 않음
    assert p._web_cell()['reseat'] == 0


def test_web_queue_colors_live_state_and_top_bar(qt):
    """대기열: 끝난 시트는 판정 색 코드, 지금 시트는 셀 상태 · 수동 조작과 단계. 머리줄: 핑 · 작업 시간."""
    from seat_ui.constants import ESTOP, FAIL, MANUAL, PASS, PAUSED, REWORK, RUNNING, STEP_NAMES
    from seat_ui.history_db import HistoryDB
    from seat_ui.main_page import MainPage, new_record
    from seat_ui.sim_backend import SimBackend
    b = SimBackend()
    b.timer.stop()
    b.beat.stop()
    p = MainPage(b, HistoryDB())

    def cell(st, step):
        p.on_state(dict(b.snapshot(), state=st, step=step, step_name=STEP_NAMES[step], item_id=5))
        return p._queue()

    cell(RUNNING, 4)                                            # 작업 시작 (이력을 비우고 5번 시트)
    for item, grade in ((1, FAIL), (2, PASS), (3, REWORK), (4, MANUAL)):
        p.records[item] = dict(new_record(item), done=True, grade=grade)
    q = cell(RUNNING, 4)
    assert [e['grade_code'] for e in q[:4]] == ['fail', 'pass', 'rework', 'manual']  # 불합격은 빨강
    assert [e['grade'] for e in q[:4]] == ['불합격', '합격', '재작업', '수작업']
    assert q[4]['status'] == 'running' and q[4]['live'] == 'running'
    assert q[4]['stage'] == '측정 · 판정 · 4단계'
    assert cell(PAUSED, 4)[4]['live'] == 'paused'
    assert cell(ESTOP, 8)[4]['live'] == 'estop' and cell(ESTOP, 8)[4]['stage'] == '결함 표시 · 7단계'
    cell(PAUSED, 4)
    p.manual_armed, p.armed_state = True, PAUSED                # 일시정지 중 수동 조작을 켬
    assert p._queue()[4]['live'] == 'manual' and p._web_cell()['manual'] is True
    p.manual_armed = False

    bar = p._web_bar()
    assert set(bar) == {'ping_ms', 'link_ok', 'work_s'} and bar['work_s'] >= 0
    p.latency, p.link_ok = 23.4, True
    assert p._web_bar()['ping_ms'] == 23
    p.link_ok = False
    assert p._web_bar() == dict(bar, ping_ms=None, link_ok=False)


def test_joint_samples_go_to_the_web_only_while_it_is_read(qt):
    """관절 값이 올 때마다 [시각, J1~J6 rad, 손가락, 단계, 수동]을 웹 자세 기록에 넣음 (보는 동안만)."""
    from seat_ui.constants import JOINT_NAMES, RUNNING, STEP_NAMES
    from seat_ui.history_db import HistoryDB
    from seat_ui.main_page import MainPage
    from seat_ui.sim_backend import SimBackend
    from seat_ui.web.state import WebState
    b = SimBackend()
    b.timer.stop()
    b.beat.stop()
    web = WebState()
    p = MainPage(b, HistoryDB(), web)
    msg = {'stamp': 0.0, 'name': list(JOINT_NAMES), 'position': [0.1, 0.2, 1.5, 0.0, 1.6, 3.1],
           'velocity': [0.0] * 6, 'effort': [1.0] * 6}
    p.on_joints(msg)
    assert len(web._track) == 0                                 # 아무도 안 봄
    web.snapshot()
    p.on_state(dict(b.snapshot(), state=RUNNING, step=4, step_name=STEP_NAMES[4], item_id=1))
    p.on_gripper({'position': [0.42], 'effort': [0.0]})
    p.on_joints(msg)
    t, *rest = web._track[-1]
    assert abs(t - time.time()) < 2 and rest == [0.1, 0.2, 1.5, 0.0, 1.6, 3.1, 0.42, 4, 0]
