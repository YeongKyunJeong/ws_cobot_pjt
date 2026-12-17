from threading import Lock
from unittest.mock import MagicMock, patch

import pytest
from rclpy.action import GoalResponse
from seat_interfaces.action import Load
from seat_motion.load_action import LoadServer


@pytest.fixture
def server():
    server = LoadServer.__new__(LoadServer)
    n = server.node = MagicMock(uncertain=False, offsets=(0., -90.), busy=Lock())
    n.get_parameter.return_value.value = 'GripperDA_v1'
    n.call_driver.return_value.robot_state = 1
    n.unload.running.return_value = .5
    n.checked_path.return_value = [['one cushion']]
    return server


@pytest.mark.parametrize('slot, offset', [(1, 0.), (2, -90.)])
def test_one_cushion_per_goal(server, slot, offset):
    n = server.node
    goal = Load.Goal(item_id=100 + slot, slot=slot)
    assert server.goal(goal) == GoalResponse.ACCEPT
    handle = MagicMock(request=goal, is_cancel_requested=False)
    n.unload.cell = (0., goal)
    with patch('seat_motion.load_action.socket.create_connection'), \
            patch('seat_motion.load_action.RG2') as rg:
        rg.return_value.status.return_value = (0, 96.)
        result = server.execute(handle)
    assert result.code == Load.Result.OK
    n.checked_path.assert_called_once_with('GripperDA_v1', offsets=(offset,))
    n.execute_cycle.assert_called_once()
    assert n.execute_cycle.call_args.kwargs['scale'] == .5
    n.move_home.assert_called_once()
    n.wait_for_plate.assert_not_called()
    assert not n.busy.locked()


@pytest.mark.parametrize('slot', [0, 3, 4, 5])
def test_unknown_slot_never_reuses_a_pose(server, slot):
    assert server.goal(Load.Goal(slot=slot)) == GoalResponse.REJECT
