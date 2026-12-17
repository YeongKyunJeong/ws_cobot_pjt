"""
판정 방법 창 (로봇 상태 옆 버튼): 처음 보는 사람도 등급이 어떻게 나오는지 알 수 있게.

내용은 검사 노드 코드를 따릅니다: seat_inspection/bands.py (지표 · 의심), check9.py (3×3 확인),
grading.py (등급 · 기호). 수치가 바뀌면 여기도 고칩니다 (docs/D-1 검사 알고리즘 변경사항.md).

- method_html(): 고정 설명 (순서 → 지표 → 의심 → 3×3 확인 → 등급 · 기호).
- sheet_html(rec): 지금 보는 시트가 왜 그 등급인지 (의심점, 3×3 결과, 두께, 등급, 기호).
- point_reasons(rec, i) · extra_reasons(rec, extra): 점 상세에서 고른 점이 왜 재작업 · 불합격
  대상(누름 시트의 주황 · 빨강 점)인지 짧은 줄 몇 개.
"""

import math

from .constants import (
    AMBER, BLUE, DEFECT_TEXT, FAIL, GRADE_COLOR, GRADE_TEXT, GREEN, LINE, MANUAL, MARK_TEXT,
    MUTED, PASS, POINTS_ROBOT, RED, REWORK, TEXT, THICK_LIMIT, VIOLET,
)
from .drawing import _zone_of, flagged_points, SAME_MM

STEPS = [('①', '27점 누르기', 'PRESS27'), ('②', '의심점 고르기', '같은 그룹과 비교'),
         ('③', '3×3 확인', 'CHECK9'), ('④', '등급', '합격 · 재작업 · 불합격 · 수작업'),
         ('⑤', '기호 그리기', '펜으로 △ · X')]

METRICS = [
    ('K7-22 (late_k)', '7 N → 22 N 사이 기울기 (N/mm)', '오른쪽 그래프의 <b>판정 구간</b>. '
     '단단하면 크고, 속이 비면 작아요. 강성 % · 히트맵 색이 이 값이에요.'),
    ('W5 (early_work)', '3 N 닿은 뒤 5 mm까지 누른 일', '처음 들어갈 때 무르면 작아요.'),
    ('W15 (total_work)', '3 N 닿은 뒤 15 mm까지 누른 일', '깊게 무르면 작아요.'),
    ('slope_gain', '기울기(10~15 mm) − 기울기(0~5 mm)', '안쪽이 비면 나중 기울기가 덜 올라가요.'),
    ('두께', '8 N에 닿는 높이 − 도마 높이', '도마 높이가 없으면 같은 그룹 대비 상대값.'),
]

GRADES = [
    (PASS, '이상 영역 없음, 두께 ±3 mm 안', '없음'),
    (REWORK, '이상 영역 1곳이 2열 · 2줄 이내 (작은 기공 포함), 또는 +3 mm 넘게 두꺼움',
     f'{MARK_TEXT[1]} (가장 이상한 점)'),
    (FAIL, '이상 영역이 3열 또는 3줄 이상, 이상 영역 2곳 이상, 또는 −3 mm 넘게 얇음',
     f'{MARK_TEXT[0]} (영역마다 가장 이상한 점)'),
    (MANUAL, '결함 없이 애매한 영역만 있음, 또는 측정을 끝내지 못함', '없음 (알람)'),
]

CHECK9_COLOR = {'의심': AMBER, '이상': RED, '작은 기공': RED, '정상': GREEN, '애매': VIOLET}


def _h(text, color=TEXT):
    return (f'<p style="margin:14px 0 4px 0;font-size:17px;font-weight:bold;color:{color}">'
            f'{text}</p>')


def _p(text):
    return f'<p style="margin:2px 0 6px 0;font-size:15px;color:{TEXT}">{text}</p>'


def _note(text):
    return f'<p style="margin:2px 0 6px 0;font-size:14px;color:{MUTED}">{text}</p>'


def _table(head, rows, widths):
    cells = ''.join(f'<th align="left" width="{w}" style="background:#EEF4FD;padding:5px 7px;'
                    f'font-size:14px;color:{MUTED}">{h}</th>' for h, w in zip(head, widths))
    body = ''
    for row in rows:
        body += '<tr>' + ''.join(f'<td style="padding:5px 7px;font-size:14px;color:{TEXT};'
                                 f'border-top:1px solid {LINE}">{c}</td>' for c in row) + '</tr>'
    return (f'<table width="100%" cellspacing="0" style="border:1px solid {LINE};'
            f'margin:4px 0 6px 0"><tr>{cells}</tr>{body}</table>')


def flow_html():
    """① → ⑤ 순서 띠."""
    boxes = []
    for mark, name, sub in STEPS:
        boxes.append(f'<td align="center" style="background:#EEF4FD;border:1px solid {LINE};'
                     f'padding:6px 4px"><b style="color:{BLUE};font-size:15px">{mark} {name}</b>'
                     f'<br><span style="color:{MUTED};font-size:12px">{sub}</span></td>')
    arrow = f'<td align="center" style="color:{BLUE};font-size:18px">›</td>'
    return f'<table width="100%" cellspacing="2"><tr>{arrow.join(boxes)}</tr></table>'


def method_html():
    """고정 설명. 처음 보는 사람이 위에서 아래로 읽으면 되게."""
    grade_rows = [(f'<b style="color:{GRADE_COLOR[g]}">{GRADE_TEXT[g]}</b>', when, mark)
                  for g, when, mark in GRADES]
    return ''.join([
        _p('로봇이 RG2 손가락으로 시트를 눌러 보고, <b>같은 시트 안의 다른 곳보다 유난히 무르게 '
           '들어가는 곳</b>(속 기공)을 찾아요. 기준은 늘 <b>같은 시트 · 같은 그룹의 중앙값</b>이라 '
           '시트마다 딱딱함이 달라도 그 시트 안에서 비교해요.'),
        flow_html(),
        _h('① 27점 누르기 (PRESS27)'),
        _p('한 점을 25 N까지 천천히 눌러 <b>힘-깊이 곡선</b>을 얻어요 (점 상세 오른쪽 위 그래프). '
           '곡선에서 아래 지표를 구해요.'),
        _table(('지표', '무엇', '읽는 법'), METRICS, (130, 230, 330)),
        _h('② 의심점 고르기'),
        _p('27점을 <b>가장자리 13점</b>과 <b>안쪽 14점</b> 두 그룹으로 나눠, 각 지표를 그 그룹의 '
           '중앙값과 비교해요.'),
        _p('<b>손실 % = 100 × (1 − 이 점 지표 ÷ 그룹 중앙값)</b> &nbsp; → 지표 하나라도 손실이 '
           '정상 범위를 크게 넘으면 <b style="color:{}">의심</b>. 두께가 시트 중앙값과 2.5 mm 넘게 '
           '달라도 의심이에요.'.format(AMBER)),
        _note('화면의 강성 % = K7-22 손실의 반대 부호 (+ 단단함 · − 무름). 히트맵은 ±18 %에서 끝 색. '
              '정상 범위는 정상 시트로 정한 그룹별 값이에요 (seat_scan.yaml).'),
        _h('③ 3×3 확인 (CHECK9)'),
        _p('의심점 둘레 8점(가로 30 mm · 세로 24 mm 간격)을 더 눌러요. 가운데는 ①의 값을 다시 써요. '
           '화면의 11-1 ~ 11-8 = 11번 점 둘레 첫째 ~ 여덟째.'),
        _p('점마다 <b>점수 = min(힘 지표, 일 지표)</b> (힘 지표 = K7-22 · slope_gain 중 큰 손실, '
           '일 지표 = W5 · W15 중 큰 손실, 정상 범위로 나눈 값). 9점 중 최고 점수가'),
        _table(('결과', '언제'), [
            (f'<b style="color:{GREEN}">정상</b>', '1 미만'),
            (f'<b style="color:{RED}">이상</b>', '1 이상 (그 방향으로 3점 더 눌러 크기를 잼)'),
            (f'<b style="color:{RED}">작은 기공</b>',
             '둘레는 정상인데 가운데를 한 번 더 눌러도 같은 지표로 또 의심'),
            (f'<b style="color:{VIOLET}">애매</b>', '계산할 수 없는 점이 있음')], (110, 580)),
        _h('④ 등급 · ⑤ 기호'),
        _p('이상 영역의 크기는 이상 점이 걸친 <b>열 · 줄 수</b>로 봐요 (지름은 재지 않음).'),
        _table(('등급', '언제', '기호'), grade_rows, (80, 440, 170)),
        _note(f'결함이 여러 개면 가장 나쁜 것이 등급이에요. 기호는 펜으로 30 mm 크기. '
              f'두께 불량(±{THICK_LIMIT:g} mm)은 기록만 하고 기호는 그리지 않아요. '
              '지금은 무른 쪽만 잡고 단단한 곳은 못 잡아요.'),
    ])


def _num_list(nums):
    return ', '.join(f'{n}번' for n in nums)


def sheet_html(rec):
    """지금 보는 시트: 의심점 → 3×3 결과 → 두께 → 등급 · 기호. 기록이 없으면 안내 한 줄."""
    if not rec or not (rec['measured'] or rec['result']):
        return _note('측정이 시작되면 이 시트가 왜 그 등급인지 여기에 나와요.')
    out = []
    done = sum(1 for m in rec['measured'].values() if m['ok'])
    out.append(_p(f'27점 중 <b>{done}점</b> 측정 · 3×3 확인 <b>{len(rec["extras"])}점</b>'))
    by = {}
    for n, status in sorted(rec.get('check9', {}).items()):
        by.setdefault(status, []).append(n)
    if by:
        parts = [f'<b style="color:{CHECK9_COLOR.get(s, TEXT)}">{s}</b> {_num_list(ns)}'
                 for s, ns in by.items()]
        out.append(_p('의심점과 3×3 결과: ' + ' · '.join(parts)))
    elif rec['extras']:                     # 진행 글을 못 받았으면 3×3 확인한 출발 점으로
        zones = sorted({e['zone'] for e in rec['extras'] if e.get('zone')})
        out.append(_p(f'의심점 (3×3 확인함): {_num_list(zones)}'))
    elif rec['measured']:
        out.append(_p('의심점: 아직 없음 (또는 3×3 확인 전)'))
    r = rec['result']
    if r:
        thick = [v for v in r['thickness_map'] if math.isfinite(v)]
        if thick:
            med = sorted(thick)[len(thick) // 2]
            hi = [i + 1 for i, v in enumerate(r['thickness_map'])
                  if math.isfinite(v) and v - med > THICK_LIMIT]
            lo = [i + 1 for i, v in enumerate(r['thickness_map'])
                  if math.isfinite(v) and med - v > THICK_LIMIT]
            if hi or lo:
                out.append(_p('두께: ' + ' · '.join(
                    ([f'+{THICK_LIMIT:g} mm 넘게 두꺼움 {_num_list(hi)}'] if hi else [])
                    + ([f'−{THICK_LIMIT:g} mm 넘게 얇음 {_num_list(lo)}'] if lo else []))))
            else:
                out.append(_p(f'두께: 모두 중앙값 ±{THICK_LIMIT:g} mm 안'))
        g = r['grade']
        line = f'등급: <b style="color:{GRADE_COLOR[g]}">{GRADE_TEXT[g]}</b>'
        if r['defect_type']:
            line += f" · {DEFECT_TEXT.get(r['defect_type'], '')}"
            if math.isfinite(r['defect_x_mm']) and math.isfinite(r['defect_y_mm']):
                line += f" ({r['defect_x_mm']:.0f}, {r['defect_y_mm']:.0f}) mm"
        out.append(_p(line))
        marks = r.get('marks') or []
        names = [f'{MARK_TEXT.get(m[0], "?")} ({m[1]:.0f}, {m[2]:.0f})' for m in marks]
        out.append(_p('기호: ' + (', '.join(names) if names else '없음')))
        if r.get('note'):
            out.append(_note(r['note']))
    else:
        out.append(_note('판정은 측정 · 3×3 확인이 모두 끝나면 와요.'))
    return ''.join(out)


# ================================================================ 점 상세: 이 점이 왜 대상인지
def _median(values):
    v = sorted(x for x in values if math.isfinite(x))
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def _spot_name(x, y, extras):
    """기호 자리의 이름: 27점이면 'n번', CHECK9 점이면 이름표 '11-8', 모르면 ''."""
    for k, (px, py) in enumerate(POINTS_ROBOT):
        if math.hypot(x - px, y - py) <= SAME_MM:
            return f'{k + 1}번'
    for e in extras:
        if e.get('label') and math.hypot(x - e['x_mm'], y - e['y_mm']) <= SAME_MM:
            return e['label']
    return ''


def _void_reasons(r, marks, status, extras=()):
    """기호(이상 영역) 하나 이상이 이 구역에 있을 때의 줄."""
    out = []
    if status == '작은 기공':
        out.append('3×3 확인: 둘레 8점은 정상인데 이 점을 다시 눌러도 같은 지표로 또 의심 '
                   '→ <b>작은 기공</b>')
    else:
        out.append('3×3 확인: 이 점 둘레에서 정상 범위를 넘는 점이 나옴 (점수 1 이상) '
                   '→ <b>이상 영역</b>')
    for sym, x, y, _size in marks:
        name = _spot_name(x, y, extras)
        where = f'<b>{name}</b> ({x:.0f}, {y:.0f})' if name else f'({x:.0f}, {y:.0f})'
        out.append(f'가장 이상한 점 {where}에 기호 <b>{MARK_TEXT.get(sym, "?")}</b>')
    n = len(r.get('marks') or [])
    thin = _thick_offsets(r, lambda d: d < -THICK_LIMIT)
    if r['grade'] == REWORK:
        out.append('이상 영역이 1곳이고 2열 · 2줄 이내로 작음 → <b>재작업</b>')
    elif r['grade'] == FAIL:
        if n > 1:
            out.append(f'이 시트에 이상 영역이 {n}곳 (2곳 이상) → <b>불합격</b>')
        elif thin:
            out.append(f'다른 점이 {THICK_LIMIT:g} mm 넘게 얇아서 시트가 <b>불합격</b>')
        else:
            out.append('이상 영역이 3열 또는 3줄 이상으로 넓음 → <b>불합격</b>')
    return out


def _thick_offsets(r, keep):
    """두께 지도에서 중앙값 대비 차이가 keep(차이)인 점 {번호(0부터): 차이 mm}."""
    t = r.get('thickness_map') or []
    med = _median(t)
    if med is None:
        return {}
    return {i: v - med for i, v in enumerate(t) if math.isfinite(v) and keep(v - med)}


def point_reasons(rec, i, stiff=None):
    """
    27점 i(0부터)가 재작업 · 불합격 대상인 이유. 대상이 아니거나 판정 전이면 None.

    돌려주는 값: (제목, 색, [줄 HTML]). 누름 시트 색(flagged_points)과 같은 기준입니다.
    """
    r = rec['result'] if rec else None
    if not r or r['grade'] not in (REWORK, FAIL):
        return None
    extras = rec.get('extras') or []
    if i not in flagged_points(r, extras):
        return None
    lines = []
    if r['defect_type'] in (1, 2, 3):
        marks = [m for m in r.get('marks') or [] if _zone_of(m[1], m[2], extras) == i]
        lines += _void_reasons(r, marks, (rec.get('check9') or {}).get(i + 1), extras)
        if stiff is not None:
            lines.insert(0, f'강성 {stiff:+.0f}% (같은 그룹 중앙값 대비, − = 무름)')
    else:
        d = _thick_offsets(r, lambda x: True).get(i)
        if d is not None and d > THICK_LIMIT:
            lines.append(f'두께가 시트 중앙값보다 <b>{d:+.1f} mm</b> 두꺼움 '
                         f'(+{THICK_LIMIT:g} mm 초과) → 재작업 기준')
        elif d is not None:
            lines.append(f'두께가 시트 중앙값보다 <b>{d:+.1f} mm</b> 얇음 '
                         f'(−{THICK_LIMIT:g} mm 초과) → 불합격 기준')
        lines.append('두께 불량은 기록만 하고 기호는 그리지 않아요')
    if r['grade'] == FAIL and lines and '불합격' not in ''.join(lines):
        lines.append('시트에 더 나쁜 결함이 있어 등급은 <b>불합격</b> (가장 나쁜 것이 등급)')
    title = f'{GRADE_TEXT[r["grade"]]} 대상인 이유'
    return title, (RED if r['grade'] == FAIL else AMBER), lines


def extra_reasons(rec, extra):
    """3×3 확인 점에 기호가 그려지면 그 이유. 아니면 None."""
    r = rec['result'] if rec else None
    if not r or r['grade'] not in (REWORK, FAIL) or r['defect_type'] not in (1, 2, 3):
        return None
    marks = [m for m in r.get('marks') or []
             if math.hypot(m[1] - extra['x_mm'], m[2] - extra['y_mm']) <= SAME_MM]
    if not marks:
        return None
    status = (rec.get('check9') or {}).get(extra['zone'])
    lines = [f'{extra["zone"]}번 점 둘레 3×3 확인에서 <b>가장 이상한 점</b> (이상 영역의 중심)']
    lines += _void_reasons(r, marks, status, rec.get('extras') or [])[1:]
    title = f'{GRADE_TEXT[r["grade"]]} 대상인 이유'
    return title, (RED if r['grade'] == FAIL else AMBER), lines


def reason_html(reason):
    """(제목, 색, 줄) → 점 상세에 넣는 상자."""
    title, color, lines = reason
    body = ''.join(f'<li style="margin:2px 0">{line}</li>' for line in lines)
    return (f'<p style="font-size:16px;margin:12px 0 2px 0"><b style="color:{color}">'
            f'▍{title}</b></p><ul style="margin:0 0 0 -18px;font-size:15px;color:{TEXT}">'
            f'{body}</ul>')
