"""공용 위젯: 상태등, 단계 칩, 누름 시트(121칸 타일) · 2D 히트맵 캔버스, 판정 결과, 등급 타일."""

import math

from PyQt5.QtCore import pyqtSignal, QElapsedTimer, QPointF, QRectF, Qt, QTimer
from PyQt5.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPen, QPixmap, QPolygonF
from PyQt5.QtWidgets import (
    QComboBox, QFrame, QGridLayout, QLabel, QSizePolicy, QSlider, QVBoxLayout, QWidget,
)

from .constants import (
    AMBER, BAR, BAR_CHIP, BAR_CHIP_TEXT, BG, BLUE, BLUE_DIM, BLUE_TEXT, DEFECT_TEXT, DENSE_GRID,
    DRAWN_OK, DRAWN_PENDING, DRAWN_SKIPPED, ERROR, ESTOP, FAIL, GRADE_CODE, GRADE_COLOR,
    GRADE_TEXT, GREEN, LINE, MANUAL, MARK_TEXT, MUTED, P_DONE, P_FAIL, P_MISS, P_NOW, P_NOW_LINE,
    P_NOW_PEAK, P_OK, P_REWORK, P_TODO, P_TODO_LINE, PANEL, PANEL2, PAUSED, READY, RED, RUNNING,
    SHEET_MM, STAGES, TEXT,
)
from .drawing import (
    cell_rect, font_px, HEAT_H, heat_rects, HEAT_W, outline_cells, paint_heat, paint_marks,
    paint_sheet, RELATIVE_THICK_MM, signed, tile_gap, view_to_sheet,
)
from .grid import (
    median, note_rest, parse_top, parse_voids, top_text, void_cells, void_strength,
)

DRAWN_TEXT = {DRAWN_OK: ' (그림)', DRAWN_SKIPPED: ' (미표시)'}
CELL_AT = {(r, c): (x, y) for r, c, x, y in DENSE_GRID}       # (행, 열) → 시트 좌표 (mm)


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


def cell_fill(cell, m, result, bad, voids):
    """
    누름 시트 칸 색. m = 그 칸의 점 (없으면 None), bad = 기공 칸 색, voids = 기공 칸.

    판정 전에는 '측정 완료'(청회색)만. 무른 정도는 판정(z)과 다를 수 있어 미리 칠하지 않습니다.
    """
    if m is None:
        return P_TODO
    if not m['ok']:
        return P_MISS
    if result is None:
        return P_DONE
    return bad if cell in voids else P_OK


class SheetCanvas(QWidget):
    """
    누름 시트(121칸 사각 타일)와 2D 히트맵. mode: 'press' · 'heat'.

    칸을 누르면 point_clicked((행, 열)). 정적인 그림(시트 · 칸 · 기호)은 한 장 들고 있다가
    refresh()가 불리면 다시 그리고, 지금 누르는 칸은 그 위에 따로 숨쉬게 그 둘레만 다시 그립니다.
    """

    point_clicked = pyqtSignal(object)
    PULSE_S = 1.2           # 지금 누르는 칸이 한 번 숨쉬는 시간 (초)
    PULSE_MS = 50           # 숨쉬기 다시 그리는 주기

    def __init__(self):
        super().__init__()
        self.mode = 'press'
        self.heat = None        # 'heat': ({(행, 열): 값}, 강성 / 두께) 또는 None
        self.placeholder = ''
        self.rec, self.live = None, False
        self.now = None         # 지금 누르는 칸 (행, 열). 메인 화면이 정합니다.
        self.selected = None    # 고른 칸 (행, 열)
        self.moving = False     # 셀이 작동 중: 지금 누르는 칸을 숨쉬게
        self._cache = None      # (크기, 정적인 그림 QPixmap)
        self.clock = QElapsedTimer()
        self.clock.start()
        self.pulse = QTimer(self)
        self.pulse.timeout.connect(self._pulse_update)
        self.setMinimumSize(280, 280)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setCursor(Qt.PointingHandCursor)

    def refresh(self):
        """값이 바뀌었을 때: 정적인 그림을 다시 그립니다."""
        self._cache = None
        self.update()

    def set_moving(self, moving):
        if moving != self.moving:
            self.moving = moving
            self.update()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._cache = None

    # ------------------------------------------------------------ 자리
    def _rects(self):
        """(전체, 시트) 사각형. 히트맵은 아래에 범례 자리가 있습니다."""
        if self.mode == 'heat':
            s = min(self.width() / HEAT_W, self.height() / HEAT_H)
            whole = QRectF((self.width() - HEAT_W * s) / 2, (self.height() - HEAT_H * s) / 2,
                           HEAT_W * s, HEAT_H * s)
            return whole, heat_rects(whole)[0]
        side = min(self.width(), self.height()) - 16
        r = QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)
        return r, r

    def _now_cell(self):
        return self.now if self.live and self.mode == 'press' else None

    def _now_rect(self, sheet, now):
        return cell_rect(sheet, *CELL_AT[now], tile_gap(sheet))

    # ------------------------------------------------------------ 마우스
    def mousePressEvent(self, e):
        if self.mode == 'heat' and not (self.heat and self.heat[0]):
            return
        _whole, sheet = self._rects()
        if not sheet.contains(e.pos()):
            return
        sx, sy = view_to_sheet((e.pos().x() - sheet.left()) / sheet.width(),
                               (e.pos().y() - sheet.top()) / sheet.height())
        best = min(CELL_AT, key=lambda k: math.hypot(CELL_AT[k][0] - sx, CELL_AT[k][1] - sy))
        x, y = CELL_AT[best]
        if abs(x - sx) <= 13 and abs(y - sy) <= 13:
            self.point_clicked.emit(best)

    # ------------------------------------------------------------ 그리기
    def paintEvent(self, _e):
        p = QPainter(self)
        size = (self.width(), self.height(), self.devicePixelRatioF())
        if self._cache is None or self._cache[0] != size:
            self._cache = (size, self._render(size[2]))
        p.drawPixmap(0, 0, self._cache[1])
        now = self._now_cell()
        if now is not None:
            p.setRenderHint(QPainter.Antialiasing)
            self._paint_now(p, self._now_rect(self._rects()[1], now))
        self._run_pulse(self.moving and now is not None)

    def _render(self, dpr):
        pm = QPixmap(int(self.width() * dpr), int(self.height() * dpr))
        pm.setDevicePixelRatio(dpr)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        whole, sheet = self._rects()
        if self.mode == 'heat':
            if not (self.heat and self.heat[0]):
                p.setPen(QColor(MUTED))
                p.setFont(font_px(18))
                p.drawText(QRectF(0, 0, self.width(), self.height()), Qt.AlignCenter,
                           self.placeholder)
            else:
                rec = self.rec or {}
                paint_heat(p, whole, self.heat[0], self.heat[1],
                           (rec.get('result') or {}).get('marks', []))
                self._paint_selected(p, sheet)
        else:
            self._paint_press(p, sheet)
        p.end()
        return pm

    def _paint_press(self, p, sheet):
        rec = self.rec or {}
        points, result = rec.get('points', {}), rec.get('result')
        k = sheet.width() / SHEET_MM
        gap = tile_gap(sheet)
        voids = void_cells(result) if result else set()
        grade = (result or {}).get('grade')
        bad = P_FAIL if grade == FAIL else P_REWORK
        now = self._now_cell()
        paint_sheet(p, sheet)
        for r, c, x, y in DENSE_GRID:
            if (r, c) == now:
                continue                        # 지금 누르는 칸은 paintEvent에서 따로 (숨쉼)
            m = points.get((r, c))
            fill = cell_fill((r, c), m, result, bad, voids)
            p.setPen(QPen(QColor(P_TODO_LINE), 1) if m is None else Qt.NoPen)
            p.setBrush(QColor(fill))
            p.drawRect(cell_rect(sheet, x, y, gap))
        if voids:                               # 기공 하나를 한 덩어리 테두리로
            outline_cells(p, sheet, voids, RED if grade == FAIL else AMBER, max(2.5, 2.6 * k))
        paint_marks(p, sheet, (result or {}).get('marks', []), k)
        self._paint_selected(p, sheet)

    def _paint_selected(self, p, sheet):
        if self.selected in CELL_AT:
            p.setPen(QPen(QColor(BLUE), 3))
            p.setBrush(Qt.NoBrush)
            p.drawRect(cell_rect(sheet, *CELL_AT[self.selected]).adjusted(1, 1, -1, -1))

    def _pulse_phase(self):
        """0 → 1로 PULSE_S초마다 되풀이."""
        return (self.clock.elapsed() / 1000.0 / self.PULSE_S) % 1.0

    def _paint_now(self, p, rect):
        """지금 누르는 칸: 작동 중이면 색이 밝은 하늘 ↔ 진한 파랑으로 숨쉬고, 테두리가 퍼집니다."""
        if not self.moving:
            p.setPen(QPen(QColor(P_NOW_LINE), 2.6))
            p.setBrush(QColor(P_NOW))
            p.drawRect(rect)
            return
        t = self._pulse_phase()
        wave = QColor(P_NOW_LINE)
        wave.setAlphaF(0.75 * (1.0 - t))
        grow = rect.width() * 0.45 * t
        p.setPen(QPen(wave, 3.0))
        p.setBrush(Qt.NoBrush)
        p.drawRect(rect.adjusted(-grow, -grow, grow, grow))
        s = 0.5 - 0.5 * math.cos(2 * math.pi * t)          # 0 → 1 → 0
        a, b = QColor(P_NOW), QColor(P_NOW_PEAK)
        p.setPen(QPen(QColor(P_NOW_LINE), 2.6 + 1.2 * s))
        p.setBrush(QColor.fromRgbF(a.redF() + (b.redF() - a.redF()) * s,
                                   a.greenF() + (b.greenF() - a.greenF()) * s,
                                   a.blueF() + (b.blueF() - a.blueF()) * s))
        p.drawRect(rect)

    def _pulse_update(self):
        """숨쉬는 칸 둘레만 다시 그립니다 (시트 전체를 25번 / 초 다시 그리지 않음)."""
        now = self._now_cell()
        if now is None:
            self.update()
            return
        rect = self._now_rect(self._rects()[1], now)
        m = rect.width() * 0.5 + 4
        self.update(rect.adjusted(-m, -m, m, m).toAlignedRect())

    def _run_pulse(self, on):
        if on and not self.pulse.isActive():
            self.pulse.start(self.PULSE_MS)
        elif not on and self.pulse.isActive():
            self.pulse.stop()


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
            self.anim.start(50)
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


def thickness_summary(points):
    """판정 결과의 두께 줄: 121점 두께 (판 높이가 없으면 상대값이라 중앙값 대비로)."""
    z = [m['contact_z_mm'] for m in points.values()
         if m['ok'] and math.isfinite(m['contact_z_mm'])]
    if not z:
        return '-'
    med = median(z)
    if max(abs(v) for v in z) < RELATIVE_THICK_MM:      # board_z_mm 없음: 첫 점 대비 상대값
        return f'중앙값 대비 {signed(min(z) - med)} ~ {signed(max(z) - med)} mm ({len(z)}점)'
    return f'중앙값 {med:.1f} mm · 범위 {min(z):.1f} ~ {max(z):.1f} ({len(z)}점)'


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
        for row, key in enumerate(['등급', '불량 유형', '기공', '표시', '측정', '두께', '비고']):
            grid.addWidget(label(key, 18, MUTED), row, 0)
            self.values[key] = label('', 20, TEXT, True)
            self.values[key].setWordWrap(True)
            grid.addWidget(self.values[key], row, 1)
        grid.setColumnStretch(1, 1)
        lay.addWidget(self.empty, 1)
        lay.addWidget(self.body)
        lay.addStretch()        # 판정이 나오면 표를 위쪽에 붙입니다
        self.set_result(None)

    def set_result(self, rec):
        """시트 기록 rec의 판정을 보여 줍니다 (rec가 없거나 판정 전이면 '판정 대기 중')."""
        r = rec['result'] if rec else None
        self.empty.setVisible(r is None)
        self.body.setVisible(r is not None)
        if r is None:
            return
        g = r['grade']
        v = self.values
        v['등급'].setText(f'{GRADE_TEXT[g]} ({GRADE_CODE[g]})')
        v['등급'].setStyleSheet(f'color:{GRADE_COLOR[g]};font-size:24px;font-weight:bold;')
        v['불량 유형'].setText(DEFECT_TEXT[r['defect_type']])
        voids, top = parse_voids(r), parse_top(r)
        lines = [f"{'큰' if d['large'] else '작은'} 기공 ({d['x']:.0f}, {d['y']:.0f}) mm · "
                 f"{len(d['numbers'])}점 · {void_strength(d)}" for d in voids]
        if not voids:
            small = f'<span style="font-size:16px;font-weight:normal;color:{MUTED}">'
            lines = ['없음'] + ([f'{small}{top_text(top)}</span>'] if top else [])
        v['기공'].setText('<br>'.join(lines))
        drawn = r.get('marks_drawn') or [DRAWN_PENDING] * len(r['marks'])
        final = any(t > 0 for t in r.get('step_times') or [])
        v['표시'].setText(', '.join(
            f'{MARK_TEXT[m[0]]} {m[3]:.0f} mm' + (DRAWN_TEXT.get(d, '') if final else '')
            for m, d in zip(r['marks'], drawn)) or '없음')
        points = rec.get('points', {})
        good = sum(1 for m in points.values() if m['ok'])
        v['측정'].setText(f'{good} / {len(DENSE_GRID)}점'
                        + (f' (실패 {len(points) - good}점)' if len(points) > good else ''))
        v['두께'].setText(thickness_summary(points))
        note = note_rest(r.get('note') or '')
        v['비고'].setText(note or '-')
        v['비고'].setStyleSheet(f'color:{GRADE_COLOR[MANUAL] if note else TEXT};font-size:20px;'
                              'font-weight:bold;')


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


class JointSlider(QSlider):
    """
    수동 조작 관절 슬라이더 (0.1° 단위). 손잡이를 끌어 놓을 때만 로봇을 움직입니다 (main_page).

    마우스 휠 · 키보드 · 홈을 눌러 건너뛰기로는 값이 바뀌지 않게 막습니다 (실수로 움직이지 않게).
    """

    def __init__(self, lo_deg, hi_deg):
        super().__init__(Qt.Horizontal)
        self.setRange(round(lo_deg * 10), round(hi_deg * 10))
        self.setFocusPolicy(Qt.NoFocus)
        self.setPageStep(0)
        self.setSingleStep(0)
        self.setMinimumHeight(34)

    def wheelEvent(self, e):
        e.ignore()


class ArrowCombo(QComboBox):
    """QComboBox + 오른쪽 칸에 직접 그린 ▼ (스타일시트로는 화살표 그림이 없어서). 12-18."""

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor('#1D4ED8' if self.isEnabled() else '#9FB6DA'))
        cx, cy = self.width() - 15, self.height() / 2 + 1
        p.drawPolygon(QPolygonF([QPointF(cx - 6, cy - 3), QPointF(cx + 6, cy - 3),
                                 QPointF(cx, cy + 4)]))
        p.end()
