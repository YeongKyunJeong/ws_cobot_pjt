"""공용 위젯: 상태등, 단계 칩, 누름 시트(파스텔) 캔버스, 판정 결과, 등급 타일."""

import math

import numpy as np

from PyQt5.QtCore import pyqtSignal, QElapsedTimer, QPointF, QRectF, Qt, QTimer
from PyQt5.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPen, QPixmap, QPolygonF
from PyQt5.QtWidgets import QFrame, QGridLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from .constants import (
    AMBER, BAR, BAR_CHIP, BAR_CHIP_TEXT,
    BG, BLUE, BLUE_DIM, BLUE_TEXT, CHECK9, DEFECT_TEXT, DRAWN_OK, DRAWN_PENDING,
    DRAWN_SKIPPED, ERROR, ESTOP, FAIL, GRADE_CODE, GRADE_COLOR, GRADE_TEXT, GREEN, LINE, MANUAL,
    MARK_TEXT, MUTED, nearest_point, P_ANOMALY, P_DONE, P_DONE_TEXT, P_FAIL, P_MISS, P_NOW,
    P_NOW_LINE, P_NOW_PEAK, P_OK, P_REWORK, P_RING,
    P_SHEET, P_SHEET_LINE, P_SUSPECT, P_TEXT, P_TODO, P_TODO_TEXT, PANEL, PANEL2, PASS, PAUSED,
    POINTS, READY,
    RED, RUNNING, SHEET_MM, STAGES, TEXT, to_sheet, VIOLET,
)
from .drawing import (
    draw_mark, flagged_points, font_px, paint_heat3d, RELATIVE_THICK_MM, VIEW3D_DEFAULT,
    view_frac, view_to_sheet,
)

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
    """
    누름 시트(파스텔)를 직접 그리거나, 2D 히트맵 그림 · 3D 히트맵 곡면을 띄웁니다.

    mode: 'press' · 'image'(2D) · '3d'. 점을 누르면 point_clicked(키). 키는 PRESS27이면 점 번호
    (0부터, int), CHECK9이면 이름표 (예: '11-3' = 11번 점 둘레에서 셋째로 누른 점, str).
    3D에서는 끌어서 돌리고, 두 번 누르면 처음 각도로 돌아갑니다 (점 고르기 없음).
    """

    point_clicked = pyqtSignal(object)
    PICK_CHECK_MM = 9.0     # CHECK9 점은 이 거리 안을 누르면 고름 (27점은 12 mm)
    PULSE_S = 1.2           # 측정 중인 점이 한 번 숨쉬는 시간 (초)

    def __init__(self):
        super().__init__()
        self.mode = 'press'
        self.image = None
        self.heat = None        # 3D: (27점 값, 강성 / 두께)
        self.placeholder = ''
        self.rec, self.live = None, False
        self.now_idx = None     # PRESS27 중 지금 누르는 점 (0부터). 메인 화면이 정합니다.
        self.now_check9 = None  # CHECK9 중 지금 누르는 점 (x, y, 이름표). 메인 화면이 정합니다.
        self.current, self.selected = None, None
        self.az, self.el = VIEW3D_DEFAULT
        self._drag = None       # 3D 돌리기: (누른 위치, 그때 az, el, 움직였나)
        self.moving = False     # 셀이 작동 중: 지금 누르는 점을 깜빡이게
        self._pulsing = False   # 이번에 그린 화면에 깜빡일 점이 있었나
        self.clock = QElapsedTimer()
        self.clock.start()
        self.pulse = QTimer(self)
        self.pulse.timeout.connect(self.update)
        self.setMinimumSize(280, 280)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setCursor(Qt.PointingHandCursor)

    def set_moving(self, moving):
        if moving != self.moving:
            self.moving = moving
            self.update()

    def _pulse_phase(self):
        """0 → 1로 PULSE_S초마다 되풀이 (깜빡임 · 물결 위치)."""
        return (self.clock.elapsed() / 1000.0 / self.PULSE_S) % 1.0

    def _now_style(self, p, c, r):
        """지금 누르는 점: 작동 중이면 색이 밝은 하늘 ↔ 진한 파랑으로 숨쉬고, 둘레로 물결이 퍼집니다."""
        if not self.moving:
            p.setPen(QPen(QColor(P_NOW_LINE), 2.6))
            p.setBrush(QColor(P_NOW))
            return
        t = self._pulse_phase()
        wave = QColor(P_NOW_LINE)
        wave.setAlphaF(0.75 * (1.0 - t))
        p.setPen(QPen(wave, 3.0))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(c, r * (1.0 + 0.9 * t), r * (1.0 + 0.9 * t))
        s = 0.5 - 0.5 * math.cos(2 * math.pi * t)          # 0 → 1 → 0
        a, b = QColor(P_NOW), QColor(P_NOW_PEAK)
        fill = QColor.fromRgbF(a.redF() + (b.redF() - a.redF()) * s,
                               a.greenF() + (b.greenF() - a.greenF()) * s,
                               a.blueF() + (b.blueF() - a.blueF()) * s)
        p.setPen(QPen(QColor(P_NOW_LINE), 2.6 + 1.2 * s))
        p.setBrush(fill)

    def find_extra(self, key):
        """이름표(str)에 맞는 CHECK9 점 dict, 없으면 None."""
        if not isinstance(key, str):
            return None
        return next((e for e in (self.rec or {}).get('extras', []) if e['label'] == key), None)

    def _rects(self):
        if self.mode == 'image':
            s = min(self.width() / 900, self.height() / 1020)
            ox, oy = (self.width() - 900 * s) / 2, (self.height() - 1020 * s) / 2
            return QRectF(ox, oy, 900 * s, 1020 * s), QRectF(ox, oy, 900 * s, 900 * s)
        side = min(self.width(), self.height()) - 16
        r = QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)
        return r, r

    def to_px(self, sheet, x, y):
        """시트 좌표 (mm) → 화면 픽셀."""
        u, v = view_frac(x, y)
        return QPointF(sheet.left() + u * sheet.width(), sheet.top() + v * sheet.height())

    def robot_px(self, sheet, x, y):
        """로봇 베이스 좌표 (mm, ROS 메시지 그대로) → 화면 픽셀."""
        return self.to_px(sheet, *to_sheet(x, y))

    def mousePressEvent(self, e):
        if self.mode == '3d':
            if self.heat is not None:
                self._drag = (e.pos(), self.az, self.el, False)
            return
        if self.mode == 'image' and self.image is None:
            return
        _all, sheet = self._rects()
        if not sheet.contains(e.pos()):
            return
        sx, sy = view_to_sheet((e.pos().x() - sheet.left()) / sheet.width(),
                               (e.pos().y() - sheet.top()) / sheet.height())
        key = self._pick(sx, sy)
        if key is not None:
            self.point_clicked.emit(key)

    def _pick(self, sx, sy):
        """시트 좌표 (mm)에서 가장 가까운 점의 키. 누름 시트에서만 CHECK9 점도 고릅니다."""
        best, dist = None, math.inf
        idx = nearest_point(sx, sy)
        if idx is not None:
            best, dist = idx, math.hypot(POINTS[idx][0] - sx, POINTS[idx][1] - sy)
        if self.mode == 'press':
            for e in (self.rec or {}).get('extras', []):
                ex, ey = to_sheet(e['x_mm'], e['y_mm'])
                d = math.hypot(ex - sx, ey - sy)
                if d <= self.PICK_CHECK_MM and d < dist:
                    best, dist = e['label'], d
        return best

    def mouseMoveEvent(self, e):
        if self._drag is None:
            return
        start, az, el, moved = self._drag
        dx, dy = e.pos().x() - start.x(), e.pos().y() - start.y()
        moved = moved or abs(dx) + abs(dy) > 4
        self._drag = (start, az, el, moved)
        if moved:
            self.az = az - dx * 0.01
            self.el = min(math.radians(90.0), max(math.radians(8.0), el + dy * 0.01))
            self.update()

    def mouseReleaseEvent(self, _e):
        self._drag = None

    def mouseDoubleClickEvent(self, _e):
        if self.mode == '3d':
            self.az, self.el = VIEW3D_DEFAULT
            self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        whole, sheet = self._rects()
        k = sheet.width() / SHEET_MM
        if self.mode != 'press':
            self._run_pulse(False)      # 깜빡임은 누름 시트에서만
        if self.mode == '3d':
            if self.heat is None:
                p.setPen(QColor(MUTED))
                p.setFont(font_px(18))
                p.drawText(self.rect(), Qt.AlignCenter, self.placeholder)
                return
            sel = self.selected if isinstance(self.selected, int) else None
            paint_heat3d(p, QRectF(self.rect()).adjusted(8, 8, -8, -8), *self.heat,
                         self.az, self.el, sel)
            return
        if self.mode == 'image':
            if self.image is None:
                p.setPen(QColor(MUTED))
                p.setFont(font_px(18))
                p.drawText(self.rect(), Qt.AlignCenter, self.placeholder)
                return
            p.drawImage(whole, self.image)
        else:
            self._paint_press(p, sheet, k)
            self._run_pulse(self._pulsing)
        extra = self.find_extra(self.selected)
        if isinstance(self.selected, int):
            x, y, _e = POINTS[self.selected]
            p.setPen(QPen(QColor(BLUE), 3))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(self.to_px(sheet, x, y), 16 * k, 16 * k)
        elif extra is not None:
            p.setPen(QPen(QColor(BLUE), 3))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(self.robot_px(sheet, extra['x_mm'], extra['y_mm']), 10 * k, 10 * k)

    def _run_pulse(self, on):
        """깜빡일 점이 있을 때만 40 ms마다 다시 그립니다."""
        if on and not self.pulse.isActive():
            self.pulse.start(40)
        elif not on and self.pulse.isActive():
            self.pulse.stop()

    @staticmethod
    def _fill(i, result, flagged):
        """판정 결과가 오면 문제 구역의 점(flagged_points)만 등급 색으로 바꿉니다."""
        if i in flagged:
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
        flagged = flagged_points(result, rec.get('extras', []))
        current = self.current if self.live else None      # 로봇 좌표
        now_idx = self.now_idx if self.live else None
        now_check9 = self.now_check9 if self.live else None
        if now_idx is not None or now_check9 is not None:
            current = None          # /inspection/point는 다 잰 점: 다음 점이 지금 누르는 점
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
                self._now_style(p, c, r)
            elif i in measured:
                p.setPen(QPen(QColor(P_RING), 1.3))
                if not measured[i]['ok']:
                    fill = P_MISS
                elif result is None:            # 판정 전: 측정 완료 (아직 정상이라고 할 수 없음)
                    found = rec.get('check9', {}).get(i + 1)
                    if found in ('이상', '작은 기공'):
                        fill, text_color = P_ANOMALY, P_DONE_TEXT
                    elif found in ('의심', '애매'):
                        fill = P_SUSPECT
                    else:
                        fill, text_color = P_DONE, P_DONE_TEXT
                else:
                    fill = self._fill(i, result, flagged)
                p.setBrush(QColor(fill))
            else:
                p.setPen(QPen(QColor(P_RING), 1.3, Qt.DashLine))
                p.setBrush(QColor(P_TODO))
                text_color = P_TODO_TEXT
            p.drawEllipse(c, r, r)
            p.setPen(QColor(text_color))
            p.drawText(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r), Qt.AlignCenter, str(i + 1))
        for e in rec.get('extras', []):
            c = self.robot_px(sheet, e['x_mm'], e['y_mm'])
            color = QColor(VIOLET if not e['ok'] else '#C2410C')   # 측정 실패는 보라
            if e['kind'] == CHECK9:
                p.setPen(QPen(color, 2.2))
                p.drawLine(QPointF(c.x() - 6 * k, c.y()), QPointF(c.x() + 6 * k, c.y()))
                p.drawLine(QPointF(c.x(), c.y() - 6 * k), QPointF(c.x(), c.y() + 6 * k))
            else:
                p.setPen(QPen(color, 2))
                p.setBrush(Qt.NoBrush)
                p.drawEllipse(c, 6 * k, 6 * k)
        if current is not None and now_idx is None:        # CHECK9 등: 고리만 숨쉼
            c = self.robot_px(sheet, *current)
            if self.moving:
                t = self._pulse_phase()
                wave = QColor(P_NOW_LINE)
                wave.setAlphaF(0.75 * (1.0 - t))
                p.setPen(QPen(wave, 3))
                p.setBrush(Qt.NoBrush)
                p.drawEllipse(c, 11 * k * (1.0 + 0.9 * t), 11 * k * (1.0 + 0.9 * t))
            p.setPen(QPen(QColor(P_NOW_LINE), 3))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(c, 11 * k, 11 * k)
        if now_check9 is not None:          # 지금 누르는 CHECK9 점 (아직 값 없음)
            c = self.robot_px(sheet, now_check9[0], now_check9[1])
            self._now_style(p, c, 8 * k)
            p.drawEllipse(c, 8 * k, 8 * k)
        self._pulsing = self.moving and (now_idx is not None or current is not None
                                         or now_check9 is not None)
        for symbol, x, y, size in (result or {}).get('marks', []):   # 펜으로 그릴 표시 (실제 크기)
            c = self.robot_px(sheet, x, y)
            draw_mark(p, symbol, c.x(), c.y(), size * k, width=max(2.5, 3 * k))
        p.setFont(font_px(7.5 * k, True))
        tags = [(e['x_mm'], e['y_mm'], e['label']) for e in rec.get('extras', [])]
        if now_check9 is not None and not any(t[2] == now_check9[2] for t in tags):
            tags.append(now_check9)
        for x, y, tag in tags:      # 이름표 (n-1 ~ n-8, 누른 순서). 기호에 가리지 않게 맨 위
            c = self.robot_px(sheet, x, y)
            box = QRectF(c.x() - 15 * k, c.y() + 5.5 * k, 30 * k, 8.5 * k)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, 190))
            p.drawRoundedRect(box.adjusted(5 * k, 0, -5 * k, 0), 2, 2)
            p.setPen(QColor('#7C2D12'))
            p.drawText(box, Qt.AlignCenter, tag)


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
    """윗줄 단계 칩. 진행 중인 단계 오른쪽에 다음 단계로 흐르는 화살표(›››)를 그립니다."""

    GAP = 40            # 칩 사이 (화살표 자리)
    CYCLE = 1.1         # 화살표가 한 번 흐르는 시간 (초)

    def __init__(self):
        super().__init__()
        self.step, self.state = 0, READY
        self.clock = QElapsedTimer()
        self.clock.start()
        self.anim = QTimer(self)
        self.anim.timeout.connect(self.update)
        self.setMinimumHeight(40)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_step(self, step, state):
        self.step, self.state = step, state
        moving = bool(step) and state == RUNNING
        if moving and not self.anim.isActive():
            self.anim.start(40)
        elif not moving:
            self.anim.stop()
        self.update()

    def _chevrons(self, p, cx, cy, color, phase=None, alpha=0.2):
        """가운데 (cx, cy)에 › 세 개. phase(0~1)가 있으면 왼쪽에서 오른쪽으로 밝기가 흐릅니다."""
        h, step = 14.0, 9.0
        for k in range(3):
            x = cx + (k - 1) * step
            c = QColor(color)
            if phase is None:
                c.setAlphaF(alpha)
            else:
                d = (phase * 4.0 - k) % 4.0          # 0 근처면 밝게, 흐르면서 어두워짐
                c.setAlphaF(0.3 + 0.7 * max(0.0, 1.0 - d / 1.6))
            p.setPen(QPen(c, 3.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.drawPolyline(QPolygonF([QPointF(x - 3.5, cy - h / 2), QPointF(x + 3.5, cy),
                                      QPointF(x - 3.5, cy + h / 2)]))

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        gap, n = self.GAP, len(STAGES)
        w = (self.width() - gap * (n - 1)) / n
        now_color = {PAUSED: AMBER, ERROR: RED, ESTOP: RED}.get(self.state, '#FFFFFF')
        phase = (self.clock.elapsed() / 1000.0 / self.CYCLE) % 1.0
        cy = self.height() / 2
        p.setFont(font_px(14, True))
        for i, (name, a, b) in enumerate(STAGES):
            r = QRectF(i * (w + gap), 2, w, self.height() - 4)
            now = bool(self.step) and a <= self.step <= b
            if now:
                fg = QColor({AMBER: '#1A1200', '#FFFFFF': BAR}.get(now_color, '#FFFFFF'))
                fill = QColor(now_color)
            elif self.step and self.step > b:
                fill, fg = QColor(BLUE_DIM), QColor(BLUE_TEXT)
            else:
                fill, fg = QColor(BAR_CHIP), QColor(BAR_CHIP_TEXT)
            p.setPen(Qt.NoPen)
            p.setBrush(fill)
            p.drawRoundedRect(r, 7, 7)
            if now and self.state == RUNNING:    # 진행 중: 칩 안에 밝은 띠가 왼쪽 → 오른쪽으로 지나감
                band = QLinearGradient(r.left() + (phase * 1.6 - 0.3) * r.width(), 0,
                                       r.left() + (phase * 1.6 - 0.05) * r.width(), 0)
                band.setColorAt(0.0, QColor(59, 130, 246, 0))
                band.setColorAt(0.5, QColor(59, 130, 246, 70))
                band.setColorAt(1.0, QColor(59, 130, 246, 0))
                p.setBrush(band)
                p.drawRoundedRect(r, 7, 7)
            p.setPen(fg)
            p.drawText(r, Qt.AlignCenter, name)
            if now and i == n - 1 and self.state == RUNNING:   # 마지막 단계: 칩 안 오른쪽에
                self._chevrons(p, r.right() - 26, cy, BAR, phase)
            if i < n - 1:
                gx = r.right() + gap / 2
                if now:
                    self._chevrons(p, gx, cy, now_color,      # 멈춤 · 오류: 움직이지 않고 진하게
                                   phase if self.state == RUNNING else None, 0.9)
                else:
                    self._chevrons(p, gx, cy, BAR_CHIP_TEXT)


class ResultView(QWidget):

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_StyledBackground, True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        self.empty = label('판정 대기 중', 20, MUTED)
        self.empty.setAlignment(Qt.AlignCenter)
        self.body = QWidget()
        grid = QGridLayout(self.body)
        grid.setHorizontalSpacing(28)
        grid.setVerticalSpacing(16)
        self.values = {}
        # 기공 지름 · 깊이(위/아래)는 재지 않으므로 (defect_d_mm · defect_depth_mm = NaN) 칸을 두지 않습니다
        for row, key in enumerate(['등급', '불량 유형', '위치', '표시', '두께', '비고']):
            grid.addWidget(label(key, 18, MUTED), row, 0)
            self.values[key] = label('', 20, TEXT, True)
            self.values[key].setWordWrap(True)
            grid.addWidget(self.values[key], row, 1)
        grid.setColumnStretch(1, 1)
        lay.addWidget(self.empty, 1)
        lay.addWidget(self.body)
        lay.addStretch()        # 판정이 나오면 표를 위쪽에 붙입니다
        self.set_result(None)

    def set_result(self, r):
        self.empty.setVisible(r is None)
        self.body.setVisible(r is not None)
        if r is None:
            return
        g = r['grade']
        v = self.values
        v['등급'].setText(f'{GRADE_TEXT[g]} ({GRADE_CODE[g]})')
        v['등급'].setStyleSheet(f'color:{GRADE_COLOR[g]};font-size:24px;font-weight:bold;')
        v['불량 유형'].setText(DEFECT_TEXT[r['defect_type']])
        has = (r['defect_type'] != 0 and math.isfinite(r['defect_x_mm'])
               and math.isfinite(r['defect_y_mm']))
        v['위치'].setText(f"({r['defect_x_mm']:.0f}, {r['defect_y_mm']:.0f}) mm" if has else '-')
        drawn = r.get('marks_drawn') or [DRAWN_PENDING] * len(r['marks'])
        final = any(t > 0 for t in r.get('step_times') or [])
        v['표시'].setText(', '.join(
            f'{MARK_TEXT[m[0]]} {m[3]:.0f} mm' + (DRAWN_TEXT.get(d, '') if final else '')
            for m, d in zip(r['marks'], drawn)) or '없음')
        t = np.asarray(r['thickness_map'], float)
        t = t[np.isfinite(t)]
        rel = len(t) and np.abs(t).max() < RELATIVE_THICK_MM     # board_z_mm 없음: 상대값
        v['두께'].setText((f'중앙값 대비 {t.min():+.1f} ~ {t.max():+.1f} mm' if rel else
                         f'중앙값 {np.median(t):.1f} mm · 범위 {t.min():.1f} ~ {t.max():.1f}')
                        + (f' ({len(t)}점)' if len(t) < len(r['thickness_map']) else '')
                        if len(t) else '-')
        note = r.get('note') or ''
        v['비고'].setText(note or '-')
        color = GRADE_COLOR[MANUAL] if note else TEXT
        v['비고'].setStyleSheet(f'color:{color};font-size:20px;font-weight:bold;')


class StepBar(QWidget):
    """소요시간 창의 가로 막대."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(12)
        self.setMinimumWidth(80)
        self.frac, self.color, self.faint = 0.0, BLUE, False

    def set_frac(self, frac, color=BLUE, faint=False):
        if not math.isfinite(frac):         # NaN · inf는 min/max를 거치면 1.0(가득)이 되므로 비움
            frac = 0.0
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
        lay.addWidget(label(name, 15, color, True))
        self.value = label('0', 32, TEXT, True)
        lay.addWidget(self.value)

    def set_count(self, n):
        self.value.setText(str(n))
