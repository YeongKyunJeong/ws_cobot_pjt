#!/usr/bin/env python3
"""
Record lift weight calibration samples (motion_server grip_weight, 12-18).

The robot must already stand still at one lift pose (load_1, load_2 or unload)
with the cell's motion_server idle; this only calls its read-only service
/motion_server/sample_lift_fz (no motion, no gripper command) N times.

  ws_cobot1/tools/weight_calib.py empty 5      # empty gripper
  ws_cobot1/tools/weight_calib.py ref120 5     # the weighed 120 g sample
  ws_cobot1/tools/weight_calib.py report       # medians per pose + JSON to fill in
  ws_cobot1/tools/weight_calib.py write        # write grip_weight.json from the medians
  ws_cobot1/tools/weight_calib.py force-fault  # placeholder file: every lift check fails,
                                               # so Load / Unload stop at the lift pose

Every call is appended to $CELL_RUNS/weight_calib/calib.csv (default
~/ws_cobot_pjt/cell_runs, never git): time, label, pose, Fz N, ok, message.
report prints the spread per pose and label and the grip_weight.json values
(the medians); it does not write the calibration file.
"""
import csv
import datetime
import os
from pathlib import Path
import re
import statistics
import sys
import time

FOLDER = Path(os.environ.get('CELL_RUNS', Path.home() / 'ws_cobot_pjt' / 'cell_runs')) / \
    'weight_calib'
CSV = FOLDER / 'calib.csv'
HEADER = ['time', 'label', 'pose', 'fz_n', 'ok', 'message']
REPLY = re.compile(r'^(\S+) Fz ([-\d.]+) N$')


def sample(label, count):
    import rclpy
    from std_srvs.srv import Trigger
    rclpy.init()
    node = rclpy.create_node('weight_calib')
    cli = node.create_client(Trigger, '/motion_server/sample_lift_fz')
    try:
        if not cli.wait_for_service(timeout_sec=5.0):
            sys.exit('/motion_server/sample_lift_fz not found: is the cell up (same domain)?')
        FOLDER.mkdir(parents=True, exist_ok=True)
        new = not CSV.exists()
        with open(CSV, 'a', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            if new:
                w.writerow(HEADER)
            for i in range(count):
                fut = cli.call_async(Trigger.Request())
                rclpy.spin_until_future_complete(node, fut, timeout_sec=10.0)
                res = fut.result()
                msg = res.message if res else 'no reply'
                m = REPLY.match(msg) if res and res.success else None
                row = [datetime.datetime.now().isoformat(timespec='seconds'), label,
                       m.group(1) if m else '', m.group(2) if m else '', bool(m), msg]
                w.writerow(row)
                f.flush()
                print(f'{i + 1}/{count} {label}: {msg}')
                time.sleep(0.5)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


CAL = Path(os.environ.get('WEIGHT_CAL', Path.home() / '.ros_cobot_real' / 'grip_weight.json'))
POSES = ('load_1', 'load_2', 'unload')


def backup():
    if CAL.exists():
        old = CAL.with_name(f"{CAL.stem}_{datetime.datetime.now():%Y%m%d_%H%M%S}.json")
        CAL.rename(old)
        print(f'old file kept as {old}')


def force_fault():
    """
    A valid-looking calibration that makes every check fail (Fz - 1000 N is never
    120 g): the motion stops at the lift pose and stays there for sampling.
    """
    CAL.parent.mkdir(parents=True, exist_ok=True)
    backup()
    import json
    CAL.write_text(json.dumps({p: {'empty_n': 1000.0, 'ref120_n': 1001.0} for p in POSES},
                              indent=1))
    print(f'{CAL}: FORCE-FAULT placeholder (every lift check stops the cell). '
          'Run "write" when all poses are sampled.')


def write():
    import json
    values = report()
    missing = [p for p in POSES if set(values.get(p, {})) != {'empty_n', 'ref120_n'}]
    bad = [p for p in POSES if p not in missing and not
           0.8 <= abs(values[p]['ref120_n'] - values[p]['empty_n']) <= 1.55]
    if missing or bad:
        sys.exit(f'not written: missing {missing}, ref120 - empty out of 0.8-1.55 N {bad}')
    backup()
    CAL.write_text(json.dumps({p: values[p] for p in POSES}, indent=1))
    print(f'written {CAL}')


def report():
    rows = list(csv.DictReader(open(CSV, encoding='utf-8'))) if CSV.exists() else []
    by = {}
    for r in rows:
        if r['ok'] == 'True':
            by.setdefault((r['pose'], r['label']), []).append(float(r['fz_n']))
    if not by:
        sys.exit(f'no successful samples in {CSV}')
    out = {}
    for (pose, label), v in sorted(by.items()):
        med = statistics.median(v)
        spread = max(v) - min(v)
        print(f'{pose:7} {label:6} n {len(v):2}  median {med:.4f} N  range {spread:.4f} N')
        out.setdefault(pose, {})[f'{label}_n'] = round(med, 4)
    for pose, d in out.items():
        if 'empty_n' in d and 'ref120_n' in d:
            diff = d['ref120_n'] - d['empty_n']
            note = 'ok' if 0.8 <= abs(diff) <= 1.55 else 'OUT OF 0.8-1.55 N (rejected)'
            print(f'{pose:7} ref120 - empty = {diff:+.4f} N ({note}; 120 g = 1.177 N)')
    print('grip_weight.json values (medians):')
    print(out)
    return out


if __name__ == '__main__':
    if os.environ.get('ROS_DOMAIN_ID') == '77':
        sys.exit("ROS_DOMAIN_ID=77 is another team's. export ROS_DOMAIN_ID=52")
    if len(sys.argv) == 2 and sys.argv[1] == 'report':
        report()
    elif len(sys.argv) == 2 and sys.argv[1] == 'write':
        write()
    elif len(sys.argv) == 2 and sys.argv[1] == 'force-fault':
        force_fault()
    elif len(sys.argv) in (2, 3) and sys.argv[1] in ('empty', 'ref120'):
        sample(sys.argv[1], int(sys.argv[2]) if len(sys.argv) == 3 else 5)
    else:
        sys.exit(__doc__)
