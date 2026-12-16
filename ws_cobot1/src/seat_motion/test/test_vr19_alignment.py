import math

import pytest
from seat_motion import motion_server_VR18 as previous
from seat_motion import motion_server_VR19 as v


@pytest.mark.parametrize('offset', v.PICK_OFFSETS_MM)
@pytest.mark.parametrize('label', ['1차', '2차'])
def test_alignment(offset, label):
    steps = v.plan(offset_mm=offset)
    old = previous.plan(offset_mm=offset)
    i = next(i for i, row in enumerate(steps) if row[0] == label+' 시작')
    assert steps[:i] == old[:i] if label == '1차' else steps[i-1] == old[i-1]
    a, b, c, up = [v.gripper_tcp(row[1]) for row in steps[i:i+4]]
    for p, row in zip((a,b), old[i:i+2]):
        before = previous.gripper_tcp(row[1])
        assert p[:2] == pytest.approx(before[:2])
        assert p[3:] == before[3:]
    assert [p[2] for p in (a,b,c)] == pytest.approx([128.0]*3)
    assert c[3:] == b[3:]
    length = math.dist(a[:2], b[:2])
    assert math.dist(b[:3], c[:3]) == pytest.approx(20.)
    assert math.dist(a[:3], c[:3]) == pytest.approx(length-20.)
    assert up[:2] == pytest.approx(c[:2])
    assert up[2] > c[2]
