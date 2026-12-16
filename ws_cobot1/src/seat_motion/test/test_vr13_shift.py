from unittest.mock import Mock
import pytest
from seat_motion import motion_server_VR13 as v
from seat_motion import motion_server_VR12 as prev


@pytest.mark.parametrize('offset', v.PICK_OFFSETS_MM)
def test_combined_shift(offset):
    steps = v.plan(offset_mm=offset)
    i = next(i for i,t in enumerate(steps) if t[0] == v.SHIFT_STEP)
    assert steps[4][1][2]-steps[2][1][2] == pytest.approx(70)
    assert steps[i-1][0].endswith('30.0도')
    assert len(steps[5:i]) == 6
    assert all(t[1][2] == steps[4][1][2] for t in steps[5:i])
    assert steps[i][1] == prev.plan(offset_mm=offset)[i+1][1]
    assert steps[i+1:] == prev.plan(offset_mm=offset)[i+2:]
    real = [(l,v.gripper_tcp(p) if s else p,s) for l,p,s in steps[:i+1]]
    m = Mock(real=True)
    v.MotionServer.execute_cycle(m,None,real,'GripperDA_v1')
    calls = [c.args[1] for c in m.call_driver.call_args_list if c.args[0] is m.joint]
    assert len(calls) == 2 and calls[-1].ref == 0
    assert [a-b for a,b in zip(calls[-1].pos,real[-2][1])] == pytest.approx([0,100,30,0,0,0])
