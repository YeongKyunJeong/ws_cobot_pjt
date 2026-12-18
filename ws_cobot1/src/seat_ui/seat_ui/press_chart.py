"""
점 상세 오른쪽 그래프 2개 (판정 기준과 맞춘 비교). 12-18.

판정(seat_inspection/dense.py, 곡선 기준만)은 점마다 접촉 뒤 깊이-힘 곡선의 기울기(5~14 mm,
3 mm 간격)가 같은 묶음(테두리 · 안쪽) 중앙 기울기보다 몇 % 무른지(곡선 %)를 보고, 붙은 두 점의
평균이 18 % 이상이면서 약한 쪽도 10 % 이상이면 기공입니다 (12-18 16:20, 점수 없음). 그래프도
그 두 단계를 그대로 보여 줍니다.

1. 기준 비교 (PressChart): 기준 곡선(묶음 중앙값)을 이 점의 5 mm 힘에 맞춰 겹침. 높이 차이는
   빼고 기울기 차이만 남으므로, 판정 구간(5~14 mm)에서 두 선 사이 면적이 곧 무른 정도.
   이 점이 기준보다 아래면 빨강(무름), 위면 초록(단단함). 빨간 점선 = 기공 선(기울기 −18 %, 짝 평균 기준).
   현재 점 탭에서는 지금 누르는 점이 실시간으로 그려짐.
2. 이웃과 짝 (PairChart): 이 점의 곡선 %와, 붙은 이웃 점마다 둘의 평균. 18 % 선을 넘고 둘 다
   10 % 이상인 짝이 있으면 기공 판정과 같은 이유.

곡선은 HMI가 RT 토픽(/rt_topic/seat_probe)으로 직접 센 것이라 판정 값과 조금 다를 수 있습니다
(화면 어림). 판정 값은 판정 노드의 것이 기준입니다.
"""

import math
from statistics import median

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import QWidget

GRID_MM = [i * 0.5 for i in range(33)]      # dense.CURVE_D: 0 ~ 16 mm, 0.5 mm 간격
LO_MM, HI_MM, STEP_MM = 5.0, 14.0, 3.0      # dense.CURVE_LO / HI / STEP
VOID_PCT = 18.0                             # dense.PAIR_PCT: a pair's mean
MIN_PCT = 10.0                              # dense.PAIR_MIN_PCT: ... and its weaker point
X_MAX = 18.0


def resample(trace):
    """
    [(깊이 mm, 힘 N)] → GRID_MM 위의 힘 (닿지 못한 깊이는 None).

    dense.curves처럼 힘은 지금까지의 최대값으로 (np.maximum.accumulate), 깊이가 줄어든 표본은 버림.
    """
    pts, top, fmax = [], -math.inf, -math.inf
    for d, f in trace or []:
        if math.isfinite(d) and math.isfinite(f) and d > top:
            fmax = max(fmax, f)
            pts.append((d, fmax))
            top = d
    out, j = [], 0
    for g in GRID_MM:
        if not pts or g > pts[-1][0] or g < pts[0][0] - 0.5:
            out.append(None)
            continue
        if g <= pts[0][0]:
            out.append(pts[0][1])
            continue
        while pts[j + 1][0] < g:
            j += 1
        (d0, f0), (d1, f1) = pts[j], pts[j + 1]
        out.append(f0 + (f1 - f0) * (g - d0) / (d1 - d0))
    return out


def median_curve(curves):
    """GRID_MM 위 곡선들의 칸별 중앙값 (그 깊이까지 간 곡선이 3개 이상일 때만)."""
    out = []
    for i in range(len(GRID_MM)):
        v = [c[i] for c in curves if c[i] is not None]
        out.append(median(v) if len(v) >= 3 else None)
    return out


def _slopes(curve):
    step = int(round(STEP_MM / 0.5))
    out = []
    for i, g in enumerate(GRID_MM):
        if LO_MM <= g <= HI_MM - STEP_MM and i + step < len(GRID_MM):
            a, b = curve[i], curve[i + step]
            out.append(None if a is None or b is None else b - a)
    return out


def curve_pct(cur, group):
    """
    곡선 %: 3 mm 기울기가 묶음의 중앙 기울기보다 몇 % 무른지 (못 세면 NaN).

    dense.curve_softness와 같은 식. group은 resample한 곡선들 (이 점 포함).
    """
    mine = _slopes(cur)
    every = [_slopes(c) for c in group]
    ratios = []
    for i, v in enumerate(mine):
        col = [s[i] for s in every if s[i] is not None]
        if v is None or not col:
            continue
        med = median(col)
        if med > 0:
            ratios.append(v / med)
    return 100.0 * (1.0 - sum(ratios) / len(ratios)) if ratios else math.nan


def sheet_pcts(curves, edge):
    """{칸: resample한 곡선} → {칸: 곡선 %}. 묶음(edge(칸))별로 dense처럼 셈."""
    out = {}
    for flag in (True, False):
        g = {k: c for k, c in curves.items() if c and edge(k) == flag}
        every = list(g.values())
        for k, c in g.items():
            out[k] = curve_pct(c, every)
    return out


def aligned_ref(cur, ref):
    """기준(중앙값 곡선)을 이 점의 5 mm 힘에 맞춤 (기울기만 견주게). 못 맞추면 None."""
    i0 = GRID_MM.index(LO_MM)
    if not cur or not ref or cur[i0] is None or ref[i0] is None:
        return None
    shift = cur[i0] - ref[i0]
    return [None if v is None else v + shift for v in ref]


def void_line(ref):
    """기공 선: 맞춘 기준에서 5 mm 뒤 기울기를 VOID_PCT만큼 줄인 선 (5~14 mm만 씀)."""
    if not ref:
        return None
    base = ref[GRID_MM.index(LO_MM)]
    return [None if v is None else base + (1 - VOID_PCT / 100) * (v - base) for v in ref]


def pair_rows(cell, pct, pcts, name):
    """② 그래프 줄: [('이 점 혼자', %, %), ('+ N번 평균', 평균, 약한 쪽), ..] (평균 큰 순). name(칸) = 번호."""
    rows = []
    if cell is None or not math.isfinite(pct):
        return rows
    rows.append(('이 점 혼자', pct, pct))
    pairs = []
    for dr, dc in NEIGHBOURS:
        k = (cell[0] + dr, cell[1] + dc)
        v = pcts.get(k, math.nan)
        if math.isfinite(v):
            pairs.append((f'+ {name(k)}번 평균', (pct + v) / 2, min(pct, v)))
    return rows + sorted(pairs, key=lambda r: -r[1])


NEIGHBOURS = ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1))


class PressChart(QWidget):
    """기준 비교 그래프: 이 점의 깊이-힘 곡선과, 5 mm에 맞춘 기준 곡선."""

    def __init__(self, colors, parent=None):
        super().__init__(parent)
        self.c = colors     # dict: panel, line, text, muted, cur, ref, void, band, soft, stiff
        self.title, self.note = '', ''
        self.cur = self.ref = None
        self.pct = math.nan
        self.setMinimumSize(260, 180)

    def set_data(self, title, cur=None, group=(), note='', pct=math.nan):
        """cur: 이 점의 resample한 곡선, group: 같은 묶음 곡선들 (이 점 빼고)."""
        self.title, self.note = title, note
        self.cur = cur
        curves = [g for g in group if g]
        self.ref = median_curve(curves) if len(curves) >= 3 else None
        self.pct = pct
        self.update()

    def _aligned(self):
        """기준을 이 점의 5 mm 힘에 맞춤 (기울기만 견주게). 못 맞추면 None."""
        return aligned_ref(self.cur, self.ref)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = self.c
        p.fillRect(self.rect(), QColor(c['panel']))
        w, h = self.width(), self.height()
        left, right, top, bottom = 58, 16, 80, 40
        pw, ph = max(10, w - left - right), max(10, h - top - bottom)
        ref = self._aligned()
        fmax = 5.0
        for curve in (self.cur, ref):
            for v in curve or []:
                if v is not None:
                    fmax = max(fmax, v)
        fmax = math.ceil(fmax * 1.1 / 5.0) * 5.0

        def xy(d, f):
            return QPointF(left + pw * d / X_MAX, top + ph - ph * max(0.0, f) / fmax)

        p.fillRect(QRectF(xy(LO_MM, fmax), xy(HI_MM, 0.0)), QColor(c['band']))
        p.setFont(QFont(self.font().family(), 9))
        p.setPen(QPen(QColor(c['line']), 1))
        for d in range(0, int(X_MAX) + 1, 3):
            p.drawLine(xy(d, 0), xy(d, fmax))
        for k in range(0, int(fmax) + 1, 5):
            p.drawLine(xy(0, k), xy(X_MAX, k))
        p.setPen(QColor(c['muted']))
        for d in range(0, int(X_MAX) + 1, 3):
            q = xy(d, 0)
            p.drawText(QRectF(q.x() - 15, q.y() + 2, 30, 13), Qt.AlignCenter, str(d))
        for k in range(0, int(fmax) + 1, 5):
            q = xy(0, k)
            p.drawText(QRectF(q.x() - 36, q.y() - 7, 32, 14), Qt.AlignRight | Qt.AlignVCenter,
                       str(k))
        # 축: 진한 선 + 화살표, 이름은 축 바로 옆에 (가로 = 깊이, 세로 = 힘)
        axis = QColor(c['text'])
        o, xe, ye = xy(0, 0), xy(X_MAX, 0), xy(0, fmax)
        p.setPen(QPen(axis, 2))
        p.drawLine(o, QPointF(xe.x() + 8, xe.y()))
        p.drawLine(o, QPointF(ye.x(), ye.y() - 10))
        p.setBrush(axis)
        p.drawPolygon(QPointF(xe.x() + 12, xe.y()), QPointF(xe.x() + 3, xe.y() - 4),
                      QPointF(xe.x() + 3, xe.y() + 4))
        p.drawPolygon(QPointF(ye.x(), ye.y() - 14), QPointF(ye.x() - 4, ye.y() - 5),
                      QPointF(ye.x() + 4, ye.y() - 5))
        p.setBrush(Qt.NoBrush)
        p.setFont(QFont(self.font().family(), 10, QFont.Bold))
        p.drawText(QRectF(left, h - 18, pw, 16), Qt.AlignCenter,
                   '가로 = 누른 깊이 (mm, 닿은 뒤) →')
        p.drawText(QRectF(ye.x() + 8, ye.y() - 18, 160, 16), Qt.AlignLeft | Qt.AlignVCenter,
                   '↑ 세로 = 힘 (N)')
        p.save()                                   # 세로축 옆에 세로 글씨로 한 번 더
        p.translate(14, top + ph / 2)
        p.rotate(-90)
        p.drawText(QRectF(-ph / 2, -8, ph, 16), Qt.AlignCenter, '힘 (N)')
        p.restore()
        p.setFont(QFont(self.font().family(), 9))

        # 판정 구간에서 이 점과 기준 사이를 칠함: 아래(무름) 빨강, 위(단단) 초록
        if ref and self.cur:
            for (g0, a0, r0), (g1, a1, r1) in zip(
                    zip(GRID_MM, self.cur, ref), list(zip(GRID_MM, self.cur, ref))[1:]):
                if g0 < LO_MM or g1 > HI_MM or None in (a0, r0, a1, r1):
                    continue
                poly = QPainterPath(xy(g0, r0))
                poly.lineTo(xy(g1, r1))
                poly.lineTo(xy(g1, a1))
                poly.lineTo(xy(g0, a0))
                poly.closeSubpath()
                soft = (a0 + a1) < (r0 + r1)
                p.fillPath(poly, QColor(c['soft'] if soft else c['stiff']))

        def line(curve, pen, start=0.0, end=X_MAX):
            path, on = QPainterPath(), False
            for g, v in zip(GRID_MM, curve):
                if g < start or g > end or v is None:
                    on = False
                    continue
                if on:
                    path.lineTo(xy(g, v))
                else:
                    path.moveTo(xy(g, v))
                    on = True
            p.setPen(pen)
            p.drawPath(path)

        if ref:
            line(ref, QPen(QColor(c['ref']), 2))
            line(void_line(ref), QPen(QColor(c['void']), 2, Qt.DashLine), LO_MM, HI_MM)
        if self.cur:
            line(self.cur, QPen(QColor(c['cur']), 3))

        p.setPen(QColor(c['text']))
        p.setFont(QFont(self.font().family(), 11, QFont.Bold))
        p.drawText(QRectF(10, 2, w - 20, 20), Qt.AlignLeft | Qt.AlignVCenter,
                   f'① 얼마나 무른가 · {self.title}')
        p.setFont(QFont(self.font().family(), 10, QFont.Bold))
        if math.isfinite(self.pct):
            p.setPen(QColor(c['void'] if self.pct >= VOID_PCT else c['text']))
            word = '무름' if self.pct >= 0 else '단단함'
            p.drawText(QRectF(10, 2, w - 20, 20), Qt.AlignRight | Qt.AlignVCenter,
                       f'기준보다 {abs(self.pct):.0f} % {word}')
        p.setFont(QFont(self.font().family(), 9))
        p.setPen(QColor(c['muted']))
        p.drawText(QRectF(10, 22, w - 20, 16), Qt.AlignLeft | Qt.AlignVCenter,
                   '눌러도 힘이 덜 오르면 무름 · 기준 = 같은 쪽 점들 중간값')
        p.setFont(QFont(self.font().family(), 10))
        x = 10.0
        for name, color, style in (('이 점', c['cur'], Qt.SolidLine),
                                   ('기준', c['ref'], Qt.SolidLine),
                                   (f'기공 선 −{VOID_PCT:g} %', c['void'], Qt.DashLine),
                                   ('무름', c['soft'], None), ('단단', c['stiff'], None)):
            if style is None:
                p.fillRect(QRectF(x, 45, 14, 10), QColor(color))
                dx = 16
            else:
                p.setPen(QPen(QColor(color), 3 if name == '이 점' else 2, style))
                p.drawLine(QPointF(x, 50), QPointF(x + 16, 50))
                dx = 20
            p.setPen(QColor(c['muted']))
            tw = p.fontMetrics().horizontalAdvance(name)
            p.drawText(QRectF(x + dx, 42, tw + 4, 16), Qt.AlignLeft | Qt.AlignVCenter, name)
            x += dx + tw + 12
        if self.note or not self.cur:
            p.setPen(QColor(c['muted']))
            p.drawText(QRectF(left, top, pw, ph), Qt.AlignCenter,
                       self.note or '이 점의 곡선이 없어요 (HMI가 켜진 뒤 잰 점만 있음)')
        elif not ref:
            p.setPen(QColor(c['muted']))
            p.drawText(QRectF(left, top + 4, pw, 16), Qt.AlignCenter,
                       '기준은 같은 묶음 점이 3개 넘게 모이면 나와요')
        p.end()


class PairChart(QWidget):
    """이웃과 짝: 이 점의 곡선 %와 이웃마다 둘의 평균 (가로 막대), 기공 선."""

    def __init__(self, colors, parent=None):
        super().__init__(parent)
        self.c = colors
        self.title, self.rows, self.note = '', [], ''
        self.setMinimumSize(260, 200)

    def set_data(self, title, rows, note=''):
        """
        rows: [(이름, 값 %, 짝의 약한 쪽 %)], 맨 앞은 이 점 자신 (약한 쪽 = 자기 값).

        나머지는 이웃마다 짝 평균과, 둘 중 덜 무른 점의 값.
        """
        self.title, self.rows, self.note = title, rows, note
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = self.c
        p.fillRect(self.rect(), QColor(c['panel']))
        w, h = self.width(), self.height()
        p.setPen(QColor(c['text']))
        p.setFont(QFont(self.font().family(), 11, QFont.Bold))
        p.drawText(QRectF(10, 2, w - 20, 20), Qt.AlignLeft | Qt.AlignVCenter, self.title)
        p.setFont(QFont(self.font().family(), 9))
        p.setPen(QColor(c['muted']))
        p.drawText(QRectF(10, 22, w - 20, 16), Qt.AlignLeft | Qt.AlignVCenter,
                   f'붙은 두 점 평균 {VOID_PCT:g} % ↑이고 둘 다 {MIN_PCT:g} % ↑이면 기공')
        rows = [r for r in self.rows if math.isfinite(r[1])]
        if not rows:
            p.drawText(QRectF(10, 40, w - 20, h - 46), Qt.AlignCenter,
                       self.note or '곡선 %를 셀 수 있는 점이 아직 없어요')
            p.end()
            return
        pairs = rows[1:]
        hits = [r for r in pairs if r[1] >= VOID_PCT and r[2] >= MIN_PCT]
        best = max(pairs, key=lambda r: r[1]) if pairs else None
        p.setFont(QFont(self.font().family(), 10, QFont.Bold))

        def who(r):
            return r[0].replace('+ ', '').replace(' 평균', '')
        if hits:
            r = max(hits, key=lambda r: r[1])
            verdict, color = f'→ 기공: {who(r)}과 평균 {r[1]:.0f} % · 둘 다 무름', c['void']
        elif best is None:
            verdict, color = '→ 붙은 이웃을 아직 안 쟀어요', c['muted']
        elif best[1] >= VOID_PCT:
            verdict = (f'→ 정상: {who(best)}과 평균 {best[1]:.0f} %지만 한쪽이 '
                       f'{best[2]:.0f} %뿐 (둘 다 무르지 않음)')
            color = c['ok']
        else:
            verdict, color = f'→ 정상: 가장 무른 짝도 {best[1]:.0f} %', c['ok']
        p.setPen(QColor(color))
        p.drawText(QRectF(10, 38, w - 20, 18), Qt.AlignLeft | Qt.AlignVCenter, verdict)
        p.setFont(QFont(self.font().family(), 9))
        left, right, top, bottom = 104, 44, 60, 40
        pw = max(10, w - left - right)
        lo = min(-20.0, min(r[1] for r in rows) - 5)
        hi = max(40.0, max(r[1] for r in rows) + 5)

        def x(v):
            return left + pw * (v - lo) / (hi - lo)

        rh = min(22.0, (h - top - bottom) / len(rows))
        for k, (name, v, weak) in enumerate(rows):
            y = top + k * rh
            void = k > 0 and v >= VOID_PCT and weak >= MIN_PCT
            color = c['void'] if void else (c['cur'] if k == 0 else c['ref'])
            r = QRectF(min(x(0), x(v)), y + 3, abs(x(v) - x(0)), rh - 6)
            p.fillRect(r, QColor(color))
            if k > 0 and math.isfinite(weak):               # the weaker point: a tick
                p.setPen(QPen(QColor(c['text']), 2))
                p.drawLine(QPointF(x(weak), y + 2), QPointF(x(weak), y + rh - 2))
            p.setPen(QColor(c['text'] if k == 0 else c['muted']))
            p.drawText(QRectF(4, y, left - 8, rh), Qt.AlignRight | Qt.AlignVCenter, name)
            p.setPen(QColor(c['void'] if void else c['muted']))
            p.drawText(QRectF(x(max(v, 0)) + 4, y, 44, rh), Qt.AlignLeft | Qt.AlignVCenter,
                       f'{v:+.0f}%')
        yb = top + len(rows) * rh
        p.setPen(QPen(QColor(c['muted']), 1))
        p.drawLine(QPointF(x(0), top), QPointF(x(0), yb))
        p.setPen(QPen(QColor(c['void']), 2, Qt.DashLine))
        p.drawLine(QPointF(x(VOID_PCT), top - 2), QPointF(x(VOID_PCT), yb))
        p.setPen(QPen(QColor(c['muted']), 1, Qt.DotLine))
        p.drawLine(QPointF(x(MIN_PCT), top - 2), QPointF(x(MIN_PCT), yb))
        p.setPen(QColor(c['void']))
        p.drawText(QRectF(x(VOID_PCT) - 6, yb, 90, 14), Qt.AlignLeft | Qt.AlignVCenter,
                   f'평균 {VOID_PCT:g} %')
        p.setPen(QColor(c['muted']))
        p.drawText(QRectF(x(MIN_PCT) - 84, yb, 80, 14), Qt.AlignRight | Qt.AlignVCenter,
                   f'약한 쪽 {MIN_PCT:g} %')
        p.drawText(QRectF(10, yb + 16, w - 20, 16), Qt.AlignLeft | Qt.AlignVCenter,
                   '막대 = 짝 평균 · 검은 눈금 = 짝에서 덜 무른 점')
        p.end()
