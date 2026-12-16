from seat_motion.gripper import virtual_command, width_command


def test_gripper_commands():
    assert width_command(80) == '800'
    assert width_command(200) == '1100'
    assert width_command(-5) == '0'
    assert abs(float(virtual_command(110)) - -0.558505) < 1e-6
    assert abs(float(virtual_command(0)) - 0.785398) < 1e-6


def test_joint_to_width():
    from seat_motion.gripper import joint_to_width_mm, VIRTUAL_CLOSED_RAD, VIRTUAL_OPEN_RAD
    assert 105 < joint_to_width_mm(VIRTUAL_OPEN_RAD) < 115      # fully open
    assert 0 < joint_to_width_mm(VIRTUAL_CLOSED_RAD) < 10       # closed


class _Node:
    def create_client(self, *a, **k):
        return None

    def create_subscription(self, *a, **k):
        return None


def _status(q, busy):
    from sensor_msgs.msg import JointState
    return JointState(position=[q], effort=[40.0 if busy else 0.0])


def test_stopped_on_the_pen_while_still_busy():
    import threading
    import time
    from seat_motion.gripper import Gripper
    g = Gripper(_Node(), timeout_s=3.0)
    sent = time.monotonic()

    def feed():                       # closing, then blocked by the pen: busy stays on
        for q in (0.3, 0.4, 0.5, 0.6) + (0.602,) * 60:
            g._on_status(_status(q, True))
            time.sleep(0.02)
    threading.Thread(target=feed, daemon=True).start()
    g._wait_stopped(sent)             # must not raise "did not stop in time"
    assert time.monotonic() - sent < 2.0
    assert 20 < g.width_mm() < 30
