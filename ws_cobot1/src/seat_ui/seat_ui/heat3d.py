"""
3D 히트맵 (matplotlib mplot3d). 무거워서 메인 화면이 3D 버튼을 처음 누를 때 불러옵니다.

- 곡면: 121점(11 × 11 격자)의 값을 그대로 꼭짓점으로 쓰고, 칸 사이만 3배로 선형 보간해 매끄럽게.
  121점을 다 잰 뒤에만 만듭니다 (메인 화면이 정함). 높이와 축은 실제 값입니다
  (강성 %: + 단단함 위 / 두께 mm: 두꺼울수록 위).
- 색: 2D 히트맵과 같은 파랑 - 흰색 - 빨강, 오른쪽 색 막대.
- 축: 로봇 베이스 좌표 mm. 처음 각도는 누름 시트 · 2D 히트맵과 같은 방향에서 비스듬히 본 모양.
- 마우스: 끌어서 돌리기 (matplotlib 기본), 두 번 누르면 처음 각도. 점 고르기는 누름 시트 · 2D에서.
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

from .constants import (
    DENSE_GRID, DENSE_N, DENSE_ORIGIN, DENSE_STEP_MM, HEAT_STIFF_PCT, HEAT_THICK_MM, STIFFNESS,
    to_robot,
)
from .drawing import _BLUE, _RED, _WHITE, view_to_sheet

matplotlib.rcParams['font.sans-serif'] = (['Noto Sans CJK KR', 'Noto Sans CJK JP', 'NanumGothic']
                                          + list(matplotlib.rcParams['font.sans-serif']))
matplotlib.rcParams['axes.unicode_minus'] = False

CMAP = LinearSegmentedColormap.from_list('seat_heat', [_BLUE / 255, _WHITE / 255, _RED / 255])
UP = 3                  # 칸 사이 보간 배율 (11 → 31 꼭짓점). 크게 하면 매끄럽지만 그리기 · 돌리기가 느려짐
SETTLE_MS = 300         # 값이 잇달아 바뀌면 이만큼 모아서 한 번만 다시 만듦
ELEV = 32.0             # 처음 올려본 각 (도)
TURN = 25.0             # 처음 방위각: 2D 화면 방향에서 이만큼 돌려 비스듬히


def _azim_2d():
    """2D 화면에서 아래쪽(보는 사람 쪽) 방향의 방위각 (도). 이쪽에 카메라를 두면 2D와 같은 방향."""
    x0, y0 = view_to_sheet(0.5, 0.0)
    x1, y1 = view_to_sheet(0.5, 1.0)
    return math.degrees(math.atan2(y1 - y0, x1 - x0))


def grid_array(values):
    """{(행, 열): 값} → 11 × 11 배열 [행, 열]. 빈 칸은 잰 값의 중앙값으로 메움 (곡면이 끊기지 않게)."""
    z = np.full((DENSE_N, DENSE_N), np.nan)
    for (r, c), v in values.items():
        z[r, c] = v
    ok = np.isfinite(z)
    if ok.any():
        z[~ok] = np.median(z[ok])
    return z


def upsample(a, k=UP):
    """[행, 열] 배열을 칸 사이 선형 보간으로 (n - 1) × k + 1 크기로."""
    n = a.shape[0]
    t = np.linspace(0, n - 1, (n - 1) * k + 1)
    rows = np.array([np.interp(t, np.arange(n), row) for row in a])
    return np.array([np.interp(t, np.arange(n), col) for col in rows.T]).T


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
        self._z = None          # 지금 그린 11 × 11 값 (고른 칸 표시 위치용)
        self._sel_artist = None
        self._sel = None
        self._pending = None    # 아직 안 그린 새 값 (모아 두었다가 SETTLE_MS 뒤 · 보일 때 그림)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._flush)
        self.canvas.mpl_connect('button_press_event', self._on_press)

    def _on_press(self, e):
        if e.dblclick and self.ax is not None:
            self.view = (ELEV, _azim_2d() + TURN)
            self.ax.view_init(*self.view)
            self.canvas.draw_idle()

    def set_data(self, values, kind, selected=None, placeholder=''):
        """
        값을 넣습니다. 바뀐 경우에만 다시 그립니다.

        values = {(행, 열): 값} 또는 None (placeholder 글만), kind = 강성 / 두께, selected = 고른 칸.
        """
        key = (None if values is None else
               tuple(sorted((c, round(v, 3)) for c, v in values.items() if math.isfinite(v))),
               kind, placeholder)
        if key == self._key and self._pending is None:
            if self.ax is not None and selected != self._sel:
                self._sel = selected
                self._mark(selected)        # 고른 칸만 바뀜: 축을 그대로 두어 돌리던 중에도 안 끊김
                self.canvas.draw_idle()
            return                          # 그대로면 다시 그리지 않음
        self._pending = (key, values, kind, selected, placeholder)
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
        key, values, kind, sel, placeholder = self._pending
        self._pending = None
        self._key, self._sel = key, sel
        if self.ax is not None:
            self.view = (self.ax.elev, self.ax.azim)       # 사용자가 돌린 각도는 그대로
        self.fig.clear()
        self.ax, self._sel_artist = None, None
        if not values:
            self.fig.text(0.5, 0.5, placeholder, ha='center', va='center', color='#3F5F94',
                          fontsize=15)
            self.canvas.draw_idle()
            return
        self._draw(grid_array(values), kind, sel)
        self.canvas.draw_idle()

    def _mark(self, sel):
        """고른 칸에 파란 동그라미."""
        if self._sel_artist is not None:
            self._sel_artist.remove()
            self._sel_artist = None
        if sel is not None and self._z is not None:
            r, c = sel
            x, y = next(to_robot(gx, gy) for gr, gc, gx, gy in DENSE_GRID if (gr, gc) == sel)
            self._sel_artist = self.ax.scatter([x], [y], [self._z[r, c]], s=150,
                                               facecolors='none', edgecolors='#1D4ED8',
                                               linewidths=2.2, depthshade=False, zorder=7)

    def _draw(self, z, kind, sel):
        if kind == STIFFNESS:
            norm = Normalize(-HEAT_STIFF_PCT, HEAT_STIFF_PCT, clip=True)
            cmap = CMAP.reversed()                       # - 무름 = 빨강, + 단단함 = 파랑
            lim = max(HEAT_STIFF_PCT, float(np.abs(z).max()) * 1.1)
            zlim, zlabel = (-lim, lim), '강성 (%, + = 단단함)'
            bar_label = f'-{HEAT_STIFF_PCT:g} 무름 ~ +{HEAT_STIFF_PCT:g} 단단 (%)'
        else:
            norm, cmap = Normalize(-HEAT_THICK_MM, HEAT_THICK_MM, clip=True), CMAP
            dev = max(HEAT_THICK_MM, float(np.abs(z).max()) * 1.1)
            zlim, zlabel = (-dev, dev), '두께 (mm, 시트 중앙값 대비)'
            bar_label = f'시트 중앙값 ± {HEAT_THICK_MM:g} mm'
        span = np.linspace(0.0, (DENSE_N - 1) * DENSE_STEP_MM, (DENSE_N - 1) * UP + 1)
        sx, sy = np.meshgrid(DENSE_ORIGIN[0] + span, DENSE_ORIGIN[1] + span)   # [행(y), 열(x)]
        rx, ry = to_robot(sx, sy)
        zz = upsample(z)

        ax = self.fig.add_subplot(projection='3d', computed_zorder=False)
        self.ax = ax
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_facecolor((0.96, 0.97, 0.98, 1.0))
            pane.set_edgecolor('#C9CFD6')
        ax.plot_surface(rx, ry, zz, facecolors=cmap(norm(zz)), rstride=1, cstride=1,
                        linewidth=0.15, edgecolor=(0, 0, 0, 0.06), antialiased=True,
                        shade=False, zorder=1)
        self._z = z
        self._mark(sel)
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
        bar.set_label(bar_label, fontsize=12)
        bar.ax.tick_params(labelsize=10)
        ax.set_title('121점 측정값 · 끌어서 돌리기 · 두 번 눌러 처음 각도', fontsize=12,
                     color='#555555', pad=2)
