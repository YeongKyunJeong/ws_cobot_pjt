from unittest.mock import Mock, patch
import pytest
from seat_motion import motion_server_VR11 as v


@pytest.mark.parametrize('flag,width', [(0,14.7),(2,14.7),(0,17.0),(2,23.0)])
def test_close_without_confirmation(flag,width):
    g = v.RG2(None,65)
    g.status = Mock(side_effect=[(0,96),(1,40)]+[(flag,width)]*3)
    g.exchange = lambda cmd:cmd[:5]
    with patch.object(v,'sleep'):
        assert g.set_width(15) == width
    assert not hasattr(v.MotionServer,'confirm_grip')


def test_motion_gate():
    for flags,w in [(0,96),(1,14.7),(0,0)]:
        assert not v.pickup_stopped(flags,w)
    g = v.RG2(None,65)
    g.exchange = lambda cmd:bytes([3,16,0,4])+bytes(14)
    with pytest.raises(RuntimeError):
        g.status()


def test_continue_to_lift():
    m = Mock(real=True,grip_force=40)
    g = Mock()
    g.status.return_value=(0,14.7)
    v.MotionServer.execute_cycle(m,g,v.plan()[:5],'GripperDA_v1')
    g.set_width.assert_called_with(15,grip_force_n=40)
    assert m.call_driver.call_args.args[0] is m.line
    assert m.verify_pose.call_args.args[0].startswith('수직 인양')
