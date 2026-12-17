"""Offline checks for RT frame pairing and asynchronous motion supervision."""

from concurrent.futures import Future
from time import monotonic
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from seat_inspection.dsr_driver import DsrDriver
from seat_inspection.parameters import DEFAULTS
from seat_inspection.rt_probe import ProbeStream


def test_rt_pairing_duplicate_and_clock_reset():
    stream = ProbeStream(Mock(), DEFAULTS)
    for raw in [(1., 170., 3.), (1., 123., 8.), (1.01, 169., 3.)]:
        stream.receive(SimpleNamespace(data=raw))
    assert stream.read() == (1., 170., 3.)
    assert stream.read() == (1.01, 169., 3.)
    stream.receive(SimpleNamespace(data=(0., 0., 0.)))
    with pytest.raises(RuntimeError, match='backwards'):
        stream.read()


def test_rt_old_or_missing_feedback():
    stream = ProbeStream(Mock(), DEFAULTS)
    stream.receive(SimpleNamespace(data=(1., 170., 4.)))
    with pytest.raises(TimeoutError, match='No fresh'):
        stream.read(fresh=True, timeout=0.)
    stream.frames.append((monotonic() - 1., 1.1, 160., 5.))
    with pytest.raises(RuntimeError, match='stale'):
        stream.read()
    stream.receive(SimpleNamespace(data=(2., float('nan'), 4.)))
    with pytest.raises(RuntimeError, match='invalid RT'):
        stream.read()


def test_probe_stop_does_not_wait_for_delayed_status():
    arm = Mock(settings=DEFAULTS, check_interrupt=None)
    delayed, idle = Future(), Future()
    idle.set_result(SimpleNamespace(success=True, status=0))
    client = Mock()
    client.call_async.side_effect = [delayed, idle]
    arm.clients = {'motion/check_motion': client}
    monitor = Mock()
    DsrDriver.monitor_probe(arm, monitor, lambda: monitor.call_count >= 2, monotonic() + 1.)
    arm.request.assert_called_once_with('motion/move_stop', stop_mode=2)
    assert delayed.cancelled()
    assert monitor.call_count == 3


def test_rt_latest_only_and_old_dds_message(monkeypatch):
    from rclpy.qos import ReliabilityPolicy
    node = Mock()
    stream = ProbeStream(node, DEFAULTS)
    qos = node.create_subscription.call_args.args[-1]
    assert qos.depth == 1 and qos.reliability == ReliabilityPolicy.BEST_EFFORT
    monkeypatch.setattr('seat_inspection.rt_probe.time_ns', lambda: 2000000000)
    stream.receive_dds(SimpleNamespace(data=[1., 172., 3.]), {'source_timestamp': 1000000000})
    assert not stream.frames and stream.discarded == 1
    stream.receive_dds(SimpleNamespace(data=[2., 171., 4.]),
                       SimpleNamespace(source_timestamp=1999000000))
    assert stream.read() == (2., 171., 4.)
