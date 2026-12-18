"""실시간 최대 힘 · 누른 깊이 (live.py)와 현재 점 따라가기."""

import math

import pytest

from seat_ui.constants import DENSE_GRID, RUNNING, STEP_NAMES
from seat_ui.live import LiveFeed, LivePress, SKIP_FAST_MM, SKIP_SLOW_MM

DT = 0.01                       # 드라이버 100 Hz


def stroke(p, t, top, contact, peak, depth=18.3, speed=25.0, offset=2.0, dwell=10):
    """
    hover(top)에서 내려가 접촉(contact) 뒤 depth만큼 누르고 올라오는 프레임을 넣습니다.

    힘: contact + 3 mm에서 스폰지에 닿아 contact에서 1.5 N, 바닥에서 peak (Fz는 offset만큼 어긋남).
    """
    def force(z):
        if z >= contact + 3.0:
            return 0.0
        if z >= contact:
            return 1.5 * (contact + 3.0 - z) / 3.0
        return 1.5 + (peak - 1.5) * min(1.0, (contact - z) / depth)

    frames = [top] * 10                                         # 멈춰 있음
    z = top
    while z > contact - depth:
        z = max(contact - depth, z - speed * DT)
        frames.append(z)
    frames += [contact - depth] * dwell
    while z < top:
        z = min(top, z + 40.0 * DT)
        frames.append(z)
    for z in frames:
        t += DT
        p.add(t, z, offset + force(z))
    return t


def test_one_stroke_counts_like_the_inspection_node():
    p = LivePress()
    stroke(p, 0.0, top=72.0, contact=60.0, peak=21.0)
    assert p.zero == pytest.approx(2.0)                         # 어긋난 Fz를 영점으로 지움
    assert p.skip_mm == SKIP_FAST_MM                              # 25 mm/s 누름
    assert p.max_force == pytest.approx(21.0, abs=0.01)
    assert p.depth == pytest.approx(18.3, abs=0.3)
    snap = p.snapshot()
    assert snap['pressed'] and not snap['contact']              # 다 누르고 올라옴
    assert snap['force'] == pytest.approx(0.0, abs=0.01)


def test_values_grow_while_pressing():
    p = LivePress()
    t = 0.0
    for z in [72.0] * 5 + [72.0 - 0.25 * k for k in range(1, 60)]:   # 바닥까지 가지 않고 멈춤
        t += DT
        f = 0.0 if z >= 63.0 else 1.5 + (21.0 - 1.5) * max(0.0, 60.0 - z) / 18.3
        p.add(t, z, 2.0 + max(0.0, f))
    assert p.snapshot()['contact']
    assert 0 < p.depth < 18.0 and 1.5 < p.max_force < 21.0


def test_pressing_the_same_point_again_counts_the_new_stroke():
    p = LivePress()
    t = stroke(p, 0.0, top=72.0, contact=60.0, peak=21.0)
    stroke(p, t, top=76.0, contact=60.5, peak=17.0)            # 검사 노드의 다시 누름
    assert p.max_force == pytest.approx(17.0, abs=0.01)


def test_new_point_clears_the_values():
    p = LivePress()
    stroke(p, 0.0, top=72.0, contact=60.0, peak=21.0)
    p.reset()
    assert math.isnan(p.max_force) and math.isnan(p.depth)
    assert not p.snapshot()['pressed']
    assert p.zero == pytest.approx(2.0)                         # 지금 힘은 마지막 영점으로


def test_searching_stroke_uses_the_short_skip():
    p = LivePress()
    stroke(p, 0.0, top=80.0, contact=60.0, peak=21.0, speed=10.0)
    assert p.skip_mm == SKIP_SLOW_MM                              # 10 mm/s로 찾는 누름 (첫 점)
    assert p.max_force == pytest.approx(21.0, abs=0.01)


def test_feed_counts_only_while_wanted_and_throttles():
    got = []
    feed = LiveFeed(got.append, every=0.1)
    feed.frame(0.0, 72.0, 2.0, now=0.0)
    assert got == []                                            # 꺼짐: 세지 않음
    feed.wanted = True
    for k in range(20):
        feed.frame(k * DT, 72.0, 2.0, now=k * 0.01)
    assert len(got) == 2                                        # 0.1초마다 한 번
    feed.new_point()
    feed.frame(0.3, 72.0, 2.0, now=0.195)
    assert len(got) == 3                                        # 새 점은 바로 넘김


# ---------------------------------------------------------------- 화면


@pytest.fixture
def qt(monkeypatch, tmp_path):
    monkeypatch.setenv('QT_QPA_PLATFORM', 'offscreen')
    monkeypatch.setenv('SEAT_HMI_DIR', str(tmp_path))
    from PyQt5.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def measuring_page():
    from seat_ui.history_db import HistoryDB
    from seat_ui.main_page import MainPage
    from seat_ui.sim_backend import SimBackend
    backend = SimBackend()
    backend.timer.stop()
    backend.beat.stop()
    p = MainPage(backend, HistoryDB())
    p.run_open = True
    p.on_state(dict(backend.snapshot(), step=4, step_name=STEP_NAMES[4], state=RUNNING,
                    item_id=1, slot=1))
    return p


def dense_msg(k, force=21.0):
    from seat_ui.constants import CHECK9, to_robot
    _r, _c, x, y = DENSE_GRID[k]
    rx, ry = to_robot(x, y)
    return {'item_id': 1, 'kind': CHECK9, 'point_idx': -1, 'zone': 1, 'x_mm': rx, 'y_mm': ry,
            'contact_z_mm': 0.1, 'depth_mm': 18.3, 'force_n': force, 'ok': True,
            'stiffness_pct': math.nan}


def test_current_point_tab_is_separate_from_point_details(qt):
    from seat_ui.main_page import TAB_DETAIL, TAB_NOW
    p = measuring_page()
    names = [b.text() for b in p.tab_buttons]
    assert names[:3] == ['● 현재 점', '점 상세', '수동 조작'] and names[3].startswith('알람 이력')
    assert p.side_tab == TAB_DETAIL
    p.tab_buttons[TAB_NOW].click()
    assert p.side_tab == TAB_NOW
    assert p.tab_buttons[TAB_NOW].isChecked() and not p.tab_buttons[TAB_DETAIL].isChecked()
    assert p.canvas.selected is None                            # 현재 점은 칸을 고르지 않음
    assert '지금 누르는 점 1번' in p.side_html
    p.on_point(dense_msg(0))
    assert '지금 누르는 점 2번' in p.side_html and '방금 잰 점' in p.side_html
    p.canvas.point_clicked.emit((5, 5))                         # 칸을 누르면 점 상세로
    assert p.side_tab == TAB_DETAIL and p.tab_buttons[TAB_DETAIL].isChecked()
    assert '선택한 점' in p.side_html and '방금 잰 점' not in p.side_html
    p.on_point(dense_msg(1))
    assert p.canvas.selected == (5, 5) and p.side_tab == TAB_DETAIL


def test_live_values_show_in_current_point(qt):
    from seat_ui.main_page import TAB_NOW
    p = measuring_page()
    p.tab_buttons[TAB_NOW].click()
    p.on_probe({'force': 14.8, 'max_force': 15.2, 'depth': 9.4, 'pressed': True,
                'contact': True})
    assert '15.2 N' in p.side_html and '9.4 mm' in p.side_html and '누르는 중' in p.side_html
    assert p._web_robot()['press_n'] == 14.8
    p.on_point(dense_msg(0, force=21.0))
    assert p.live is None                                       # 점이 오면 그 값으로 (다음 점은 새로)
    assert '지금 누르는 점 2번' in p.side_html and '기다리는 중' in p.side_html


def test_point_details_of_the_pressing_cell_also_show_live_values(qt):
    p = measuring_page()
    p.canvas.point_clicked.emit(DENSE_GRID[0][:2])
    p.on_probe({'force': 10.0, 'max_force': 11.5, 'depth': 6.0, 'pressed': True,
                'contact': True})
    assert '지금 누르는 점' in p.side_html and '11.5 N' in p.side_html


def test_bottom_bar_has_no_tool_force(qt):
    p = measuring_page()
    assert not hasattr(p, 'force_text')
    p._on_tick()
    assert p.backend.live.wanted                                # 4단계: 실시간 값을 셈


def test_after_the_reseat_the_slow_way_down_is_not_the_press():
    # 12-18 16:40: after the reseat the arm came down 12 mm slowly to the hover with a
    # noisy Fz (read as a contact), stopped, then pressed: the curve went 30 mm deep.
    p = LivePress()
    t, z = 0.0, 185.0
    for _ in range(20):                                          # at rest up high
        t += DT
        p.add(t, z, 3.0)
    k = 0
    while z > 173.4:                                             # slow and noisy, no contact
        t += DT
        k += 1
        z = max(173.4, z - 10.0 * DT)
        p.add(t, z, 5.5 + (2.5 if k % 7 < 4 else -1.0))
    for _ in range(30):                                          # stop at the hover
        t += DT
        p.add(t, z, 4.5)
    stroke(p, t, top=173.4, contact=163.0, peak=20.0, offset=4.5)
    assert p.depth == pytest.approx(18.3, abs=0.5)
    assert max(d for d, _ in p.trace) < 19.0


def test_a_move_far_past_a_press_depth_is_dropped():
    # the reseat push itself (down to TCP z 128 beside the sheet) is not a press
    p = LivePress()
    stroke(p, 0.0, top=185.0, contact=170.0, peak=8.0, depth=42.0)
    assert not p.trace and math.isnan(p.depth)


def test_web_chart_is_the_current_point_chart(qt):
    # 12-18: the web page draws the same two charts as the 현재 점 tab, live
    p = measuring_page()
    trace = [(0.5 * k, 1.2 * 0.5 * k) for k in range(1, 30)]
    p.on_probe({'force': 14.8, 'max_force': 15.2, 'depth': 9.4, 'pressed': True,
                'contact': True, 'trace': trace})
    c = p._web_chart()
    assert c['title'].startswith('지금 누르는 점') and c['title'].endswith('실시간')
    assert len(c['cur']) == 33 and c['cur'][10] == pytest.approx(6.0, abs=0.1)
    assert set(c) >= {'ref', 'void', 'pct', 'rows', 'note'}


def test_web_samples_carry_pen_down_while_drawing(qt):
    import time as _time
    p = measuring_page()
    p.backend.pen_down_t = _time.monotonic()
    got = []
    p.web_state = type('W', (), {'push_sample': lambda self, s: got.append(s),
                                 'active': lambda self: True})()
    m = {'name': [f'joint_{k}' for k in range(1, 7)], 'position': [0.0] * 6}
    p.cell['step'] = 8
    p._web_sample(m)
    p.cell['step'] = 4
    p._web_sample(m)
    assert got[0][-1] == 1 and got[1][-1] == 0
