from threading import Event, Lock
from unittest.mock import MagicMock

from rclpy.action import GoalResponse
from seat_interfaces.action import Home
from seat_motion.home_action import HomeServer
from seat_motion.motion_server_VR19 import HOME_JOINTS


def server(z, joints=(0., 30., 60., 0., 90., 180.)):
    s = HomeServer.__new__(HomeServer)
    s.lift_z = 300.
    n = s.node = MagicMock(uncertain=True, busy=Lock(), cancel_requested=Event())

    def driver(client, request):
        r = MagicMock()
        r.task_pos_info = [MagicMock(data=[400., 0., z, 0., 180., 0.])]
        r.pos = list(joints)
        return r
    n.call_driver.side_effect = driver
    return s


def test_lifts_goes_home_and_clears_uncertain():
    s = server(z=200.)
    s.node.cancel_requested.set()
    handle = MagicMock(is_cancel_requested=False)
    result = s.execute(handle)
    assert result.ok and not s.node.uncertain and not s.node.cancel_requested.is_set()
    lifts = [c.args[1] for c in s.node.call_driver.call_args_list if c.args[0] is s.node.line]
    assert len(lifts) == 1 and lifts[0].pos[2] == 300.
    s.node.move_home.assert_called_once()
    s.node.unload.gripper.move.assert_called_once_with(96, initial=True)
    assert [c.args[0].stage for c in handle.publish_feedback.call_args_list] == ['lift', 'move']


def test_gripper_refusal_keeps_uncertain():
    s = server(z=350.)
    s.node.unload.gripper.move.side_effect = RuntimeError('RG2 초기 동작 또는 파지 상태 확인 필요')
    result = s.execute(MagicMock(is_cancel_requested=False))
    assert not result.ok and s.node.uncertain and 'RG2' in result.message


def test_no_lift_when_high_or_at_home():
    for s in (server(z=350.), server(z=200., joints=HOME_JOINTS)):
        assert s.execute(MagicMock(is_cancel_requested=False)).ok
        assert not [c for c in s.node.call_driver.call_args_list if c.args[0] is s.node.line]


def test_failed_home_keeps_uncertain():
    s = server(z=350.)
    s.node.move_home.side_effect = RuntimeError('홈 J1 오차')
    result = s.execute(MagicMock(is_cancel_requested=False))
    assert not result.ok and s.node.uncertain and not s.node.busy.locked()


def test_busy_rejects():
    s = server(z=350.)
    s.node.busy.acquire()
    assert s.goal(Home.Goal()) == GoalResponse.REJECT


def test_real_robot_moves_home_by_joint_move_then_verifies():
    from seat_motion.home_action import HOME_ACC, HOME_VEL
    s = server(z=200.)
    s.node.real = True
    assert s.execute(MagicMock(is_cancel_requested=False)).ok
    moves = [c.args[1] for c in s.node.call_driver.call_args_list if c.args[0] is s.node.axes]
    assert len(moves) == 1 and list(moves[0].pos) == list(HOME_JOINTS)
    assert (moves[0].vel, moves[0].acc) == (HOME_VEL, HOME_ACC)
    s.node.move_home.assert_called_once()           # verify at home


def test_no_joint_move_when_already_home():
    s = server(z=200., joints=HOME_JOINTS)
    s.node.real = True
    assert s.execute(MagicMock(is_cancel_requested=False)).ok
    assert not [c for c in s.node.call_driver.call_args_list if c.args[0] is s.node.axes]
