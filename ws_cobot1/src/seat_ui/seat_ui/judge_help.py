"""
판정 방법 창 (로봇 상태 옆 버튼): 처음 보는 사람도 등급이 어떻게 나오는지 알 수 있게.

내용은 검사 노드 seat_inspection/dense.py (scan_method:=dense)의 judge() · grade()를 따릅니다.
수치가 바뀌면 여기도 고칩니다. 화면이 받는 메시지에는 점마다의 z가 없어서, 기공 칸과 z는 판정 글
(InspectionResult.note)에서 읽습니다 (grid.parse_voids).

- method_html(): 고정 설명 (누르기 → 깊은 강성 → 묶음 비교 → 기공 묶기 → 등급 · 기호).
- sheet_html(rec): 지금 보는 시트가 왜 그 등급인지 (측정 점 수, 기공, 등급, 기호).
- point_reasons(rec, cell): 점 상세에서 고른 칸이 기공에 든 이유 (누름 시트의 주황 · 빨강 칸).
"""

from .constants import (
    AMBER, BLUE, DEFECT_TEXT, DENSE_GRID, DENSE_ORDER, FAIL, GRADE_COLOR, GRADE_TEXT, LINE, MANUAL,
    MARK_TEXT, MUTED, PASS, RED, REWORK, TEXT,
)
from .grid import note_rest, parse_voids

N = len(DENSE_GRID)
MIN_VALID = int(0.8 * N) + 1        # dense.grade: 유효 점이 121의 80 % 미만이면 수작업 → 97점
Z_NEAR, Z_CORE = 2.0, 2.8           # dense.py: Z_NEAR (기공 후보), Z_CORE · Z_ALONE (기공 중심)

STEPS = [('①', '121점 누르기', '11 × 11, 24 mm 간격'), ('②', '깊은 강성', '6~15 mm 구간'),
         ('③', '묶음 비교', '테두리 · 안쪽 z'), ('④', '기공 묶기', '붙은 무른 점'),
         ('⑤', '등급 · 기호', '합격 · 재작업 · 불합격')]

GRADES = [
    (PASS, '기공 없음', '없음'),
    (REWORK, '작은 기공 1곳', f'{MARK_TEXT[1]} (기공 가운데)'),
    (FAIL, '큰 기공이 있음, 또는 기공 2곳 이상', f'{MARK_TEXT[0]} (기공마다)'),
    (MANUAL, f'유효 점이 {MIN_VALID}점 미만 (121점의 80 %), 또는 측정을 끝내지 못함', '없음 (알람)'),
]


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
        _p('로봇이 RG2 손가락으로 시트 전체를 촘촘히 눌러 보고, <b>같은 시트 안의 다른 곳보다 '
           '유난히 무르게 들어가는 곳</b>(속 기공)을 찾아요. 기준은 늘 <b>같은 시트 · 같은 묶음의 '
           '중앙값</b>이라 시트마다 딱딱함이 달라도 그 시트 안에서 비교해요.'),
        flow_html(),
        _h('① 121점 누르기'),
        _p('시트 위 11 × 11 = 121점을 24 mm 간격으로, 지그재그 순서로 눌러요 (화면의 점 번호 = 누른 '
           '순서). 점마다 1.5 N에 닿은 뒤 <b>18 mm를 한 번에</b> 눌러 힘-깊이 기록을 얻어요.'),
        _h('② 깊은 강성'),
        _p('점마다 닿기 직전 공중에서 힘을 0으로 다시 맞춘 뒤, 깊게 눌렀을 때 힘이 얼마나 더 '
           '오르는지 봐요.'),
        _table(('값', '무엇'), [
            ('k1', '6 mm → 14 mm 사이에 오른 힘 (N)'),
            ('k2', '11 mm → 15 mm 사이에 오른 힘 (N)')], (90, 600)),
        _note('속이 비면 깊게 눌러도 힘이 덜 올라 k1 · k2가 작아요. 공중 구간이 1 mm보다 짧아 0점을 '
              '못 맞춘 점은 빼요 (유효 점에서 빠짐).'),
        _h('③ 묶음 비교 (z)'),
        _p('121점을 <b>테두리 40점</b>(바깥 한 줄)과 <b>안쪽 81점</b> 두 묶음으로 나눠요. 테두리는 '
           '원래 무르기 때문이에요. 묶음마다 k1 · k2의 손실 (1 − 값 ÷ 묶음 중앙값)을 퍼짐(중앙 '
           '절대 편차)으로 나눠 점수를 내고, 둘의 평균을 다시 같은 방법으로 나눈 것이 <b>z</b>예요.'),
        _note('z가 클수록 그 묶음의 다른 점보다 무름 (+ = 무름). 화면의 강성 % · 히트맵은 받은 값(최대 '
              '힘 ÷ 누른 깊이)으로 따로 계산한 것이라 z와 조금 다를 수 있어요.'),
        _h('④ 기공 묶기'),
        _p(f'z가 <b>{Z_NEAR:g} 이상</b>인 점끼리 붙어 있으면(대각선 포함) 한 묶음으로 봐요. 묶음에서 '
           f'<b>가장 큰 z가 {Z_CORE:g} 이상</b>이면 기공이에요. 시트 모서리 한 점만 튀는 것은 기공으로 '
           '보지 않아요.'),
        _table(('기공 크기', '언제'), [
            ('<b>큰 기공</b>', f'3점 이상, 또는 z {Z_CORE:g} 이상인 점이 2개 이상'),
            ('<b>작은 기공</b>', '그 밖의 기공')], (110, 580)),
        _h('⑤ 등급 · 기호'),
        _table(('등급', '언제', '기호'), grade_rows, (80, 440, 170)),
        _note('기호는 펜으로 30 mm 크기, 기공에 든 점들의 z 가중 가운데에 그려요. 지금은 무른 쪽만 잡고 '
              '단단한 곳 · 두께는 등급에 쓰지 않아요. 작은 기공(z 1 안팎)은 아직 못 잡을 수 있어요.'),
    ])


def _voids_text(voids):
    return ' · '.join(f"<b>{'큰' if v['large'] else '작은'} 기공</b> ({v['x']:.0f}, {v['y']:.0f}) "
                      f"{len(v['numbers'])}점, 최고 z {v['z']:.1f}" for v in voids)


def sheet_html(rec):
    """지금 보는 시트: 측정 점 → 기공 → 등급 · 기호. 기록이 없으면 안내 한 줄."""
    if not rec or not (rec['points'] or rec['result']):
        return _note('측정이 시작되면 이 시트가 왜 그 등급인지 여기에 나와요.')
    out = []
    points = rec['points']
    good = sum(1 for m in points.values() if m['ok'])
    fail = len(points) - good
    out.append(_p(f'121점 중 <b>{len(points)}점</b> 측정'
                  + (f' · <span style="color:{RED}">실패 {fail}점</span>' if fail else '')))
    r = rec['result']
    if not r:
        out.append(_note('판정은 121점을 다 누르고 홈으로 돌아가면 와요.'))
        return ''.join(out)
    voids = parse_voids(r)
    if voids:
        out.append(_p('기공: ' + _voids_text(voids)))
    elif r['grade'] == PASS:
        out.append(_p('기공: 없음'))
    g = r['grade']
    line = f'등급: <b style="color:{GRADE_COLOR[g]}">{GRADE_TEXT[g]}</b>'
    if r['defect_type']:
        line += f" · {DEFECT_TEXT.get(r['defect_type'], '')}"
    out.append(_p(line))
    marks = r.get('marks') or []
    names = [f'{MARK_TEXT.get(m[0], "?")} ({m[1]:.0f}, {m[2]:.0f})' for m in marks]
    out.append(_p('기호: ' + (', '.join(names) if names else '없음')))
    rest = note_rest(r.get('note') or '')
    if rest:
        out.append(_note(rest))
    return ''.join(out)


def point_reasons(rec, cell):
    """
    고른 칸이 기공에 든 이유. 기공 칸이 아니거나 판정 전이면 None.

    돌려주는 값: (제목, 색, [줄 HTML]). 누름 시트 색(grid.void_cells)과 같은 기공입니다.
    """
    r = rec['result'] if rec else None
    if not r or r['grade'] not in (REWORK, FAIL):
        return None
    voids = parse_voids(r)
    here = next((v for v in voids if cell in v['cells']), None)
    if here is None:
        return None
    n = DENSE_ORDER[cell] + 1
    size = '큰' if here['large'] else '작은'
    lines = [f'{n}번 점은 z {Z_NEAR:g} 이상으로 무른 점이 붙은 묶음에 들어요 '
             f"(점 {', '.join(map(str, here['numbers']))})",
             f"묶음의 최고 z {here['z']:.1f} → <b>{size} 기공</b>"
             + (f' (3점 이상 또는 z {Z_CORE:g} 이상 2개)' if here['large'] else ''),
             f"기호 자리 ({here['x']:.0f}, {here['y']:.0f}) mm"]
    if r['grade'] == FAIL:
        lines.append('큰 기공이 있어서 → <b>불합격</b>' if any(v['large'] for v in voids) else
                     f'기공이 {len(voids)}곳 (2곳 이상) → <b>불합격</b>')
    else:
        lines.append('작은 기공 1곳 → <b>재작업</b>')
    return f'{GRADE_TEXT[r["grade"]]} 대상인 이유', (RED if r['grade'] == FAIL else AMBER), lines


def reason_html(reason):
    """(제목, 색, 줄) → 점 상세에 넣는 상자."""
    title, color, lines = reason
    body = ''.join(f'<li style="margin:2px 0">{line}</li>' for line in lines)
    return (f'<p style="font-size:16px;margin:12px 0 2px 0"><b style="color:{color}">'
            f'▍{title}</b></p><ul style="margin:0 0 0 -18px;font-size:15px;color:{TEXT}">'
            f'{body}</ul>')
