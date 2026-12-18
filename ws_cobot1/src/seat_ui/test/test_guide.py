"""What the HMI tells the operator in PAUSED, ERROR and ESTOP."""
from seat_ui.constants import ERROR, ESTOP, PAUSED, READY, RUNNING
from seat_ui.guide import guide


def test_only_when_stopped():
    assert guide(READY, 0, 1) is None and guide(RUNNING, 5, 1) is None


def test_paused_by_step():
    assert '재개할 수 없어요' in guide(PAUSED, 2, 2)[1] and '2번 칸' in guide(PAUSED, 2, 2)[1]
    assert '검사대 위' in guide(PAUSED, 3, 1)[1]
    assert '처음부터' in guide(PAUSED, 5, 1)[1]
    assert '펜' in guide(PAUSED, 8, 1)[1]
    assert '밀어내기부터' in guide(PAUSED, 10, 1)[1]
    assert '등급 칸' in guide(PAUSED, 11, 1)[1]


def test_error_by_alarm():
    assert '등급 칸' in guide(ERROR, 10, 1, 'unload 실패, 시트가 검사대에 남음')[1]
    assert 'RG2' in guide(ERROR, 0, 1, 'RG2 초기 동작 또는 파지 상태 확인 필요')[1]
    assert 'sodreal' in guide(ERROR, 0, 1, '시작 전 홈 이동 실패')[1]
    assert '다시 실행' in guide(ERROR, 0, 1, 'load: motion_server 응답 없음')[1]
    assert '리셋' in guide(ERROR, 0, 1, '')[1]
    assert '펜꽂이' in guide(ESTOP, 8, 1)[1]


def test_weight_alarm():
    from seat_ui.guide import guide, ESTOP
    title, detail = guide(ESTOP, 10, 1, '인양 하중 오류 [unload] 119 g')
    assert '비상정지' in title and '119 g' in detail and '지지' in detail
