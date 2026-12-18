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
                                              ("작은 기공 (x, y) 점 [..] z 3.1"), 실패면 MANUAL
    result(dict)       /inspection/result     InspectionResult. 11단계 끝(배출 후) 1회. 최종 기록
    alarm(dict|None)   /cell/alarm            Alarm (None = 리셋으로 지움)
    joints(dict)       /dsr01/joint_states    JointState (position rad, velocity, effort N·m)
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

서비스 메서드는 모두 (success, message)를 돌려줍니다. 판정은 dense.judge처럼 z(+ = 무름)로 하되,
z는 심어 둔 기공에서 바로 만듭니다 (데모라 곡선이 없음).
"""
from functools import partial
import math
import random
import time

from PyQt5.QtCore import pyqtSignal, QObject, QTimer

from .constants import (
    CHECK9, DENSE_GRID, ERR, ERROR, ESTOP, FAIL, grip_joint, GRIP_MAX_MM, HOME_JOINTS_DEG,
    HOME_TOL_DEG, INFO, is_edge, JOINT_LIMITS_DEG, JOINT_NAMES, MANUAL, MARK_TRI, MARK_X, PASS,
    PAUSED, PRESS27, READY, REWORK, RUNNING, STEP_NAMES, to_robot, TORQUE_REF, WARN,
)
from .live import LiveFeed

NAN = float('nan')
HOME = [0.0, 0.0, 90.0, 0.0, 90.0, 0.0]
# 단계별 목표 자세 (도, 데모용 값). 4~6단계는 누르는 점 위치에 따라 J1, J2를 조금 바꿉니다.
POSE = {1: [-60, 20, 70, 0, 90, 0], 2: [0, 30, 60, 0, 90, 0], 3: [10, 25, 80, 0, 80, 0],
        4: [15, 35, 75, 0, 70, 0], 7: [60, 15, 95, 0, 70, 30], 10: [-30, 25, 75, 0, 80, -20]}
POSE[5] = POSE[6] = POSE[4]
POSE[8] = POSE[9] = POSE[7]
POSE[11] = POSE[10]
GRIP = {1: 45.0, 2: 85.0, 3: 85.0, 4: 20.0, 5: 20.0, 6: 20.0, 7: 12.0, 8: 12.0, 9: 85.0,
        10: 60.0, 11: 85.0}   # RG2 폭 (mm, 데모용 값)
GRIP_SPEED = 80.0             # mm/s (데모 그리퍼 움직임)
MEASURE_STEPS = (4, 5, 6)
PHASES = ((1, 3), (4, 6), (7, 9), (10, 11))   # Action 단위: load · inspect · mark · unload
HOMING_S = 1.5                # 리셋 뒤 홈까지 가는 시간 (데모)
MARK_SIZE = 30.0              # dense.py의 MARK_SIZE_MM
FAIL_AT = 40                  # 수작업 시나리오: 41번 점에서 접촉 없음
RT_DT = 0.01                  # RT 프레임 간격 (데모 시간 초, 실제 드라이버 100 Hz)
SURFACE_Z = 60.0              # 시트 윗면 접촉 높이 (로봇 base Z mm, 데모 값)
HOVER_MM, TOUCH_MM = 12.0, 3.5   # dense.CLEAR, 1.5 N 접촉보다 위에서 스폰지에 닿는 높이
FZ_OFFSET = 2.0               # 쉬고 있을 때 두산 Fz가 어긋난 값 (N, 영점으로 지움)
Z_NEAR, Z_CORE = 2.0, 2.8     # dense.py와 같게
# 시나리오별 심어 둔 기공: (시트 x, y, 반지름 mm, 가운데 z). 작은 기공 1곳 = 재작업, 큰 기공 = 불합격
VOIDS = {'normal': [], 'manual': [],
         'void': [(110.0, 174.0, 34.0, 4.0)],                 # 2점 (z 3.1 · 2.1) → 작은 기공
         'wide': [(174.0, 126.0, 50.0, 4.5)]}                 # 가운데 + 둘레 4점 → 큰 기공


def press27_xy():
    """판정 뒤 보내는 27점 자리 (시트 mm): inspect_server의 measurement_points와 같은 팀 27점 표."""
    out = []
    for row in range(6):
        xs = [30.0, 90.0, 150.0, 210.0, 270.0] if row % 2 == 0 else [60.0, 120.0, 180.0, 240.0]
        out += [(x, 30.0 + row * 48.0) for x in xs]
    return out


def judge(z):
    """
    dense.judge의 기공 묶기와 등급 (z = {(행, 열): z}, + = 무름) → (등급, 기공 목록).

    z ≥ Z_NEAR인 점을 8방향으로 묶고, 최고 z ≥ Z_CORE면 기공 (모서리 한 점만은 뺌). 3줄 또는
    3열 이상에 걸치면 큰 기공 (dense.LARGE_SPAN). 큰 기공이 있으면 불합격, 작은 기공만 = 재작업.
    """
    near = {c for c, v in z.items() if v >= Z_NEAR}
    seen, voids = set(), []
    for start in sorted(near, key=lambda c: -z[c]):
        if start in seen:
            continue
        group, todo = [], [start]
        while todo:
            c = todo.pop()
            if c in seen:
                continue
            seen.add(c)
            group.append(c)
            todo += [(c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)
                     if (c[0] + a, c[1] + b) in near]
        zs = sorted((z[c] for c in group), reverse=True)
        corner = all(c[0] in (0, 10) and c[1] in (0, 10) for c in group)
        if zs[0] >= Z_CORE and not corner:
            span = max(max(c[0] for c in group) - min(c[0] for c in group),
                       max(c[1] for c in group) - min(c[1] for c in group)) + 1
            voids.append({'cells': group, 'z': zs[0], 'large': span >= 3})
    if any(v['large'] for v in voids):
        return FAIL, voids
    return (REWORK if voids else PASS), voids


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
        self.cur_xy = (150.0, 150.0)
        self.q, self.grip_mm = list(HOME), 85.0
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
        z, force, thick, depth = {}, {}, {}, {}
        tilt = random.uniform(-0.004, 0.004)
        for r, c, x, y in DENSE_GRID:
            v = random.gauss(0.0, 0.3)
            for vx, vy, radius, peak in VOIDS[case]:
                d = math.hypot(vx - x, vy - y)
                if d < radius:
                    v = max(v, peak * (1.0 - d / radius))
            z[(r, c)] = v
            # 테두리는 원래 무름 (판정이 묶음을 나누는 이유). 무를수록 18 mm에서의 힘이 낮음
            force[(r, c)] = (21.0 * (0.9 if is_edge((r, c)) else 1.0) * (1.0 - 0.08 * max(0.0, v))
                             + random.gauss(0.0, 0.4))
            thick[(r, c)] = tilt * (x - 30.0) + random.gauss(0.0, 0.25)   # 첫 점 대비 (mm)
            depth[(r, c)] = 18.0 + random.uniform(0.1, 0.5)       # 접촉 뒤 18 mm + 넘친 만큼
        first = thick[DENSE_GRID[0][:2]]
        self.sheet = {'case': case, 'z': z, 'force': force, 'depth': depth,
                      'thick': {c: v - first for c, v in thick.items()}}
        self.acc = {}
        self.plan = self._full_plan()

    def _full_plan(self):
        """execute_dense 흉내: 4단계에 121점, 6단계(홈)에 판정과 27점, 기공이면 7~9단계 기호."""
        case = self.sheet['case']
        plan = [{'step': 1, 'dur': 1.5, 'ev': []}, {'step': 2, 'dur': 0.8, 'ev': []},
                {'step': 3, 'dur': 1.5, 'ev': []}]
        n = FAIL_AT if case == 'manual' else len(DENSE_GRID)
        ev = [(0.05, partial(self._set_detail, '고밀도 측정 시작'))]
        ev += [(0.2 + (k + 1) * self.PRESS_S, partial(self._dense_point, k)) for k in range(n)]
        end = 0.2 + n * self.PRESS_S
        if case == 'manual':
            ev += [(end + self.PRESS_S, partial(self._dense_point, n, False)),
                   (end + self.PRESS_S + 0.3, self._publish_judged)]
            plan.append({'step': 4, 'dur': end + 1.0, 'ev': ev})
            return plan + [{'step': 10, 'dur': 1.5, 'ev': []}, {'step': 11, 'dur': 1.0, 'ev': []}]
        plan.append({'step': 4, 'dur': end + 0.2, 'ev': ev})
        plan.append({'step': 6, 'dur': 1.8, 'ev': [(1.2, self._publish_judged),
                                                   (1.3, self._press27_maps)]})
        if judge(self.sheet['z'])[0] != PASS:
            plan += [{'step': 7, 'dur': 1.0, 'ev': []}, {'step': 8, 'dur': 1.5, 'ev': []},
                     {'step': 9, 'dur': 0.8, 'ev': []}]
        return plan + [{'step': 10, 'dur': 1.5, 'ev': []}, {'step': 11, 'dur': 1.0, 'ev': []}]

    def _enter(self, i):
        self.idx, self.t, self.fired = i, 0.0, 0
        self.step = self.plan[i]['step']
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
        """4단계: 점마다 내려가 누르고 올라오는 RT 프레임 [시각, Z, Fz]을 RT_DT마다 넣습니다."""
        n = max(1, round((t1 - t0) / RT_DT))
        last = FAIL_AT if self.sheet['case'] == 'manual' else len(DENSE_GRID) - 1
        for i in range(1, n + 1):
            t = t0 + (t1 - t0) * i / n
            k = math.floor((t - 0.2) / self.PRESS_S)
            if not 0 <= k <= last:
                continue
            u = (t - 0.2) / self.PRESS_S - k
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
        self.cur_xy = (x, y)
        zone = self._zone(x, y)
        self.live.new_point()                         # 실제 셀: /inspection/point를 받으면 다음 점
        if not ok:
            self._send(self.point, self._point_msg(CHECK9, -1, x, y, NAN, NAN, 0.4, zone=zone,
                                                   ok=False))
            self._alarm(WARN, 'EX-05', f'고밀도 {k + 1}번 점 접촉 없음 (no contact within 25 mm). '
                        '이 시트는 수작업 대기로 뺍니다.')
            self.detail = f'고밀도 {k + 1}번 점 접촉 없음 → 수작업 대기'
        else:
            s = self.sheet
            self._send(self.point, self._point_msg(
                CHECK9, -1, x, y, round(s['thick'][(r, c)], 2),
                round(s['depth'][(r, c)], 2), round(s['force'][(r, c)], 2), zone=zone))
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
                res['stiffness_map'][i] = round(-8.0 * s['z'][cell], 1)
            grade, voids = judge(s['z'])
            symbol = MARK_X if grade == FAIL else MARK_TRI
            reasons, marks = [], []
            order = {g[:2]: k + 1 for k, g in enumerate(DENSE_GRID)}
            pos = {(r, c): (x, y) for r, c, x, y in DENSE_GRID}
            for v in voids:
                w = [max(1e-6, s['z'][c]) for c in v['cells']]
                sx = sum(pos[c][0] * a for c, a in zip(v['cells'], w)) / sum(w)
                sy = sum(pos[c][1] * a for c, a in zip(v['cells'], w)) / sum(w)
                x, y = to_robot(sx, sy)
                marks.append((symbol, x, y, MARK_SIZE))
                reasons.append(f"{'큰' if v['large'] else '작은'} 기공 ({x:.0f}, {y:.0f}) "
                               f"점 {sorted(order[c] for c in v['cells'])} z {round(v['z'], 1)}")
            if voids:
                main = max(voids, key=lambda v: (v['large'], len(v['cells']), v['z']))
                cx, cy = marks[voids.index(main)][1:3]
                res.update(grade=grade, defect_type=1, defect_x_mm=cx, defect_y_mm=cy,
                           marks=marks, note=', '.join(reasons))
                self.detail = f"기공 {len(voids)}곳 → {'불합격' if grade == FAIL else '재작업'}"
            else:
                res['note'] = '기공 없음 (고밀도 121점)'
                self.detail = '기공 없음 → 합격'
        res['marks_drawn'] = [0] * len(res['marks'])          # PENDING
        s['grade'], s['res'] = res['grade'], res
        self._send(self.judged, dict(res, step_times=[-1.0] * 11, cycle_time_s=0.0))
        self._emit()

    # ================================================================ 로봇 · 그리퍼 (가짜 값)
    def _robot_step(self):
        """/dsr01/joint_states와 /onrobot_joint_states를 10 Hz로 흉내 냅니다."""
        rate = self._rate()
        manual = self._manual_ok() and (self.manual_q is not None or self.manual_grip is not None)
        if manual:                          # 수동 조작: 관절은 manual_vel °/s로 함께 도착 (movej처럼)
            target = self.manual_q or self.q
            far = max(abs(t - q) for t, q in zip(target, self.q))
            alpha = min(1.0, self.manual_vel * self.TICK / far) if far > 1e-9 else 1.0
            grip_target = self.grip_mm if self.manual_grip is None else self.manual_grip
        elif self.st == RUNNING and rate > 0:
            target = list(POSE.get(self.step, HOME))
            if self.step in MEASURE_STEPS:
                target[0] += (self.cur_xy[0] - 150) / 300 * 40
                target[1] += (self.cur_xy[1] - 150) / 300 * 25
            alpha = min(1.0, 0.12 * rate)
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
        if self.step == 4 and self.st == RUNNING:
            frac = ((self.t - 0.2) % self.PRESS_S) / self.PRESS_S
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
