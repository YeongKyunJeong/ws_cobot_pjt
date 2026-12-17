"""marking.py against a fake robot: no ROS network, no DSR_ROBOT2."""

import math
import sys
import types

import pytest

from seat_interfaces.msg import Mark


# Fake modules marking.py imports lazily.
sys.modules.setdefault('DR_common2', types.SimpleNamespace(
    posx=lambda p: list(p), posj=lambda p: list(p)))
try:                           # the real one when Doosan's workspace is sourced, so
    import dsr_msgs2.srv        # noqa: F401  other tests that import it still work
except ImportError:
    _srv = types.ModuleType('dsr_msgs2.srv')
    _srv.MoveStop = types.SimpleNamespace(Request=lambda **k: k)
    sys.modules['dsr_msgs2'] = types.ModuleType('dsr_msgs2')
    sys.modules['dsr_msgs2.srv'] = _srv

from seat_motion.marking import Marking, MarkingError, Stopped, symbol_strokes  # noqa: E402
from seat_motion.marking import SETTINGS as REAL  # noqa: E402


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    import seat_motion.marking as marking
    monkeypatch.setattr(marking, 'time', types.SimpleNamespace(
        sleep=lambda _: None, monotonic=marking.time.monotonic))


SAFE_Z = REAL['safe_z']        # heights follow marking.py, so tuning them keeps tests
TIP = 60.0                     # pen tip below the gripper tip
SETTINGS = {'retries': 2, 'start_wait_s': 0.0}  # else: the real SETTINGS in marking.py
PEN = (296.86, 255.18, 111.52)


class FakeRobot:
    """Moves in steps; pushes back once the gripper/pen tip is below a surface."""

    DR_FC_MOD_REL = 1
    DR_QSTOP = 1
    DR_SSTOP = 2
    DR_HOME_TARGET_USER = 1
    DR_BASE = 0
    ROBOT_MODE_AUTONOMOUS = 1
    HOME = [368.0, 6.2, 217.0, 45.0, 180.0, -135.0]      # fkin of J3 = J5 = 90, J6 180 (TCP 208)

    def __init__(self, pen=True):
        self.pos = list(self.HOME)
        self.target = None
        self.pen = pen               # a pen is in the holder
        self.holding = False
        self.drawn = []              # (x, y) visited while in force control
        self.moves = []              # (from, to) of every linear move
        self.force_on = False
        self.mode = 0
        self.tool, self.tcp = 'Tool Weight', 'GripperDA_v1'
        self.fail_amovel = 0         # next n amovel calls return -1
        self.no_touch = 0            # next n probes find no sheet
        self.homed = 0
        self.vels = []               # vel of every amovel
        self.draw_vels = []          # vel of every amovec
        self.drop_after = None       # drop the pen after this many strokes
        self.touched = False         # the pen touched the sheet since the last release

    def surface(self):
        x, y = self.pos[:2]
        if self.no_touch:
            return -1e9
        if 300 < x < 620 and -140 < y < 180:
            return REAL['sheet_top_z']
        return -1e9

    def get_tool(self):
        return self.tool

    def get_tcp(self):
        return self.tcp

    def get_robot_mode(self):
        return self.mode

    def set_robot_mode(self, m):
        self.mode = m

    def amovel(self, p, vel=None, acc=None):
        if self.fail_amovel:
            self.fail_amovel -= 1
            return -1
        self.moves.append((list(self.pos), list(p)))
        self.vels.append(vel)
        self.target = list(p)
        return 0

    def get_current_solution_space(self):
        return 2

    def amovejx(self, p, vel=None, acc=None, sol=None):
        return self.amovel(p, vel=vel, acc=acc)

    def amovec(self, p1, p2, vel=None, acc=None, angle=None):
        self.draw_vels.append(vel)
        self.drawn += [tuple(p1[:2]), tuple(p2[:2])]
        self.target = list(self.pos)
        return 0

    def movel(self, p, vel=None, acc=None):
        self.pos = list(p)
        return 0

    def fkin(self, j, ref=None):
        return list(self.HOME)

    def amovej(self, j, vel=None, acc=None):
        assert list(j) == REAL['home']
        self.homed += 1
        self.moves.append((list(self.pos), list(self.HOME)))
        self.target = list(self.HOME)
        return 0

    def check_motion(self):
        if self.target is None:
            return 0
        step = 2.0
        d = [t - c for t, c in zip(self.target[:3], self.pos[:3])]
        n = math.sqrt(sum(v * v for v in d))
        if n <= step:
            self.pos = list(self.target)
            self.target = None
        else:
            self.pos[:3] = [c + v / n * step for c, v in zip(self.pos[:3], d)]
        if self.holding and self.surface() > self.pos[2] - TIP:
            self.drawn.append(tuple(self.pos[:2]))
            self.touched = True
        return 2

    def get_tool_force(self):
        dz = self.surface() - (self.pos[2] - (TIP if self.holding else 0.0))
        in_holder = math.dist(self.pos[:2], PEN[:2]) < 8 and self.pos[2] < PEN[2]
        if self.holding and in_holder:
            dz = PEN[2] - self.pos[2]        # the pen sits on the holder's bottom
        return [0.0, 0.0, 5.0 * dz if dz > 0 else 0.0]

    def get_current_posx(self):
        return list(self.pos), 0

    def task_compliance_ctrl(self, stx):
        return 0

    def set_desired_force(self, fd, **kw):
        self.force_on = True
        return 0

    def release_force(self):
        if self.touched and self.drop_after is not None:
            self.drop_after -= 1
            if self.drop_after == 0:
                self.holding = False
        self.touched = False
        self.force_on = False

    def release_compliance_ctrl(self):
        pass


class FakeGripper:

    def __init__(self, robot):
        self.robot = robot
        self.fail = 0
        self.cmd = 110.0

    def width_mm(self):
        return 17.0 if self.robot.holding and self.cmd < 17 else self.cmd

    def move(self, width):
        from seat_motion.gripper import GripperError
        if self.fail:
            self.fail -= 1
            raise GripperError('no answer')
        self.cmd = width
        r = self.robot
        at_holder = math.dist(r.pos[:3], PEN) < 9     # return is pen_return_offset_mm off
        if width <= 2.0 and r.pen and at_holder:
            r.holding, r.pen = True, False
        elif width >= 50.0 and r.holding:
            r.holding = False
            r.pen = at_holder


class FakeNode:

    def create_client(self, *a, **k):
        return None


def make(robot, logger=None, **extra):
    m = Marking(robot, FakeNode(), FakeGripper(robot), settings=dict(SETTINGS, **extra),
                logger=logger, log=lambda *_: None)
    m._stop = lambda mode: setattr(robot, 'target', None)
    return m


def mark(sym, x=455.0, y=-1.5, size=30.0):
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


def test_draws_all_marks_returns_pen_and_goes_home():
    robot = FakeRobot()
    marks, tip, ok = make(robot).run([mark(Mark.X), mark(Mark.O, 365, -49.5), mark(Mark.TRI)])
    assert ok and [m.drawn for m in marks] == [Mark.OK] * 3
    assert robot.pen and not robot.holding           # pen back in the holder
    assert robot.mode == 1 and robot.drawn and robot.homed == 1
    assert robot.pos == robot.HOME and abs(tip - TIP) < 2.5
    h = 15.0 / math.sqrt(2)                          # X's first stroke ends at (455+h, -1.5+h)
    assert any(math.hypot(x - (455 + h), y - (-1.5 + h)) < 1e-6 for x, y in robot.drawn)


def test_turns_only_in_the_air_and_holder_moves_are_vertical():
    robot = FakeRobot()
    make(robot).run([mark(Mark.X)])
    for a, b in robot.moves:
        if robot.HOME in (a, b):          # joint moves out of / back to home may turn
            continue
        if any(abs(p - q) > 0.05 for p, q in zip(a[3:], b[3:])):     # angle changes
            assert a[2] >= SAFE_Z - 0.1 and b[2] >= SAFE_Z - 0.1
        if math.dist(b[:3], PEN) < 1 or math.dist(a[:3], PEN) < 1:   # into / out of the holder
            assert math.dist(a[:2], b[:2]) < 0.1
        if math.dist(a[:2], b[:2]) > 30:                             # long moves only up high
            assert a[2] >= SAFE_Z - 0.1 and b[2] >= SAFE_Z - 0.1


def test_robot_call_failure_is_retried():
    robot = FakeRobot()
    robot.fail_amovel = 1
    m = make(robot)
    m.grip.fail = 1
    marks, _, ok = m.run([mark(Mark.O)])
    assert ok and marks[0].drawn == Mark.OK and robot.pen


def test_no_touch_retries_then_skips_but_finishes(tmp_path):
    from seat_motion.marking_log import MarkingLog
    robot = FakeRobot()
    robot.no_touch = 1
    log = MarkingLog(str(tmp_path), echo=None)
    m = make(robot, logger=log)
    real = m._probe

    def probe(*a):                       # the sheet is missing for 3 tries
        robot.no_touch = 1 if probe.n < 3 else 0
        probe.n += 1
        return real(*a)
    probe.n = 0
    m._probe = probe
    marks, _, ok = m.run([mark(Mark.O), mark(Mark.X)])
    assert not ok and marks[0].drawn == Mark.SKIPPED and marks[1].drawn == Mark.OK
    assert robot.pen and robot.homed == 1
    files = sorted(p.name for p in tmp_path.iterdir())
    assert any(f.startswith('run_') for f in files)
    table = [f for f in files if f.startswith('marking_')]
    assert table, files
    if 'marking_strokes.csv' in table:
        rows = (tmp_path / 'marking_strokes.csv').read_text(encoding='utf-8-sig').splitlines()
        assert len(rows) == 1 + 3 + 2    # header, 3 failed tries of O, 2 strokes of X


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
        return 'pause' if calls['n'] > 400 else None
    m = make(robot)
    with pytest.raises(Stopped) as e:
        m.run([mark(Mark.X)], should_stop=stop)
    assert e.value.kind == 'pause' and m.holding_pen and robot.holding
    assert not robot.force_on


def test_no_pen_in_holder_skips_all_and_goes_home():
    robot = FakeRobot(pen=False)
    marks, _, ok = make(robot).run([mark(Mark.X), mark(Mark.O)])
    assert not ok and [m.drawn for m in marks] == [Mark.SKIPPED] * 2
    assert not robot.drawn and robot.homed == 1


def test_dropped_pen_skips_the_rest():
    robot = FakeRobot()
    robot.drop_after = 1                 # the pen falls out after the first stroke
    marks, _, ok = make(robot).run([mark(Mark.X), mark(Mark.O)])
    assert not ok and [m.drawn for m in marks] == [Mark.SKIPPED] * 2
    assert robot.homed == 1


def test_speed_scales_moves_but_not_the_probe():
    from seat_motion.marking import SETTINGS as S
    robot = FakeRobot()
    make(robot).run([mark(Mark.O)], speed_pct=30)
    assert S['probe_vel'] in robot.vels                       # probe: unchanged
    assert S['travel_vel'] * 0.3 in robot.vels                # travel: 30 %
    assert S['travel_vel'] not in robot.vels
    assert robot.draw_vels == [S['draw_vel'] * 0.3]           # drawing: 30 %
    robot = FakeRobot()
    make(robot).run([mark(Mark.O)], speed_pct=0)              # floor: min_speed_scale
    assert S['travel_vel'] * S['min_speed_scale'] in robot.vels


def test_wait_ignores_idle_before_the_move_starts():
    robot = FakeRobot()
    m = make(robot, start_wait_s=0.5)
    m._f0 = 0.0
    seq = [0, 0, 0, 2, 2, 0]                  # controller still idle right after amovel
    robot.check_motion = lambda: seq.pop(0) if len(seq) > 1 else seq[0]
    m._wait()
    assert seq == [0]                         # waited for the move to start, then finish


def test_virtual_touch_draws_without_a_sheet():
    robot = FakeRobot()
    robot.get_tool_force = lambda: [0.0] * 6         # emulator: no contact force
    marks, tip, ok = make(robot, virtual_touch=True).run([mark(Mark.O)])
    assert ok and marks[0].drawn == Mark.OK and tip == sum(REAL['pen_tip_mm']) / 2


def test_empty_hand_stays_low_at_the_holder():
    robot = FakeRobot()
    make(robot).run([mark(Mark.O)])
    from seat_motion.marking import SETTINGS as S
    clear = S['free_z']
    first, last = robot.moves[0][1], robot.moves[-2][1]          # out of home / before home
    assert abs(first[2] - clear) < 0.1 and abs(last[2] - clear) < 0.1


def test_log_keeps_drawing_and_insert_numbers(tmp_path):
    import openpyxl
    from seat_motion.marking_log import MarkingLog, RUN_COLUMNS, STROKE_COLUMNS
    old = openpyxl.Workbook()                        # a log from before the new columns
    old.active.title = 'runs'
    old['runs'].append(RUN_COLUMNS[:5])
    old.create_sheet('strokes').append(STROKE_COLUMNS[:5])
    old.save(tmp_path / 'marking_log.xlsx')
    robot = FakeRobot()
    make(robot, logger=MarkingLog(str(tmp_path), echo=None)).run([mark(Mark.O)])
    assert any(p.name.startswith('marking_log_old_') for p in tmp_path.iterdir())
    wb = openpyxl.load_workbook(tmp_path / 'marking_log.xlsx')
    run = dict(zip(RUN_COLUMNS, list(wb['runs'].iter_rows(values_only=True))[1]))
    stroke = dict(zip(STROKE_COLUMNS, list(wb['strokes'].iter_rows(values_only=True))[1]))
    assert run['반납 xy 어긋남(mm)'] is not None and run['반납 xy 어긋남(mm)'] < 1.0
    assert stroke['그릴 때 평균 힘(N)'] is not None
    assert stroke['그릴 때 z 최저(mm)'] <= stroke['그릴 때 z 최고(mm)']
    assert stroke['접촉 끊김(s)'] is not None


class SpikyRobot(FakeRobot):
    """One 3 N Fz spike in the air during each probe (a fast move just ended)."""

    def __init__(self):
        super().__init__()
        self.reads = 0

    def get_tool_force(self):
        self.reads += 1
        f = super().get_tool_force()
        if self.holding and self.target is not None and f[2] == 0.0:
            self.moving_reads = getattr(self, 'moving_reads', 0) + 1
            if self.moving_reads % 3 == 0:
                f[2] += 3.0
        return f


def test_a_force_spike_in_the_air_is_not_a_touch():
    robot = SpikyRobot()
    marks, tip, ok = make(robot).run([mark(Mark.X)])
    assert ok and abs(tip - TIP) < 2.5               # touched the sheet, not the spike


def test_drawing_presses_into_the_sheet_without_force_control():
    robot = FakeRobot()
    _, _, ok = make(robot).run([mark(Mark.X)])
    assert ok and robot.drawn and not robot.force_on
    assert min(z for _, (_, _, z, *_) in robot.moves) < REAL['sheet_top_z'] + TIP


def test_pen_is_let_go_only_once_it_sits_in_the_holder():
    robot = FakeRobot()
    _, _, ok = make(robot).run([mark(Mark.X)])
    assert ok and robot.pen
    seat = [b for a, b in robot.moves if math.dist(b[:2], PEN[:2]) < 8 and b[2] < PEN[2]]
    assert seat and seat[-1][2] == pytest.approx(PEN[2] - 5.0)   # aimed 5 mm lower


def test_air_force_offset_is_not_a_touch():
    # Fz reads up to +3 N over the zero while the pen goes down in the air (12-17)
    robot = FakeRobot()
    real = robot.get_tool_force
    robot.get_tool_force = lambda: [0.0, 0.0, real()[2] + (2.9 if robot.target else 0.0)]
    m = make(robot)
    _, _, ok = m.run([mark(Mark.X)])
    assert ok and m._tip == pytest.approx(TIP, abs=2.5)


def test_insert_that_never_moves_keeps_the_pen():
    # 12-17: the insert did not run and the pen was let go 30 mm above the holder
    robot = FakeRobot()
    real = robot.amovel

    def amovel(p, vel=None, acc=None):
        if math.dist(p[:2], PEN[:2]) < 8 and p[2] < PEN[2]:
            return 0                         # accepted, but the arm never moves
        return real(p, vel=vel, acc=acc)
    robot.amovel = amovel
    with pytest.raises(MarkingError):
        make(robot).run([mark(Mark.X)])
    assert robot.holding and not robot.pen
