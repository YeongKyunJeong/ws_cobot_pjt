"""
Sheet mm to robot base mm, from two taught points.

task_manager sends press points in sheet coordinates (mm, the 27-point grid
and the points inspection_node picks). motion_server turns them into robot
coordinates with the two points taught on the sponge's +y edge:

    origin   the +x,+y end (sponge_origin)
    xcorner  the -x,+y end (sponge_xcorner)

Sheet x runs from origin toward xcorner. Sheet y runs into the sponge (robot
-y). origin_in_sheet says where the taught origin sits in sheet coordinates.
The default (30, 0) puts grid point 1 (30, 30) 30 mm from origin in robot -y.

    frame = SheetFrame(origin=(578.25, 146.784), xcorner=(331.1, 141.793))
    bx, by = frame.to_robot(30.0, 30.0)
"""

import math


class SheetFrame:
    """Turn sheet (x, y) mm into robot base (x, y) mm."""

    def __init__(self, origin, xcorner, origin_in_sheet=(30.0, 0.0)):
        ox, oy = float(origin[0]), float(origin[1])
        dx, dy = float(xcorner[0]) - ox, float(xcorner[1]) - oy
        length = math.hypot(dx, dy)
        if length < 1.0:
            raise ValueError('origin and xcorner are the same point')
        self.length_mm = length                     # taught edge length
        self.yaw_deg = math.degrees(math.atan2(dy, dx))
        self._u = (dx / length, dy / length)        # sheet +x in robot
        self._v = (-self._u[1], self._u[0])         # sheet +y in robot
        self._o = (ox, oy)
        self._s = (float(origin_in_sheet[0]), float(origin_in_sheet[1]))

    def to_robot(self, x, y):
        """Return the robot base (x, y) of sheet point (x, y)."""
        a, b = x - self._s[0], y - self._s[1]
        return (self._o[0] + a * self._u[0] + b * self._v[0],
                self._o[1] + a * self._u[1] + b * self._v[1])

    def to_sheet(self, bx, by):
        """Return the sheet (x, y) of robot base point (bx, by)."""
        dx, dy = bx - self._o[0], by - self._o[1]
        return (self._s[0] + dx * self._u[0] + dy * self._u[1],
                self._s[1] + dx * self._v[0] + dy * self._v[1])
