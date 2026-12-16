"""Draw compression values in Voronoi cells over the sheet footprint."""

from math import isfinite, nan

from matplotlib import colormaps
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.collections import PolyCollection
from matplotlib.figure import Figure
from matplotlib.font_manager import fontManager, FontProperties

from .parameters import DEFAULTS


def voronoi_cells(sites, bounds, neighbors=None):
    """Clip the inspection rectangle to the near side of each perpendicular bisector."""
    left, right, bottom, top = bounds
    cells = []
    for x, y in sites:
        polygon = [(left, bottom), (right, bottom), (right, top), (left, top)]
        for other_x, other_y in (sites if neighbors is None else neighbors):
            dx, dy = other_x - x, other_y - y
            if dx == 0 and dy == 0:
                continue
            mid_x, mid_y = x + dx / 2, y + dy / 2
            clipped = []
            prev_x, prev_y = polygon[-1]
            prev_side = (prev_x - mid_x) * dx + (prev_y - mid_y) * dy
            for curr_x, curr_y in polygon:
                side = (curr_x - mid_x) * dx + (curr_y - mid_y) * dy
                if prev_side * side < 0:
                    fraction = prev_side / (prev_side - side)
                    clipped.append((prev_x + fraction * (curr_x - prev_x),
                                    prev_y + fraction * (curr_y - prev_y)))
                if side <= 0:
                    clipped.append((curr_x, curr_y))
                prev_x, prev_y, prev_side = curr_x, curr_y, side
            polygon = clipped
        cells.append(polygon)
    return cells


def staggered_cells(sites, dx, dy):
    """Translate one Voronoi cell of the continuing lattice to each measured site."""
    # Virtual neighbors define the outline only. They have no measured values.
    neighbors = [(-dx, 0), (dx, 0), (0, -2 * dy), (0, 2 * dy)]
    neighbors.extend((x, y) for x in (-dx / 2, dx / 2) for y in (-dy, dy))
    outline, = voronoi_cells([(0, 0)], (-dx, dx, -dy, dy), neighbors)
    return [[(x + vx, y + vy) for vx, vy in outline] for x, y in sites]


def save_compression_heatmap(grid, output, contact_n=DEFAULTS['contact_force_n'],
                             target_n=DEFAULTS['target_force_n'],
                             sheet_side_mm=DEFAULTS['sheet_side_mm']):
    """Render contact-to-target displacement, with missing sites in grey."""
    sites, values = [], []
    metric = 'x_offset_mm' in grid[0][0]
    for i, row in enumerate(grid):
        for j, point in enumerate(row):
            # Older rectangular result grids contain only row and column indices.
            sites.append((point['x_offset_mm'], point['y_offset_mm'])
                         if metric else (j + 1, i + 1))
            if 'depth_mm' in point:
                depth = point['depth_mm']
                values.append(depth if point.get('ok') and depth is not None else nan)
                continue
            contact, loaded = point['contact_height_mm'], point['height_at_10n_mm']
            values.append(contact - loaded if contact is not None and loaded is not None else nan)

    staggered = metric and len(grid) > 1 and len(grid[0]) == len(grid[1]) + 1
    if staggered:
        dx = grid[0][1]['x_offset_mm'] - grid[0][0]['x_offset_mm']
        dy = grid[1][0]['y_offset_mm'] - grid[0][0]['y_offset_mm']
        cells = staggered_cells(sites, dx, dy)
    else:
        xs, ys = zip(*sites)
        if metric:
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            half = sheet_side_mm / 2
            bounds = (cx - half, cx + half, cy - half, cy + half)
        else:
            bounds = (min(xs) - 0.5, max(xs) + 0.5, min(ys) - 0.5, max(ys) + 0.5)
        cells = voronoi_cells(sites, bounds)

    fig = Figure(figsize=(5.6, 6.2))
    FigureCanvasAgg(fig)
    ax = fig.add_axes([0.04, 0.11, 0.92, 0.78])
    image = PolyCollection(cells, cmap=colormaps['viridis'].with_extremes(bad='#dddddd'),
                           edgecolors='white', linewidths=1.0)
    image.set_array(values)
    image.autoscale()
    ax.add_collection(image)
    ax.set_axis_off()
    ax.set_aspect('equal', adjustable='box', anchor='C')
    ax.margins(0.025)
    ax.autoscale_view()
    for polygon, value in zip(cells, values):
        # Keep even the edge and corner labels inside their clipped cells.
        vx, vy = zip(*polygon)
        label = f'{value:.2f}' if isfinite(value) else '—'
        color = 'black' if not isfinite(value) or image.norm(value) > 0.52 else 'white'
        ax.text(sum(vx) / len(vx), sum(vy) / len(vy), label,
                ha='center', va='center', color=color, fontsize=10)

    font = next((f for f in fontManager.ttflist if f.name.startswith('Noto Sans CJK')), None)
    prop = FontProperties(fname=font.fname) if font else FontProperties()
    title = (f'쿠션 압축 거리 · {contact_n:g} N에서 {target_n:g} N까지' if font else
             f'Cushion compression: {contact_n:g} N to {target_n:g} N')
    ax.set_title(title,
                 fontproperties=prop, fontsize=15, pad=12)
    if any(map(isfinite, values)):
        legend = fig.add_axes([0.18, 0.079, 0.64, 0.022])
        fig.colorbar(image, cax=legend, orientation='horizontal').set_label(
            '압축 거리 (mm)' if font else 'Compression (mm)', fontproperties=prop,
        )
    temporary = output.with_suffix('.tmp')
    fig.savefig(temporary, format='png', dpi=180)
    temporary.replace(output)
