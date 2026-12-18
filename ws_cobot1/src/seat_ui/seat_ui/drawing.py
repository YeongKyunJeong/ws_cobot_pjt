"""화면 방향 변환, 121칸 타일 그리기, 2D 히트맵 (화면 · 기록용 그림), 그리기 도우미."""

import math

import numpy as np

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QImage, QLinearGradient, QPainter, QPen, QPolygonF

from .constants import (
    DENSE_GRID, DENSE_STEP_MM, HEAT_STIFF_PCT, HEAT_THICK_MM, MARK_O, MARK_TRI, P_SHEET,
    P_SHEET_LINE, SHEET_MM, STIFFNESS, to_sheet, VIEW_FLIP_X, VIEW_FLIP_Y, VIEW_ROTATE_CCW,
)

HALF = DENSE_STEP_MM / 2       # 칸 반 폭 (mm): 점 가운데에서 ±12 mm
HEAT_NONE = '#DADFE6'           # 히트맵: 아직 안 잰 칸 · 측정 실패 칸
MARK_COLOR = '#8A12B5'          # 펜으로 그릴 기호


def view_frac(x, y):
    """
    시트 좌표 (mm) → 화면 비율 (0~1, 왼쪽 위가 0). numpy 배열도 됩니다.

    VIEW_FLIP_X/Y를 따른 뒤 VIEW_ROTATE_CCW면 반시계로 90도 돌립니다 (오른쪽 → 위, 위 → 왼쪽).
    누름 시트, 2D 히트맵, 3D 히트맵, 웹 맵이 모두 이 방향을 씁니다.
    """
    u, v = x / SHEET_MM, 1.0 - y / SHEET_MM
    u, v = (1.0 - u if VIEW_FLIP_X else u), (1.0 - v if VIEW_FLIP_Y else v)
    return (v, 1.0 - u) if VIEW_ROTATE_CCW else (u, v)


def view_to_sheet(u, v):
    """view_frac의 반대: 화면 비율 → 시트 좌표 (mm). numpy 배열도 됩니다."""
    if VIEW_ROTATE_CCW:
        u, v = 1.0 - v, u
    u, v = (1.0 - u if VIEW_FLIP_X else u), (1.0 - v if VIEW_FLIP_Y else v)
    return u * SHEET_MM, (1.0 - v) * SHEET_MM


def to_px(sheet, x, y):
    """시트 좌표 (mm) → sheet(화면 사각형) 안의 픽셀."""
    u, v = view_frac(x, y)
    return QPointF(sheet.left() + u * sheet.width(), sheet.top() + v * sheet.height())


def cell_rect(sheet, x, y, gap=0.0):
    """점 가운데 (시트 mm)의 칸 (±12 mm) → 화면 사각형. gap = 칸 사이를 띄울 픽셀."""
    a, b = to_px(sheet, x - HALF, y - HALF), to_px(sheet, x + HALF, y + HALF)
    r = QRectF(QPointF(min(a.x(), b.x()), min(a.y(), b.y())),
               QPointF(max(a.x(), b.x()), max(a.y(), b.y())))
    return r.adjusted(gap / 2, gap / 2, -gap / 2, -gap / 2)


def tile_gap(sheet):
    return max(1.0, sheet.width() * 0.004)


def paint_sheet(p, sheet):
    """시트 바탕 (폼 색, 둥근 모서리)."""
    p.setPen(QPen(QColor(P_SHEET_LINE), 2))
    p.setBrush(QColor(P_SHEET))
    p.drawRoundedRect(sheet, 4, 4)


def outline_cells(p, sheet, cells, color, width):
    """칸 묶음의 바깥 테두리만 (안쪽 경계는 안 그림): 기공 하나가 한 덩어리로 보이게."""
    pen = QPen(QColor(color), width)
    pen.setCapStyle(Qt.SquareCap)
    p.setPen(pen)
    pos = {(r, c): (x, y) for r, c, x, y in DENSE_GRID}
    for r, c in cells:
        x, y = pos[(r, c)]
        for (dr, dc), (x0, y0, x1, y1) in (
                ((0, -1), (x - HALF, y - HALF, x - HALF, y + HALF)),
                ((0, 1), (x + HALF, y - HALF, x + HALF, y + HALF)),
                ((-1, 0), (x - HALF, y - HALF, x + HALF, y - HALF)),
                ((1, 0), (x - HALF, y + HALF, x + HALF, y + HALF))):
            if (r + dr, c + dc) not in cells:
                p.drawLine(to_px(sheet, x0, y0), to_px(sheet, x1, y1))


def draw_mark(p, symbol, cx, cy, size, color=MARK_COLOR, width=3.0):
    pen = QPen(QColor(color), width)
    pen.setCapStyle(Qt.RoundCap)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    h = size / 2
    if symbol == MARK_O:
        p.drawEllipse(QPointF(cx, cy), h, h)
    elif symbol == MARK_TRI:                   # (cx, cy) = 무게중심
        r3 = math.sqrt(3)
        p.drawPolygon(QPolygonF([QPointF(cx, cy - size / r3),
                                 QPointF(cx - h, cy + size / (2 * r3)),
                                 QPointF(cx + h, cy + size / (2 * r3))]))
    else:
        p.drawLine(QPointF(cx - h, cy - h), QPointF(cx + h, cy + h))
        p.drawLine(QPointF(cx - h, cy + h), QPointF(cx + h, cy - h))


def paint_marks(p, sheet, marks, k):
    """펜으로 그릴 기호 (실제 크기). marks = [(기호, 로봇 x, 로봇 y, 크기 mm)]. k = 픽셀 / mm."""
    for symbol, x, y, size in marks:
        c = to_px(sheet, *to_sheet(x, y))
        draw_mark(p, symbol, c.x(), c.y(), size * k, width=max(2.5, 3 * k))


def font_px(size, bold=False):
    f = QFont()
    f.setPixelSize(max(1, int(size)))
    f.setBold(bold)
    return f


# ---------------------------------------------------------------- 히트맵 색
_BLUE = np.array([60, 135, 190.0])
_WHITE = np.array([247, 246, 244.0])
_RED = np.array([215, 55, 45.0])


def to_score(value, kind):
    """히트맵 값 → 색 점수 -1 (파랑) ~ +1 (빨강). 강성은 무를수록 +, 두께는 두꺼울수록 +."""
    s = -np.asarray(value, float) / HEAT_STIFF_PCT if kind == STIFFNESS else \
        np.asarray(value, float) / HEAT_THICK_MM
    return np.clip(s, -1.0, 1.0)


def _rgb(score):
    f = np.asarray(score, float)[..., None]
    return np.where(f < 0, _WHITE + (_BLUE - _WHITE) * -f, _WHITE + (_RED - _WHITE) * f)


def heat_color(value, kind):
    return QColor(*(int(round(c)) for c in _rgb(to_score(value, kind))))


def legend_text(kind):
    if kind == STIFFNESS:
        return (f'+{HEAT_STIFF_PCT:g}% 단단', f'-{HEAT_STIFF_PCT:g}% 무름',
                '강성 (최대 힘 ÷ 누른 깊이, 테두리 · 안쪽 묶음 중앙값 대비 %)')
    return (f'-{HEAT_THICK_MM:g} mm 얇음', f'+{HEAT_THICK_MM:g} mm 두꺼움', '두께 (시트 중앙값 대비)')


RELATIVE_THICK_MM = 20.0     # 두께가 이보다 작으면 상대값 (검사 노드에 board_z_mm 없음)


def signed(value, digits=1):
    """부호 붙인 글자 (+1.2 / -0.4). 반올림해서 0이 되면 '-0.0' 대신 '0.0'."""
    r = round(value, digits)
    if r == 0:
        return f'{0:.{digits}f}'
    return f'{r:+.{digits}f}'


def thick_text(value, unit=''):
    """두께 글자. 판 높이(board_z_mm)가 없으면 검사 노드가 상대 두께(그 시트 첫 점 대비)를 보냅니다."""
    if not math.isfinite(value):
        return '-'
    if abs(value) < RELATIVE_THICK_MM:
        return signed(value) + unit
    return f'{value:.1f}{unit}'


def draw_legend(p, rect, kind, note=''):
    """범례: rect 안에 색 막대와 글자."""
    w = rect.width()
    bar = QRectF(rect.left() + w * 0.25, rect.top(), w * 0.5, rect.height() * 0.25)
    grad = QLinearGradient(bar.left(), 0, bar.right(), 0)
    grad.setColorAt(0, QColor(*_BLUE.astype(int)))
    grad.setColorAt(0.5, QColor(*_WHITE.astype(int)))
    grad.setColorAt(1, QColor(*_RED.astype(int)))
    p.setPen(Qt.NoPen)
    p.setBrush(grad)
    p.drawRect(bar)
    left, right, title = legend_text(kind)
    p.setPen(QColor('#222222'))
    gap = w * 0.015
    p.drawText(QRectF(rect.left(), bar.top(), bar.left() - rect.left() - gap, bar.height()),
               Qt.AlignRight | Qt.AlignVCenter, left)
    p.drawText(QRectF(bar.right() + gap, bar.top(), rect.right() - bar.right() - gap,
                      bar.height()), Qt.AlignLeft | Qt.AlignVCenter, right)
    p.drawText(QRectF(rect.left(), bar.bottom() + rect.height() * 0.08, w, rect.height() * 0.3),
               Qt.AlignCenter, title)
    if note:
        p.setPen(QColor('#555555'))
        p.drawText(QRectF(rect.left(), bar.bottom() + rect.height() * 0.4, w, rect.height() * 0.3),
                   Qt.AlignCenter, note)


# ---------------------------------------------------------------- 2D 히트맵
HEAT_W, HEAT_H = 900, 1020      # 히트맵 한 장의 비율: 위 900 × 900은 시트, 아래 120은 범례


def heat_rects(whole):
    """히트맵 전체 사각형 → (시트 사각형, 범례 사각형)."""
    s = whole.width() / HEAT_W
    sheet = QRectF(whole.left(), whole.top(), whole.width(), HEAT_W * s)
    legend = QRectF(whole.left(), whole.top() + 935 * s, whole.width(), 85 * s)
    return sheet, legend


def paint_heat(p, whole, values, kind, marks=()):
    """
    2D 히트맵: 121칸을 값 색으로 (보간 없이 잰 값 그대로), 그 아래 범례.

    values = {(행, 열): 값}. 값이 없는 칸(아직 · 실패)은 회색. 방향은 누름 시트와 같습니다.
    """
    sheet, legend = heat_rects(whole)
    paint_sheet(p, sheet)
    gap = tile_gap(sheet)
    p.setPen(Qt.NoPen)
    for r, c, x, y in DENSE_GRID:
        v = values.get((r, c))
        p.setBrush(heat_color(v, kind) if v is not None and math.isfinite(v)
                   else QColor(HEAT_NONE))
        p.drawRect(cell_rect(sheet, x, y, gap))
    paint_marks(p, sheet, marks, sheet.width() / SHEET_MM)
    p.setFont(font_px(22 * whole.width() / HEAT_W))
    draw_legend(p, legend, kind)


def render_heatmap(values, kind, marks=()):
    """기록용 히트맵 그림 (QImage 900 × 1020). 시트가 끝나면 ~/.seat_hmi/heatmaps에 저장합니다."""
    img = QImage(HEAT_W, HEAT_H, QImage.Format_RGB32)
    img.fill(QColor('#FFFFFF'))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    paint_heat(p, QRectF(0, 0, HEAT_W, HEAT_H), values, kind, marks)
    p.end()
    return img
