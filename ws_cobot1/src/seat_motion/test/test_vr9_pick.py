import struct
from unittest.mock import Mock, patch
import pytest
from seat_motion import motion_server_VR9 as v
from seat_motion import motion_server_VR8 as old


@pytest.mark.parametrize('width,force,reading', [(15,400,(2,15.4)), (0,100,(0,-.5)), (96,200,(0,96))])
def test_rg2_packet(width,force,reading):
    grip = v.RG2(None,65)
    grip.status = Mock(side_effect=[(0,96),reading,reading,reading])
    grip.exchange = Mock(side_effect=lambda cmd:cmd[:5])
    with patch.object(v,'sleep'):
        grip.set_width(width)
    assert grip.exchange.call_args.args[0] == struct.pack('>BHHBHHH',16,0,3,6,force,width*10,16)


def test_offset():
    grip = v.RG2(None,65)
    grip.exchange = Mock(return_value=bytes([3,16])+bytes(14)+bytes.fromhex('fffb'))
    assert grip.status() == (0,-.5)


@pytest.mark.parametrize('offset',v.PICK_OFFSETS_MM)
def test_pick(offset):
    steps=v.plan(offset_mm=offset)
    previous={l:p for l,p,s in old.plan(offset_mm=offset) if s}
    i=next(i for i,t in enumerate(steps) if t[0]==v.EXTRA_LIFT)
    assert steps[i][1][2]-steps[i-1][1][2] == pytest.approx(30)
    for l,p,s in steps[i+1:]:
        if l==v.APPROACH_STEP:
            break
        assert p[2]-previous[l][2] == pytest.approx(30)
    assert [p for l,p,s in steps if s==0]==[96,15,96,0,96]
    m=Mock(real=True,grip_force=40)
    g=Mock()
    g.status.return_value=(2,15.4)
    with patch.object(v,'sleep'):
        v.MotionServer.execute_cycle(m,g,steps[:i+1],'GripperDA_v1')
    g.set_width.assert_called_with(15,grip_force_n=40)
    jx=[c.args[1] for c in m.call_driver.call_args_list if c.args[0] is m.joint]
    assert [j.vel for j in jx]==[12.,6.]
