from time import monotonic
from unittest.mock import MagicMock, patch

import pytest
from rclpy.action import GoalResponse
from seat_interfaces.action import Unload
from seat_interfaces.msg import CellState, InspectionResult

from seat_motion.unload.path import pass_plan, POINTS, SLOT_OF_GRADE
from seat_motion.unload.server import UnloadServer, continuous_j6, verify_joints
from seat_motion.motion_server_VR19 import HOME_JOINTS, check_joint_step


def test_path():
    steps = pass_plan()
    assert [s.target for s in steps if s.command == 'width'] == [96, 15, 96]
    assert [s.target[1] for s in steps if s.command == 'line'] == pytest.approx([250.13, 93.04, 123.04])
    assert steps[-3].target == POINTS['pass'][0]
    assert POINTS['pass'][1][1] == 28.29
    assert steps[-1].command == 'home'


@pytest.fixture
def server():
    s = UnloadServer.__new__(UnloadServer)
    s.node = MagicMock(uncertain=False, fast_motion=False)
    s.node.busy.locked.return_value = False
    s.node.call_driver.return_value.robot_state = 1
    s.node.call_driver.return_value.pos = HOME_JOINTS
    s.gripper = MagicMock()
    s.cell = (monotonic(), CellState(state=CellState.RUNNING, item_id=1, speed_pct=50))
    return s


def test_grades(server):
    for grade in (1, 2, 3):
        assert server.goal(Unload.Goal(grade=grade)) == GoalResponse.ACCEPT
    assert server.goal(Unload.Goal(grade=255)) == GoalResponse.REJECT
    goal = Unload.Goal(grade=InspectionResult.PASS)
    assert server.goal(goal) == GoalResponse.ACCEPT
    server.node.uncertain = True
    assert server.goal(goal) == GoalResponse.REJECT


@patch('seat_motion.unload.server.validate', return_value={s: (2, HOME_JOINTS, HOME_JOINTS) for s in pass_plan()})
def test_cycle(validate, server):
    handle = MagicMock(request=Unload.Goal(item_id=1), is_cancel_requested=False)
    result = server.execute(handle)
    assert result.ok and result.sort_slot == 1, server.node.get_logger().error.call_args
    assert [c.args[0] for c in server.gripper.move.call_args_list] == [96, 15, 96]
    assert [c.args[0].stage for c in handle.publish_feedback.call_args_list] == [
        'push', 'grasp', 'place']
    server.node.move_home.assert_called_once()


def test_mismatched_item(server):
    handle = MagicMock(request=Unload.Goal(item_id=2), is_cancel_requested=False)
    assert not server.execute(handle).ok
    server.gripper.move.assert_not_called()


def test_push_wrist_turn(server):
    raw = (28.2, 21.4, 62.9, -2.4, 94., -150.1)
    goal = continuous_j6(HOME_JOINTS, raw)
    assert goal[5] == pytest.approx(209.9)
    check_joint_step('push', HOME_JOINTS, goal)
    with pytest.raises(RuntimeError):
        verify_joints(raw, goal)
    step = pass_plan()[1]
    server.node.call_driver.side_effect = [MagicMock(pos=HOME_JOINTS), None, MagicMock(pos=goal)]
    server.perform(step, {step: (2, HOME_JOINTS, goal)}, 1.)
    client, request = server.node.call_driver.call_args_list[1].args
    assert client is server.node.axes
    assert request.pos[5] == pytest.approx(209.9)


def test_large_turn_still_rejected():
    q = continuous_j6(HOME_JOINTS, (*HOME_JOINTS[:5], -20.))
    with pytest.raises(RuntimeError):
        check_joint_step('push', HOME_JOINTS, q)


@patch('seat_motion.unload.server.socket.create_connection')
@patch('seat_motion.unload.server.RG2')
def test_direct_gripper(rg, connect):
    from seat_motion.unload.server import DirectGripper
    node = MagicMock(rg_ip='192.168.1.1', unit=65)
    driver = DirectGripper(node)
    rg.return_value.status.return_value = (0, 15.)
    driver.move(96., initial=True)
    connect.assert_called_once_with((node.rg_ip, 502), timeout=5.)
    rg.return_value.set_width.assert_called_once_with(96, grip_force_n=40, close_force_n=40)
    rg.return_value.status.return_value = (2, 20.)
    with pytest.raises(RuntimeError):
        driver.move(96., initial=True)
    assert rg.return_value.set_width.call_count == 1


def test_ui_push_speed(server):
    handle = MagicMock(request=Unload.Goal(item_id=1), is_cancel_requested=False)
    server.cell[1].speed_pct = 100
    step = pass_plan()[3]
    assert step.target == (442.47, 93.04, 90.05, 125.39, -178.47, -58.34)
    server.perform(step, {step: (2, HOME_JOINTS, HOME_JOINTS)}, server.running(handle))
    req = server.node.call_driver.call_args_list[1].args[1]
    assert req.vel[0] == 22.5
    assert req.acc[0] == 7.5

def test_open_during_push():
    steps = pass_plan()
    assert steps[0].command == 'width' and steps[0].target == 96.
    grasp = next(i for i, s in enumerate(steps) if s.target == POINTS['grasp'][0])
    assert all(s.command != 'width' for s in steps[1:grasp+1])
    assert steps[grasp+1].target == 15.


def test_sort_slots():
    place = {slot: [s.target for s in pass_plan(slot) if s.reference == 'pass'][0]
             for slot in (1, 2, 3)}
    assert place[1] == POINTS['pass'][0]
    for slot, dx in ((2, -250.), (3, -500.)):
        assert place[slot][0] == pytest.approx(place[1][0] + dx)
        assert place[slot][1:] == place[1][1:]
    assert SLOT_OF_GRADE == {InspectionResult.PASS: 1, InspectionResult.REWORK: 2,
                             InspectionResult.FAIL: 3, InspectionResult.MANUAL: 3}


@patch('seat_motion.unload.server.validate',
       return_value={s: (2, HOME_JOINTS, HOME_JOINTS) for s in pass_plan(3)})
def test_fail_goes_to_slot_3(validate, server):
    handle = MagicMock(request=Unload.Goal(item_id=1, grade=InspectionResult.FAIL),
                       is_cancel_requested=False)
    result = server.execute(handle)
    assert result.ok and result.sort_slot == 3
    assert validate.call_args.args[1] == 3


@pytest.mark.parametrize('slot', [1, 2, 3])
def test_fast_unload_profile(slot):
    from seat_motion.unload.server import unload_limits
    moves = [s for s in pass_plan(slot) if s.command in ('jx', 'line')]
    assert len(moves) == 11
    for step in moves:
        before = unload_limits(step, 1., False)
        assert before == ((9., 3.75) if step.command == 'jx' else (22.5, 7.5))
        fast = unload_limits(step, 1., True)
        assert all(a > b for a, b in zip(fast, before))
        assert unload_limits(step, .5, True) == tuple(x / 2 for x in fast)
    assert [unload_limits(s, 1., True)[0] for s in moves] == [
        80, 80, 26, 80, 80, 80, 80, 80, 80, 80, 80]


def test_short_push_keeps_the_slow_cushion_contact():
    from seat_motion.unload.server import unload_limits
    step = pass_plan()[3]
    assert unload_limits(step, 1.0, True) == (26., 20.)


@pytest.mark.parametrize('grade', [1, 2, 3])
def test_no_transfer_after_weight_fault(server, grade):
    from seat_motion.grip_weight import WeightFault
    server.node.weight.check.side_effect = WeightFault('119 g')
    server.perform = MagicMock()
    handle = MagicMock(request=Unload.Goal(item_id=1, grade=grade), is_cancel_requested=False)
    with patch('seat_motion.unload.server.validate'):
        assert not server.execute(handle).ok
    assert server.perform.call_args.args[0].reference == 'lift'
    server.node.weight.trip.assert_called_once()
    assert server.node.uncertain
    handle.abort.assert_called_once()
