"""히트맵 그림 (HEATMAP_README.md 1번 타입)과 그리기 도우미."""

import math

import numpy as np

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QImage, QLinearGradient, QPainter, QPen, QPolygonF

from .constants import MARK_O, MARK_TRI, POINTS, POINTS_ROBOT, STIFFNESS, THICK_LIMIT


def draw_mark(p, symbol, cx, cy, size, color='#8A12B5', width=3.0):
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


def is_flagged(r, i):
    """
    i번 점이 판정에서 문제 구역에 들어가는지.

    기공 · 연질 · 경질: 결함 원(defect_x/y/d) 안의 점. 두꺼움 · 얇음: 두께가 중앙값에서 ±THICK_LIMIT mm를
    넘게 벗어난 점.
    """
    if not r:
        return False
    x, y = POINTS_ROBOT[i]                  # 판정 좌표는 로봇 베이스 mm
    kind = r['defect_type']
    if kind in (1, 2, 3) and r['defect_d_mm'] > 0:
        return math.hypot(x - r['defect_x_mm'], y - r['defect_y_mm']) <= r['defect_d_mm'] / 2
    if kind in (4, 5):
        t = np.asarray(r['thickness_map'], float)
        if not np.isfinite(t[i]) or not np.isfinite(t).any():
            return False
        return bool(abs(t[i] - np.nanmedian(t)) > THICK_LIMIT)
    return False


def font_px(size, bold=False):
    f = QFont()
    f.setPixelSize(max(1, int(size)))
    f.setBold(bold)
    return f


_BLUE = np.array([60, 135, 190.0])
_WHITE = np.array([247, 246, 244.0])
_RED = np.array([215, 55, 45.0])


def render_heatmap(values, kind):
    """
    900×1020 QImage. 위 900×900은 시트(여백 없음), 아래 120은 범례.

    HMI가 /inspection/point와 /inspection/judged 값으로 직접 그립니다. NaN인 점은 건너뜁니다.
    """
    xs = np.array([p[0] for p in POINTS], float)
    ys = np.array([p[1] for p in POINTS], float)
    v = np.asarray(values, float)
    ok = np.isfinite(v)
    if not ok.any():                     # 값이 하나도 없으면 빈 지도
        score = np.zeros_like(v)
        ok = np.ones_like(ok)
    else:
        score = -v / 18.0 if kind == STIFFNESS else (v - np.median(v[ok])) / 3.0

    n = 150
    g = (np.arange(n) + 0.5) * 300 / n
    gx, gy = np.meshgrid(g, g[::-1])
    d2 = (gx[..., None] - xs[ok]) ** 2 + (gy[..., None] - ys[ok]) ** 2
    w = 1.0 / (d2 + 200.0) ** 2.2
    field = np.clip((w * score[ok]).sum(-1) / w.sum(-1), -1, 1)[..., None]
    rgb = np.where(field < 0, _WHITE + (_BLUE - _WHITE) * -field, _WHITE + (_RED - _WHITE) * field)
    rgb = np.ascontiguousarray(rgb.astype(np.uint8))
    small = QImage(rgb.data, n, n, 3 * n, QImage.Format_RGB888).copy()

    img = QImage(900, 1020, QImage.Format_RGB32)
    img.fill(QColor('#FFFFFF'))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    p.drawImage(QRectF(0, 0, 900, 900), small)
    p.setFont(font_px(22))
    for (x, y, _e), value, good in zip(POINTS, v, np.isfinite(v)):
        c = QPointF(x * 3, (300 - y) * 3)
        p.setPen(QPen(QColor('#222222'), 2))
        p.setBrush(QColor('#FFFFFF' if good else '#999999'))
        p.drawEllipse(c, 13, 13)
        label = '-' if not good else (f'{value:+.0f}%' if kind == STIFFNESS else f'{value:.1f}')
        p.setPen(QColor('#111111'))
        p.drawText(QRectF(c.x() - 60, c.y() + 18, 120, 30), Qt.AlignCenter, label)
    grad = QLinearGradient(225, 0, 675, 0)
    grad.setColorAt(0, QColor(*_BLUE.astype(int)))
    grad.setColorAt(0.5, QColor(*_WHITE.astype(int)))
    grad.setColorAt(1, QColor(*_RED.astype(int)))
    p.setPen(Qt.NoPen)
    p.setBrush(grad)
    p.drawRect(QRectF(225, 935, 450, 28))
    if kind == STIFFNESS:
        left, right, title = '+18% 단단', '-18% 무름', '강성 (그룹 중앙값 대비 %, + = 단단함)'
    else:
        left, right, title = '-3 mm 얇음', '+3 mm 두꺼움', '두께 (시트 중앙값 대비)'
    p.setPen(QColor('#222222'))
    p.drawText(QRectF(0, 935, 212, 28), Qt.AlignRight | Qt.AlignVCenter, left)
    p.drawText(QRectF(688, 935, 212, 28), Qt.AlignLeft | Qt.AlignVCenter, right)
    p.drawText(QRectF(0, 975, 900, 34), Qt.AlignCenter, title)
    p.end()
    return img
