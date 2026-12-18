#!/usr/bin/env python3
"""
Turn one run's bag into tables for improving the process (cell_run.sh calls it).

    python3 ws_cobot1/tools/cell_report.py <run folder>

report/ (UTF-8 with BOM, opens in Excel):
  steps.csv    every step of every sheet: start, end, running and paused
               seconds, the fastest joint during it (deg/s), progress line
  actions.csv  every Action goal: start, end, seconds, result, and when each
               feedback stage was reached (s after start)
  sheets.csv   /inspection/result per sheet: grade, defect, marks, the 11 step
               times, cycle time, note
  alarms.csv   every alarm
  weight.csv   every lift weight check (motion_server grip_weight, 12-18): pose,
               grams and Fz from cell.log, and the RT frames of the stationary
               sample window just before it (n, Fz median/range, Z range)
  summary.md   grades, cycle times, per-step mean / max, failed goals, alarms
"""
import bisect
import csv
import datetime
import math
import os
import re
import statistics
import sys
from collections import defaultdict

import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

STATE = {0: 'READY', 1: 'RUNNING', 2: 'PAUSED', 3: 'ERROR', 4: 'ESTOP'}
GOAL = {1: 'ACCEPTED', 2: 'EXECUTING', 3: 'CANCELING', 4: 'SUCCEEDED', 5: 'CANCELED',
        6: 'ABORTED'}
GRADE = {0: 'PASS', 1: 'REWORK', 2: 'FAIL', 3: 'MANUAL'}
DEFECT = {0: 'NONE', 1: 'VOID', 2: 'SOFT', 3: 'HARD', 4: 'THICK', 5: 'THIN'}
SYMBOL = {0: 'X', 1: 'TRI', 2: 'O'}


def clock(ns):
    return datetime.datetime.fromtimestamp(ns / 1e9).strftime('%H:%M:%S.%f')[:-3]


def read(bag):
    reader = rosbag2_py.SequentialReader()
    storage = ''
    if not os.path.exists(os.path.join(bag, 'metadata.yaml')):
        # The recorder was killed before it wrote metadata.yaml (12-18 10:01 run):
        # open the one .mcap file directly.
        files = sorted(f for f in os.listdir(bag) if f.endswith('.mcap'))
        if len(files) == 1:
            bag, storage = os.path.join(bag, files[0]), 'mcap'
    reader.open(rosbag2_py.StorageOptions(uri=bag, storage_id=storage),
                rosbag2_py.ConverterOptions('cdr', 'cdr'))
    types = {t.name: t.type for t in reader.get_all_topics_and_types()}
    classes = {}
    while reader.has_next():
        topic, data, t = reader.read_next()
        if topic not in classes:
            try:
                classes[topic] = get_message(types[topic])
            except (AttributeError, ModuleNotFoundError, ValueError):
                classes[topic] = None
        if classes[topic] is not None:
            yield topic, deserialize_message(data, classes[topic]), t


def write(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def r(v, n=2):
    return '' if v is None or (isinstance(v, float) and math.isnan(v)) else round(v, n)


class Report:
    def __init__(self):
        self.steps = []          # dict per (item, step) segment
        self.cur = None
        self.goals = {}          # uuid -> dict
        self.sheets = []
        self.alarms = []
        self.last_q = {}         # publisher (joint names) -> (stamp, positions)

    def on_state(self, m, t):
        key = (m.item_id, m.step)
        if self.cur is None or self.cur['key'] != key:
            if self.cur is not None:
                self.cur['end'] = t
            self.cur = dict(key=key, item=m.item_id, slot=m.slot, step=m.step,
                            name=m.step_name, start=t, end=t, run=0.0, pause=0.0,
                            last=t, state=m.state, vmax=0.0, detail=m.detail)
            self.steps.append(self.cur)
        c = self.cur
        dt = (t - c['last']) / 1e9
        if c['state'] == 1:
            c['run'] += dt
        elif c['state'] == 2:
            c['pause'] += dt
        c.update(last=t, end=t, state=m.state, detail=m.detail or c['detail'])

    def on_joints(self, m, t):
        # Two publishers share the topic (robot 100 Hz, robot + RG2 10 Hz):
        # differentiate each one separately, on its own header stamps.
        key = tuple(m.name)
        q = {n: p for n, p in zip(m.name, m.position) if n.startswith('joint_')}
        stamp = m.header.stamp.sec + m.header.stamp.nanosec / 1e9
        last = self.last_q.get(key)
        self.last_q[key] = (stamp, q)
        if last is None or self.cur is None or not q:
            return
        dt = stamp - last[0]
        if dt < 0.005:
            return
        v = max(abs(math.remainder(q[n] - last[1][n], math.tau))     # J6 wraps at +-180
                for n in q if n in last[1]) / dt
        self.cur['vmax'] = max(self.cur['vmax'], math.degrees(v))

    def goal(self, action, uuid):
        g = self.goals.setdefault(bytes(uuid), dict(action=action, start=None, end=None,
                                                    result='', stages=[]))
        return g

    def on_status(self, action, m, t):
        for s in m.status_list:
            g = self.goal(action, s.goal_info.goal_id.uuid)
            if g['start'] is None:
                g['start'] = t
            if s.status in (4, 5, 6) and g['end'] is None:
                g['end'], g['result'] = t, GOAL[s.status]

    def on_feedback(self, action, m, t):
        g = self.goal(action, m.goal_id.uuid)
        if g['start'] is None:
            g['start'] = t
        f = m.feedback
        stage = getattr(f, 'stage', None)
        if stage is None:
            stage = f'mark {f.index}'
        if not g['stages'] or g['stages'][-1][0] != stage:
            g['stages'].append((stage, t))


WEIGHT_OK = re.compile(r'\[(\d+\.\d+)\] \[motion_server\]: (\S+) 인양 하중 ([-\d.]+) g '
                       r'\(Fz ([-\d.]+) N\)')
WEIGHT_BAD = re.compile(r'\[(\d+\.\d+)\] \[motion_server\]: 인양 하중 오류 \[(\S+)\] (.*)')
WINDOW_S = 0.55             # grip_weight: 10 frames 0.05 s apart, right before the log line


def weight_rows(run, rt):
    """Lift weight checks from cell.log plus the RT frames of their sample window."""
    rows = []
    try:
        log = open(os.path.join(run, 'cell.log'), encoding='utf-8', errors='replace')
    except OSError:
        return rows
    stamps = [f[0] for f in rt]
    with log:
        for line in log:
            ok, bad = WEIGHT_OK.search(line), WEIGHT_BAD.search(line)
            if not ok and not bad:
                continue
            t = float((ok or bad).group(1))
            lo, hi = bisect.bisect_left(stamps, t - WINDOW_S), bisect.bisect_right(stamps, t)
            w = rt[lo:hi]
            fz = [f[2] for f in w]
            z = [f[1] for f in w]
            stats = ([len(w), r(statistics.median(fz), 3), r(max(fz) - min(fz), 3),
                      r(max(z) - min(z), 3)] if w else [0, '', '', ''])
            if ok:
                rows.append([clock(t * 1e9), ok.group(2), 'PASS', ok.group(3), ok.group(4)]
                            + stats + [''])
            else:
                rows.append([clock(t * 1e9), bad.group(2), 'FAULT', '', ''] + stats
                            + [bad.group(3).strip()])
    return rows


def main(run):
    bag = os.path.join(run, 'bag')
    out = os.path.join(run, 'report')
    os.makedirs(out, exist_ok=True)
    rep = Report()
    rt = []
    for topic, m, t in read(bag):
        if topic == '/rt_topic/seat_probe':
            if len(m.data) == 3:
                rt.append(tuple(m.data))        # (stamp s, TCP Z mm, Fz N)
        elif topic == '/cell/state':
            rep.on_state(m, t)
        elif topic == '/dsr01/joint_states':
            rep.on_joints(m, t)
        elif topic == '/cell/alarm':
            rep.alarms.append((t, m))
        elif topic == '/inspection/result':
            rep.sheets.append((t, m))
        elif topic.endswith('/_action/status'):
            rep.on_status(topic[:-len('/_action/status')], m, t)
        elif topic.endswith('/_action/feedback'):
            rep.on_feedback(topic[:-len('/_action/feedback')], m, t)

    steps = [s for s in rep.steps if s['step'] != 0 or s['state'] != 0]
    write(os.path.join(out, 'steps.csv'),
          ['item', 'slot', 'step', 'name', 'start', 'end', 'running_s', 'paused_s',
           'max_joint_deg_s', 'last_state', 'detail'],
          [[s['item'], s['slot'], s['step'], s['name'], clock(s['start']), clock(s['end']),
            r(s['run']), r(s['pause']), r(s['vmax'], 1), STATE.get(s['state']), s['detail']]
           for s in steps])

    goals = sorted(rep.goals.values(), key=lambda g: g['start'] or 0)
    write(os.path.join(out, 'actions.csv'),
          ['action', 'start', 'end', 'seconds', 'result', 'stages (s after start)'],
          [[g['action'], clock(g['start']), clock(g['end']) if g['end'] else '',
            r((g['end'] - g['start']) / 1e9) if g['end'] else '', g['result'] or 'NO END',
            ' '.join(f"{st}@{(tt - g['start']) / 1e9:.1f}" for st, tt in g['stages'])]
           for g in goals if g['start']])

    write(os.path.join(out, 'sheets.csv'),
          ['time', 'item', 'grade', 'defect', 'x_mm', 'y_mm', 'marks', 'cycle_s']
          + [f'step{i}_s' for i in range(1, 12)] + ['note'],
          [[clock(t), m.item_id, GRADE.get(m.grade, m.grade), DEFECT.get(m.defect_type),
            r(m.defect_x_mm, 1), r(m.defect_y_mm, 1),
            ' '.join(f"{SYMBOL.get(k.symbol)}({k.x_mm:.0f},{k.y_mm:.0f})"
                     f"{'' if k.drawn == 1 else '-skipped' if k.drawn == 2 else '-pending'}"
                     for k in m.marks),
            r(m.cycle_time_s, 1)] + [r(v, 1) for v in m.step_times] + [m.note]
           for t, m in rep.sheets])

    write(os.path.join(out, 'alarms.csv'), ['time', 'item', 'level', 'code', 'message'],
          [[clock(t), m.item_id, ('INFO', 'WARN', 'ERROR')[m.level] if m.level < 3 else m.level,
            m.code, m.message] for t, m in rep.alarms])

    rt.sort()
    weights = weight_rows(run, rt)
    write(os.path.join(out, 'weight.csv'),
          ['time', 'pose', 'result', 'grams', 'fz_n (log)', 'rt_frames', 'rt_fz_median_n',
           'rt_fz_range_n', 'rt_z_range_mm', 'fault'], weights)

    lines = [f'# Run {os.path.basename(run.rstrip(os.sep))}', '']
    grades = defaultdict(int)
    for _, m in rep.sheets:
        grades[GRADE.get(m.grade, m.grade)] += 1
    cycles = [m.cycle_time_s for _, m in rep.sheets if m.cycle_time_s > 0]
    counts = ', '.join(f'{k} {v}' for k, v in grades.items()) or 'none finished'
    lines.append(f'- sheets: {len(rep.sheets)} ({counts})')
    if cycles:
        lines.append(f'- cycle s: mean {statistics.mean(cycles):.1f}, max {max(cycles):.1f}')
    lines += ['', '| step | name | n | mean running s | max running s | paused s | max joint deg/s |',
              '|---|---|---|---|---|---|---|']
    by = defaultdict(list)
    for s in steps:
        if s['step']:
            by[(s['step'], s['name'])].append(s)
    for (step, name), ss in sorted(by.items()):
        run_s = [s['run'] for s in ss]
        lines.append(f"| {step} | {name} | {len(ss)} | {statistics.mean(run_s):.1f} | "
                     f"{max(run_s):.1f} | {sum(s['pause'] for s in ss):.1f} | "
                     f"{max(s['vmax'] for s in ss):.1f} |")
    bad = [g for g in goals if g['start'] and g['result'] != 'SUCCEEDED']
    lines += ['', f'- action goals: {len(goals)}, not succeeded: {len(bad)}']
    lines += [f"  - {clock(g['start'])} {g['action']} {g['result'] or 'NO END'}" for g in bad]
    lines += [f'- lift weight checks: {len(weights)} '
              f"(fault {sum(w[2] == 'FAULT' for w in weights)}), see weight.csv"]
    lines += [f'  - {w[0]} {w[1]} {w[2]} {w[3]} g {w[9]}' for w in weights]
    lines += ['', '- inspection judge per sheet (scans/*_judge.json):']
    scans = os.path.join(run, 'scans')
    for name in sorted(os.listdir(scans)) if os.path.isdir(scans) else []:
        if not name.endswith('_judge.json'):
            continue
        try:
            import json
            j = json.load(open(os.path.join(scans, name), encoding='utf-8'))
            raw = json.load(open(os.path.join(scans, name.replace('_judge', '')),
                                 encoding='utf-8'))
            tc, ts = j.get('top_curve') or {}, j.get('top_score') or {}
            lines.append(
                f"  - {name}: {GRADE.get(j['grade'], j['grade'])}, voids {len(j['voids'])}, "
                f"max curve {tc.get('value')}% {tc.get('points')} / {j['thresholds']['curve_pct']}"
                f", max score {ts.get('value')} {ts.get('points')} / "
                f"{j['thresholds']['pair_z']}, scan {raw.get('total_s', 0):.0f} s, "
                f"{len(raw.get('points', []))} points")
        except (OSError, ValueError, KeyError) as exc:
            lines.append(f'  - {name}: unreadable ({exc})')
    lines += [f'- alarms: {len(rep.alarms)}']
    lines += [f'  - {clock(t)} {m.code} {m.message}' for t, m in rep.alarms]
    with open(os.path.join(out, 'summary.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
