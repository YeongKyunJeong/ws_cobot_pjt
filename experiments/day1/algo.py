"""경계 탐색과 꺾임점. 로봇·ROS 와 무관한 순수 함수 → 나중에 seat_inspection 으로 옮김."""
import math

import numpy as np
from scipy.signal import savgol_filter


# ---------------------------------------------------------------- 원 맞춤
def fit_circle(points):
    """최소제곱 원 맞춤 (Kasa). points: [(x, y), ...] 3개 이상 → (cx, cy, r)."""
    p = np.asarray(points, dtype=float)
    if len(p) < 3:
        raise ValueError('원 맞춤에는 점 3개 이상 필요')
    a = np.column_stack([2 * p[:, 0], 2 * p[:, 1], np.ones(len(p))])
    b = (p ** 2).sum(axis=1)
    (cx, cy, c), *_ = np.linalg.lstsq(a, b, rcond=None)
    r = math.sqrt(max(c + cx * cx + cy * cy, 0.0))
    return float(cx), float(cy), r


def estimate_k(pairs):
    """지름 보정 k. pairs: [(추정 2r, 실제 지름), ...] → 2r − 실제 의 평균."""
    if not pairs:
        return 0.0
    return float(np.mean([two_r - d for two_r, d in pairs]))


# ---------------------------------------------------------------- 능동 경계 탐색
def boundary_search(measure_rate, center, s0=None, r_max=40.0, n_bisect=3,
                    dirs_deg=(0, 90, 180, 270), inside_ratio=0.5, k=0.0):
    """기공 경계를 측정값으로 찾아간다.

    measure_rate(x, y) -> 그 점의 깊이 증가율 (정상 대비, 예: 0.25 = 25% 더 깊음).
        로봇 이동·누름은 이 함수가 한다 (주입). 그래서 이 함수는 로봇 없이 시험할 수 있다.
    중심 증가율 s0 를 재고, 방향마다 [0, r_max] 를 n_bisect 번 이분 탐색한다.
    증가율 >= inside_ratio × s0 이면 안쪽. 경계점들에 원을 맞춰 중심·반지름을 낸다.
    추정 지름 = 2r − k (k: 누르는 끝 크기 보정).
    """
    cx, cy = center
    if s0 is None:
        s0 = measure_rate(cx, cy)
    probes = [(cx, cy, s0, 'center')]
    if s0 <= 0:
        return dict(ok=False, reason='중심 증가율이 0 이하', s0=s0, probes=probes)
    edges = []
    for deg in dirs_deg:
        a = math.radians(deg)
        lo, hi = 0.0, float(r_max)
        for _ in range(n_bisect):
            mid = (lo + hi) / 2
            x, y = cx + mid * math.cos(a), cy + mid * math.sin(a)
            s = measure_rate(x, y)
            inside = s >= inside_ratio * s0
            probes.append((x, y, s, 'in' if inside else 'out'))
            if inside:
                lo = mid
            else:
                hi = mid
        r = (lo + hi) / 2
        edges.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    ex, ey, er = fit_circle(edges)
    return dict(ok=True, s0=s0, center=(ex, ey), radius=er, two_r=2 * er,
                diameter=2 * er - k, edges=edges, probes=probes)


# ---------------------------------------------------------------- 하중 곡선 꺾임점
def find_knee(disp, force, window=11, poly=2, min_gain=0.5, min_points=4):
    """하중 곡선 (눌린 변위, 힘) 에서 기울기가 꺾이는 점.

    Savitzky-Golay 로 힘을 평활한 뒤, 모든 분할점에서 두 직선 맞춤(오차 제곱합 최소)을 찾는다.
    매끈하게 휘는 정상 곡선과 구분하려고 2차 곡선 맞춤과 비교해,
    두 직선이 2차 곡선보다 오차를 min_gain 비율 이상 줄일 때만 꺾임으로 인정한다.
    반환 dict(disp, force, slope1, slope2, gain) 또는 None.
    """
    x = np.asarray(disp, dtype=float)
    y = np.asarray(force, dtype=float)
    order = np.argsort(x)
    x, y = x[order], y[order]
    n = len(x)
    if n < 2 * min_points + 1:
        return None
    w = min(window, n if n % 2 else n - 1)
    if w > poly + 1:
        y = savgol_filter(y, w, poly)

    def line_sse(xs, ys):
        c = np.polyfit(xs, ys, 1)
        return float(((np.polyval(c, xs) - ys) ** 2).sum()), c[0]

    best = None
    for i in range(min_points, n - min_points):
        s1, k1 = line_sse(x[:i + 1], y[:i + 1])
        s2, k2 = line_sse(x[i:], y[i:])
        if best is None or s1 + s2 < best[0]:
            best = (s1 + s2, i, k1, k2)
    q = np.polyfit(x, y, 2)
    sse_q = float(((np.polyval(q, x) - y) ** 2).sum())
    sse2, i, k1, k2 = best
    gain = 1.0 - sse2 / sse_q if sse_q > 1e-12 else 0.0
    if gain < min_gain:
        return None
    return dict(disp=float(x[i]), force=float(y[i]), slope1=float(k1), slope2=float(k2),
                gain=float(gain))
