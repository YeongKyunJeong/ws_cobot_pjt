from threading import Event, Lock
from unittest.mock import Mock, patch
import pytest
from seat_motion import motion_server_VR16 as v


@pytest.mark.parametrize('reading', [(2,23.8),(0,23.8),(0,14.7)])
def test_close(reading):
    arm = v.RG2(None,65)
    arm.status = Mock(side_effect=[(0,96),(1,52)]+[reading]*3)
    arm.exchange = lambda p:p[:5]
    with patch.object(v,'sleep'):
        assert arm.set_width(15, grip_force_n=40) == reading[1]


@pytest.mark.parametrize('reading', [96,93])
def test_no_jaw_travel(reading):
    arm = v.RG2(None,65)
    arm.status = Mock(side_effect=[(0,96)]+[(0,reading)]*3)
    arm.exchange = lambda p:p[:5]
    with patch.object(v,'sleep'), patch.object(v,'monotonic',side_effect=[0,1,2,3,7]):
        with pytest.raises(RuntimeError,match='시간 초과'):
            arm.set_width(15)


def test_cancel_after_close():
    m = Mock(real=True,cycle_active=False,cycle_lock=Lock(),cancel_requested=Event())
    m.check_cancel.side_effect=lambda:v.MotionServer.check_cancel(m)
    def cancel():
        return v.MotionServer.cancel_cycle(m,None,v.Trigger.Response()).success
    assert not cancel()
    m.cycle_active=True
    g=Mock()
    g.set_width.side_effect=lambda *a,**k:cancel()
    with pytest.raises(RuntimeError,match='작업 취소'):
        v.MotionServer.execute_cycle(m,g,v.plan()[3:6],'GripperDA_v1')
    m.call_driver.assert_not_called()
    assert g.set_width.call_count==1


def test_cancel_during_plate_wait():
    m=Mock(plate_lock=Lock(),plate_ready=Event())
    m.check_cancel.side_effect=RuntimeError('작업 취소')
    with pytest.raises(RuntimeError,match='작업 취소'):
        v.MotionServer.wait_for_plate(m)
    assert not m.waiting_for_plate
