"""
3D 히트맵 (matplotlib mplot3d).

- 곡면: 27점 측정값을 thin-plate RBF로 보간 (drawing.interp_values, 측정점에서 값이 정확히 같음).
  높이와 축은 실제 값입니다 (강성 %: + 단단함 위 / 두께 mm: 두꺼울수록 위). 측정점은 곡면에 가리지
  않게 늘 위에 그립니다.
- 색: 2D 히트맵과 같은 파랑 - 흰색 - 빨강 (강성 ±18 %, 두께 중앙값 ±3 mm에서 끝 색), 오른쪽 색 막대.
- 축: 로봇 베이스 좌표 mm (메시지 좌표 그대로). 처음 각도는 누름 시트 · 2D 히트맵과 같은 방향에서
  비스듬히 본 모양.
- 마우스: 끌어서 돌리기 (matplotlib 기본), 두 번 누르면 처음 각도. 점 고르기는 없음 (누름 시트 · 2D에서).
"""

import math

import matplotlib
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.figure import Figure
import numpy as np

from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QVBoxLayout, QWidget

from .constants import CHECK9, POINTS, POINTS_ROBOT, SHEET_MM, STIFFNESS, to_robot
from .drawing import _BLUE, _RED, _WHITE, interp_values, view_to_sheet

matplotlib.rcParams['font.sans-serif'] = (['Noto Sans CJK KR', 'Noto Sans CJK JP', 'NanumGothic']
                                          + list(matplotlib.rcParams['font.sans-serif']))
matplotlib.rcParams['axes.unicode_minus'] = False

CMAP = LinearSegmentedColormap.from_list('seat_heat', [_BLUE / 255, _WHITE / 255, _RED / 255])
GRID_N = 30             # 곡면 격자 (한 변). 크게 하면 매끄럽지만 그리기 · 돌리기가 느려짐 (46 → 30)
SETTLE_MS = 300         # 값이 잇달아 바뀌면 이만큼 모아서 한 번만 다시 만듦
ELEV = 32.0             # 처음 올려본 각 (도)
TURN = 25.0             # 처음 방위각: 2D 화면 방향에서 이만큼 돌려 비스듬히


def _azim_2d():
    """2D 화면에서 아래쪽(보는 사람 쪽) 방향의 방위각 (도). 이쪽에 카메라를 두면 2D와 같은 방향."""
    x0, y0 = view_to_sheet(0.5, 0.0)
    x1, y1 = view_to_sheet(0.5, 1.0)
    return math.degrees(math.atan2(y1 - y0, x1 - x0))


def _num(v):
    """비교용 값: NaN은 None, 나머지는 소수 넷째 자리까지 (같은 값이면 다시 안 그림)."""
    return round(float(v), 4) if math.isfinite(v) else None


def _key(values):
    return None if values is None else tuple(_num(v) for v in values)


class Heat3DView(QWidget):
    """matplotlib 3D 히트맵. set_data로 값을 넣으면 바뀐 경우에만 다시 그립니다."""

    def __init__(self):
        super().__init__()
        self.fig = Figure(facecolor='white', layout='constrained')
        self.canvas = FigureCanvasQTAgg(self.fig)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.canvas)
        self.ax = None
        self.view = (ELEV, _azim_2d() + TURN)
        self._key = None
        self._values = None     # 지금 그린 27점 값 (선택 표시 위치용)
        self._sel_artist = None
        self._sel = None
        self._pending = None    # 아직 안 그린 새 값 (모아 두었다가 SETTLE_MS 뒤 · 보일 때 그림)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._flush)
        self.canvas.mpl_connect('button_press_event', self._on_press)

    # ---------------------------------------------------------------- 마우스
    def _on_press(self, e):
        if e.dblclick and self.ax is not None:
            self.view = (ELEV, _azim_2d() + TURN)
            self.ax.view_init(*self.view)
            self.canvas.draw_idle()

    # ---------------------------------------------------------------- 그리기
    def set_data(self, values, kind, selected=None, extras=(), placeholder=''):
        """값을 넣습니다. values = 27점 값 (NaN 건너뜀) 또는 None, kind = 강성 / 두께, selected = 고른 점 키."""
        sel = selected if isinstance(selected, int) else None
        extra_vals = tuple((e['x_mm'], e['y_mm'], e.get('stiffness_pct', math.nan))
                           for e in extras if e['kind'] == CHECK9 and e['ok'])
        key = (_key(values), kind, tuple((x, y, _num(v)) for x, y, v in extra_vals), placeholder)
        if key == self._key and self._pending is None:
            if self.ax is not None and sel != self._sel:
                self._sel = sel
                self._mark(sel)             # 고른 점만 바뀜: 축을 그대로 두어 돌리던 중에도 안 끊김
                self.canvas.draw_idle()
            return                          # 그대로면 다시 그리지 않음 (한 번에 약 0.1초 걸림)
        self._pending = (key, values, kind, sel, extra_vals, placeholder)
        if not self._timer.isActive():
            self._timer.start(SETTLE_MS)

    def showEvent(self, e):
        super().showEvent(e)
        if self._pending is not None:
            self._flush()

    def _flush(self):
        """모아 둔 새 값으로 곡면을 다시 만듭니다. 안 보이면 보일 때까지 미룹니다."""
        if self._pending is None or not self.isVisible():
            return
        key, values, kind, sel, extra_vals, placeholder = self._pending
        self._pending = None
        self._key, self._sel = key, sel
        if self.ax is not None:
            self.view = (self.ax.elev, self.ax.azim)       # 사용자가 돌린 각도는 그대로
        self.fig.clear()
        self.ax, self._sel_artist = None, None
        if values is None:
            self.fig.text(0.5, 0.5, placeholder, ha='center', va='center', color='#3F5F94',
                          fontsize=15)
            self.canvas.draw_idle()
            return
        self._draw(np.asarray(values, float), kind, sel,
                   extra_vals if kind == STIFFNESS else ())
        self.canvas.draw_idle()

    def _mark(self, sel):
        """고른 27점에 파란 동그라미."""
        if self._sel_artist is not None:
            self._sel_artist.remove()
            self._sel_artist = None
        v = self._values
        if sel is not None and v is not None and math.isfinite(v[sel]):
            x, y = POINTS_ROBOT[sel]
            self._sel_artist = self.ax.scatter([x], [y], [v[sel]], s=150, facecolors='none',
                                               edgecolors='#1D4ED8', linewidths=2.2,
                                               depthshade=False, zorder=7)

    def _draw(self, v, kind, sel, extra_vals):
        ok = np.isfinite(v)
        med = float(np.median(v[ok]))
        if kind == STIFFNESS:
            norm = Normalize(-18.0, 18.0, clip=True)
            cmap = CMAP.reversed()                       # - 무름 = 빨강, + 단단함 = 파랑
            lim = max(18.0, float(np.abs(v[ok]).max()) * 1.1)
            zlim, zlabel = (-lim, lim), '강성 (%, + = 단단함)'
        else:
            norm, cmap = Normalize(med - 3.0, med + 3.0, clip=True), CMAP
            dev = max(3.0, float(np.abs(v[ok] - med).max()) * 1.1)
            zlim, zlabel = (med - dev, med + dev), '두께 (mm)'

        t = np.linspace(0.0, SHEET_MM, GRID_N)
        sx, sy = np.meshgrid(t, t)
        z = interp_values(sx, sy, v)
        rx, ry = to_robot(sx, sy)

        ax = self.fig.add_subplot(projection='3d', computed_zorder=False)
        self.ax = ax
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_facecolor((0.96, 0.97, 0.98, 1.0))
            pane.set_edgecolor('#C9CFD6')
        ax.plot_surface(rx, ry, z, facecolors=cmap(norm(z)), rstride=1, cstride=1,
                        linewidth=0.15, edgecolor=(0, 0, 0, 0.06), antialiased=True,
                        shade=False, zorder=1)

        # 측정한 27점: 곡면 위 흰 점 + 번호
        idx = [i for i in range(len(POINTS)) if ok[i]]
        px = [POINTS_ROBOT[i][0] for i in idx]
        py = [POINTS_ROBOT[i][1] for i in idx]
        ax.scatter(px, py, v[idx], s=26, c='white', edgecolors='#222222',
                   linewidths=0.8, depthshade=False, zorder=5)
        lift = (zlim[1] - zlim[0]) * 0.035
        for i, x, y in zip(idx, px, py):
            ax.text(x, y, v[i] + lift, str(i + 1), fontsize=10, ha='center', va='bottom',
                    color='#111111', zorder=6)
        self._values = v
        self._mark(sel)
        finite = [e for e in extra_vals if math.isfinite(e[2])]
        if finite:                                   # 강성을 아는 CHECK9 점 (곡면에는 안 섞음)
            ax.scatter(*zip(*finite), s=36, marker='+', c='#C2410C', depthshade=False,
                       linewidths=1.4, zorder=6)

        ax.set_zlim(*zlim)
        ax.set_xlabel('로봇 X (mm)', fontsize=12, labelpad=8)
        ax.set_ylabel('로봇 Y (mm)', fontsize=12, labelpad=8)
        ax.zaxis.set_rotate_label(False)
        ax.set_zlabel(zlabel, fontsize=12, labelpad=12, rotation=90)
        ax.tick_params(labelsize=10)
        ax.set_box_aspect((1, 1, 0.45), zoom=1.05)
        ax.view_init(*self.view)
        bar = self.fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), ax=ax, shrink=0.6,
                                pad=0.08, aspect=22)
        bar.set_label('-18 무름 ~ +18 단단 (%)' if kind == STIFFNESS else
                      f'중앙값 {med:.1f} mm ± 3 mm', fontsize=12)
        bar.ax.tick_params(labelsize=10)
        ax.set_title('끌어서 돌리기 · 두 번 눌러 처음 각도', fontsize=12,
                     color='#555555', pad=2)
