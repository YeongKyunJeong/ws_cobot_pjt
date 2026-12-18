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


def test_collision_pause_guide():
    from seat_ui.guide import guide, PAUSED
    title, text = guide(PAUSED, 5, 1, '', 'EX-14')
    assert '충돌' in title and '티치 펜던트' in text and '처음부터' in text


def test_notice_for_every_warning():
    from seat_ui.guide import notice
    cases = [('EX-01', '투입대가 비었습니다: 보충 후 시작', '작업 시작'),
             ('EX-01', '2번 칸 비어 있음, 다음 칸', '2번 칸'),
             ('EX-02', '시작 차단 · 하중 확인 서비스 연결 필요', 'motion_server'),
             ('EX-02', 'load 실패 (1회): x', '다시 시도'),
             ('EX-02', '1번 칸 건너뜀', '그 칸만'),
             ('EX-02', 'unload 실패 (1회): x', '배출'),
             ('EX-04', 'load 실패 (검사대 위): 수작업 대기', '수작업'),
             ('EX-05', '측정 못 끝냄: 유효 점 70%', '유효 점 70%'),
             ('EX-08', '미표시 1개 (기록만)', '펜꽂이')]
    for code, msg, want in cases:
        n = notice(code, msg, 2)
        assert n is not None and want in n[1], (code, msg)
    assert notice('', '리셋 끝') is None


def test_error_guides_internal_and_weight():
    from seat_ui.guide import guide, ERROR
    assert 'T2' in guide(ERROR, 0, 1, "task_manager 내부 오류: KeyError('x')")[1]
    assert 'motion_server' in guide(ERROR, 1, 1, 'load 작업 전 하중 확인 실패 · 응답 없음')[1]
