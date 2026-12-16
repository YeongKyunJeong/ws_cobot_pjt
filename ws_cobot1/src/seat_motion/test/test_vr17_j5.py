import pytest
from seat_motion import motion_server_VR17 as v
from seat_motion import motion_server_VR16 as prev


@pytest.mark.parametrize('angle', [135.549, -135.549, 134, -134])
def test_reject(angle):
    with pytest.raises(RuntimeError,match='J5'):
        v.check_j5('상승',[0,0,60,0,angle,0])


@pytest.mark.parametrize('offset',v.PICK_OFFSETS_MM)
def test_lift(offset):
    old=prev.plan(offset_mm=offset)
    steps=v.plan(offset_mm=offset)
    assert len(old)==len(steps)
    for a,b in zip(old,steps):
        if b[0] in (v.LIFT_OUT,v.UNWIND):
            delta=[x-y for x,y in zip(v.gripper_tcp(b[1]),v.gripper_tcp(a[1]))]
            assert delta==pytest.approx([0,0,0,6,0,0])
        else:
            assert a==b
