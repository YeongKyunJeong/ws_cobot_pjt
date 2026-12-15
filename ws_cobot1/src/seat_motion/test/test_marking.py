"""marking.py against a fake robot: no ROS network, no DSR_ROBOT2."""

import math
import sys
import types

import pytest

from seat_interfaces.msg import Mark


# Fake modules marking.py imports lazily.
sys.modules.setdefault('DR_common2', types.SimpleNamespace(posx=lambda p: list(p)))
_srv = types.ModuleType('dsr_msgs2.srv')
_srv.MoveStop = types.SimpleNamespace(Request=lambda **k: k)
sys.modules.setdefault('dsr_msgs2', types.ModuleType('dsr_msgs2'))
sys.modules.setdefault('dsr_msgs2.srv', _srv)

from seat_motion.marking import Marking, MarkingError, Stopped, symbol_strokes  # noqa: E402


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    import seat_motion.marking as marking
    monkeypatch.setattr(marking, 'time', types.SimpleNamespace(
        sleep=lambda _: None, monotonic=marking.time.monotonic))


TIP = 25.0                     # pen sticks out 25 mm below the gripper tip
SETTINGS = {
    'expected_tool': 'rg2', 'expected_tcp': 'rg2_tcp',
    'pen_pick_pose': [600.0, 200.0, 300.0, 0.0, 180.0, 0.0],
    'pen_open_mm': 30.0, 'pen_grip_mm': 12.0,
    'pen_abc': [0.0, 180.0, 0.0], 'tip_range_mm': (5.0, 60.0),
}


class FakeRobot:
    """Moves in steps; pushes back once the pen tip is below a surface."""

    DR_FC_MOD_REL = 1
    DR_QSTOP = 1
    DR_SSTOP = 2
    ROBOT_MODE_AUTONOMOUS = 1

    def __init__(self, pen=True):
        self.pos = [500.0, 0.0, 450.0, 0, 180, 0]
        self.target = None
        self.pen = pen               # a pen is in the holder
        self.holding = False
        self.drawn = []              # (x, y) visited while in force control
        self.force_on = False
        self.mode = 0
        self.tool, self.tcp = 'rg2', 'rg2_tcp'

    def surface(self):
        x, y = self.pos[:2]
        if math.hypot(x - 526.25, y + 259.255) < 1:
            return 33.557
        if 300 < x < 620 and -140 < y < 180:
            return 376.36
        return -1e9

    def tip_z(self):
        return self.pos[2] - (TIP if self.holding else 0.0)

    def get_tool(self):
        return self.tool

    def get_tcp(self):
        return self.tcp

    def get_robot_mode(self):
        return self.mode

    def set_robot_mode(self, m):
        self.mode = m

    def amovel(self, p, vel=None, acc=None):
        self.target = list(p)

    def amovec(self, p1, p2, vel=None, acc=None, angle=None):
        self.drawn += [tuple(p1[:2]), tuple(p2[:2])]
        self.target = list(self.pos)

    def movel(self, p, vel=None, acc=None):
        self.pos = list(p)

    def check_motion(self):
        if self.target is None:
            return 0
        step = 2.0
        d = [t - c for t, c in zip(self.target[:3], self.pos[:3])]
        n = math.sqrt(sum(v * v for v in d))
        if n <= step:
            self.pos[:3] = self.target[:3]
            self.target = None
        else:
            self.pos[:3] = [c + v / n * step for c, v in zip(self.pos[:3], d)]
        if self.force_on:
            self.drawn.append(tuple(self.pos[:2]))
        return 2

    def get_tool_force(self):
        dz = self.surface() - self.tip_z()
        return [0.0, 0.0, 5.0 * dz if dz > 0 else 0.0]

    def get_current_posx(self):
        return list(self.pos), 0

    def task_compliance_ctrl(self, stx):
        pass

    def set_desired_force(self, fd, **kw):
        self.force_on = True

    def release_force(self):
        self.force_on = False

    def release_compliance_ctrl(self):
        pass


class FakeGripper:

    def __init__(self, robot):
        self.robot = robot

    def move(self, width):
        r = self.robot
        if width <= SETTINGS['pen_grip_mm'] and r.pen and math.hypot(
                r.pos[0] - 600, r.pos[1] - 200) < 1 and abs(r.pos[2] - 300) < 1:
            r.holding, r.pen = True, False
        elif width >= SETTINGS['pen_open_mm'] and r.holding:
            r.holding = False
            r.pen = math.hypot(r.pos[0] - 600, r.pos[1] - 200) < 1


class FakeNode:

    def create_client(self, *a, **k):
        return None


def make(robot, **extra):
    m = Marking(robot, FakeNode(), FakeGripper(robot), settings=dict(SETTINGS, **extra),
                log=lambda *_: None)
    m._stop = lambda mode: setattr(robot, 'target', None)
    return m


def mark(sym, x=150.0, y=126.0, size=30.0):
    return Mark(symbol=sym, x_mm=x, y_mm=y, size_mm=size, drawn=Mark.PENDING)


def test_shapes_fit_their_size():
    for sym in (Mark.X, Mark.TRI):
        for _, pts in symbol_strokes(sym, 0.0, 0.0, 30.0):
            assert all(math.hypot(x, y) <= 15.0 + 1e-9 for x, y in pts)
    (_, c, r), = symbol_strokes(Mark.O, 10.0, 20.0, 30.0)
    assert c == (10.0, 20.0) and r == 15.0
    tri = symbol_strokes(Mark.TRI, 5.0, 7.0, 30.0)[0][1][:3]
    assert abs(sum(p[0] for p in tri) / 3 - 5.0) < 1e-9
    assert abs(sum(p[1] for p in tri) / 3 - 7.0) < 1e-9


def test_draws_all_marks_and_returns_pen():
    robot = FakeRobot()
    marks, tip, ok = make(robot).run([mark(Mark.X), mark(Mark.O, 60, 78), mark(Mark.TRI)])
    assert ok and [m.drawn for m in marks] == [Mark.OK] * 3
    assert abs(tip - TIP) < 2.5
    assert robot.pen and not robot.holding           # pen back in the holder
    assert robot.mode == 1 and robot.drawn
    # The X's first stroke ends at the robot point of sheet (150+h, 126+h).
    h = 15.0 / math.sqrt(2)
    assert any(math.hypot(x - (305 + 150 + h), y - (-127.5 + 126 + h)) < 1e-6
               for x, y in robot.drawn)


def test_no_pen_skips_marks():
    robot = FakeRobot(pen=False)
    marks, tip, ok = make(robot).run([mark(Mark.X)])
    assert not ok and marks[0].drawn == Mark.SKIPPED and tip == 0.0


def test_refuses_with_wrong_tcp_or_missing_settings():
    robot = FakeRobot()
    robot.tcp = 'flange'
    with pytest.raises(MarkingError):
        make(robot).run([mark(Mark.X)])
    with pytest.raises(MarkingError):
        make(FakeRobot(), pen_abc=None).run([mark(Mark.X)])


def test_pause_keeps_pen_and_lifts():
    robot = FakeRobot()
    calls = {'n': 0}

    def stop():
        calls['n'] += 1
        return 'pause' if calls['n'] > 200 else None
    m = make(robot)
    with pytest.raises(Stopped) as e:
        m.run([mark(Mark.X)], should_stop=stop)
    assert e.value.kind == 'pause' and m.holding_pen and robot.holding
    assert not robot.force_on
