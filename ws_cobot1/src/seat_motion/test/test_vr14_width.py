from unittest.mock import Mock, patch
import pytest
from seat_motion import motion_server_VR14 as v


@pytest.mark.parametrize('width,ok', [(12.9,False),(13,True),(14.7,True),(17,True),
                                      (17.1,False),(93,False)])
def test_width(width,ok):
    assert v.pickup_stopped(0,width) == ok
    assert v.pickup_stopped(2,width) == ok
    assert not v.pickup_stopped(1,width)


def test_recheck():
    g = Mock()
    g.status.side_effect = [(0,17.1),(0,17.0)]
    with patch.object(v,'sleep'):
        v.verify_pick_width(g,'이송')
    assert g.status.call_count == 2
    g.set_width.assert_not_called()


def test_no_lift_if_still_open():
    m = Mock(real=True,grip_force=40)
    g = Mock()
    g.status.return_value = (0,93)
    with patch.object(v,'sleep'), pytest.raises(RuntimeError,match='93.0 mm'):
        v.MotionServer.execute_cycle(m,g,v.plan()[3:5],'GripperDA_v1')
    assert g.status.call_count == 3
    m.call_driver.assert_not_called()


def test_close_requires_three_valid_samples():
    g = v.RG2(None,65)
    g.exchange = lambda cmd:cmd[:5]
    g.status = Mock(side_effect=[(0,96)]+[(0,93)]*3+[(0,14.7)]*3)
    with patch.object(v,'sleep'):
        assert g.set_width(15) == 14.7
    assert g.status.call_count == 7
