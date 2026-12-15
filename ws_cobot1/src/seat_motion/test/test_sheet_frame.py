import math

from seat_motion.gripper import virtual_command, width_command
from seat_motion.sheet_frame import SheetFrame


TAUGHT_O = (578.25, 146.784)
TAUGHT_X = (331.1, 141.793)


def test_first_point_is_30mm_below_origin():
    f = SheetFrame(TAUGHT_O, TAUGHT_X)
    bx, by = f.to_robot(30.0, 30.0)
    assert abs(math.hypot(bx - TAUGHT_O[0], by - TAUGHT_O[1]) - 30.0) < 1e-9
    assert by < TAUGHT_O[1] - 29.0          # robot -y


def test_round_trip_and_xcorner():
    f = SheetFrame(TAUGHT_O, TAUGHT_X)
    assert abs(f.length_mm - 247.2) < 0.1
    x, y = f.to_sheet(*TAUGHT_X)
    assert abs(x - (30.0 + f.length_mm)) < 1e-9 and abs(y) < 1e-9
    for p in ((30.0, 30.0), (270.0, 270.0), (150.0, 126.0)):
        q = f.to_sheet(*f.to_robot(*p))
        assert abs(q[0] - p[0]) < 1e-9 and abs(q[1] - p[1]) < 1e-9


def test_gripper_commands():
    assert width_command(80) == '800'
    assert width_command(200) == '1100'
    assert width_command(-5) == '0'
    assert abs(float(virtual_command(110)) - -0.558505) < 1e-6
    assert abs(float(virtual_command(0)) - 0.785398) < 1e-6
