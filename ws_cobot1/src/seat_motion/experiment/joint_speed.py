"""
Print joint speeds from a /dsr01/joint_states bag (find where the arm whips).

Usage (after sourcing ROS):
    python3 joint_speed.py marking_result/joints_HHMMSS
"""
import datetime
import sys

import numpy as np
from rclpy.serialization import deserialize_message
import rosbag2_py
from sensor_msgs.msg import JointState

LIMIT = 15.0     # deg/s: report windows faster than this
STEP = 0.1       # s: speed is measured over this window


def load(uri):
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=uri, storage_id=''),
                rosbag2_py.ConverterOptions('', ''))
    times, joints = [], []
    while reader.has_next():
        _topic, data, t = reader.read_next()
        msg = deserialize_message(data, JointState)
        if len(msg.position) < 6:
            continue
        pos = dict(zip(msg.name, msg.position))
        times.append(t / 1e9)
        joints.append([np.degrees(pos[n]) for n in sorted(pos)[:6]])
    return np.array(times), np.array(joints)


def clock(t):
    return datetime.datetime.fromtimestamp(t).strftime('%H:%M:%S')


def main():
    t, q = load(sys.argv[1])
    print(f'{len(t)} samples, {len(t) / (t[-1] - t[0]):.1f} Hz')
    grid = np.arange(t[0], t[-1], STEP)
    qg = np.array([np.interp(grid, t, q[:, j]) for j in range(6)]).T
    v = np.diff(qg, axis=0) / STEP
    for j in range(6):
        k = np.argmax(np.abs(v[:, j]))
        print(f'J{j + 1}: max {abs(v[k, j]):6.1f} deg/s at {clock(grid[k])}'
              f'   range {q[:, j].min():7.1f} ~ {q[:, j].max():7.1f}')
    fast = np.any(np.abs(v) > LIMIT, axis=1)
    print(f'windows over {LIMIT:.0f} deg/s:')
    i = 0
    while i < len(fast):
        if not fast[i]:
            i += 1
            continue
        start = i
        while i < len(fast) and fast[i]:
            i += 1
        peak = np.abs(v[start:i]).max(axis=0)
        print(f'  {clock(grid[start])}~{clock(grid[i])}  peak {[round(p) for p in peak]}')


if __name__ == '__main__':
    main()
