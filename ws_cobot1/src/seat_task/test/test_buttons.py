"""Resume and reset must re-check the state after waiting for the worker."""
import threading

from seat_interfaces.msg import CellState
from seat_task.task_manager import TaskManager
from std_srvs.srv import Trigger


class Cell:
    """Just the parts of TaskManager the button handlers touch."""

    def __init__(self, state=CellState.PAUSED):
        self._lock = threading.Lock()
        self._state = state
        self._speed_set = 50
        self._speed = 50
        self._homing = False
        self._sheet = None
        self._home_first = False
        self._interrupt = 'pause'
        self._wake = threading.Event()
        self._worker_idle = threading.Event()
        self.during_wait = None              # runs while resume/reset waits
        self.safety_why = ''                 # _clear_safety_stop answer
        self.alarms = []

        idle, cell = self._worker_idle, self

        class Idle:
            def wait(self, timeout):
                if cell.during_wait:
                    cell.during_wait()
                return idle.is_set()

        self._worker_idle = Idle()
        idle.set()

    def _set_state(self, s):
        self._state = s

    def _set_step(self, n):
        pass

    def _detail(self, text):
        pass

    def _cancel_goals(self):
        pass

    def _clear_safety_stop(self):
        return self.safety_why

    def _alarm(self, code, level, message):
        self.alarms.append((code, message))

    def _answer(self, res, ok, msg):
        res.success, res.message = ok, msg
        return res


def press(fn, cell):
    return fn(cell, Trigger.Request(), Trigger.Response())


def test_resume_refused_while_homing():
    cell = Cell()
    cell._homing = True
    assert not press(TaskManager._on_resume, cell).success
    assert cell._state == CellState.PAUSED


def test_resume_after_reset_finished_does_not_start():
    cell = Cell()

    def home_done():                         # reset's homing ends during the wait
        cell._state = CellState.READY
    cell.during_wait = home_done
    assert not press(TaskManager._on_resume, cell).success
    assert cell._state == CellState.READY


def test_estop_during_resume_wait_is_kept():
    cell = Cell()

    def estop():
        cell._interrupt = 'estop'
        cell._state = CellState.ESTOP
    cell.during_wait = estop
    assert not press(TaskManager._on_resume, cell).success
    assert cell._state == CellState.ESTOP


def test_resume_normal():
    cell = Cell()
    assert press(TaskManager._on_resume, cell).success
    assert cell._state == CellState.RUNNING and cell._interrupt is None


def test_reset_rechecks_after_wait():
    cell = Cell()

    def other_reset():                       # a second reset got there first
        cell._homing = True
    cell.during_wait = other_reset
    assert not press(TaskManager._on_reset, cell).success


def test_weight_fault_uses_button_stop_and_interrupts_retry():
    from unittest.mock import MagicMock
    import pytest
    from seat_interfaces.msg import Alarm
    from seat_task.task_manager import Interrupted
    cell = MagicMock(spec=TaskManager)
    cell._lock = threading.RLock()
    cell._estop.side_effect = lambda message: TaskManager._estop(cell, message)
    msg = Alarm(message='인양 하중 오류 [unload] 119 g')
    TaskManager._weight_fault(cell, msg)
    cell._set_state.assert_called_once_with(CellState.ESTOP)
    cell._cancel_goals.assert_called_once()
    cell._alarm.assert_called_once_with('EX-13', Alarm.ERROR, msg.message)
    with pytest.raises(Interrupted):
        TaskManager._check(cell)


def test_collision_pauses_like_the_button():
    cell = Cell(CellState.RUNNING)
    cell._interrupt = None
    assert TaskManager._collision(cell, 5)
    assert cell._state == CellState.PAUSED and cell._interrupt == 'pause'
    assert cell.alarms[0][0] == 'EX-14' and 'SAFE_STOP' in cell.alarms[0][1]


def test_collision_ignored_unless_running():
    cell = Cell(CellState.PAUSED)
    assert not TaskManager._collision(cell, 5)
    assert not cell.alarms


def test_resume_refused_while_safety_stop_stays():
    cell = Cell()
    cell.safety_why = '재개 불가: 안전 정지'
    r = press(TaskManager._on_resume, cell)
    assert not r.success and cell._state == CellState.PAUSED
