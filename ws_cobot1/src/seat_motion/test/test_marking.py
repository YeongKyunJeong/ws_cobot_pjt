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
# else: the real SETTINGS in marking.py. probe_rezero_s is in seconds and the fake
# moves 2 mm a poll: off here, on in its own test.
SETTINGS = {'retries': 2, 'start_wait_s': 0.0, 'probe_rezero_s': False,
            'probe_link_file': False,
            # the fake holder geometry below was laid out for these (real: [0, 1.3], 22)
            'pen_return_offset_mm': [5.0, 0.0], 'pen_seat_tol_mm': 12.0,
            'draw_on_surface': False}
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
        # the pen draws touching the sheet too (12-18: drawn at the touch height)
        if self.holding and self.surface() > self.pos[2] - TIP - 0.5:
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
    for _, *pts in symbol_strokes(Mark.O, 10.0, 20.0, 30.0):     # two arcs on the circle
        assert all(abs(math.hypot(x - 10.0, y - 20.0) - 15.0) < 1e-9 for x, y in pts)
    tri = {p for _, pts in symbol_strokes(Mark.TRI, 5.0, 7.0, 30.0) for p in pts}
    assert len(tri) == 3
    assert abs(sum(p[0] for p in tri) / 3 - 5.0) < 1e-9
    assert abs(sum(p[1] for p in tri) / 3 - 7.0) < 1e-9


def test_strokes_run_toward_plus_x_and_plus_y():
    # 12-18: each stroke ends at higher x + y than it starts (ties: +y)
    for sym in (Mark.X, Mark.TRI, Mark.O):
        for st in symbol_strokes(sym, 0.0, 0.0, 30.0):
            a, b = (st[1][0], st[1][-1]) if st[0] == 'line' else (st[1], st[3])
            assert b[0] + b[1] > a[0] + a[1] - 1e-9
            if abs((b[0] + b[1]) - (a[0] + a[1])) < 1e-9:
                assert b[1] > a[1]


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
            lean = math.tan(math.radians(REAL['pen_cap_tilt_deg']))    # along the cap's tilt
            assert abs(b[1] - a[1]) < 0.1
            dx = b[0] - a[0]                 # straight down, or along the cap's tilt
            assert abs(dx) < 0.1 or abs(dx - (b[2] - a[2]) * lean) < 0.1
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
    assert robot.draw_vels == [S['draw_vel'] * 0.3] * 2       # drawing: 30 % (two arcs)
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
    near = [b for a, b in robot.moves if math.dist(b[:2], PEN[:2]) < 8]
    assert min(b[2] for b in near) == pytest.approx(PEN[2] - 5.0)    # aimed 5 mm lower
    # 12-18 17:29: no back-off before opening: let go while still pressed in
    assert near[-2][2] < PEN[2] and near[-1][2] > PEN[2] + 50     # aimed in, then up empty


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
        if robot.holding and math.dist(p[:2], PEN[:2]) < 8 and p[2] < PEN[2] + 20:
            return 0                         # accepted, but the arm never moves
        return real(p, vel=vel, acc=acc)
    robot.amovel = amovel
    with pytest.raises(MarkingError):
        make(robot).run([mark(Mark.X)])
    assert robot.holding and not robot.pen


class RimRobot(FakeRobot):
    """
    The pen holder has a top rim_mm above the seat and a 1.5 mm hole at hole_xy.

    Positions are the gripper's. A compliant move aimed below the holder rests on it
    (rim or seat) and counts as done, still pushing (push_z); amove_spiral walks a
    spiral in BASE XY at that push, so over the hole the pen drops.
    """

    DR_AXIS_Z = 2

    def __init__(self, hole_xy=PEN[:2], rim_mm=20.0, seat=PEN[2]):
        super().__init__()
        self.hole, self.rim_mm, self.seat = tuple(hole_xy), rim_mm, seat
        self.path = []
        self.spirals = 0
        self.push_z = None

    def floor(self):
        d = math.dist(self.pos[:2], self.hole)
        if not self.holding or not self.drawn or d > 25:   # only on the way back
            return -1e9
        return self.seat if d < 1.5 else PEN[2] + self.rim_mm

    def amovel(self, p, vel=None, acc=None):
        self.path = []                                 # a new move ends the spiral
        self.push_z = p[2]
        return super().amovel(p, vel=vel, acc=acc)

    def amove_spiral(self, rev, rmax, lmax, vel, acc, axis, ref):
        self.spirals += 1
        cx, cy = self.pos[:2]
        n = int(rev * 2 * math.pi * rmax / 0.4)
        self.path = [(cx + rmax * i / n * math.cos(2 * math.pi * rev * i / n),
                      cy + rmax * i / n * math.sin(2 * math.pi * rev * i / n))
                     for i in range(1, n + 1)]
        self.target = list(self.pos)
        return 0

    def check_motion(self):
        if self.path and self.target is not None:
            self.pos[:2] = self.path.pop(0)
            if self.force_on:                          # resting on the holder, falls 3 mm a poll
                self.pos[2] = max(self.floor() - 0.8, self.pos[2] - 3.0)
            elif self.push_z is not None and self.push_z < self.pos[2]:   # spring push
                self.pos[2] = max(self.floor() - 0.8, self.push_z, self.pos[2] - 3.0)
            if not self.path:
                self.target = None
            return 2
        self.path = []
        st = super().check_motion()
        stop = self.floor() - 1.2
        if self.pos[2] < stop:                        # the holder stops the arm
            self.pos[2] = stop
            if self.target is not None and self.target[2] < stop:
                self.blocked = getattr(self, 'blocked', 0) + 1
                if self.blocked > 5:                  # compliant: the move ends there
                    self.target, self.blocked = None, 0
                    return 0
                return 2
        return st

    def get_current_posx(self):
        if self.force_on and not self.path and self.floor() > -1e8:
            self.pos[2] = max(self.floor() - 0.8, self.pos[2] - 3.0)   # pushed down
        return super().get_current_posx()

    def get_tool_force(self):
        f = self.floor()
        if f > -1e8:
            return [0.0, 0.0, 6.0 * max(0.0, f - self.pos[2])]
        return super().get_tool_force()


def test_pen_on_the_rim_is_found_by_the_spiral(tmp_path):
    from seat_motion.marking_log import MarkingLog, RUN_COLUMNS
    import openpyxl
    robot = RimRobot(hole_xy=(PEN[0] + 2.5, PEN[1]))   # 2.5 mm off where it lands
    make(robot, logger=MarkingLog(str(tmp_path), echo=None)).run([mark(Mark.X)])
    assert robot.spirals == 1
    assert robot.pen and not robot.holding
    run = dict(zip(RUN_COLUMNS, list(load_runs(openpyxl, tmp_path))[1]))
    assert run['반납 나선 탐색'] == '찾음'
    assert run['반납 첫 멈춤 z 차이(mm)'] > 5
    assert run['반납 z 차이(mm)'] < 1.0


def test_rim_within_the_seat_tolerance_is_pressed_then_searched():
    # 12-18 13:59: stop +20 on the rim, inside the 22 mm tolerance: the press does
    # not move it, so it spirals instead of failing.
    robot = RimRobot(hole_xy=(PEN[0] + 2.5, PEN[1]))
    make(robot, pen_seat_tol_mm=22.0).run([mark(Mark.X)])
    assert robot.spirals == 1 and robot.pen and not robot.holding


def load_runs(openpyxl, path):
    return openpyxl.load_workbook(path / 'marking_log.xlsx')['runs'].iter_rows(values_only=True)


def test_pen_seated_at_once_needs_no_search():
    robot = RimRobot(hole_xy=(PEN[0] + 5.0, PEN[1]))     # hole where the return aims
    make(robot).run([mark(Mark.X)])
    assert robot.spirals == 0 and robot.pen


def test_no_hole_on_a_high_rim_keeps_the_pen():
    robot = RimRobot(hole_xy=(PEN[0] + 20.0, PEN[1]), rim_mm=20.0)
    with pytest.raises(MarkingError):
        make(robot).run([mark(Mark.X)])
    assert robot.spirals >= 1 and robot.holding and not robot.pen


def test_pen_pressed_in_close_to_the_pick_height_is_left_there():
    robot = RimRobot(hole_xy=(PEN[0] + 5.0, PEN[1]), seat=PEN[2] + 2.0)   # snug part
    make(robot).run([mark(Mark.X)])
    assert robot.spirals == 0 and robot.pen


def test_pen_still_half_out_after_the_press_is_kept():
    # 12-18 13:00: +9.5 mm counted as seated. Now the press must reach 3 mm.
    robot = RimRobot(hole_xy=(PEN[0] + 5.0, PEN[1]), seat=PEN[2] + 6.0)
    with pytest.raises(MarkingError):
        make(robot).run([mark(Mark.X)])
    assert robot.spirals == 0 and robot.holding and not robot.pen


def test_pen_sliding_down_beside_the_cap_is_kept():
    robot = RimRobot(seat=PEN[2] - 40.0)        # the 'hole' is the gap beside the cap
    with pytest.raises(MarkingError):
        make(robot).run([mark(Mark.X)])
    assert robot.spirals >= 1 and robot.holding and not robot.pen


def test_draw_height_above_the_stop_per_stroke():
    m = make(FakeRobot(), draw_up_from_stop_mm=[10.0, 15.0])
    got = []
    for m._stroke_no in (1, 2, 3):
        got.append(m._up_from_stop())
    assert got == [10.0, 15.0, 15.0]
    assert make(FakeRobot(), draw_up_from_stop_mm=7.0)._up_from_stop() == 7.0


def test_search_off_keeps_the_old_return():
    robot = RimRobot()                       # on the rim 19 mm up: the old return fails
    with pytest.raises(MarkingError):
        make(robot, pen_search=False).run([mark(Mark.X)])
    assert robot.spirals == 0 and robot.holding


def test_moving_force_offset_in_the_air_is_zeroed_out(monkeypatch):
    # 12-18: Fz steps up 4 N (over touch_n 3.5) once the probe moves (compliance)
    import types
    from seat_motion import marking
    clock = [0.0]                                    # sleep moves this clock: polls are 20 ms

    def sleep(dt):
        clock[0] += dt
    monkeypatch.setattr(marking, 'time', types.SimpleNamespace(
        sleep=sleep, monotonic=lambda: clock[0]))
    robot = FakeRobot()
    real = robot.get_tool_force
    robot.get_tool_force = lambda: [0.0, 0.0, real()[2] + (4.0 if robot.target else 0.0)]
    m = make(robot)
    m.run([mark(Mark.X)])
    assert abs(m._tip - TIP) > 2.5                       # no re-zero: 'touched' in the air
    robot = FakeRobot()
    real2 = robot.get_tool_force
    robot.get_tool_force = lambda: [0.0, 0.0, real2()[2] + (4.0 if robot.target else 0.0)]
    m = make(robot, probe_rezero_s=(0.0, 0.05))
    _, _, ok = m.run([mark(Mark.X)])
    assert ok and m._tip == pytest.approx(TIP, abs=2.5), (ok, m._tip)   # touched the sheet


def test_second_run_starts_from_the_inspection_thickness():
    # 12-18: run 1 fixed start, learns k = touch - inspection contact; run 2 linked.
    # The fake sheet top is REAL['sheet_top_z']; this 'inspection' says 160 everywhere.
    surface = [(x, y, 160.0) for x in range(300, 621, 24) for y in range(-140, 181, 24)]
    robot = FakeRobot()
    m = make(robot)
    starts = []
    real_probe = m._probe

    def probe(x, y, z_from, z_to):
        starts.append(z_from)
        return real_probe(x, y, z_from, z_to)
    m._probe = probe
    m.run([mark(Mark.X)], surface=surface)
    fixed = REAL['sheet_top_z'] + REAL['pen_tip_mm'][1] + REAL['approach_mm']
    assert starts == [pytest.approx(fixed)] * 2 and m._link_k is not None
    touch = REAL['sheet_top_z'] + TIP
    assert m._link_k == pytest.approx(touch - 160.0, abs=2.5)
    starts.clear()
    k = m._link_k                                         # run 2 learns again at its end
    m.run([mark(Mark.X)], surface=surface)
    assert all(s == pytest.approx(160.0 + k + REAL['approach_mm']) for s in starts)
    assert all(s < fixed - 2.0 for s in starts)          # starts closer to the sheet


def _sheet_zs(robot):
    return [p[2] for _, p in robot.moves if 300 < p[0] < 620 and p[1] < 200]


def test_draws_at_the_inspected_sheet_height():
    # 12-18: start 5 mm above the inspection's height (pen tip at its contact),
    # stop at the light touch and draw there.
    robot = FakeRobot()
    # the fake moves faster than the real-time zero window: no re-zero here
    m = make(robot, draw_on_surface=True, surface_rezero_s=False)
    contact = REAL['sheet_top_z'] + TIP - m.s['pen_len_mm']      # the fake sheet's top
    surface = [(x, y, contact) for x in range(300, 621, 24) for y in range(-140, 181, 24)]
    starts = []
    real_probe = m._probe

    def probe(x, y, z_from, z_to, **kw):
        starts.append((z_from, kw.get('touch_n')))
        return real_probe(x, y, z_from, z_to, **kw)
    m._probe = probe
    marks, _, ok = m.run([mark(Mark.X)], surface=surface)
    top = contact + m.s['pen_len_mm']
    assert ok and starts == [(pytest.approx(top + m.s['approach_mm']), 0.5)] * 2
    assert top - 6.0 < m._stop_z <= top          # stopped at the touch (the fake steps 2.5 mm)
    assert sum(abs(z - m._stop_z) < 0.01 for z in _sheet_zs(robot)) >= 2   # drawn there


def test_sheet_height_never_brings_the_tip_near_the_floor():
    surface = [(x, y, 100.0) for x in range(300, 621, 24) for y in range(-140, 181, 24)]
    robot = FakeRobot()
    m = make(robot, draw_on_surface=True)
    m.run([mark(Mark.X)], surface=surface)
    floor = m.s['floor_z_mm'] + m.s['pen_len_mm'] + m.s['floor_clear_mm']
    assert min(_sheet_zs(robot)) == pytest.approx(floor)


def _on_sheet_robot(z):
    robot = FakeRobot()
    robot.holding = True
    robot.pos = [455.0, -1.5, z, *robot.HOME[3:]]
    return robot


def test_a_stop_in_the_air_steps_down_to_the_sheet():
    # 12-18 16:12: stopped in the air on a moving-Fz dip; at rest Fz is the air value
    top = REAL['sheet_top_z'] + TIP                      # pen tip on the sheet
    robot = _on_sheet_robot(top + 2.0)
    m = make(robot)
    assert m._confirm_touch(455.0, -1.5, top - 20.0, 0.0, True)
    assert top - 1.0 < m._stop_z < top                   # half-mm steps until it pushes
    assert m._touch_z == m._stop_z


def test_a_move_that_ends_on_the_sheet_counts_as_a_touch():
    # 12-18 16:02: the move ended on the sponge before any touch reading: no retry
    top = REAL['sheet_top_z'] + TIP
    robot = _on_sheet_robot(top - 1.0)
    m = make(robot)
    assert m._confirm_touch(455.0, -1.5, top - 1.0, 0.0, False)
    assert m._stop_z == pytest.approx(top - 1.0) and not robot.moves


def test_no_sheet_down_to_the_bottom_is_no_touch():
    robot = _on_sheet_robot(300.0)
    robot.no_touch = 1
    m = make(robot)
    assert not m._confirm_touch(455.0, -1.5, 297.0, 0.0, True)


def test_press_in_keeps_the_xy_where_the_pen_went_in():
    # 12-18: re-aimed from where the pen was, soft XY walked it -y by 9 mm
    robot = FakeRobot()
    robot.holding = True
    p = list(REAL['pen_pick_pose'])
    robot.pos = [p[0] + 5.0, p[1] + 1.3, p[2] + 6.0, *p[3:]]
    m = make(robot, pen_cap_tilt_deg=REAL['pen_cap_tilt_deg'])
    m._press_in(p, {}, fail=False)
    xy = {tuple(round(v, 3) for v in b[:2]) for _, b in robot.moves}
    assert xy == {(round(p[0] + 5.0, 3), round(p[1] + 1.3, 3))}
    assert REAL['pen_cap_tilt_deg'] == 0.0               # straight down (user, 12-18)


def test_a_light_touch_steps_down_until_the_pen_draws():
    # 12-18 16:57: symbol 1 stopped at +0.8..1 N and drew no line
    top = REAL['sheet_top_z'] + TIP
    robot = _on_sheet_robot(top - 0.2)                  # 1.0 N in the fake (5 N/mm)
    m = make(robot)
    assert m._confirm_touch(455.0, -1.5, top - 20.0, 0.0, False)
    assert m._touch_z == pytest.approx(top - 0.2)       # the touch stays where it was
    assert m._stop_z == pytest.approx(top - 0.2 - m.s['surface_draw_mm'])   # one move down


def test_a_soft_sheet_stops_after_the_extra_steps():
    top = REAL['sheet_top_z'] + TIP
    robot = _on_sheet_robot(top - 0.2)
    m = make(robot, surface_draw_n=99.0)
    assert m._confirm_touch(455.0, -1.5, top - 20.0, 0.0, False)
    assert m._stop_z == pytest.approx(top - 0.2 - m.s['surface_draw_mm']
                                      - 0.5 * m.s['surface_draw_steps'])


def test_extra_steps_never_draw_above_the_touch():
    # 12-18 17:28: the measured z rose under compliance; the draw went 16 mm up
    top = REAL['sheet_top_z'] + TIP
    robot = _on_sheet_robot(top - 0.2)
    m = make(robot, surface_draw_n=99.0)
    real_now = m._now

    def rising():
        p = list(real_now())
        p[2] += 2.5 * len(robot.moves)          # the reading walks up each step
        return p
    m._now = rising
    m._touch_z = None
    assert m._confirm_touch(455.0, -1.5, top - 20.0, 0.0, False)
    assert m._stop_z <= m._touch_z - m.s['surface_draw_mm'] + 1e-6


def test_air_steps_are_aimed_down_even_if_the_reading_stays_up():
    # 12-18 19:57: under compliance the measured z stayed up on the sponge; steps from it
    # never pushed hard enough (41 s, 'no touch'). Aimed steps go down and find it.
    top = REAL['sheet_top_z'] + TIP
    robot = _on_sheet_robot(top + 2.0)
    robot.get_tool_force = lambda: [0.0, 0.0, max(0.0, 5.0 * (top - 1.5 - robot.pos[2]))]
    m = make(robot)
    real_now = m._now
    m._now = lambda: [*real_now()[:2], max(real_now()[2], top), *real_now()[3:]]
    assert m._confirm_touch(455.0, -1.5, top - 20.0, 0.0, True)
    zs = [b[2] for _, b in robot.moves]
    assert all(b < a for a, b in zip(zs, zs[1:])) and zs[-1] < top - 1.5


def test_feedback_only_while_drawing():
    robot = FakeRobot()
    seen = []
    m = make(robot)
    m.run([mark(Mark.X)], feedback=lambda i, f: seen.append(m._track is not None))
    assert seen and all(seen)
