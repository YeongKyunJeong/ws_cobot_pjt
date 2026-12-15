"""공용 위젯: 상태등, 단계 칩, 누름 시트(파스텔) 캔버스, 하중 곡선, 판정 결과, 등급 타일."""

import numpy as np

from PyQt5.QtCore import pyqtSignal, QPointF, QRectF, Qt, QTimer
from PyQt5.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF
from PyQt5.QtWidgets import QFrame, QGridLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from .constants import (
    AMBER, BG, BLUE, BLUE_DIM, BLUE_TEXT, CHECK9, DEFECT_TEXT, DETAIL, DRAWN_OK, DRAWN_PENDING,
    DRAWN_SKIPPED, ERROR, ESTOP, FAIL, GRADE_CODE, GRADE_COLOR, GRADE_TEXT, GREEN, LINE, MANUAL,
    MARK_TEXT, MUTED, nearest_point, P_FAIL, P_MISS, P_NOW, P_NOW_LINE, P_OK, P_REWORK, P_RING,
    P_SHEET, P_SHEET_LINE, P_TEXT, P_TODO, P_TODO_TEXT, PANEL, PANEL2, PASS, PAUSED, POINTS, READY,
    RED, SHEET_MM, SIDE_TEXT, STAGES, TEXT, to_sheet, VIEW_FLIP_X, VIEW_FLIP_Y,
)
from .drawing import draw_mark, font_px, is_flagged

DRAWN_TEXT = {DRAWN_OK: ' (그림)', DRAWN_SKIPPED: ' (미표시)'}


def panel(name='panel'):
    f = QFrame()
    f.setObjectName(name)
    return f


def label(text='', size=14, color=TEXT, bold=False):
    w = QLabel(text)
    w.setStyleSheet(f'color:{color};font-size:{size}px;{"font-weight:bold;" if bold else ""}')
    return w


def dot_icon(color, size=12):
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(color))
    p.drawEllipse(QRectF(1, 1, size - 2, size - 2))
    p.end()
    return QIcon(pm)


class SheetCanvas(QWidget):
    """누름 시트(파스텔)를 직접 그리거나, 히트맵 PNG를 띄웁니다. 점을 누르면 point_clicked."""

    point_clicked = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.mode = 'press'
        self.image = None
        self.placeholder = ''
        self.rec, self.live = None, False
        self.current, self.selected = None, None
        self.setMinimumSize(280, 280)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setCursor(Qt.PointingHandCursor)

    def _rects(self):
        if self.mode == 'image':
            s = min(self.width() / 900, self.height() / 1020)
            ox, oy = (self.width() - 900 * s) / 2, (self.height() - 1020 * s) / 2
            return QRectF(ox, oy, 900 * s, 1020 * s), QRectF(ox, oy, 900 * s, 900 * s)
        side = min(self.width(), self.height()) - 16
        r = QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)
        return r, r

    @staticmethod
    def view_frac(x, y):
        """시트 좌표 → 화면 비율 (0~1, 왼쪽 위가 0). VIEW_FLIP_X/Y를 따릅니다."""
        u, v = x / SHEET_MM, 1.0 - y / SHEET_MM
        return (1.0 - u if VIEW_FLIP_X else u), (1.0 - v if VIEW_FLIP_Y else v)

    def to_px(self, sheet, x, y):
        """시트 좌표 (mm) → 화면 픽셀."""
        u, v = self.view_frac(x, y)
        return QPointF(sheet.left() + u * sheet.width(), sheet.top() + v * sheet.height())

    def robot_px(self, sheet, x, y):
        """로봇 베이스 좌표 (mm, ROS 메시지 그대로) → 화면 픽셀."""
        return self.to_px(sheet, *to_sheet(x, y))

    def mousePressEvent(self, e):
        if self.mode == 'image' and self.image is None:
            return
        _all, sheet = self._rects()
        if not sheet.contains(e.pos()):
            return
        u = (e.pos().x() - sheet.left()) / sheet.width()
        v = (e.pos().y() - sheet.top()) / sheet.height()
        u, v = (1.0 - u if VIEW_FLIP_X else u), (1.0 - v if VIEW_FLIP_Y else v)
        idx = nearest_point(u * SHEET_MM, (1.0 - v) * SHEET_MM)
        if idx is not None:
            self.point_clicked.emit(idx)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        whole, sheet = self._rects()
        k = sheet.width() / SHEET_MM
        if self.mode == 'image':
            if self.image is None:
                p.setPen(QColor(MUTED))
                p.setFont(font_px(16))
                p.drawText(self.rect(), Qt.AlignCenter, self.placeholder)
                return
            p.drawImage(whole, self.image)
        else:
            self._paint_press(p, sheet, k)
        if self.selected is not None:
            x, y, _e = POINTS[self.selected]
            p.setPen(QPen(QColor('#1D4ED8'), 3))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(self.to_px(sheet, x, y), 16 * k, 16 * k)

    def _fill(self, i, result):
        """판정 결과가 오면 결함 원 안의 점만 등급 색으로 바꿉니다."""
        if is_flagged(result, i):
            return {PASS: P_OK, FAIL: P_FAIL}.get(result['grade'], P_REWORK)
        return P_OK

    def _paint_press(self, p, sheet, k):
        p.setPen(QPen(QColor(P_SHEET_LINE), 2))
        p.setBrush(QColor(P_SHEET))
        p.drawRoundedRect(sheet, 4, 4)
        p.setPen(QPen(QColor(P_SHEET_LINE), 1, Qt.DashLine))
        p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(sheet.left() + 30 * k, sheet.top() + 30 * k, 240 * k, 240 * k))

        rec = self.rec or {}
        measured, result = rec.get('measured', {}), rec.get('result')
        current = self.current if self.live else None      # 로봇 좌표
        now_idx = None
        if current is not None:
            cx, cy = to_sheet(*current)
            for i, (x, y, _e) in enumerate(POINTS):
                if abs(x - cx) < 1 and abs(y - cy) < 1:
                    now_idx = i
        r = 12 * k
        p.setFont(font_px(10 * k, True))
        for i, (x, y, _e) in enumerate(POINTS):
            c = self.to_px(sheet, x, y)
            text_color = P_TEXT
            if i == now_idx:
                p.setPen(QPen(QColor(P_NOW_LINE), 2.6))
                p.setBrush(QColor(P_NOW))
            elif i in measured:
                p.setPen(QPen(QColor(P_RING), 1.3))
                p.setBrush(QColor(self._fill(i, result) if measured[i]['ok'] else P_MISS))
            else:
                p.setPen(QPen(QColor(P_RING), 1.3, Qt.DashLine))
                p.setBrush(QColor(P_TODO))
                text_color = P_TODO_TEXT
            p.drawEllipse(c, r, r)
            p.setPen(QColor(text_color))
            p.drawText(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r), Qt.AlignCenter, str(i + 1))
        for kind, x, y in rec.get('extras', []):
            c = self.robot_px(sheet, x, y)
            if kind == CHECK9:
                p.setPen(QPen(QColor('#C2410C'), 2.2))
                p.drawLine(QPointF(c.x() - 6 * k, c.y()), QPointF(c.x() + 6 * k, c.y()))
                p.drawLine(QPointF(c.x(), c.y() - 6 * k), QPointF(c.x(), c.y() + 6 * k))
            elif kind == DETAIL:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor('#4A4430'))
                p.drawEllipse(c, 3 * k, 3 * k)
            else:
                p.setPen(QPen(QColor('#C2410C'), 2))
                p.setBrush(Qt.NoBrush)
                p.drawEllipse(c, 6 * k, 6 * k)
        if current is not None and now_idx is None:
            p.setPen(QPen(QColor(P_NOW_LINE), 3))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(self.robot_px(sheet, *current), 11 * k, 11 * k)
        if result and result['defect_type'] == 1 and result['defect_d_mm'] > 0:
            p.setPen(QPen(QColor('#12A54A'), max(2.0, 2.5 * k)))     # 기공 범위 (등가 지름)
            p.setBrush(Qt.NoBrush)
            r_px = result['defect_d_mm'] / 2 * k
            centre = self.robot_px(sheet, result['defect_x_mm'], result['defect_y_mm'])
            p.drawEllipse(centre, r_px, r_px)
        for symbol, x, y, size in (result or {}).get('marks', []):   # 펜으로 그릴 표시 (실제 크기)
            c = self.robot_px(sheet, x, y)
            draw_mark(p, symbol, c.x(), c.y(), size * k, width=max(2.5, 3 * k))


class Lamp(QWidget):

    def __init__(self):
        super().__init__()
        self.setFixedSize(20, 20)
        self.color, self.blink, self.dim = GREEN, False, False
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._toggle)
        self.timer.start(500)

    def set_state(self, color, blink):
        self.color, self.blink = color, blink
        if not blink:
            self.dim = False
        self.update()

    def _toggle(self):
        if self.blink:
            self.dim = not self.dim
            self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = QColor(self.color)
        if self.dim:
            c = c.darker(260)
        p.setPen(QPen(QColor(BG), 2))
        p.setBrush(c)
        p.drawEllipse(QRectF(1, 1, 18, 18))


class StageBar(QWidget):

    def __init__(self):
        super().__init__()
        self.step, self.state = 0, READY
        self.setMinimumHeight(40)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_step(self, step, state):
        self.step, self.state = step, state
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        gap, n = 6, len(STAGES)
        w = (self.width() - gap * (n - 1)) / n
        now_color = {PAUSED: AMBER, ERROR: RED, ESTOP: RED}.get(self.state, BLUE)
        p.setFont(font_px(14, True))
        for i, (name, a, b) in enumerate(STAGES):
            r = QRectF(i * (w + gap), 2, w, self.height() - 4)
            if self.step and a <= self.step <= b:
                fg = QColor('#FFFFFF' if now_color != AMBER else '#1A1200')
                fill = QColor(now_color)
            elif self.step and self.step > b:
                fill, fg = QColor(BLUE_DIM), QColor(BLUE_TEXT)
            else:
                fill, fg = QColor(PANEL2), QColor(MUTED)
            p.setPen(Qt.NoPen)
            p.setBrush(fill)
            p.drawRoundedRect(r, 7, 7)
            p.setPen(fg)
            p.drawText(r, Qt.AlignCenter, name)


class LoadCurve(QWidget):
    """CURVE 점의 하중 곡선 (curve_disp_mm, curve_f_n)."""

    def __init__(self):
        super().__init__()
        self.curve, self.side, self.empty_text = None, 2, ''
        self.setMinimumHeight(240)
        self.setAttribute(Qt.WA_StyledBackground, True)

    def set_curve(self, curve, side=2, empty_text=''):
        self.curve, self.side, self.empty_text = curve, side, empty_text
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self.curve or not self.curve[0]:
            p.setPen(QColor(MUTED))
            p.setFont(font_px(14))
            p.drawText(self.rect(), Qt.AlignCenter | Qt.TextWordWrap,
                       self.empty_text or '하중 곡선 없음 (곡선 측정을 하지 않은 시트)')
            return
        disp, force = self.curve
        area = QRectF(48, 14, self.width() - 64, self.height() - 52)
        xmax = max(5.0, max(disp) * 1.05)
        ymax = max(5.0, max(force) * 1.1)
        xstep = 5 if xmax <= 40 else 10
        ystep = 5 if ymax <= 40 else 10

        def px(d, f):
            return QPointF(area.left() + area.width() * d / xmax,
                           area.bottom() - area.height() * f / ymax)

        p.setFont(font_px(12))
        for f in range(0, int(ymax) + 1, ystep):
            p.setPen(QColor(LINE))
            p.drawLine(px(0, f), px(xmax, f))
            p.setPen(QColor(MUTED))
            p.drawText(QRectF(4, px(0, f).y() - 8, 38, 16), Qt.AlignRight | Qt.AlignVCenter,
                       str(f))
        for d in range(0, int(xmax) + 1, xstep):
            p.setPen(QColor(MUTED))
            p.drawText(QRectF(px(d, 0).x() - 20, area.bottom() + 4, 40, 16), Qt.AlignCenter,
                       str(d))
        p.drawText(QRectF(area.left(), area.bottom() + 20, area.width(), 18), Qt.AlignCenter,
                   '변위 (mm)  ·  세로축 힘 (N)')
        p.setPen(QPen(QColor(RED), 2.5))
        p.drawPolyline(QPolygonF([px(d, f) for d, f in zip(disp, force)]))
        p.setPen(QColor(TEXT))
        p.drawText(QPointF(area.left() + 8, area.top() + 14),
                   f'결함 중심 · 깊이 판정: {SIDE_TEXT.get(self.side, "알 수 없음")}')


class ResultView(QWidget):

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_StyledBackground, True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        self.empty = label('판정 대기 중', 16, MUTED)
        self.empty.setAlignment(Qt.AlignCenter)
        self.body = QWidget()
        grid = QGridLayout(self.body)
        grid.setHorizontalSpacing(18)
        self.values = {}
        for row, key in enumerate(['등급', '불량 유형', '위치', '등가 지름', '깊이', '표시', '두께', '비고']):
            grid.addWidget(label(key, 14, MUTED), row, 0)
            self.values[key] = label('', 15, TEXT, True)
            self.values[key].setWordWrap(True)
            grid.addWidget(self.values[key], row, 1)
        grid.setColumnStretch(1, 1)
        self.curve = LoadCurve()
        lay.addWidget(self.empty, 1)
        lay.addWidget(self.body)
        lay.addWidget(label('하중 곡선 (기공 중심)', 14, TEXT, True))
        lay.addWidget(self.curve, 1)
        self.set_result(None)

    def set_result(self, r):
        self.empty.setVisible(r is None)
        for w in (self.body, self.curve):
            w.setVisible(r is not None)
        self.layout().itemAt(2).widget().setVisible(r is not None)
        if r is None:
            return
        g = r['grade']
        v = self.values
        v['등급'].setText(f'{GRADE_TEXT[g]} ({GRADE_CODE[g]})')
        v['등급'].setStyleSheet(f'color:{GRADE_COLOR[g]};font-size:18px;font-weight:bold;')
        v['불량 유형'].setText(DEFECT_TEXT[r['defect_type']])
        has = r['defect_type'] != 0
        v['위치'].setText(f"({r['defect_x_mm']:.0f}, {r['defect_y_mm']:.0f}) mm" if has else '-')
        v['등가 지름'].setText(f"{r['defect_d_mm']:.0f} mm" if has else '-')
        v['깊이'].setText(f"{SIDE_TEXT[r['defect_side']]} (덮개층 약 {r['defect_depth_mm']:.0f} mm)"
                        if r['defect_type'] == 1 else '-')
        drawn = r.get('marks_drawn') or [DRAWN_PENDING] * len(r['marks'])
        final = any(t > 0 for t in r.get('step_times') or [])
        v['표시'].setText(', '.join(
            f'{MARK_TEXT[m[0]]} {m[3]:.0f} mm' + (DRAWN_TEXT.get(d, '') if final else '')
            for m, d in zip(r['marks'], drawn)) or '없음')
        t = np.asarray(r['thickness_map'], float)
        t = t[np.isfinite(t)]
        v['두께'].setText(f'중앙값 {np.median(t):.1f} mm · 범위 {t.min():.1f} ~ {t.max():.1f}'
                        + (f' ({len(t)}점)' if len(t) < len(r['thickness_map']) else '')
                        if len(t) else '-')
        note = r.get('note') or ''
        v['비고'].setText(note or '-')
        color = GRADE_COLOR[MANUAL] if note else TEXT
        v['비고'].setStyleSheet(f'color:{color};font-size:15px;font-weight:bold;')
        if g == MANUAL:
            empty = '하중 곡선 없음 (측정을 끝내지 못한 시트)'
        else:
            empty = '하중 곡선 없음\n기공이 의심될 때만 6단계에서 하중 곡선을 재요'
        self.curve.set_curve(r['curve'], r['defect_side'], empty)


class StepBar(QWidget):
    """소요시간 창의 가로 막대."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(12)
        self.setMinimumWidth(80)
        self.frac, self.color, self.faint = 0.0, BLUE, False

    def set_frac(self, frac, color=BLUE, faint=False):
        self.frac, self.color, self.faint = max(0.0, min(1.0, frac)), color, faint
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(PANEL2))
        p.drawRoundedRect(QRectF(0, 1, self.width(), 10), 3, 3)
        if self.frac > 0:
            c = QColor(self.color)
            if self.faint:
                c.setAlpha(120)
            p.setBrush(c)
            p.drawRoundedRect(QRectF(0, 1, max(4.0, self.width() * self.frac), 10), 3, 3)


class GradeTile(QFrame):

    def __init__(self, name, color):
        super().__init__()
        self.setObjectName('tile')
        self.setStyleSheet(f'QFrame#tile{{background:{PANEL};border:1px solid {LINE};'
                           f'border-radius:8px;}}')
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 8, 14, 8)
        lay.setSpacing(0)
        lay.addWidget(label(name, 13, color, True))
        self.value = label('0', 28, TEXT, True)
        lay.addWidget(self.value)

    def set_count(self, n):
        self.value.setText(str(n))
