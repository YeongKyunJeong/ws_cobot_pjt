"""
PRESS27 grid: 27 points in nominal sponge coordinates (mm).

The origin is the corner of the L-shaped guide. There are 6 rows that alternate
between 5 points and 4 points. Point numbers run 1 to 27, row by row from the
origin side (small y first), and within each row by increasing x.
InspectionResult.thickness_map and stiffness_map use the same order.

With width = height = 300 and margin = 30 this gives the plan's grid:
rows at y = 30, 78, 126, 174, 222, 270, the 5-point rows at x = 30, 90, ..., 270,
and the 4-point rows at x = 60, 120, 180, 240.
"""

ROWS = 6


def grid27(width_mm=300.0, height_mm=300.0, margin_mm=30.0):
    """Return the 27 (x, y) points in point-number order."""
    span_x = width_mm - 2 * margin_mm
    span_y = height_mm - 2 * margin_mm
    pts = []
    for r in range(ROWS):
        y = margin_mm + r * span_y / (ROWS - 1)
        if r % 2 == 0:
            xs = [margin_mm + c * span_x / 4 for c in range(5)]
        else:
            xs = [margin_mm + (c + 0.5) * span_x / 4 for c in range(4)]
        pts.extend((x, y) for x in xs)
    return pts


def is_edge(index, points):
    """
    Tell whether point `index` (0-based) is in the edge group (13 points).

    Edge = on the outer rows or the outer columns of the grid.
    """
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x, y = points[index]
    eps = 1e-6
    return (abs(x - min(xs)) < eps or abs(x - max(xs)) < eps
            or abs(y - min(ys)) < eps or abs(y - max(ys)) < eps)
