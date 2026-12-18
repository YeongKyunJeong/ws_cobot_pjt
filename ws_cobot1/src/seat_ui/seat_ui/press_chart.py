"""
점 상세 오른쪽 그래프 2개 (판정 기준과 맞춘 비교). 12-18.

판정(seat_inspection/dense.py, 곡선 기준만)은 점마다 접촉 뒤 깊이-힘 곡선의 기울기(5~14 mm,
3 mm 간격)가 같은 묶음(테두리 · 안쪽) 중앙 기울기보다 몇 % 무른지(곡선 %)를 보고, 붙은 두 점의
평균이 20 % 이상이면 기공입니다. 그래프도 그 두 단계를 그대로 보여 줍니다.

1. 기준 비교 (PressChart): 기준 곡선(묶음 중앙값)을 이 점의 5 mm 힘에 맞춰 겹침. 높이 차이는
   빼고 기울기 차이만 남으므로, 판정 구간(5~14 mm)에서 두 선 사이 면적이 곧 무른 정도.
   이 점이 기준보다 아래면 빨강(무름), 위면 초록(단단함). 빨간 점선 = 기공 선(기울기 −20 %).
   현재 점 탭에서는 지금 누르는 점이 실시간으로 그려짐.
2. 이웃과 짝 (PairChart): 이 점의 곡선 %와, 붙은 이웃 점마다 둘의 평균. 20 % 선을 넘는 짝이
   있으면 기공 판정과 같은 이유.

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
VOID_PCT = 20.0                             # dense.CURVE_ONLY_PCT
SINGLE_PCT = 22.0                           # dense.SINGLE_PCT: one point alone (+ its score)
SINGLE_Z = 3.5                              # dense.SINGLE_Z: ... and its score at least this
K_MM = ((6.0, 14.0), (11.0, 15.0))          # dense k1 = f14 - f6, k2 = f15 - f11 (18 mm press)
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


def _robust(v):
    """dense._robust: (v - 중앙값) / (1.4826 × 중앙 절대 편차). NaN은 그대로."""
    ok = [x for x in v if math.isfinite(x)]
    if not ok:
        return list(v)
    m = median(ok)
    sd = 1.4826 * median(abs(x - m) for x in ok)
    return [(x - m) / sd if sd > 0 and math.isfinite(x) else (0.0 if math.isfinite(x) else x)
            for x in v]


def _force_at(curve, d):
    i = int(round(d / 0.5))
    return curve[i] if 0 <= i < len(curve) and curve[i] is not None else math.nan


def sheet_scores(curves, edge):
    """
    {칸: resample한 곡선} → {칸: 점수}. dense.judge의 z와 같은 식 (+ = 무름).

    깊은 구간 강성 두 개(6→14 mm, 11→15 mm에서 힘이 오른 양)가 같은 묶음 중앙값보다 몇 %
    낮은지를 시트 안 흩어짐(중앙 절대 편차)으로 나눠 평균하고, 시트 전체에서 한 번 더 같은
    방식으로 맞춘 값. 0 = 시트의 보통 점, 3.5 이상 = 보통보다 아주 무름.
    """
    k = {}
    for c, cur in curves.items():
        if not cur:
            continue
        ks = [_force_at(cur, b) - _force_at(cur, a) for a, b in K_MM]
        if all(math.isfinite(v) for v in ks):
            k[c] = ks
    zk = {c: [] for c in k}
    for j in range(len(K_MM)):
        for flag in (True, False):
            g = [c for c in k if edge(c) == flag]
            if not g:
                continue
            med = median(k[c][j] for c in g)
            if med <= 0:
                continue
            for c, v in zip(g, _robust([1 - k[c][j] / med for c in g])):
                zk[c].append(v)
    cells = [c for c in zk if zk[c]]
    return dict(zip(cells, _robust([sum(zk[c]) / len(zk[c]) for c in cells])))


def sheet_deep(curves, edge):
    """
    {칸: 곡선} → {칸: 깊은 곳 비교}. 한 점 규칙의 두 번째 조건을 그림으로 보이려고.

    me / ref: 6 → 14 mm에서 힘이 오른 양 (N), 이 점 / 같은 묶음 중앙값.
    less: 이 점이 몇 % 덜 올랐나. spread: 보통 점들끼리의 차이 (±%, 중앙 절대 편차 × 1.4826).
    times: 판정의 z (= 그 흩어짐의 몇 배만큼 덜 단단한가, sheet_scores와 같음).
    """
    z = sheet_scores(curves, edge)
    a, b = K_MM[0]
    rise = {}
    for c, cur in curves.items():
        if cur:
            v = _force_at(cur, b) - _force_at(cur, a)
            if math.isfinite(v):
                rise[c] = v
    out = {}
    for flag in (True, False):
        g = [c for c in rise if edge(c) == flag]
        if len(g) < 3:
            continue
        ref = median(rise[c] for c in g)
        if ref <= 0:
            continue
        less = {c: 100.0 * (1 - rise[c] / ref) for c in g}
        m = median(less.values())
        spread = 1.4826 * median(abs(v - m) for v in less.values())
        for c in g:
            out[c] = {'me': rise[c], 'ref': ref, 'less': less[c], 'spread': spread,
                      'times': z.get(c, math.nan)}
    return out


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
        i0 = GRID_MM.index(LO_MM)
        if not self.cur or not self.ref or self.cur[i0] is None or self.ref[i0] is None:
            return None
        shift = self.cur[i0] - self.ref[i0]
        return [None if v is None else v + shift for v in self.ref]

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = self.c
        p.fillRect(self.rect(), QColor(c['panel']))
        w, h = self.width(), self.height()
        left, right, top, bottom = 40, 12, 64, 34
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
        p.drawText(QRectF(left, h - 15, pw, 13), Qt.AlignCenter, '접촉 뒤 깊이 (mm) · 힘 (N)')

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
            i0 = GRID_MM.index(LO_MM)
            base = ref[i0]
            void = [None if v is None else base + 0.8 * (v - base) for v in ref]
            line(void, QPen(QColor(c['void']), 2, Qt.DashLine), LO_MM, HI_MM)
        if self.cur:
            line(self.cur, QPen(QColor(c['cur']), 3))
            # 깊은 곳 확인 (② 아래 막대): 6 mm와 14 mm 점, 그 사이 힘이 오른 양
            d0, d1 = K_MM[0]
            f0, f1 = _force_at(self.cur, d0), _force_at(self.cur, d1)
            if math.isfinite(f0) and math.isfinite(f1):
                p.setPen(QPen(QColor(c['text']), 1.5))
                p.setBrush(QColor(c['panel']))
                for d, f in ((d0, f0), (d1, f1)):
                    p.drawEllipse(xy(d, f), 4, 4)
                p.setPen(QPen(QColor(c['text']), 1, Qt.DotLine))
                p.drawLine(xy(d0, f0), xy(d1, f0))
                p.setPen(QPen(QColor(c['text']), 2))
                p.drawLine(xy(d1, f0), xy(d1, f1))
                q = xy(d1, (f0 + f1) / 2)
                p.setFont(QFont(self.font().family(), 9))
                p.drawText(QRectF(q.x() + 4, q.y() - 8, 90, 16), Qt.AlignLeft | Qt.AlignVCenter,
                           f'+{f1 - f0:.1f} N')
                p.setBrush(Qt.NoBrush)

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
                                   ('기공 선 −20 %', c['void'], Qt.DashLine),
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
    """이웃과 짝: 이 점의 곡선 %와 이웃마다 둘의 평균 (가로 막대), 20 % 기공 선."""

    def __init__(self, colors, parent=None):
        super().__init__(parent)
        self.c = colors
        self.title, self.rows, self.note = '', [], ''
        self.deep, self.corner = None, False
        self.setMinimumSize(260, 250)

    def set_data(self, title, rows, note='', deep=None, corner=False):
        """
        rows: [(이름, 값 %)], 맨 앞은 이 점 자신, 나머지는 짝 평균.

        deep: 이 점의 깊은 곳 비교 (sheet_deep), corner: 네 모서리 (한 점 규칙에서 빠짐).
        """
        self.title, self.rows, self.note = title, rows, note
        self.deep, self.corner = deep, corner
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
                   f'붙은 두 점 평균 {VOID_PCT:g} % ↑, 또는 한 점 혼자 {SINGLE_PCT:g} % ↑이면서 '
                   f'깊은 곳도 유난히 무르면(아래) 기공')
        rows = [(n, v) for n, v in self.rows if math.isfinite(v)]
        if not rows:
            p.drawText(QRectF(10, 40, w - 20, h - 46), Qt.AlignCenter,
                       self.note or '곡선 %를 셀 수 있는 점이 아직 없어요')
            p.end()
            return
        pairs = rows[1:]
        best = max(pairs, key=lambda r: r[1]) if pairs else None
        p.setFont(QFont(self.font().family(), 10, QFont.Bold))
        alone = rows[0][1]
        if best is not None and best[1] >= VOID_PCT:
            who = best[0].replace('+ ', '').replace(' 평균', '')
            verdict, color = f'→ 기공: {who}과 평균 {best[1]:.0f} %', c['void']
        elif alone >= SINGLE_PCT:
            sc = self.deep['times'] if self.deep else math.nan
            if self.corner:
                verdict, color = f'→ 정상: 혼자 {alone:.0f} %지만 모서리라 한 점 규칙 안 씀', c['ok']
            elif not math.isfinite(sc):
                verdict, color = f'→ 기공 후보: 혼자 {alone:.0f} % (깊은 곳을 아직 못 셈)', c['void']
            elif sc >= SINGLE_Z:
                verdict = f'→ 기공: 혼자 {alone:.0f} % · 깊은 곳도 보통 차이의 {sc:.1f}배'
                color = c['void']
            else:
                verdict = f'→ 정상: 혼자 {alone:.0f} %지만 깊은 곳은 보통 차이의 {sc:.1f}배뿐'
                color = c['ok']
        elif best is None:
            verdict, color = '→ 붙은 이웃을 아직 안 쟀어요', c['muted']
        else:
            verdict, color = f'→ 정상: 가장 무른 짝도 {best[1]:.0f} %', c['ok']
        p.setPen(QColor(color))
        p.drawText(QRectF(10, 38, w - 20, 18), Qt.AlignLeft | Qt.AlignVCenter, verdict)
        p.setFont(QFont(self.font().family(), 9))
        left, right, top, bottom = 104, 44, 60, 112
        pw = max(10, w - left - right)
        lo = min(-20.0, min(v for _, v in rows) - 5)
        hi = max(40.0, max(v for _, v in rows) + 5)

        def x(v):
            return left + pw * (v - lo) / (hi - lo)

        rh = min(22.0, (h - top - bottom) / len(rows))
        for k, (name, v) in enumerate(rows):
            y = top + k * rh
            void = v >= VOID_PCT
            color = c['void'] if void else (c['cur'] if k == 0 else c['ref'])
            r = QRectF(min(x(0), x(v)), y + 3, abs(x(v) - x(0)), rh - 6)
            p.fillRect(r, QColor(color))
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
        p.setPen(QColor(c['void']))
        p.drawText(QRectF(x(VOID_PCT) - 40, yb, 80, 14), Qt.AlignCenter, '기공 선 20 %')
        y0 = top                                           # '이 점 혼자' row: its own line
        p.setPen(QPen(QColor(c['void']), 1, Qt.DotLine))
        p.drawLine(QPointF(x(SINGLE_PCT), y0), QPointF(x(SINGLE_PCT), y0 + rh))
        self._draw_deep(p, yb + 20, w)
        p.end()

    def _draw_deep(self, p, y, w):
        """한 점 규칙의 두 번째 조건: 깊은 곳(6 → 14 mm)에서 힘이 오른 양, 보통 점과 이 점."""
        c, d = self.c, self.deep
        f = self.font().family()
        p.setFont(QFont(f, 10, QFont.Bold))
        p.setPen(QColor(c['text']))
        p.drawText(QRectF(10, y, w - 20, 18), Qt.AlignLeft | Qt.AlignVCenter,
                   '깊은 곳 확인 · 6 → 14 mm 누르는 동안 힘이 오른 양 (한 점 규칙용)')
        p.setFont(QFont(f, 9))
        if not d:
            p.setPen(QColor(c['muted']))
            p.drawText(QRectF(10, y + 20, w - 20, 18), Qt.AlignLeft | Qt.AlignVCenter,
                       '14 mm까지 누른 점이 묶음에 3개 이상 모이면 나와요')
            return
        sc = d['times']
        bad = math.isfinite(sc) and sc >= SINGLE_Z
        left, right = 104, 120
        pw = max(10, w - left - right)
        top = max(d['ref'], d['me'], 0.1)
        for k, (name, v, col) in enumerate((('보통 점 (중앙값)', d['ref'], c['ref']),
                                            ('이 점', d['me'], c['void'] if bad else c['cur']))):
            yy = y + 22 + k * 20
            p.fillRect(QRectF(left, yy + 3, pw * max(v, 0) / top, 14), QColor(col))
            p.setPen(QColor(c['text'] if k else c['muted']))
            p.drawText(QRectF(4, yy, left - 8, 20), Qt.AlignRight | Qt.AlignVCenter, name)
            more = f'{abs(d["less"]):.0f} % ' + ('덜 오름' if d['less'] >= 0 else '더 오름')
            txt = f'{v:.1f} N' + (f'  ({more})' if k else '')
            p.drawText(QRectF(left + pw * max(v, 0) / top + 4, yy, right + 40, 20),
                       Qt.AlignLeft | Qt.AlignVCenter, txt)
        p.setPen(QColor(c['void'] if bad else c['muted']))
        times = f'{sc:.1f}배' if math.isfinite(sc) else '-'
        p.drawText(QRectF(10, y + 64, w - 20, 30), Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap,
                   f'보통 점들끼리도 ±{d["spread"]:.0f} % 정도는 달라요 → 이 점의 차이는 그 약 '
                   f'{times} (한 점 기공 기준 {SINGLE_Z:g}배)')
