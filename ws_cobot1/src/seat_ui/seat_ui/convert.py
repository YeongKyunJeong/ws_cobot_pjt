"""
ROS 메시지 → 화면이 쓰는 dict. rclpy · Qt 없이 돌아가서 pytest로 시험합니다.

dict의 키는 메시지 필드 이름과 같고, 시각(builtin_interfaces/Time)은 초(float)로 바꿉니다.
좌표는 메시지 그대로(로봇 베이스 mm)입니다.
"""

import math
import time

from .constants import JOINT_NAMES, POINTS, PRESS27

NAN = float('nan')


def seconds(t):
    """builtin_interfaces/Time → 초. 비어 있으면 0.0."""
    if t is None:
        return 0.0
    return float(getattr(t, 'sec', 0)) + float(getattr(t, 'nanosec', 0)) * 1e-9


def _floats(values):
    return [float(v) for v in values]


def _median(values):
    s = sorted(values)
    n = len(s)
    if not n:
        return NAN
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


class StiffnessEstimator:
    """
    MeasurePoint에 stiffness_pct가 없을 때 화면에서 강성 %를 어림합니다.

    기획서 방식대로 같은 시트 · 같은 그룹(가장자리 13 / 안쪽 14)의 깊이 중앙값과 비교합니다.
    s = (중앙값 - 깊이) / 중앙값 × 100, + = 단단함. 시트 전체 10점 미만이거나 그룹 4점 미만이면 NaN.
    시트가 끝나면 /inspection/judged 또는 /inspection/result의 stiffness_map이 이 값을 덮어씁니다.
    """

    MIN_TOTAL = 10
    MIN_GROUP = 4

    def __init__(self):
        self.depths = {}            # item_id → {점 번호(0부터): 깊이}

    def clear(self, item_id):
        self.depths.pop(item_id, None)

    def add(self, item_id, idx, depth):
        """PRESS27 한 점을 넣고 그 점의 강성 %를 돌려줍니다 (모르면 NaN)."""
        if not 0 <= idx < len(POINTS) or not math.isfinite(depth):
            return NAN
        sheet = self.depths.setdefault(item_id, {})
        sheet[idx] = depth
        if len(sheet) < self.MIN_TOTAL:
            return NAN
        edge = POINTS[idx][2]
        group = [d for i, d in sheet.items() if POINTS[i][2] == edge]
        if len(group) < self.MIN_GROUP:
            return NAN
        med = _median(group)
        if not med or not math.isfinite(med):
            return NAN
        return round((med - depth) / med * 100.0, 1)


class Converter:
    """메시지 변환과, 변환에 필요한 시트별 기억(강성 어림, 단계 시작 시각)."""

    def __init__(self, clock=time.time):
        self.clock = clock
        self.estimator = StiffnessEstimator()
        self._step_seen = {}        # (item_id, step) → 처음 받은 시각 (step_start가 0일 때)

    def clear_item(self, item_id):
        """리셋으로 그 시트의 측정값을 버릴 때."""
        self.estimator.clear(item_id)

    # ------------------------------------------------------------ /cell/state
    def cell_state(self, m):
        item, step = int(m.item_id), int(m.step)
        start = seconds(m.step_start)
        if start <= 0.0:            # step_start가 비어 있으면 처음 받은 시각으로
            start = self._step_seen.setdefault((item, step), self.clock())
        speed = getattr(m, 'speed_pct', None)
        return {
            'stamp': seconds(m.stamp) or self.clock(),
            'step': step, 'step_name': m.step_name, 'state': int(m.state),
            'item_id': item, 'slot': int(m.slot), 'step_start': start, 'detail': m.detail,
            'count_pass': int(m.count_pass), 'count_rework': int(m.count_rework),
            'count_fail': int(m.count_fail), 'count_manual': int(m.count_manual),
            'speed_pct': None if speed is None else int(speed),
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
        pct = getattr(m, 'stiffness_pct', None)
        if pct is not None:                         # inspection_node가 채운 값
            d['stiffness_pct'], d['stiffness_estimated'] = float(pct), False
        else:                                       # 필드가 아직 없으면 화면에서 어림
            est = NAN
            if kind == PRESS27 and idx > 0 and d['ok']:
                est = self.estimator.add(d['item_id'], idx - 1, d['depth_mm'])
            d['stiffness_pct'], d['stiffness_estimated'] = est, True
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
