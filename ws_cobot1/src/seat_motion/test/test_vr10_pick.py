from threading import Event, Lock
from unittest.mock import Mock, patch
import pytest
from seat_motion import motion_server_VR10 as v


def test_unconfirmed():
    g = v.RG2(None,65)
    g.status = Mock(side_effect=[(0,96)]+[(0,14.7)]*3)
    g.exchange = lambda cmd:cmd[:5]
    with patch.object(v,'monotonic',side_effect=[0,1,2,3,7]), patch.object(v,'sleep'):
        with pytest.raises(v.CompressedGrip):
            g.set_width(15)
    assert not v.retained(0,14.7,None)
    assert v.retained(0,14.7,14.7)
    assert v.retained(2,16,None)
    for state in [(1,14.7),(0,17.1),(0,0),(0,13.5)]:
        assert not v.retained(*state,14.7)


def test_manual():
    m = Mock(grip_lock=Lock(),grip_ready=Event(),waiting_for_grip=False)
    m.call_driver.return_value.robot_state = 1
    g = Mock()
    g.status.return_value = (0,14.7)
    def confirm():
        return v.MotionServer.confirm_grip(m,None,v.Trigger.Response()).success
    assert not confirm()
    def wait(t):
        assert confirm()
        assert not confirm()
        return True
    with patch.object(m.grip_ready,'wait',wait), patch.object(v.rclpy,'ok',return_value=True):
        assert v.MotionServer.await_grip(m,g,'target','tcp') == 14.7
    m.verify_pose.assert_called_once_with('쿠션 접근','target')
    assert not confirm()
