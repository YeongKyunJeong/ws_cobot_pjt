"""Point graphs (judgement band) and the judgement-method window text."""
from seat_ui.constants import CHECK9, FAIL, MARK_TRI, PRESS27, REWORK
from seat_ui.constants import MARK_X, PASS, POINTS_ROBOT
from seat_ui.judge_help import extra_reasons, method_html, point_reasons, sheet_html
from seat_ui.plots import (
    add_sample, badge_text, band_state, BEFORE, contact_time, DONE, INSIDE, k7_22, SHORT,
)


def press(top_n, k=1.5, dt=0.04, v=1.0):
    """Linear sponge: force = k × depth, pressed at v mm/s up to top_n."""
    samples, t, d = [], 0.0, 0.0
    while True:
        f = k * d
        add_sample(samples, t, d, f)
        if f >= top_n:
            return samples
        t += dt
        d += v * dt


def test_k7_22_and_contact():
    s = press(25.0, k=1.5)
    assert abs(k7_22(s) - 1.5) < 0.01
    assert abs(contact_time(s) - 2.0) < 0.05          # 3 N at 2 mm, 1 mm/s
    assert k7_22(press(20.0)) is None


def test_band_states():
    assert band_state([], True) == BEFORE
    assert band_state(press(5.0), True) == BEFORE
    assert band_state(press(12.0), True) == INSIDE
    assert band_state(press(25.0), True) == DONE
    assert band_state(press(25.0), False) == DONE
    assert band_state(press(12.0), False) == SHORT     # finished below 22 N
    assert '통과' in badge_text(DONE, press(25.0)) and 'K7-22 1.50' in badge_text(DONE, press(25.0))
    assert '측정 중' in badge_text(INSIDE, press(12.0))


def rec(result=None, check9=None, extras=()):
    measured = {i: {'ok': True} for i in range(27)}
    return {'item': 3, 'measured': measured, 'extras': list(extras), 'result': result,
            'check9': check9 or {}}


def result(grade, marks=(), thick=None):
    return {'grade': grade, 'defect_type': 1, 'defect_x_mm': 425.0, 'defect_y_mm': 22.5,
            'thickness_map': thick or [60.0] * 27, 'marks': list(marks), 'note': ''}


def test_method_mentions_every_step_and_grade():
    html = method_html()
    for word in ('27점', '의심', '3×3', 'K7-22', '합격', '재작업', '불합격', '수작업', '△', 'X'):
        assert word in html


def test_sheet_summary():
    assert '측정이 시작되면' in sheet_html(None)
    html = sheet_html(rec(result(REWORK, [(MARK_TRI, 425.0, 22.5, 30.0)]),
                          check9={11: '이상', 4: '정상'}))
    assert '재작업' in html and '△ (425, 22)' in html
    assert '이상</b> 11번' in html and '정상</b> 4번' in html
    assert '±3 mm 안' in html
    thin = [60.0] * 27
    thin[5] = 55.0
    html = sheet_html(rec(result(FAIL, thick=thin)))
    assert '얇음 6번' in html and '기호: 없음' in html


def test_sheet_summary_falls_back_to_check9_zones():
    extras = [{'kind': CHECK9, 'zone': 11}, {'kind': CHECK9, 'zone': 11},
              {'kind': PRESS27, 'zone': 0}]
    html = sheet_html(rec(extras=extras))
    assert '3×3 확인함): 11번' in html and '판정은' in html


def judged(grade, marks=(), thick=None, defect=1):
    r = result(grade, marks, thick)
    r['defect_type'] = defect
    return r


def test_point_reasons_void():
    x, y = POINTS_ROBOT[10]                                   # 11번
    rw = rec(judged(REWORK, [(MARK_TRI, x, y, 30.0)]), check9={11: '작은 기공'})
    title, _c, lines = point_reasons(rw, 10, -13.0)
    text = ' '.join(lines)
    assert title == '재작업 대상인 이유'
    assert '강성 -13%' in text and '작은 기공' in text and '△' in text and '2열' in text
    assert point_reasons(rw, 0) is None                       # 대상 아님
    x2, y2 = POINTS_ROBOT[3]
    fail = rec(judged(FAIL, [(MARK_X, x, y, 30.0), (MARK_X, x2, y2, 30.0)]))
    title, _c, lines = point_reasons(fail, 3)
    assert title == '불합격 대상인 이유' and '2곳' in ' '.join(lines) and 'X' in ' '.join(lines)
    assert point_reasons(rec(judged(PASS)), 10) is None and point_reasons(rec(), 10) is None


def test_point_reasons_thickness():
    thick = [60.0] * 27
    thick[2], thick[7] = 63.6, 56.5
    r = rec(judged(FAIL, thick=thick, defect=5))
    lines = ' '.join(point_reasons(r, 2)[2])
    assert '+3.6 mm' in lines and '두꺼움' in lines and '가장 나쁜' in lines
    assert '-3.5 mm' in ' '.join(point_reasons(r, 7)[2])


def test_extra_reasons_on_mark():
    x, y = POINTS_ROBOT[10]
    extra = {'zone': 11, 'x_mm': x + 30.0, 'y_mm': y}
    r = rec(judged(REWORK, [(MARK_TRI, x + 30.0, y, 30.0)]), check9={11: '이상'},
            extras=[dict(extra, kind=CHECK9, label='11-2')])
    assert '<b>11-2</b>' in ' '.join(point_reasons(r, 10)[2])
    title, _c, lines = extra_reasons(r, extra)
    assert '가장 이상한 점' in lines[0] and '△' in ' '.join(lines)
    assert extra_reasons(r, dict(extra, x_mm=x - 30.0)) is None
