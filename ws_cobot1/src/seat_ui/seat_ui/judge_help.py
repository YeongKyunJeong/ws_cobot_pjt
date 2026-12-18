"""
판정 방법 창 (로봇 상태 옆 버튼): 처음 보는 사람도 등급이 어떻게 나오는지 알 수 있게.

내용은 검사 노드 seat_inspection/dense.py (scan_method:=dense)의 judge() · grade()를 따릅니다.
수치가 바뀌면 여기도 고칩니다. 기공 칸과 무른 정도는 판정 글(InspectionResult.note)에서
읽습니다 (grid.parse_voids).

- method_html(): 고정 설명 (누르기 → 곡선 무른 정도 → 짝 → 기공 묶기 → 등급 · 기호).
  method_parts()는 같은 글을 (머리, 왼쪽 ① ② ③, 오른쪽 ④ ⑤)로 나눠 창에 두 단으로 놓게 (스크롤 없이).
- sheet_html(rec): 지금 보는 시트가 왜 그 등급인지 (측정 점 수, 기공, 등급, 기호).
- point_reasons(rec, cell): 점 상세에서 고른 칸이 기공에 든 이유 (누름 시트의 주황 · 빨강 칸).
"""

from .constants import (
    AMBER, BLUE, DEFECT_TEXT, DENSE_GRID, DENSE_ORDER, FAIL, GRADE_COLOR, GRADE_TEXT, LINE, MANUAL,
    MARK_TEXT, MUTED, PASS, RED, RESEAT_AFTER_POINTS, REWORK, TEXT,
)
from .grid import note_rest, parse_top, parse_voids, top_text

N = len(DENSE_GRID)
MIN_VALID = int(0.8 * N) + 1        # dense.grade: 유효 점이 121의 80 % 미만이면 수작업 → 97점
# dense.py (12-18 16:20, 곡선 기준만): PAIR_PCT 짝 평균 · PAIR_MIN_PCT 짝의 약한 쪽
PAIR_PCT, PAIR_MIN_PCT = 18.0, 10.0
# dense.LARGE_POINTS / LARGE_SPAN (12-18 17:35): 5점 이상, 또는 4줄 · 열 이상에 걸치면 큰 기공
LARGE_POINTS, LARGE_SPAN = 5, 4

STEPS = [('①', '121점 누르기', '11 × 11, 24 mm 간격'), ('②', '무른 정도 %', '5~14 mm 곡선'),
         ('③', '기공 찾기', f'짝 평균 {PAIR_PCT:g} % · 둘 다 {PAIR_MIN_PCT:g} %'),
         ('④', '기공 크기', f'{LARGE_POINTS}점 · {LARGE_SPAN}줄 이상 = 큰'),
         ('⑤', '등급 · 기호', '합격 · 재작업 · 불합격')]

GRADES = [
    (PASS, '기공 없음', '없음'),
    (REWORK, f'작은 기공만 있음 (몇 곳이든, 모두 {LARGE_POINTS - 1}점 이하)',
     f'{MARK_TEXT[1]} (기공마다)'),
    (FAIL, f'큰 기공이 하나라도 있음 ({LARGE_POINTS}점 이상, 또는 {LARGE_SPAN}줄 · 열 이상에 걸침)',
     f'큰 기공 {MARK_TEXT[0]} · 작은 기공 {MARK_TEXT[1]}'),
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
    return ''.join(method_parts())


def method_parts():
    """고정 설명을 (머리: 소개 · 순서 띠, 왼쪽: ① ② ③, 오른쪽: ④ ⑤) HTML 셋으로."""
    grade_rows = [(f'<b style="color:{GRADE_COLOR[g]}">{GRADE_TEXT[g]}</b>', when, mark)
                  for g, when, mark in GRADES]
    head = ''.join([
        _p('로봇이 RG2 손가락으로 시트 전체를 촘촘히 눌러 보고, <b>같은 시트 안의 다른 곳보다 '
           '유난히 무르게 들어가는 곳</b>(속 기공)을 찾아요. 기준은 늘 <b>같은 시트 · 같은 묶음의 '
           '중앙값</b>이라 시트마다 딱딱함이 달라도 그 시트 안에서 비교해요.'),
        flow_html(),
    ])
    left = ''.join([
        _h('① 121점 누르기'),
        _p('시트 위 11 × 11 = 121점을 24 mm 간격으로, 지그재그 순서로 눌러요 (화면의 점 번호 = 누른 '
           '순서). 점마다 1.5 N에 닿은 뒤 <b>18 mm를 한 번에</b> 눌러 힘-깊이 기록을 얻어요.'),
        _note('누르는 동안 스폰지가 조금씩 −x로 밀려서, '
              f"<b>{' · '.join(map(str, RESEAT_AFTER_POINTS))}번 점</b>(그 줄의 −x 끝)을 누른 뒤에는 "
              '투입 정렬처럼 시트를 <b>+x, 이어서 +y로 다시 밀어 맞추고</b> 이어서 눌러요.'),
        _h('② 무른 정도 % (곡선)'),
        _p('점마다 닿기 직전 공중에서 힘을 0으로 다시 맞춘 뒤, 닿은 뒤 <b>5~14 mm</b> 구간에서 깊이 '
           '3 mm마다 힘이 오르는 기울기를 봐요. 그 기울기가 <b>같은 묶음의 중간값 곡선</b>보다 '
           '몇 % 낮은지가 <b>무른 정도 %</b>예요 (+ = 무름).'),
        _note('묶음은 <b>테두리 40점</b>(바깥 한 줄)과 <b>안쪽 81점</b>이에요. 테두리는 원래 무르기 '
              '때문이에요. 점 상세 ① 그래프가 이 비교(파랑 = 이 점, 회색 = 기준)예요. 판정은 이 '
              '곡선 하나만 써요 (점수 없음). 공중 구간이 1 mm보다 짧아 0점을 못 맞춘 점은 빼요 '
              '(유효 점에서 빠짐).'),
        _h('③ 기공 찾기'),
        _table(('규칙', '언제 기공'), [
            ('<b>짝</b>', f'붙은 두 점(대각선 포함)의 무른 정도 <b>평균이 {PAIR_PCT:g} % 이상</b>'),
            ('<b>둘 다</b>', f'그 짝의 <b>약한 쪽도 {PAIR_MIN_PCT:g} % 이상</b> (한 점만 무르고 '
                           '옆은 멀쩡하면 기공이 아니라 모서리 밀림 같은 것)')], (70, 560)),
        _note('30 mm 기공은 24 mm 간격의 두 점에 늘 걸쳐서, 두 점이 함께 물러져요. 기준선은 12-18 셀 '
              f'스캔 11장에서 정했어요: 정상 시트의 가장 무른 짝(둘 다 {PAIR_MIN_PCT:g} % 이상)이 많아야 '
              '14.3 %, 시험 시트의 실제 기공 18.9~43 %. 네 모서리도 같은 규칙이에요. 판정 글 끝의 '
              f'"최대 곡선 n %/{PAIR_PCT:g}"가 그 시트에서 가장 무른 짝이라, 아깝게 안 걸린 곳도 보여요. '
              '점 상세 ② 그래프가 이 판정이에요.'),
    ])
    right = ''.join([
        _h('④ 기공 크기'),
        _p('기공으로 걸린 짝 · 점이 붙어 있으면 한 기공으로 묶어요.'),
        _table(('기공 크기', '언제'), [
            ('<b>큰 기공</b>', f'묶인 점이 <b>{LARGE_POINTS}점 이상</b>, 또는 <b>{LARGE_SPAN}줄 · '
             f'{LARGE_SPAN}열 이상</b>에 걸침 (72 mm 이상, 지름 55 mm쯤 넘는 기공)'),
            ('<b>작은 기공</b>', f'{LARGE_POINTS - 1}점 이하이고 3줄 · 3열 안 (30 mm 기공은 L자 · '
             'T자로 3~4점에 걸릴 수 있어요)')],
               (110, 580)),
        _h('⑤ 등급 · 기호'),
        _table(('등급', '언제', '기호'), grade_rows, (70, 400, 160)),
        _note('기호는 펜으로 30 mm 크기, 기공 가운데(무른 만큼 무게를 둔 자리)에 그려요. 지금은 무른 '
              '쪽만 잡고 단단한 곳 · 두께는 등급에 쓰지 않아요. 30 mm보다 작은 기공은 못 잡을 수 있어요.'),
    ])
    return head, left, right


def span(v):
    """기공 점들이 걸친 줄 · 열 수 중 큰 쪽."""
    cells = v['cells']
    if not cells:
        return 0
    rows, cols = [c[0] for c in cells], [c[1] for c in cells]
    return max(max(rows) - min(rows), max(cols) - min(cols)) + 1


def _voids_text(voids):
    return ' · '.join(f"<b>{'큰' if v['large'] else '작은'} 기공</b> ({v['x']:.0f}, {v['y']:.0f}) "
                      f"{len(v['numbers'])}점 · {span(v)}줄에 걸침, {_strength(v)}" for v in voids)


def grade_why(grade, voids):
    """등급이 나온 기준 한 줄 (판정 결과 · 점 상세에서 씀)."""
    large = [v for v in voids if v['large']]
    if grade == FAIL and large:
        return (f'큰 기공 {len(large)}곳 ({LARGE_POINTS}점 이상 또는 {LARGE_SPAN}줄 · 열 이상) → '
                f'<b>불합격</b> '
                f'(기준: 큰 기공이 하나라도 있으면 불합격)')
    if grade == FAIL:
        return f'기공 {len(voids)}곳 → <b>불합격</b> (예전 기준: 기공 2곳 이상)'
    if grade == REWORK:
        return (f'작은 기공 {len(voids)}곳, 모두 {LARGE_POINTS - 1}점 이하 → <b>재작업</b> '
                f'(기준: 큰 기공 없이 작은 기공만 있으면 재작업)')
    if grade == PASS:
        return '기공 없음 → <b>합격</b>'
    return ''


def _strength(v):
    """기공의 세기: 가장 무른 짝의 평균 % (12-18 판정 글), 없으면 옛 글의 z."""
    c = v.get('curve', float('nan'))
    return f'가장 무른 짝 평균 {c:.0f} %' if c == c else f"최고 z {v['z']:.1f}"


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
    voids, top = parse_voids(r), parse_top(r)
    if voids:
        out.append(_p('기공: ' + _voids_text(voids)))
    elif r['grade'] == PASS:
        out.append(_p('기공: 없음'))
    if top:
        out.append(_note(top_text(top)))
    g = r['grade']
    line = f'등급: <b style="color:{GRADE_COLOR[g]}">{GRADE_TEXT[g]}</b>'
    if r['defect_type']:
        line += f" · {DEFECT_TEXT.get(r['defect_type'], '')}"
    out.append(_p(line))
    why = grade_why(g, voids)
    if why:
        out.append(_p('왜: ' + why))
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
    how = ('한 점만 무름 (옛 판정)' if len(nums) == 1 else
           f'붙은 점과 평균 {PAIR_PCT:g} % 이상, 둘 다 {PAIR_MIN_PCT:g} % 이상 무름')
    lines = [f"{n}번 점은 기공에 들어요: {how} (점 {', '.join(map(str, nums))})",
             f'{_strength(here)}, {span(here)}줄에 걸침 → <b>{size} 기공</b>'
             + (f' ({LARGE_POINTS}점 이상 또는 {LARGE_SPAN}줄 · 열 이상)' if here['large']
                else f' ({LARGE_POINTS - 1}점 이하)'),
             f"기호 자리 ({here['x']:.0f}, {here['y']:.0f}) mm",
             grade_why(r['grade'], voids)]
    return f'{GRADE_TEXT[r["grade"]]} 대상인 이유', (RED if r['grade'] == FAIL else AMBER), lines


def reason_html(reason):
    """(제목, 색, 줄) → 점 상세에 넣는 상자."""
    title, color, lines = reason
    body = ''.join(f'<li style="margin:2px 0">{line}</li>' for line in lines)
    return (f'<p style="font-size:16px;margin:12px 0 2px 0"><b style="color:{color}">'
            f'▍{title}</b></p><ul style="margin:0 0 0 -18px;font-size:15px;color:{TEXT}">'
            f'{body}</ul>')
