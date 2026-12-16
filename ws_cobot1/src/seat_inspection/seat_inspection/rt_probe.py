"""Receive paired BASE Z and Fz samples from the Doosan RT output stream."""

from collections import deque
from math import isfinite
from threading import Condition
from time import monotonic, time_ns

import rclpy
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import Float64MultiArray


class ProbeStream:
    """Keep controller timestamps intact and reject stale or reordered feedback."""

    def __init__(self, node, settings):
        self.node = node
        self.topic = settings['probe_rt_topic']
        self.timeout = settings['probe_rt_timeout_s']
        self.frames = deque(maxlen=settings['probe_rt_queue_size'])
        self.changed = Condition()
        self.last_stamp = None
        self.error = None
        self.last_arrival = None
        self.discarded = 0
        # DDS must never replay a queue of old feedback after an executor stall.
        # The separate Python queue retains samples received during a service call.
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.subscription = node.create_subscription(
            Float64MultiArray, self.topic, self.receive_dds, qos)

    def receive_dds(self, message, info):
        """Use the local ROS publisher clock, independent of the robot clock."""
        source = (info.get('source_timestamp') if isinstance(info, dict)
                  else getattr(info, 'source_timestamp', None))
        age = max(0., (time_ns() - source) / 1e9) if source else 0.
        if age > self.timeout:
            self.discarded += 1
            return
        self.receive(message, age=age)

    def receive(self, message, *, age=0.):
        """Deduplicate identical controller snapshots without comparing sensor values."""
        with self.changed:
            fields = message.data
            if len(fields) != 3 or not all(map(isfinite, fields)) or fields[0] < 0:
                self.error = 'invalid RT frame'
            elif self.last_stamp is not None and fields[0] < self.last_stamp:
                self.error = 'controller time went backwards'
            elif fields[0] != self.last_stamp:
                self.last_stamp = fields[0]
                self.last_arrival = monotonic() - age
                self.frames.append((self.last_arrival, *fields))
            self.changed.notify_all()

    def read(self, *, fresh=False, timeout=None):
        """Read one new frame. At stroke start discard all pre-command history."""
        deadline = monotonic() + (self.timeout if timeout is None else timeout)
        with self.changed:
            if fresh:
                self.frames.clear()
        while True:
            with self.changed:
                if self.error:
                    raise RuntimeError(f'{self.topic}: {self.error}')
                if self.frames:
                    arrival, stamp, z, force = self.frames.popleft()
                    if monotonic() - arrival > self.timeout:
                        raise RuntimeError(f'{self.topic}: stale RT data')
                    return stamp, z, force
                remaining = deadline - monotonic()
                if remaining <= 0:
                    gap = (None if self.last_arrival is None
                           else round(monotonic() - self.last_arrival, 3))
                    raise TimeoutError(f'No fresh RT data on {self.topic}: gap={gap}s, '
                                       f'last_stamp={self.last_stamp}, stale={self.discarded}')
                if self.node.executor is not None:
                    self.changed.wait(remaining)
                    continue
            # Standalone seat_measurement has no background executor.
            rclpy.spin_once(self.node, timeout_sec=remaining)
