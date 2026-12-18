"""
ROS 메시지 → 화면이 쓰는 dict. rclpy · Qt 없이 돌아가서 pytest로 시험합니다.

dict의 키는 메시지 필드 이름과 같고, 시각(builtin_interfaces/Time)은 초(float)로 바꿉니다.
좌표는 메시지 그대로(로봇 베이스 mm)입니다.
"""

import math
import time

from .constants import GRIP_MAX_MM, JOINT_NAMES

NAN = float('nan')
# 가상 그리퍼 노드(m0609_rg2_bringup gripper_virtual_node.py)의 손가락 관절 한계 (seat_motion/gripper.py)
VIRTUAL_OPEN_RAD, VIRTUAL_CLOSED_RAD = -0.558505, 0.785398


def seconds(t):
    """builtin_interfaces/Time → 초. 비어 있으면 0.0."""
    if t is None:
        return 0.0
    return float(getattr(t, 'sec', 0)) + float(getattr(t, 'nanosec', 0)) * 1e-9


def _floats(values):
    return [float(v) for v in values]


class Converter:
    """메시지 변환과, 변환에 필요한 기억 (단계 시작 시각)."""

    def __init__(self, clock=time.time):
        self.clock = clock
        self._step_seen = {}        # (item_id, step) → 처음 받은 시각 (step_start가 0일 때)

    # ------------------------------------------------------------ /cell/state
    def cell_state(self, m):
        item, step = int(m.item_id), int(m.step)
        start = seconds(m.step_start)
        if start <= 0.0:            # step_start가 비어 있으면 처음 받은 시각으로
            start = self._step_seen.setdefault((item, step), self.clock())
        return {
            'stamp': seconds(m.stamp) or self.clock(),
            'step': step, 'step_name': m.step_name, 'state': int(m.state),
            'item_id': item, 'slot': int(m.slot), 'step_start': start, 'detail': m.detail,
            'count_pass': int(m.count_pass), 'count_rework': int(m.count_rework),
            'count_fail': int(m.count_fail), 'count_manual': int(m.count_manual),
        }

    # ------------------------------------------------------- /inspection/point
    def point(self, m):
        kind, idx = int(m.kind), int(m.point_idx)
        d = {
            'item_id': int(m.item_id), 'kind': kind, 'point_idx': idx, 'zone': int(m.zone),
            'x_mm': float(m.x_mm), 'y_mm': float(m.y_mm),
            'contact_z_mm': float(m.contact_z_mm), 'depth_mm': float(m.depth_mm),
            'force_n': float(m.force_n), 'ok': bool(m.ok),
        }
        if not d['ok']:
            d['contact_z_mm'] = d['depth_mm'] = NAN
        pct = getattr(m, 'stiffness_pct', None)     # 모르면 NaN (고밀도 점은 늘 NaN)
        d['stiffness_pct'] = NAN if pct is None else float(pct)
        return d

    # ---------------------------------------- /inspection/judged, /inspection/result
    def result(self, m):
        item = int(m.item_id)
        marks = list(m.marks)
        return {
            'item_id': item, 'grade': int(m.grade), 'defect_type': int(m.defect_type),
            'defect_x_mm': float(m.defect_x_mm), 'defect_y_mm': float(m.defect_y_mm),
            'defect_d_mm': float(m.defect_d_mm), 'defect_depth_mm': float(m.defect_depth_mm),
            'defect_side': int(m.defect_side),
            'thickness_map': _floats(m.thickness_map), 'stiffness_map': _floats(m.stiffness_map),
            'marks': [(int(k.symbol), float(k.x_mm), float(k.y_mm), float(k.size_mm))
                      for k in marks],
            'marks_drawn': [int(k.drawn) for k in marks],
            'step_times': _floats(m.step_times), 'cycle_time_s': float(m.cycle_time_s),
            'note': m.note,
        }

    # ------------------------------------------------------------- /cell/alarm
    @staticmethod
    def alarm(m):
        return {'level': int(m.level), 'code': m.code, 'message': m.message,
                'item_id': int(m.item_id), 'stamp': seconds(m.stamp) or time.time()}

    # ------------------------------------------- /dsr01/joint_states, /onrobot_joint_states
    @staticmethod
    def joint_state(m):
        return {'stamp': seconds(getattr(m.header, 'stamp', None)) if hasattr(m, 'header')
                else time.time(),
                'name': list(m.name), 'position': _floats(m.position),
                'velocity': _floats(m.velocity), 'effort': _floats(m.effort)}


# ---------------------------------------------------------------- 관절 토크
def joint_order(names):
    """
    JOINT_NAMES(joint_1~6) 순서로 메시지 배열의 인덱스.

    /dsr01/joint_states에는 rg2 손가락 관절도 섞여 오므로 이름이 다 있으면 이름으로 찾고,
    이름이 없거나 모자라면 앞 6개를 씁니다.
    """
    names = list(names or [])
    if all(n in names for n in JOINT_NAMES):
        return [names.index(n) for n in JOINT_NAMES]
    return list(range(len(JOINT_NAMES)))


def joint_torques(m):
    """
    관절 메시지 dict → joint_1~6 토크 N·m 6개, 쓸 값이 하나도 없으면 None.

    NaN · inf인 관절은 그 자리만 None입니다. 6개가 모두 0이거나 NaN이면 드라이버가 effort를
    채우지 않는 것으로 보고 None을 돌려줍니다 (두산 드라이버는 effort를 NaN으로 보냅니다).
    """
    eff = m.get('effort') or []
    order = joint_order(m.get('name'))
    if len(eff) <= max(order):
        return None
    tau = [float(eff[i]) for i in order]
    tau = [t if math.isfinite(t) else None for t in tau]
    if not any(tau):                            # 모두 None 또는 0
        return None
    return tau


def place_torques(m, torques):
    """토크 서비스 값(joint_1~6 순서)을 메시지의 effort 배열 자리에 넣은 새 effort."""
    names = list(m.get('name') or [])
    order = joint_order(names)
    eff = [float('nan')] * max(len(names), max(order) + 1)
    for k, i in enumerate(order):
        eff[i] = float(torques[k])
    return eff


def tcp_speed(vel):
    """두산 get_current_velx의 vel(x, y, z mm/s, rx, ry, rz deg/s) → 손끝 이동 속도 mm/s."""
    if vel is None or len(vel) < 3:
        return None
    v = math.sqrt(sum(float(a) ** 2 for a in vel[:3]))
    return v if math.isfinite(v) else None


def speed_text(mm_s):
    """속도 글: 10 mm/s 미만은 소수 한 자리, 1000 mm/s부터 m/s. 없으면 '-'."""
    if mm_s is None:
        return '-'
    if mm_s >= 1000:
        return f'{mm_s / 1000:.2f} m/s'
    return f'{mm_s:.1f} mm/s' if mm_s < 10 else f'{mm_s:.0f} mm/s'


def gripper_command(width_mm, virtual=False):
    """
    그리퍼 폭(mm) → /onrobot/sendCommand의 command 글 (seat_motion/gripper.py와 같은 식).

    실제 드라이버는 0.1 mm 단위 정수 글(0~1100), 가상 노드는 손가락 관절각(rad) 글을 받습니다.
    """
    w = min(GRIP_MAX_MM, max(0.0, float(width_mm)))
    if virtual:
        k = w / GRIP_MAX_MM
        return f'{VIRTUAL_CLOSED_RAD + k * (VIRTUAL_OPEN_RAD - VIRTUAL_CLOSED_RAD):.6f}'
    return str(int(round(w * 10)))
