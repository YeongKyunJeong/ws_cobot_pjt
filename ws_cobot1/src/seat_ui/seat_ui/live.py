"""
지금 누르는 점의 최대 힘 · 누른 깊이를 실시간으로 (화면용 어림). rclpy · Qt 없이 돕니다.

검사 노드가 재는 데 쓰는 RT 토픽 /rt_topic/seat_probe ([시각 s, TCP Z mm (base), TCP Fz N],
두산 드라이버 패치가 100 Hz로 발행)를 HMI도 같이 받아 seat_inspection/dense.press와 같은 방법으로 셉니다.

- 영점: 내려가기 시작해 가속 구간(25 mm/s 누름 2.4 mm, 10 mm/s 찾기 1.2 mm)을 지난 뒤 AIR_MM 동안
  받은 Fz의 중앙값. 두산 Fz는 힘 센서 없이 관절 토크로 어림한 값이라 쉬고 있어도 몇 N 어긋나서 매번 맞춥니다.
- 접촉: 영점 대비 CONTACT_N 이상이 DEBOUNCE번 이어진 첫 Z.
- 최대 힘 = 이번 누름에서 영점 대비 가장 큰 Fz, 누른 깊이 = 접촉 Z - 가장 낮은 Z.
- 멈춰 있거나 올라가는 동안(접촉 전, 또는 접촉 Z보다 LIFT_MM 넘게 올라감)은 다음 누름을 기다립니다.
  검사 노드가 같은 점을 다시 누르면(너무 깊음 · 영점 구간 부족 · 다시 잡기) 새 접촉부터 다시 셉니다.

판정 값은 /inspection/point가 기준입니다. 점이 오면 화면은 그 값으로 바꾸고 여기는 새 점을 셉니다.
"""

import math
from statistics import median
import time

AIR_MM = 3.0                # dense.AIR_MM: 영점을 잡는 공중 구간
SKIP_FAST_MM = 2.4          # dense: 25 mm/s · 감속 150 mm/s²의 가속 구간 + 0.3 = 2.38 mm
SKIP_SLOW_MM = 1.2          # dense.AIR_SKIP_MM: 10 mm/s로 찾을 때 (첫 점 · 다시 찾기)
SLOW_MM_S = 15.0            # 이보다 느리게 내려가면 찾는 누름으로 봄
CONTACT_N = 1.5             # dense.CONTACT_N
DEBOUNCE = 3                # dense.DEBOUNCE
STILL_MM = 0.02             # 한 프레임에 이보다 덜 내려가면 멈춤 · 올라감 (누를 때 프레임당 0.1~0.25 mm)
LIFT_MM = 5.0               # 접촉 Z보다 이만큼 올라가면 그 누름은 끝
DEPTH_MM = 18.0             # dense.DEPTH: 막대의 끝
FORCE_BAR_N = 25.0          # 최대 힘 막대의 끝 (18 mm에서 보통 20 N 안팎, 상한 30 N)
EMIT_S = 0.1                # 화면에 넘기는 간격 (초당 10번)


class LivePress:
    """RT 프레임 [시각, Z, Fz]를 하나씩 넣으면 지금 누르는 점의 값을 셉니다."""

    def __init__(self):
        self.zero = None            # 마지막으로 잡은 영점 (점이 바뀌어도 지금 힘에 씀)
        self.force = math.nan       # 지금 힘 (영점 대비)
        self.skip_mm = None         # 마지막 누름에서 건너뛴 가속 구간 (확인용)
        self.reset()

    def reset(self):
        """새 점: 최대 힘 · 깊이를 지우고 다음 누름을 기다립니다."""
        self.max_force = self.depth = math.nan
        self.trace = []             # 12-18: 이번 누름의 [(접촉 뒤 깊이, 힘)] (깊이-힘 그래프)
        self._prev = None
        self._wait(None)

    def _wait(self, z):
        """멈춤 · 올라감. 여기서 다시 내려가면 새 누름입니다 (보여 주던 값은 새 접촉까지 둠)."""
        self._top, self._skip, self._air = z, None, []
        self._zero = self._contact = self._bottom = None
        self._run = []

    def add(self, t, z, fz):
        prev, self._prev = self._prev, (t, z)
        if self.zero is not None:
            self.force = fz - self.zero
        if prev is None or self._top is None:
            self._wait(z)
            return
        pt, pz = prev
        lifted = self._contact is not None and z >= self._contact + LIFT_MM
        still = z != pz and z >= pz - STILL_MM      # 같은 Z가 그대로 오면(멈춘 프레임) 판단 안 함
        if still and (self._contact is None or lifted):
            self._wait(z)
            return
        if self._zero is None:                      # 공중에서 내려가는 중: 영점 잡기
            drop = self._top - z
            if self._skip is None and drop >= SKIP_SLOW_MM:
                v = (pz - z) / (t - pt) if t > pt else math.inf
                self._skip = self.skip_mm = SKIP_SLOW_MM if v < SLOW_MM_S else SKIP_FAST_MM
            if self._skip is not None and drop >= self._skip:
                self._air.append(fz)
                if drop >= self._skip + AIR_MM:
                    self._zero = self.zero = median(self._air)
                    self.force = fz - self.zero
            return
        f = fz - self._zero
        if self._contact is None:
            self._run = self._run + [z] if f >= CONTACT_N else []
            if len(self._run) < DEBOUNCE:
                return
            self._contact, self._bottom = self._run[0], z
            self.max_force = f                      # 새 접촉: 이 누름부터 다시 셈
            self.trace = []
        self.max_force = max(self.max_force, f)
        self._bottom = min(self._bottom, z)
        self.depth = self._contact - self._bottom
        self.trace.append((self._contact - z, f))

    def snapshot(self):
        """화면에 넘길 값. pressed = 접촉해서 값이 있음, contact = 지금 누르는 중."""
        return {'force': self.force, 'max_force': self.max_force, 'depth': self.depth,
                'pressed': math.isfinite(self.max_force), 'contact': self._contact is not None,
                'trace': list(self.trace)}


class LiveFeed:
    """
    RT 프레임을 LivePress에 넣고 EMIT_S마다 emit(snapshot)으로 넘깁니다.

    wanted가 꺼져 있으면(측정 단계가 아님) 아무것도 세지 않고, 다시 켜지면 처음부터 셉니다.
    new_point()는 그 점의 /inspection/point가 왔을 때 (다음 점을 셈).
    """

    def __init__(self, emit, every=EMIT_S):
        self.emit, self.every = emit, every
        self.press = LivePress()
        self._wanted, self._t = False, -math.inf

    @property
    def wanted(self):
        return self._wanted

    @wanted.setter
    def wanted(self, on):
        if on and not self._wanted:
            self.press = LivePress()                # 다시 켜지면 처음부터 셈
        self._wanted = bool(on)

    def frame(self, t, z, fz, now=None):
        if not self._wanted:
            return
        self.press.add(t, z, fz)
        now = time.monotonic() if now is None else now
        if now - self._t >= self.every:
            self._t = now
            self.emit(self.press.snapshot())

    def new_point(self):
        """끝난 점의 깊이-힘 곡선 [(깊이, 힘)]을 돌려주고 다음 점을 셉니다."""
        trace = self.press.trace
        self.press.reset()
        self._t = -math.inf                         # 다음 프레임에 바로 넘김
        return trace


def meter(frac, color, n=10):
    """■ 10칸 막대 (점 상세 글 안)."""
    k = max(0, min(n, round(frac * n))) if math.isfinite(frac) else 0
    return (f'<span style="color:{color}">{"■" * k}</span>'
            f'<span style="color:#D9DEE7">{"■" * (n - k)}</span>')
