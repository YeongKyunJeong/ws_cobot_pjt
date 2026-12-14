"""로봇 래퍼.

- DsrRobot : 실제 로봇 / virtual 에뮬레이터. 두산 DSR_ROBOT2 를 감싼다.
- FakeRobot: --dry-run 과 pytest 용. 로봇 없이 가상 스펀지를 시뮬레이션하고 경로를 출력한다.

press.py·trials.py 는 아래 RobotBase 의 메서드만 쓰므로 두 로봇에서 같은 코드가 돈다.
"""
import math
import random
import time


class SafetyError(RuntimeError):
    """힘 상한·깊이 상한·z 하한 위반."""


STATE_NAMES = {0: 'INITIALIZING(초기화 중)', 1: 'STANDBY(대기)', 2: 'MOVING(이동 중)',
               3: 'SAFE_OFF(서보 꺼짐)', 4: 'TEACHING(직접 교시 중)',
               5: 'SAFE_STOP(안전 정지: TP 에서 알람 확인 후 해제)',
               6: 'EMERGENCY_STOP(비상 정지 버튼)', 7: 'HOMMING', 8: 'RECOVERY(복구 모드)',
               9: 'SAFE_STOP2(안전 정지)', 10: 'SAFE_OFF2(서보 꺼짐)', 15: 'NOT_READY'}


MODE_NAMES = {0: 'MANUAL(수동)', 1: 'AUTONOMOUS(자동)', 2: 'RECOVERY', 3: 'BACKDRIVE', 4: 'MEASURE'}
MODE_AUTONOMOUS = 1


class RobotStateError(SafetyError):
    """로봇이 움직일 수 없는 상태 (안전 정지·비상 정지 등)."""


class RobotBase:
    def __init__(self, cfg, poses):
        self.cfg = cfg
        self.poses = poses
        self.tare = [0.0] * 6
        rc = cfg['robot']
        self.scale = float(rc.get('speed_scale', 0.3))
        self.z_floor = rc.get('z_floor')
        if self.z_floor is None:
            boards = [poses[k][2] for k in ('board_a',) if poses.get(k)]
            self.z_floor = (min(boards) - 3.0) if boards else None

    # ---- 하위 클래스가 구현 ----
    def now(self): raise NotImplementedError
    def sleep(self, s): raise NotImplementedError
    def posx(self): raise NotImplementedError
    def raw_force(self): raise NotImplementedError
    def _move(self, pose, vel, acc): raise NotImplementedError
    def _amove(self, pose, vel, acc): raise NotImplementedError
    def is_moving(self): raise NotImplementedError
    def stop(self): raise NotImplementedError
    def _digital_out(self, index, value): raise NotImplementedError
    def compliance_on(self, stx): raise NotImplementedError
    def compliance_off(self): raise NotImplementedError
    def force_on(self, fz_n, ramp_s): raise NotImplementedError
    def force_off(self): raise NotImplementedError
    def close(self): pass

    # ---- 공통 ----
    def _check_floor(self, pose):
        if self.z_floor is not None and pose[2] < self.z_floor:
            raise SafetyError(f'z 하한 위반: 목표 z={pose[2]:.1f} < 하한 {self.z_floor:.1f}')

    def move(self, pose, vel=None, acc=None):
        """블로킹 직선 이동. vel 미지정이면 move_vel. 모든 속도에 speed_scale 적용."""
        self._check_floor(pose)
        rc = self.cfg['robot']
        self._move(list(pose), (vel or rc['move_vel']) * self.scale,
                   (acc or rc['move_acc']) * self.scale)

    def move_z(self, z, vel=None):
        p = self.posx()
        self.move([p[0], p[1], z, p[3], p[4], p[5]], vel)

    def force(self):
        """영점 뺀 힘 [fx, fy, fz] (N)."""
        f = self.raw_force()
        return [f[i] - self.tare[i] for i in range(3)]

    def do_tare(self, n=None, settle=None):
        """공중에서 n회 평균으로 영점. 영점 전 원래 값(공중 힘)의 평균을 돌려준다."""
        pc = self.cfg['press']
        n = n or pc['tare_samples']
        self.sleep(pc['tare_settle_s'] if settle is None else settle)
        acc = [0.0] * 6
        for _ in range(n):
            f = self.raw_force()
            acc = [a + b for a, b in zip(acc, f)]
        avg = [a / n for a in acc]
        before = [avg[i] - self.tare[i] for i in range(3)]
        self.tare = avg
        return before

    def sample(self, axis=2):
        """(t, 위치[x,y,z], 축 방향 힘 크기)."""
        t = self.now()
        p = self.posx()
        f = self.force()
        return t, p, abs(f[axis])

    def move_until(self, target, force_n, vel, axis=2, on_sample=None, acc=None):
        """target 으로 가다가 axis 방향 힘이 force_n 이상이면 정지.

        vel 은 측정 조건이라 speed_scale 을 곱하지 않는다 (접근·누름 속도는 config 값 그대로).
        반환 (닿았나, 닿은 순간 위치, 샘플 목록[(t, pos, f)]).
        """
        self._check_floor(target)
        self._amove(list(target), float(vel), float(acc or max(vel * 2, 10)))
        samples, hit, hit_pos = [], False, None
        dt = self.cfg['robot'].get('sample_dt', 0.0)
        last = None
        while True:
            moving = self.is_moving()
            s = self.sample(axis)
            key = (round(s[1][2], 4), round(s[2], 4))
            if key != last:             # 컨트롤러 값이 바뀐 샘플만 기록 (힘은 약 10Hz 로 갱신됨)
                samples.append(s)
                last = key
                if on_sample:
                    on_sample(s)
            if s[2] >= force_n:
                hit, hit_pos = True, s[1]
                break
            if s[2] >= self.cfg['press']['force_max']:
                break
            if not moving:
                break
            if dt:
                self.sleep(dt)
        if not samples or samples[-1] is not s:
            samples.append(s)
        if self.is_moving():
            self.stop()
        return hit, hit_pos, samples

    def grip(self):
        g = self.cfg['gripper']['close']
        self._digital_out(g['pin_low'], 0)
        self._digital_out(g['pin_high'], 1)
        self.sleep(self.cfg['gripper']['wait_s'])

    def release(self):
        g = self.cfg['gripper']['open']
        self._digital_out(g['pin_low'], 0)
        self._digital_out(g['pin_high'], 1)
        self.sleep(self.cfg['gripper']['wait_s'])

    def safe_retreat(self, up=30.0):
        """Ctrl+C·오류 때: 정지 → 힘·순응 해제 → 위로 up mm."""
        for fn in (self.stop, self.force_off, self.compliance_off):
            try:
                fn()
            except Exception as e:  # 정리 중 오류는 기록만
                print(f'  [정리] {fn.__name__} 실패: {e}')
        try:
            p = self.posx()
            self._move([p[0], p[1], p[2] + up, p[3], p[4], p[5]], 20.0, 40.0)
        except Exception as e:
            print(f'  [정리] 위로 빠지기 실패: {e}')


# ======================================================================= 실제 / virtual
class DsrRobot(RobotBase):
    def __init__(self, cfg, poses, node_name='day1'):
        super().__init__(cfg, poses)
        import rclpy
        from rclpy.signals import SignalHandlerOptions
        import DR_init

        rc = cfg['robot']
        # 클래스 안에서 DR_init.__dsr__id 라고 쓰면 Python 이 이름을 _DsrRobot__dsr__id 로 바꿔 버린다
        # (name mangling). 그래서 setattr 로 정확한 이름에 넣는다.
        setattr(DR_init, '__dsr__id', rc['id'])
        setattr(DR_init, '__dsr__model', rc['model'])
        # Ctrl+C 때 rclpy 가 먼저 죽지 않게 해서 정지·해제 명령을 보낼 수 있게 함 (기존 코드와 같음)
        rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
        self._rclpy = rclpy
        self.node = rclpy.create_node(node_name, namespace=rc['id'])
        setattr(DR_init, '__dsr__node', self.node)

        import DSR_ROBOT2 as dr  # node 지정 뒤에만 import 가능
        from dsr_msgs2.srv import MoveStop
        self.dr = dr
        self._MoveStop = MoveStop
        self._stop_cli = self.node.create_client(MoveStop, 'dsr_controller2/motion/move_stop')

        # DSR_ROBOT2 는 서비스 준비를 확인하지 않고 요청하므로 먼저 기다린다 (기존 코드와 같음)
        for cli in (dr._ros2_set_current_tool, dr._ros2_set_current_tcp,
                    dr._ros2_set_digital_output, dr._ros2_movel,
                    dr._ros2_check_motion, dr._ros2_move_wait, dr._ros2_set_ref_coord,
                    dr._ros2_task_compliance_ctrl, dr._ros2_release_compliance_ctrl,
                    dr._ros2_set_desired_force, dr._ros2_release_force,
                    dr._ros2_get_current_posx, dr._ros2_get_tool_force,
                    dr._ros2_get_robot_state, dr._ros2_get_last_alarm,
                    dr._ros2_get_robot_mode, dr._ros2_set_robot_mode, self._stop_cli):
            while not cli.wait_for_service(timeout_sec=1.0):
                print(f'  서비스 대기: {cli.srv_name} ... (bringup 이 떠 있나요?)')
        # 서비스가 보여도 막 띄운 직후엔 응답 통로가 덜 연결돼 응답이 유실될 수 있다
        # (드라이버 로그: "failed to send response ... client will not receive response").
        # DSR_ROBOT2 는 시간 제한 없이 기다려 멈추므로, 시간 제한을 둔 시험 호출로 먼저 확인한다.
        self._warm_up(dr)
        self.ensure_autonomous()
        dr.set_tool(rc['tool_weight'])
        dr.set_tcp(rc['tcp'])
        dr.set_ref_coord(dr.DR_BASE)
        self._force_active = False
        self._compliance_active = False

    def now(self):
        return time.monotonic()

    def sleep(self, s):
        if s > 0:
            time.sleep(s)

    def posx(self):
        pos, _ = self.dr.get_current_posx(self.dr.DR_BASE)
        return list(pos)

    def raw_force(self):
        f = self.dr.get_tool_force(self.dr.DR_BASE)
        if f == -1 or f is None:
            raise RuntimeError('get_tool_force 실패')
        return list(f)

    def _warm_up(self, dr, tries=10):
        from dsr_msgs2.srv import GetCurrentPosx, GetRobotMode, GetRobotState, GetToolForce
        checks = [(dr._ros2_get_robot_mode, GetRobotMode.Request()),
                  (dr._ros2_get_robot_state, GetRobotState.Request()),
                  (dr._ros2_get_current_posx, GetCurrentPosx.Request()),
                  (dr._ros2_get_tool_force, GetToolForce.Request())]
        time.sleep(0.5)
        for cli, req in checks:
            for i in range(tries):
                fut = cli.call_async(req)
                self._rclpy.spin_until_future_complete(self.node, fut, timeout_sec=1.0)
                if fut.done() and fut.result() is not None:
                    break
                print(f'  응답 대기 재시도 {i + 1}/{tries}: {cli.srv_name}')
                time.sleep(0.5)
            else:
                raise RuntimeError(f'{cli.srv_name} 응답 없음. sodreal 을 다시 띄워 보세요.')
        time.sleep(0.3)

    def ensure_autonomous(self):
        """ROS 이동 명령(movel 등)은 자동 모드에서만 실행된다. 수동이면 자동으로 바꾼다 (공식 예제와 같음)."""
        mode = self.dr.get_robot_mode()
        if mode != MODE_AUTONOMOUS:
            print(f'  로봇 모드 {MODE_NAMES.get(mode, mode)} → 자동(AUTONOMOUS)으로 전환')
            self.dr.set_robot_mode(MODE_AUTONOMOUS)
            self.sleep(0.5)
            mode = self.dr.get_robot_mode()
            if mode != MODE_AUTONOMOUS:
                raise RobotStateError(f'자동 모드 전환 실패 (현재 {MODE_NAMES.get(mode, mode)}). TP 를 확인하세요.')

    def check_state(self):
        """움직일 수 있는 상태가 아니면 이유와 함께 예외. 조용히 안 움직이는 것 방지."""
        st = self.dr.get_robot_state()
        if st not in (1, 2):
            alarm = self.dr.get_last_alarm()
            al = f'마지막 알람 group={alarm.group} index={alarm.index}' if alarm else ''
            raise RobotStateError(f'로봇 상태 {STATE_NAMES.get(st, st)} → 이동 불가. {al}'
                                  ' (python3 day1.py reset 으로 해제)')
        if self.dr.get_robot_mode() != MODE_AUTONOMOUS:
            self.ensure_autonomous()

    def _move(self, pose, vel, acc):
        self.check_state()
        self.dr.movel(self.dr.posx(pose), vel=vel, acc=acc, ref=self.dr.DR_BASE)

    def _amove(self, pose, vel, acc):
        self.check_state()
        self.dr.amovel(self.dr.posx(pose), vel=vel, acc=acc, ref=self.dr.DR_BASE)

    def is_moving(self):
        return self.dr.check_motion() != 0

    def stop(self):
        if self.dr.check_motion() == 0:
            return
        req = self._MoveStop.Request()
        req.stop_mode = self.dr.DR_QSTOP
        fut = self._stop_cli.call_async(req)
        self._rclpy.spin_until_future_complete(self.node, fut, timeout_sec=2.0)
        self.dr.mwait(0)

    def _digital_out(self, index, value):
        self.dr.set_digital_output(index, value)

    def compliance_on(self, stx):
        self.dr.set_ref_coord(self.dr.DR_BASE)
        if self.dr.task_compliance_ctrl(list(stx), time=0.5) != 0:
            raise RuntimeError('task_compliance_ctrl 실패')
        self._compliance_active = True
        self.sleep(0.5)

    def compliance_off(self):
        if self._compliance_active:
            self.dr.release_compliance_ctrl()
            self._compliance_active = False

    def force_on(self, fz_n, ramp_s):
        # TODO(가상 모드에서 확인): 베이스 -Z 로 누르는 부호가 맞는지. 기존 연습 코드(yk/move_block.py)는
        #      fd=[0,0,-F,...], dir=[0,0,1,...], mod=DR_FC_MOD_REL 을 썼다.
        r = self.dr.set_desired_force([0, 0, -float(fz_n), 0, 0, 0], dir=[0, 0, 1, 0, 0, 0],
                                      time=min(float(ramp_s), 1.0), mod=self.dr.DR_FC_MOD_REL)
        if r not in (0, None):
            raise RuntimeError('set_desired_force 실패')
        self._force_active = True

    def force_off(self):
        if self._force_active:
            self.dr.release_force()
            self._force_active = False

    def close(self):
        try:
            self.node.destroy_node()
        finally:
            self._rclpy.shutdown()


# ======================================================================= 가짜 (dry-run)
class FakeRobot(RobotBase):
    """가상 스펀지: 표면 높이·비선형 강성·기공(무른 곳 + 꺾임)·공중 힘 오프셋·잡음."""

    def __init__(self, cfg, poses, verbose=True, seed=0):
        super().__init__(cfg, poses)
        self.verbose = verbose
        self.rng = random.Random(seed)
        self.t = 0.0
        self.pos = list(poses.get('home') or poses['sponge_origin'])
        self.pos[2] += 50
        self.target = list(self.pos)
        self.vel = 10.0
        self.voids_active = False
        self.sponge_present = True
        self.dt = 0.01            # 연속 기록 주기 100Hz 가정
        self._force_target = None
        self.recovery_s = 10.0    # 스펀지 회복 시간 상수
        self._last_press_end = {}
        self._amove_start = None

    def log(self, msg):
        if self.verbose:
            print(f'  [dry-run t={self.t:7.2f}s] {msg}')

    def set_sponge(self, present):
        self.sponge_present = present
        self.log('스펀지 ' + ('올림' if present else '치움'))

    def set_specimen(self, name):
        self.voids_active = name == 'voids'
        self.log(f'시편 = {name}')

    # ---- 물리 ----
    def _fixture_surface(self, x, y):
        """dry-run 전용 가짜 물체: 투입대 스펀지, 분류대 바닥 (t2_cycle 미리 보기용)."""
        p = self.poses
        fx = []
        if p.get('input_slot_above') and p.get('input_grasp'):
            fx.append((p['input_slot_above'], p['input_grasp'][2] + 15))
        for k in ('sort_1', 'sort_2', 'sort_3'):
            if p.get(k):
                fx.append((p[k], p[k][2] - 100))
        for pose, z in fx:
            if math.hypot(x - pose[0], y - pose[1]) < 60:
                return z
        return None

    def _surface(self, x, y):
        """(표면 z, 종류)."""
        from common import base_to_sponge
        fz = self._fixture_surface(x, y)
        if fz is not None:
            return fz, 'board', (0.0, 0.0)
        sx, sy = base_to_sponge(self.cfg, self.poses, x, y)
        size = self.cfg['sponge']['size']
        bed_z = self.poses['sponge_origin'][2] - self.cfg['sponge']['thickness'] - 0.4
        if 0 <= sx <= size and 0 <= sy <= size:
            if self.sponge_present:
                return self.poses['sponge_origin'][2] - 0.02 * sx, 'sponge', (sx, sy)
            return bed_z, 'board', (sx, sy)
        for k, pose in self.poses.items():      # 교시한 단단한 면(board_a 등) 근처면 그 높이
            if k.startswith('board_') and pose and math.hypot(x - pose[0], y - pose[1]) < 60:
                return pose[2], 'board', (sx, sy)
        return bed_z, 'board', (sx, sy)

    def _void_at(self, sx, sy):
        if not self.voids_active:
            return None
        for v in self.cfg['voids'].values():
            r = math.hypot(sx - v['center'][0], sy - v['center'][1])
            if r < v['diameter'] / 2 + 6:      # 손가락 끝 반경만큼 번짐
                return v
        return None

    def _force_from_depth(self, d, kind, sx, sy):
        if d <= 0:
            return 0.0
        if kind == 'board':
            return d / 0.012                    # 측정 사슬 유연도 0.012 mm/N
        k = 0.60 * (1 + 0.04 * math.sin(sx / 60.0) * math.cos(sy / 80.0))  # 위치마다 ±4% 강성
        rest = self.t - self._last_press_end.get((round(sx), round(sy)), -1e9)
        k *= 1.0 - 0.03 * math.exp(-rest / self.recovery_s)   # 덜 회복되면 무름
        v = self._void_at(sx, sy)
        if v is not None:
            knee = 14.0
            if d < knee:
                return 0.55 * k * d + 0.006 * d * d
            return 0.55 * k * knee + 0.006 * knee * knee + 1.6 * k * (d - knee)
        return k * d + 0.010 * d * d

    def _depth_from_force(self, f, kind, sx, sy):
        lo, hi = 0.0, 60.0
        for _ in range(50):
            mid = (lo + hi) / 2
            if self._force_from_depth(mid, kind, sx, sy) < f:
                lo = mid
            else:
                hi = mid
        return lo

    # ---- RobotBase 구현 ----
    def now(self):
        return self.t

    def sleep(self, s):
        self.t += max(s, 0)

    def _step(self):
        self.t += self.dt
        if self._force_target is not None:
            z0, kind, (sx, sy) = self._surface(self.pos[0], self.pos[1])
            self.pos[2] = z0 - self._depth_from_force(self._force_target, kind, sx, sy)
            return
        d = [b - a for a, b in zip(self.pos[:3], self.target[:3])]
        dist = math.sqrt(sum(x * x for x in d))
        step = self.vel * self.dt
        if dist <= step:
            self.pos[:3] = self.target[:3]
        else:
            self.pos[:3] = [a + x / dist * step for a, x in zip(self.pos[:3], d)]

    def posx(self):
        self._step()
        return list(self.pos)

    def raw_force(self):
        z0, kind, (sx, sy) = self._surface(self.pos[0], self.pos[1])
        f = self._force_from_depth(z0 - self.pos[2], kind, sx, sy)
        air = 0.15 * math.sin(self.pos[0] / 40.0) + 0.1 * math.cos(self.pos[1] / 55.0)
        n = lambda: self.rng.gauss(0, 0.05)
        # dry-run 전용 가짜 벽: 수평 이동이 25mm 를 넘으면 그 방향으로 밀리는 힘
        side = [0.0, 0.0]
        if self._amove_start is not None and self.pos[2] < self.poses['sponge_origin'][2]:
            for i in (0, 1):
                d = abs(self.pos[i] - self._amove_start[i])
                side[i] = max(0.0, d - 25.0) * 2.0
        return [side[0] + n(), side[1] + n(), -f + air + 1.0 + n(), 0.0, 0.0, 0.0]

    def _move(self, pose, vel, acc):
        dist = math.dist(self.pos[:3], pose[:3])
        self.log(f'MOVE  [{", ".join(f"{v:.1f}" for v in pose[:3])}] v={vel:.0f}')
        z0, kind, (sx, sy) = self._surface(self.pos[0], self.pos[1])
        if z0 - self.pos[2] > 0 and pose[2] > self.pos[2]:
            self._last_press_end[(round(sx), round(sy))] = self.t
        self.t += dist / max(vel, 1e-3) + 0.3
        self.pos = list(pose)
        self.target = list(pose)
        self._amove_start = None

    def _amove(self, pose, vel, acc):
        self.target = list(pose)
        self.vel = vel
        self._amove_start = list(self.pos)

    def is_moving(self):
        return self._force_target is None and math.dist(self.pos[:3], self.target[:3]) > 1e-6

    def stop(self):
        self.target = list(self.pos)

    def _digital_out(self, index, value):
        self.log(f'DO{index} = {value}')

    def compliance_on(self, stx):
        self.log('순응 제어 ON')

    def compliance_off(self):
        pass

    def force_on(self, fz_n, ramp_s):
        self.log(f'힘 제어 {fz_n:.1f}N')
        self._force_target = fz_n

    def force_off(self):
        self._force_target = None
        self.target = list(self.pos)
