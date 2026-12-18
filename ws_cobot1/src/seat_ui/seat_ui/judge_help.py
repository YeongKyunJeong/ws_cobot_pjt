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
# dense.py (12-18): CURVE_ONLY_PCT 짝 평균 · SINGLE_PCT + SINGLE_Z 한 점 · 3점 이상 = 큰 기공
PAIR_PCT, SINGLE_PCT, SINGLE_Z = 20.0, 22.0, 3.5

STEPS = [('①', '121점 누르기', '11 × 11, 24 mm 간격'), ('②', '무른 정도 %', '5~14 mm 곡선'),
         ('③', '기공 찾기', f'짝 {PAIR_PCT:g} % · 한 점 {SINGLE_PCT:g} %'),
         ('④', '기공 크기', '3점 이상 = 큰'), ('⑤', '등급 · 기호', '합격 · 재작업 · 불합격')]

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
        _h('② 무른 정도 % (곡선)'),
        _p('점마다 닿기 직전 공중에서 힘을 0으로 다시 맞춘 뒤, 닿은 뒤 <b>5~14 mm</b> 구간에서 깊이 '
           '3 mm마다 힘이 오르는 기울기를 봐요. 그 기울기가 <b>같은 묶음의 중간값 곡선</b>보다 '
           '몇 % 낮은지가 <b>무른 정도 %</b>예요 (+ = 무름).'),
        _note('묶음은 <b>테두리 40점</b>(바깥 한 줄)과 <b>안쪽 81점</b>이에요. 테두리는 원래 무르기 '
              '때문이에요. 점 상세 ① 그래프가 이 비교(파랑 = 이 점, 회색 = 기준)예요. <b>깊은 곳 확인</b>은 '
              '한 점 규칙에만 써요: 6 → 14 mm 누르는 동안 힘이 오른 양을 보통 점(같은 묶음 중앙값)과 '
              '비교해서, 그 차이가 보통 점들끼리의 차이(±몇 %)의 몇 배인지 봐요 (판정은 11 → 15 mm '
              '구간도 함께 봄). 점 상세 ① 그래프의 6 · 14 mm 동그라미와 ② 아래 막대가 이거예요. '
              '공중 구간이 1 mm보다 짧아 0점을 못 맞춘 점은 빼요 (유효 점에서 빠짐).'),
        _h('③ 기공 찾기'),
        _table(('규칙', '언제 기공'), [
            ('<b>짝</b>', f'붙은 두 점(대각선 포함)의 무른 정도 평균이 <b>{PAIR_PCT:g} % 이상</b>'),
            ('<b>한 점</b>', f'한 점이 <b>{SINGLE_PCT:g} % 이상</b>이면서 깊은 곳 차이가 '
                           f'보통 차이의 <b>{SINGLE_Z:g}배 이상</b> (네 모서리 제외)')], (90, 600)),
        _note('30 mm 기공은 보통 24 mm 간격의 두 점에 걸쳐서 짝으로 잡혀요. 기공 가운데가 격자점에 '
              '딱 오면 그 점만 물러지므로 한 점 규칙으로 잡아요. 기준선은 정상 시트의 최대(약 18 %)와 '
              '실제 30 mm 기공(21~46 %) 사이에서 정했어요. 점 상세 ② 그래프가 이 판정이에요.'),
        _h('④ 기공 크기'),
        _p('기공으로 걸린 짝 · 점이 붙어 있으면 한 기공으로 묶어요.'),
        _table(('기공 크기', '언제'), [
            ('<b>큰 기공</b>', '묶인 점이 3점 이상'),
            ('<b>작은 기공</b>', '그 밖의 기공 (1~2점)')], (110, 580)),
        _h('⑤ 등급 · 기호'),
        _table(('등급', '언제', '기호'), grade_rows, (80, 440, 170)),
        _note('기호는 펜으로 30 mm 크기, 기공 가운데에 그려요. 지금은 무른 쪽만 잡고 단단한 곳 · '
              '두께는 등급에 쓰지 않아요. 30 mm보다 작은 기공은 못 잡을 수 있어요.'),
    ])


def _voids_text(voids):
    return ' · '.join(f"<b>{'큰' if v['large'] else '작은'} 기공</b> ({v['x']:.0f}, {v['y']:.0f}) "
                      f"{len(v['numbers'])}점, {_strength(v)}" for v in voids)


def _strength(v):
    """기공의 세기: 무른 정도 % (12-18 판정 글), 없으면 옛 글의 z."""
    c = v.get('curve', float('nan'))
    return f"최대 무른 정도 {c:.0f} % · 깊은 곳 {v['z']:.1f}배" if c == c else f"최고 z {v['z']:.1f}"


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
    nums = here['numbers']
    how = (f'한 점만 {SINGLE_PCT:g} % 이상 무름' if len(nums) == 1 else
           f'붙은 점과 평균 {PAIR_PCT:g} % 이상 무름')
    lines = [f"{n}번 점은 기공에 들어요: {how} (점 {', '.join(map(str, nums))})",
             f'{_strength(here)} → <b>{size} 기공</b>' + (' (3점 이상)' if here['large'] else ''),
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
