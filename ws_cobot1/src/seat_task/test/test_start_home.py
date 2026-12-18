"""Start confirms home before the first load; a failed home stops the cell."""
import threading
from unittest.mock import MagicMock

import pytest
from seat_interfaces.msg import CellState
from seat_task.task_manager import CellError, StepFailed, TaskManager
from std_srvs.srv import Trigger


def cell(home=None):
    c = MagicMock()
    c._weight_problem.return_value = ""
    c._clear_safety_stop.return_value = ""             # no robot safety stop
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
        c._sheet = SimpleNamespace(phase=phase, stage='', slot=1)
        TaskManager._on_resume(c, Trigger.Request(), Trigger.Response())
        assert c._state == CellState.RUNNING and c._home_first is home, phase


def test_resume_refused_while_the_sheet_is_held_or_already_on_the_bed():
    from types import SimpleNamespace
    from seat_task.task_manager import resume_blocked
    cases = [('load', 'pick', ''), ('load', 'carry', '확인하지 못했'), ('load', 'place', '확인하지 못했'),
             ('load', 'align', '검사대 위'), ('load', 'home', '검사대 위'),
             ('inspect', '', ''), ('unload', 'push', ''), ('unload', 'place', '들고')]
    for phase, stage, word in cases:
        why = resume_blocked(SimpleNamespace(phase=phase, stage=stage, slot=2))
        assert (word in why and why) if word else why == '', (phase, stage, why)
    assert resume_blocked(None) == ''
    # 12-18: carrying when paused, the RG2 opened by hand and the sheet put back: resume
    for stage in ('carry', 'place'):
        sheet = SimpleNamespace(phase='load', stage=stage, slot=2)
        assert '들고' in resume_blocked(sheet, held=True)
        assert resume_blocked(sheet, held=False) == ''


def test_gripper_held_reads_grip_status():
    from seat_task.task_manager import TaskManager
    for msg, want in (('폭 95.8 mm, 동작 중=False, 파지 감지=False, 파지 설정 40 N', False),
                      ('폭 22.0 mm, 동작 중=False, 파지 감지=True, 파지 설정 40 N', True),
                      ('폭 30.0 mm, 동작 중=False, 파지 감지=False, 파지 설정 40 N', True),
                      ('이미 실행 중입니다.', None)):
        c = MagicMock()
        c.grip_status.call.return_value = Trigger.Response(success='폭' in msg, message=msg)
        assert TaskManager._gripper_held(c) is want, msg


def test_missing_calibration_keeps_ready_without_home():
    c = cell()
    c._weight_problem.return_value = '하중 보정 필요'
    c._answer = TaskManager._answer
    reply = TaskManager._on_start(c, Trigger.Request(), Trigger.Response())
    assert not reply.success and '보정 필요' in reply.message
    assert c._state == CellState.READY and not c._home_first
    c._wake.set.assert_not_called()


def test_run_only_the_picked_feeder_slots():
    """12-18: run_slots [2] skips slot 1; the slot resets to 1 at the end."""
    from types import SimpleNamespace
    c = cell()
    c.run_slots, c._sheet, c.next_item_id = [2], None, 7
    done = []

    def run_sheet(s):
        done.append(s.slot)
        s.phase = 'done'
    c._run_sheet.side_effect = run_sheet
    import seat_task.task_manager as tm
    real = tm.Sheet
    tm.Sheet = lambda item, slot: SimpleNamespace(item_id=item, slot=slot, phase='load')
    try:
        TaskManager._run_cell(c)
    finally:
        tm.Sheet = real
    assert done == [2] and c._slot == 1 and c.next_item_id == 8
