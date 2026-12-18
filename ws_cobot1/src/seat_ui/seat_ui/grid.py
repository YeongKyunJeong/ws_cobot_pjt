"""
고밀도 121점: 히트맵 값(강성 % · 두께)과 판정 글에서 읽는 기공. rclpy · Qt 없이 돕니다.

points = {(행, 열): 점 dict (MeasurePoint 필드)}. 판정(seat_inspection/dense.py, 12-18 16:20)은 점마다
접촉 뒤 5~14 mm 힘 곡선의 기울기가 같은 묶음(테두리 40 · 안쪽 81) 중앙 곡선보다 몇 % 무른지(곡선 %)를 보고,
붙은 두 점의 평균 18 % · 둘 다 10 % 이상인 짝을 기공으로 묶지만, 메시지에는 곡선 %가 없습니다. 그래서 화면의
강성 %는 받은 값(최대 힘 ÷ 누른 깊이)을 같은 묶음 중앙값과 비교한 값이고, 기공 칸 · 곡선 %는 판정 글(note)에서
읽습니다.
"""

import math
import re

from .constants import DENSE_GRID, DENSE_STEP_MM, is_edge, STIFFNESS, to_sheet

MIN_GROUP = 5           # 묶음마다 이만큼 재야 강성 %를 냄 (그 전에는 기준이 흔들림)


def median(values):
    v = sorted(x for x in values if math.isfinite(x))
    if not v:
        return math.nan
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0


def _good(m, key):
    return m['ok'] and math.isfinite(m[key])


def stiffness_pct(points):
    """
    (행, 열) → 강성 % (+ = 단단함, - = 무름).

    k = 최대 힘 ÷ 누른 깊이 (N/mm, 접촉 뒤 18 mm를 누르므로 그 깊이의 평균 강성).
    s = (k ÷ 같은 묶음 중앙값 - 1) × 100. 묶음 점이 MIN_GROUP 미만이면 그 묶음은 아직 뺍니다.
    """
    k = {cell: m['force_n'] / m['depth_mm'] for cell, m in points.items()
         if _good(m, 'force_n') and _good(m, 'depth_mm') and m['depth_mm'] > 1.0}
    out = {}
    for edge in (True, False):
        group = {c: v for c, v in k.items() if is_edge(c) == edge}
        med = median(group.values())
        if len(group) < MIN_GROUP or not med > 0:
            continue
        for c, v in group.items():
            out[c] = (v / med - 1.0) * 100.0
    return out


def thickness_rel(points):
    """(행, 열) → 두께 mm, 시트 중앙값 대비 (+ = 두꺼움). 판 높이(board_z_mm)가 없어도 쓸 수 있음."""
    z = {c: m['contact_z_mm'] for c, m in points.items() if _good(m, 'contact_z_mm')}
    med = median(z.values())
    return {c: v - med for c, v in z.items()} if z else {}


def heat_values(points, kind):
    """히트맵 값: 강성 % 또는 두께 mm (시트 중앙값 대비)."""
    return stiffness_pct(points) if kind == STIFFNESS else thickness_rel(points)


# dense.grade의 글: "작은 기공 (455, 10) 점 [50, 51, 62] z 3.1" (여러 개면 ', '로 이어짐)
# 12-18 16:20 판정 글: '작은 기공 (503, -2) 점 [52, 53] 곡선 18.9%' (곡선 기준만).
# 그 전: '... 곡선 25.3% 점수 4.5', 더 전: '... 점 [..] z 3.1' (이력에 남은 글도 읽음)
VOID_RE = re.compile(r'(큰|작은) 기공 \((-?[\d.]+), (-?[\d.]+)\) 점 \[([\d, ]*)\] '
                     r'(?:z (-?[\d.]+|nan)|곡선 (-?[\d.]+|nan)%(?: 점수 (-?[\d.]+|nan))?)'
                     r'(?: 걸친 줄 \d+)?')
# 12-18 17:05: 판정 글 맨 앞의 등급 기준 줄 ('재작업: 작은 기공 2곳 (...)') — 화면이 따로 보여 줌
GRADE_LINE_RE = re.compile(r'(?:재작업|불합격): [^(]*\([^)]*\)')
NO_VOID = '기공 없음 (고밀도 121점)'
# 12-18 16:20 판정 글 끝: 그 시트에서 가장 무른 짝 (둘 다 10 % 이상인 짝 중, 없으면 모든 짝 중). 기공이 아니어도 옴
TOP_RE = re.compile(r'최대 곡선 (-?[\d.]+)%/([\d.]+) 점 \[([\d, ]*)\] \(약한 점 (-?[\d.]+)%/([\d.]+)\)')


def parse_voids(result):
    """판정 글의 기공: [{'large', 'x', 'y' (로봇 mm), 'cells', 'numbers', 'z', 'curve'}]. 없으면 []."""
    out = []
    for big, x, y, nums, z_old, curve, z in VOID_RE.findall((result or {}).get('note') or ''):
        z = z or z_old or 'nan'
        idx = [int(n) for n in nums.replace(' ', '').split(',') if n]
        cells = {DENSE_GRID[n - 1][:2] for n in idx if 1 <= n <= len(DENSE_GRID)}
        out.append({'large': big == '큰', 'x': float(x), 'y': float(y), 'cells': cells,
                    'numbers': idx, 'z': float(z),
                    'curve': float(curve) if curve else float('nan')})
    return out


def parse_top(result):
    """
    판정 글의 가장 무른 짝 → {'mean', 'mean_line', 'numbers', 'weak', 'weak_line'} (%), 없으면 None.

    mean = 두 점 곡선 %의 평균, weak = 덜 무른 점의 곡선 %, *_line = 기공 기준 (18 · 10).
    """
    m = TOP_RE.search((result or {}).get('note') or '')
    if not m:
        return None
    mean, mean_line, nums, weak, weak_line = m.groups()
    return {'mean': float(mean), 'mean_line': float(mean_line), 'weak': float(weak),
            'weak_line': float(weak_line),
            'numbers': [int(n) for n in nums.replace(' ', '').split(',') if n]}


def void_strength(v):
    """기공의 세기 글: 가장 무른 짝의 평균 곡선 % (12-18 판정 글), 옛 글이면 z."""
    c = v.get('curve', math.nan)
    return f'곡선 {c:.1f} % (가장 무른 짝 평균)' if math.isfinite(c) else f"z {v['z']:.1f}"


def top_text(top):
    """가장 무른 짝 한 줄 (판정 결과 · 판정 방법 창)."""
    nums = ' · '.join(map(str, top['numbers']))
    return (f"가장 무른 짝 {nums}번 평균 {top['mean']:.1f} % (기공 {top['mean_line']:g} %), "
            f"약한 쪽 {top['weak']:.1f} % ({top['weak_line']:g} %)")


def void_cells(result):
    """
    판정에서 기공에 든 칸 {(행, 열)}.

    판정 글을 읽고, 글이 없거나 형식이 바뀌어 못 읽으면 기호(Mark) 둘레 (반지름 = 기호 크기의 반 + 반 칸).
    """
    voids = parse_voids(result)
    if voids:
        return set().union(*(v['cells'] for v in voids))
    cells = set()
    for _symbol, x, y, size in (result or {}).get('marks', []):
        sx, sy = to_sheet(x, y)
        cells |= {(r, c) for r, c, gx, gy in DENSE_GRID
                  if math.hypot(gx - sx, gy - sy) <= size / 2 + DENSE_STEP_MM / 2}
    return cells


def note_rest(note):
    """판정 글에서 기공 줄 · 등급 기준 줄 · 가장 무른 짝(화면이 따로 보여 줌)을 뺀 나머지 (수작업 이유 등). 없으면 ''."""
    rest = TOP_RE.sub('', GRADE_LINE_RE.sub('', VOID_RE.sub('', note or ''))).replace(NO_VOID, '')
    return ', '.join(p.strip() for p in rest.split(',') if p.strip())
