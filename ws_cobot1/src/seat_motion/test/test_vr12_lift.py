import pytest
from seat_motion import motion_server_VR12 as v
from seat_motion import motion_server_VR11 as prev


@pytest.mark.parametrize('offset', v.PICK_OFFSETS_MM)
def test_delay(offset):
    steps = v.plan(offset_mm=offset)
    old = prev.plan(offset_mm=offset)
    i = next(i for i, step in enumerate(steps) if step[0] == v.EXTRA_LIFT)
    assert steps[i-1][0].endswith('58.9도')
    assert steps[i][1][2]-steps[i-1][1][2] == pytest.approx(30.)
    assert steps[i+1:] == old[i+1:]
    assert steps[:6] == old[:6]
    assert steps[i-2][0].endswith('68.6도')
    assert v.gripper_tcp(steps[i-2][1])[2] == pytest.approx(370.225734, abs=.001)
