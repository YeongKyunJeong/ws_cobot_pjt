"""
What the operator should do now: shown above the buttons in PAUSED, ERROR and ESTOP.

guide(state, step, slot, alarm, code) -> (title, text) or None. step is CellState.step
(1-3 Load, 4-6 inspection, 7-9 pen, 10-11 Unload), alarm is the message of the
last unresolved alarm (or ''). The rules follow task_manager: resume homes first
after Load, inspection and Unload, and refuses while the RG2 holds the sheet or
after the sheet is already on the bed.

notice(code, message, slot) -> (title, text) or None: what to do about a warning
that does not stop the cell (READY / RUNNING): empty feeder, start blocked, a
retry, a skipped slot, a sheet sent to manual, marks not drawn. 12-18.
"""
from .constants import ERROR, ESTOP, PAUSED

SORT = '등급 칸(1 합격 · 2 재작업 · 3 불합격/수작업)'
OPEN_RG2 = '시트를 손으로 받친 채 RG2를 열어(OnRobot 화면 또는 티치 펜던트) 빼고'


def _paused(step, slot):
    where = f'투입대 {slot}번 칸' if slot else '투입대 그 칸'
    if step == 0:
        return '재개하면 다음 시트부터 이어 갑니다.'
    if step == 1:
        return (f'재개: 로봇이 홈으로 간 뒤 {where}의 시트를 처음부터 다시 집습니다.\n'
                f'로봇이 시트를 들고 있으면 재개가 거절돼요 → {OPEN_RG2} {where}에 둔 뒤 리셋.')
    if step == 2:
        return (f'로봇이 시트를 들고 있어서 재개할 수 없어요.\n'
                f'→ {OPEN_RG2} {where}에 둔 뒤 리셋 → 작업 시작.')
    if step == 3:
        return (f'시트가 이미 검사대 위에 있어서 재개할 수 없어요.\n'
                f'→ 시트를 {where}에 돌려놓고 리셋 → 작업 시작 (1단계부터 다시).')
    if step in (4, 5, 6):
        return '재개: 로봇이 위로 올라가 홈에서 RG2를 연 뒤 측정을 처음부터 다시 합니다.'
    if step in (7, 8, 9):
        return ('재개: 펜 표시를 다시 보냅니다.\n'
                '펜이 떨어졌거나 펜꽂이 밖에 있으면 → 펜을 펜꽂이에 꽂고 리셋.')
    if step == 10:
        return '재개: 로봇이 홈으로 간 뒤 배출을 밀어내기부터 다시 합니다.'
    if step == 11:
        return (f'로봇이 시트를 들고 있으면 재개가 거절돼요.\n'
                f'→ {OPEN_RG2} {SORT}에 둔 뒤 리셋.')
    return '재개하면 멈춘 단계부터 이어 갑니다.'


def _error(alarm, slot, code=''):
    where = f'투입대 {slot}번 칸' if slot else '투입대 그 칸'
    if '내부 오류' in alarm:
        return ('task_manager 프로그램 오류예요.\n'
                '→ 터미널(T2)의 오류를 확인하고, 로봇 주변을 본 뒤 리셋. 계속되면 셀을 다시 켜세요.')
    if '하중 확인' in alarm:
        return ('작업 전 인양 하중 확인이 안 됐어요: ' + alarm.split('·')[-1].strip() + '\n'
                '→ motion_server가 켜져 있는지, 그리퍼에 아무것도 없는지 확인하고 리셋.')
    if '검사대에 남음' in alarm:
        return f'배출을 못 했어요. 시트를 손으로 {SORT}에 옮긴 뒤 리셋하세요.'
    if 'RG2' in alarm or '파지' in alarm:
        return (f'RG2가 무언가를 잡고 있거나 열리지 않아요.\n'
                f'→ 시트를 쥐고 있으면 {OPEN_RG2} {where}에 둔 뒤 리셋.')
    if '홈' in alarm:
        return ('로봇이 홈으로 가지 못했어요.\n'
                '→ 로봇 주변 · 티치 펜던트 오류를 확인하고 리셋. 계속되면 드라이버(sodreal)를 다시 켜세요.')
    if '응답 없음' in alarm:
        return ('셀 노드나 로봇 드라이버가 응답하지 않아요.\n'
                '→ 터미널의 오류를 확인하고, 꺼졌으면 다시 실행한 뒤 리셋.')
    if code == 'EX-05' or 'inspect' in alarm or '측정' in alarm:
        return ('측정 중에 멈췄어요. 로봇이 시트 위에 낮게 있을 수 있어요.\n'
                '→ 주변을 확인하고 리셋 (로봇이 위로 올라가 홈으로 갑니다).')
    return '알람 내용을 확인하고 원인을 없앤 뒤 리셋하세요.'


def guide(state, step, slot, alarm='', code=''):
    """(title, text) for PAUSED / ERROR / ESTOP, else None."""
    if state == PAUSED:
        if code == 'EX-14':
            return ('충돌 감지 · 일시정지 · 이렇게 하세요',
                    '로봇이 무언가에 부딪혀 안전 정지했어요.\n'
                    '→ 로봇 주변 · 손가락 · 시트 · 펜을 확인하고 걸린 것을 치우세요. 재개하면 안전 정지를 '
                    '풀고 이어서 하고, 처음부터 하려면 리셋하세요. 재개가 거절되면 티치 펜던트에서 '
                    '안전 정지를 해제한 뒤 다시 재개하세요.\n' + _paused(step, slot))
        return '일시정지 · 이렇게 하세요', _paused(step, slot)
    if state == ERROR:
        return '오류 · 이렇게 하세요', _error(alarm or '', slot, code)
    if state == ESTOP:
        if '인양 하중 오류' in (alarm or ''):
            return ('비상정지 · 인양 하중 확인',
                    alarm + '\n낙하 위험을 확인하고 쿠션을 지지하세요. 원인 해결 후 리셋하세요.')
        return ('비상정지 · 이렇게 하세요',
                '원인을 없애고, 시트는 투입대 그 칸(또는 등급 칸) · 펜은 펜꽂이에 둔 뒤 리셋하세요.\n'
                '로봇이 시트를 쥐고 있으면 ' + OPEN_RG2.replace('빼고', '빼세요.'))
    return None


def notice(code, message, slot=0):
    """(title, text) for a warning that does not stop the cell, else None."""
    m = message or ''
    where = f'{slot}번 칸' if slot else '그 칸'
    if (code == 'EX-01' and '모두' in m) or '투입대가 비었' in m:
        return ('투입대가 비었어요',
                '시트를 투입대에 넣고 작업 시작을 누르세요. 일부 칸만 하려면 투입대 칸 선택에서 고르세요.')
    if code == 'EX-01':
        return ('빈 칸 건너뜀',
                f'{where}이 비어 있어 다음 칸으로 넘어갔어요. 시트를 넣었는데 이렇게 나오면 시트가 칸 '
                '안쪽에 바르게 놓였는지 확인하세요.')
    if '시작 차단' in m:
        why = m.split('·', 1)[-1].strip()
        return ('작업 시작이 막혔어요',
                f'인양 하중 확인이 안 됐어요 ({why}). → motion_server가 켜져 있는지, 그리퍼가 비어 '
                '있는지 확인하고 다시 작업 시작을 누르세요.')
    if code == 'EX-02' and m.startswith('load 실패'):
        return ('집기 재시도 중',
                '시트를 집지 못해 다시 시도해요. 계속되면 일시정지 후 시트가 칸에 바르게 놓였는지 '
                '확인하세요.')
    if code == 'EX-02' and '건너뜀' in m:
        return ('시트 건너뜀',
                f'{where} 시트를 집지 못해 건너뛰었어요. 작업이 끝나면 그 시트 위치를 바로잡고 그 칸만 '
                '골라 다시 하세요.')
    if code == 'EX-02' and 'unload 실패' in m:
        return ('배출 재시도 중',
                '배출을 다시 시도해요. 계속되면 일시정지 후 시트 · 그리퍼 주변을 확인하세요.')
    if code == 'EX-04':
        return ('수작업으로 분류',
                '투입 중 시트가 검사대 위에서 멈춰 검사 없이 수작업 칸(3)으로 배출해요. 끝나면 그 '
                '시트를 손으로 검사하거나 투입대에 다시 넣어 검사하세요.')
    if code == 'EX-05':
        return ('수작업으로 분류',
                '측정을 끝내지 못해 수작업 칸(3)으로 배출해요 (' + m.split(':', 1)[-1].strip() + '). '
                '그 시트는 손으로 검사하거나 다시 넣어 검사하세요.')
    if code == 'EX-08':
        pen = ('펜 반납에 실패했으면 펜이 그리퍼에 남아 있을 수 있어요 → 일시정지 후 펜을 빼서 '
               '펜꽂이에 꽂으세요. ')
        return ('기호 못 그림 (기록만)',
                pen + '배출된 시트의 못 그린 기호는 이력의 기공 위치를 보고 손으로 표시하세요.')
    if code == 'EX-14':
        return ('충돌 감지', '로봇이 안전 정지했어요. 주변을 확인하세요.')
    return None
