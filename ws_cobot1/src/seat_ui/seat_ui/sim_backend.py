"""
로봇 없이 task_manager · inspection_node · 로봇 드라이버를 흉내 내는 데모 백엔드.

ros_backend.RosBackend와 같은 시그널 · 메서드입니다. dict의 키는 ROS 메시지의 필드 이름과 같고,
좌표는 ROS와 같이 로봇 베이스 mm입니다 (내부 계산은 시트 좌표로 하고 보낼 때 바꿉니다).

    시그널 / 메서드     ROS 인터페이스
    state(dict)        /cell/state            CellState. speed_pct = 지금 적용 중인 속도 %
    point(dict)        /inspection/point      MeasurePoint. stiffness_pct (NaN = 계산 불가), zone
    judged(dict)       /inspection/judged     InspectionResult. 측정이 끝나는 순간 1회,
                                              step_times 모두 -1, 실패면 MANUAL + note
    result(dict)       /inspection/result     InspectionResult. 11단계 끝(배출 후) 1회. 최종 기록
    alarm(dict|None)   /cell/alarm            Alarm (None = 리셋으로 지움)
    joints(dict)       /dsr01/joint_states    JointState (position rad, velocity, effort N·m)
    gripper(dict)      /onrobot_joint_states  JointState (손가락 관절 rad, 움직이는 동안 effort ≠ 0)
    sheet_cleared(id)  리셋으로 지금 시트의 측정값을 버림 (HMI 쪽 처리)

    start() · pause() · resume() · reset() · emergency_stop()   /cell/<이름>   std_srvs/Trigger
    set_speed(pct)     /cell/set_speed        SetSpeed. 대기 · 일시정지에서만, 저장만 하고
                                              시작 · 재개할 때 적용 (지금 화면에서는 부르지 않음)

서비스 메서드는 모두 (success, message)를 돌려줍니다.
"""
from functools import partial
import math
import random
import time

from PyQt5.QtCore import pyqtSignal, QObject, QTimer

from .constants import (
    CHECK9, DETAIL, ERR, ERROR, ESTOP, FAIL, grip_joint, INFO, JOINT_NAMES, MANUAL, MARK_TRI,
    MARK_X, PASS, PAUSED, POINTS, PRESS27, READY, REWORK, RUNNING, SPEED_DEFAULT, STEP_NAMES,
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
GRIP_SPEED = 80.0             # mm/s. 그리퍼는 동작 속도 설정과 상관없음
MEASURE_STEPS = (4, 5, 6)
PHASES = ((1, 3), (4, 6), (7, 9), (10, 11))   # Action 단위: load · inspect · mark · unload
HOMING_S = 1.5                # 리셋 뒤 홈까지 가는 시간 (데모)
FAIL_AT = 14                  # 수작업 시나리오: 15번 점에서 접촉 없음 (EX-05)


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

    TICK = 0.1
    PACE = 1.0          # 데모 진행 빠르기 배율 (시험용). 속도 50 % = 1배
    SLOTS = 6
    CASES = ['normal', 'void', 'soft', 'manual']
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
        self.speed_req = SPEED_DEFAULT       # /cell/set_speed로 받은 값 (저장만)
        self.speed_pct = SPEED_DEFAULT       # 지금 적용 중인 값 (CellState.speed_pct)
        self.acc = {}                        # 단계 → 지금 시트에서 작동한 시간 (InspectionResult.step_times)
        self.depths, self.cur_xy = [], (150.0, 150.0)
        self.q, self.grip_mm = list(HOME), 85.0
        self.last_force, self.press_t = 0.0, 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(int(self.TICK * 1000))
        self.link_up = True                  # 데모: Ctrl+D로 통신 끊김 흉내
        self.beat = QTimer(self)             # /cell/state 주기 발행
        self.beat.timeout.connect(self._emit)
        self.beat.start(200)                 # task_manager처럼 5 Hz

    # ================================================================ 서비스
    def set_speed(self, pct):
        """/cell/set_speed. 대기 · 일시정지에서만 받고 저장만 합니다. 적용은 start · resume에서."""
        if self.st not in (READY, PAUSED):
            return False, '대기 · 일시정지에서만 속도를 바꿀 수 있습니다'
        pct = int(round(pct))
        if not 1 <= pct <= 100:
            return False, '속도는 1~100 % 범위여야 합니다 (0 %는 거절)'
        self.speed_req = pct
        return True, f'속도 {pct}% 저장 (시작 · 재개할 때 적용)'

    def start(self):
        if self.st != READY:
            return False, '대기 상태에서만 시작할 수 있습니다'
        if self.speed_req == 0:
            return False, '속도가 0%라 시작할 수 없습니다'
        self.speed_pct = self.speed_req
        if self.sheet is None:
            self._new_sheet()
        else:
            self.plan = [e for e in self._full_plan() if e['step'] >= (self.resume_from or 1)]
            self.resume_from = None
        self.st = RUNNING
        self._enter(0)
        return True, f'작업을 시작했습니다 (속도 {self.speed_pct}%)'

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
        if self.speed_req == 0:
            return False, '속도가 0%라 재개할 수 없습니다'
        self.speed_pct = self.speed_req
        self.st = RUNNING
        if self.step in MEASURE_STEPS:
            # 측정(inspect)을 이어서 할지는 inspection_node가 정합니다. 데모는 멈춘 점부터 이어 갑니다
            self.detail = STEP_NAMES[self.step]
            self._emit()
        else:
            # task_manager는 멈춘 Action(load · mark · unload)을 같은 시트로 다시 보냅니다
            first = next(a for a, b in PHASES if a <= self.step <= b)
            self._enter(next(i for i, e in enumerate(self.plan) if e['step'] >= first))
        return True, f'재개했습니다 (속도 {self.speed_pct}%, 멈춘 단계부터)'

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
            self.acc, self.depths = {}, []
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
                'count_fail': self.counts[FAIL], 'count_manual': self.counts[MANUAL],
                'speed_pct': self.speed_pct}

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
        if case == 'void':
            stiff[POINTS.index((90, 126, False))] = -17.0
        elif case == 'soft':
            for i, (x, y, _e) in enumerate(POINTS):
                if math.hypot(x - 150, y - 150) < 55:       # 결함 원(지름 110 mm) 안의 점
                    stiff[i] = -float(random.randint(13, 18))
        thick = [round(60.1 + random.uniform(-0.8, 0.8), 1) for _ in POINTS]
        self.sheet = {'case': case, 'stiff': stiff, 'thick': thick, 'defect': (96, 132),
                      'depth': [round(23.8 * (1 - s / 100), 1) for s in stiff]}
        self.acc, self.depths = {}, []
        self.plan = self._full_plan()

    def _full_plan(self):
        s = self.sheet
        case = s['case']
        plan = [{'step': 1, 'dur': 1.5, 'ev': []}, {'step': 2, 'dur': 0.8, 'ev': []},
                {'step': 3, 'dur': 1.5, 'ev': []}]
        if case == 'manual':                 # 15번 점에서 접촉 없음 → 스캔 중단 → 수작업 대기
            ev = [(0.2 + i * 0.22, partial(self._scan_point, i)) for i in range(FAIL_AT)]
            t = 0.2 + FAIL_AT * 0.22
            ev += [(t, partial(self._fail_point, FAIL_AT)), (t + 0.3, self._publish_judged)]
            plan.append({'step': 4, 'dur': t + 0.5, 'ev': ev})
            return plan + [{'step': 10, 'dur': 1.5, 'ev': []}, {'step': 11, 'dur': 1.0, 'ev': []}]
        ev = [(0.2 + i * 0.22, partial(self._scan_point, i)) for i in range(27)]
        if case == 'normal':
            ev.append((0.25 + 27 * 0.22, self._publish_judged))
        plan.append({'step': 4, 'dur': 0.4 + 27 * 0.22, 'ev': ev})
        if case != 'normal':
            cx, cy = (96, 132) if case == 'void' else (150, 126)
            where = '({:.0f}, {:.1f})'.format(*to_robot(cx, cy))
            ev, t = [], 0.2
            for k, (dx, dy) in enumerate([(-18, 0), (18, 0), (0, 18), (0, -18)]):
                ev.append((t, partial(self._extra, CHECK9, cx + dx, cy + dy,
                                      f'의심 1곳 {where} → 확인 {k + 1}/4')))
                t += 0.3
            if case == 'void':
                probes = [(cx + dx * r, cy + dy * r) for r in (22, 30)
                          for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                for k, (x, y) in enumerate(probes):
                    ev.append((t, partial(self._extra, DETAIL, x, y,
                                          f'의심 1곳 {where} → 확인 4/4 → 탐색 {k + 1}/8')))
                    t += 0.25
            else:
                ev.append((t, self._publish_judged))
            plan.append({'step': 5, 'dur': t + 0.2, 'ev': ev})
        if case == 'void':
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
        """
        데모 진행 배율. 속도 50 % = 1배.

        요구서 A-4 제안대로 누르며 재는 속도는 바뀌지 않으므로, 측정 단계(4~6)에서는 시간의 절반
        (누르는 시간)이 속도와 상관없이 그대로입니다.
        """
        s = self.speed_pct / 50.0
        if s <= 0:
            return 0.0
        if self.step in MEASURE_STEPS:
            return self.PACE / (0.5 + 0.5 / s)
        return self.PACE * s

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
    def _point_msg(self, kind, idx, x, y, depth, force=25.0, pct=NAN, zone=0, ok=True):
        self.cur_xy, self.last_force, self.press_t = (x, y), force, time.time()
        z = (self.sheet['thick'][idx - 1] if idx > 0 else 60.1) if ok else NAN
        rx, ry = to_robot(x, y)
        return {'item_id': self.item, 'kind': kind, 'point_idx': idx, 'x_mm': rx, 'y_mm': ry,
                'contact_z_mm': z, 'depth_mm': depth, 'force_n': force, 'ok': ok,
                'stiffness_pct': pct, 'stiffness_estimated': False, 'zone': zone}

    def _scan_point(self, i):
        x, y, _e = POINTS[i]
        depth = self.sheet['depth'][i]
        self.depths.append(depth)
        pct = NAN                             # 처음 9점은 중앙값이 안정되기 전이라 NaN
        if len(self.depths) >= 10:
            med = sorted(self.depths)[len(self.depths) // 2]
            pct = round((med - depth) / med * 100, 1)
        self._send(self.point, self._point_msg(PRESS27, i + 1, x, y, depth, pct=pct))
        self.detail = f'27점 스캔 {i + 1}/27'
        self._emit()

    def _fail_point(self, i):
        """접촉 없음 (EX-05): ok = false. 스캔을 멈추고 이 시트는 수작업 대기로 뺍니다."""
        x, y, _e = POINTS[i]
        self._send(self.point, self._point_msg(PRESS27, i + 1, x, y, NAN, force=0.4, ok=False))
        self._alarm(WARN, 'EX-05', f'{i + 1}번 점 접촉 없음. 스캔을 멈추고 이 시트는 수작업 대기로 뺍니다.')
        self.detail = f'{i + 1}번 점 접촉 없음 → 수작업 대기'
        self._emit()

    def _extra(self, kind, x, y, detail):
        # CHECK9 / DETAIL 점은 stiffness_pct를 NaN으로 둡니다 (데모 기준). zone 1 = 의심 구역
        depth = round(random.uniform(21, 28), 1)
        self._send(self.point, self._point_msg(kind, -1, x, y, depth, zone=1))
        self.detail = detail
        self._emit()

    def _publish_judged(self):
        """측정(Inspect)이 끝나는 순간 판정을 1회 발행합니다. 최종본은 11단계가 끝나면 나갑니다."""
        s = self.sheet
        res = {'item_id': self.item, 'grade': PASS, 'defect_type': 0, 'defect_x_mm': 0.0,
               'defect_y_mm': 0.0, 'defect_d_mm': 0.0, 'defect_depth_mm': 0.0, 'defect_side': 2,
               'thickness_map': list(s['thick']), 'stiffness_map': list(s['stiff']),
               'marks': [], 'note': ''}
        if s['case'] == 'void':
            cx, cy = to_robot(*s['defect'])
            res.update(grade=REWORK, defect_type=1, defect_x_mm=cx, defect_y_mm=cy,
                       defect_d_mm=28.0, defect_depth_mm=38.0, defect_side=1,
                       marks=[(MARK_TRI, cx, cy, 28.0)])
            self.detail = f'기공 ({cx:.0f}, {cy:.1f}) 28 mm, 아랫면 쪽 → 재작업'
        elif s['case'] == 'soft':
            cx, cy = to_robot(150.0, 150.0)
            res.update(grade=FAIL, defect_type=2, defect_x_mm=cx, defect_y_mm=cy,
                       defect_d_mm=110.0, marks=[(MARK_X, cx, cy, 30.0)])
            self.detail = '넓은 무름 영역 → 불합격'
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
        self._send(self.gripper, {'stamp': stamp, 'name': ['finger_joint'],
                                  'position': [grip_joint(self.grip_mm)], 'velocity': [],
                                  'effort': [40.0 if busy else 0.0]})
