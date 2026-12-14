"""ROS·로봇 없이 도는 시험.  실행: cd experiments/day1 && python3 -m pytest -q"""
import math
import random
import types

import numpy as np
import pytest

from algo import boundary_search, estimate_k, find_knee, fit_circle
from common import CsvLogger, grid27, load_config, load_poses, read_csv, serpentine
from report import build_report
from robot import FakeRobot, SafetyError
import trials


# ---------------------------------------------------------------- 격자
def test_grid27_layout():
    pts = grid27()
    assert len(pts) == 27
    assert len({p[0] for p in pts}) == 27
    ys = sorted({p[2] for p in pts})
    assert ys == [30, 78, 126, 174, 222, 270]
    assert sorted(serpentine(pts)) == sorted(pts)


# ---------------------------------------------------------------- 원 맞춤·경계 탐색
def test_fit_circle_recovers_center_and_radius():
    rng = random.Random(1)
    cx, cy, r = 90.0, 126.0, 12.5
    pts = [(cx + r * math.cos(a) + rng.gauss(0, 0.2), cy + r * math.sin(a) + rng.gauss(0, 0.2))
           for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    ex, ey, er = fit_circle(pts)
    assert math.hypot(ex - cx, ey - cy) < 0.5
    assert abs(er - r) < 0.5


@pytest.mark.parametrize('true_c,true_r,start', [
    ((90.0, 126.0), 12.5, (90.0, 126.0)),      # 중심에서 시작
    ((195.0, 200.0), 10.0, (199.0, 197.0)),    # 확인 점이 중심에서 5mm 벗어남
])
def test_boundary_search_on_synthetic_void(true_c, true_r, start):
    def rate(x, y):   # 기공 안 30% 더 깊음, 밖 0 (+잡음 없음)
        return 0.30 if math.hypot(x - true_c[0], y - true_c[1]) <= true_r else 0.0

    res = boundary_search(rate, start, r_max=40, n_bisect=5)
    assert res['ok']
    assert math.hypot(res['center'][0] - true_c[0], res['center'][1] - true_c[1]) < 3.0
    assert abs(res['two_r'] - 2 * true_r) < 3.0
    assert len(res['probes']) == 1 + 4 * 5


def test_boundary_search_rejects_flat_center():
    res = boundary_search(lambda x, y: 0.0, (100, 100))
    assert not res['ok']


def test_estimate_k():
    assert estimate_k([(35.0, 25.0), (31.0, 20.0)]) == pytest.approx(10.5)
    assert estimate_k([]) == 0.0


# ---------------------------------------------------------------- 꺾임점
def _knee_curve(knee=12.0, k1=0.4, k2=1.5, n=200, noise=0.05, seed=0):
    rng = np.random.default_rng(seed)
    d = np.linspace(0, 25, n)
    f = np.where(d < knee, k1 * d, k1 * knee + k2 * (d - knee))
    return d, f + rng.normal(0, noise, n)


def test_find_knee_recovers_breakpoint():
    d, f = _knee_curve(knee=12.0)
    k = find_knee(d, f)
    assert k is not None
    assert abs(k['disp'] - 12.0) < 0.8
    assert k['slope2'] > k['slope1']


def test_find_knee_none_on_smooth_curve():
    d = np.linspace(0, 25, 200)
    f = 0.6 * d + 0.01 * d * d + np.random.default_rng(0).normal(0, 0.05, 200)
    assert find_knee(d, f) is None


def test_find_knee_none_on_noise_only():
    d = np.linspace(0, 25, 200)
    f = 0.6 * d + np.random.default_rng(3).normal(0, 0.5, 200)
    assert find_knee(d, f) is None


# ---------------------------------------------------------------- 가짜 로봇으로 시험 → 보고서
def _ctx(tmp_path, cmd, **args):
    cfg = load_config()
    poses = load_poses(demo=True)
    robot = FakeRobot(cfg, poses, verbose=False)
    log = CsvLogger(cmd, 'finger', dry_run=True, root=tmp_path)
    ns = types.SimpleNamespace(cmd=cmd, dry_run=True, yes=True, n=None, **args)
    ctx = types.SimpleNamespace(robot=robot, cfg=cfg, poses=poses, log=log, args=ns,
                                ask=lambda *a, **k: None)
    return ctx


def test_t16_dry_run_to_report(tmp_path):
    ctx = _ctx(tmp_path, 't16_repeat')
    ctx.args.n = 4
    trials.t16_repeat(ctx)
    path = ctx.log.close()
    meta, rows = read_csv(path)
    assert meta['test_id'] == 't16_repeat'
    assert float(meta['sample_hz']) > 10
    res = [r for r in rows if r['phase'] == 'result']
    assert len(res) == 4
    assert all(10 < r['note_d']['depth'] < 25 for r in res)
    report, decide = build_report(path.parent)
    assert report.exists()
    assert any(d[0] == '같은 점 CV' for d in decide)


def test_force_limit_stops_press(tmp_path):
    ctx = _ctx(tmp_path, 't16_repeat')
    ctx.cfg['press']['target_n'] = 35.0      # 상한 30N 보다 큼
    with pytest.raises(SafetyError):
        trials.t16_repeat(ctx)


def test_z_floor_blocks_low_moves(tmp_path):
    ctx = _ctx(tmp_path, 't16_repeat')
    p = list(ctx.poses['board_c'])
    p[2] = ctx.robot.z_floor - 10       # 저장된 좌표와 상관없이 하한 아래
    with pytest.raises(SafetyError):
        ctx.robot.move(p)
