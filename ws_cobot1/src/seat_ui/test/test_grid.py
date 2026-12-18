"""고밀도 121점: 히트맵 값, 판정 글 읽기, 판정 설명, 누름 시트, 점 받기."""

import math

import pytest

from seat_ui.constants import (
    CHECK9, DENSE_GRID, DENSE_ORDER, FAIL, MARK_TRI, PASS, PRESS27, REWORK, STIFFNESS, THICKNESS,
    to_robot,
)
from seat_ui.drawing import signed, thick_text
from seat_ui.grid import heat_values, note_rest, parse_voids, stiffness_pct, void_cells
from seat_ui.judge_help import method_html, point_reasons, sheet_html

NOTE_ONE = '작은 기공 (395, -2) 점 [36, 37] z 3.1'
NOTE_TWO = '큰 기공 (455, 22) 점 [50, 51, 60, 61, 62] z 4.5, 작은 기공 (335, 142) 점 [121] z 2.9'


def point(cell, force=21.0, depth=18.3, z=0.0, ok=True):
    x, y = to_robot(*next(g[2:] for g in DENSE_GRID if g[:2] == cell))
    return {'item_id': 1, 'kind': CHECK9, 'point_idx': -1, 'zone': 1, 'x_mm': x, 'y_mm': y,
            'contact_z_mm': z if ok else math.nan, 'depth_mm': depth if ok else math.nan,
            'force_n': force, 'ok': ok, 'stiffness_pct': math.nan,
            'number': DENSE_ORDER[cell] + 1, 'cell': cell}


def full_sheet(soft=(), edge_force=19.0):
    pts = {}
    for r, c, _x, _y in DENSE_GRID:
        edge = r in (0, 10) or c in (0, 10)
        f = edge_force if edge else 21.0
        pts[(r, c)] = point((r, c), force=f * (0.6 if (r, c) in soft else 1.0))
    return pts


def result(grade=PASS, note='', marks=()):
    return {'item_id': 1, 'grade': grade, 'defect_type': 1 if grade in (REWORK, FAIL) else 0,
            'defect_x_mm': math.nan, 'defect_y_mm': math.nan, 'marks': list(marks),
            'thickness_map': [math.nan] * 27, 'stiffness_map': [math.nan] * 27, 'note': note}


# ---------------------------------------------------------------- 히트맵 값
def test_stiffness_compares_within_edge_and_inner_groups():
    s = stiffness_pct(full_sheet(soft={(5, 5)}))
    assert len(s) == 121
    assert abs(s[(0, 0)]) < 1e-9 and abs(s[(4, 4)]) < 1e-9     # 테두리가 원래 물러도 0 %
    assert s[(5, 5)] == pytest.approx(-40.0)                    # 무른 점만 -


def test_stiffness_waits_for_enough_points_in_a_group():
    pts = {g[:2]: point(g[:2]) for g in DENSE_GRID[:4]}            # 첫 줄 4점 (테두리)
    assert stiffness_pct(pts) == {}
    pts.update({g[:2]: point(g[:2]) for g in DENSE_GRID[4:6]})
    assert len(stiffness_pct(pts)) == 6


def test_failed_points_have_no_heat_value():
    pts = full_sheet()
    pts[(3, 3)] = point((3, 3), ok=False)
    for kind in (STIFFNESS, THICKNESS):
        assert (3, 3) not in heat_values(pts, kind) and len(heat_values(pts, kind)) == 120


def test_thickness_is_relative_to_the_sheet_median():
    pts = full_sheet()
    pts[(2, 2)] = point((2, 2), z=1.5)
    t = heat_values(pts, THICKNESS)
    assert t[(2, 2)] == pytest.approx(1.5) and t[(7, 7)] == pytest.approx(0.0)


# ---------------------------------------------------------------- 판정 글
def test_parse_voids_reads_the_inspection_note():
    one = parse_voids(result(REWORK, NOTE_ONE))
    assert len(one) == 1 and not one[0]['large'] and one[0]['z'] == 3.1
    assert one[0]['cells'] == {DENSE_GRID[35][:2], DENSE_GRID[36][:2]}
    two = parse_voids(result(FAIL, NOTE_TWO))
    assert [v['large'] for v in two] == [True, False] and len(two[0]['cells']) == 5
    assert void_cells(result(FAIL, NOTE_TWO)) == two[0]['cells'] | two[1]['cells']


def test_void_cells_fall_back_to_marks_when_the_note_changes():
    x, y = to_robot(150.0, 150.0)
    cells = void_cells(result(REWORK, '형식이 바뀐 글', [(MARK_TRI, x, y, 30.0)]))
    assert (5, 5) in cells and len(cells) == 5          # 가운데 + 위아래 양옆 (반지름 27 mm)


def test_note_rest_keeps_only_other_text():
    assert note_rest(NOTE_TWO) == ''
    assert note_rest('기공 없음 (고밀도 121점)') == ''
    assert note_rest('유효 점 90/121') == '유효 점 90/121'


def test_signed_text_has_no_negative_zero():
    assert signed(-0.3, 0) == '0'
    assert signed(-0.04) == '0.0'
    assert signed(-17.4, 0) == '-17'
    assert signed(0.25) == '+0.2'
    assert thick_text(-0.02, ' mm') == '0.0 mm'


# ---------------------------------------------------------------- 판정 설명
def test_method_mentions_every_step_and_grade():
    html = method_html()
    for word in ('121점', '점수 없음', '18 %', '10 %', '테두리 40점', '큰 기공', '작은 기공', '합격',
                 '재작업',
                 '불합격', '수작업', '97점'):
        assert word in html


def test_sheet_summary_and_point_reason():
    rec = {'points': full_sheet(), 'result': result(REWORK, NOTE_ONE)}
    html = sheet_html(rec)
    assert '121점</b> 측정' in html and '작은 기공' in html and '재작업' in html
    title, _color, lines = point_reasons(rec, DENSE_GRID[35][:2])
    assert '재작업' in title and any('작은 기공 1곳' in line for line in lines)
    assert point_reasons(rec, (0, 0)) is None                  # 기공 칸이 아님
    assert point_reasons({'points': {}, 'result': None}, (0, 0)) is None


# ---------------------------------------------------------------- 화면 (Qt)
@pytest.fixture
def qt(monkeypatch, tmp_path):
    monkeypatch.setenv('QT_QPA_PLATFORM', 'offscreen')
    monkeypatch.setenv('SEAT_HMI_DIR', str(tmp_path))
    from PyQt5.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def test_pressed_tile_pulses_only_while_moving(qt):
    from seat_ui.widgets import SheetCanvas
    canvas = SheetCanvas()
    canvas.resize(400, 400)
    canvas.rec = {'points': {(0, 0): point((0, 0))}, 'result': None}
    canvas.live, canvas.now = True, (0, 1)
    canvas.set_moving(True)
    canvas.grab()
    assert canvas.pulse.isActive()
    canvas.set_moving(False)
    canvas.grab()
    assert not canvas.pulse.isActive()


def test_void_tiles_take_the_grade_colour(qt):
    from PyQt5.QtGui import QColor
    from seat_ui.constants import P_DONE, P_OK, P_REWORK
    from seat_ui.widgets import cell_fill
    r = result(REWORK, NOTE_ONE)
    voids = void_cells(r)
    cell = DENSE_GRID[35][:2]                                       # 36번 = 4행 9열 (돌아오는 줄)
    assert cell == (3, 8)
    m = point(cell)
    assert cell_fill(cell, m, None, P_REWORK, voids) == P_DONE       # 판정 전: 측정 완료만
    assert cell_fill(cell, m, r, P_REWORK, voids) == P_REWORK
    assert cell_fill((0, 0), point((0, 0)), r, P_REWORK, voids) == P_OK
    assert QColor(P_REWORK).isValid()


def page(qt):
    from seat_ui.history_db import HistoryDB
    from seat_ui.main_page import MainPage
    from seat_ui.sim_backend import SimBackend
    backend = SimBackend()
    backend.timer.stop()
    backend.beat.stop()
    p = MainPage(backend, HistoryDB())
    p.run_open = True
    return p


def msg(cell, **kw):
    """/inspection/point dict (화면이 붙이는 number · cell 없이)."""
    m = {k: v for k, v in point(cell).items() if k not in ('number', 'cell')}
    m.update(kw)
    return m


def test_dense_points_fill_the_sheet_and_press27_maps_are_ignored(qt):
    p = page(qt)
    for k in range(3):
        p.on_point(msg(DENSE_GRID[k][:2]))
    rec = p.records[1]
    assert len(rec['points']) == 3 and rec['points'][(0, 2)]['number'] == 3
    after = msg((0, 0), kind=PRESS27, point_idx=5, force_n=0.0, depth_mm=0.0)
    p.on_point(after)                                       # 판정 뒤 27점: 조용히 버림
    assert len(rec['points']) == 3 and not rec['other_warned']
    p.on_point(msg((0, 0), kind=PRESS27, point_idx=1, force_n=25.0))
    assert rec['other_warned']                              # 27점 방식 점: 한 번 알림


def test_first_point_again_restarts_the_scan(qt):
    p = page(qt)
    for k in range(5):
        p.on_point(msg(DENSE_GRID[k][:2]))
    p.on_point(msg(DENSE_GRID[0][:2]))
    assert list(p.records[1]['points']) == [DENSE_GRID[0][:2]]


def test_parse_voids_reads_the_curve_note():
    from seat_ui.grid import parse_voids
    note = ('작은 기공 (398, 70) 점 [85, 86] 곡선 29.9% 점수 5.2; '
            '작은 기공 (503, -2) 점 [52] 곡선 25.3% 점수 4.5; 최대 곡선 29.9%/20 점 [85, 86]')
    v = parse_voids({'note': note})
    assert [x['numbers'] for x in v] == [[85, 86], [52]]
    assert v[1]['curve'] == 25.3 and v[1]['z'] == 4.5 and not v[1]['large']


def test_parse_voids_reads_the_curve_only_note():
    # 12-18 16:20: no score in the note any more
    import math
    from seat_ui.grid import parse_voids
    note = ('작은 기공 (398, 70) 점 [85, 86] 곡선 22.8%; 작은 기공 (503, -2) 점 [52, 53] 곡선 18.9%; '
            '최대 곡선 22.8%/18 점 [85, 86] (약한 점 13.9%/10)')
    v = parse_voids({'note': note})
    assert [x['numbers'] for x in v] == [[85, 86], [52, 53]]
    assert v[1]['curve'] == 18.9 and math.isnan(v[1]['z'])


def test_strongest_pair_is_read_and_shown_not_left_in_the_remarks(qt):
    """dense.grade 글 끝의 '최대 곡선 ...' (가장 무른 짝): 비고에 남기지 않고 판정 결과 · 판정 방법 창에 풀어 씀."""
    from seat_ui.constants import PASS
    from seat_ui.grid import note_rest, parse_top, parse_voids, top_text, void_strength
    from seat_ui.judge_help import sheet_html
    from seat_ui.widgets import ResultView
    note = '기공 없음 (고밀도 121점), 최대 곡선 14.3%/18 점 [55, 56] (약한 점 11.2%/10)'
    top = parse_top({'note': note})
    assert top == {'mean': 14.3, 'mean_line': 18.0, 'weak': 11.2, 'weak_line': 10.0,
                   'numbers': [55, 56]}
    assert top_text(top) == '가장 무른 짝 55 · 56번 평균 14.3 % (기공 18 %), 약한 쪽 11.2 % (10 %)'
    assert note_rest(note) == '' and note_rest('유효 점 90/121') == '유효 점 90/121'
    r = {'grade': PASS, 'defect_type': 0, 'marks': [], 'note': note, 'item_id': 1}
    rec = {'result': r, 'points': {}}
    assert '가장 무른 짝 55 · 56번' in sheet_html(rec)
    view = ResultView()
    view.set_result(rec)
    assert '가장 무른 짝 55 · 56번' in view.values['기공'].text()
    assert view.values['비고'].text() == '-'
    voids = parse_voids({'note': '작은 기공 (503, -2) 점 [52, 53] 곡선 18.9%, ' + note[13:]})
    assert void_strength(voids[0]) == '곡선 18.9 % (가장 무른 짝 평균)'
    r.update(note='작은 기공 (503, -2) 점 [52, 53] 곡선 18.9%', grade=1)
    view.set_result(rec)
    assert 'nan' not in view.values['기공'].text() and '곡선 18.9 %' in view.values['기공'].text()
    assert void_strength(parse_voids({'note': '작은 기공 (1, 2) 점 [3] z 3.1'})[0]) == 'z 3.1'


def test_pair_chart_needs_both_points_soft(qt):
    from seat_ui.press_chart import PairChart
    colors = {k: '#888888' for k in ('panel', 'text', 'muted', 'cur', 'ref', 'void', 'ok')}
    ch = PairChart(colors)
    ch.resize(400, 300)
    ch.set_data('t', [('이 점 혼자', 49.5, 49.5), ('+ 120번 평균', 27.6, 5.8)])
    ch.grab()                                     # paints without error
    ch.set_data('t', [('이 점 혼자', 20.1, 20.1), ('+ 53번 평균', 18.9, 17.8)])
    ch.grab()
