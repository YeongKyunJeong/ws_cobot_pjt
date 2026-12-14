"""격자별 쿠션 압축 거리를 화면 없이 PNG 히트맵으로 그린다."""

from math import nan

from matplotlib import colormaps
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties, fontManager


# 접촉 Z와 10 N Z의 차이를 mm로 표시하고 미측정 칸을 회색으로 그린다.
def save_compression_heatmap(grid, output):
    """Save contact Z minus 10 N Z, with row one at the bottom."""
    values = []
    for row in grid:
        distances = []
        for point in row:
            contact = point['contact_height_mm']
            loaded = point['height_at_10n_mm']
            distances.append(None if contact is None or loaded is None else contact - loaded)
        values.append(distances)

    fig = Figure(figsize=(6.4, 5.4), layout='constrained')
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    image = ax.imshow(
        [[nan if value is None else value for value in row] for row in values],
        origin='lower', cmap=colormaps['viridis'].with_extremes(bad='#dddddd'),
    )
    for i, row in enumerate(values):
        for j, value in enumerate(row):
            label = '—' if value is None else f'{value:.2f}'
            color = 'black' if value is None or image.norm(value) > 0.52 else 'white'
            ax.text(j, i, label, ha='center', va='center', color=color, fontsize=13)

    rows, cols = len(grid), len(grid[0])
    ax.set_xticks(range(cols), range(1, cols + 1))
    ax.set_yticks(range(rows), range(1, rows + 1))
    font = next((f for f in fontManager.ttflist if f.name.startswith('Noto Sans CJK')), None)
    prop = FontProperties(fname=font.fname) if font else FontProperties()
    ax.set_title('쿠션 압축 거리 · 2 N에서 10 N까지' if font else 'Cushion compression: 2 N to 10 N',
                 fontproperties=prop, fontsize=15, pad=12)
    ax.set_xlabel('j · 열 (X 방향)' if font else 'j · column (X)', fontproperties=prop)
    ax.set_ylabel('i · 행 (Y 방향)' if font else 'i · row (Y)', fontproperties=prop)
    if any(value is not None for row in values for value in row):
        fig.colorbar(image, ax=ax, shrink=0.83).set_label(
            '압축 거리 (mm)' if font else 'Compression (mm)', fontproperties=prop,
        )
    temporary = output.with_suffix('.tmp')
    fig.savefig(temporary, format='png', dpi=180)
    temporary.replace(output)
