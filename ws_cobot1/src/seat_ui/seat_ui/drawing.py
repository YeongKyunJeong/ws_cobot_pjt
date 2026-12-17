"""히트맵 그림 (2D 이미지 · 3D 곡면), 화면 방향 변환, 그리기 도우미."""

import math

import numpy as np

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QImage, QLinearGradient, QPainter, QPen, QPolygonF
try:
    from scipy.interpolate import RBFInterpolator
except ImportError:                 # scipy가 없으면 거리 가중 평균으로 그림
    RBFInterpolator = None

from .constants import (
    MARK_O, MARK_TRI, POINTS, POINTS_ROBOT, SHEET_MM, STIFFNESS, THICK_LIMIT, VIEW_FLIP_X,
    VIEW_FLIP_Y, VIEW_ROTATE_CCW,
)


def view_frac(x, y):
    """
    시트 좌표 (mm) → 화면 비율 (0~1, 왼쪽 위가 0). numpy 배열도 됩니다.

    VIEW_FLIP_X/Y를 따른 뒤 VIEW_ROTATE_CCW면 반시계로 90도 돌립니다 (오른쪽 → 위, 위 → 왼쪽).
    누름 시트, 2D 히트맵, 3D 히트맵이 모두 이 방향을 씁니다.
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


SAME_MM = 3.0       # 기호 위치와 측정점이 이 거리 안이면 같은 점으로 봅니다


def _zone_of(x, y, extras):
    """
    로봇 좌표 (x, y)가 속한 27점 번호(0부터).

    그 자리의 PRESS27 점, 아니면 그 자리에서 잰 CHECK9 점의 zone(출발 PRESS27 점), 둘 다 없으면 (이력
    화면처럼 CHECK9 점을 모를 때) 가장 가까운 PRESS27 점.
    """
    d = [math.hypot(x - px, y - py) for px, py in POINTS_ROBOT]
    best = min(range(len(d)), key=d.__getitem__)
    if d[best] <= SAME_MM:
        return best
    for e in extras:
        if e['zone'] > 0 and math.hypot(x - e['x_mm'], y - e['y_mm']) <= SAME_MM:
            return e['zone'] - 1
    return best


def flagged_points(r, extras=()):
    """
    판정에서 문제 구역에 들어가는 27점 번호(0부터) 집합.

    기공(이상 영역): 지름은 재지 않으므로(defect_d_mm = NaN) 기호 위치(이상 영역의 가장 이상한 점)가
    속한 CHECK9 구역의 출발 PRESS27 점. 기호가 없으면 defect_x/y. 두꺼움 · 얇음: 두께가 중앙값에서
    ±THICK_LIMIT mm를 넘게 벗어난 점. extras = /inspection/point의 CHECK9 점 (dict, zone · x_mm · y_mm).
    """
    if not r:
        return set()
    kind = r['defect_type']
    if kind in (1, 2, 3):
        spots = [(x, y) for _s, x, y, _size in r['marks']]
        if not spots and math.isfinite(r['defect_x_mm']) and math.isfinite(r['defect_y_mm']):
            spots = [(r['defect_x_mm'], r['defect_y_mm'])]
        return {_zone_of(x, y, extras) for x, y in spots}
    if kind in (4, 5):
        t = np.asarray(r['thickness_map'], float)
        if not np.isfinite(t).any():
            return set()
        med = np.nanmedian(t)
        return {i for i, v in enumerate(t) if np.isfinite(v) and abs(v - med) > THICK_LIMIT}
    return set()


def is_flagged(r, i, extras=()):
    """i번 점이 판정에서 문제 구역에 들어가는지 (flagged_points 참고)."""
    return i in flagged_points(r, extras)


def font_px(size, bold=False):
    f = QFont()
    f.setPixelSize(max(1, int(size)))
    f.setBold(bold)
    return f


_BLUE = np.array([60, 135, 190.0])
_WHITE = np.array([247, 246, 244.0])
_RED = np.array([215, 55, 45.0])
_PX = np.array([p[0] for p in POINTS], float)
_PY = np.array([p[1] for p in POINTS], float)


def _scores(values, kind):
    """27점 값 → 색 점수 (-1 파랑 ~ +1 빨강, 강성은 무를수록 +, 두께는 두꺼울수록 +). 값이 없으면 None."""
    v = np.asarray(values, float)
    ok = np.isfinite(v)
    if not ok.any():
        return None, ok
    return to_score(v, kind, float(np.median(v[ok]))), ok


def to_score(value, kind, median):
    """실제 값 (강성 % · 두께 mm) → 색 점수 (-1~1). 강성 ±18 %, 두께는 중앙값 ±3 mm에서 끝 색."""
    s = -np.asarray(value, float) / 18.0 if kind == STIFFNESS else \
        (np.asarray(value, float) - median) / 3.0
    return np.clip(s, -1.0, 1.0)


def interp_values(sx, sy, values):
    """
    27점 측정값(NaN은 건너뜀)을 시트 좌표 (배열)에서 보간한 실제 값 (강성 % · 두께 mm).

    scipy가 있으면 thin-plate RBF: 측정점에서는 값이 정확히 같고, 측정값의 최솟값 ~ 최댓값 밖으로는
    나가지 않게 자릅니다 (없는 극값을 만들지 않음). 점이 3개 미만이거나 한 줄 위에만 있거나 scipy가
    없으면 거리 가중 평균.
    """
    v = np.asarray(values, float)
    ok = np.isfinite(v)
    sx, sy = np.asarray(sx, float), np.asarray(sy, float)
    if RBFInterpolator is not None and ok.sum() >= 3:
        try:
            f = RBFInterpolator(np.c_[_PX[ok], _PY[ok]], v[ok], kernel='thin_plate_spline')
            out = f(np.c_[sx.ravel(), sy.ravel()]).reshape(sx.shape)
            return np.clip(out, v[ok].min(), v[ok].max())
        except (np.linalg.LinAlgError, ValueError):     # 점이 한 줄 위에만 있을 때
            pass
    d2 = (sx[..., None] - _PX[ok]) ** 2 + (sy[..., None] - _PY[ok]) ** 2
    w = 1.0 / (d2 + 200.0) ** 2.2
    return (w * v[ok]).sum(-1) / w.sum(-1)


def heat_field(values, kind, n, nodes=False):
    """
    화면 방향(view_frac) n×n 격자의 색 점수. [줄(위→아래), 칸(왼쪽→오른쪽)].

    nodes=False면 칸 가운데, True면 격자 모서리(0과 1 포함, 3D 곡면용). 값이 없으면 0.
    """
    v = np.asarray(values, float)
    ok = np.isfinite(v)
    if not ok.any():
        return np.zeros((n, n))
    t = np.linspace(0.0, 1.0, n) if nodes else (np.arange(n) + 0.5) / n
    u, w = np.meshgrid(t, t)
    return to_score(interp_values(*view_to_sheet(u, w), v), kind, float(np.median(v[ok])))


def _rgb(field):
    f = np.asarray(field)[..., None]
    return np.where(f < 0, _WHITE + (_BLUE - _WHITE) * -f, _WHITE + (_RED - _WHITE) * f)


def _legend_text(kind):
    if kind == STIFFNESS:
        return '+18% 단단', '-18% 무름', '강성 (그룹 중앙값 대비 %, + = 단단함)'
    return '-3 mm 얇음', '+3 mm 두꺼움', '두께 (시트 중앙값 대비)'


RELATIVE_THICK_MM = 20.0     # 두께가 이보다 작으면 상대값 (검사 노드에 board_z_mm 없음)


def thick_text(value, unit=''):
    """
    두께 글자. 판 높이(board_z_mm)가 없으면 검사 노드가 상대 두께를 보냅니다.

    실시간 점은 그 시트 첫 점 대비, 판정 지도는 같은 그룹 중앙값 대비 (mm, + = 두꺼움).
    """
    if not math.isfinite(value):
        return '-'
    if abs(value) < RELATIVE_THICK_MM:
        return f'{value:+.1f}{unit}'
    return f'{value:.1f}{unit}'


def _point_label(value, kind):
    if not math.isfinite(value):
        return '-'
    return f'{value:+.0f}%' if kind == STIFFNESS else thick_text(value)


def _draw_legend(p, rect, kind, note=''):
    """범례: rect 안에 색 막대와 글자 (2D · 3D 같은 모양)."""
    w = rect.width()
    bar = QRectF(rect.left() + w * 0.25, rect.top(), w * 0.5, rect.height() * 0.25)
    grad = QLinearGradient(bar.left(), 0, bar.right(), 0)
    grad.setColorAt(0, QColor(*_BLUE.astype(int)))
    grad.setColorAt(0.5, QColor(*_WHITE.astype(int)))
    grad.setColorAt(1, QColor(*_RED.astype(int)))
    p.setPen(Qt.NoPen)
    p.setBrush(grad)
    p.drawRect(bar)
    left, right, title = _legend_text(kind)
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


def render_heatmap(values, kind):
    """
    900×1020 QImage. 위 900×900은 시트(여백 없음), 아래 120은 범례.

    HMI가 /inspection/point와 /inspection/judged 값으로 직접 그립니다. NaN인 점은 건너뜁니다.
    방향은 누름 시트와 같습니다 (view_frac: 회전 · 뒤집기).
    """
    v = np.asarray(values, float)
    n = 150
    rgb = np.ascontiguousarray(_rgb(heat_field(v, kind, n)).astype(np.uint8))
    small = QImage(rgb.data, n, n, 3 * n, QImage.Format_RGB888).copy()

    img = QImage(900, 1020, QImage.Format_RGB32)
    img.fill(QColor('#FFFFFF'))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    p.drawImage(QRectF(0, 0, 900, 900), small)
    p.setFont(font_px(22))
    for (x, y, _e), value in zip(POINTS, v):
        u, w = view_frac(x, y)
        c = QPointF(u * 900, w * 900)
        good = math.isfinite(value)
        p.setPen(QPen(QColor('#222222'), 2))
        p.setBrush(QColor('#FFFFFF' if good else '#999999'))
        p.drawEllipse(c, 13, 13)
        p.setPen(QColor('#111111'))
        p.drawText(QRectF(c.x() - 60, c.y() + 18, 120, 30), Qt.AlignCenter,
                   _point_label(value, kind))
    _draw_legend(p, QRectF(0, 935, 900, 85), kind)
    p.end()
    return img


# ---------------------------------------------------------------- 3D 히트맵
VIEW3D_DEFAULT = (math.radians(-30.0), math.radians(50.0))     # (방위각, 올려본 각)
BLUE_RING = '#1D4ED8'                                          # 선택한 점 테두리
_LIGHT = np.array([-0.45, -0.55, 0.70]) / np.linalg.norm([-0.45, -0.55, 0.70])


def _project(gx, gy, z, az, el):
    """바닥 (gx, gy: 화면 방향 -0.5~0.5)과 높이 z → (화면 x, 화면 y, 깊이). 깊이가 클수록 앞."""
    a = gx * math.cos(az) - gy * math.sin(az)
    b = gx * math.sin(az) + gy * math.cos(az)
    return a, b * math.sin(el) - z * math.cos(el), b * math.cos(el) + z * math.sin(el)


def paint_heat3d(p, rect, values, kind, az, el, selected=None, n=46):
    """
    3D 히트맵 곡면을 rect 안에 그립니다. 색은 2D와 같고, 높이는 값 그대로입니다.

    강성: + 단단함 = 위, - 무름 = 아래 (눌러서 들어간 모양). 두께: 두꺼울수록 위.
    돌려주는 값: [(점 번호 0부터, QPointF 화면 위치)] (값이 있는 PRESS27 점, 클릭용).
    """
    v = np.asarray(values, float)
    legend_h = min(110.0, rect.height() * 0.18)
    area = QRectF(rect.left(), rect.top(), rect.width(), rect.height() - legend_h)
    field = heat_field(v, kind, n, nodes=True)
    sign = -1.0 if kind == STIFFNESS else 1.0      # 강성 점수는 무를수록 + → 높이는 반대로
    height = 0.22
    t = np.linspace(-0.5, 0.5, n)
    gx, gy = np.meshgrid(t, t)
    gz = sign * field * height
    sx, sy, depth = _project(gx, gy, gz, az, el)
    scale = min(area.width(), area.height()) / 1.3
    cx, cy = area.center().x(), area.center().y()

    def screen(x, y):
        return cx + x * scale, cy + y * scale

    # 판의 옆면 4개 (곡면 가장자리 → 바닥). 뒤쪽 면부터 그리고, 곡면이 그 위를 덮습니다
    base = float(gz.min()) - 0.06
    px, py = screen(sx, sy)
    sides = [(0, slice(None)), (-1, slice(None)), (slice(None), 0), (slice(None), -1)]
    walls = []
    for r, c in sides:
        top = list(zip(px[r, c], py[r, c]))
        bottom = [screen(*_project(a, b, base, az, el)[:2]) for a, b in zip(gx[r, c], gy[r, c])]
        walls.append((float(depth[r, c].mean()), top + bottom[::-1]))
    p.setPen(QPen(QColor('#8B95A1'), 1))
    p.setBrush(QColor('#D5DAE0'))
    for _d, pts in sorted(walls, key=lambda w: w[0]):
        p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in pts]))

    # 곡면: 뒤쪽 칸부터 (깊이 오름차순). 밝기는 면의 기울기와 빛 방향으로
    quad_depth = (depth[:-1, :-1] + depth[1:, :-1] + depth[:-1, 1:] + depth[1:, 1:]) / 4
    quad_field = (field[:-1, :-1] + field[1:, :-1] + field[:-1, 1:] + field[1:, 1:]) / 4
    step = 1.0 / (n - 1)
    dzdx = ((gz[:-1, 1:] + gz[1:, 1:]) - (gz[:-1, :-1] + gz[1:, :-1])) / (2 * step)
    dzdy = ((gz[1:, :-1] + gz[1:, 1:]) - (gz[:-1, :-1] + gz[:-1, 1:])) / (2 * step)
    normal = np.stack([-dzdx, -dzdy, np.ones_like(dzdx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    shade = 0.70 + 0.30 * np.clip(normal @ _LIGHT, 0, 1)
    colors = np.clip(_rgb(quad_field) * shade[..., None], 0, 255).astype(int)
    for k in np.argsort(quad_depth, axis=None):
        r, c = divmod(int(k), n - 1)
        quad = QPolygonF([QPointF(px[r, c], py[r, c]), QPointF(px[r, c + 1], py[r, c + 1]),
                          QPointF(px[r + 1, c + 1], py[r + 1, c + 1]),
                          QPointF(px[r + 1, c], py[r + 1, c])])
        color = QColor(*colors[r, c])
        p.setPen(QPen(color, 1))
        p.setBrush(color)
        p.drawPolygon(quad)

    # 측정한 27점: 곡면 위 흰 원 + 번호 (늘 맨 위에)
    score, ok = _scores(v, kind)
    picks = []
    if score is not None:
        r_px = max(7.0, scale * 0.022)
        p.setFont(font_px(r_px * 1.05, True))
        for i, (x, y, _e) in enumerate(POINTS):
            if not ok[i]:
                continue
            u, w = view_frac(x, y)
            z = sign * float(score[i]) * height        # 보간은 측정점을 정확히 지남
            qx, qy = screen(*_project(u - 0.5, w - 0.5, z, az, el)[:2])
            c = QPointF(qx, qy)
            picks.append((i, c))
            p.setPen(QPen(QColor(BLUE_RING if i == selected else '#222222'),
                          3 if i == selected else 1.2))
            p.setBrush(QColor('#FFFFFF'))
            p.drawEllipse(c, r_px, r_px)
            p.setPen(QColor('#111111'))
            p.drawText(QRectF(qx - r_px, qy - r_px, 2 * r_px, 2 * r_px), Qt.AlignCenter,
                       str(i + 1))
    p.setFont(font_px(max(14.0, legend_h * 0.15)))
    up = '높이: + 단단함 위 · - 무름 아래' if kind == STIFFNESS else '높이: 두꺼울수록 위'
    _draw_legend(p, QRectF(rect.left(), rect.bottom() - legend_h + 8, rect.width(), legend_h - 8),
                 kind, f'{up} · 끌어서 돌리기 · 두 번 눌러 처음 각도')
    return picks
