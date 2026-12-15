from seat_motion.gripper import virtual_command, width_command
from seat_motion.sheet_frame import SheetFrame

# Team reference table: the 27 press points in robot base mm (z = 374).
REFERENCE = [
    (335, -97.5), (395, -97.5), (455, -97.5), (515, -97.5), (575, -97.5),
    (365, -49.5), (425, -49.5), (485, -49.5), (545, -49.5),
    (335, -1.5), (395, -1.5), (455, -1.5), (515, -1.5), (575, -1.5),
    (365, 46.5), (425, 46.5), (485, 46.5), (545, 46.5),
    (335, 94.5), (395, 94.5), (455, 94.5), (515, 94.5), (575, 94.5),
    (365, 142.5), (425, 142.5), (485, 142.5), (545, 142.5),
]

# The plan's grid (seat_task.grid.grid27 with 300 mm and margin 30).
GRID = ([(x, 30.0) for x in (30, 90, 150, 210, 270)]
        + [(x, 78.0) for x in (60, 120, 180, 240)]
        + [(x, 126.0) for x in (30, 90, 150, 210, 270)]
        + [(x, 174.0) for x in (60, 120, 180, 240)]
        + [(x, 222.0) for x in (30, 90, 150, 210, 270)]
        + [(x, 270.0) for x in (60, 120, 180, 240)])


def test_grid_matches_reference_table():
    f = SheetFrame()
    for (sx, sy), (rx, ry) in zip(GRID, REFERENCE):
        bx, by = f.to_robot(sx, sy)
        assert abs(bx - rx) < 1e-9 and abs(by - ry) < 1e-9


def test_round_trip_with_yaw():
    f = SheetFrame(yaw_deg=1.5)
    for p in ((30.0, 30.0), (270.0, 270.0), (150.0, 126.0)):
        q = f.to_sheet(*f.to_robot(*p))
        assert abs(q[0] - p[0]) < 1e-9 and abs(q[1] - p[1]) < 1e-9


def test_gripper_commands():
    assert width_command(80) == '800'
    assert width_command(200) == '1100'
    assert width_command(-5) == '0'
    assert abs(float(virtual_command(110)) - -0.558505) < 1e-6
    assert abs(float(virtual_command(0)) - 0.785398) < 1e-6
