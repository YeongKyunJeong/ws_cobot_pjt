"""Start confirms home before the first load; a failed home stops the cell."""
import threading
from unittest.mock import MagicMock

import pytest
from seat_interfaces.msg import CellState
from seat_task.task_manager import CellError, StepFailed, TaskManager
from std_srvs.srv import Trigger


def cell(home=None):
    c = MagicMock()
    c._lock = threading.Lock()
    c._state, c._speed_set, c._home_first = CellState.READY, 50, False
    c._slot, c.slot_count = 1, 0                   # no slots: only the home step runs
    c._set_state.side_effect = lambda s: setattr(c, '_state', s)
    c._run_action.side_effect = home
    return c


def test_start_sets_home_first_and_run_homes_once():
    c = cell()
    TaskManager._on_start(c, Trigger.Request(), Trigger.Response())
    assert c._home_first and c._state == CellState.RUNNING
    TaskManager._run_cell(c)
    assert c._run_action.call_args.args[2] == 'home' and not c._home_first
    c._run_action.reset_mock()
    TaskManager._run_cell(c)                       # resume: no second home
    c._run_action.assert_not_called()


def test_failed_home_stops_with_error():
    c = cell(home=StepFailed('home: status 6'))
    c._home_first = True
    with pytest.raises(CellError):
        TaskManager._run_cell(c)
    assert c._home_first                           # tried again on the next start


def test_each_action_has_its_own_timeout():
    """Load took over 180 s on the robot: the slow actions get longer limits."""
    import inspect as ins
    src = ins.getsource(TaskManager.__init__)
    for name in ('load', 'unload', 'inspect', 'mark', 'home'):
        assert f"('{name}'," in src
