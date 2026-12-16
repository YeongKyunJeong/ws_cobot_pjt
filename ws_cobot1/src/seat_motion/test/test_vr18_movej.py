from unittest.mock import Mock, patch

import pytest

from seat_motion import motion_server_VR17 as old
from seat_motion import motion_server_VR18 as v


@pytest.mark.parametrize('offset', v.PICK_OFFSETS_MM)
def test_only_joint_rates_change(offset):
    a = old.plan(offset_mm=offset)
    b = v.plan(offset_mm=offset)
    assert [(l, p) for l, p, _ in a] == [(l, p) for l, p, _ in b]
    for (_, _, before), (label, _, after) in zip(a, b):
        if label in v.JOINT_PROFILE:
            assert after == v.JOINT_PROFILE[label][0]
        else:
            assert before == after


@pytest.mark.parametrize('fail', [False, True])
def test_alignment_handoff(fail):
    m = Mock(real=True, transitions={}, grip_force=40)
    steps = v.plan()
    start = next(i for i, t in enumerate(steps) if t[0] == v.LIFT_OUT)
    q = (50., 52., 52., -48., 129., 304.)
    for label, goal in zip((v.LIFT_OUT, v.UNWIND, v.ALIGN_ENTRY), [
        (52., 46., 52., -56., 130.34, 294.),
        (52., 46., 52., -56., 130.34, 199.),
        (4., -19., 103., 0., 97., 94.),
    ]):
        m.transitions[label] = (q, goal)
        q = goal
    current = m.transitions[v.LIFT_OUT][0]
    commands = []

    def driver(client, request):
        nonlocal current
        if client is m.joints:
            return Mock(pos=current)
        commands.append(request)
        if client is m.axes and not fail:
            current = tuple(request.pos)

    m.call_driver.side_effect = driver
    g = Mock()
    g.status.return_value = (0, 0.)
    with patch.object(v, 'sleep'):
        if fail:
            with pytest.raises(RuntimeError, match='도착 관절각'):
                v.MotionServer.execute_cycle(m, g, steps[start:], 'GripperDA_v1')
            assert len(commands) == 1
            return
        v.MotionServer.execute_cycle(m, g, steps[start:], 'GripperDA_v1')
    assert all(isinstance(req, v.MoveJoint.Request) for req in commands[:3])
    assert [(r.vel, r.acc) for r in commands[:3]] == [(8, 10), (18, 20), (12, 15)]
    assert all(r.sync_type == 0 and r.radius == 0 for r in commands[:3])
    assert all(isinstance(r, v.MoveLine.Request) for r in commands[3:])
    assert commands[4].vel[0] == 8
    g.set_width.assert_called_once_with(96, grip_force_n=40)


def test_reject_controller_alarm_target():
    with pytest.raises(RuntimeError, match='J5'):
        v.check_j5(v.LIFT_OUT, [50., 50., 44., -56., 135.549, 293.])
