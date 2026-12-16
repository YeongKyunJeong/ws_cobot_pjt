from unittest.mock import Mock
import pytest
from seat_motion import motion_server_VR15 as v


@pytest.mark.parametrize('offset', v.PICK_OFFSETS_MM)
def test_one_tilt_command(offset):
    steps = []
    for label, pose, speed in v.plan(offset_mm=offset):
        steps.append((label, v.gripper_tcp(pose) if speed else pose, speed))
        if label == v.SHIFT_STEP:
            break
    m = Mock(real=True)
    v.MotionServer.execute_cycle(m, None, steps, 'GripperDA_v1')
    cmds = m.call_driver.call_args_list
    assert [c.args[0] for c in cmds] == [m.joint,m.line,m.line,m.spline,m.joint]
    req = cmds[-2].args[1]
    assert req.pos_cnt == len(req.pos) == 6
    assert req.sync_type == req.ref == req.mode == 0
    assert req.pos[-1].data[4] == -120
    assert [a-b for a,b in zip(cmds[-1].args[1].pos,req.pos[-1].data)] == pytest.approx([0,100,30,0,0,0])


def test_guide_and_retract():
    steps = v.plan()
    poses = {l:v.gripper_tcp(p) for l,p,s in steps if s}
    for label,(taught,_) in v.TAUGHT.items():
        assert [a-b for a,b in zip(poses[label],taught)] == pytest.approx([-25,-20,0,0,0,0])
    assert poses[v.GUIDE_HIGH][2]-poses[v.APPROACH_STEP][2] == pytest.approx(90)
    assert poses[v.LIFT_OUT][2]-poses[v.EXIT_STEP][2] == pytest.approx(80)
    start = (50.,52.,52.,-48.,129.,304.)
    end = (50.,50.,44.,-56.,135.,293.)
    m = Mock(real=True,transitions={v.LIFT_OUT:(start,end)})
    m.call_driver.side_effect = [Mock(pos=start),Mock(),Mock(pos=end)]
    v.MotionServer.execute_cycle(m,None,[(v.LIFT_OUT,poses[v.LIFT_OUT],4.)],'GripperDA_v1')
    cmd = m.call_driver.call_args_list[1]
    assert cmd.args[0] is m.axes
    assert list(cmd.args[1].pos) == list(end)
