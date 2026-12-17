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

import math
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
    'stroke_lift_mm': 15.0,         # lift between strokes of one symbol

    # Contact = force change above this. While the pen goes down in the air Fz reads
    # +1.5-2 N (up to +2.95 N) over the zero (12-17 bag), and that offset stays after
    # contact, so 3.5 N here is about 1.5 N on the sponge.
    'touch_n': 3.5,                 # (was 1.0, then 1.5: the air offset set it off)
    'touch_polls': 3,               # ... in this many polls in a row (20 ms each)
    'touch_settle_s': 0.5,          # wait after the move before the zero force (was 0.2):
    'touch_zero_n': 10,             # Fz swings by 1-3 N right after a fast move;
                                    # the zero is the median of this many readings
    'contact_lost_n': 0.3,          # while drawing, below this = pen off the sheet (logged)
    # Draw this far below the touch height. 1 mm (12-17) pressed the pen up into the
    # fingers stroke after stroke (touch z 194 -> 182) and tilted it: 0 = just touching.
    'draw_press_mm': 0.0,

    # Speeds raised within the joint speeds of the robot-tested fast Load / Unload
    # (max 58-80 deg/s); accelerations kept: marking already peaks near their max
    # (J4 ~100 deg/s^2). Measured from cell_runs 2026-12-17 bags.
    'travel_vel': 200.0, 'travel_acc': 300.0,   # mm/s, mm/s^2 (vel was 150)
    'probe_vel': 5.0, 'probe_acc': 50.0,     # mm/s: slower touch = less push (was 10)
    'draw_vel': 30.0, 'draw_acc': 100.0,
    'turn_vel': 80.0, 'turn_acc': 120.0,        # deg/s for turning in the air (vel was 60)
    'free_z': 240.0,                # empty hand: move at this TCP z (base), not safe_z
    'pen_insert_mm': 30.0,          # last part of the pen return, under compliance
    'pen_insert_extra_mm': 5.0,     # aim this far below the pick height ...
    'pen_insert_n': 5.0,            # ... and stop there or at this force (pen seated)
    'pen_return_offset_mm': [5.0, 0.0],   # return x, y vs the pick pose (12-17: -5, then +10)
    'pen_insert_stiffness': [300, 300, 3000, 100, 100, 100],  # soft XY to find the hole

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
    if symbol == Mark.O:
        return [('circle', (cx, cy), r)]
    if symbol == Mark.X:
        h = r / math.sqrt(2.0)
        return [('line', [(cx - h, cy - h), (cx + h, cy + h)]),
                ('line', [(cx - h, cy + h), (cx + h, cy - h)])]
    if symbol == Mark.TRI:
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
               for a in (90.0, 210.0, 330.0)]
        return [('line', pts + [pts[0]])]
    raise ValueError(f'unknown symbol {symbol}')


def stroke_start(stroke):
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

    def run(self, marks, feedback=None, should_stop=None, note='', speed_pct=100):
        """
        Draw every PENDING mark, return the pen, go home.

        speed_pct is CellState.speed_pct (0-100); the probe is never scaled.
        Returns (marks, pen_tip_mm, ok). ok is False if any mark was SKIPPED.
        Raises Stopped on pause/estop and MarkingError if the robot is not
        ready or the pen could not be picked, returned, or the robot sent home.
        """
        self._should_stop = should_stop or (lambda: None)
        self._feedback = feedback
        marks = list(marks)
        self._scale = min(1.0, max(self.s['min_speed_scale'], float(speed_pct) / 100.0))
        self._at_home = True                  # every Action starts at home
        if self.logger:
            self.logger.start(dict(self.s, speed_pct=speed_pct), note)
        result, error = 'OK', ''
        self._tip = None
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
            for _ in range(2):
                self._call(self.dr.amovel(posx(low), vel=vel, acc=acc), 'amovel')
                self._wait(touch=True, touch_n=s['pen_insert_n'])
                if self._now()[2] < above[2] - s['pen_insert_mm'] / 2:
                    break                     # went down: seated or at the low point
            else:
                raise StepError('펜 꽂기 하강이 시작되지 않음 (펜은 쥔 채)')
            self._log_insert(p)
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

    def _log_insert(self, target):
        """Where the compliant pen insert ended up, and the force on the way."""
        now = self._now()
        f = [v for _, v, _ in (self._track or [])]
        info = {'xy': math.dist(now[:2], target[:2]), 'dz': now[2] - target[2],
                'f_max': max(f) if f else None}
        self.log(f"펜 반납: xy 어긋남 {info['xy']:.1f} mm, z 차이 {info['dz']:+.1f} mm, "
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

    def _stroke_with_retry(self, i, m, k, stroke):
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
        if first:
            self._travel(self._pose(x0, y0, above))
        else:                                 # next stroke of the same symbol: short hop
            self._move_z(above + s['stroke_lift_mm'])
            self._move(self._pose(x0, y0, above + s['stroke_lift_mm']), 'travel')
            self._move(self._pose(x0, y0, above), 'travel')
        z = self._probe(x0, y0, above, s['sheet_top_z'] + lo - s['probe_depth_mm'])
        if z is None:
            raise StepError('시트에 펜이 안 닿음')
        self._tip = z - s['sheet_top_z']          # measured pen tip below the gripper
        if not s['virtual_touch']:            # emulator: no sheet, draw at the touch height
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
            else:
                for x, y in stroke[1][1:]:
                    self._call(dr.amovel(self._posx(x, y, z), vel=draw_v, acc=draw_a),
                               'amovel')
                    self._wait()
        finally:
            self._draw = self._summary(self._track)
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

    def _probe(self, x, y, z_from, z_to):
        """Go down from z_from toward z_to; return the TCP z at touch or None."""
        s = self.s
        self._move(self._pose(x, y, z_from), 'travel')
        if s['virtual_touch']:                # no sheet in the emulator: assume the touch
            lo, hi = s['pen_tip_mm']
            z = s['sheet_top_z'] + (lo + hi) / 2
            self._move(self._pose(x, y, z), 'probe')
            return z
        self._zero_force()
        self._call(self.dr.amovel(self._posx(x, y, z_to), vel=s['probe_vel'],
                                  acc=s['probe_acc']), 'amovel')
        touched = self._wait(touch=True)
        return self._touch_z if touched else None

    def _zero_force(self):
        """Settle, then the median Fz as the zero (Fz swings 1-3 N after a fast move)."""
        time.sleep(self.s['touch_settle_s'])
        zero = []
        for _ in range(self.s['touch_zero_n']):
            zero.append(self._fz())
            time.sleep(0.02)
        self._f0 = sorted(zero)[len(zero) // 2]

    def _wait(self, touch=False, touch_n=None):
        """Poll the running move. touch=True: stop at contact (touch_n), return True."""
        touch_n = self.s['touch_n'] if touch_n is None else touch_n
        t0 = time.monotonic()
        fails = 0
        started = False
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
            if self._feedback:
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
