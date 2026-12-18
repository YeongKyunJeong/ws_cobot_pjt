"""
로봇 없이 task_manager · inspection_node(고밀도 121점) · 로봇 드라이버를 흉내 내는 데모 백엔드.

ros_backend.RosBackend와 같은 시그널 · 메서드입니다. dict의 키는 ROS 메시지의 필드 이름과 같고,
좌표는 ROS와 같이 로봇 베이스 mm입니다 (내부 계산은 시트 좌표로 하고 보낼 때 바꿉니다).

    시그널 / 메서드     ROS 인터페이스
    state(dict)        /cell/state            CellState (speed_pct는 화면에서 쓰지 않아 보내지 않음)
    point(dict)        /inspection/point      MeasurePoint. inspect_server의 execute_dense처럼 121점을
                                              CHECK9 (point_idx -1, zone = 가까운 27점 번호)로,
                                              판정 뒤 27점을 PRESS27로 (가까운 점 값, 힘 · 깊이 0)
    judged(dict)       /inspection/judged     InspectionResult. 측정이 끝나는 순간 1회,
                                              step_times 모두 -1. note는 dense.grade와 같은 글
                                              ("작은 기공 (x, y) 점 [..] 곡선 21.9%, 최대 곡선 ..."),
                                              실패면 MANUAL
    result(dict)       /inspection/result     InspectionResult. 11단계 끝(배출 후) 1회. 최종 기록
    alarm(dict|None)   /cell/alarm            Alarm (None = 리셋으로 지움)
    joints(dict)       /dsr01/joint_states    JointState (position rad, velocity, effort N·m).
                                              4 · 7~9단계는 실제 셀 자리를 역기구학으로 따라감
                                              (sim_arm: 점 위에서 누르기 · 44 · 66 · 88번 점 뒤
                                              시트 다시 밀어 맞추기 · 펜꽂이 · 마킹 획)
    gripper(dict)      /onrobot_joint_states  JointState (손가락 관절 rad, 움직이는 동안 effort ≠ 0)
    motion(dict)       (두산 서비스 흉내)      손끝 속도 mm/s (10 Hz)
    probe(dict)        /rt_topic/seat_probe   4단계에서 점마다 내려가 누르고 올라오는 RT 프레임
                                              [시각, Z, Fz]을 0.01초(데모 시간)마다 만들어
                                              실제 셀과 같은 live.LiveFeed로 셉니다
    sheet_cleared(id)  리셋으로 지금 시트의 측정값을 버림 (HMI 쪽 처리)

    start() · pause() · resume() · reset() · emergency_stop()   /cell/<이름>   std_srvs/Trigger
    move_joints() · stop_motion() · gripper_move()              수동 조작 (두산 move_joint ·
                                                                move_stop, /onrobot/sendCommand).
                                                                작동 중이 아닐 때 그 목표로 움직임

서비스 메서드는 모두 (success, message)를 돌려줍니다. 판정은 dense.judge처럼 점마다 곡선 %(+ = 무름)의
짝 규칙으로 하되, 곡선 %는 심어 둔 기공에서 바로 만들고 RT 프레임의 힘 곡선도 그 %만큼 덜 오르게 만듭니다
(HMI 점 상세 그래프가 RT 곡선으로 세는 %와 거의 같음).
"""
from functools import partial
import math
import random
import time

from PyQt5.QtCore import pyqtSignal, QObject, QTimer

from . import sim_arm
from .constants import (
    CHECK9, DENSE_GRID, ERR, ERROR, ESTOP, FAIL, grip_joint, GRIP_MAX_MM, HOME_JOINTS_DEG,
    HOME_TOL_DEG, INFO, is_edge, JOINT_LIMITS_DEG, JOINT_NAMES, MANUAL, MARK_TRI, MARK_X, PASS,
    PAUSED, PRESS27, READY, RESEAT_AFTER_POINTS, REWORK, RUNNING, STEP_NAMES, to_robot,
    TORQUE_REF, WARN,
)
from .live import LiveFeed

NAN = float('nan')
HOME = [0.0, 0.0, 90.0, 0.0, 90.0, 0.0]
# 단계별 목표 자세 (도, 데모용 값). sim_arm이 있으면 4단계는 누르는 점 위에서 누르기,
# 7~9단계는 마킹 경로를 따라갑니다 (아래 POSE는 그 대신값).
POSE = {1: [-60, 20, 70, 0, 90, 0], 2: [0, 30, 60, 0, 90, 0], 3: [10, 25, 80, 0, 80, 0],
        4: [15, 35, 75, 0, 70, 0], 6: HOME, 7: [60, 15, 95, 0, 70, 30],
        10: [-30, 25, 75, 0, 80, -20]}
POSE[5] = POSE[4]
POSE[8] = POSE[9] = POSE[7]
POSE[11] = POSE[10]
PRESS_TOP, PRESS_DOWN = 12.0, 30.0     # 4단계: 접촉 높이 위 12 mm에서 30 mm (접촉 뒤 18 mm) 내려감
PRESS_PHASE = (0.15, 0.5, 0.6, 0.85)   # 한 점의 몇 할까지: 옆으로 옮김 · 내려감 · 바닥 · 올라옴
# RG2 명령 폭 (mm, 데모용). 측정(4~6)은 실제처럼 다 닫고 누름 (seat_scan.yaml gripper_scan_width_mm 0).
# 펜을 쥐면 sim_arm.PEN_GRIP
GRIP = {1: 45.0, 2: 85.0, 3: 85.0, 4: 0.0, 5: 0.0, 6: 0.0,
        7: sim_arm.PEN_GRIP, 8: sim_arm.PEN_GRIP, 9: 85.0, 10: 60.0, 11: 85.0}
GRIP_SPEED = 80.0             # mm/s (데모 그리퍼 움직임)
MEASURE_STEPS = (4, 5)
PHASES = ((1, 3), (4, 6), (7, 9), (10, 11))   # Action 단위: load · inspect · mark · unload
HOMING_S = 1.5                # 리셋 뒤 홈까지 가는 시간 (데모)
MARK_SIZE = 30.0              # dense.py의 MARK_SIZE_MM
FAIL_AT = 40                  # 수작업 시나리오: 41번 점에서 접촉 없음
RT_DT = 0.01                  # RT 프레임 간격 (데모 시간 초, 실제 드라이버 100 Hz)
SURFACE_Z = 60.0              # 시트 윗면 접촉 높이 (로봇 base Z mm, 데모 값)
HOVER_MM, TOUCH_MM = 12.0, 3.5   # dense.CLEAR, 1.5 N 접촉보다 위에서 스폰지에 닿는 높이
FZ_OFFSET = 2.0               # 쉬고 있을 때 두산 Fz가 어긋난 값 (N, 영점으로 지움)
PAIR_PCT, PAIR_MIN_PCT = 18.0, 10.0   # dense.py: 붙은 두 점의 곡선 % 평균 · 짝의 약한 쪽
PCT_NOISE = 3.0               # 기공 없는 곳의 곡선 % 흩어짐 (데모 값)
# 시나리오별 심어 둔 기공: (시트 x, y, 반지름 mm, 가운데 곡선 %). 작은 기공 1곳 = 재작업, 큰 기공 = 불합격
VOIDS = {'normal': [], 'manual': [],
         'void': [(114.0, 174.0, 28.0, 38.0)],                # 두 점 사이 (둘 다 약 22 %) → 작은 기공
         'wide': [(174.0, 126.0, 50.0, 40.0)]}                # 가운데 40 % + 둘레 8점 → 큰 기공
RESEAT_TIME = 0.4             # 다시 밀어 맞추기를 실제 빠르기의 이 배 시간에 (누르기 0.6초 / 실제 약 1.5초)
RESEAT_S = 5.0                # sim_arm 경로를 못 만들 때 다시 밀어 맞추기 시간 (데모 초)


def press27_xy():
    """판정 뒤 보내는 27점 자리 (시트 mm): inspect_server의 measurement_points와 같은 팀 27점 표."""
    out = []
    for row in range(6):
        xs = [30.0, 90.0, 150.0, 210.0, 270.0] if row % 2 == 0 else [60.0, 120.0, 180.0, 240.0]
        out += [(x, 30.0 + row * 48.0) for x in xs]
    return out


def judge(pct):
    """
    dense.judge의 곡선 짝 규칙과 등급 (pct = {(행, 열): 곡선 %}, + = 무름) → (등급, 기공 목록, 가장 무른 짝).

    붙은 두 점(대각선 포함)의 평균이 PAIR_PCT 이상이고 약한 쪽도 PAIR_MIN_PCT 이상이면 기공 짝. 닿은 짝은 한
    기공으로 묶고, 5점 이상 또는 4줄 · 열 이상이면 큰 기공 (dense.LARGE_*). 큰 기공이 있으면 불합격,
    작은 기공만 = 재작업. 가장 무른 짝 = 판정 글의 '최대 곡선' (둘 다 PAIR_MIN_PCT 이상인 짝 중, 없으면 모든 짝 중).
    """
    pairs = []
    for (r, c), v in pct.items():
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            w = pct.get((r + dr, c + dc))
            if w is not None:
                a, lo = (v + w) / 2.0, min(v, w)
                pairs.append({'keys': ((r, c), (r + dr, c + dc)), 'a': a, 'min': lo,
                              'hit': a >= PAIR_PCT and lo >= PAIR_MIN_PCT})
    hit = [p for p in pairs if p['hit']]
    seen, voids = set(), []
    for p in sorted(hit, key=lambda p: -p['a']):
        if p['keys'][0] in seen:
            continue
        group, todo = set(), set(p['keys'])
        while todo:
            c = todo.pop()
            if c in group:
                continue
            group.add(c)
            for h in hit:
                if c in h['keys']:
                    todo |= set(h['keys']) - group
        seen |= group
        mine = [h['a'] for h in hit if set(h['keys']) <= group]
        span = max(max(c[0] for c in group) - min(c[0] for c in group),
                   max(c[1] for c in group) - min(c[1] for c in group)) + 1
        voids.append({'cells': sorted(group), 'large': len(group) >= 5 or span >= 4, 'span': span,
                      'curve': round(max(mine), 1)})
    top = max((p for p in pairs if p['min'] >= PAIR_MIN_PCT), key=lambda p: p['a'], default=None) \
        or max(pairs, key=lambda p: p['a'], default=None)
    if any(v['large'] for v in voids):
        return FAIL, voids, top
    return (REWORK if voids else PASS), voids, top


class SimBackend(QObject):
    """task_manager · inspection_node · 로봇 드라이버를 흉내 내는 데모 백엔드."""

    state = pyqtSignal(dict)
    point = pyqtSignal(dict)
    judged = pyqtSignal(dict)
    result = pyqtSignal(dict)
    alarm = pyqtSignal(object)
    joints = pyqtSignal(dict)
    gripper = pyqtSignal(dict)
    sheet_cleared = pyqtSignal(int)
    motion = pyqtSignal(dict)       # 실제 셀: get_current_velx
    probe = pyqtSignal(dict)        # 실제 셀: /rt_topic/seat_probe를 live.LiveFeed로 센 값

    TICK = 0.1
    PACE = 1.0          # 데모 진행 빠르기 배율 (시험용)
    SLOTS = 2           # task_manager의 slot_count (투입대 2칸)
    PRESS_S = 0.6       # 점 하나 누르는 시간 (데모 초, 실제는 약 1.5초). 실시간 값이 보이게
    CASES = ['normal', 'void', 'wide', 'manual']
    WEIGHTS = [5, 4, 1, 1]

    def __init__(self):
        super().__init__()
        self.st, self.step, self.item, self.slot = READY, 0, 0, 0
        self.counts = [0, 0, 0, 0]
        self.detail = '작업 시작을 누르면 검사를 시작합니다'
        self.step_start = time.time()
        self.plan, self.idx, self.t, self.fired = [], 0, 0.0, 0
        self.sheet, self.resume_from = None, None
        self.homing = 0.0                    # > 0: 리셋 뒤 홈으로 가는 중 (남은 초)
        self.acc = {}                        # 단계 → 지금 시트에서 작동한 시간 (InspectionResult.step_times)
        self.cur_xy = self.prev_xy = (150.0, 150.0)
        self.q, self.grip_mm = list(HOME), 85.0
        self.arm, self.track, self.track_from = None, None, {}   # 역기구학 · 마킹/배출 경로
        try:
            self.arm = sim_arm.Arm()
        except (OSError, ValueError) as e:      # 모델 파일이 없으면 옛 데모 자세
            print(f'sim_arm 없이 데모 자세로: {e}')
            self.arm = None
        self.manual_q, self.manual_vel, self.manual_grip = None, 10.0, None   # 수동 조작 목표
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(int(self.TICK * 1000))
        self.link_up = True                  # 데모: Ctrl+D로 통신 끊김 흉내
        self.live = LiveFeed(lambda d: self._send(self.probe, d))   # 메인 화면이 4단계에서 켬
        self.beat = QTimer(self)             # /cell/state 주기 발행
        self.beat.timeout.connect(self._emit)
        self.beat.start(200)                 # task_manager처럼 5 Hz

    # ================================================================ 서비스
    def start(self):
        if self.st != READY:
            return False, '대기 상태에서만 시작할 수 있습니다'
        if self.sheet is None:
            self._new_sheet()
        else:
            self.plan = [e for e in self._full_plan() if e['step'] >= (self.resume_from or 1)]
            self.resume_from = None
        self.manual_q = self.manual_grip = None      # task_manager처럼 홈부터 (수동 자세는 버림)
        self.st = RUNNING
        self._enter(0)
        return True, '작업을 시작했습니다'

    def pause(self):
        if self.st != RUNNING:
            return False, '작동 중에만 일시정지할 수 있습니다'
        self.st = PAUSED
        self.detail = '일시정지: 동작을 멈추고 손을 위로 뺐습니다'
        self._emit()
        return True, '일시정지했습니다'

    def resume(self):
        if self.st != PAUSED:
            return False, '일시정지 상태에서만 재개할 수 있습니다'
        if self.homing:
            return False, '리셋으로 홈에 가는 중입니다. 끝나면 작업 시작을 누르세요'
        self.manual_q = self.manual_grip = None
        self.st = RUNNING
        # task_manager는 멈춘 Action을 같은 시트로 다시 보냅니다. 측정(inspect)은 홈을 거쳐
        # 1번 점부터 다시 잽니다 (데모는 홈 이동을 생략하고 4단계 처음으로)
        first = next(a for a, b in PHASES if a <= self.step <= b)
        self._enter(next(i for i, e in enumerate(self.plan) if e['step'] >= first))
        return True, '재개했습니다 (멈춘 단계부터)'

    def reset(self):
        if self.st not in (PAUSED, ERROR, ESTOP):
            return False, '일시정지 · 오류 · 비상정지에서만 리셋할 수 있습니다'
        if self.homing:
            return False, '이미 홈으로 가는 중'
        self._send(self.alarm, None)
        if self.sheet is not None and self.step:
            # 사람이 시트를 투입대 그 칸에 돌려놓았으므로 같은 시트를 1단계부터 다시 검사
            self._send(self.sheet_cleared, self.item)
            self.resume_from = 1
            self.acc = {}
        # task_manager처럼 상태는 그대로 두고 단계 0으로 홈에 간 뒤 READY
        self.manual_q = self.manual_grip = None
        self.step, self.homing = 0, HOMING_S
        self.step_start = time.time()
        self.detail = '리셋: 홈으로 가는 중'
        self._emit()
        return True, '홈 이동 후 READY'

    def set_run_slots(self, slots):
        """데모: 고른 칸 중 가장 작은 칸부터 가장 큰 칸까지 (2칸이라 건너뛰기는 1번 빼기뿐)."""
        if self.sheet is None:
            self.slot = min(slots) - 1
            self.SLOTS = max(slots)
        return True, '투입대 ' + ', '.join(f'{k}번' for k in slots) + ' 칸으로 작업'

    def emergency_stop(self):
        self.homing = 0.0                    # 홈 이동 중이었으면 그 자리에서 멈춤 (ESTOP 유지)
        if self.st != ESTOP:
            self.st = ESTOP
            self.detail = '비상정지: 로봇이 즉시 멈췄습니다'
            self._alarm(ERR, 'EX-13', '비상정지. 안전을 확인한 뒤 리셋하세요.')
            self._emit()
        return True, '비상정지했습니다'

    # ================================================================ 수동 조작
    def manual_support(self):
        return {'joints': True, 'gripper': True, 'note': ''}

    def _manual_ok(self):
        return self.st != RUNNING and not self.homing

    def move_joints(self, deg, vel, acc):
        """두산 move_joint (절대 °, 비동기) 흉내: 작동 중이 아닐 때 그 자세로 vel °/s로 갑니다."""
        if not self._manual_ok():
            return False, '관절 이동: 작동 중에는 움직일 수 없습니다'
        self.manual_q = [min(hi, max(lo, float(v))) for v, (lo, hi) in zip(deg, JOINT_LIMITS_DEG)]
        self.manual_vel = max(1.0, float(vel))
        return True, '관절 이동을 보냈습니다'

    def go_home(self):
        """/motion/home 흉내: 홈 관절각으로 갑니다."""
        if not self._manual_ok():
            return False, '홈 위치로: 작동 중에는 움직일 수 없습니다'
        self.manual_q = list(HOME_JOINTS_DEG)
        self.manual_vel = 30.0
        return True, '홈으로 가요'

    def home_status(self):
        busy = self.manual_q is not None and any(
            abs(a - b) > HOME_TOL_DEG for a, b in zip(self.q, HOME_JOINTS_DEG))
        return busy, '홈으로 가는 중' if busy else ''

    def stop_motion(self):
        if self.manual_q is not None:
            self.manual_q = list(self.q)             # 그 자리에서 멈춤
        return True, '멈췄습니다'

    def gripper_move(self, width_mm):
        if not self._manual_ok():
            return False, '그리퍼: 작동 중에는 움직일 수 없습니다'
        self.manual_grip = min(GRIP_MAX_MM, max(0.0, float(width_mm)))
        return True, f'그리퍼 {self.manual_grip:.0f} mm로 움직입니다'

    # ================================================================ 데모 단축키
    def toggle_link(self):
        """Ctrl+D: 통신 끊김 / 복구."""
        self.link_up = not self.link_up
        self._emit()

    def inject_error(self):
        """Ctrl+E: 힘 상한 초과 오류."""
        if self.st == RUNNING:
            self.st = ERROR
            self.detail = '오류로 멈췄습니다'
            self._alarm(ERR, 'EX-06', '힘 상한 초과. 시트 상태를 확인한 뒤 리셋하세요.')
            self._emit()

    # ================================================================ 발행
    def snapshot(self):
        return {'stamp': time.time() - random.uniform(0.004, 0.025), 'step': self.step,
                'step_name': STEP_NAMES[self.step], 'state': self.st, 'item_id': self.item,
                'slot': self.slot, 'step_start': self.step_start, 'detail': self.detail,
                'count_pass': self.counts[PASS], 'count_rework': self.counts[REWORK],
                'count_fail': self.counts[FAIL], 'count_manual': self.counts[MANUAL]}

    def _send(self, signal, *args):
        if self.link_up:
            signal.emit(*args)

    def _emit(self):
        self._send(self.state, self.snapshot())

    def _alarm(self, level, code, message):
        self._send(self.alarm, {'level': level, 'code': code, 'message': message,
                                'item_id': self.item, 'stamp': time.time()})

    # ================================================================ 시트 진행
    def _new_sheet(self):
        self.item += 1
        self.slot += 1
        case = random.choices(self.CASES, weights=self.WEIGHTS)[0]
        pct, force, thick, depth = {}, {}, {}, {}
        tilt = random.uniform(-0.004, 0.004)
        for r, c, x, y in DENSE_GRID:
            v = random.gauss(0.0, PCT_NOISE)
            for vx, vy, radius, peak in VOIDS[case]:
                d = math.hypot(vx - x, vy - y)
                if d < radius:
                    v += peak * (1.0 - d / radius)
            pct[(r, c)] = v
            # 테두리는 원래 무름 (판정이 묶음을 나누는 이유). 1.5 N 접촉 뒤 힘이 오르는 기울기가 곡선 %만큼 낮음
            base = 21.0 * (0.9 if is_edge((r, c)) else 1.0)
            force[(r, c)] = 1.5 + (base - 1.5) * (1.0 - v / 100.0)
            thick[(r, c)] = tilt * (x - 30.0) + random.gauss(0.0, 0.25)   # 첫 점 대비 (mm)
            depth[(r, c)] = 18.0 + random.uniform(0.1, 0.5)       # 접촉 뒤 18 mm + 넘친 만큼
        first = thick[DENSE_GRID[0][:2]]
        self.sheet = {'case': case, 'pct': pct, 'force': force, 'depth': depth,
                      'thick': {c: v - first for c, v in thick.items()}}
        self.acc = {}
        self.plan = self._full_plan()

    def _full_plan(self):
        """
        execute_dense 흉내: 4단계에 121점, 6단계(홈)에 판정과 27점, 기공이면 7~9단계 기호.

        4단계는 시간표(scan)대로: 점마다 PRESS_S 동안 누르고(시작에 '고밀도 n/121 누르는 중', 끝에 그 점의
        /inspection/point와 '고밀도 n/121'), 44 · 66 · 88번 점 뒤에는 시트를 다시 밀어 맞춥니다 (detail 그대로).
        """
        case = self.sheet['case']
        plan = [{'step': 1, 'dur': 1.5, 'ev': []}, {'step': 2, 'dur': 0.8, 'ev': []},
                {'step': 3, 'dur': 1.5, 'ev': []}]
        manual = case == 'manual'
        scan, end = self._scan_slots(FAIL_AT + 1 if manual else len(DENSE_GRID))
        total = len(DENSE_GRID)
        ev = [(0.05, partial(self._set_detail, '고밀도 측정 시작'))]
        for t0, t1, kind, k in scan:
            if kind == 'press':
                ok = not (manual and k == FAIL_AT)
                ev += [(t0, partial(self._set_detail, f'고밀도 {k + 1}/{total} 누르는 중')),
                       (t1, partial(self._dense_point, k, ok))]
        if manual:
            ev.append((end + 0.3, self._publish_judged))
            plan.append({'step': 4, 'dur': end + 1.0, 'ev': ev, 'scan': scan})
            return plan + [{'step': 10, 'dur': 1.5, 'ev': []}, {'step': 11, 'dur': 1.0, 'ev': []}]
        plan.append({'step': 4, 'dur': end + 0.2, 'ev': ev, 'scan': scan})
        plan.append({'step': 6, 'dur': 1.8, 'ev': [(1.2, self._publish_judged),
                                                   (1.3, self._press27_maps)]})
        if judge(self.sheet['pct'])[0] != PASS:
            plan += [{'step': 7, 'dur': 1.0, 'ev': []}, {'step': 8, 'dur': 1.5, 'ev': []},
                     {'step': 9, 'dur': 0.8, 'ev': []}]
        return plan + [{'step': 10, 'dur': 1.5, 'ev': []}, {'step': 11, 'dur': 1.0, 'ev': []}]

    def _scan_slots(self, n):
        """
        4단계 시간표 ([(시작, 끝, 'press' | 'reseat', k)], 끝 시각).

        점 k(0부터)를 PRESS_S 동안 누르고, RESEAT_AFTER_POINTS 점 뒤에는 다시 밀어 맞춤
        (그 길이 = sim_arm 경로 × RESEAT_TIME).
        """
        slots, t = [], 0.2
        for k in range(n):
            slots.append((t, t + self.PRESS_S, 'press', k))
            t += self.PRESS_S
            if k + 1 in RESEAT_AFTER_POINTS and k + 1 < len(DENSE_GRID):
                tr = self._reseat_track(k)
                dur = tr.end[0] * RESEAT_TIME if tr else RESEAT_S
                slots.append((t, t + dur, 'reseat', k))
                t += dur
        return slots, t

    _reseats = {}                   # 앞 점 k → sim_arm.Track (자리가 늘 같아 한 번만 만듦)

    def _hover(self, k):
        """점 k 위 이동 높이의 TCP (로봇 mm)."""
        return (*to_robot(*DENSE_GRID[k][2:]), sim_arm.PRESS_CONTACT_Z + PRESS_TOP)

    def _reseat_track(self, k):
        """k번째 점을 누르고 올라온 자리에서 시작하는 다시 밀어 맞추기 경로. 못 만들면 None."""
        if self.arm is None:
            return None
        if k not in SimBackend._reseats:
            home = self.arm.tcp(HOME)                   # 누를 때 TCP 자세 = 홈 자세 그대로
            q = self.arm.ik(self._at(home, self._hover(k)), HOME)
            try:
                tr = (sim_arm.reseat_track(self.arm, q, 0.0, self._hover(k)[2], home[:3, :3])
                      if q else None)
            except ValueError as e:
                print(f'다시 밀어 맞추기 경로를 못 만듦 ({e})')
                tr = None
            SimBackend._reseats[k] = tr
        return SimBackend._reseats[k]

    def _scan_at(self, t):
        """
        4단계 시간 t에 하는 일: ('press', k, u = 0~1) · ('reseat', k, 경로 시간 s) · None (시작 전 · 끝난 뒤).

        시간표는 지금 계획의 4단계 것 (없으면 121점을 쉬지 않고 누름).
        """
        entry = self.plan[self.idx] if self.plan and self.idx < len(self.plan) else {}
        scan = entry.get('scan')
        if scan is None:
            k = math.floor((t - 0.2) / self.PRESS_S)
            if not 0 <= k < len(DENSE_GRID):
                return None
            return 'press', k, (t - 0.2) / self.PRESS_S - k
        for t0, t1, kind, k in scan:
            if t0 <= t < t1:
                if kind == 'press':
                    return kind, k, (t - t0) / (t1 - t0)
                return kind, k, (t - t0) / RESEAT_TIME
        return None

    @staticmethod
    def _at(rot, xyz):
        m = rot.copy()
        m[:3, 3] = [v / 1000.0 for v in xyz]
        return m

    def _make_track(self, i):
        """
        마킹 경로 (7단계에 들어설 때): 지금 자세에서 만들고 7 · 8 · 9단계 길이를 맞춤.

        track_from = 단계 → 경로 위 시작 시간. 못 만들면 옛 데모 자세 (POSE)로.
        """
        step = self.plan[i]['step']
        if step != 7:                           # 8 · 9단계: 7단계에서 만든 경로를 이어 감
            if step not in self.track_from:
                self.track = None
            return
        self.track, self.track_from = None, {}
        if self.arm is None:
            return
        try:
            marks = [tuple(m) for m in self.sheet['res']['marks']]
            tr = sim_arm.mark_track(self.arm, self.q, self.grip_mm, marks, HOME)
        except (ValueError, KeyError) as e:
            print(f'데모 경로를 못 만듦 ({e}): 데모 자세로')
            return
        start = 0.0
        for entry in self.plan[i:]:
            if entry['step'] in tr.cuts:
                self.track_from[entry['step']] = start
                entry['dur'] = max(entry['dur'], tr.cuts[entry['step']] - start)
                start = tr.cuts[entry['step']]
        self.track = tr

    def _enter(self, i):
        self.idx, self.t, self.fired = i, 0.0, 0
        self.step = self.plan[i]['step']
        self._make_track(i)
        self.step_start = time.time()
        self.detail = STEP_NAMES[self.step]
        self._emit()

    def _rate(self):
        """데모 진행 배율 (속도는 화면에서 다루지 않으므로 PACE 그대로)."""
        return self.PACE

    def _tick(self):
        self._robot_step()
        if self.homing:
            self.homing = max(0.0, self.homing - self.TICK)
            if not self.homing:
                self.st = READY
                self.detail = '리셋 끝: 홈 도착, 그 시트를 1단계부터 다시 검사'
                self._alarm(INFO, '', self.detail)
                self._emit()
            return
        if self.st != RUNNING or not self.plan:
            return
        if self.step == 4:
            self._probe_frames(self.t, self.t + self.TICK * self._rate())
        self.t += self.TICK * self._rate()
        self.acc[self.step] = self.acc.get(self.step, 0.0) + self.TICK    # 작동한 시간
        entry = self.plan[self.idx]
        while self.fired < len(entry['ev']) and entry['ev'][self.fired][0] <= self.t:
            entry['ev'][self.fired][1]()
            self.fired += 1
            if self.st != RUNNING:
                return
        if self.t >= entry['dur'] and self.fired == len(entry['ev']):
            if self.idx + 1 < len(self.plan):
                self._enter(self.idx + 1)
            else:
                self._finish_sheet()

    def _finish_sheet(self):
        """11단계가 끝남 = 배출 후. 최종 InspectionResult를 1회 발행하고 수량을 올립니다."""
        times = [round(self.acc[k], 2) if self.acc.get(k, 0) > 0 else -1.0 for k in range(1, 12)]
        final = dict(self.sheet['res'], step_times=times,
                     cycle_time_s=round(sum(t for t in times if t > 0), 2),
                     marks_drawn=[1] * len(self.sheet['res']['marks']))   # 모두 OK
        self._send(self.result, final)
        self.counts[self.sheet['grade']] += 1
        if self.slot >= self.SLOTS:
            self.sheet, self.slot, self.st, self.step = None, 0, READY, 0
            self.detail = '투입대가 비었습니다'
            self._alarm(WARN, 'EX-01', '투입대 칸이 모두 비었습니다. 시트를 채우고 작업 시작을 누르세요.')
            self._emit()
        else:
            self._new_sheet()
            self._enter(0)

    # ================================================================ 측정 · 판정
    def _point_msg(self, kind, idx, x, y, contact, depth, force, pct=NAN, zone=0, ok=True):
        rx, ry = to_robot(x, y)
        return {'item_id': self.item, 'kind': kind, 'point_idx': idx, 'x_mm': rx, 'y_mm': ry,
                'contact_z_mm': contact if ok else NAN, 'depth_mm': depth if ok else NAN,
                'force_n': force, 'ok': ok, 'stiffness_pct': pct, 'zone': zone}

    @staticmethod
    def _zone(x, y):
        """가까운 27점 번호 (1~27). inspect_server가 CHECK9 zone에 넣는 값."""
        pts = press27_xy()
        return min(range(len(pts)), key=lambda i: math.hypot(pts[i][0] - x, pts[i][1] - y)) + 1

    def _set_detail(self, text):
        self.detail = text
        self._emit()

    def _probe_frames(self, t0, t1):
        """4단계: 점마다 내려가 누르고 올라오는 RT 프레임 [시각, Z, Fz]을 RT_DT마다 넣습니다 (밀어 맞출 때는 뺌)."""
        n = max(1, round((t1 - t0) / RT_DT))
        for i in range(1, n + 1):
            t = t0 + (t1 - t0) * i / n
            now = self._scan_at(t)
            if now is None or now[0] != 'press':
                continue
            _, k, u = now
            z, f = self._press_at(k, u, ok=k < FAIL_AT or self.sheet['case'] != 'manual')
            # 한 번에 몰아 넣으므로 마지막 프레임에서만 화면에 넘김 (그 밖은 now = -inf)
            self.live.frame(t, z, FZ_OFFSET + f + random.gauss(0.0, 0.08),
                            now=None if i == n else -math.inf)

    def _press_at(self, k, u, ok=True):
        """k번째 점을 누르는 동안(u = 0~1)의 Z와 힘: 옮김 · 멈춤 → 내려감 → 바닥 → 올라감."""
        cell = DENSE_GRID[k][:2]
        s = self.sheet
        cz = SURFACE_Z + s['thick'][cell]
        depth, peak = s['depth'][cell], (s['force'][cell] if ok else 0.0)
        hover, bottom = cz + HOVER_MM, cz - depth
        if u < 0.3:
            z = hover
        elif u < 0.8:
            z = hover + (bottom - hover) * (u - 0.3) / 0.5
        elif u < 0.86:
            z = bottom
        else:
            z = bottom + (hover - bottom) * (u - 0.86) / 0.14
        z += random.uniform(-0.002, 0.002)
        if not ok or z >= cz + TOUCH_MM:
            return z, 0.0
        if z >= cz:                                   # 스폰지에 닿아 1.5 N까지
            return z, 1.5 * (cz + TOUCH_MM - z) / TOUCH_MM
        return z, 1.5 + (peak - 1.5) * min(1.0, (cz - z) / depth) ** 1.3

    def _dense_point(self, k, ok=True):
        """고밀도 k번째 점 (0부터). 접촉 뒤 18 mm를 눌러 그때의 최대 힘을 보냅니다."""
        r, c, x, y = DENSE_GRID[k]
        self.prev_xy, self.cur_xy = self.cur_xy, (x, y)
        zone = self._zone(x, y)
        # 실제 셀(ros_backend)처럼 /inspection/point를 받으면 다음 점을 세고, 끝난 점의 깊이-힘 곡선을 붙임
        trace = self.live.new_point()
        if not ok:
            self._send(self.point, dict(self._point_msg(CHECK9, -1, x, y, NAN, NAN, 0.4, zone=zone,
                                                        ok=False), trace=trace))
            self._alarm(WARN, 'EX-05', f'고밀도 {k + 1}번 점 접촉 없음 (no contact within 25 mm). '
                        '이 시트는 수작업 대기로 뺍니다.')
            self.detail = f'고밀도 {k + 1}번 점 접촉 없음 → 수작업 대기'
        else:
            s = self.sheet
            msg = self._point_msg(CHECK9, -1, x, y, round(s['thick'][(r, c)], 2),
                                  round(s['depth'][(r, c)], 2), round(s['force'][(r, c)], 2),
                                  zone=zone)
            self._send(self.point, dict(msg, trace=trace))
            self.detail = f'고밀도 {k + 1}/{len(DENSE_GRID)}'
        self._emit()

    def _nearest(self, x, y):
        return min(DENSE_GRID, key=lambda g: math.hypot(g[2] - x, g[3] - y))[:2]

    def _press27_maps(self):
        """판정 뒤 27점을 PRESS27로 (가장 가까운 고밀도 점의 두께 · 강성, 힘 · 깊이 0). 화면은 안 씀."""
        res = self.sheet['res']
        for i, (x, y) in enumerate(press27_xy()):
            self._send(self.point, self._point_msg(PRESS27, i + 1, x, y, res['thickness_map'][i],
                                                   0.0, 0.0, pct=res['stiffness_map'][i]))

    def _publish_judged(self):
        """측정(Inspect)이 끝나는 순간 판정을 1회 발행합니다. 최종본은 11단계가 끝나면 나갑니다."""
        s = self.sheet
        res = {'item_id': self.item, 'grade': PASS, 'defect_type': 0, 'defect_x_mm': NAN,
               'defect_y_mm': NAN, 'defect_d_mm': NAN, 'defect_depth_mm': NAN, 'defect_side': 2,
               'thickness_map': [NAN] * 27, 'stiffness_map': [NAN] * 27, 'marks': [], 'note': ''}
        if s['case'] == 'manual':
            res.update(grade=MANUAL, note='no contact within 25 mm')
            self.detail = '측정을 끝내지 못함 → 수작업 대기 (3번 칸)'
        else:
            for i, (x, y) in enumerate(press27_xy()):
                cell = self._nearest(x, y)
                res['thickness_map'][i] = s['thick'][cell]
                res['stiffness_map'][i] = round(-s['pct'][cell], 1)
            grade, voids, top = judge(s['pct'])
            symbol = MARK_X if grade == FAIL else MARK_TRI
            reasons, marks = [], []
            order = {g[:2]: k + 1 for k, g in enumerate(DENSE_GRID)}
            pos = {(r, c): (x, y) for r, c, x, y in DENSE_GRID}
            for v in voids:                         # dense.grade: 무른 만큼 무게를 둔 가운데에 기호
                w = [max(s['pct'][c], 0.1) for c in v['cells']]
                sx = sum(pos[c][0] * a for c, a in zip(v['cells'], w)) / sum(w)
                sy = sum(pos[c][1] * a for c, a in zip(v['cells'], w)) / sum(w)
                x, y = to_robot(sx, sy)
                marks.append((symbol, x, y, MARK_SIZE))
                reasons.append(f"{'큰' if v['large'] else '작은'} 기공 ({x:.0f}, {y:.0f}) "
                               f"점 {sorted(order[c] for c in v['cells'])} 곡선 {v['curve']}% "
                               f"걸친 줄 {v['span']}")
            large = sum(v['large'] for v in voids)
            if large:
                reasons.insert(0, f'불합격: 큰 기공 {large}곳 (3줄/열 이상에 걸침)')
            elif voids:
                reasons.insert(0, f'재작업: 작은 기공 {len(voids)}곳 (모두 2×2점 안)')
            if voids:
                main = max(voids, key=lambda v: (v['large'], len(v['cells']), v['curve']))
                cx, cy = marks[voids.index(main)][1:3]
                res.update(grade=grade, defect_type=1, defect_x_mm=cx, defect_y_mm=cy, marks=marks)
                self.detail = f"기공 {len(voids)}곳 → {'불합격' if grade == FAIL else '재작업'}"
            else:
                reasons.append('기공 없음 (고밀도 121점)')
                self.detail = '기공 없음 → 합격'
            if top is not None:
                reasons.append(f"최대 곡선 {top['a']:.1f}%/{PAIR_PCT:g} 점 "
                               f"{sorted(order[c] for c in top['keys'])} "
                               f"(약한 점 {top['min']:.1f}%/{PAIR_MIN_PCT:g})")
            res['note'] = ', '.join(reasons)
        res['marks_drawn'] = [0] * len(res['marks'])          # PENDING
        s['grade'], s['res'] = res['grade'], res
        self._send(self.judged, dict(res, step_times=[-1.0] * 11, cycle_time_s=0.0))
        self._emit()

    # ================================================================ 로봇 · 그리퍼 (가짜 값)
    def _press_q(self):
        """
        4단계: 지금 점 위에서 누르는 자세 (역기구학, 눌림은 RT 흉내와 같은 구간), 밀어 맞출 때는 그 경로.

        시작 전에는 1번 점 위, 끝난 뒤에는 마지막 점 위. 못 풀면 None.
        """
        if self.arm is None:
            return None
        now = self._scan_at(self.t)
        if now is None:
            k = 0 if self.t < 0.2 else len(DENSE_GRID) - 1
            now = ('press', k, 0.0 if k == 0 else 1.0)
        kind, k, frac = now
        if kind == 'reseat':
            tr = self._reseat_track(k)
            return tr.at(frac)[0] if tr else None
        # 떠서 옆으로 옮김 → 내려감 → 바닥 → 다 올라옴 → 떠 있음 (눌린 채로 옆으로 안 감).
        # 앞 점 뒤에 밀어 맞췄으면 그 끝자리에서 옴
        b = to_robot(*DENSE_GRID[k][2:])
        if k == 0:
            a = b
        elif k in RESEAT_AFTER_POINTS and self._reseat_track(k - 1):
            a = tuple(self.arm.tcp(self._reseat_track(k - 1).end[1])[:2, 3] * 1000.0)
        else:
            a = to_robot(*DENSE_GRID[k - 1][2:])
        u = min(1.0, frac / PRESS_PHASE[0])
        u = u * u * (3 - 2 * u)
        x, y = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        down, hold, up = PRESS_PHASE[1:]
        if frac < PRESS_PHASE[0]:
            g = 0.0
        elif frac < down:
            g = (frac - PRESS_PHASE[0]) / (down - PRESS_PHASE[0])
        elif frac < hold:
            g = 1.0
        else:
            g = max(0.0, 1.0 - (frac - hold) / (up - hold))
        z = sim_arm.PRESS_CONTACT_Z + PRESS_TOP - PRESS_DOWN * g
        return self.arm.ik(self._at(self.arm.tcp(HOME), (x, y, z)), self.q)

    def _robot_step(self):
        """/dsr01/joint_states와 /onrobot_joint_states를 10 Hz로 흉내 냅니다."""
        rate = self._rate()
        manual = self._manual_ok() and (self.manual_q is not None or self.manual_grip is not None)
        if manual:                          # 수동 조작: 관절은 manual_vel °/s로 함께 도착 (movej처럼)
            target = self.manual_q or self.q
            far = max(abs(t - q) for t, q in zip(target, self.q))
            alpha = min(1.0, self.manual_vel * self.TICK / far) if far > 1e-9 else 1.0
            grip_target = self.grip_mm if self.manual_grip is None else self.manual_grip
        elif self.st == RUNNING and rate > 0 and self.track and self.step in self.track_from:
            target, grip_target = self.track.at(self.track_from[self.step] + self.t)   # 마킹 경로
            alpha = 1.0
            self.grip_mm = grip_target
        elif self.st == RUNNING and rate > 0:
            target = list(POSE.get(self.step, HOME))
            alpha = min(1.0, 0.12 * rate)
            if self.step in MEASURE_STEPS:
                press = self._press_q()
                if press is not None:
                    target, alpha = press, 1.0
                else:
                    target[0] += (self.cur_xy[0] - 150) / 300 * 40
                    target[1] += (self.cur_xy[1] - 150) / 300 * 25
            grip_target = GRIP.get(self.step, 85.0)
        elif self.st == READY or self.homing:
            target, alpha, grip_target = HOME, 0.1, 85.0
        else:
            target, alpha, grip_target = self.q, 0.0, self.grip_mm   # 일시정지 · 오류 · 비상정지: 멈춤
        old = self.q
        self.q = [q + (t - q) * alpha for q, t in zip(self.q, target)]
        rad = math.radians
        velocity = [rad(n - o) / self.TICK for n, o in zip(self.q, old)]
        moving = any(abs(v) > 0.01 for v in velocity)

        # 4단계: 누르는 동안 관절 토크가 조금 오르고 손끝 속도는 누르는 속도 (_press_at과 같은 구간)
        force, speed = 0.0, 550.0 * math.sqrt(sum(v * v for v in velocity[:3]))
        now = self._scan_at(self.t) if self.step == 4 and self.st == RUNNING else None
        if now and now[0] == 'press':
            frac = now[2]
            g = max(0.0, (frac - 0.3) / 0.5) if frac < 0.86 else 0.0
            force, speed = 21.0 * min(1.0, g) ** 1.6, (25.0 if 0.3 <= frac < 0.86 else 200.0)

        def noise(a):
            return random.uniform(-a, a)

        q = self.q
        tau = [3 + 4 * math.sin(rad(q[1])) + noise(0.6),
               38 * math.cos(rad(q[1])) + 9 * math.cos(rad(q[1] + q[2] - 90)) + noise(1.2),
               17 * math.cos(rad(q[1] + q[2] - 90)) + noise(0.8),
               2 + noise(0.4), 5 * math.sin(rad(q[4])) + noise(0.4), 1 + noise(0.3)]
        tau[1] += force * 0.5
        tau[2] += force * 0.3
        tau = [round(t * (1.15 if moving else 1.0), 2) for t in tau]
        tau[1] = min(tau[1], TORQUE_REF[1] * 1.05)
        stamp = time.time()
        self._send(self.joints, {'stamp': stamp, 'name': list(JOINT_NAMES),
                                 'position': [rad(v) for v in q], 'velocity': velocity,
                                 'effort': tau, 'effort_source': 'topic'})

        step = GRIP_SPEED * self.TICK
        diff = grip_target - self.grip_mm
        self.grip_mm += max(-step, min(step, diff))
        busy = abs(diff) > 0.05
        self._send(self.motion, {'speed_mm_s': speed})
        self._send(self.gripper, {'stamp': stamp, 'name': ['finger_joint'],
                                  'position': [grip_joint(self.grip_mm)], 'velocity': [],
                                  'effort': [40.0 if busy else 0.0]})
