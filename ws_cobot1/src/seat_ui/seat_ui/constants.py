"""
seat_interfaces와 같은 상수, 화면 문구, 색, 27점 좌표, 관절 · 그리퍼 환산.

좌표는 두 가지를 씁니다.

- 로봇 베이스 좌표 (mm): ROS 메시지(MeasurePoint, InspectionResult, Mark)와 화면 글자.
- 시트 좌표 (mm, 0~300): 누름 시트 · 히트맵을 그릴 때만. 로봇 = 시트 + SHEET_OFFSET.
"""

import math


READY, RUNNING, PAUSED, ERROR, ESTOP = range(5)
STATE_TEXT = {READY: '대기', RUNNING: '작동 중', PAUSED: '일시정지', ERROR: '오류',
              ESTOP: '비상정지'}
PASS, REWORK, FAIL, MANUAL = range(4)
GRADE_TEXT = {PASS: '합격', REWORK: '재작업', FAIL: '불합격', MANUAL: '수작업'}
GRADE_CODE = {PASS: 'PASS', REWORK: 'REWORK', FAIL: 'FAIL', MANUAL: 'MANUAL'}
DEFECT_TEXT = {0: '없음', 1: '기공 (VOID)', 2: '연질 (SOFT)', 3: '경질 (HARD)',
               4: '두꺼움 (THICK)', 5: '얇음 (THIN)'}
# MeasurePoint 측정 단계. 지금은 PRESS27 · CHECK9만 옵니다 (DETAIL · CURVE는 뺐고 값만 msg와 맞춤)
PRESS27, CHECK9, DETAIL, CURVE = range(4)
# CHECK9: 의심점마다 30 × 24 mm 간격 3×3 (가운데는 PRESS27 값 재사용, 둘레 8점). zone = 출발 PRESS27 점 번호
CHECK9_STEP_X, CHECK9_STEP_Y = 30.0, 24.0           # seat_inspection/config/seat_scan.yaml과 같게
MARK_X, MARK_TRI, MARK_O = range(3)
MARK_TEXT = {MARK_X: 'X', MARK_TRI: '△', MARK_O: 'O'}
DRAWN_PENDING, DRAWN_OK, DRAWN_SKIPPED = range(3)   # Mark.drawn
STIFFNESS, THICKNESS = 0, 1
INFO, WARN, ERR = range(3)                          # Alarm.level
LEVEL_NAME = {INFO: 'INFO', WARN: 'WARN', ERR: 'ERROR'}

# seat_task/steps.py의 STEP_NAMES와 같게 (화면 위쪽 · 로그는 /cell/state의 step_name을 그대로 씀)
STEP_NAMES = ['', '집어서 눕혀 운반', '부드럽게 놓기', '밀어 정렬 + 홈 복귀', 'RG2 닫기 · PRESS27',
              'CHECK9', '홈 · RG2 열기', '펜 집기 + 끝 높이', '기호 그리기', '펜 반납',
              '밀어내고 잡기', '등급별 분류 · 기록']
STAGES = [('투입', 1, 2), ('위치 확정', 3, 3), ('측정 · 판정', 4, 6), ('결함 표시', 7, 9),
          ('배출', 10, 11)]

# 진한 파랑 · 흰색 테마. 위아래 바(BAR_*)는 진한 파랑 위에 흰 글자.
BG, PANEL, PANEL2, LINE = '#CFE1FB', '#FFFFFF', '#BBD4F8', '#8FB4EC'
TEXT, MUTED = '#0B2559', '#3F5F94'
BLUE, BLUE_DIM, BLUE_TEXT = '#1D4ED8', '#BFDBFE', '#1E40AF'
GREEN, AMBER, RED, VIOLET = '#16A34A', '#D97706', '#DC2626', '#7C3AED'
BAR, BAR_LINE, BAR_CHIP = '#1E40AF', '#1E3A8A', '#2F5FD0'
BAR_TEXT, BAR_MUTED, BAR_CHIP_TEXT = '#FFFFFF', '#DBEAFE', '#BFDBFE'
BAR_ERR = '#FECACA'
# 진한 파랑 바 위에서 읽히는 상태 글자색
STATE_COLOR_BAR = {READY: '#86EFAC', RUNNING: '#FFFFFF', PAUSED: '#FCD34D', ERROR: '#FCA5A5',
                   ESTOP: '#FCA5A5'}
# 바 위 상태등. 오류 · 비상정지는 흐리지 않은 빨강으로 눈에 띄게
LAMP_COLOR = {READY: '#22C55E', RUNNING: '#FFFFFF', PAUSED: '#FBBF24', ERROR: '#EF4444',
              ESTOP: '#EF4444'}
RED_SOFT = '#FEE2E2'    # 미해결 알람 탭처럼 연한 빨강 바탕
GRADE_COLOR = {PASS: GREEN, REWORK: AMBER, FAIL: RED, MANUAL: VIOLET}
LINK_TIMEOUT = 5.0  # /cell/state가 이 시간(초) 동안 안 오면 연결 끊김
LOG_LINES = 500     # 로그 서랍에 보이는 최대 줄 수
THICK_LIMIT = 3.0   # 두께가 중앙값에서 이 mm 넘게 벗어난 점은 THICK / THIN 대상

# 사이클 목표 시간(초, 기획서 BR-04). 기획서 값이 바뀌면 여기만 고치면 됩니다.
TARGET_NORMAL = 110     # 1~4, 10, 11단계만 거친 정상 시트
TARGET_CHECKED = 130    # 5 · 6단계(확인)까지 거친 시트
TARGET_DEFECT = 150     # 7~9단계(기호 표시)까지 거친 시트
TARGET_LINE_AVG = 110   # 이번 작업 평균 목표

# 누름 시트 (파스텔). 히트맵은 진한 눈금을 그대로 씁니다.
P_SHEET, P_SHEET_LINE = '#F3E4A6', '#B9A564'
P_OK, P_REWORK, P_FAIL = '#A8DDB5', '#F6C99A', '#F2A7A0'
P_NOW, P_NOW_LINE = '#A9CCF0', '#3C87BE'
P_NOW_PEAK = '#5BA3E6'      # 측정 중인 점이 숨쉴 때 가장 진한 색 (작동 중)
P_TODO, P_RING = '#C4C8CD', '#6B6246'
P_TEXT, P_TODO_TEXT = '#3F3A28', '#4F555C'
P_MISS = '#D6C8F2'      # 측정 실패 점 (MeasurePoint.ok = false)
# 측정 완료: 다 쟀지만 판정은 아직인 점. 판정 전에 '정상'(초록)으로 보이지 않게, 다른 점 색(모두 연한
# 파스텔)과 밝기 · 색상이 다른 진한 청회색. 글자는 흰색
P_DONE, P_DONE_TEXT = '#5B6B82', '#FFFFFF'
# 판정 전, CHECK9 중: 의심점 (아직 확인 전 · 애매) / 이상 확정 (이상 영역 · 작은 기공)
P_SUSPECT, P_ANOMALY = '#F5C542', '#D9534F'

# ---------------------------------------------------------------- 시트와 27점
SHEET_MM = 300.0
SHEET_OFFSET = (305.0, -127.5)      # 로봇 베이스 = 시트 + 이 값 (1번 점 시트 (30, 30) = 로봇 (335, -97.5))
# 화면 방향: 시트 x는 오른쪽, 시트 y는 위쪽 (1번 점이 왼쪽 아래). 실제 셀에서 보는 방향과 다르면 뒤집으세요.
VIEW_FLIP_X = False
VIEW_FLIP_Y = False
VIEW_ROTATE_CCW = True      # 누름 시트 그림을 반시계 방향으로 90도 돌려서 보여 줍니다


def sheet_points():
    """
    팀 27점 표 (시트 좌표 mm, 가장자리 여부). 번호는 1번 = 시트 (30, 30)부터 가로 순서.

    행은 y = 30, 78, 126, 174, 222, 270. 5점 행은 x = 30~270, 4점 행은 x = 60~240.
    가장자리 13점 = 맨 아래 · 맨 위 행과 5점 행의 양 끝, 안쪽 14점 = 나머지.
    """
    points = []
    for row in range(6):
        y = 30.0 + row * 48.0
        xs = [30.0, 90.0, 150.0, 210.0, 270.0] if row % 2 == 0 else [60.0, 120.0, 180.0, 240.0]
        for j, x in enumerate(xs):
            edge = row in (0, 5) or (len(xs) == 5 and j in (0, len(xs) - 1))
            points.append((x, y, edge))
    return points


POINTS = sheet_points()


def to_robot(x, y):
    """시트 좌표 → 로봇 베이스 좌표 (mm)."""
    return x + SHEET_OFFSET[0], y + SHEET_OFFSET[1]


def to_sheet(x, y):
    """로봇 베이스 좌표 → 시트 좌표 (mm)."""
    return x - SHEET_OFFSET[0], y - SHEET_OFFSET[1]


POINTS_ROBOT = [to_robot(x, y) for x, y, _e in POINTS]


def nearest_point(x, y, limit=12.0):
    """시트 좌표 (x, y)에서 limit mm 안의 가장 가까운 27점 번호(0부터), 없으면 None."""
    best, dist = None, limit
    for i, (px, py, _e) in enumerate(POINTS):
        d = math.hypot(px - x, py - y)
        if d <= dist:
            best, dist = i, d
    return best


# ---------------------------------------------------------------- 로봇 상태 창
JOINTS = ['J1', 'J2', 'J3', 'J4', 'J5', 'J6']
JOINT_NAMES = ['joint_1', 'joint_2', 'joint_3', 'joint_4', 'joint_5', 'joint_6']
TORQUE_REF = [163.0, 163.0, 96.0, 50.0, 50.0, 50.0]   # 토크 막대 기준: URDF 관절 토크 한계 (계약서)
JOINT_STALE_S = 2.0     # 이 시간(초) 동안 joint_states가 안 오면 "마지막 값"으로 표시

# RG2 손가락 관절각(rad) → 폭(mm). seat_motion/gripper.py의 joint_to_width_mm과 같은 식.
RG2_L1, RG2_L3 = 0.108505, 0.055
RG2_THETA1, RG2_THETA3, RG2_DY = 1.41371, 0.76794, -0.0144


def grip_width_mm(q):
    """/onrobot_joint_states의 손가락 관절각(rad) → 그리퍼 폭(mm)."""
    return 2000.0 * (RG2_L3 * math.cos(q + RG2_THETA3) + RG2_DY
                     + RG2_L1 * math.cos(RG2_THETA1))


def grip_joint(width_mm):
    """그리퍼 폭(mm) → 손가락 관절각(rad). 데모 백엔드용 역변환."""
    c = (width_mm / 2000.0 - RG2_DY - RG2_L1 * math.cos(RG2_THETA1)) / RG2_L3
    return math.acos(max(-1.0, min(1.0, c))) - RG2_THETA3
