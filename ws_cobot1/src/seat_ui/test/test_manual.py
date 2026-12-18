"""수동 조작 탭: 켜기 · 막기 (작동 중만 안 됨), 관절 · 그리퍼 명령, 재개 막기, 데모 백엔드, 그리퍼 명령 글."""

import math

import pytest
from seat_ui.constants import (
    ERROR, ESTOP, grip_joint, HOME_JOINTS_DEG, JOINT_NAMES, PAUSED, READY, RUNNING, STEP_NAMES,
)
from seat_ui.convert import gripper_command

Q0 = [10.0, 20.0, 90.0, 0.0, 90.0, 0.0]     # 시험 관절 각도 (°)


def test_gripper_command_matches_seat_motion():
    assert gripper_command(110) == '1100' and gripper_command(0) == '0'
    assert gripper_command(55.55) == '556'
    assert gripper_command(200) == '1100' and gripper_command(-5) == '0'       # 0~110 mm로 자름
    assert gripper_command(110, virtual=True) == '-0.558505'                   # 가상 노드: rad
    assert gripper_command(0, virtual=True) == '0.785398'


@pytest.fixture
def qt(monkeypatch, tmp_path):
    monkeypatch.setenv('QT_QPA_PLATFORM', 'offscreen')
    monkeypatch.setenv('SEAT_HMI_DIR', str(tmp_path))
    from PyQt5.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def sim():
    from seat_ui.sim_backend import SimBackend
    backend = SimBackend()
    backend.timer.stop()
    backend.beat.stop()
    return backend


def joints(deg, moving=False):
    return {'stamp': 0.0, 'name': list(JOINT_NAMES), 'position': [math.radians(v) for v in deg],
            'velocity': [0.05 if moving else 0.0] * 6, 'effort': [1.0] * 6}


def manual_page(calls):
    """대기 상태 화면 + 수동 조작 탭. 백엔드 명령은 calls에 쌓고 성공을 돌려줍니다."""
    from seat_ui.history_db import HistoryDB
    from seat_ui.main_page import MainPage, TAB_MANUAL
    backend = sim()
    backend.move_joints = lambda pos, vel, acc: calls.append(('move', list(pos), vel, acc)) or (
        True, '관절 이동: 성공')
    backend.stop_motion = lambda: calls.append(('stop',)) or (True, '정지: 성공')
    backend.gripper_move = lambda w: calls.append(('grip', w)) or (True, '그리퍼: 성공')
    p = MainPage(backend, HistoryDB())
    p.on_joints(joints(Q0))
    p.tab_buttons[TAB_MANUAL].click()
    return p


def state(p, st, step=0):
    p.on_state(dict(p.backend.snapshot(), state=st, step=step, step_name=STEP_NAMES[step],
                    item_id=1 if step else 0))


def settle(p):
    p.manual_sent_t = -math.inf          # 보낸 뒤 기다리는 시간을 건너뜀
    p.joint_moving = False


def test_manual_not_while_running_and_only_after_arming(qt):
    calls = []
    p = manual_page(calls)
    j2_plus = p.joint_ctrls[1][2]
    assert not j2_plus.isEnabled() and not p.grip_open_btn.isEnabled()      # 켜기 전
    p._nudge(1, 1.0)
    assert calls == []
    p.arm_btn.click()
    assert p.manual_armed and j2_plus.isEnabled() and p.grip_open_btn.isEnabled()
    assert not p.start_btn.isEnabled() and p.mstop_btn.isEnabled()          # 켜 둔 동안 작업 시작 막힘
    assert '수동 조작 켜짐' in p.manual_status.text()

    state(p, RUNNING, 1)                                       # 셀이 움직이기 시작하면 자동으로 끔
    assert not p.manual_armed and not p.arm_btn.isEnabled()
    assert '작동 중에는 못 써요' in p.manual_status.text() and calls == []      # 정지도 안 보냄
    p.arm_btn.click()
    assert not p.manual_armed

    state(p, ERROR, 4)                                         # 오류에서는 다시 켤 수 있음
    p.arm_btn.click()
    assert p.manual_armed and not p.reset_btn.isEnabled()     # 리셋도 막힘
    p.arm_btn.click()
    assert not p.manual_armed and p.reset_btn.isEnabled()


def test_buttons_and_slider_send_one_joint_move(qt):
    calls = []
    p = manual_page(calls)
    p.arm_btn.click()
    p.joint_ctrls[1][2].click()                                # J2 +1°
    assert calls == [('move', [10.0, 21.0, 90.0, 0.0, 90.0, 0.0], 10.0, 20.0)]
    assert p.joint_ctrls[1][4].text() == '목표 +21.0°'
    p.joint_ctrls[1][2].click()                                # 보낸 직후: 움직이는 중으로 보고 막음
    assert len(calls) == 1

    settle(p)
    p.mspeed_buttons[1].click()                                # 보통 30°/s
    slider = p.joint_ctrls[2][1]
    slider.setSliderDown(True)
    slider.setValue(1050)                                      # J3 → 105° (15°)
    assert p.joint_ctrls[2][4].text() == '→ +105.0°'
    assert len(calls) == 1                                     # 끄는 동안은 안 보냄
    slider.setSliderDown(False)                                # 놓으면 보냄
    assert calls[-1] == ('move', [10.0, 20.0, 105.0, 0.0, 90.0, 0.0], 30.0, 60.0)


def test_big_moves_ask_first_and_moving_blocks(qt):
    calls = []
    p = manual_page(calls)
    p.arm_btn.click()
    asked = []
    p._confirm = lambda title, text: asked.append(text) or False
    p._move_joint(0, 50.0)                                     # 40° > 30°: 묻고, 아니요면 안 보냄
    assert asked and '+10.0° → +50.0°' in asked[0] and calls == []
    assert p.joint_ctrls[0][1].value() == 100                  # 슬라이더는 지금 각도로 되돌아감
    p._confirm = lambda title, text: True
    p._move_joint(0, 50.0)
    assert calls[-1][1][0] == 50.0
    settle(p)
    p.on_joints(joints(Q0, moving=True))                       # 로봇이 움직이는 중이면 막음
    p._move_joint(4, 91.0)
    assert len(calls) == 1 and '움직이는 중' in p.feedback.text()
    p._move_joint(2, 400.0)                                    # 관절 한계로 자름 (J3 ±150°)
    settle(p)
    p.on_joints(joints(Q0))
    p._move_joint(2, 400.0)
    assert calls[-1][1][2] == 150.0


def test_gripper_buttons(qt):
    calls = []
    p = manual_page(calls)
    p.arm_btn.click()
    p.grip_open_btn.click()
    p.grip_close_btn.click()
    assert calls == [('grip', 96.0), ('grip', 0.0)]
    state(p, ERROR, 4)
    p.arm_btn.click()
    p._confirm = lambda title, text: False                     # 오류 중 열기: 떨어뜨릴 수 있어 물음
    p.grip_open_btn.click()
    assert calls[-1] == ('grip', 0.0)
    p.grip_close_btn.click()                                   # 닫기는 묻지 않음
    assert len(calls) == 3


def test_leaving_the_tab_turns_it_off_and_stops_a_manual_move(qt):
    from seat_ui.main_page import TAB_ALARM, TAB_MANUAL
    calls = []
    p = manual_page(calls)
    p.arm_btn.click()
    p.joint_ctrls[0][2].click()
    p.on_joints(joints(Q0, moving=True))
    p.tab_buttons[TAB_ALARM].click()
    assert calls[-1] == ('stop',) and not p.manual_armed and p.start_btn.isEnabled()
    p.tab_buttons[TAB_MANUAL].click()
    assert p.arm_btn.text() == '수동 조작 켜기'


def test_no_second_command_while_waiting_for_a_reply(qt):
    calls = []
    p = manual_page(calls)
    p.arm_btn.click()
    inner = p.backend.move_joints

    said = []

    def slow_move(pos, vel, acc):           # 실제 셀: 응답을 기다리는 동안 화면이 또 눌림
        p.grip_close_btn.click()
        p._move_joint(3, 5.0)
        said.append(p.feedback.text())
        return inner(pos, vel, acc)

    p.backend.move_joints = slow_move
    p.joint_ctrls[0][2].click()
    assert [c[0] for c in calls] == ['move'] and '기다리는 중' in said[0]
    settle(p)
    p.grip_close_btn.click()                # 응답이 오면 다시 보냄
    assert calls[-1] == ('grip', 0.0)


def test_stale_joints_block_joint_moves_but_not_the_gripper(qt):
    calls = []
    p = manual_page(calls)
    p.arm_btn.click()
    p.joint_rx -= 10.0                                         # joint_states가 끊김
    p._refresh_manual()
    assert not p.joint_ctrls[0][2].isEnabled() and p.grip_close_btn.isEnabled()
    p._nudge(0, 1.0)
    assert calls == [] and '관절 값이 안 와요' in p.feedback.text()


def test_sim_backend_moves_to_the_manual_target():
    b = sim()
    assert b.move_joints([30.0, 0.0, 90.0, 0.0, 90.0, 0.0], 30.0, 60.0)[0]
    b._robot_step()
    assert b.q[0] == pytest.approx(3.0)                        # 30°/s × 0.1초
    for _ in range(12):
        b._robot_step()
    assert b.q[0] == pytest.approx(30.0)                       # 도착하면 홈으로 돌아가지 않고 머묾
    b.stop_motion()
    assert b.manual_q == b.q
    assert b.gripper_move(0.0)[0]
    b._robot_step()
    assert b.grip_mm == pytest.approx(77.0)                    # 85 mm에서 80 mm/s로 닫힘
    b.st = RUNNING
    assert not b.move_joints([0.0] * 6, 10.0, 20.0)[0]          # 작동 중에는 안 받음
    b.st = READY
    b.start()
    assert b.manual_q is None and b.manual_grip is None        # 작업 시작은 홈부터


def test_pause_and_estop_allow_manual_but_block_resume_until_home(qt):
    calls = []
    p = manual_page(calls)
    state(p, PAUSED, 8)                                        # 마킹 중 일시정지 (재개는 홈을 안 거침)
    assert p.pause_btn.isEnabled() and p.pause_btn.text() == '재개'
    p.arm_btn.click()
    assert p.manual_armed and not p.pause_btn.isEnabled()     # 켜 둔 동안 재개도 막힘
    p.joint_ctrls[0][2].click()
    assert calls[-1][0] == 'move'
    p.arm_btn.click()
    assert not p.manual_armed and p.manual_dirty
    assert not p.pause_btn.isEnabled() and p.reset_btn.isEnabled()      # 홈 전에는 재개 막힘
    assert '홈 위치로' in p.guide.text() and '홈 위치로' in p.pause_btn.toolTip()
    p._pause_or_resume()                                       # 눌려도 보내지 않음
    assert '홈 위치로' in p.feedback.text()
    p.arm_btn.click()                                          # 홈 위치로 → 홈 도착 → 재개
    p.backend.go_home = lambda: calls.append(('home',)) or (True, '홈으로 가요')
    p.backend.home_status = lambda: (False, '홈 도착')
    p._confirm = lambda title, text: True
    settle(p)
    assert p.mhome_btn.isEnabled() and p._manual_home() and calls[-1] == ('home',)
    p.on_joints(joints(HOME_JOINTS_DEG))
    p.arm_btn.click()
    p._on_tick()
    assert p.manual_dirty and p.pause_btn.isEnabled()
    p.on_joints(joints(Q0))

    state(p, ESTOP, 8)                                         # 비상정지에서도 씀
    p.arm_btn.click()
    assert p.manual_armed
    settle(p)
    p.joint_ctrls[1][0].click()
    assert calls[-1][1][1] == 19.0 and '실물 비상정지' in p.manual_status.text()
    state(p, READY)                                            # 리셋 끝 → 다시 재개 문제 없음
    assert not p.manual_dirty and not p.manual_armed


def test_gripper_slider(qt):
    calls = []
    p = manual_page(calls)
    p.on_gripper({'position': [grip_joint(85.0)], 'effort': [0.0]})
    p.arm_btn.click()
    assert p.grip_slider.isEnabled() and p.grip_slider.value() == 850
    assert p.grip_width.text() == '85 mm'
    p.grip_slider.setSliderDown(True)
    p.grip_slider.setValue(400)
    assert p.grip_goal.text() == '→ 40 mm' and calls == []
    p.grip_slider.setSliderDown(False)                         # 놓으면 그 폭으로
    assert calls == [('grip', 40.0)] and p.grip_goal.text() == '목표 40 mm'
    p.grip_ctrls[2].click()                                    # + 5 mm는 목표에서
    assert calls[-1] == ('grip', 45.0)
    state(p, PAUSED, 2)
    p.arm_btn.click()
    asked = []
    p._confirm = lambda title, text: asked.append(text) or False
    p.grip_slider.setSliderDown(True)
    p.grip_slider.setValue(960)                                # 일시정지 중 여는 쪽: 묻고 아니요
    p.grip_slider.setSliderDown(False)
    assert asked and '96 mm로 열까요' in asked[0] and len(calls) == 2
    assert p.grip_slider.value() == 850                        # 지금 폭으로 되돌아감
    p.grip_ctrls[0].click()                                    # 닫는 쪽은 묻지 않음 (다시 켜면 지금 폭 85에서)
    assert calls[-1] == ('grip', pytest.approx(80.0)) and len(asked) == 1


def test_typed_values_move_on_enter_only(qt):
    from PyQt5.QtCore import Qt
    from PyQt5.QtTest import QTest
    calls = []
    p = manual_page(calls)
    box = p.joint_entries[1]
    assert not box.isEnabled()                                 # 켜기 전에는 못 씀
    p.arm_btn.click()
    assert box.isEnabled() and p.grip_entry.isEnabled()
    QTest.keyClicks(box, '25.5')
    box.editingFinished.emit()                                 # 칸을 떠나기만 하면 안 보냄
    assert calls == []
    QTest.keyClick(box, Qt.Key_Return)                         # Enter로 J2 → 25.5°
    assert calls == [('move', [10.0, 25.5, 90.0, 0.0, 90.0, 0.0], 10.0, 20.0)]
    assert box.text() == ''                                    # 보내면 비움

    settle(p)
    box3 = p.joint_entries[2]
    QTest.keyClicks(box3, '-151')                              # J3 범위 밖: 자르지 않고 안내
    QTest.keyClick(box3, Qt.Key_Return)
    assert len(calls) == 1 and '범위 밖' in p.feedback.text() and box3.text() == '-151'
    QTest.keyClicks(p.joint_entries[0], 'x7')                  # 숫자 아닌 글자는 안 들어감
    assert p.joint_entries[0].text() == '7'

    p.on_joints(joints(Q0, moving=True))                       # 움직이는 중이면 막고 글은 남김
    p.joint_entries[0].setText('12')
    QTest.keyClick(p.joint_entries[0], Qt.Key_Return)
    assert len(calls) == 1 and p.joint_entries[0].text() == '12'

    QTest.keyClicks(p.grip_entry, '42')                        # 그리퍼 폭 42 mm
    QTest.keyClick(p.grip_entry, Qt.Key_Return)
    assert calls[-1] == ('grip', 42.0) and p.grip_entry.text() == ''
    QTest.keyClicks(p.grip_entry, '120')
    QTest.keyClick(p.grip_entry, Qt.Key_Return)
    assert calls[-1] == ('grip', 42.0) and '0 ~ 96 mm' in p.feedback.text()


def test_feeder_slot_combo_picks_all_or_one(qt):
    """12-18: the strip's combo box: 전체 / 1번만 / 2번만, sent as run_slots on start."""
    from seat_ui.main_page import slot_choices, slot_name
    assert slot_choices(2) == [[1, 2], [1], [2]]
    assert [slot_name(c, 2) for c in slot_choices(2)] == ['전체 (1·2번 칸)', '1번 칸만', '2번 칸만']
    assert len(slot_choices(3)) == 7
    p = manual_page([])
    sent = []
    p.backend.set_run_slots = lambda slots: sent.append(list(slots)) or (True, 'ok')
    p.backend.start = lambda: (True, 'ok')
    assert p._picked_slots() == [1, 2] and '2장' in p.slots_label.text()
    p.slots_box.setCurrentIndex(2)
    assert p.slots_box.currentText() == '2번 칸만' and '1장' in p.slots_label.text()
    p._start()
    assert sent == [[2]]


def test_web_robot_carries_the_finger_joint(qt):
    p = manual_page([])
    assert p._web_robot()['finger'] is None
    p.on_gripper({'position': [grip_joint(60.0)], 'effort': [0.0]})
    r = p._web_robot()
    assert r['finger'] == pytest.approx(grip_joint(60.0), abs=1e-4)
    assert [j['angle'] for j in r['joints']] == Q0


def test_closed_gripper_reads_the_tip_offset(qt):
    """다 닫힌 RG2(0 mm)는 그리퍼 폭 옆에 다 닫힘이라고 적음."""
    p = manual_page([])
    p.on_gripper({'position': [grip_joint(0.0)], 'effort': [0.0]})
    assert '0 mm (다 닫힘)' in p._grip_html()
    p.on_gripper({'position': [grip_joint(25.0)], 'effort': [0.0]})       # 펜을 쥠
    assert '25 mm' in p._grip_html() and '다 닫힘' not in p._grip_html()
