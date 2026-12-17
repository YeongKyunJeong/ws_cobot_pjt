from threading import Lock
from unittest.mock import MagicMock

from rclpy.action import GoalResponse
from seat_interfaces.action import Mark as MarkAction
from seat_interfaces.msg import CellState, Mark
from seat_motion.mark_server import MarkServer
from seat_motion.marking import Stopped


def server(run):
    s = MarkServer.__new__(MarkServer)
    s.node, s.busy = MagicMock(), Lock()
    s.cell = CellState(state=CellState.RUNNING, speed_pct=30)
    s.marking = MagicMock()
    s.marking.run.side_effect = run
    return s


def handle(cancel=False):
    goal = MarkAction.Goal(item_id=7, marks=[Mark(symbol=Mark.X, x_mm=400., y_mm=0.,
                                                  size_mm=30.)])
    return MagicMock(request=goal, is_cancel_requested=cancel)


def test_draws_with_cell_speed_and_returns_marks():
    def run(marks, feedback, should_stop, note, speed_pct):
        assert speed_pct == 30 and should_stop() is None
        feedback(0, 1.2)
        marks[0].drawn = Mark.OK
        return marks, 55.0, True
    s, h = server(run), handle()
    r = s.execute(h)
    assert r.ok and r.marks[0].drawn == Mark.OK and r.pen_tip_z_mm == 55.0
    h.succeed.assert_called_once()
    assert h.publish_feedback.call_args.args[0].index == 0


def test_cancel_with_estop_state_stops_in_place():
    seen = {}

    def run(marks, feedback, should_stop, note, speed_pct):
        s.cell = CellState(state=CellState.ESTOP)
        seen['kind'] = should_stop()
        raise Stopped(seen['kind'])
    s, h = server(run), handle(cancel=True)
    r = s.execute(h)
    assert seen['kind'] == 'estop' and not r.ok
    h.canceled.assert_called_once()
    assert not s.busy.locked()


def test_pause_and_failure():
    def run(marks, feedback, should_stop, note, speed_pct):
        s.cell = CellState(state=CellState.PAUSED)
        assert should_stop() == 'pause'
        raise RuntimeError('pen 반납 실패')
    s, h = server(run), handle()
    assert not s.execute(h).ok
    h.abort.assert_called_once()


def test_busy_rejects_and_bad_speed_defaults():
    s = server(None)
    s.cell = CellState(speed_pct=0)
    assert s.speed() == 50
    s.busy.acquire()
    assert s.goal(MarkAction.Goal()) == GoalResponse.REJECT
