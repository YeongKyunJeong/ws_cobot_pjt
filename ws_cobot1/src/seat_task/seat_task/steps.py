"""The 11 process steps, and how Action feedback maps onto them."""

STEP_NAMES = {
    0: '대기',
    1: '집어서 눕혀 운반',
    2: '부드럽게 놓기',
    3: '밀어 정렬 + 홈 복귀',
    4: '압자 집기 · 수평 · PRESS27',
    5: 'CHECK9 + DETAIL',
    6: 'CURVE + 압자 반납',
    7: '펜 집기 + 끝 높이',
    8: '기호 그리기',
    9: '펜 반납',
    10: '밀어내고 잡기',
    11: '등급별 분류 · 기록',
}

# Load.action feedback `stage` -> step (motion_server)
LOAD_STAGE_STEP = {
    'slot_check': 1, 'pick': 1, 'carry': 1,
    'place': 2,
    'align': 3, 'home': 3,
}

# Inspect.action feedback `stage` -> step (inspection_node)
INSPECT_STAGE_STEP = {
    'indenter_pick': 4, 'level': 4, 'press27': 4,
    'check9': 5, 'detail': 5,
    'curve': 6, 'indenter_return': 6, 'home': 6,
}

# Unload.action feedback `stage` -> step (motion_server)
UNLOAD_STAGE_STEP = {'push': 10, 'grasp': 10, 'place': 11}

# Load stages after which the sheet is already on the inspection bed
ON_BED_STAGES = ('place', 'align', 'home')
