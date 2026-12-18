"""
What the operator should do now: shown above the buttons in PAUSED, ERROR and ESTOP.

guide(state, step, slot, alarm) -> (title, text) or None. step is CellState.step
(1-3 Load, 4-6 inspection, 7-9 pen, 10-11 Unload), alarm is the message of the
last unresolved alarm (or ''). The rules follow task_manager: resume homes first
after Load, inspection and Unload, and refuses while the RG2 holds the sheet or
after the sheet is already on the bed.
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


def _error(alarm, slot):
    where = f'투입대 {slot}번 칸' if slot else '투입대 그 칸'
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
    if 'inspect' in alarm or '측정' in alarm:
        return ('측정 중에 멈췄어요. 로봇이 시트 위에 낮게 있을 수 있어요.\n'
                '→ 주변을 확인하고 리셋 (로봇이 위로 올라가 홈으로 갑니다).')
    return '알람 내용을 확인하고 원인을 없앤 뒤 리셋하세요.'


def guide(state, step, slot, alarm=''):
    """(title, text) for PAUSED / ERROR / ESTOP, else None."""
    if state == PAUSED:
        return '일시정지 · 이렇게 하세요', _paused(step, slot)
    if state == ERROR:
        return '오류 · 이렇게 하세요', _error(alarm or '', slot)
    if state == ESTOP:
        if '인양 하중 오류' in (alarm or ''):
            return ('비상정지 · 인양 하중 확인',
                    alarm + '\n낙하 위험을 확인하고 쿠션을 지지하세요. 원인 해결 후 리셋하세요.')
        return ('비상정지 · 이렇게 하세요',
                '원인을 없애고, 시트는 투입대 그 칸(또는 등급 칸) · 펜은 펜꽂이에 둔 뒤 리셋하세요.\n'
                '로봇이 시트를 쥐고 있으면 ' + OPEN_RG2.replace('빼고', '빼세요.'))
    return None
