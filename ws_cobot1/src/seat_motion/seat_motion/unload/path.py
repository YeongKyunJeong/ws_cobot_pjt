"""BASE poses at the active GripperDA_v1 TCP. Units are mm and degrees."""
from typing import NamedTuple

from seat_interfaces.msg import InspectionResult as R


class Step(NamedTuple):
    stage: str
    command: str
    target: tuple | float
    reference: str = ''


POINTS = {
    'push': ((442.46, 250.13, 90.04, 125.29, -178.47, -58.44),
             (29.77, 21.89, 83.21, -1.6, 74.75, 206.45)),
    'push_end': ((442.47, 88.04, 90.05, 125.39, -178.47, -58.34),
                 (11.49, 13.88, 94.08, -1.5, 71.42, 188.22)),
    # Offline M0609 FK waypoint to split the wrist rotation before regrasp.
    'clear': ((477.35, -30.88, 416.02, 32.91, 159.01, 166.72),
              (-15., 10., 50., 16., 105., 125.)),
    'grasp': ((456.45, -185.84, 108.19, 89.47, 127.92, 178.96),
              (-45.05, 44.53, 63.91, 36.55, 109.29, 44.73)),
    'lift': ((398.99, -93.82, 411.91, 140.35, -171.83, -131.53),
             (-10.93, 8.11, 49.5, -4.37, 115.15, 75.07)),
    'transfer': ((585.05, 1.56, 498.98, 172.05, -129.75, -101.27),
                 (5.22, 1.07, 62.3, -10.95, 67.5, 91.44)),
    'pass': ((556.45, 506.49, 381.33, 84.22, 110.22, 171.44),
             (20.08, 28.29, 61.84, 67.76, 65.79, 91.12)),
}


# Sort slot by grade (Unload.action): 1 PASS, 2 REWORK, 3 FAIL and MANUAL.
SLOT_OF_GRADE = {R.PASS: 1, R.REWORK: 2, R.FAIL: 3, R.MANUAL: 3}
# REWORK / FAIL place = the PASS place moved along BASE -X (same height and tool angle).
SLOT_DX_MM = {1: 0., 2: -250., 3: -500.}


def shift(p, y=0., z=0., x=0.):
    return (p[0]+x, p[1]+y, p[2]+z, *p[3:])


# The push stops this far short of the taught push_end (BASE +Y, the push runs -Y):
# 12-17 the sheet went 5 mm too far for the regrasp.
PUSH_SHORT_MM = 5.0
PUSH_END = shift(POINTS['push_end'][0], y=PUSH_SHORT_MM)


def pass_plan(slot=1):
    start = POINTS['push'][0]
    end = PUSH_END
    retreat = shift(end, y=30.)
    grasp = POINTS['grasp'][0]
    # Provisional clearance points require fixture validation before commissioning.
    return [
        Step('push', 'width', 96.),
        Step('push', 'jx', shift(start, z=100.), 'push'),
        Step('push', 'line', start, 'push'),
        Step('push', 'line', end, 'push_end'),
        Step('push', 'line', retreat, 'push_end'),
        Step('grasp', 'jx', shift(retreat, z=100.), 'push_end'),
        Step('grasp', 'jx', POINTS['clear'][0], 'clear'),
        Step('grasp', 'jx', shift(grasp, z=100.), 'grasp'),
        Step('grasp', 'jx', grasp, 'grasp'),
        Step('grasp', 'width', 15.),
        Step('grasp', 'jx', POINTS['lift'][0], 'lift'),
        Step('place', 'jx', POINTS['transfer'][0], 'transfer'),
        Step('place', 'jx', shift(POINTS['pass'][0], x=SLOT_DX_MM[slot]), 'pass'),
        Step('place', 'width', 96.),
        Step('place', 'home', ()),
    ]
