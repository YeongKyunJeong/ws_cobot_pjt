"""
데모 로봇팔: 팀 URDF 모델(웹 시뮬레이션과 같은 robot_model.json)로 정기구학 · 역기구학.

데모 백엔드(sim_backend)가 측정(4단계: 점 위에서 누르기, 44 · 66 · 88번 점 뒤 시트 다시 밀어 맞추기)과
마킹(7~9단계: 펜 집기 · 그리기 · 꽂기)에서 실제 셀 자리를 따라가는 관절 자세를 만듭니다. 그래서 데모에서도 웹 시뮬레이션이 누르고 그리는 모습이
보입니다. 실제 로봇 동작과는 무관합니다 (실제는 seat_motion이 움직이고 웹은 joint_states를 그림).

자리 (로봇 베이스 TCP mm): 펜꽂이 · 펜 각도 · 시트 윗면 · 이동 높이 · 접촉 높이는 seat_motion/marking.py
실측값과 그 주석 (닫은 손가락이 TCP z 168에서 닿음 · 펜은 TCP z 192~194에서 닿음). 다시 밀어 맞추는
자리 · 자세 · 속도는 seat_inspection/dense.py의 RESEAT 값.
"""

import json
import math
import os

import numpy as np

from .constants import GRIP_CMD_OPEN, GRIP_RAW_CLOSED, GRIP_RAW_OPEN

MODEL = os.path.join(os.path.dirname(__file__), 'web', 'static', 'robot_model.json')
TCP_Z = 0.208                                       # link_6 → 그리퍼 끝 (GripperDA_v1)
PEN_PICK = (296.860, 255.180, 111.520)              # marking.py pen_pick_pose
PICK_ABC = (95.65, 155.55, -80.76)
PEN_ABC = (5.65, 155.55, -80.76)                    # 그릴 때 (pen_abc)
SHEET_TOP, PEN_TIP = 135.0, 60.0                    # 시트 윗면 TCP z · 펜 끝 (그리퍼 끝 아래)
SAFE_Z, LIFT_MM = 274.71, 15.0                      # 이동 높이 · 획 사이 들기
# 그리퍼 폭 = 화면 · 명령 기준 (다 닫힘 0): 놓기 50. 펜을 쥐면 관절식 폭 약 25 (팀 메모, 펜 약 14 mm)
PEN_OPEN = 50.0
PEN_GRIP = (25.0 - GRIP_RAW_CLOSED) * GRIP_CMD_OPEN / (GRIP_RAW_OPEN - GRIP_RAW_CLOSED)
PEN_TOUCH_Z = SHEET_TOP + PEN_TIP - 2.0             # 펜이 닿는 TCP z (실측 192~194)
PRESS_CONTACT_Z = 168.0                             # 닫은 손가락이 스폰지에 닿는 TCP z (검사 실측)
# 웹 시뮬레이션의 스폰지 윗면: URDF 모델의 닫은 손가락 끝은 TCP 25.6 mm 아래라, 실제 접촉 TCP 168에서
# 화면도 닿도록 168 - 25.6. 펜 길이는 PEN_TOUCH_Z에서 닿도록 맞춤 (robot3d.js CELL.top · penTip)
FINGER_BELOW_TCP = 25.6
# 이 모델의 두 손가락 패드가 맞닿는 폭 (위 공식). 실제 다 닫힘(GRIP_RAW_CLOSED 11 mm)를 이 폭으로 그려
# 다 닫으면 패드가 딱 붙음 (robot3d.js RG2_TOUCH_MM)
FINGER_TOUCH_MM = 10.135
SIM_TOP = PRESS_CONTACT_Z - FINGER_BELOW_TCP
JOINT_DEG_S, TRAVEL_MM_S, DRAW_MM_S, GRIP_MM_S = 60.0, 150.0, 60.0, 120.0
# 측정 중 시트 다시 밀어 맞추기 (dense.reseat, 12-18 16:20): 투입 정렬의 '1차 밀기'처럼 TCP z 128에서
# x 269.2 → 299.2 (+x, 40 mm/s), 10 mm 물러나 올라감 → '2차 밀기'처럼 x 472.4에서 y −165.3 → −135.3
# (+y, 80 mm/s), 물러나 올라가며 손목을 누르기 자세로 되돌림. 돌 때는 30 °/s까지.
RESEAT_TO, RESEAT_Z, RESEAT_ABC = (299.2, 27.0), 128.0, (11.33, -178.73, 101.29)
RESEAT_Y_TO, RESEAT_Y_ABC = (472.4, -135.3), (134.12, 177.37, -47.8)
RESEAT_RUN_MM, RESEAT_BACK_MM = 30.0, 10.0
RESEAT_SPEED, RESEAT_Y_SPEED, RESEAT_TURN_DEG_S = 40.0, 80.0, 30.0


def _rpy(r, p, y):
    cr, sr, cp, sp = math.cos(r), math.sin(r), math.cos(p), math.sin(p)
    cy, sy = math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def _axis(a, q):
    x, y, z = np.asarray(a, float) / np.linalg.norm(a)
    c, s = math.cos(q), math.sin(q)
    t = 1 - c
    return np.array([[t * x * x + c, t * x * y - s * z, t * x * z + s * y],
                     [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
                     [t * x * z - s * y, t * y * z + s * x, t * z * z + c]])


def _h(rot, t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = rot, t
    return m


def _turn(r0, r1, f):
    """회전 r0 → r1을 f(0~1)만큼 (같은 축으로 고르게 돎)."""
    rel = r0.T @ r1
    angle = math.acos(max(-1.0, min(1.0, (np.trace(rel) - 1.0) / 2.0)))
    if angle < 1e-9:
        return r1.copy() if f >= 1.0 else r0.copy()
    axis = np.array([rel[2, 1] - rel[1, 2], rel[0, 2] - rel[2, 0], rel[1, 0] - rel[0, 1]])
    if np.linalg.norm(axis) < 1e-9:          # 반 바퀴: 대칭 부분에서 축
        w, v = np.linalg.eigh(rel + rel.T)
        axis = v[:, int(np.argmax(w))]
    return r0 @ _axis(axis, angle * f)


def _angle(r0, r1):
    return math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(r0.T @ r1) - 1.0) / 2.0))))


def _rz(a):
    return _axis((0, 0, 1), a)


def _ry(a):
    return _axis((0, 1, 0), a)


def doosan(x, y, z, a, b, c):
    """두산 자세 (mm, ZYZ 오일러 °) → 4x4 (m)."""
    d = math.radians
    return _h(_rz(d(a)) @ _ry(d(b)) @ _rz(d(c)), np.array([x, y, z]) / 1000.0)


class Arm:
    """root → link_6 사슬 (joint_1~6) + TCP. URDF 관절 트리를 그대로 따름."""

    def __init__(self, path=MODEL):
        with open(path) as f:
            model = json.load(f)
        parent = {j['child']: j for j in model['joints']}
        chain, link = [], 'link_6'
        while link in parent:
            chain.append(parent[link])
            link = parent[link]['parent']
        self.chain = [(_h(_rpy(*j['rpy']), j['xyz']), np.asarray(j['axis'], float),
                       j['type'] in ('revolute', 'continuous')) for j in reversed(chain)]
        names = [j['name'] for j in reversed(chain) if j['type'] in ('revolute', 'continuous')]
        assert names == [f'joint_{k + 1}' for k in range(6)], names

    def _frames(self, q_rad):
        """TCP 4x4와 관절마다 (월드 회전축, 축 위치)."""
        m, axes, k = np.eye(4), [], 0
        for fixed, axis, moves in self.chain:
            m = m @ fixed
            if moves:
                axes.append((m[:3, :3] @ (axis / np.linalg.norm(axis)), m[:3, 3].copy()))
                m = m @ _h(_axis(axis, q_rad[k]), (0, 0, 0))
                k += 1
        return m @ _h(np.eye(3), (0, 0, TCP_Z)), axes

    def tcp(self, q_deg):
        """관절 (°, 6개) → TCP 4x4."""
        return self._frames(np.radians(q_deg))[0]

    def ik(self, target, seed_deg, iters=150):
        """
        TCP 4x4 → 관절 (°). seed 가까운 해 (감쇠 최소제곱, 한 번에 10° 안). 못 풀면 홈 자세에서 다시.

        두 번 다 못 풀면 None.
        """
        def err(m):
            rot = 0.5 * sum(np.cross(m[:3, k], target[:3, k]) for k in range(3))
            return np.concatenate([target[:3, 3] - m[:3, 3], rot])

        for start in (seed_deg, (0.0, 0.0, 90.0, 0.0, 90.0, seed_deg[5])):
            q = np.radians(np.array(start, float))
            for _ in range(iters):
                m, axes = self._frames(q)
                e = err(m)
                if np.linalg.norm(e) < 1e-7:
                    break
                p = m[:3, 3]
                jac = np.array([np.concatenate([np.cross(a, p - o), a]) for a, o in axes]).T
                step = np.linalg.solve(jac.T @ jac + 1e-6 * np.eye(6), jac.T @ e)
                q += step * min(1.0, 0.17 / max(1e-12, np.abs(step).max()))
            if np.linalg.norm(err(self._frames(q)[0])) < 1e-5:
                return [float(v) for v in np.degrees(q)]
        return None


class Track:
    """
    시간 순 키프레임 (t 초, 관절 °, 그리퍼 mm). at(t)는 그 사이를 곧게 이음.

    joint_to · line_to · grip_to로 이어 붙이고, mark(step)로 단계가 바뀌는 시간을 적습니다.
    """

    def __init__(self, arm, q_deg, grip_mm):
        self.arm, self.keys, self.cuts = arm, [(0.0, list(q_deg), float(grip_mm))], {}

    @property
    def end(self):
        return self.keys[-1]

    def _add(self, dt, q, grip=None):
        t, _, g = self.end
        self.keys.append((t + max(dt, 0.05), list(q), g if grip is None else float(grip)))

    def joint_to(self, target):
        q = self.arm.ik(target, self.end[1])
        if q is None:
            raise ValueError('닿지 않는 자세')
        self._add(max(abs(a - b) for a, b in zip(q, self.end[1])) / JOINT_DEG_S, q)

    def line_to(self, xyz_mm, abc, speed=TRAVEL_MM_S, step_mm=10.0):
        self.line_rot(xyz_mm, doosan(0, 0, 0, *abc)[:3, :3], speed, step_mm)

    def line_rot(self, xyz_mm, rot, speed=TRAVEL_MM_S, step_mm=10.0, turn_deg_s=None):
        """
        TCP를 곧게 xyz_mm로, 자세는 rot(3x3)까지 고르게 돌며 (movel처럼).

        turn_deg_s: 도는 빠르기 상한 (°/s). 없으면 길이만으로 시간을 정하고, 자세는 첫 칸에서 맞춤.
        """
        m = self.arm.tcp(self.end[1])
        start, r0 = m[:3, 3] * 1000.0, m[:3, :3]
        goal = np.array(xyz_mm, float)
        dist, turn = np.linalg.norm(goal - start), _angle(r0, rot)
        n = max(1, int(math.ceil(dist / step_mm)), int(math.ceil(turn / 5.0)) if turn_deg_s else 1)
        dt = dist / n / speed
        if turn_deg_s:
            dt = max(dt, turn / n / turn_deg_s)
        for k in range(1, n + 1):
            r = _turn(r0, rot, k / n) if turn_deg_s else rot
            q = self.arm.ik(_h(r, (start + (goal - start) * k / n) / 1000.0), self.end[1])
            if q is None:
                raise ValueError('닿지 않는 자리')
            self._add(dt, q)

    def grip_to(self, width_mm):
        self._add(abs(width_mm - self.end[2]) / GRIP_MM_S + 0.2, self.end[1], width_mm)

    def mark(self, step):
        self.cuts[step] = self.end[0]

    def at(self, t):
        keys = self.keys
        if t >= keys[-1][0]:
            return keys[-1][1], keys[-1][2]
        for (t0, q0, g0), (t1, q1, g1) in zip(keys, keys[1:]):
            if t < t1:
                f = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
                return [a + (b - a) * f for a, b in zip(q0, q1)], g0 + (g1 - g0) * f
        return keys[-1][1], keys[-1][2]


def strokes(symbol, cx, cy, size_mm):
    """marking.py symbol_strokes와 같은 모양을 점 목록 획들로 (X 0 · TRI 1 · O 2)."""
    r = size_mm / 2.0
    if symbol == 0:
        h = r / math.sqrt(2.0)
        return [[(cx - h, cy - h), (cx + h, cy + h)], [(cx - h, cy + h), (cx + h, cy - h)]]
    if symbol == 1:
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
               for a in (90.0, 210.0, 330.0, 90.0)]
        return [pts]
    return [[(cx + r * math.cos(k * math.pi / 12), cy + r * math.sin(k * math.pi / 12))
             for k in range(25)]]


def mark_track(arm, q_deg, grip_mm, marks, home_deg):
    """
    마킹 7 · 8 · 9단계: 펜 집기 → 표시 그리기 → 펜 꽂기 → 홈. marking.py 순서를 따름.

    marks = [(기호, x, y, 크기 mm)]. 돌려줌: Track (cuts = 각 단계가 끝나는 시간).
    """
    tr = Track(arm, q_deg, grip_mm)
    px, py, pz = PEN_PICK
    tr.grip_to(PEN_OPEN)
    tr.joint_to(doosan(px, py, SAFE_Z, *PICK_ABC))
    tr.line_to((px, py, pz), PICK_ABC, speed=80.0)
    tr.grip_to(PEN_GRIP)
    tr.line_to((px, py, SAFE_Z), PICK_ABC, speed=80.0)
    tr.mark(7)
    touch = PEN_TOUCH_Z
    for sym, cx, cy, size in marks:
        for k, pts in enumerate(strokes(sym, cx, cy, size)):
            x0, y0 = pts[0]
            if k == 0:                              # 공중에서 돌고 곧게 내려감
                tr.joint_to(doosan(x0, y0, SAFE_Z, *PEN_ABC))
            else:
                tr.line_to((x0, y0, touch + LIFT_MM), PEN_ABC)
            tr.line_to((x0, y0, touch), PEN_ABC, speed=40.0)
            for x, y in pts[1:]:
                tr.line_to((x, y, touch), PEN_ABC, speed=DRAW_MM_S, step_mm=8.0)
            x, y = pts[-1]
            tr.line_to((x, y, touch + LIFT_MM), PEN_ABC, speed=40.0)
        tr.line_to((x, y, SAFE_Z), PEN_ABC)
    tr.mark(8)
    tr.joint_to(doosan(px + 5.0, py, SAFE_Z, *PICK_ABC))       # pen_return_offset_mm
    tr.line_to((px + 5.0, py, pz - 3.0), PICK_ABC, speed=60.0)
    tr.grip_to(PEN_OPEN)
    tr.line_to((px + 5.0, py, SAFE_Z), PICK_ABC, speed=80.0)
    tr._add(max(abs(a - b) for a, b in zip(home_deg, tr.end[1])) / JOINT_DEG_S, home_deg)
    tr.mark(9)
    return tr


def reseat_track(arm, q_deg, grip_mm, top_z, scan_rot):
    """
    측정 중 시트 다시 밀어 맞추기 (dense.reseat 순서): +x 밀기 → +y 밀기 → 누르기 자세로 top_z에 돌아옴.

    q_deg = 앞 점을 누르고 올라온 자세, top_z = 이동 높이 (TCP z mm), scan_rot = 누를 때 TCP 자세 (3x3).
    돌려줌: Track (끝 = 마지막 자리 위, 누르기 자세).
    """
    tr = Track(arm, q_deg, grip_mm)
    rx, ry = doosan(0, 0, 0, *RESEAT_ABC)[:3, :3], doosan(0, 0, 0, *RESEAT_Y_ABC)[:3, :3]
    turn = RESEAT_TURN_DEG_S
    (x1, y), z = RESEAT_TO, RESEAT_Z
    x0 = x1 - RESEAT_RUN_MM
    tr.line_rot((x0, y, top_z), rx, turn_deg_s=turn)               # 위에서 손목을 돌림
    tr.line_rot((x0, y, z), rx)
    tr.line_rot((x1, y, z), rx, speed=RESEAT_SPEED)                 # +x 밀기
    tr.line_rot((x1 - RESEAT_BACK_MM, y, z), rx)
    tr.line_rot((x1 - RESEAT_BACK_MM, y, top_z), rx)
    xy, y1 = RESEAT_Y_TO
    y0 = y1 - RESEAT_RUN_MM
    tr.line_rot((xy, y0, top_z), ry, turn_deg_s=turn)               # 옮기며 돎
    tr.line_rot((xy, y0, z), ry)
    tr.line_rot((xy, y1, z), ry, speed=RESEAT_Y_SPEED)              # +y 밀기
    tr.line_rot((xy, y1 - RESEAT_BACK_MM, z), ry)
    tr.line_rot((xy, y1 - RESEAT_BACK_MM, top_z), scan_rot, turn_deg_s=turn)   # 올라오며 되돌림
    return tr
