from time import monotonic
from unittest.mock import MagicMock, patch

import pytest
from rclpy.action import GoalResponse
from seat_interfaces.action import Unload
from seat_interfaces.msg import CellState, InspectionResult

from seat_motion.unload.path import POINTS, pass_plan
from seat_motion.unload.server import UnloadServer, continuous_j6, verify_joints
from seat_motion.motion_server_VR19 import HOME_JOINTS, check_joint_step


def test_path():
    steps = pass_plan()
    assert [s.target for s in steps if s.command == 'width'] == [96, 15, 96]
    assert [s.target[1] for s in steps if s.command == 'line'] == pytest.approx([250.13, 88.04, 118.04])
    assert steps[-3].target == POINTS['pass'][0]
    assert POINTS['pass'][1][1] == 28.29
    assert steps[-1].command == 'home'


@pytest.fixture
def server():
    s = UnloadServer.__new__(UnloadServer)
    s.node = MagicMock(uncertain=False)
    s.node.busy.locked.return_value = False
    s.node.call_driver.return_value.robot_state = 1
    s.node.call_driver.return_value.pos = HOME_JOINTS
    s.standalone = False
    s.enabled = True
    s.gripper = MagicMock()
    s.cell = (monotonic(), CellState(state=CellState.RUNNING, item_id=1, speed_pct=50))
    return s


def test_grades(server):
    for grade in (1, 2, 3, 255):
        assert server.goal(Unload.Goal(grade=grade)) == GoalResponse.REJECT
    goal = Unload.Goal(grade=InspectionResult.PASS)
    assert server.goal(goal) == GoalResponse.ACCEPT
    server.enabled = False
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


@pytest.mark.parametrize('publishers', [0, 1])
def test_standalone(server, publishers):
    from std_srvs.srv import Trigger
    server.enabled = False
    server.standalone = True
    server.cell = None
    server.node.count_publishers.return_value = publishers
    with patch('seat_motion.unload.server.validate',
               return_value={s: (2, HOME_JOINTS, HOME_JOINTS) for s in pass_plan()}):
        res = server.unload_pass(None, Trigger.Response())
    assert res.success == (publishers == 0)
    assert server.node.move_home.call_count == (1 if publishers == 0 else 0)
    assert server.gripper.move.call_count == (3 if publishers == 0 else 0)


@patch('seat_motion.unload.server.socket.create_connection')
@patch('seat_motion.unload.server.RG2')
def test_direct_gripper(rg, connect):
    from seat_motion.unload.server import DirectGripper
    node = MagicMock(rg_ip='192.168.1.1', unit=65)
    driver = DirectGripper(node)
    rg.return_value.status.return_value = (0, 15.)
    driver.move(96., initial=True)
    connect.assert_called_once_with((node.rg_ip, 502), timeout=2.)
    rg.return_value.set_width.assert_called_once_with(96, grip_force_n=40, close_force_n=40)
    rg.return_value.status.return_value = (2, 20.)
    with pytest.raises(RuntimeError):
        driver.move(96., initial=True)
    assert rg.return_value.set_width.call_count == 1


def test_standalone_push_speed(server):
    server.standalone = True
    server.enabled = False
    server.cell = None
    server.node.count_publishers.return_value = 0
    step = pass_plan()[3]
    assert step.target == (442.47, 88.04, 90.05, 125.39, -178.47, -58.34)
    server.perform(step, {step: (2, HOME_JOINTS, HOME_JOINTS)}, server.running(None))
    req = server.node.call_driver.call_args_list[1].args[1]
    assert req.vel[0] == 22.5
    assert req.acc[0] == 7.5

def test_open_during_push():
    steps = pass_plan()
    assert steps[0].command == 'width' and steps[0].target == 96.
    grasp = next(i for i, s in enumerate(steps) if s.target == POINTS['grasp'][0])
    assert all(s.command != 'width' for s in steps[1:grasp+1])
    assert steps[grasp+1].target == 15.
