"""
RG2 gripper through the OnRobot driver (/onrobot/sendCommand).

Every file that moves the gripper (server.py for the sponge, marking.py for
the pen) uses this one class and passes the width it wants in mm:

    grip = Gripper(node)
    grip.move(80.0)      # open to 80 mm, returns when the fingers stop
    grip.open_full()     # 110 mm

width_mm() returns the measured width (from the finger joint on
/onrobot_joint_states), e.g. to see that a pen is really in the fingers.

The force stays at 40 N: the driver starts at the RG2 maximum and only 'i' or
'd' commands change it, and nothing in this cell sends those.

Real robot: the driver answers at once, so move() then waits on
/onrobot_joint_states (effort is non-zero while the fingers are moving).
Virtual mode (virtual:=True): the stand-in node takes a joint angle in rad
instead of a width and answers only when it gets there, so move() converts.

move() blocks the calling thread. Call it from an Action execute callback or
another worker thread of a node spun by a MultiThreadedExecutor, never from a
callback of a single-threaded executor (that would wait forever).
"""

import math
import threading
import time

from onrobot_rg_msgs.srv import SetCommand
from sensor_msgs.msg import JointState
from std_msgs.msg import Bool


MAX_WIDTH_MM = 110.0          # RG2 stroke
FORCE_N = 40.0                # fixed (driver default for rg2)

# RG2 finger linkage (onrobot_rg_control OnRobotRGControllerServer, gtype rg2):
# width = 2 * (L3 cos(q + theta3) + dy + L1 cos(theta1)), q = finger joint rad.
RG2_L1, RG2_L3 = 0.108505, 0.055
RG2_THETA1, RG2_THETA3, RG2_DY = 1.41371, 0.76794, -0.0144

# Stand-in node (m0609_rg2_bringup gripper_virtual_node.py) joint limits.
VIRTUAL_OPEN_RAD = -0.558505
VIRTUAL_CLOSED_RAD = 0.785398


class GripperError(RuntimeError):
    """The gripper did not answer or did not finish in time."""


def width_command(width_mm):
    """
    Return the driver command for a width.

    The real driver takes the width in 1/10 mm as a string, 0 to 1100.
    """
    width_mm = min(MAX_WIDTH_MM, max(0.0, float(width_mm)))
    return str(int(round(width_mm * 10)))


def joint_to_width_mm(q):
    """Return the RG2 width in mm for the driver's finger joint angle (rad)."""
    return 2000.0 * (RG2_L3 * math.cos(q + RG2_THETA3) + RG2_DY
                     + RG2_L1 * math.cos(RG2_THETA1))


def virtual_command(width_mm):
    """Return the stand-in node command: a joint angle in rad."""
    width_mm = min(MAX_WIDTH_MM, max(0.0, float(width_mm)))
    k = width_mm / MAX_WIDTH_MM
    return f'{VIRTUAL_CLOSED_RAD + k * (VIRTUAL_OPEN_RAD - VIRTUAL_CLOSED_RAD):.6f}'


class Gripper:
    """Open or close the RG2 to a width in mm. Force is fixed at 40 N."""

    def __init__(self, node, *, virtual=False, timeout_s=3.0, settle_s=1.0, stall_s=0.3,
                 service='/onrobot/sendCommand', status_topic='/onrobot_joint_states',
                 callback_group=None):
        self._node = node
        self._virtual = virtual
        self._timeout_s = timeout_s
        self._settle_s = settle_s     # wait this long if no status arrives
        self._stall_s = stall_s       # fingers still this long = stopped on an object
        self._moved_t = 0.0           # last time the measured width changed
        self._cli = node.create_client(SetCommand, service, callback_group=callback_group)
        self._grip = None
        self._grip_t = 0.0
        self._busy = None             # None until the first status message
        self._width = None            # measured width in mm (real driver only)
        self._width_t = 0.0
        self._status_t = 0.0
        self._lock = threading.Lock()
        if not virtual:
            self._grip_sub = node.create_subscription(
                Bool, '/onrobot/grip_detected', self._on_grip, 1, callback_group=callback_group)
            node.create_subscription(JointState, status_topic, self._on_status, 10,
                                     callback_group=callback_group)

    def ready(self, timeout_s=5.0):
        """Return True when the driver's service is up."""
        return self._cli.wait_for_service(timeout_sec=timeout_s)

    def width_mm(self):
        """Return the measured finger width in mm, or None if unknown (virtual)."""
        with self._lock:
            return self._width

    def confirm_open(self, timeout_s=2.0):
        """Require fresh idle and width feedback before a recovery lift."""
        start = time.monotonic()
        while time.monotonic() - start < timeout_s:
            with self._lock:
                if (self._width_t > start and self._busy is False
                        and self._width is not None and self._width >= MAX_WIDTH_MM - 5.0):
                    return self._width
            time.sleep(0.02)
        raise GripperError('RG2 full opening not confirmed. No lift requested.')

    def open_full(self):
        """Open fully (110 mm)."""
        self.move(MAX_WIDTH_MM)

    def move(self, width_mm):
        """Go to width_mm and return when the fingers have stopped."""
        req = SetCommand.Request()
        req.command = (virtual_command(width_mm) if self._virtual
                       else width_command(width_mm))
        if not self._cli.service_is_ready() and not self.ready(self._timeout_s):
            raise GripperError('그리퍼 드라이버 응답 없음 (/onrobot/sendCommand)')
        sent = time.monotonic()
        res = self._call(req)
        if not res.success:
            raise GripperError(f'그리퍼 명령 실패: {res.message or req.command}')
        if not self._virtual:
            self._wait_stopped(sent)

    def _call(self, req):
        done = threading.Event()
        fut = self._cli.call_async(req)
        fut.add_done_callback(lambda _: done.set())
        if not done.wait(self._timeout_s):
            self._cli.remove_pending_request(fut)
            raise GripperError('그리퍼 명령 시간 초과')
        return fut.result()

    def _on_grip(self, msg):
        with self._lock:
            self._grip = msg.data
            self._grip_t = time.monotonic()

    def grip_detected(self):
        """Return fresh idle RG2 object detection, or None without feedback."""
        with self._lock:
            if self._grip is None or time.monotonic() - self._grip_t > 0.25:
                return None
            return self._grip

    def grip_diagnostics(self):
        """Report reception separately from the last measured finger width."""
        if self._virtual:
            return 'virtual RG2'
        count = self._grip_sub.get_publisher_count()
        with self._lock:
            now = time.monotonic()
            state = 'never received'
            if self._grip is not None:
                age = now - self._grip_t
                state = f'{"stale" if age > 0.25 else "fresh"} {self._grip}, age={age:.3f}s'
            width = (f'{self._width:.2f} mm, age={now-self._width_t:.3f}s'
                     if self._width_t else 'unknown')
        return f'/onrobot/grip_detected publishers={count}, {state}, RG2 width={width}'

    def _on_status(self, msg):
        with self._lock:
            self._busy = any(abs(e) > 1e-6 for e in msg.effort)
            now = time.monotonic()
            if msg.position:
                w = joint_to_width_mm(msg.position[0])
                if self._width is None or abs(w - self._width) > 0.2:
                    self._moved_t = now
                self._width = w
                if msg.effort:
                    self._width_t = now
            self._status_t = now

    def _wait_stopped(self, sent):
        """Wait until the driver reports the fingers are no longer moving."""
        deadline = sent + self._timeout_s
        # The status updates at the driver's rate, so give it a moment to
        # show "busy" before trusting "not busy".
        min_t = sent + 0.3
        while time.monotonic() < deadline:
            time.sleep(0.02)
            with self._lock:
                busy, t, moved = self._busy, self._status_t, self._moved_t
            now = time.monotonic()
            if busy is None or t < sent:
                if now - sent > self._settle_s and busy is None:
                    return            # no status topic: fixed wait only
                continue
            if now < min_t:
                continue
            # Holding an object (the pen) the RG2 stays "busy" short of the
            # target width, so fingers that stopped moving also count.
            if not busy or now - max(moved, sent) >= self._stall_s + 0.3:
                return
        raise GripperError('그리퍼가 시간 안에 멈추지 않음')
