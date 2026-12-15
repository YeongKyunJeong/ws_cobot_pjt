"""
Sheet mm to robot base mm.

task_manager sends press points in sheet coordinates (mm, the 27-point grid
and the points inspection_node picks). motion_server turns them into robot
coordinates here.

Reference (team table of the 27 points, z = 374): sheet axes run along robot
+x and +y, and grid point 1 (sheet 30, 30) is robot (335, -97.5). So every
sheet point is robot = sheet + (305, -127.5), e.g. point 27 (240, 270) is
robot (545, 142.5).

    frame = SheetFrame()
    bx, by = frame.to_robot(30.0, 30.0)     # (335.0, -97.5)

If the sponge turns out to sit at an angle, pass yaw_deg (rotation of the
sheet axes about point 1, counterclockwise seen from above).
"""

import math

POINT1_SHEET = (30.0, 30.0)
POINT1_ROBOT = (335.0, -97.5)
PRESS_Z_MM = 374.0               # start height of the reference table


class SheetFrame:
    """Turn sheet (x, y) mm into robot base (x, y) mm."""

    def __init__(self, point1_robot=POINT1_ROBOT, yaw_deg=0.0, point1_sheet=POINT1_SHEET):
        self._r = (float(point1_robot[0]), float(point1_robot[1]))
        self._s = (float(point1_sheet[0]), float(point1_sheet[1]))
        a = math.radians(yaw_deg)
        self._c, self._n = math.cos(a), math.sin(a)

    def to_robot(self, x, y):
        """Return the robot base (x, y) of sheet point (x, y)."""
        a, b = x - self._s[0], y - self._s[1]
        return (self._r[0] + a * self._c - b * self._n,
                self._r[1] + a * self._n + b * self._c)

    def to_sheet(self, bx, by):
        """Return the sheet (x, y) of robot base point (bx, by)."""
        dx, dy = bx - self._r[0], by - self._r[1]
        return (self._s[0] + dx * self._c + dy * self._n,
                self._s[1] - dx * self._n + dy * self._c)
