"""설정·좌표·격자·CSV 기록. ROS 없이 동작한다."""
import csv
import datetime as _dt
import math
import os
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / 'config.yaml'
POSES_PATH = HERE / 'poses.yaml'
DATA_ROOT = HERE / 'data'

COLUMNS = ['time', 'test_id', 'tool', 'trial', 'point_id',
           'x_mm', 'y_mm', 'z_mm', 'fz_n', 'phase', 'note']

# 각 교시 좌표가 무엇인지 (teach --list 에서 보여줌)
POSE_HELP = {
    'sponge_origin': '스펀지 원점: ㄱ자 가이드 모서리, 그리퍼 끝이 스펀지 윗면에 막 닿은 자세',
    'sponge_xcorner': '스펀지 x변 끝: 원점에서 스펀지 x변(가이드 한쪽 변)을 따라간 반대쪽 꼭짓점 윗면. '
                      '찍으면 스펀지 회전각을 이걸로 계산 (지금 배치: 가장 −x, +y 꼭짓점)',
    'board_a': '도마 기준점 ⓐ 작업대 위 (끝이 표면에 막 닿은 자세)',
    'home': '대기 자세',
    'input_slot_above': '투입대 칸 위 (칸 확인 시작점)',
    'input_grasp_above': '투입대 스펀지 집기 위',
    'input_grasp': '투입대 스펀지 집기 자세',
    'transfer_via': '운반 중간점 (눕히며 손목 회전)',
    'bed_place_above': '검사대 내려놓기 위',
    'bed_place': '검사대 내려놓기 시작: 스펀지 바닥이 도마에 닿기 직전 (여기서 천천히 내려가 5N 감지 시 놓음)',
    'push_x_start': '정렬: 가이드 반대쪽 X 변 바깥, 옆면 높이 (+X 로 밀어 가이드에 붙임)',
    'push_y_start': '정렬: 가이드 반대쪽 Y 변 바깥, 옆면 높이 (+Y 로 밀어 가이드에 붙임)',
    'edge_x_probe': '정렬 후 가이드 반대쪽 X 변 바깥, 옆면 높이 (+X 방향으로 짚음)',
    'edge_y_probe': '정렬 후 가이드 반대쪽 Y 변 바깥, 옆면 높이 (+Y 방향으로 짚음)',
    'eject_push_start': '배출: 밀어내기 시작',
    'eject_push_end': '배출: 밀어내기 끝',
    'eject_grasp': '배출: 모서리 잡기 자세',
    'sort_1': '분류대 1칸 위', 'sort_2': '분류대 2칸 위', 'sort_3': '분류대 3칸 위',
}

# --dry-run 에서 교시 전이라도 경로를 볼 수 있게 쓰는 예시 좌표 (실제 로봇에는 절대 안 씀)
DEMO_POSES = {
    'sponge_origin': [400.0, -150.0, 160.0, 0.0, 180.0, 0.0],
    'board_a': [300.0, 250.0, 100.0, 0.0, 180.0, 0.0],
    'home': [400.0, 0.0, 400.0, 0.0, 180.0, 0.0],
    'input_slot_above': [250.0, -400.0, 300.0, 0.0, 180.0, 0.0],
    'input_grasp_above': [250.0, -400.0, 300.0, 0.0, 180.0, 0.0],
    'input_grasp': [250.0, -400.0, 250.0, 0.0, 180.0, 0.0],
    'transfer_via': [350.0, -250.0, 350.0, 0.0, 180.0, 0.0],
    'bed_place_above': [550.0, 0.0, 250.0, 0.0, 180.0, 0.0],
    'bed_place': [550.0, 0.0, 165.0, 0.0, 180.0, 0.0],
    'push_x_start': [380.0, 0.0, 130.0, 0.0, 180.0, 0.0],
    'push_y_start': [550.0, -170.0, 130.0, 0.0, 180.0, 0.0],
    'edge_x_probe': [380.0, -50.0, 130.0, 0.0, 180.0, 0.0],
    'edge_y_probe': [450.0, -170.0, 130.0, 0.0, 180.0, 0.0],
    'eject_push_start': [380.0, 0.0, 130.0, 0.0, 180.0, 0.0],
    'eject_push_end': [450.0, 0.0, 130.0, 0.0, 180.0, 0.0],
    'eject_grasp': [700.0, 0.0, 140.0, 0.0, 180.0, 0.0],
    'sort_1': [300.0, 400.0, 250.0, 0.0, 180.0, 0.0],
    'sort_2': [450.0, 400.0, 250.0, 0.0, 180.0, 0.0],
    'sort_3': [600.0, 400.0, 250.0, 0.0, 180.0, 0.0],
}


def load_config(path=CONFIG_PATH):
    with open(path, encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_poses(path=POSES_PATH, demo=False):
    poses = {}
    if Path(path).exists():
        with open(path, encoding='utf-8') as f:
            poses = yaml.safe_load(f) or {}
    if demo:
        for k, v in DEMO_POSES.items():
            if poses.get(k) is None:
                poses[k] = list(v)
    return poses


def save_pose(name, pose, path=POSES_PATH):
    poses = load_poses(path)
    poses[name] = [round(float(v), 3) for v in pose]
    header = ('# teach 명령이 자동으로 쓰는 파일. [x, y, z, a, b, c] (베이스 기준, mm·deg)\n'
              '# 비어 있는(null) 좌표는 python3 day1.py teach <이름> 으로 채운다.\n')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(header)
        yaml.safe_dump(dict(sorted(poses.items())), f, allow_unicode=True,
                       default_flow_style=None, sort_keys=False)


def require_poses(poses, names):
    missing = [n for n in names if poses.get(n) is None]
    if missing:
        lines = '\n'.join(f'  - {n}: {POSE_HELP.get(n, "")}' for n in missing)
        raise SystemExit(f'교시가 안 된 좌표가 있습니다. 먼저 teach 하세요:\n{lines}')


# ---------------------------------------------------------------- 좌표·격자
def grid27():
    """엇갈림 27점 [(id, x, y)] (스펀지 원점 기준 mm)."""
    rows_y = [30, 78, 126, 174, 222, 270]
    pts = []
    for r, y in enumerate(rows_y):
        xs = [30, 90, 150, 210, 270] if r % 2 == 0 else [60, 120, 180, 240]
        for x in xs:
            pts.append((f'P{len(pts) + 1:02d}', float(x), float(y)))
    return pts


def serpentine(points):
    """줄마다 방향을 바꿔 이동 거리를 줄인 순서."""
    rows = {}
    for p in points:
        rows.setdefault(p[2], []).append(p)
    out = []
    for i, y in enumerate(sorted(rows)):
        row = sorted(rows[y], key=lambda p: p[1], reverse=(i % 2 == 1))
        out.extend(row)
    return out


def sponge_yaw(cfg, poses):
    """스펀지 x축의 베이스 기준 각도(rad). sponge_xcorner 가 있으면 두 꼭짓점으로 계산, 없으면 config."""
    o, xc = poses.get('sponge_origin'), poses.get('sponge_xcorner')
    if o and xc and math.hypot(xc[0] - o[0], xc[1] - o[1]) > 50:
        return math.atan2(xc[1] - o[1], xc[0] - o[0])
    return math.radians(cfg['sponge'].get('yaw_deg', 0.0))


def sponge_report(cfg, poses):
    """스펀지 배치 확인용 문자열 줄들."""
    o, xc = poses.get('sponge_origin'), poses.get('sponge_xcorner')
    if not o:
        return ['  sponge_origin 없음']
    size = cfg['sponge']['size']
    out = []
    if xc:
        L = math.hypot(xc[0] - o[0], xc[1] - o[1])
        out.append(f'  스펀지 회전각 {math.degrees(sponge_yaw(cfg, poses)):.2f}° (두 꼭짓점으로 계산, '
                   f'config yaw_deg={cfg["sponge"].get("yaw_deg", 0.0):g}°)')
        flag = '' if abs(L - size) <= 10 else f'  ⚠️ 스펀지 한 변 {size}mm 와 차이 큼. 꼭짓점을 확인하세요.'
        out.append(f'  x변 길이 {L:.1f}mm (기대 {size}), 윗면 높이 차 {xc[2] - o[2]:+.2f}mm{flag}')
    else:
        out.append(f'  스펀지 회전각 {cfg["sponge"].get("yaw_deg", 0.0):g}° (config 값. '
                   'sponge_xcorner 를 찍으면 실제 각도로 계산)')
    for name, (sx, sy) in (('원점', (0, 0)), ('x변 끝', (size, 0)), ('반대 꼭짓점', (size, size)),
                           ('y변 끝', (0, size))):
        b = sponge_to_base(cfg, poses, sx, sy)
        out.append(f'    {name:6s} ({sx:3.0f},{sy:3.0f}) → 베이스 x={b[0]:7.1f} y={b[1]:7.1f}')
    return out


def sponge_to_base(cfg, poses, x, y, z=None):
    """스펀지 좌표 (x, y) → 베이스 자세 [X, Y, Z, A, B, C]. z 미지정이면 원점 z(윗면)."""
    o = poses['sponge_origin']
    yaw = sponge_yaw(cfg, poses)
    bx = o[0] + x * math.cos(yaw) - y * math.sin(yaw)
    by = o[1] + x * math.sin(yaw) + y * math.cos(yaw)
    return [bx, by, o[2] if z is None else z, o[3], o[4], o[5]]


def base_to_sponge(cfg, poses, bx, by):
    o = poses['sponge_origin']
    yaw = sponge_yaw(cfg, poses)
    dx, dy = bx - o[0], by - o[1]
    return (dx * math.cos(yaw) + dy * math.sin(yaw),
            -dx * math.sin(yaw) + dy * math.cos(yaw))


def offset_xy(xy, dist, deg):
    a = math.radians(deg)
    return [xy[0] + dist * math.cos(a), xy[1] + dist * math.sin(a)]


def with_z(pose, z):
    return [pose[0], pose[1], z, pose[3], pose[4], pose[5]]


# ---------------------------------------------------------------- 기록
def parse_note(note):
    """'a=1.2;b=x' → {'a': 1.2, 'b': 'x'}"""
    out = {}
    for part in (note or '').split(';'):
        if '=' in part:
            k, v = part.split('=', 1)
            try:
                out[k.strip()] = float(v)
            except ValueError:
                out[k.strip()] = v.strip()
    return out


def make_note(**kw):
    parts = []
    for k, v in kw.items():
        if v is None:
            continue
        parts.append(f'{k}={v:.4f}' if isinstance(v, float) else f'{k}={v}')
    return ';'.join(parts)


class CsvLogger:
    """모든 시험이 같은 CSV 형식으로 저장. 첫 줄에 메타(기록 주기 등)를 남긴다.

    주기는 끝나야 알 수 있어서 행을 모아 두었다가 close() 때 한 번에 쓴다.
    close() 는 Ctrl+C·오류에서도 불리므로 데이터가 남는다.
    """

    def __init__(self, test_id, tool, dry_run=False, root=None, meta=None):
        root = Path(root) if root else DATA_ROOT
        now = _dt.datetime.now()
        folder = root / ('dryrun' if dry_run else now.strftime('%Y-%m-%d'))
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder / f'{test_id}_{now.strftime("%H%M%S")}.csv'
        self.test_id, self.tool = test_id, tool
        self.rows = []
        self.meta = dict(meta or {})
        self.meta.update(test_id=test_id, tool=tool, dry_run=dry_run,
                         started=now.isoformat(timespec='seconds'))
        self._sample_times = []
        self.closed = False

    def log(self, t, trial, point_id, x, y, z, fz, phase, note=''):
        self.rows.append([f'{t:.4f}', self.test_id, self.tool, trial, point_id,
                          _fmt(x), _fmt(y), _fmt(z), _fmt(fz), phase, note])
        if phase in ('approach', 'load', 'hold', 'unload', 'push', 'curve'):
            self._sample_times.append(t)

    def sample_hz(self):
        ts = self._sample_times
        if len(ts) < 2:
            return None
        dts = [b - a for a, b in zip(ts, ts[1:]) if 0 < b - a < 1.0]
        return round(1.0 / (sum(dts) / len(dts)), 1) if dts else None

    def close(self):
        if self.closed:
            return self.path
        self.closed = True
        self.meta['sample_hz'] = self.sample_hz()
        self.meta['rows'] = len(self.rows)
        with open(self.path, 'w', newline='', encoding='utf-8') as f:
            f.write('# ' + ' '.join(f'{k}={v}' for k, v in self.meta.items()) + '\n')
            w = csv.writer(f)
            w.writerow(COLUMNS)
            w.writerows(self.rows)
        return self.path


def _fmt(v):
    if v is None or v == '':
        return ''
    if isinstance(v, float):
        return f'{v:.4f}'
    return v


def read_csv(path):
    """(meta dict, rows list[dict]). 숫자 컬럼은 float 로 변환."""
    meta = {}
    with open(path, encoding='utf-8') as f:
        first = f.readline()
        if first.startswith('#'):
            for tok in first[1:].split():
                if '=' in tok:
                    k, v = tok.split('=', 1)
                    meta[k] = v
        else:
            f.seek(0)
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ('time', 'x_mm', 'y_mm', 'z_mm', 'fz_n'):
            r[k] = float(r[k]) if r.get(k) not in (None, '') else None
        r['note_d'] = parse_note(r.get('note'))
    return meta, rows


def ensure_dir(p):
    os.makedirs(p, exist_ok=True)
    return p
