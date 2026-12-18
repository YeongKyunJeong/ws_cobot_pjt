"""
Pen marking (steps 7 to 9): pick the pen, draw the marks, put the pen back.

Starts and ends with the robot at home (Load and Inspect also end there).
Coordinates are robot base mm (the same frame as the 27-point table).

motion_server's Mark Action calls Marking.run(). Everything about the pen is
in this file. It moves the robot with DSR_ROBOT2 (Launch + DR_init style):

    dsr = init_dsr(dsr_node)                  # once per process
    marking = Marking(dsr, dsr_node, Gripper(other_node), logger=MarkingLog())
    marks, tip_mm, ok = marking.run(goal.marks, feedback=fb, should_stop=check,
                                    speed_pct=cell_state.speed_pct)

Rules (see the integration notes):
- dsr_node is only for DSR_ROBOT2: never add it to an executor. DSR_ROBOT2
  waits on it with spin_until_future_complete.
- The gripper must use another node that an executor spins in a thread.
- run() blocks. Every move is amovel/amovec plus a polling loop, so a pause
  or emergency stop is seen within ~20 ms: should_stop() returns None,
  'pause' or 'estop'. Pause: soft stop, release force, lift the pen, keep it
  in hand. Estop: quick stop in place, release force, no lift.
- Before moving, run() checks the robot's Tool and TCP names and puts the
  robot in autonomous mode.

Moves near the pen holder and the sponge: the pen is held tilted and its tip
sits 50 to 60 mm below the gripper, so the robot never moves sideways low
down. It goes up to safe_z (100 mm above the sponge top), moves across, turns
to the new angle in the air, then goes straight down (and the reverse). Going
home it also turns to the home angle in the air before the joint move.

Pen check: the gripper width is read after the pick and after every stroke.
Below pen_min_width_mm the pen was missed or dropped (EX-08): the remaining
marks are SKIPPED and the robot goes home.

Speed: run(speed_pct=...) takes CellState.speed_pct (read when the Mark
Action starts). Every move and the pen drawing are scaled by speed_pct / 100
(vel and acc, never below min_speed_scale); the probe that finds the sheet is
not scaled, so the touch force stays the same at any speed.

Per stroke: probe down until the pen touches, then draw in position control
draw_press_mm below the touch height (the sponge gives under the pen), then
lift. (Force control lifted the pen 5-7 mm off the sponge on 12-17.)

Failures (a robot call that fails, a move that times out, a gripper that does
not answer, a stroke that never touches) are retried up to `retries` times
after a recovery (stop, release force, go up to safe_z). A stroke that still
fails is SKIPPED; a pen that is still not in the fingers after the pick tries
skips every mark (EX-08). A return or home that still fails raises
MarkingError. Pause and emergency stop are never retried.
"""

import json
import math
import os
import time

from seat_interfaces.msg import Mark


SETTINGS = {
    # Safety: the robot does not move unless these match the controller.
    'expected_tool': 'Tool Weight',
    'expected_tcp': 'GripperDA_v1',

    # Pen holder: TCP pose that grips the pen [x, y, z, a, b, c].
    'pen_pick_pose': [296.860, 255.180, 111.520, 95.65, 155.55, -80.76],
    'pen_open_mm': 50.0,            # gripper width to release the pen
    'pen_grip_mm': 2.0,             # gripper width to hold the pen
    # Drawing: the pick angle turned -90 deg about the vertical (the pen stays
    # vertical). The pick angle itself cannot reach the far row at drawing height.
    'pen_abc': [5.65, 155.55, -80.76],
    'leave_sol': 2,                 # solution space of the joint move out of home
    'joint_vel': 50.0, 'joint_acc': 60.0,       # deg/s for leaving home (vel was 30)
    'pen_tip_mm': (55.0, 65.0),     # (min, max) pen tip below the gripper tip: 60 measured 12-17
    'pen_min_width_mm': 15.0,       # gripper narrower than this = no pen (pen is 15-20 mm)

    # Sheet: TCP z where the gripper tip touches the sponge top. From the 12-17
    # inspection runs: the closed fingers reach 0 N at TCP z 168 (166-172 over
    # the sheet, force fit 2-5 N). The taught 174.71 is the air above it; 144.71
    # (12-17) started every probe with the pen already in the sponge.
    # 12-17 evening: the sponge top measured at 135 for marking; with the 60 mm pen
    # the first strokes touched at TCP 192-194 (= 135 + 60 - a little).
    'sheet_top_z': 135.0,

    # Home at the end of run(): joint pose [j1..j6] in degrees, or 'user' for
    # the user home set in DART.
    'home': [0.0, 0.0, 90.0, 0.0, 90.0, 180.0],   # = motion_server HOME_JOINTS (J6 180)
    'home_vel': 50.0, 'home_acc': 60.0,         # deg/s, deg/s^2 (vel was 30)

    'safe_z': 274.71,               # travel height = sponge top + 100 mm (TCP)
    'approach_mm': 5.0,             # start probing this far above the expected touch (was 8)
    'probe_depth_mm': 20.0,         # no touch within this depth = failed stroke
    'stroke_lift_mm': 10.0,         # lift between strokes of one symbol (12-18: was 15)

    # Contact = force change above this. While the pen goes down in the air Fz reads
    # +1.5-2 N (up to +2.95 N) over the zero (12-17 bag), and that offset stays after
    # contact, so 3.5 N here is about 1.5 N on the sponge.
    'touch_n': 3.5,                 # (was 1.0, then 1.5: the air offset set it off)
    'touch_polls': 3,               # ... in this many polls in a row (20 ms each)
    # 12-18: under the probe compliance Fz steps up ~2.5 N once the move starts
    # and keeps creeping up in the air (12-18 12:29: 3 -> 5.6 -> 6.6 N), so 3 of 6
    # strokes stopped in the air (touch 201 / 198.7 / 198.9, the sheet ~193). Take the
    # zero again from the moving Fz in this window (s after the start); no touch before
    # its end. The earliest touch is approach_mm / probe_vel = 1 s after the start.
    'probe_rezero_s': (0.25, 0.55),     # False = off
    # 12-18 thickness link: each touch also gives k = pen touch z - the
    # inspection's contact z at that spot (12-18: 30.6, 31.9 mm). A run starts from the
    # fixed height (sheet_top_z) until an earlier run learned k (the median of its
    # touches); then each stroke starts at contact + k + approach_mm. So in one cell
    # session the 1st sheet uses the fixed height, the 2nd and later the link.
    'probe_link': True,
    # 12-18: the sheet height from the inspection guides the pen, a light touch
    # decides it. 14:00 the 3.5 N stop came 13 mm deep. Now: surface = TCP with the pen
    # tip at the inspection contact (contact + pen_len_mm). Start approach_mm (5) above
    # it, go down at probe_vel; the Fz offset of the moving arm is zeroed in the air
    # (surface_rezero_s after the move starts, 5 mm/s: 1.5-4.5 mm down), then stop at
    # surface_touch_n and draw right there. Floor (bare table, TCP) 115.9: thickness =
    # contact - floor; the tip never goes below floor + floor_clear_mm.
    # No inspection data: the old probe.
    'draw_on_surface': True,
    'pen_len_mm': 45.0,             # pen tip below the gripper tip (user, 12-18)
    'surface_press_mm': 0.0,
    'surface_touch_n': 0.5,
    'surface_rezero_s': (0.3, 0.9),
    # 12-18 16:02: the first try ended its move at 201.8 with the pen just on the sponge
    # (soft Z lags ~3 mm), before any touch reading: 'no touch'. Go deeper.
    'surface_depth_mm': 20.0,       # no touch this far below the surface: failed stroke
    # 12-18 16:12: a touch read while moving (the moving Fz offset dips when the arm
    # slows) stopped the pen in the air: after the stop Fz was back to its air value.
    # So every stop is checked at rest: Fz (median) minus the air Fz at rest before the
    # move must be >= surface_confirm_n (touch on the sponge: +1.5..+2.2 N, air -0.4).
    # Else step down surface_step_mm at a time (at rest, same check) to the bottom.
    'surface_confirm_n': 0.8,
    'surface_step_mm': 0.5,
    # 12-18 16:57: symbol 1 stopped at +0.8..1 N (0.1-0.3 mm into the sponge) and drew
    # no line; symbol 2 had stepped 3.8 mm in and drew well. After the touch, keep
    # stepping down (at rest, same check) until Fz is >= surface_draw_n, at most
    # surface_draw_steps more steps (3 mm).
    # 12-18 18:02: every stroke needed the full 3 mm (1.4-1.8 N) and the 6 checks took
    # ~4.4 s a stroke. Now one move surface_draw_mm below the touch, one check, then at
    # most surface_draw_steps more 0.5 mm steps (4 mm in all).
    'surface_draw_n': 1.8,
    'surface_draw_mm': 3.0,
    'surface_draw_steps': 2,
    'surface_rest_s': 0.25,         # wait at rest before each check (compliance settles)
    'surface_air_settle_s': 0.4,    # extra wait before the air reading (the arm floats
                                    # up). 12-18 18:02: was 0.6
    'floor_z_mm': 115.9,
    'floor_clear_mm': 5.0,
    # k is also saved here and read at the next start, so after one learning run the
    # first sheet of a later session starts linked too (False: keep k in memory only).
    'probe_link_file': '~/.ros_cobot_real/marking_link.json',
    'probe_link_max_shift_mm': 25.0,    # the linked start stays this close to the fixed one
    'touch_settle_s': 0.35,         # wait after the move before the zero force (12-18:
                                    # was 0.5; 0.2 before that):
    'touch_zero_n': 10,             # Fz swings by 1-3 N right after a fast move;
                                    # the zero is the median of this many readings
    'contact_lost_n': 0.3,          # while drawing, below this = pen off the sheet (logged)
    # Draw this far below the touch height. 1 mm (12-17) pressed the pen up into the
    # fingers stroke after stroke (touch z 194 -> 182) and tilted it: 0 = just touching.
    'draw_press_mm': 0.0,
    # 12-18: probe under task compliance, stop at touch_n, then draw
    # draw_up_from_stop_mm above where the pen stopped (draw_from_stop False =
    # draw_press_mm below the touch). Old behaviour: both False.
    'probe_compliance': True,
    'probe_stiffness': [3000, 3000, 1000, 200, 200, 200],   # N/m, Nm/rad: soft Z only
    'draw_from_stop': True,
    # A single number for every stroke, or one value per stroke of the run (the last
    # repeats). 12-18: 6 mm for every stroke (10 / 15 mm on the 12:09 run).
    'draw_up_from_stop_mm': 6.0,

    # Speeds raised within the joint speeds of the robot-tested fast Load / Unload
    # (max 58-80 deg/s); accelerations kept: marking already peaks near their max
    # (J4 ~100 deg/s^2). Measured from cell_runs 2026-12-17 bags.
    'travel_vel': 200.0, 'travel_acc': 300.0,   # mm/s, mm/s^2 (vel was 150)
    'probe_vel': 8.0, 'probe_acc': 50.0,     # 12-18 18:05: was 5 (the touch is checked
                                             # at rest since 16:12, so a faster descent is ok)
    'draw_vel': 40.0, 'draw_acc': 130.0,        # 12-18: was 30, 100
    'turn_vel': 80.0, 'turn_acc': 120.0,        # deg/s for turning in the air (vel was 60)
    'free_z': 240.0,                # empty hand: move at this TCP z (base), not safe_z
    'pen_insert_mm': 30.0,          # last part of the pen return, under compliance
    # aim this far below the pick height (negative: above) ... 12-18: was 5;
    # -3 never goes deeper than 3 mm above where the pen was taken out, so the
    # marker cap is not pressed fully shut (a fully shut cap holds the pen too tight)
    # 12-18 12:10: the pen stopped at the cap's mouth; aim lower again (the 5 N stop
    # and the 1 mm relieve keep it from being pressed fully shut)
    'pen_insert_extra_mm': 5.0,
    'pen_insert_n': 5.0,            # ... and stop there or at this force (pen seated)
                                    # (12-18 12:10: 3 N stopped at +18..27 mm, at the cap's
                                    # mouth; 5 N reached +6..11 on 12-17, not fully shut)
                                    # (12-18: was 5; a hard push jams the pen in the cap)
    # 12-18: [5, +1.3]. 13:59 at x 0 the pen sat on the rim (+15.7..+20.9 mm, 12 N
    # did not move it) and looked -x of the cap: the cap is +x of the pick pose, as the
    # old +5 had it (bag FK: every pen that went in was +4.5..+5.3 x). y +1.3: the stiff
    # XY insert still drifts -1.3..-2.0 mm in y.
    'pen_return_offset_mm': [5.0, 1.3],
    # soft XY to find the hole; Z 1000 (12-18: was 3000) so the stop overshoots less
    # (one return reached 26 N)
    # 12-18 12:3x: soft XY (300) let the pen slide a little to -y at the start of
    # the insert; stiff XY keeps it where it was sent (the spiral does the search)
    'pen_insert_stiffness': [3000, 3000, 1000, 200, 200, 200],
    # 12-18 17:29: backing 1 mm out under compliance lifted the seated pen before the
    # grip opened. Open while still pressed in (0 = off).
    'pen_relieve_mm': 0.0,
    'pen_pull_mm': 15.0,            # 12-18: pick: pull the pen this far out slowly
                                    # (probe speed) before the fast lift (0 = off)
    # 12-18 hole search: past returns stopped 6-11 mm above the pick height
    # (the pen on the holder's rim). Stopped higher than pen_seat_tol_mm: press
    # down lightly (force control) and spiral in BASE XY until the pen drops.
    'pen_search': True,             # False: the old return (no search)
    # The holder is a marker cap: the OK returns (+6..+11 mm) were the pen in the cap,
    # held by its snug part. Higher than this: on the cap's rim, search.
    # 12-18: 22 (was 12). The first stop was +17.4..+17.9 mm in 4 runs, at the same
    # xy where a retry then went in: the cap's mouth grips the tip, it is in the hole. So
    # press it in; only a stop higher than this (+26 with a bad grip) is the rim (spiral).
    'pen_seat_tol_mm': 22.0,
    # 12-18 13:00: the 5 N stop left the pen +9.5 mm out of the cap and that
    # counted as seated. Once in the hole, back up pen_search_air_mm, push down
    # pen_press_n under force control until pen_press_to_mm above the pick height
    # (no deeper: a pen jammed in the cap does not come out) or pen_press_s, then it
    # must be within pen_seated_mm of the pick height, else fail with the pen held.
    # 12-18 15:21: all 3 returns went in (first stop +6.5..+10) but the press
    # stalled at +4.9..+5.1 every time: k 1 N/mm aimed 2 mm below = only ~7 N left
    # there. Now a stiffer Z spring (pen_press_stiffness) re-aimed every 0.2 s to
    # pen_press_n below the pen: a steady ~pen_press_n push down to the pick height,
    # never aimed deeper than pen_press_below_mm (seated: k * 2 = 6 N, no jam).
    'pen_press_n': 20.0,            # steady push while it sinks (N)
    'pen_press_below_mm': 2.0,      # never aim deeper than this below the pick height
    'pen_press_s': 4.0,             # give up pushing after this long
    # Z 3 N/mm to push; soft XY / tilt so the pen lines up with the cap by itself
    'pen_press_stiffness': [1000, 1000, 3000, 100, 100, 100],
    # 12-18: the pen in the cap leans 5-10 deg counter-clockwise about base +Y (user):
    # its axis goes down toward -x. Press (and pull out at the pick) along that axis:
    # x moves tan(tilt) per mm of z. Negative = the other way; 0 = straight down.
    # 12-18 16:20 (user): no tilt, straight down (and straight up at the pick).
    'pen_cap_tilt_deg': 0.0,
    'pen_seated_mm': 3.0,
    # 12-18 13:59: a press that leaves the pen above this is on the rim, not in the
    # hole: spiral search instead of failing (in the hole the press goes below it).
    'pen_in_hole_mm': 12.0,
    'pen_cap_low_mm': 4.0,          # after a search: in the cap only if it stops above
                                    # pick z - this (lower = slid down beside the cap)
    'pen_search_n': 3.0,            # downward force while spiralling (N)
    'pen_search_r_mm': 3.0,         # spiral radius (12-18 12:10: 8 mm dragged the nib out
    'pen_search_rev': 2.0,          # of the cap's mouth); turns: 1.5 mm between rings
    'pen_search_air_mm': 1.5,       # lift off the rim before the force starts (a force
                                    # started while pressing did not push: it rose)
    'pen_search_vel': 10.0, 'pen_search_acc': 40.0,
    'pen_search_drop_mm': 2.5,      # the pen fell this far: in the hole, stop

    'min_speed_scale': 0.1,         # speed_pct below 10 % still moves at 10 %
    'retries': 2,                   # extra tries after a failure
    'motion_timeout_s': 30.0,       # one move longer than this (at 100 %) = failure
    'start_wait_s': 0.5,            # idle right after a move command = not started yet
    'virtual_touch': False,         # emulator (no sheet): touch = expected pen tip height
}


class MarkingError(RuntimeError):
    """Not ready, or a step still failed after its retries."""


class Stopped(Exception):
    """Pause or emergency stop. kind is 'pause' or 'estop'."""

    def __init__(self, kind):
        super().__init__(kind)
        self.kind = kind


class StepError(RuntimeError):
    """One try failed (robot call, timeout, gripper, no touch); retry it."""


class PenMissing(StepError):
    """The gripper closed narrower than the pen: missed on the pick; retry it."""


class PenLost(Exception):
    """No pen in the fingers after all pick tries, or dropped while drawing."""


# ------------------------------------------------------------------ shapes

def symbol_strokes(symbol, cx, cy, size_mm):
    """
    Return the strokes of one symbol in robot base mm.

    Each stroke is ('line', [(x, y), ...]) drawn without lifting, or
    ('circle', (cx, cy), r). Every symbol fits in a circle of diameter size_mm
    centered on (cx, cy). The triangle's centroid is (cx, cy).
    """
    r = size_mm / 2.0

    def at(a):
        return (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))

    if not DRAW_PLUS_XY:                  # the old strokes
        if symbol == Mark.O:
            return [('circle', (cx, cy), r)]
        if symbol == Mark.X:
            h = r / math.sqrt(2.0)
            return [('line', [(cx - h, cy - h), (cx + h, cy + h)]),
                    ('line', [(cx - h, cy + h), (cx + h, cy - h)])]
        if symbol == Mark.TRI:
            pts = [at(a) for a in (90.0, 210.0, 330.0)]
            return [('line', pts + [pts[0]])]
        raise ValueError(f'unknown symbol {symbol}')
    # 12-18: every stroke runs toward +x / +y as far as the shape allows.
    if symbol == Mark.O:                  # two arcs from 225 deg to 45 deg
        return [('arc', at(225.0), at(135.0), at(45.0)),
                ('arc', at(225.0), at(315.0), at(45.0))]
    if symbol == Mark.X:
        return [_plus_xy(at(225.0), at(45.0)), _plus_xy(at(315.0), at(135.0))]
    if symbol == Mark.TRI:
        top, left, right = at(90.0), at(210.0), at(330.0)
        return [_plus_xy(left, right), _plus_xy(left, top), _plus_xy(right, top)]
    raise ValueError(f'unknown symbol {symbol}')


DRAW_PLUS_XY = True        # 12-18: False = the old strokes (one-line triangle, full circle)


def _plus_xy(a, b):
    """One line from a to b or b to a: dx + dy >= 0, a tie goes toward +y."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx + dy < -1e-9 or (abs(dx + dy) <= 1e-9 and dy < 0):
        a, b = b, a
    return ('line', [a, b])


def stroke_start(stroke):
    if stroke[0] == 'arc':
        return stroke[1]
    if stroke[0] == 'circle':
        (cx, cy), r = stroke[1], stroke[2]
        return cx + r, cy
    return stroke[1][0]


# ------------------------------------------------------------------ robot

def init_dsr(dsr_node, robot_id='dsr01', model='m0609', timeout_s=10.0):
    """
    Point DR_init at dsr_node and import DSR_ROBOT2 (once per process).

    DSR_ROBOT2 calls its services without waiting for them and with no
    timeout. A request sent before the client has found the server can be
    lost, and the call then hangs. So wait here until the services are found.
    """
    import DR_init
    DR_init.__dsr__id = robot_id
    DR_init.__dsr__model = model
    DR_init.__dsr__node = dsr_node
    import DSR_ROBOT2
    from rclpy.client import Client
    deadline = time.monotonic() + timeout_s
    for name in ('_ros2_get_current_tool', '_ros2_get_current_tcp', '_ros2_check_motion',
                 '_ros2_get_current_posx', '_ros2_movel', '_ros2_get_tool_force'):
        cli = getattr(DSR_ROBOT2, name, None)
        if isinstance(cli, Client) and not cli.wait_for_service(
                timeout_sec=max(0.1, deadline - time.monotonic())):
            raise MarkingError(f'두산 서비스 없음: {cli.srv_name} (드라이버가 켜져 있나?)')
    return DSR_ROBOT2


class Marking:
    """Draw the marks of one sheet with the pen."""

    def __init__(self, dr, dsr_node, gripper, settings=None, logger=None, log=print):
        from dsr_msgs2.srv import MoveStop
        self.dr = dr
        self._node = dsr_node
        self.grip = gripper
        self.s = dict(SETTINGS, **(settings or {}))
        self.logger = logger
        self._print = log
        self.holding_pen = False
        self._stop_cli = dsr_node.create_client(MoveStop, 'dsr_controller2/motion/move_stop')
        self._should_stop = lambda: None
        self._feedback = None
        self._index = 0
        self._f0 = 0.0
        self._touch_z = None
        self._stop_z = None
        self._stroke_no = 0                   # strokes started in this run (retries count once)
        self._fmax = 0.0
        self._at_home = False
        self._track = None            # [(t, force, z)] while drawing or inserting
        self._draw = {}               # stats of the last drawing, for the log
        self._scale = 1.0
        self._tip = None
        self._no_width_logged = False

    def log(self, text):
        if self.logger:
            self.logger.msg(text)
        elif self._print:
            self._print(text)

    # ---------------------------------------------------------------- public

    def check_ready(self):
        """Refuse to move unless settings are filled and Tool/TCP match."""
        missing = [k for k, v in self.s.items() if v is None]
        if missing:
            raise MarkingError('marking 설정이 비어 있음: ' + ', '.join(missing))
        for attempt in range(1 + self.s['retries']):
            tool, tcp = self.dr.get_tool(), self.dr.get_tcp()
            if tool != -1 and tcp != -1:
                break
            self._retry_note('Tool/TCP 읽기', 'service 실패', attempt)
            time.sleep(0.5)
        if tool != self.s['expected_tool'] or tcp != self.s['expected_tcp']:
            raise MarkingError(f'Tool/TCP가 다름: tool={tool!r} tcp={tcp!r} '
                               f'(기대 {self.s["expected_tool"]!r} / {self.s["expected_tcp"]!r})')
        for attempt in range(1 + self.s['retries']):
            if self.dr.get_robot_mode() == self.dr.ROBOT_MODE_AUTONOMOUS:
                return
            self.dr.set_robot_mode(self.dr.ROBOT_MODE_AUTONOMOUS)
            time.sleep(0.3)
        if self.dr.get_robot_mode() != self.dr.ROBOT_MODE_AUTONOMOUS:
            raise MarkingError('로봇을 자동 모드로 바꾸지 못함')

    def forget_pen(self):
        """Call on reset: a person has put the pen back in its holder."""
        self.holding_pen = False

    def run(self, marks, feedback=None, should_stop=None, note='', speed_pct=100,
            surface=None):
        """
        Draw every PENDING mark, return the pen, go home.

        speed_pct is CellState.speed_pct (0-100); the probe is never scaled.
        Returns (marks, pen_tip_mm, ok). ok is False if any mark was SKIPPED.
        Raises Stopped on pause/estop and MarkingError if the robot is not
        ready or the pen could not be picked, returned, or the robot sent home.
        """
        self._should_stop = should_stop or (lambda: None)
        self._feedback = feedback
        self._surface = surface               # [(x, y, inspection contact z)] or None
        self._run_k = []
        if not hasattr(self, '_link_k'):
            self._link_k = self._load_k()     # learned by an earlier run
        if surface and self.s['probe_link']:
            how = (f'k {self._link_k:.1f} mm로 시작 높이 계산' if self._link_k is not None
                   else '이번 시트는 고정 높이, k 학습')
            self.log('두께 연계: ' + how)
        marks = list(marks)
        self._scale = min(1.0, max(self.s['min_speed_scale'], float(speed_pct) / 100.0))
        self._at_home = True                  # every Action starts at home
        if self.logger:
            self.logger.start(dict(self.s, speed_pct=speed_pct), note)
        result, error = 'OK', ''
        self._tip = None
        self._stroke_no = 0
        try:
            self.check_ready()
            try:
                self._attempt('펜 집기', self._pick_pen, self._recover_pick)
                for i, m in enumerate(marks):
                    if m.drawn != Mark.PENDING:
                        continue
                    self._index = i
                    ok = True
                    for k, st in enumerate(symbol_strokes(m.symbol, m.x_mm, m.y_mm,
                                                          m.size_mm)):
                        ok = self._stroke_with_retry(i, m, k, st) and ok
                    m.drawn = Mark.OK if ok else Mark.SKIPPED
                    if not ok:
                        self.log(f'기호 {i + 1} 미표시')
                self._attempt('펜 반납', self._return_pen, self._recover)
                if self._run_k:
                    ks = sorted(self._run_k)
                    self._link_k = ks[len(ks) // 2]
                    self.log(f'두께 연계 k 학습: {self._link_k:.1f} mm '
                             f'({len(ks)}획, {ks[0]:.1f}~{ks[-1]:.1f})')
                    self._save_k(ks)
            except PenLost as e:                    # EX-08: no pen, skip the rest
                result, error = '펜 없음', str(e)
                self.log(f'펜 없음 (EX-08): {e}')
                for m in marks:
                    if m.drawn == Mark.PENDING:
                        m.drawn = Mark.SKIPPED
                self._safe(self._release)
                self._attempt('위로 빼기', self._recover_pick, lambda: None)
            self._attempt('홈 복귀', self._go_home, self._recover)
            if result == 'OK' and not all(m.drawn == Mark.OK for m in marks):
                result = 'SKIPPED 있음'
            tip = self._tip if self._tip is not None else sum(self.s['pen_tip_mm']) / 2
            return marks, float(tip), result == 'OK'
        except Stopped as e:
            result, error = 'STOPPED', e.kind
            raise
        except MarkingError as e:
            result, error = 'FAIL', str(e)
            raise
        except Exception as e:                      # unexpected: record it, then stop
            result, error = 'FAIL', f'예상 못한 오류: {e!r}'
            self._safe(self._release)
            raise MarkingError(error) from e
        finally:
            if self.logger:
                self.logger.finish(marks, result, error)

    # ---------------------------------------------------------------- retry

    def _retry_note(self, what, err, attempt):
        if self.logger:
            self.logger.retry(f'{what} {attempt + 1}회', err)
        else:
            self.log(f'재시도: {what} {attempt + 1}회 ({err})')

    def _attempt(self, what, fn, recover):
        """Run fn; on StepError recover and try again, up to `retries` times."""
        last = None
        for attempt in range(1 + self.s['retries']):
            try:
                return fn()
            except StepError as e:
                last = e
                self._retry_note(what, e, attempt)
                try:
                    recover()
                except StepError as e2:
                    self.log(f'복구 실패: {e2}')
        if isinstance(last, PenMissing):
            raise PenLost(f'{what} {1 + self.s["retries"]}회 모두 펜 없음: {last}')
        raise MarkingError(f'{what} 실패 ({1 + self.s["retries"]}회): {last}')

    def _recover(self):
        """Stop, release force, go straight up to safe_z."""
        self._safe(lambda: self._stop(self.dr.DR_SSTOP))
        self._safe(self._release)
        self._move_z(self.s['safe_z'])

    def _recover_pick(self):
        self._recover()
        self._safe(lambda: self.grip.move(self.s['pen_open_mm']))
        self.holding_pen = False

    def _safe(self, fn):
        try:
            fn()
        except Exception as e:               # recovery must not raise
            self.log(f'복구 중 무시한 오류: {e!r}')

    # ---------------------------------------------------------------- pen

    def _grip(self, width):
        from seat_motion.gripper import GripperError
        try:
            self.grip.move(width)
        except GripperError as e:
            raise StepError(f'그리퍼: {e}')

    def _width(self):
        """Measured gripper width in mm, or None if the gripper cannot tell."""
        get = getattr(self.grip, 'width_mm', None)
        w = get() if get else None
        if w is None and not self._no_width_logged:
            self._no_width_logged = True
            self.log('그리퍼 너비를 읽을 수 없음: 펜 확인 생략 (가상 모드?)')
        return w

    def _pen_in_hand(self):
        """Return (ok, width). ok is True when the width cannot be read."""
        w = self._width()
        return (w is None or w >= self.s['pen_min_width_mm']), w

    def _pick_pen(self):
        if self.holding_pen:
            return
        p = list(self.s['pen_pick_pose'])
        self._grip(self.s['pen_open_mm'])
        self._travel(p)                       # up, across, turn in the air, straight down
        self._grip(self.s['pen_grip_mm'])
        ok, w = self._pen_in_hand()
        self.log(f'펜 잡은 너비: {w if w is None else round(w, 1)} mm')
        if self.logger and self.logger.run is not None:
            self.logger.run['grip_width'] = w
        if not ok:
            raise PenMissing(f'그리퍼 너비 {w:.1f} mm < {self.s["pen_min_width_mm"]} mm')
        self.holding_pen = True
        if self.s.get('pen_pull_mm'):         # slowly out of the cap first (a snug pen)
            out = self._now()
            out[2] += self.s['pen_pull_mm']             # up the cap's axis (tilt in x)
            lean = math.tan(math.radians(self.s.get('pen_cap_tilt_deg', 0.0)))
            out[0] += self.s['pen_pull_mm'] * lean
            self._move(out, 'probe')
        self._move_z(self.s['safe_z'])        # straight up with the pen

    def _return_pen(self):
        """
        Down to just above the holder, then the last part under compliance.

        It aims pen_insert_extra_mm below the pick height and stops there or once
        the force passes pen_insert_n (the pen sits in the holder); only then the
        gripper opens. A move that never starts is sent once more, then it fails
        with the pen still held (12-17: the pen was let go 30 mm above the holder).
        """
        from DR_common2 import posx
        s = self.s
        p = list(s['pen_pick_pose'])
        dx, dy = s['pen_return_offset_mm']
        p[0] += dx
        p[1] += dy
        above = p[:2] + [p[2] + s['pen_insert_mm']] + p[3:]
        low = p[:2] + [p[2] - s['pen_insert_extra_mm']] + p[3:]
        self._travel(above)
        self._call(self.dr.task_compliance_ctrl(stx=list(s['pen_insert_stiffness'])),
                   'task_compliance_ctrl')
        self._zero_force()
        self._track = []
        try:
            vel, acc = self._va('probe')
            if s.get('pen_search'):
                self._insert_with_search(p, above, low, vel, acc)
            else:
                for _ in range(2):
                    self._call(self.dr.amovel(posx(low), vel=vel, acc=acc), 'amovel')
                    self._wait(touch=True, touch_n=s['pen_insert_n'])
                    if self._now()[2] < above[2] - s['pen_insert_mm'] / 2:
                        break                     # went down: seated or at the low point
                else:
                    raise StepError('펜 꽂기 하강이 시작되지 않음 (펜은 쥔 채)')
            self._log_insert(p)
            if s.get('pen_relieve_mm'):
                # Under compliance the target sits below the pen and keeps pushing:
                # aim just above where it is, so the press ends before the grip opens.
                up = self._now()
                up[2] += s['pen_relieve_mm']
                self._call(self.dr.amovel(posx(up), vel=vel, acc=acc), 'amovel')
                self._wait()
            self._grip(s['pen_open_mm'])
        finally:
            self._track = None
            self._safe(self._release)
        self.holding_pen = False
        self._move_z(self._clear_z())         # empty hand: no need to go up to safe_z

    def _summary(self, track):
        """Force and height while drawing: what the log keeps per stroke."""
        if not track:
            return {}
        f = [v for _, v, _ in track]
        z = [v for _, _, v in track]
        lost = sum(t1 - t0 for (t0, f0, _), (t1, _, _) in zip(track, track[1:])
                   if f0 < self.s['contact_lost_n'])
        return {'f_mean': sum(f) / len(f), 'f_min': min(f), 'f_max': max(f),
                'z_min': min(z), 'z_max': max(z), 'lost_s': lost}

    def _insert_with_search(self, p, above, low, vel, acc):
        """
        Compliant descent; on the rim, a light push plus a spiral finds the hole.

        1. Down to low under compliance, stop at pen_insert_n. A move that never
           starts is sent once more.
        2. Stopped within pen_seat_tol_mm of the pick height: seated.
        3. Else (on the rim): press pen_search_n down, spiral in BASE XY around
           where it stopped, and stop once the pen falls pen_search_drop_mm.
           Then straight down from there, under compliance, as in 1.
        4. No drop: the old rule (open if it went down past half the insert,
           else keep the pen and fail).
        """
        from DR_common2 import posx
        s = self.s
        for _ in range(2):
            self._call(self.dr.amovel(posx(low), vel=vel, acc=acc), 'amovel')
            self._wait(touch=True, touch_n=s['pen_insert_n'])
            if self._now()[2] < above[2] - 3.0:
                break                             # it moved
        else:
            raise StepError('펜 꽂기 하강이 시작되지 않음 (펜은 쥔 채)')
        now = self._now()
        z = now[2]
        info = {'stop_dz': z - p[2], 'stop_dx': now[0] - p[0], 'stop_dy': now[1] - p[1],
                'searched': False, 'found': None}
        self.log(f'펜 반납: 첫 멈춤 dx {now[0] - p[0]:+.1f}, dy {now[1] - p[1]:+.1f}, '
                 f'dz {z - p[2]:+.1f} mm (반납 목표 기준)')
        if self.logger and self.logger.run is not None:
            self.logger.run['search'] = info
        if z <= p[2] + s['pen_seat_tol_mm']:
            dz = self._press_in(p, info, fail=False)
            if dz <= s['pen_seated_mm']:
                return
            if dz <= s['pen_in_hole_mm']:
                raise StepError(f'펜이 덜 꽂힘 ({dz:+.1f} mm, 펜은 쥔 채)')
            self.log(f'펜 반납: 눌러도 {dz:+.1f} mm (테두리 위) → 나선 탐색')
        info['searched'] = True
        self.log(f'펜 반납: 픽 높이보다 {z - p[2]:+.1f} mm에서 멈춤 → 나선 탐색')
        found, shift = self._spiral_search()
        info.update(found=found, shift_mm=shift)
        if found:
            # Aim below the pick height here (stop at pen_insert_n): it tells the
            # pen in the cap (stops) from the pen beside it (goes on down).
            here = self._now()
            down = here[:2] + [p[2] - s['pen_cap_low_mm'] - 1.0] + list(low[3:])
            self._call(self.dr.amovel(posx(down), vel=vel, acc=acc), 'amovel')
            self._wait(touch=True, touch_n=s['pen_insert_n'])
            dz = self._now()[2] - p[2]
            self.log(f'펜 반납: 구멍 찾음 (탐색 이동 {shift:.1f} mm), 픽 높이보다 {dz:+.1f} mm')
            # Under compliance the move may end on the cap without a 5 N reading: only
            # going below the cap's bottom (beside it) is a miss.
            if dz < -s['pen_cap_low_mm']:
                info['found'] = False
                raise StepError(f'펜이 뚜껑 밖으로 내려감 ({dz:+.1f} mm, 펜은 쥔 채)')
            self._press_in(p, info)
            return
        self.log('펜 반납: 나선 탐색으로 구멍 못 찾음')
        if self._now()[2] >= above[2] - s['pen_insert_mm'] / 2:
            raise StepError('펜 꽂기 구멍 못 찾음 (펜은 쥔 채)')

    def _press_in(self, p, info, fail=True):
        """
        Push the pen into the cap under compliance; return dz (StepError if out).

        No force control (12-18 14:19: set_desired_force never pushed down here).
        The Z spring is pen_press_stiffness; the target is re-aimed every 0.2 s
        pen_press_n / k below the pen (a steady push) but never deeper than
        pen_press_below_mm under the pick height, and it follows the cap's tilt
        (pen_cap_tilt_deg) in x. It ends when the pen stops sinking.
        """
        s, dr = self.s, self.dr
        if not s.get('pen_press_n'):
            return self._now()[2] - p[2]
        from DR_common2 import posx
        before = self._now()[2]
        stx = s.get('pen_press_stiffness') or s['pen_insert_stiffness']
        if hasattr(dr, 'set_stiffnessx'):
            self._call(dr.set_stiffnessx(list(stx), time=0.0), 'set_stiffnessx')
        else:
            stx = s['pen_insert_stiffness']
        k = stx[2] / 1000.0                                # N/mm
        lean = math.tan(math.radians(s.get('pen_cap_tilt_deg', 0.0)))
        # 12-18 16:03 / 16:12: re-aimed from where the pen was, the soft XY walked it
        # -y by 9 mm in 4 s (first stop dy -1.7 / -1.5, the end -10.5 / -10.1). The xy
        # target stays where the pen went into the cap; only z is re-aimed.
        start = list(self._now())
        floor = p[2] - s['pen_press_below_mm']
        vel, acc = self._va('probe')
        t0, last, still = time.monotonic(), before, 0
        try:
            while time.monotonic() - t0 < s['pen_press_s']:
                kind = self._should_stop()
                if kind:
                    self._halt(kind)
                    raise Stopped(kind)
                now = list(self._now())
                target = list(start)
                target[2] = max(floor, now[2] - s['pen_press_n'] / k)
                target[0] -= (start[2] - target[2]) * lean   # down the cap's axis
                self._call(dr.amovel(posx(target), vel=vel, acc=acc), 'amovel')
                time.sleep(0.2)
                z = self._now()[2]
                still = still + 1 if abs(z - last) < 0.05 else 0
                if still >= 2 or z <= floor + 0.1:
                    break                                  # stopped sinking (or at the floor)
                last = z
            self._wait()
        finally:
            if stx is not s['pen_insert_stiffness'] and hasattr(dr, 'set_stiffnessx'):
                self._safe(lambda: dr.set_stiffnessx(list(s['pen_insert_stiffness']), time=0.0))
        dz = self._now()[2] - p[2]
        info.update(press_from_dz=before - p[2], press_dz=dz)
        self.log(f'펜 반납: 눌러 꽂기 {before - p[2]:+.1f} → {dz:+.1f} mm (픽 높이 기준, '
                 f'{s["pen_press_n"]:.0f} N · 기울기 {s.get("pen_cap_tilt_deg", 0.0):+.0f}°)')
        if fail and dz > s['pen_seated_mm']:
            raise StepError(f'펜이 덜 꽂힘 ({dz:+.1f} mm, 펜은 쥔 채)')
        return dz

    def _spiral_search(self):
        """
        Push down pen_search_n (BASE -Z) and spiral; True once z falls.

        The push is the compliance spring (no force control), which stays on. A rise
        of 3 mm stops it as well.
        """
        s, dr = self.s, self.dr
        from DR_common2 import posx
        start = self._now()
        # 12-18 14:19: set_desired_force did not push down on this robot (12:10
        # rose, 12:30 / 14:19 never came back down). Press with the compliance spring:
        # aim pen_search_n / k below where it rests, then spiral around there.
        k = s['pen_insert_stiffness'][2] / 1000.0          # N/mm
        down = list(start)
        down[2] -= s['pen_search_n'] / k
        vel, acc = self._va('probe')
        self._call(dr.amovel(posx(down), vel=vel, acc=acc), 'amovel')
        found = False
        try:
            self._wait()
            time.sleep(0.2)
            rim = self._now()[2]
            self._call(dr.amove_spiral(rev=s['pen_search_rev'], rmax=s['pen_search_r_mm'],
                                       lmax=0.0, vel=s['pen_search_vel'],
                                       acc=s['pen_search_acc'], axis=dr.DR_AXIS_Z,
                                       ref=dr.DR_BASE), 'amove_spiral')
            t0 = time.monotonic()
            started = False
            limit = 2.0 + s['pen_search_rev'] * 2 * math.pi * s['pen_search_r_mm'] \
                / s['pen_search_vel'] * 2
            while True:
                st = dr.check_motion()
                if st == 0 and (started or time.monotonic() - t0 >= s['start_wait_s']):
                    break                          # spiral done, nothing found
                started = started or (st is not None and st > 0)
                kind = self._should_stop()
                if kind:
                    self._halt(kind)
                    raise Stopped(kind)
                z = self._now()[2]
                if z < rim - s['pen_search_drop_mm']:
                    found = True
                    self._stop(dr.DR_QSTOP)
                    break
                if z > rim + 3.0:
                    self._stop(dr.DR_QSTOP)
                    raise StepError('펜 탐색 중 위로 밀림 (힘 방향 확인 필요, 펜은 쥔 채)')
                if time.monotonic() - t0 > limit:
                    self._stop(dr.DR_SSTOP)
                    break
                time.sleep(0.02)
        finally:
            self._safe(dr.release_force)
        return found, math.dist(self._now()[:2], start[:2])

    def _log_insert(self, target):
        """Where the compliant pen insert ended up, and the force on the way."""
        now = self._now()
        f = [v for _, v, _ in (self._track or [])]
        info = {'xy': math.dist(now[:2], target[:2]), 'dz': now[2] - target[2],
                'dx': now[0] - target[0], 'dy': now[1] - target[1],
                'f_max': max(f) if f else None}
        self.log(f"펜 반납: xy 어긋남 {info['xy']:.1f} mm (dx {info['dx']:+.1f}, "
                 f"dy {info['dy']:+.1f}), z 차이 {info['dz']:+.1f} mm, "
                 f"최대 힘 {info['f_max'] if info['f_max'] is None else round(info['f_max'], 2)} N")
        if self.logger and self.logger.run is not None:
            self.logger.run['insert'] = info

    def _clear_z(self):
        return self.s['free_z']

    def _go_home(self):
        """
        Up (to safe_z only with the pen in hand), then a joint move to home.

        Home has the tool straight down, which cannot reach safe_z, so there is
        no turn in the air here.
        """
        if self._at_home:
            return
        if self.holding_pen:
            self._move_z(self.s['safe_z'])
        home = self.s['home']
        if home == 'user':
            self._call(self.dr.move_home(self.dr.DR_HOME_TARGET_USER), 'move_home')
            self._wait()
            self._at_home = True
            return
        from DR_common2 import posj
        vel, acc = self._va('home')
        self._call(self.dr.amovej(posj(list(home)), vel=vel, acc=acc), 'amovej')
        self._wait()
        self._at_home = True

    # ---------------------------------------------------------------- draw

    def _link_path(self):
        f = self.s.get('probe_link_file')
        return os.path.expanduser(f) if f else None

    def _load_k(self):
        """Return the saved k (mm) or None."""
        f = self._link_path()
        try:
            return float(json.load(open(f))['k_mm']) if f else None
        except Exception:
            return None

    def _save_k(self, ks):
        f = self._link_path()
        if not f:
            return
        try:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with open(f, 'w') as out:
                json.dump({'k_mm': self._link_k, 'touches': [round(k, 2) for k in ks],
                           'saved': time.strftime('%Y-%m-%d %H:%M:%S')}, out, indent=1)
        except OSError as e:
            self.log(f'두께 연계 k 저장 실패: {e}')

    def _contact_at(self, x, y):
        """Return the inspection contact z nearest (x, y), or None (none within 20 mm)."""
        pts = getattr(self, '_surface', None)
        if not pts:
            return None
        px, py, c = min(pts, key=lambda p: math.hypot(p[0] - x, p[1] - y))
        return float(c) if math.hypot(px - x, py - y) <= 20.0 else None

    def _up_from_stop(self):
        up = self.s['draw_up_from_stop_mm']
        if isinstance(up, (list, tuple)):
            return float(up[min(self._stroke_no, len(up)) - 1])
        return float(up)

    def _stroke_with_retry(self, i, m, k, stroke):
        self._stroke_no += 1
        for attempt in range(1 + self.s['retries']):
            t0 = time.monotonic()
            self._fmax = 0.0
            self._draw = {}
            try:
                z = self._stroke(stroke, first=(k == 0 or attempt > 0))
            except StepError as e:
                if self.logger:
                    self.logger.stroke(i, m, k, attempt + 1, None, self._fmax,
                                       time.monotonic() - t0, 'FAIL', str(e),
                                       width=self._width())
                self._retry_note(f'기호 {i + 1} 획 {k + 1}', e, attempt)
                try:
                    self._recover()
                except StepError as e2:
                    raise MarkingError(f'복구 실패: {e2}')
                continue
            ok, w = self._pen_in_hand()
            if self.logger:
                self.logger.stroke(i, m, k, attempt + 1, z, self._fmax,
                                   time.monotonic() - t0, 'OK' if ok else '펜 놓침',
                                   tip=self._tip, width=w, draw=self._draw)
            if not ok:
                self.holding_pen = False
                raise PenLost(f'기호 {i + 1} 획 {k + 1} 뒤 그리퍼 너비 {w:.1f} mm')
            return True
        return False

    def _stroke(self, stroke, first):
        """Draw one stroke; returns the touch z. Raises StepError."""
        dr, s = self.dr, self.s
        x0, y0 = stroke_start(stroke)
        lo, hi = s['pen_tip_mm']
        above = s['sheet_top_z'] + hi + s['approach_mm']
        bottom = s['sheet_top_z'] + lo - s['probe_depth_mm']
        contact = self._contact_at(x0, y0)
        mode = '고정'
        surface = None
        if contact is not None and s['draw_on_surface']:
            surface = max(contact + s['pen_len_mm'] - s['surface_press_mm'],
                          s['floor_z_mm'] + s['pen_len_mm'] + s['floor_clear_mm'])
            floor = s['floor_z_mm'] + s['pen_len_mm'] + s['floor_clear_mm']
            above, mode = surface + s['approach_mm'], '두께'
            bottom = max(surface - s['surface_depth_mm'], floor)
        elif contact is not None and s['probe_link'] and self._link_k is not None:
            linked = contact + self._link_k + s['approach_mm']
            shift = s['probe_link_max_shift_mm']
            linked = min(max(linked, above - shift), above + shift)
            bottom = min(bottom, linked - s['approach_mm'] - s['probe_depth_mm'])
            above, mode = linked, '연계'
        if first:
            self._travel(self._pose(x0, y0, above))
        else:                                 # next stroke of the same symbol: short hop
            self._move_z(above + s['stroke_lift_mm'])
            self._move(self._pose(x0, y0, above + s['stroke_lift_mm']), 'travel')
            self._move(self._pose(x0, y0, above), 'travel')
        if surface is not None:
            z = self._probe(x0, y0, above, bottom, touch_n=s['surface_touch_n'],
                            rezero=s['surface_rezero_s'], confirm=True)
        else:
            z = self._probe(x0, y0, above, bottom)
        link = {'probe_mode': mode, 'probe_start_z': above, 'insp_contact_z': contact}
        if surface is not None:
            if z is None:
                raise StepError(f'시트에 펜이 안 닿음 (두께 위치 {surface:.1f}에서 '
                                f"{s['surface_depth_mm']:.0f} mm 더 내려감)")
            self._tip = s['pen_len_mm']
            link['thickness_mm'] = contact - s['floor_z_mm']
            link['surface_z'] = surface
            z = self._stop_z if self._stop_z is not None else z   # draw where it stopped
        elif z is None:
            raise StepError('시트에 펜이 안 닿음')
        if surface is None and contact is not None:
            self._run_k.append(z - contact)
        if surface is None:
            self._tip = z - s['sheet_top_z']      # measured pen tip below the gripper
        if surface is not None:
            pass                              # z is the sheet's height already
        elif s['virtual_touch']:              # emulator: no sheet, draw at the touch height
            pass
        elif s['draw_from_stop'] and self._stop_z is not None:
            z = self._stop_z + self._up_from_stop()
            self._move(self._pose(x0, y0, z), 'probe')   # straight up first, then draw
        else:
            z -= s['draw_press_mm']
        draw_v, draw_a = self._va('draw')
        self._track = []
        try:
            if stroke[0] == 'circle':
                (cx, cy), r = stroke[1], stroke[2]
                p1 = (cx + r * math.cos(2.0944), cy + r * math.sin(2.0944))
                p2 = (cx + r * math.cos(4.1888), cy + r * math.sin(4.1888))
                self._call(dr.amovec(self._posx(*p1, z), self._posx(*p2, z),
                                     vel=draw_v, acc=draw_a, angle=360), 'amovec')
                self._wait()
            elif stroke[0] == 'arc':              # start -> via -> end
                via, end = stroke[2], stroke[3]
                self._call(dr.amovec(self._posx(*via, z), self._posx(*end, z),
                                     vel=draw_v, acc=draw_a), 'amovec')
                self._wait()
            else:
                for x, y in stroke[1][1:]:
                    self._call(dr.amovel(self._posx(x, y, z), vel=draw_v, acc=draw_a),
                               'amovel')
                    self._wait()
        finally:
            self._draw = self._summary(self._track)
            self._draw.update(probe_touch_z=self._touch_z, probe_stop_z=self._stop_z, draw_z=z,
                              **link)
            self._track = None
            self._safe(self._release)
        self._move_z(above)
        return z

    # ---------------------------------------------------------------- motion

    def _va(self, kind):
        """vel, acc for a move kind, scaled by the speed setting (probe: never)."""
        k = 1.0 if kind == 'probe' else self._scale
        return self.s[kind + '_vel'] * k, self.s[kind + '_acc'] * k

    @staticmethod
    def _call(ret, name):
        """DSR_ROBOT2 returns -1 (or None) when a service call fails."""
        if ret is None or (isinstance(ret, int) and ret < 0):
            raise StepError(f'{name} 실패 (ret={ret})')
        return ret

    def _pose(self, x, y, z):
        return [x, y, z] + list(self.s['pen_abc'])

    def _posx(self, x, y, z):
        from DR_common2 import posx
        return posx(self._pose(x, y, z))

    def _now(self):
        for _ in range(3):
            p, _sol = self.dr.get_current_posx()
            if p is not None:
                return [float(v) for v in p]
            time.sleep(0.1)
        raise StepError('현재 위치 읽기 실패')

    def _move(self, pose, speed):
        """
        Linear move, but a joint move for travel high over the sheet.

        High over the sheet means start and end at or above the sponge top.
        Straight lines there pass close to the elbow singularity near the far
        edge. Probing and drawing stay linear.
        """
        from DR_common2 import posx
        top = self.s['sheet_top_z']
        if speed == 'travel' and pose[2] >= top and self._now()[2] >= top:
            self._joint_move(pose)
            return
        vel, acc = self._va(speed)
        self._call(self.dr.amovel(posx(list(pose)), vel=vel, acc=acc), 'amovel')
        self._wait()

    def _move_z(self, z):
        p = self._now()
        if abs(p[2] - z) < 0.05:
            return
        p[2] = z
        self._move(p, 'travel')

    def _travel(self, pose):
        """Up to safe_z, joint move across (turning in the air), straight down."""
        sz = self.s['safe_z']
        if self._at_home:                     # leaving home: joint move to above the target,
            self._at_home = False             # at free_z with an empty hand
            hz = sz if self.holding_pen else self._clear_z()
            self._joint_move([pose[0], pose[1], hz] + list(pose[3:]), sol=self.s['leave_sol'])
            self._move(list(pose), 'travel')
            return
        self._move_z(sz)
        # Across and turn in one joint move at safe_z: a straight line up here
        # passes near the singularity, where the wrist whips round even at low
        # speed. Keep the current solution space so the arm does not flip.
        self._joint_move([pose[0], pose[1], sz] + list(pose[3:]))
        self._move(list(pose), 'travel')

    def _joint_move(self, pose, sol=None):
        from DR_common2 import posx
        if sol is None:
            sol = self.dr.get_current_solution_space()
            if not isinstance(sol, int) or sol < 0:
                sol = self.s['leave_sol']
        k = self._scale
        self._call(self.dr.amovejx(posx(list(pose)), vel=self.s['joint_vel'] * k,
                                   acc=self.s['joint_acc'] * k, sol=sol), 'amovejx')
        self._wait()

    def _fz(self):
        f = self.dr.get_tool_force()
        return float(f[2]) if isinstance(f, (list, tuple)) and len(f) > 2 else 0.0

    def _probe(self, x, y, z_from, z_to, touch_n=None, rezero=None, confirm=False):
        """
        Go down from z_from toward z_to; return the TCP z at touch or None.

        confirm: decide the touch at rest (see surface_confirm_n), stepping down
        if the pen stopped in the air or the move ended without a touch reading.
        """
        s = self.s
        self._move(self._pose(x, y, z_from), 'travel')
        if s['virtual_touch']:                # no sheet in the emulator: assume the touch
            lo, hi = s['pen_tip_mm']
            z = s['sheet_top_z'] + (lo + hi) / 2
            self._move(self._pose(x, y, z), 'probe')
            return z
        if s['probe_compliance']:
            self._call(self.dr.task_compliance_ctrl(stx=list(s['probe_stiffness'])),
                       'task_compliance_ctrl')
        self._stop_z = None
        try:
            self._zero_force()
            air = None
            if confirm:
                time.sleep(s['surface_air_settle_s'])
                air = self._rest_fz()
            self._call(self.dr.amovel(self._posx(x, y, z_to), vel=s['probe_vel'],
                                      acc=s['probe_acc']), 'amovel')
            touched = self._wait(touch=True, touch_n=touch_n,
                                 rezero=rezero or s.get('probe_rezero_s') or None)
            if confirm:
                touched = self._confirm_touch(x, y, z_to, air, touched)
            elif touched:
                self._stop_z = self._now()[2]       # where the pen stopped (force felt)
        finally:
            if s['probe_compliance']:
                self._safe(self._release)           # position control where it stands
        if touched:
            self.log(f'펜 접촉 z {self._touch_z:.1f}, 멈춘 z {self._stop_z:.1f}')
        return self._touch_z if touched else None

    def _rest_fz(self, n=8):
        """Median Fz over n polls (20 ms apart), the arm at rest."""
        v = []
        for _ in range(n):
            v.append(self._fz())
            time.sleep(0.02)
        return sorted(v)[len(v) // 2]

    def _confirm_touch(self, x, y, z_to, air, touched):
        """
        At rest: is the pen on the sheet? Else step down until it is (or z_to).

        Sets _stop_z (and _touch_z if no touch was read) and returns True, or
        False at z_to without contact.
        """
        s = self.s
        if self.dr.check_motion() != 0:
            self._stop(self.dr.DR_QSTOP)
        step = s['surface_step_mm']
        on, extra, aim = None, 0, None
        first = s.get('surface_draw_mm', 0.0) or step
        # 12-18 19:57: in the air the steps were aimed from the measured z; on the sponge
        # under compliance the measured z stays up, so each step pushed ~0.5 mm (0.5 N)
        # more and never reached surface_confirm_n: 40 steps, 41 s, 'no touch'. The air
        # steps are aimed down from where the pen stopped, like the press below.
        down = self._now()[2]
        for i in range(int(abs(self._now()[2] - z_to) / step) + 3 + s['surface_draw_steps']):
            time.sleep(s['surface_rest_s'])
            push = self._rest_fz() - air
            z = self._now()[2]
            if on is None and push >= s['surface_confirm_n']:
                if i or not touched:
                    self.log(f'펜 접촉 확인: 멈춘 뒤 힘 {push:+.1f} N, z {z:.1f} '
                             f'({i}번 {step:g} mm씩 더 내림)')
                    self._touch_z = z
                # 12-18 17:28: stepping from the measured z under compliance walked the
                # pen UP (stop 214.9 above the touch 199.0) and it drew in the air. The
                # steps are aimed from the touch, down only, and the draw height is
                # the aimed z, never above the touch.
                on = min(z, self._touch_z if self._touch_z is not None else z)
                aim = on
            if on is not None:
                nxt = on - first - extra * step          # the first move goes `first` down
                if push >= s['surface_draw_n'] or extra > s['surface_draw_steps'] \
                        or nxt < z_to:
                    self._stop_z = min(aim, z)
                    self.log(f'그리는 높이: 힘 {push:+.1f} N, z {self._stop_z:.1f} '
                             f'(닿은 z {on:.1f}에서 {on - self._stop_z:.1f} mm 더 내림)')
                    return True
                extra += 1
                aim = nxt
                self._call(self.dr.amovel(self._posx(x, y, aim), vel=s['probe_vel'],
                                          acc=s['probe_acc']), 'amovel')
                keep = self._touch_z
                self._wait()
                self._touch_z = keep        # _wait reads a 'touch' in the press: keep the first
                continue
            if i == 0 and touched:
                self.log(f'펜 공중 멈춤: 멈춘 뒤 힘 {push:+.1f} N (공중) → {step:g} mm씩 내림')
            down = min(down, z) - step
            if down < z_to:
                return False
            self._call(self.dr.amovel(self._posx(x, y, down), vel=s['probe_vel'],
                                      acc=s['probe_acc']), 'amovel')
            self._wait()
        return False

    def _zero_force(self):
        """Settle, then the median Fz as the zero (Fz swings 1-3 N after a fast move)."""
        time.sleep(self.s['touch_settle_s'])
        zero = []
        for _ in range(self.s['touch_zero_n']):
            zero.append(self._fz())
            time.sleep(0.02)
        self._f0 = sorted(zero)[len(zero) // 2]

    def _wait(self, touch=False, touch_n=None, rezero=None):
        """
        Poll the running move. touch=True: stop at contact (touch_n), return True.

        rezero=(lo, hi): seconds after the move started; the median Fz in that window
        becomes the zero and no touch counts before hi (the moving offset in the air).
        """
        touch_n = self.s['touch_n'] if touch_n is None else touch_n
        t0 = time.monotonic()
        fails = 0
        started = False
        t_start = None
        window = []
        over = 0                                      # polls in a row above touch_n
        while True:
            st = self.dr.check_motion()
            if st == 0:                               # idle
                # Right after amovel the controller can still report idle:
                # only trust it once the move has started or start_wait_s passed.
                if started or time.monotonic() - t0 >= self.s['start_wait_s']:
                    return False
                time.sleep(0.02)
                continue
            if st is None or st < 0:                  # the status call failed
                fails += 1
                if fails >= 5:
                    raise StepError('check_motion 응답 없음')
                time.sleep(0.05)
                continue
            fails = 0
            started = True
            if t_start is None:
                t_start = time.monotonic()
            if rezero is not None:
                since = time.monotonic() - t_start
                if since < rezero[1]:
                    raw = self._fz()
                    if since >= rezero[0]:
                        window.append(raw)
                    kind = self._should_stop()
                    if kind:
                        self._halt(kind)
                        raise Stopped(kind)
                    time.sleep(0.02)
                    continue
                if window:
                    self._f0 = sorted(window)[len(window) // 2]
                    window = []
            kind = self._should_stop()
            if kind:
                self._halt(kind)
                raise Stopped(kind)
            if time.monotonic() - t0 > self.s['motion_timeout_s'] / self._scale:
                self._safe(lambda: self._stop(self.dr.DR_SSTOP))
                raise StepError('동작 시간 초과')
            fz = abs(self._fz() - self._f0)
            self._fmax = max(self._fmax, fz)
            if self._track is not None:
                self._track.append((time.monotonic(), fz, self._now()[2]))
            # 12-18 19:57: feedback only while drawing (or putting the pen in): the moves
            # in the air read 1-6 N off the zero and the web drew them as ink.
            if self._feedback and self._track is not None:
                self._feedback(self._index, fz)
            over = over + 1 if fz > touch_n else 0
            if over == 1:                             # touch height: the first poll over
                self._touch_z = self._now()[2]        # touch_n, not where it stopped
            if touch and over >= self.s['touch_polls']:
                self._stop(self.dr.DR_QSTOP)
                return True
            time.sleep(0.02)

    def _stop(self, mode):
        import rclpy
        from dsr_msgs2.srv import MoveStop
        fut = self._stop_cli.call_async(MoveStop.Request(stop_mode=mode))
        rclpy.spin_until_future_complete(self._node, fut, timeout_sec=1.0)
        t = time.monotonic()
        while self.dr.check_motion() != 0 and time.monotonic() - t < 2.0:
            time.sleep(0.01)

    def _release(self):
        self.dr.release_force()
        self.dr.release_compliance_ctrl()

    def _halt(self, kind):
        if kind == 'estop':
            self._safe(lambda: self._stop(self.dr.DR_QSTOP))
            self._safe(self._release)              # stay in place
            return
        self._safe(lambda: self._stop(self.dr.DR_SSTOP))
        self._safe(self._release)
        p = self._now()
        p[2] += 30.0                               # pause: lift the pen straight up, keep it
        from DR_common2 import posx
        vel, acc = self._va('travel')
        self._safe(lambda: self.dr.movel(posx(p), vel=vel, acc=acc))


# ------------------------------------------------------------------ test run

def main():
    """
    Try marking without task_manager.

    Each run is written to seat_motion/experiment/marking_result/.

    ros2 run seat_motion marking --dry-run O 455 -1.5 30          # path only
    ros2 run seat_motion marking O 455 -1.5 30                    # draw once
    ros2 run seat_motion marking O 455 -1.5 30 --repeat 5         # 5 runs
    ros2 run seat_motion marking O 455 -1.5 30 --note "힘 1.5N"    # memo in the log
    ros2 run seat_motion marking O 455 -1.5 30 --speed 30         # 30 % speed
    ros2 run seat_motion marking O 455 -1.5 30 --virtual          # sodvir: virtual gripper,
                                                                  # touch assumed (no sheet)
    Symbol is X, TRI or O; then robot base x, y (mm) and size (mm).
    """
    import sys
    argv = sys.argv[1:]
    if '--ros-args' in argv:
        argv = argv[:argv.index('--ros-args')]
    opts = {'--dry-run': False, '--virtual': False}
    repeat, note, speed, args = 1, '', 100, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in opts:
            opts[a] = True
        elif a == '--repeat':
            repeat = int(argv[i + 1])
            i += 1
        elif a == '--speed':
            speed = int(argv[i + 1])
            i += 1
        elif a == '--note':
            note = argv[i + 1]
            i += 1
        else:
            args.append(a)
        i += 1
    if len(args) != 4:
        print(main.__doc__)
        return
    sym = {'X': Mark.X, 'TRI': Mark.TRI, 'O': Mark.O}[args[0].upper()]
    x, y, size = map(float, args[1:])
    for st in symbol_strokes(sym, x, y, size):
        if st[0] == 'circle':
            print('circle center', st[1], 'r', round(st[2], 1))
        elif st[0] == 'arc':
            print('arc', [tuple(round(v, 1) for v in p) for p in st[1:]])
        else:
            print('line', [tuple(round(v, 1) for v in p) for p in st[1]])
    if opts['--dry-run']:
        return

    import threading
    import rclpy
    from rclpy.executors import SingleThreadedExecutor
    from seat_motion.gripper import Gripper
    from seat_motion.marking_log import MarkingLog
    rclpy.init()
    dsr_node = rclpy.create_node('marking_test', namespace='dsr01')
    grip_node = rclpy.create_node('marking_test_gripper')
    ex = SingleThreadedExecutor()
    ex.add_node(grip_node)
    threading.Thread(target=ex.spin, daemon=True).start()
    dr = init_dsr(dsr_node)
    logger = MarkingLog()
    print('기록 폴더:', logger.dir)
    marking = Marking(dr, dsr_node, Gripper(grip_node, virtual=opts['--virtual']),
                      settings={'virtual_touch': opts['--virtual']}, logger=logger)
    try:
        for n in range(repeat):
            m = Mark(symbol=sym, x_mm=x, y_mm=y, size_mm=size, drawn=Mark.PENDING)
            try:
                marks, tip, ok = marking.run([m], note=f'{note} ({n + 1}/{repeat})'.strip(),
                                             speed_pct=speed)
                print(f'[{n + 1}/{repeat}] drawn={marks[0].drawn} ok={ok}')
            except MarkingError as e:
                print(f'[{n + 1}/{repeat}] 실패: {e}')
            except Stopped as e:
                print('멈춤:', e)
                break
    finally:
        ex.shutdown()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
