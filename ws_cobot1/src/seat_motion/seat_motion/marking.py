"""
Pen marking (steps 7 to 9): pick the pen, check its tip, draw, put it back.

Starts and ends with the robot at home (Load and Inspect also end there).

motion_server's Mark Action calls Marking.run(). Everything about the pen is
in this file. It moves the robot with DSR_ROBOT2 (Launch + DR_init style):

    dsr = init_dsr(dsr_node)                  # once per process
    marking = Marking(dsr, dsr_node, Gripper(other_node), SheetFrame())
    marks, tip_mm, ok = marking.run(goal.marks, feedback=fb, should_stop=check)

Rules (see the integration notes):
- dsr_node is only for DSR_ROBOT2: never add it to an executor. DSR_ROBOT2
  waits on it with spin_until_future_complete.
- The gripper must use another node that an executor spins in a thread.
- run() blocks. Every move is amovel/amovec plus a polling loop, so a pause
  or emergency stop is seen within ~20 ms: should_stop() returns None,
  'pause' or 'estop'. Pause: soft stop, release force, lift the pen, keep it
  in hand. Estop: quick stop in place, release force, no lift.
- Before moving, run() checks the robot's Tool and TCP names (the press
  coordinates depend on them) and puts the robot in autonomous mode.

Per stroke: probe down until the pen touches, then draw under force control
(soft in Z, pressing down with draw_force_n) so the pressure stays even on
the sponge, then release and lift.

Values marked None in SETTINGS must be filled in before the robot moves.
"""

import math
import time

from seat_interfaces.msg import Mark

from seat_motion.sheet_frame import SheetFrame


SETTINGS = {
    # Safety: the robot does not move unless these match the controller.
    'expected_tool': None,          # TODO: Tool name set in DART
    'expected_tcp': None,           # TODO: TCP name set in DART (gripper)

    # Pen holder. Pose = TCP pose that grips the pen [x, y, z, a, b, c].
    'pen_pick_pose': None,          # TODO: teach
    'pen_lift_mm': 60.0,            # straight up/down above the holder
    'pen_open_mm': None,            # TODO: gripper width to release the pen
    'pen_grip_mm': None,            # TODO: gripper width to hold the pen

    # Tip check on a hard surface: TCP pose above it and the TCP z where the
    # bare gripper tip touches it. Default: board_a taught on day 1.
    'tip_check_xy': (526.25, -259.255),
    'tip_check_surface_z': 33.557,

    # Sheet. TCP z where the bare gripper tip touches the sponge top
    # (sponge_origin taught on day 1). With the pen, add the tip length.
    'sheet_top_z': 376.36,

    'pen_abc': None,                # TODO: tool orientation while drawing [a, b, c]
    'safe_z': 443.0,                # travel height (same as transfer_z_mm)
    'approach_mm': 8.0,             # start probing this far above the expected touch
    'probe_depth_mm': 20.0,         # give up if no touch within this depth
    'tip_range_mm': None,           # TODO: (min, max) pen tip below the gripper tip

    'touch_n': 1.0,                 # contact = force change above this
    'draw_force_n': 1.0,            # pressing force while drawing (plan: 1 N)
    'draw_z_stiffness': 200.0,      # N/m in Z under compliance (X, Y stay 3000)

    'travel_vel': 150.0, 'travel_acc': 300.0,   # mm/s, mm/s^2
    'probe_vel': 10.0, 'probe_acc': 50.0,
    'draw_vel': 30.0, 'draw_acc': 100.0,
    'pick_retries': 1,               # EX-08: pick again once
}


class MarkingError(RuntimeError):
    """Settings or robot not ready; nothing was drawn."""


class Stopped(Exception):
    """Pause or emergency stop. kind is 'pause' or 'estop'."""

    def __init__(self, kind):
        super().__init__(kind)
        self.kind = kind


# ------------------------------------------------------------------ shapes

def symbol_strokes(symbol, cx, cy, size_mm):
    """
    Return the strokes of one symbol in sheet mm.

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


# ------------------------------------------------------------------ robot

def init_dsr(dsr_node, robot_id='dsr01', model='m0609'):
    """Point DR_init at dsr_node and import DSR_ROBOT2 (once per process)."""
    import DR_init
    DR_init.__dsr__id = robot_id
    DR_init.__dsr__model = model
    DR_init.__dsr__node = dsr_node
    import DSR_ROBOT2
    return DSR_ROBOT2


class Marking:
    """Draw the marks of one sheet with the pen."""

    def __init__(self, dr, dsr_node, gripper, frame=None, settings=None, log=print):
        from dsr_msgs2.srv import MoveStop
        self.dr = dr
        self._node = dsr_node
        self.grip = gripper
        self.frame = frame or SheetFrame()
        self.s = dict(SETTINGS, **(settings or {}))
        self.log = log
        self.holding_pen = False
        self._stop_cli = dsr_node.create_client(MoveStop, 'dsr_controller2/motion/move_stop')
        self._should_stop = None
        self._feedback = None
        self._index = 0
        self._f0 = 0.0

    # ---------------------------------------------------------------- public

    def check_ready(self):
        """Refuse to move unless settings are filled and Tool/TCP match."""
        missing = [k for k, v in self.s.items() if v is None]
        if missing:
            raise MarkingError('marking 설정이 비어 있음: ' + ', '.join(missing))
        tool, tcp = self.dr.get_tool(), self.dr.get_tcp()
        if tool != self.s['expected_tool'] or tcp != self.s['expected_tcp']:
            raise MarkingError(f'Tool/TCP가 다름: tool={tool!r} tcp={tcp!r} '
                               f'(기대 {self.s["expected_tool"]!r} / {self.s["expected_tcp"]!r})')
        if self.dr.get_robot_mode() != self.dr.ROBOT_MODE_AUTONOMOUS:
            self.dr.set_robot_mode(self.dr.ROBOT_MODE_AUTONOMOUS)

    def forget_pen(self):
        """Call on reset: a person has put the pen back in its holder."""
        self.holding_pen = False

    def run(self, marks, offset=(0.0, 0.0), feedback=None, should_stop=None):
        """
        Draw every PENDING mark. Returns (marks, pen_tip_mm, ok).

        pen_tip_mm is how far the pen tip sits below the TCP. ok is False if
        any mark was SKIPPED. Raises Stopped on pause/estop and MarkingError
        if the robot is not ready.
        """
        self._should_stop = should_stop or (lambda: None)
        self._feedback = feedback
        self.check_ready()
        marks = list(marks)
        tip = self._get_pen()
        if tip is None:                       # EX-08: no pen after retries
            for m in marks:
                if m.drawn == Mark.PENDING:
                    m.drawn = Mark.SKIPPED
            return marks, 0.0, False
        for i, m in enumerate(marks):
            if m.drawn != Mark.PENDING:
                continue
            self._index = i
            ok = all(self._stroke(st, tip, offset)
                     for st in symbol_strokes(m.symbol, m.x_mm, m.y_mm, m.size_mm))
            m.drawn = Mark.OK if ok else Mark.SKIPPED
        self._return_pen()
        return marks, tip, all(m.drawn == Mark.OK for m in marks)

    # ---------------------------------------------------------------- pen

    def _get_pen(self):
        """Pick the pen (unless already held) and measure its tip length."""
        for _ in range(1 + self.s['pick_retries']):
            if not self.holding_pen:
                self._pick_pen()
            x, y = self.s['tip_check_xy']
            surface = self.s['tip_check_surface_z']
            lo, hi = self.s['tip_range_mm']
            touch = self._probe(x, y, surface + hi + self.s['approach_mm'], surface + lo)
            self._move_z(self.s['safe_z'])
            if touch is not None:
                return touch - surface        # pen tip below the TCP
            self.log('펜 끝이 안 닿음: 펜 놓침 또는 없음 (EX-08)')
            self.grip.move(self.s['pen_open_mm'])
            self.holding_pen = False
        return None

    def _pick_pen(self):
        p = list(self.s['pen_pick_pose'])
        above = p[:2] + [p[2] + self.s['pen_lift_mm']] + p[3:]
        self.grip.move(self.s['pen_open_mm'])
        self._travel(above)
        self._move(p, 'travel')
        self.grip.move(self.s['pen_grip_mm'])
        self.holding_pen = True
        self._move(above, 'travel')

    def _return_pen(self):
        p = list(self.s['pen_pick_pose'])
        above = p[:2] + [p[2] + self.s['pen_lift_mm']] + p[3:]
        self._travel(above)
        self._move(p, 'travel')
        self.grip.move(self.s['pen_open_mm'])
        self.holding_pen = False
        self._move(above, 'travel')

    # ---------------------------------------------------------------- draw

    def _stroke(self, stroke, tip, offset):
        """Draw one stroke. Returns False if the pen never touched."""
        dr, s = self.dr, self.s
        to_r = (lambda x, y: tuple(v + o for v, o in zip(self.frame.to_robot(x, y), offset)))
        if stroke[0] == 'circle':
            (cx, cy), r = stroke[1], stroke[2]
            start = to_r(cx + r, cy)
        else:
            start = to_r(*stroke[1][0])
        expect = s['sheet_top_z'] + tip
        self._travel(self._pose(start[0], start[1], expect + s['approach_mm']))
        z = self._probe(start[0], start[1], expect + s['approach_mm'],
                        expect - s['probe_depth_mm'])
        if z is None:
            self.log('시트에 펜이 안 닿음: 이 획 건너뜀')
            self._move_z(s['safe_z'])
            return False
        dr.task_compliance_ctrl(stx=[3000, 3000, s['draw_z_stiffness'], 200, 200, 200])
        dr.set_desired_force(fd=[0, 0, -s['draw_force_n'], 0, 0, 0], dir=[0, 0, 1, 0, 0, 0],
                             mod=dr.DR_FC_MOD_REL)
        try:
            if stroke[0] == 'circle':
                (cx, cy), r = stroke[1], stroke[2]
                p1 = to_r(cx + r * math.cos(2.0944), cy + r * math.sin(2.0944))
                p2 = to_r(cx + r * math.cos(4.1888), cy + r * math.sin(4.1888))
                dr.amovec(self._posx(*p1, z), self._posx(*p2, z),
                          vel=s['draw_vel'], acc=s['draw_acc'], angle=360)
                self._wait()
            else:
                for x, y in stroke[1][1:]:
                    rx, ry = to_r(x, y)
                    dr.amovel(self._posx(rx, ry, z), vel=s['draw_vel'], acc=s['draw_acc'])
                    self._wait()
        finally:
            self._release()
        self._move_z(expect + s['approach_mm'])
        return True

    # ---------------------------------------------------------------- motion

    def _pose(self, x, y, z):
        return [x, y, z] + list(self.s['pen_abc'])

    def _posx(self, x, y, z):
        from DR_common2 import posx
        return posx(self._pose(x, y, z))

    def _now(self):
        p, _ = self.dr.get_current_posx()
        return [float(v) for v in p]

    def _move(self, pose, speed):
        from DR_common2 import posx
        self.dr.amovel(posx(list(pose)), vel=self.s[speed + '_vel'], acc=self.s[speed + '_acc'])
        self._wait()

    def _move_z(self, z):
        p = self._now()
        p[2] = z
        self._move(p, 'travel')

    def _travel(self, pose):
        """Up to safe_z, across, then down to pose."""
        self._move_z(self.s['safe_z'])
        self._move(list(pose[:2]) + [self.s['safe_z']] + list(pose[3:]), 'travel')
        self._move(pose, 'travel')

    def _fz(self):
        f = self.dr.get_tool_force()
        return float(f[2]) if isinstance(f, (list, tuple)) and len(f) > 2 else 0.0

    def _probe(self, x, y, z_from, z_to):
        """Go down from z_from toward z_to; return the TCP z at touch or None."""
        s = self.s
        self._move(self._pose(x, y, z_from), 'travel')
        time.sleep(0.2)
        self._f0 = self._fz()
        self.dr.amovel(self._posx(x, y, z_to), vel=s['probe_vel'], acc=s['probe_acc'])
        touched = self._wait(touch=True)
        return self._now()[2] if touched else None

    def _wait(self, touch=False):
        """Poll the running move. touch=True: stop at contact, return True."""
        while self.dr.check_motion() != 0:        # 0 = idle
            kind = self._should_stop()
            if kind:
                self._halt(kind)
                raise Stopped(kind)
            fz = self._fz()
            if self._feedback:
                self._feedback(self._index, abs(fz - self._f0))
            if touch and abs(fz - self._f0) > self.s['touch_n']:
                self._stop(self.dr.DR_QSTOP)
                return True
            time.sleep(0.02)
        return False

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
            self._stop(self.dr.DR_QSTOP)
            self._release()                    # stay in place
            return
        self._stop(self.dr.DR_SSTOP)
        self._release()
        p = self._now()
        p[2] += 30.0                           # pause: lift the pen, keep it
        from DR_common2 import posx
        self.dr.movel(posx(p), vel=self.s['travel_vel'], acc=self.s['travel_acc'])


# ------------------------------------------------------------------ test run

def main():
    """
    Try marking without task_manager.

    ros2 run seat_motion marking --dry-run O 150 126 30   # print the path only
    ros2 run seat_motion marking O 150 126 30             # draw on the robot
    Symbol is X, TRI or O; then sheet x, y (mm) and size (mm).
    """
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('--ros-args')]
    dry = '--dry-run' in args
    args = [a for a in args if a != '--dry-run']
    if len(args) != 4:
        print(main.__doc__)
        return
    sym = {'X': Mark.X, 'TRI': Mark.TRI, 'O': Mark.O}[args[0].upper()]
    x, y, size = map(float, args[1:])
    frame = SheetFrame()
    for st in symbol_strokes(sym, x, y, size):
        if st[0] == 'circle':
            print('circle center', frame.to_robot(*st[1]), 'r', round(st[2], 1))
        else:
            print('line', [tuple(round(v, 1) for v in frame.to_robot(*p)) for p in st[1]])
    if dry:
        return

    import threading
    import rclpy
    from rclpy.executors import SingleThreadedExecutor
    from seat_motion.gripper import Gripper
    rclpy.init()
    dsr_node = rclpy.create_node('marking_test', namespace='dsr01')
    grip_node = rclpy.create_node('marking_test_gripper')
    ex = SingleThreadedExecutor()
    ex.add_node(grip_node)
    threading.Thread(target=ex.spin, daemon=True).start()
    dr = init_dsr(dsr_node)
    marking = Marking(dr, dsr_node, Gripper(grip_node))
    m = Mark(symbol=sym, x_mm=x, y_mm=y, size_mm=size, drawn=Mark.PENDING)
    try:
        marks, tip, ok = marking.run([m])
        print(f'drawn={marks[0].drawn} tip={tip:.1f}mm ok={ok}')
    except (MarkingError, Stopped) as e:
        print('멈춤:', e)
    finally:
        rclpy.shutdown()


if __name__ == '__main__':
    main()
