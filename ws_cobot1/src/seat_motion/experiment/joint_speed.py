"""
Print joint speeds from a /dsr01/joint_states bag (find where the arm whips).

Usage (after sourcing ROS):
    python3 joint_speed.py marking_result/joints_HHMMSS
"""
import sys, datetime, numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from sensor_msgs.msg import JointState
r = rosbag2_py.SequentialReader()
r.open(rosbag2_py.StorageOptions(uri=sys.argv[1], storage_id=''), rosbag2_py.ConverterOptions('', ''))
T, Q = [], []
while r.has_next():
    topic, data, t = r.read_next()
    m = deserialize_message(data, JointState)
    if len(m.position) < 6: continue
    d = dict(zip(m.name, m.position))
    names = sorted(d)[:6]
    T.append(t / 1e9); Q.append([np.degrees(d[n]) for n in names])
T = np.array(T); Q = np.array(Q)
print('joints', names, 'samples', len(T), 'rate', round(len(T) / (T[-1] - T[0]), 1), 'Hz')
# velocity over 0.1 s windows
dt = 0.1; tt = np.arange(T[0], T[-1], dt); Qi = np.array([np.interp(tt, T, Q[:, j]) for j in range(6)]).T
V = np.diff(Qi, axis=0) / dt
loc = lambda s: datetime.datetime.fromtimestamp(s).strftime('%H:%M:%S')
for j in range(6):
    k = np.argmax(np.abs(V[:, j]))
    print(f'J{j+1}: max {abs(V[k, j]):6.1f} deg/s at {loc(tt[k])}   range {Q[:, j].min():7.1f} ~ {Q[:, j].max():7.1f}')
mask = np.any(np.abs(V) > 15, axis=1)
print('segments over 15 deg/s:')
i = 0
while i < len(mask):
    if mask[i]:
        j0 = i
        while i < len(mask) and mask[i]: i += 1
        seg = np.abs(V[j0:i]).max(axis=0)
        print(f'  {loc(tt[j0])}~{loc(tt[i])}  peak per joint {[round(v) for v in seg]}')
    i += 1
