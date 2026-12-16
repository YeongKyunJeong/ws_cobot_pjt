"""Offline tests. No ROS node or hardware connection."""
from unittest.mock import Mock, patch
from threading import Lock, Event
from seat_motion import motion_server_VR7 as v


def test_cycle():
    for offset in v.PICK_OFFSETS_MM:
        m = Mock(real=True, grip_force=10)
        m.solutions = {key: 3 for key in v.TAUGHT}
        g = Mock()
        width = [96]
        g.set_width.side_effect = lambda value, **kw: width.__setitem__(0, value)
        g.status.side_effect = lambda: (2, 24) if width[0] == 20 else (0, width[0])
        steps = [(label, v.gripper_tcp(p) if speed else p, speed)
                 for label, p, speed in v.plan(offset_mm=offset)]
        with patch.object(v, 'sleep'):
            v.MotionServer.execute_cycle(m, g, steps, 'GripperDA_v1')
        assert [c.args[0] for c in g.set_width.call_args_list] == [96, 20, 96, 0, 96]
        moves = [c.args[1] for c in m.call_driver.call_args_list if c.args[0] is m.joint]
        assert len(moves) == 5
        for req, (target, _) in zip(moves[1:4], v.TAUGHT.values()):
            assert req.sol == 3 and v.pose_error(req.pos, target)[0] < 0.001
        assert moves[-1].sol == v.SOLUTION


def test_empty_close():
    g = v.RG2(None, 65)
    g.status = Mock(side_effect=[(0, 96), (1, 40), (0, 0.2)])
    g.exchange = lambda request: request[:5]
    with patch.object(v, 'sleep'):
        assert g.set_width(0, grip_force_n=10) == 0.2


def test_plate_confirmation():
    m = Mock(plate_lock=Lock(), plate_ready=Event(), waiting_for_plate=False)
    def confirm():
        return v.MotionServer.plate_clear(m, None, v.Trigger.Response()).success
    assert not confirm()
    m.waiting_for_plate = True
    assert confirm()
    assert not confirm()
