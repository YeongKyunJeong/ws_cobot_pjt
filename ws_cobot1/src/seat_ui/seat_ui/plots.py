"""
측정 그래프 2개: 힘-깊이 곡선과 실시간 강성 (Qt로 직접 그림, 초당 수십 번 다시 그려도 가벼움).

둘 다 한 점(지금 누르는 점, 없으면 고른 점 · 마지막 점)을 굵게, 같은 그룹(가장자리 · 안쪽)의
다른 점을 회색으로 겹쳐 그립니다. 데이터는 /inspection/live(누르는 동안의 힘 · 누른 깊이)에서
옵니다. 한 점의 샘플은 (t 단조 시각 s, 누른 깊이 mm, 힘 N, 순간 강성 N/mm 또는 None) 튜플 목록.

- 순간 강성 = 최근 SLOPE_SPAN_MM 사이의 ΔF / Δd. 접촉(CONTACT_N) 전에는 0.
- K7-22 = 7 N → 22 N 사이 할선 기울기. 검사 알고리즘(bands.py)의 late_k와 같은 구간입니다.
  화면 값은 25 Hz 샘플로 구한 근사라 검사 노드의 값(10 ms 샘플, 보정 포함)과 조금 다릅니다.
- 판정 구간(7~22 N): 들어가기 전 = 옅은 파랑, 지나는 중 = 주황, 22 N을 넘어 K7-22가 나오면
  초록 (7 N · 22 N 지점과 할선). 22 N에 못 닿고 끝나면 회색 "못 채움".
"""

import math

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import QSizePolicy, QWidget

from .constants import AMBER, BLUE, GREEN, LINE, MUTED, PANEL, RED, TEXT
from .drawing import font_px

CONTACT_N = 3.0                 # 이 힘부터 닿은 것으로 봄 (알고리즘의 3 N 기준)
BAND_N = (7.0, 22.0)            # late_k 구간 (판정 구간)
SLOPE_SPAN_MM = 0.8             # 순간 강성을 구하는 깊이 폭
FORCE_MAX_N = 30.0              # 곡선 그래프 힘 축 끝
REF_COLOR = '#94A3B8'
GRID = '#E5EAF2'

# 판정 구간 상태 → (띠 색, 띠 진하기)
BEFORE, INSIDE, DONE, SHORT = 'before', 'inside', 'done', 'short'
BAND_STYLE = {BEFORE: (BLUE, 22), INSIDE: (AMBER, 60), DONE: (GREEN, 40), SHORT: (REF_COLOR, 40)}


# ================================================================ 계산
def slope_at(samples, d, f):
    """새 샘플 (d, f)의 순간 강성 N/mm. 접촉 전 0, 아직 폭이 모자라면 None."""
    if f < CONTACT_N:
        return 0.0
    for _t, d0, f0, _k in reversed(samples):
        if d - d0 >= SLOPE_SPAN_MM:
            return max(0.0, (f - f0) / (d - d0))
    return None


def add_sample(samples, t, d, f):
    """샘플을 붙이고 순간 강성을 돌려줍니다."""
    k = slope_at(samples, d, f)
    samples.append((t, d, f, k))
    return k


def _at_force(samples, force, field=1):
    """힘이 처음 force를 넘는 순간의 값 (field 1 = 깊이, 0 = 시각, 선형 보간). 못 넘으면 None."""
    prev = None
    peak = -math.inf
    for s in samples:
        f = max(s[2], peak)                 # 되돌아온 힘은 무시 (누적 최대)
        peak = f
        if f >= force:
            if prev is None or f == prev[1]:
                return s[field]
            v0, f0 = prev
            return v0 + (force - f0) / (f - f0) * (s[field] - v0)
        prev = (s[field], f)
    return None


def k7_22(samples):
    """7 → 22 N 할선 기울기 N/mm (late_k 근사). 22 N에 못 닿으면 None."""
    a, b = _at_force(samples, BAND_N[0]), _at_force(samples, BAND_N[1])
    if a is None or b is None or b - a <= 1e-6:
        return None
    return (BAND_N[1] - BAND_N[0]) / (b - a)


def median_k(curves):
    values = sorted(v for v in (k7_22(c['samples']) for c in curves) if v is not None)
    if not values:
        return None
    n = len(values)
    return values[n // 2] if n % 2 else (values[n // 2 - 1] + values[n // 2]) / 2


def band_state(samples, live):
    """판정 구간 상태: 전 · 지나는 중 · 통과 (K7-22 나옴) · 못 채움 (끝났는데 22 N 못 닿음)."""
    peak = max((s[2] for s in samples), default=0.0)
    if peak >= BAND_N[1]:
        return DONE
    if not live:
        return SHORT if samples else BEFORE
    return INSIDE if peak >= BAND_N[0] else BEFORE


def contact_time(samples):
    """처음 CONTACT_N에 닿은 시각 (강성 그래프의 0초). 못 닿았으면 None."""
    return _at_force(samples, CONTACT_N, field=0)


def badge_text(state, samples):
    """판정 구간 상태 글 (그래프 왼쪽 위 배지)."""
    if state == DONE:
        k = k7_22(samples)
        return '판정 구간 통과 ✓' + (f'  K7-22 {k:.2f} N/mm' if k is not None else '')
    if state == INSIDE:
        f = max((s[2] for s in samples), default=0.0)
        return f'판정 구간 측정 중  {f:.0f} / {BAND_N[1]:.0f} N'
    if state == SHORT:
        return f'판정 구간 못 채움 ({BAND_N[1]:.0f} N 못 닿음)'
    return f'판정 구간 전 ({BAND_N[0]:.0f} N부터)'


# ================================================================ 공용 그리기
def _nice_max(v, step):
    return max(step, math.ceil(v / step) * step)


def _frame(rect):
    """그래프 안쪽 영역 (제목 줄 · y축 단위 줄 · 축 글자 자리를 뺀)."""
    left, top, bottom = 44, 44, 26
    return QRectF(rect.left() + left, rect.top() + top,
                  rect.width() - left - 8, rect.height() - bottom - top)


def _ticks(vmax, step):
    n = int(round(vmax / step))
    return [i * step for i in range(n + 1)]


def _axes(p, area, xmax, ymax, xstep, ystep, xlabel, ylabel):
    p.setFont(font_px(12))
    p.setPen(QPen(QColor(GRID), 1))
    for x in _ticks(xmax, xstep):
        px = area.left() + x / xmax * area.width()
        p.drawLine(QPointF(px, area.top()), QPointF(px, area.bottom()))
    for y in _ticks(ymax, ystep):
        py = area.bottom() - y / ymax * area.height()
        p.drawLine(QPointF(area.left(), py), QPointF(area.right(), py))
    p.setPen(QColor(MUTED))
    for x in _ticks(xmax, xstep):
        px = area.left() + x / xmax * area.width()
        p.drawText(QRectF(px - 20, area.bottom() + 2, 40, 14), Qt.AlignCenter, f'{x:g}')
    for y in _ticks(ymax, ystep):
        py = area.bottom() - y / ymax * area.height()
        p.drawText(QRectF(area.left() - 40, py - 7, 36, 14), Qt.AlignRight | Qt.AlignVCenter,
                   f'{y:g}')
    p.drawText(QRectF(area.left(), area.bottom() - 17, area.width() - 6, 14),
               Qt.AlignRight, xlabel)              # 축 안쪽 오른쪽 아래 (눈금 숫자와 안 겹침)
    p.drawText(QRectF(area.left() - 40, area.top() - 18, 160, 14), Qt.AlignLeft, ylabel)
    p.setPen(QPen(QColor(LINE), 1))
    p.setBrush(Qt.NoBrush)
    p.drawRect(area)


def _title(p, rect, title, sub):
    p.setFont(font_px(14, True))
    p.setPen(QColor(TEXT))
    p.drawText(QRectF(rect.left() + 4, rect.top() + 2, rect.width() - 8, 18),
               Qt.AlignLeft | Qt.AlignVCenter, title)
    if sub:
        p.setFont(font_px(13))
        p.setPen(QColor(MUTED))
        p.drawText(QRectF(rect.left() + 4, rect.top() + 2, rect.width() - 8, 18),
                   Qt.AlignRight | Qt.AlignVCenter, sub)


def _band_fill(state):
    color, alpha = BAND_STYLE[state]
    c = QColor(color)
    c.setAlpha(alpha)
    return c


def _badge(p, area, state, samples):
    """그래프 안 왼쪽 위에 판정 구간 상태 배지."""
    text = badge_text(state, samples)
    p.setFont(font_px(13, True))
    w = p.fontMetrics().horizontalAdvance(text) + 18
    r = QRectF(area.left() + 6, area.top() + 6, w, 22)
    color = QColor(BAND_STYLE[state][0])
    fill = QColor(color)
    fill.setAlpha(36)
    p.setPen(QPen(color, 1.4))
    p.setBrush(fill)
    p.drawRoundedRect(r, 11, 11)
    p.setPen(QColor(TEXT) if state == BEFORE else color.darker(130))
    p.drawText(r, Qt.AlignCenter, text)


def _dot(p, pt, color, r=5.0):
    p.setPen(QPen(QColor('#FFFFFF'), 2))
    p.setBrush(QColor(color))
    p.drawEllipse(pt, r, r)


def _ref_pen():
    c = QColor(REF_COLOR)
    c.setAlpha(120)
    return QPen(c, 1.2)


def _band_pen(state):
    return QPen(QColor(BAND_STYLE[state][0]), 4.6, Qt.SolidLine, Qt.RoundCap)


# ================================================================ 힘-깊이 곡선
def paint_curve(p, rect, cur, refs, title, live=False, color=BLUE):
    """
    힘-깊이 곡선. cur = 이 점의 샘플, refs = 같은 그룹 다른 점들의 샘플 목록 (회색).

    7~22 N 판정 구간 띠는 상태에 따라 색이 바뀌고, 이 점의 곡선 중 구간 안 부분을 굵게
    칠합니다. 22 N을 넘으면 7 N · 22 N 지점과 그 사이 할선(= K7-22)을 그립니다.
    """
    p.setRenderHint(QPainter.Antialiasing)
    depths = [s[1] for c in refs + [cur] for s in c]
    xmax = _nice_max(max(depths + [20.0]) * 1.05, 5.0)
    area = _frame(rect)
    state = band_state(cur, live)
    band = QRectF(area.left(), area.bottom() - BAND_N[1] / FORCE_MAX_N * area.height(),
                  area.width(), (BAND_N[1] - BAND_N[0]) / FORCE_MAX_N * area.height())
    p.fillRect(band, _band_fill(state))
    _axes(p, area, xmax, FORCE_MAX_N, 5.0, 5.0, '누른 깊이 (mm)', '힘 (N)')
    p.setFont(font_px(11))
    p.setPen(QColor(MUTED))
    p.drawText(QRectF(area.right() - 206, band.bottom() - 16, 200, 14), Qt.AlignRight,
               '7~22 N = 판정 구간 (K7-22)')

    def pt(d, f):
        return QPointF(area.left() + min(d, xmax) / xmax * area.width(),
                       area.bottom() - min(max(f, 0.0), FORCE_MAX_N) / FORCE_MAX_N
                       * area.height())

    def path(samples):
        pa = QPainterPath()
        for n, s in enumerate(samples):
            (pa.lineTo if n else pa.moveTo)(pt(s[1], s[2]))
        return pa

    p.setBrush(Qt.NoBrush)
    p.setPen(_ref_pen())
    for c in refs:
        p.drawPath(path(c))
    if cur:
        p.setPen(QPen(QColor(color), 2.6))
        p.drawPath(path(cur))
        inside = [s for s in cur if BAND_N[0] <= s[2] <= BAND_N[1]]
        if inside and state in (INSIDE, DONE):          # 구간 안 부분을 구간 색으로 굵게
            p.setPen(_band_pen(state))
            p.drawPath(path(inside))
        if state == DONE:
            a = pt(_at_force(cur, BAND_N[0]), BAND_N[0])
            b = pt(_at_force(cur, BAND_N[1]), BAND_N[1])
            p.setPen(QPen(QColor(GREEN).darker(120), 1.6, Qt.DashLine))
            p.drawLine(a, b)                            # 할선 = K7-22
            p.setFont(font_px(11, True))
            for q, n in ((a, BAND_N[0]), (b, BAND_N[1])):
                _dot(p, q, GREEN)
                p.setPen(QColor(GREEN).darker(130))
                p.drawText(QRectF(q.x() + 7, q.y() - 3, 44, 14), Qt.AlignLeft, f'{n:.0f} N')
        if live:
            s = cur[-1]
            _dot(p, pt(s[1], s[2]), color, 5.5)
    _badge(p, area, state, cur)
    k = k7_22(cur) if cur else None
    ref = median_k([{'samples': c} for c in refs])
    sub = ('K7-22 ' + (f'{k:.2f}' if k is not None else '-')
           + (f' / 같은 그룹 {ref:.2f}' if ref is not None else '') + ' N/mm')
    _title(p, rect, title, sub)
    return k, ref


# ================================================================ 실시간 강성 (점별, 시간축)
def _trace(samples):
    """(접촉 뒤 시간 s, 순간 강성, 힘). 3 N에 닿기 전 샘플은 뺍니다."""
    t0 = contact_time(samples)
    if t0 is None:
        return []
    return [(t - t0, k, f) for t, _d, f, k in samples if t >= t0 and k is not None]


def paint_stiff(p, rect, cur, refs, title, live=False, sub='', color=BLUE):
    """
    순간 강성(N/mm)을 접촉(3 N)한 뒤의 시간(s)에 따라. cur = 이 점, refs = 같은 그룹 다른 점 (회색).

    판정 구간(7~22 N을 지나는 시간)을 세로 띠로 칠하고, 통과하면 그 구간에 K7-22 값을 가로
    선으로 그립니다. 빨간 점선 = 같은 그룹 K7-22 중앙값.
    """
    p.setRenderHint(QPainter.Antialiasing)
    area = _frame(rect)
    tc = _trace(cur)
    tr = [x for x in (_trace(c) for c in refs) if x]
    span = max([x[-1][0] for x in tr + [tc] if x] + [2.0])
    xmax = _nice_max(span * 1.05, 1.0 if span <= 6 else 2.0)
    ref = median_k([{'samples': c} for c in refs])
    seen = [k for x in tr + [tc] for _t, k, _f in x]
    top = _nice_max(max(seen + [ref * 1.4 if ref else 0.0, 2.0]) * 1.1, 0.5)
    state = band_state(cur, live)

    def px(t):
        return area.left() + min(max(t, 0.0), xmax) / xmax * area.width()

    def py(k):
        return area.bottom() - min(k, top) / top * area.height()

    t0 = contact_time(cur)
    ta = _at_force(cur, BAND_N[0], field=0)
    tb = _at_force(cur, BAND_N[1], field=0)
    if t0 is not None and ta is not None:               # 판정 구간 = 7 N ~ 22 N을 지난 시간
        a = px(ta - t0)
        b = px((tb if tb is not None else cur[-1][0]) - t0)
        p.fillRect(QRectF(a, area.top(), max(2.0, b - a), area.height()), _band_fill(state))
    step = 0.5 if xmax <= 3 else 1.0 if xmax <= 8 else 2.0
    _axes(p, area, xmax, top, step, 0.5 if top <= 3 else 1.0, '접촉 뒤 시간 (s)', '강성 (N/mm)')
    if ref:
        p.setPen(QPen(QColor(RED), 1.4, Qt.DashLine))
        p.drawLine(QPointF(area.left(), py(ref)), QPointF(area.right(), py(ref)))
        p.setFont(font_px(12))
        p.drawText(QRectF(area.right() - 254, py(ref) + 2, 250, 14), Qt.AlignRight,
                   f'같은 그룹 K7-22 중앙값 {ref:.2f}')

    def path(x):
        pa = QPainterPath()
        for n, (t, k, _f) in enumerate(x):
            (pa.lineTo if n else pa.moveTo)(QPointF(px(t), py(k)))
        return pa

    p.setBrush(Qt.NoBrush)
    p.setPen(_ref_pen())
    for x in tr:
        p.drawPath(path(x))
    if tc:
        p.setPen(QPen(QColor(color), 2.6))
        p.drawPath(path(tc))
        inside = [s for s in tc if BAND_N[0] <= s[2] <= BAND_N[1]]
        if inside and state in (INSIDE, DONE):
            p.setPen(_band_pen(state))
            p.drawPath(path(inside))
        k = k7_22(cur)
        if state == DONE and k is not None and ta is not None and tb is not None:
            y = py(k)
            p.setPen(QPen(QColor(GREEN).darker(120), 2.0, Qt.DashLine))
            p.drawLine(QPointF(px(ta - t0), y), QPointF(px(tb - t0), y))
            p.setFont(font_px(12, True))
            p.setPen(QColor(GREEN).darker(130))
            p.drawText(QRectF(px(tb - t0) + 6, y - 16, 120, 14), Qt.AlignLeft,
                       f'K7-22 {k:.2f}')
        if live:
            t, kk, _f = tc[-1]
            _dot(p, QPointF(px(t), py(kk)), color, 5.5)
    _badge(p, area, state, cur)
    if not tc:
        p.setFont(font_px(13))
        p.setPen(QColor(MUTED))
        p.drawText(area, Qt.AlignCenter,
                   '닿으면(3 N) 그려져요' if cur or live else '측정하면 그려져요')
    _title(p, rect, title, sub)


# ================================================================ 화면 옆 그래프 2개
class _Plot(QWidget):
    """한 점의 그래프 (cur 굵게, refs 회색). set_data 때만 다시 그립니다."""

    def __init__(self, title):
        super().__init__()
        self.cur, self.refs, self.title, self.live, self.sub = [], [], title, False, ''
        self.setMinimumSize(320, 200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_data(self, cur, refs, title, live, sub=''):
        self.cur, self.refs, self.title, self.live, self.sub = cur, refs, title, live, sub
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(PANEL))
        self.paint(p, QRectF(self.rect()).adjusted(2, 2, -2, -2))


class CurvePlot(_Plot):
    """지금 누르는 점(없으면 고른 점 · 마지막 점)의 힘-깊이 곡선."""

    def __init__(self):
        super().__init__('힘-깊이 곡선')

    def paint(self, p, r):
        paint_curve(p, r, self.cur, self.refs, self.title, live=self.live)


class StiffPlot(_Plot):
    """같은 점의 실시간 강성 (접촉 뒤 시간축)."""

    def __init__(self):
        super().__init__('실시간 강성')

    def paint(self, p, r):
        paint_stiff(p, r, self.cur, self.refs, self.title, live=self.live, sub=self.sub)
