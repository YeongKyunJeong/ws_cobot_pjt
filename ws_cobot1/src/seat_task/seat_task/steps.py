"""The 11 process steps, and how Action feedback maps onto them."""

STEP_NAMES = {
    0: '대기',
    1: '집어서 눕혀 운반',
    2: '부드럽게 놓기',
    3: '밀어 정렬 + 가장자리 짚기',
    4: 'PRESS27 27점 스캔',
    5: 'CHECK9 + DETAIL',
    6: 'CURVE 하중 곡선',
    7: '펜 집기 + 끝 높이',
    8: '기호 그리기',
    9: '펜 반납',
    10: '밀어내고 잡기',
    11: '등급별 분류 · 기록',
}

# Load.action feedback `stage` -> step
LOAD_STAGE_STEP = {
    'slot_check': 1, 'pick': 1, 'carry': 1,
    'place': 2,
    'align': 3, 'edge': 3,
}

# Unload.action feedback `stage` -> step
UNLOAD_STAGE_STEP = {'push': 10, 'grasp': 10, 'place': 11}

# Load stages after which the sheet is already on the inspection bed
ON_BED_STAGES = ('place', 'align', 'edge')


def scan_step(kind):
    """Return the process step for a MeasurePoint kind (PRESS27=0 ... CURVE=3)."""
    return {0: 4, 1: 5, 2: 5, 3: 6}[kind]
