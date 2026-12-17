"""
로봇 없이 task_manager · inspection_node · 로봇 드라이버를 흉내 내는 데모 백엔드.

ros_backend.RosBackend와 같은 시그널 · 메서드입니다. dict의 키는 ROS 메시지의 필드 이름과 같고,
좌표는 ROS와 같이 로봇 베이스 mm입니다 (내부 계산은 시트 좌표로 하고 보낼 때 바꿉니다).

    시그널 / 메서드     ROS 인터페이스
    state(dict)        /cell/state            CellState (speed_pct는 화면에서 쓰지 않아 보내지 않음)
    point(dict)        /inspection/point      MeasurePoint. PRESS27 27점 → 의심점마다 CHECK9
                                              (30 × 24 mm 3×3 둘레 8점, zone = 출발 점 번호).
                                              stiffness_pct는 실제 inspect_server처럼 NaN
                                              (기준은 27점이 다 모여야 생김. 화면이 어림)
    judged(dict)       /inspection/judged     InspectionResult. 측정이 끝나는 순간 1회,
                                              step_times 모두 -1, 실패면 MANUAL + note.
                                              지름 · 깊이는 재지 않으므로 defect_d_mm ·
                                              defect_depth_mm = NaN, defect_side = 알 수 없음
    result(dict)       /inspection/result     InspectionResult. 11단계 끝(배출 후) 1회. 최종 기록
    alarm(dict|None)   /cell/alarm            Alarm (None = 리셋으로 지움)
    joints(dict)       /dsr01/joint_states    JointState (position rad, velocity, effort N·m)
    gripper(dict)      /onrobot_joint_states  JointState (손가락 관절 rad, 움직이는 동안 effort ≠ 0)
    motion(dict)       (두산 서비스 흉내)      손끝 속도 mm/s · 툴 외력 N (10 Hz)
    sheet_cleared(id)  리셋으로 지금 시트의 측정값을 버림 (HMI 쪽 처리)

    start() · pause() · resume() · reset() · emergency_stop()   /cell/<이름>   std_srvs/Trigger

서비스 메서드는 모두 (success, message)를 돌려줍니다.
"""
from functools import partial
import math
import random
import time

from PyQt5.QtCore import pyqtSignal, QObject, QTimer

from .constants import (
    CHECK9, CHECK9_STEP_X, CHECK9_STEP_Y, ERR, ERROR, ESTOP, FAIL, grip_joint, INFO, JOINT_NAMES,
    MANUAL, MARK_TRI, MARK_X, PASS, PAUSED, POINTS, PRESS27, READY, REWORK, RUNNING, STEP_NAMES,
    to_robot, TORQUE_REF, WARN,
)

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
FAIL_AT = 14                  # 수작업 시나리오: 15번 점에서 접촉 없음 (EX-05)
# CHECK9 둘레 8점 (가운데는 PRESS27 값 재사용). check9.py의 NEIGHBORS와 같은 순서
RING = [(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j]
# CHECK9를 할 수 있는 범위: 시트 가운데에서 (150 - 손끝 30 × 20 mm의 반) 안 (check9.py와 같게)
CHECK9_BOUND = (150.0 - 30.0 / 2, 150.0 - 20.0 / 2)
MARK_SIZE = 30.0              # grading.py의 MARK_SIZE_MM


class SimBackend(QObject):
    """task_manager · inspection_node · 로봇 드라이버를 흉내 내는 데모 백엔드."""

    state = pyqtSignal(dict)
    point = pyqtSignal(dict)
    live = pyqtSignal(dict)         # 지금 누르는 점 (실제 셀의 /inspection/live)
    judged = pyqtSignal(dict)
    result = pyqtSignal(dict)
    alarm = pyqtSignal(object)
    joints = pyqtSignal(dict)
    gripper = pyqtSignal(dict)
    sheet_cleared = pyqtSignal(int)
    motion = pyqtSignal(dict)       # 실제 셀: get_current_velx · get_tool_force

    TICK = 0.1
    PACE = 1.0          # 데모 진행 빠르기 배율 (시험용)
    PRESS_S = 1.0       # 점 하나 누르는 시간 (데모 초). 그동안 실시간 힘 · 깊이를 보냄
    LIVE_S = 0.04       # 실시간 값 주기 (25 Hz, 검사 노드 LIVE_HZ와 같게)
    SLOTS = 2           # task_manager의 slot_count (투입대 2칸)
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
        self.last_force, self.press_t = 0.0, 0.0
        self.live_f, self.live_v, self.live_t = 0.0, 0.0, 0.0     # 누르는 중 힘 · 속도 (외력 흉내)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(int(self.TICK * 1000))
        self.tick_wall = time.monotonic()         # 마지막 _tick 시각 (실시간 값 보간용)
        self.live_timer = QTimer(self)
        self.live_timer.timeout.connect(self._live_tick)
        self.live_timer.start(int(self.LIVE_S * 1000))
        self.link_up = True                  # 데모: Ctrl+D로 통신 끊김 흉내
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
        self.step, self.homing = 0, HOMING_S
        self.step_start = time.time()
        self.detail = '리셋: 홈으로 가는 중'
        self._emit()
        return True, '홈 이동 후 READY'

    def emergency_stop(self):
        self.homing = 0.0                    # 홈 이동 중이었으면 그 자리에서 멈춤 (ESTOP 유지)
        if self.st != ESTOP:
            self.st = ESTOP
            self.detail = '비상정지: 로봇이 즉시 멈췄습니다'
            self._alarm(ERR, 'EX-13', '비상정지. 안전을 확인한 뒤 리셋하세요.')
            self._emit()
        return True, '비상정지했습니다'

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
        stiff = [float(random.randint(-4, 4)) for _ in POINTS]
        # 의심점 (0부터 번호, 가장 이상한 점이 있는 둘레 방향). 이상 영역 1곳(작음) = 재작업,
        # 2곳 이상 = 불합격 (grading.py)
        suspects = []
        if case == 'void':
            suspects = [(POINTS.index((90, 126, False)), (1, 1))]
        elif case == 'wide':
            suspects = [(POINTS.index((150, 126, False)), (0, 1)),
                        (POINTS.index((180, 174, False)), (1, 1))]
        for i, _toward in suspects:
            stiff[i] = -float(random.randint(13, 18))
        thick = [round(60.1 + random.uniform(-0.8, 0.8), 1) for _ in POINTS]
        self.sheet = {'case': case, 'stiff': stiff, 'thick': thick, 'suspects': suspects,
                      'depth': [round(23.8 * (1 - s / 100), 1) for s in stiff]}
        self.acc = {}
        self.plan = self._full_plan()

    def _full_plan(self):
        s = self.sheet
        case = s['case']
        plan = [{'step': 1, 'dur': 1.5, 'ev': []}, {'step': 2, 'dur': 0.8, 'ev': []},
                {'step': 3, 'dur': 1.5, 'ev': []}]
        if case == 'manual':                 # 15번 점에서 접촉 없음 → 스캔 중단 → 수작업 대기
            ev = [(0.2 + (i + 1) * self.PRESS_S, partial(self._scan_point, i))
                  for i in range(FAIL_AT)]
            t = 0.2 + (FAIL_AT + 1) * self.PRESS_S
            ev += [(t, partial(self._fail_point, FAIL_AT)), (t + 0.3, self._publish_judged)]
            plan.append({'step': 4, 'dur': t + 0.5, 'ev': ev})
            return plan + [{'step': 10, 'dur': 1.5, 'ev': []}, {'step': 11, 'dur': 1.0, 'ev': []}]
        ev = [(0.2 + (i + 1) * self.PRESS_S, partial(self._scan_point, i)) for i in range(27)]
        end = 0.2 + 27 * self.PRESS_S
        if case == 'normal':
            ev.append((end + 0.05, self._publish_judged))
        plan.append({'step': 4, 'dur': end + 0.2, 'ev': ev})
        if case != 'normal':
            # CHECK9: 의심점마다 30 × 24 mm 간격 3×3의 둘레 8점 (시트 가장자리 밖은 건너뜀)
            ev, t = [], 0.2
            for i, _toward in s['suspects']:
                cx, cy, _e = POINTS[i]
                ring = [(cx + a * CHECK9_STEP_X, cy + b * CHECK9_STEP_Y) for a, b in RING]
                ring = [(x, y) for x, y in ring if abs(x - 150) <= CHECK9_BOUND[0]
                        and abs(y - 150) <= CHECK9_BOUND[1]]
                for k, (x, y) in enumerate(ring):
                    t += self.PRESS_S
                    ev.append((t, partial(self._extra, CHECK9, x, y, i + 1,
                                          f'CHECK9 #{i + 1} {k + 1}/{len(ring)}',
                                          round(random.uniform(21, 28), 1))))
            plan.append({'step': 5, 'dur': t + 0.2, 'ev': ev})
            # 6단계: 홈 · RG2 열기. inspect가 끝나면 판정이 나감
            plan.append({'step': 6, 'dur': 1.8, 'ev': [(1.5, self._publish_judged)]})
        if case != 'normal':
            plan += [{'step': 7, 'dur': 1.0, 'ev': []}, {'step': 8, 'dur': 1.5, 'ev': []},
                     {'step': 9, 'dur': 0.8, 'ev': []}]
        plan += [{'step': 10, 'dur': 1.5, 'ev': []}, {'step': 11, 'dur': 1.0, 'ev': []}]
        return plan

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
        self.tick_wall = time.monotonic()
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

    def _live_tick(self):
        if self.st == RUNNING and self.plan and not self.homing:
            t = self.t + (time.monotonic() - self.tick_wall) * self._rate()   # _tick 사이 보간
            self._live(self.plan[self.idx], t)

    def _live(self, entry, now_t):
        """지금 누르는 점의 힘 · 깊이 (실제 셀의 /inspection/live). 다음 측정 이벤트까지가 한 번 누름."""
        if self.fired >= len(entry['ev']):
            return
        t_next, f = entry['ev'][self.fired]
        if not isinstance(f, partial):
            return
        if f.func in (self._scan_point, self._fail_point):
            i = f.args[0]
            kind, idx, zone = PRESS27, i + 1, 0
            x, y = POINTS[i][:2]
            depth = self.sheet['depth'][i] if f.func == self._scan_point else 0.0   # 실패: 접촉 없음
        elif f.func == self._extra:
            kind, x, y, zone, _detail, depth = f.args
            idx = -1
        else:
            return
        t_prev = entry['ev'][self.fired - 1][0] if self.fired else t_next - self.PRESS_S
        frac = min(1.0, max(0.0, (now_t - t_prev) / max(1e-6, t_next - t_prev)))
        g = max(0.0, (frac - 0.3) / 0.7)        # 앞 30 %는 내려가는 중 (접촉 전: 힘 · 깊이 0)
        # 폼은 누를수록 단단해짐: F = 25 (d / D)^1.6. 무른 점은 D가 커서 같은 힘에 더 깊이 들어감
        force = 25.0 * g ** 1.6 + (random.gauss(0.0, 0.12) if g > 0 else 0.0)
        rx, ry = to_robot(x, y)
        # 누르는 속도 흉내: 내려가는 동안 30 mm/s, 닿은 뒤 4 mm/s (통합 셀 probe_speed)
        self.live_f, self.live_t = max(0.0, force), time.time()
        self.live_v = 4.0 if g > 0 else 30.0
        self._send(self.live, {'item_id': self.item, 'kind': kind, 'point_idx': idx, 'zone': zone,
                               'x_mm': rx, 'y_mm': ry, 'force_n': round(max(0.0, force), 2),
                               'depth_mm': round(depth * g, 2)})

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
    def _point_msg(self, kind, idx, x, y, depth, force=25.0, pct=NAN, zone=0, ok=True):
        self.cur_xy, self.last_force, self.press_t = (x, y), force, time.time()
        z = (self.sheet['thick'][idx - 1] if idx > 0 else 60.1) if ok else NAN
        rx, ry = to_robot(x, y)
        return {'item_id': self.item, 'kind': kind, 'point_idx': idx, 'x_mm': rx, 'y_mm': ry,
                'contact_z_mm': z, 'depth_mm': depth, 'force_n': force, 'ok': ok,
                'stiffness_pct': pct, 'zone': zone}

    def _scan_point(self, i):
        x, y, _e = POINTS[i]
        depth = self.sheet['depth'][i]
        # inspect_server처럼 PRESS27 강성은 NaN (기준이 27점을 다 모아야 생김). 판정에서 stiffness_map
        self._send(self.point, self._point_msg(PRESS27, i + 1, x, y, depth))
        self.detail = f'PRESS27 {i + 1}/27'
        self._emit()

    def _fail_point(self, i):
        """접촉 없음 (EX-05): ok = false. 스캔을 멈추고 이 시트는 수작업 대기로 뺍니다."""
        x, y, _e = POINTS[i]
        self._send(self.point, self._point_msg(PRESS27, i + 1, x, y, NAN, force=0.4, ok=False))
        self._alarm(WARN, 'EX-05', f'{i + 1}번 점 접촉 없음. 스캔을 멈추고 이 시트는 수작업 대기로 뺍니다.')
        self.detail = f'{i + 1}번 점 접촉 없음 → 수작업 대기'
        self._emit()

    def _extra(self, kind, x, y, zone, detail, depth):
        # 실제 inspect_server처럼 CHECK9 점은 27점 기준(그룹 중앙 깊이 23.8 mm)과 비교한 강성 %를
        # 채워 보냅니다 (+ = 단단함). zone = 출발 PRESS27 점 번호
        pct = round((23.8 - depth) / 23.8 * 100.0, 1)
        self._send(self.point, self._point_msg(kind, -1, x, y, depth, pct=pct, zone=zone))
        self.detail = detail
        self._emit()

    def _publish_judged(self):
        """측정(Inspect)이 끝나는 순간 판정을 1회 발행합니다. 최종본은 11단계가 끝나면 나갑니다."""
        s = self.sheet
        # 지름 · 깊이는 재지 않습니다 (grading.py): defect_d_mm · defect_depth_mm = NaN, 위/아래 모름
        res = {'item_id': self.item, 'grade': PASS, 'defect_type': 0, 'defect_x_mm': NAN,
               'defect_y_mm': NAN, 'defect_d_mm': NAN, 'defect_depth_mm': NAN, 'defect_side': 2,
               'thickness_map': list(s['thick']), 'stiffness_map': list(s['stiff']),
               'marks': [], 'note': ''}
        # 이상 영역의 가장 이상한 점(peak) = 의심점 둘레의 한 점. 기호는 peak에 30 mm
        peaks = [to_robot(POINTS[i][0] + a * CHECK9_STEP_X, POINTS[i][1] + b * CHECK9_STEP_Y)
                 for i, (a, b) in s['suspects']]
        if s['case'] == 'void':
            cx, cy = peaks[0]
            res.update(grade=REWORK, defect_type=1, defect_x_mm=cx, defect_y_mm=cy,
                       marks=[(MARK_TRI, cx, cy, MARK_SIZE)])
            self.detail = f'이상 영역 1곳 (작음) ({cx:.0f}, {cy:.1f}) → 재작업'
        elif s['case'] == 'wide':
            cx, cy = peaks[0]
            res.update(grade=FAIL, defect_type=1, defect_x_mm=cx, defect_y_mm=cy,
                       marks=[(MARK_X, x, y, MARK_SIZE) for x, y in peaks])
            self.detail = f'이상 영역 {len(peaks)}곳 → 불합격'
        elif s['case'] == 'manual':
            done = range(FAIL_AT)
            res.update(grade=MANUAL, note=f'27점 스캔 {FAIL_AT + 1}번 점 접촉 없음 (EX-05). 스캔 중단',
                       thickness_map=[s['thick'][i] if i in done else NAN for i in range(27)],
                       stiffness_map=[s['stiff'][i] if i in done else NAN for i in range(27)])
            self.detail = '측정을 끝내지 못함 → 수작업 대기 (3번 칸)'
        else:
            self.detail = '의심점 없음 → 합격'
        res['marks_drawn'] = [0] * len(res['marks'])          # PENDING
        s['grade'], s['res'] = res['grade'], res
        self._send(self.judged, dict(res, step_times=[-1.0] * 11, cycle_time_s=0.0))
        self._emit()

    # ================================================================ 로봇 · 그리퍼 (가짜 값)
    def _robot_step(self):
        """/dsr01/joint_states와 /onrobot_joint_states를 10 Hz로 흉내 냅니다."""
        rate = self._rate()
        if self.st == RUNNING and rate > 0:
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

        q = self.q
        pressing = time.time() - self.press_t < 0.3
        force = self.last_force if pressing else 0.0

        def noise(a):
            return random.uniform(-a, a)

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
        live = time.time() - self.live_t < 0.2
        arm = 550.0 * math.sqrt(sum(v * v for v in velocity[:3]))     # 관절 속도 → 손끝 대략
        self._send(self.motion, {'speed_mm_s': self.live_v if live else arm})
        f = self.live_f if live else 0.0
        self._send(self.motion, {'force_n': abs(f + noise(0.4)), 'fz_n': f + noise(0.4)})
        self._send(self.gripper, {'stamp': stamp, 'name': ['finger_joint'],
                                  'position': [grip_joint(self.grip_mm)], 'velocity': [],
                                  'effort': [40.0 if busy else 0.0]})
