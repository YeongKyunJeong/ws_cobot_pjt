"""
seat_interfaces와 같은 상수, 화면 문구, 색, 고밀도 121점 격자, 관절 · 그리퍼 환산.

좌표는 두 가지를 씁니다.

- 로봇 베이스 좌표 (mm): ROS 메시지(MeasurePoint, InspectionResult, Mark)와 화면 글자.
- 시트 좌표 (mm, 0~300): 누름 시트 · 히트맵을 그릴 때만. 로봇 = 시트 + SHEET_OFFSET.
"""

import math
import re


READY, RUNNING, PAUSED, ERROR, ESTOP = range(5)
STATE_TEXT = {READY: '대기', RUNNING: '작동 중', PAUSED: '일시정지', ERROR: '오류',
              ESTOP: '비상정지'}
PASS, REWORK, FAIL, MANUAL = range(4)
GRADE_TEXT = {PASS: '합격', REWORK: '재작업', FAIL: '불합격', MANUAL: '수작업'}
GRADE_CODE = {PASS: 'PASS', REWORK: 'REWORK', FAIL: 'FAIL', MANUAL: 'MANUAL'}
DEFECT_TEXT = {0: '없음', 1: '기공 (VOID)', 2: '연질 (SOFT)', 3: '경질 (HARD)',
               4: '두꺼움 (THICK)', 5: '얇음 (THIN)'}
# MeasurePoint.kind. 고밀도 스캔(scan_method:=dense)은 누른 점마다 CHECK9 (point_idx -1)를 보내고,
# 판정 뒤 가까운 점 값으로 27점을 PRESS27로 한 번 더 보냅니다. 화면은 CHECK9 121점만 씁니다.
PRESS27, CHECK9 = 0, 1
MARK_X, MARK_TRI, MARK_O = range(3)
MARK_TEXT = {MARK_X: 'X', MARK_TRI: '△', MARK_O: 'O'}
DRAWN_PENDING, DRAWN_OK, DRAWN_SKIPPED = range(3)   # Mark.drawn
STIFFNESS, THICKNESS = 0, 1
INFO, WARN, ERR = range(3)                          # Alarm.level
LEVEL_NAME = {INFO: 'INFO', WARN: 'WARN', ERR: 'ERROR'}

# seat_task/steps.py의 STEP_NAMES와 같게 (데모가 /cell/state의 step_name으로 그대로 보냄)
STEP_NAMES = ['', '집어서 눕혀 운반', '부드럽게 놓기', '밀어 정렬 + 홈 복귀', 'RG2 닫기 · PRESS27',
              'CHECK9', '홈 · RG2 열기', '펜 집기 + 끝 높이', '기호 그리기', '펜 반납',
              '밀어내고 잡기', '등급별 분류 · 기록']


def step_text(name):
    """task_manager의 단계 이름 → 화면 글 (4단계에서 121점을 다 누르고, 5단계는 쓰지 않음)."""
    return name.replace('PRESS27', '121점 누르기')


# 화면에 보이는 단계: task_manager 번호 5는 쓰지 않아 빼고, 보이는 번호는 1~10으로 다시 매김
SHOWN_STEPS = [1, 2, 3, 4, 6, 7, 8, 9, 10, 11]


def step_no(k):
    """task_manager 단계 번호(1~11) → 화면 번호(1~10)."""
    return k - 1 if k > 5 else k


STEP_TEXT = [step_text(n) for n in STEP_NAMES]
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
HEAT_STIFF_PCT = 18.0   # 히트맵 강성: 묶음 중앙값 대비 ±이 %에서 끝 색
HEAT_THICK_MM = 3.0     # 히트맵 두께: 시트 중앙값 대비 ±이 mm에서 끝 색

# 사이클 목표 시간(초, 기획서 BR-04). 기획서 값이 바뀌면 여기만 고치면 됩니다.
TARGET_NORMAL = 110     # 1~4, 10, 11단계만 거친 정상 시트
TARGET_CHECKED = 130    # 5 · 6단계(확인)까지 거친 시트
TARGET_DEFECT = 150     # 7~9단계(기호 표시)까지 거친 시트
TARGET_LINE_AVG = 110   # 이번 작업 평균 목표

# 누름 시트: 24 mm 칸을 빈틈 거의 없이 이어 붙인 사각 타일 (동그라미를 모아 두면 구멍처럼 보여서 뺌).
# 정상 칸은 대비를 낮추고, 눈에 띄는 것은 지금 누르는 칸과 기공 칸뿐이게 합니다.
P_SHEET, P_SHEET_LINE = '#F3E4A6', '#B9A564'
P_TODO, P_TODO_LINE = '#F7EECB', '#D9C98E'      # 아직 안 잰 칸 (빈 모눈)
P_DONE = '#B4C0D0'      # 측정 완료 · 판정 전 (정상이라고 할 수 없어 초록이 아닌 청회색)
P_OK, P_REWORK, P_FAIL = '#C9E7D1', '#F5B971', '#EF8E84'      # 판정 뒤: 정상 · 재작업 · 불합격 칸
P_NOW, P_NOW_LINE = '#A9CCF0', '#3C87BE'
P_NOW_PEAK = '#5BA3E6'      # 지금 누르는 칸이 숨쉴 때 가장 진한 색 (작동 중)
P_MISS = '#D6C8F2'      # 측정 실패 칸 (MeasurePoint.ok = false)

# ---------------------------------------------------------------- 시트
SHEET_MM = 300.0
SHEET_OFFSET = (305.0, -127.5)      # 로봇 베이스 = 시트 + 이 값 (1번 점 시트 (30, 30) = 로봇 (335, -97.5))
# 화면 방향: 시트 x는 오른쪽, 시트 y는 위쪽 (1번 점이 왼쪽 아래). 실제 셀에서 보는 방향과 다르면 뒤집으세요.
VIEW_FLIP_X = False
VIEW_FLIP_Y = False
VIEW_ROTATE_CCW = True      # 누름 시트 그림을 반시계 방향으로 90도 돌려서 보여 줍니다


def to_robot(x, y):
    """시트 좌표 → 로봇 베이스 좌표 (mm)."""
    return x + SHEET_OFFSET[0], y + SHEET_OFFSET[1]


def to_sheet(x, y):
    """로봇 베이스 좌표 → 시트 좌표 (mm)."""
    return x - SHEET_OFFSET[0], y - SHEET_OFFSET[1]


# ---------------------------------------------------------------- 고밀도 121점 (scan_method:=dense)
# 검사 노드 dense.py의 grid()와 같게: 1번 점 시트 (30, 30) = 로봇 (335, -97.5)부터 24 mm 간격 11 × 11.
# 누르는 순서는 지그재그 (짝수 행은 x가 커지는 쪽, 홀수 행은 돌아옴). 메시지에는 번호가 없어
# (CHECK9, point_idx -1) 좌표로 행 · 열을 찾습니다. 점 번호 = 누른 순서 1~121 (판정 글의 '점 [..]'과 같음).
DENSE_N = 11
DENSE_STEP_MM = 24.0
DENSE_ORIGIN = (30.0, 30.0)


def dense_grid():
    """누르는 순서대로 (행, 열, 시트 x, 시트 y) 121개."""
    out = []
    for r in range(DENSE_N):
        cols = range(DENSE_N) if r % 2 == 0 else range(DENSE_N - 1, -1, -1)
        for c in cols:
            out.append((r, c, DENSE_ORIGIN[0] + c * DENSE_STEP_MM,
                        DENSE_ORIGIN[1] + r * DENSE_STEP_MM))
    return out


DENSE_GRID = dense_grid()
DENSE_ORDER = {(r, c): k for k, (r, c, _x, _y) in enumerate(DENSE_GRID)}   # (행, 열) → 0부터 순서


def dense_cell(x, y):
    """로봇 좌표 (mm) → 가장 가까운 격자 (행, 열). 격자에서 반 칸 넘게 떨어지면 None."""
    sx, sy = to_sheet(x, y)
    c = round((sx - DENSE_ORIGIN[0]) / DENSE_STEP_MM)
    r = round((sy - DENSE_ORIGIN[1]) / DENSE_STEP_MM)
    if not (0 <= r < DENSE_N and 0 <= c < DENSE_N):
        return None
    gx, gy = DENSE_ORIGIN[0] + c * DENSE_STEP_MM, DENSE_ORIGIN[1] + r * DENSE_STEP_MM
    if abs(sx - gx) > DENSE_STEP_MM / 2 or abs(sy - gy) > DENSE_STEP_MM / 2:
        return None
    return r, c


def is_edge(cell):
    """테두리 묶음(바깥 한 줄 40점)인가. 판정은 테두리와 안쪽 81점을 따로 비교합니다 (dense.judge)."""
    r, c = cell
    return r in (0, DENSE_N - 1) or c in (0, DENSE_N - 1)


# 측정 중 시트 다시 밀어 맞추기 (seat_inspection dense.RESEAT_AFTER, 12-18 16:20): 스폰지가 누르는 동안 −x로
# 밀려서, 3 · 5 · 7행의 −x 끝 점(44 · 66 · 88번)을 누른 뒤 투입 정렬처럼 +x, 이어서 +y로 밀고 이어 눌러요.
# 그동안 CellState.detail은 '고밀도 44/121'이고, 다음 점을 누르기 시작하면 '고밀도 45/121 누르는 중'.
RESEAT_AFTER_POINTS = (44, 66, 88)
_DETAIL_DONE = re.compile(r'고밀도 (\d+)/(\d+)')


def reseat_after(detail):
    """CellState.detail로 본 다시 밀어 맞추는 중인 앞 점 번호 (44 · 66 · 88), 아니면 0."""
    m = _DETAIL_DONE.fullmatch((detail or '').strip())
    n = int(m.group(1)) if m and int(m.group(2)) == len(DENSE_GRID) else 0
    return n if n in RESEAT_AFTER_POINTS else 0


# ---------------------------------------------------------------- 로봇 상태 창
JOINTS = ['J1', 'J2', 'J3', 'J4', 'J5', 'J6']
JOINT_NAMES = ['joint_1', 'joint_2', 'joint_3', 'joint_4', 'joint_5', 'joint_6']
TORQUE_REF = [163.0, 163.0, 96.0, 50.0, 50.0, 50.0]   # 토크 막대 기준: URDF 관절 토크 한계 (계약서)
JOINT_STALE_S = 2.0     # 이 시간(초) 동안 joint_states가 안 오면 "마지막 값"으로 표시

# RG2 손가락 관절각(rad) → 폭(mm). seat_motion/gripper.py의 joint_to_width_mm과 같은 식.
RG2_L1, RG2_L3 = 0.108505, 0.055
RG2_THETA1, RG2_THETA3, RG2_DY = 1.41371, 0.76794, -0.0144
# 12-18: the joint formula reads 11.0 mm fully closed (command 0) and 110.2 mm
# at the 96 mm open command (12-18 12:21 run bag). Map those two to 0 and 96 so the
# shown width is the commanded width.
GRIP_RAW_CLOSED, GRIP_RAW_OPEN, GRIP_CMD_OPEN = 11.0, 110.2, 96.0


def _grip_raw_mm(q):
    return 2000.0 * (RG2_L3 * math.cos(q + RG2_THETA3) + RG2_DY
                     + RG2_L1 * math.cos(RG2_THETA1))


def grip_width_mm(q):
    """/onrobot_joint_states의 손가락 관절각(rad) → 그리퍼 폭(mm, 닫힘 0)."""
    raw = _grip_raw_mm(q)
    return max(0.0, (raw - GRIP_RAW_CLOSED) * GRIP_CMD_OPEN
               / (GRIP_RAW_OPEN - GRIP_RAW_CLOSED))


def grip_joint(width_mm):
    """그리퍼 폭(mm, 닫힘 0) → 손가락 관절각(rad). 데모 백엔드용 역변환."""
    return grip_raw_joint(
        GRIP_RAW_CLOSED + width_mm * (GRIP_RAW_OPEN - GRIP_RAW_CLOSED) / GRIP_CMD_OPEN)


def grip_raw_joint(raw):
    """관절식 폭(mm, 팁 오프셋 포함) → 손가락 관절각(rad). 3D 모델 맞춤용."""
    c = (raw / 2000.0 - RG2_DY - RG2_L1 * math.cos(RG2_THETA1)) / RG2_L3
    return math.acos(max(-1.0, min(1.0, c))) - RG2_THETA3


# ---------------------------------------------------------------- 수동 조작
# 관절 한계 (도): URDF my_macro.m0609 (J3 ±150°, 그 밖 ±360°). 슬라이더 범위
JOINT_LIMITS_DEG = [(-360.0, 360.0), (-360.0, 360.0), (-150.0, 150.0),
                    (-360.0, 360.0), (-360.0, 360.0), (-360.0, 360.0)]
# 홈 관절각 (motion_server_VR19.HOME_JOINTS와 같게). 수동 조작 · 홈 위치로가 /motion/home으로 여기 옴
HOME_JOINTS_DEG = (-0.01, 0.03, 90.04, -0.01, 89.99, 179.96)
HOME_TOL_DEG = 1.0                       # motion_server가 홈으로 보는 오차 (관절마다)
MANUAL_SPEEDS = [('느리게', 10.0), ('보통', 30.0)]     # 관절 속도 °/s (가속도는 그 두 배 °/s²)
MANUAL_BIG_DEG = 30.0       # 이보다 크게 움직이면 한 번 더 묻습니다
MANUAL_STEP_DEG = 1.0       # − / + 버튼 한 번
GRIP_MAX_MM = 110.0         # RG2 최대 폭 (seat_motion/gripper.py MAX_WIDTH_MM)
GRIP_OPEN_MM, GRIP_CLOSE_MM = 96.0, 0.0    # 12-18: 수동 슬라이더 · 열기 최대 96 mm (셀이 쓰는 최대)
