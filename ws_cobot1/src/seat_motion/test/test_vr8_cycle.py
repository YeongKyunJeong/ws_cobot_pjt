"""VR8 offline regression tests, no ROS graph or arm required."""
from unittest.mock import Mock, patch
import pytest
from seat_motion import motion_server_VR8 as v


def test_turn_limits():
    q = (22., -35., 105., -32., 60., 197.)
    with pytest.raises(RuntimeError):
        v.check_joint_step('old', q, v.TAUGHT[v.APPROACH_STEP][1])
    for _, taught in v.TAUGHT.values():
        target = v.alternative_wrist(taught)
        v.check_joint_step('new', q, target)
        q = target
    with pytest.raises(RuntimeError):
        v.check_joint_step('turn', q, (*q[:5], q[5]-360))


@pytest.mark.parametrize('offset', v.PICK_OFFSETS_MM)
def test_transfer(offset):
    m = Mock(real=True, grip_force=10)
    m.transitions = {}
    q = (22., -35., 105., -32., 60., 197.)
    poses = {v.CARRY: q, v.LIFT_OUT: (50.,57.,31.,-62.,138.,285.),
             v.UNWIND: (50.,57.,31.,-62.,138.,190.),
             v.ALIGN_ENTRY: (4.,-19.,103.,0.,97.,94.)}
    poses.update({l: v.alternative_wrist(j) for l, (_,j) in v.TAUGHT.items()})
    steps = [(l, v.gripper_tcp(p) if s else p, s) for l,p,s in v.plan(offset_mm=offset)]
    stop = next(i for i,t in enumerate(steps) if t[0] == v.ALIGN_ENTRY)
    look = {}
    for l,p,s in steps:
        if s:
            j = poses.get(l, (1.,2.,3.,4.,5.,6.))
            look[tuple(p)] = j
    def fk(j):
        for l,(p,t) in v.TAUGHT.items():
            if tuple(j) == t:
                return p
        return next(p for p,t in look.items() if all(abs(a-b)<.001 for a,b in zip(t,j)))
    def driver(client, req):
        if client is m.ik:
            j = look[tuple(req.pos)]
            return Mock(conv_posj=(*j[:5], j[5]-360 if j[5]>180 else j[5]))
        if client is m.solution:
            return Mock(sol_space=v.SOLUTION)
        if client is m.joints:
            return Mock(pos=state[0])
        if client is m.axes:
            state[0] = tuple(req.pos)
        if client is m.line:
            state[0] = look[tuple(req.pos)]
    m.forward_pose.side_effect = fk
    m.call_driver.side_effect = driver
    # Provide unique synthetic non-transfer FK values.
    for i,p in enumerate(look):
        if look[p][0] == 1.:
            look[p] = (float(i),2.,3.,4.,5.,6.)
    checked = v.MotionServer.checked_steps(m, offset)
    assert m.transitions[v.UNWIND][1][-1] == 190
    assert checked[stop-2][1][2] == pytest.approx(262.62)
    state = [q]
    with patch.object(v, 'sleep'):
        v.MotionServer.execute_cycle(m, None, checked, 'GripperDA_v1')
    moves = [c.args[1] for c in m.call_driver.call_args_list if c.args[0] is m.axes]
    assert [tuple(req.pos) for req in moves] == [poses[k] for k in v.JOINT_STEPS]
    m.call_driver.reset_mock()
    m.transitions[v.APPROACH_STEP] = ((*q[:5], q[5]-360), poses[v.APPROACH_STEP])
    with pytest.raises(RuntimeError, match='시작 관절각'):
        v.MotionServer.execute_cycle(m, None, checked, 'GripperDA_v1')
    assert not any(c.args[0] is m.axes for c in m.call_driver.call_args_list)
