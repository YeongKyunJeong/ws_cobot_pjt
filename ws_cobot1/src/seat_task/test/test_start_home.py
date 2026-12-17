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


def test_no_time_limit_on_actions():
    """Motion is slow (not tuned yet): an action may run as long as it needs."""
    import inspect as ins
    assert '_timeout_s' not in ins.getsource(TaskManager.__init__)
    src = ins.getsource(TaskManager._run_action)
    assert 'get_result_async())' in src and '시간 초과' not in src


def test_resume_homes_after_a_cut_motion_but_not_after_mark():
    """Unload paused mid-push left motion_server 'uncertain': resume must home first."""
    from types import SimpleNamespace
    for phase, home in (('load', True), ('inspect', True), ('unload', True), ('mark', False)):
        c = cell()
        c._state, c._homing, c._home_first = CellState.PAUSED, False, False
        c._worker_idle = threading.Event()
        c._worker_idle.set()
        c._sheet = SimpleNamespace(phase=phase)
        TaskManager._on_resume(c, Trigger.Request(), Trigger.Response())
        assert c._state == CellState.RUNNING and c._home_first is home, phase
