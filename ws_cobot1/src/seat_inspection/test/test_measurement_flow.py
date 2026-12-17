"""Offline regression tests. No robot, service calls or motion commands."""

import csv
import json
from math import isnan
from pathlib import Path
from types import SimpleNamespace

import pytest
from rclpy.serialization import deserialize_message, serialize_message
from seat_inspection.measurement import ForceLimitError
from seat_inspection.point_data import new_point, to_measure_point
from seat_inspection.scan import measurement_points, run_scan, save_scan
from seat_inspection.settings import read_settings
from seat_interfaces.msg import MeasurePoint
import yaml


@pytest.fixture(autouse=True)
def skip_probe_delay(monkeypatch):
    monkeypatch.setattr('seat_inspection.measurement.sleep', lambda _: None)


def config(*, use_yaml=False, **overrides):
    path = Path(__file__).resolve().parents[1] / 'config' / 'seat_scan.yaml'
    params = yaml.safe_load(path.read_text())['/**']['ros__parameters']
    params.update(execute=True, board_z_mm=100.0)
    if not use_yaml:
        # Retain the original 2–10 N fixtures as coverage for historical settings.
        params.update(contact_force_n=2., target_force_n=10., probe_max_force_n=20.,
                      max_compliance_depth_mm=15., descent_depth_mm=40.)
    params.update(overrides)

    def declare(name, default):
        return SimpleNamespace(value=params.get(name, default))

    return read_settings(SimpleNamespace(declare_parameter=declare))


class FakeDriver:
    """Supply sampled (BASE Z, force) without running ROS."""

    def __init__(self, samples=((160., 2.), (158., 4.), (154., 8.), (150., 12.))):
        self.samples = samples
        self.force = 0.
        self.homed = self.aborted = False
        self.stamp = 0.
        self.probe_stream = SimpleNamespace(topic='/rt_topic/seat_probe', read=self.read_rt)

    def read_rt(self, *, fresh=False):
        self.stamp += .01
        return self.stamp, self.pose[2], self.force_z()

    def wait_until_ready(self):
        pass

    def move_to_scan_start(self, target, **kwargs):
        self.pose = target.copy()

    def force_z(self):
        return self.force

    def position(self):
        return self.pose.copy()

    def move(self, target, *, monitor, probe=False, stop_when=None, on_probe_start=None):
        if not probe:
            self.pose = target.copy()
            self.force = 0.
            monitor()
            return
        if on_probe_start:
            on_probe_start(self.position())
        for self.pose[2], self.force in self.samples:
            monitor()
            if stop_when():
                break

    def enable_compliance(self, monitor):
        monitor()

    def disable_compliance(self):
        pass

    def return_to_user_home(self):
        self.homed = True

    def abort(self):
        self.aborted = True


def test_grid_and_message():
    settings = config()
    points = measurement_points(settings, item_id=42)
    assert len(points) == 27 and all(p['target_pose'][2] == 174.7 for p in points)
    driver = FakeDriver()
    messages = []
    assert run_scan(driver, settings, points,
                    on_point=lambda p: messages.append(to_measure_point(p)))
    assert not driver.homed
    assert [m.point_idx for m in messages] == list(range(1, 28))
    assert [p['point_idx'] for p in points if p['group'] == 'EDGE'] == [
        1, 2, 3, 4, 5, 10, 14, 19, 23, 24, 25, 26, 27]
    assert [(m.x_mm, m.y_mm) for m in messages] == [
        (335 + 30 * (r % 2) + 60 * c, -97.5 + r * 48)
        for r in range(6) for c in range(5 - r % 2)]
    msg = deserialize_message(serialize_message(messages[0]), MeasurePoint)
    assert (msg.item_id, msg.contact_z_mm, msg.depth_mm, msg.force_n) == (42, 60, 8, 10)
    assert not msg.curve_f_n and not msg.curve_disp_mm


def test_custom_target_no_board():
    settings = config(target_force_n=7., board_z_mm=None)
    point = measurement_points(settings)[0]
    assert run_scan(FakeDriver(), settings, [point])
    assert (point['read_base_z_mm'], point['depth_mm'], point['force_n']) == (155, 5, 7)
    assert point['contact_z_mm'] is None
    with pytest.raises(ValueError, match='board_z_mm'):
        to_measure_point(point)


@pytest.mark.parametrize('target', [2., 20., float('nan')])
def test_invalid_force(target):
    with pytest.raises(ValueError):
        config(target_force_n=target)


@pytest.mark.parametrize('samples,status', [
    ([(134.7, 0.)], 'NO_CONTACT'),
    ([(160., 2.), (158., 3.), (145., 5.)], 'TARGET_NOT_REACHED'),
])
def test_invalid_point_stops_scan(samples, status):
    settings = config()
    points = measurement_points(settings)
    assert not run_scan(FakeDriver(samples), settings, points)
    assert points[0]['status'] == status and not to_measure_point(points[0]).ok
    assert points[1]['status'] == 'NOT_MEASURED'


def test_force_limit_stops_before_notification():
    settings = config()
    driver = FakeDriver([(160., 20.)])
    events = []
    with pytest.raises(ForceLimitError):
        run_scan(driver, settings, measurement_points(settings),
                 on_point=lambda p: events.append((driver.aborted, p['status'], p['ok'])))
    assert events == [(True, 'FORCE_LIMIT', False)]
    assert not driver.homed


def test_curve_message():
    point = new_point([335., 0., 174.7], item_id=2, kind=MeasurePoint.CURVE, zone=1)
    point.update(status='OK', ok=True, contact_z_mm=60., depth_mm=2., force_n=6.,
                 samples=[{'depth_mm': 0., 'force_n': 2.}, {'depth_mm': 2., 'force_n': 6.}])
    msg = to_measure_point(point)
    assert (msg.point_idx, msg.zone) == (-1, 1)
    assert list(msg.curve_disp_mm) == [0., 2.] and list(msg.curve_f_n) == [2., 6.]


def test_stiffness_pct_message():
    point = new_point([335., 0., 174.7], item_id=2, kind=MeasurePoint.CHECK9, zone=1)
    point.update(status='OK', ok=True, contact_z_mm=60., depth_mm=2., force_n=6.)
    assert isnan(to_measure_point(point).stiffness_pct)        # not known yet: NaN, not 0
    point['physical_loss_pct'] = {'late_k': 12.5}                   # 12.5 % softer
    assert to_measure_point(point).stiffness_pct == -12.5
    point['physical_loss_pct'] = {'late_k': None}
    assert isnan(to_measure_point(point).stiffness_pct)
    point['relative_stiffness_pct'] = 8.0                           # indenter reference
    assert to_measure_point(point).stiffness_pct == 8.0


@pytest.mark.parametrize('complete', [True, False])
def test_standalone_outputs(tmp_path, monkeypatch, complete):
    settings = config(output_dir=str(tmp_path))
    driver = FakeDriver() if complete else FakeDriver([(134.7, 0.)])
    monkeypatch.setattr('seat_inspection.scan.DsrDriver', lambda *_: driver)
    received, live = [], []

    def publisher(kind, topic, qos):
        assert kind is MeasurePoint
        if topic == '/inspection/live':         # stroke in progress for the HMI
            assert qos.depth == 1 and qos.reliability.name == 'BEST_EFFORT'
            return SimpleNamespace(publish=live.append)
        assert topic == '/inspection/point'
        assert qos.depth == 50 and qos.reliability.name == 'RELIABLE'
        return SimpleNamespace(publish=received.append)

    node = SimpleNamespace(create_publisher=publisher,
                           get_logger=lambda: SimpleNamespace(info=lambda _: None),
                           get_clock=lambda: SimpleNamespace(now=lambda: SimpleNamespace(
                               nanoseconds=1000000000)))
    points = measurement_points(settings)
    if complete:
        save_scan(node, settings, points)
    else:
        with pytest.raises(RuntimeError, match='NO_CONTACT'):
            save_scan(node, settings, points)
    assert len(received) == (27 if complete else 1)
    assert received[-1].ok == complete
    assert live and not any(m.ok for m in live)                 # live is never a result
    assert all(isnan(m.contact_z_mm) and isnan(m.stiffness_pct) for m in live)
    if complete:                                                # every point shows live
        assert {m.point_idx for m in live} == set(range(1, 28))
    assert driver.homed == complete
    result = json.loads(next(tmp_path.glob('*.json')).read_text())
    assert result['status'] == ('COMPLETE' if complete else 'INCOMPLETE')
    assert next(tmp_path.glob('*.png')).stat().st_size > 0
    with next(tmp_path.glob('*.csv')).open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 27
    if complete:
        assert result['analysis']['stiffness_map'] is None
        assert rows[0]['stiffness_status'] == 'REFERENCE_REQUIRED'
        assert float(rows[0]['stiffness_n_per_mm']) == 1.
        assert float(rows[0]['contact_base_z_mm']) == 160.
        assert float(rows[0]['contact_z_mm']) == 60.


def test_preview_never_moves():
    settings = config(execute=False)
    with pytest.raises(ValueError, match='Motion disabled'):
        run_scan(None, settings, measurement_points(settings))


def test_invalid_height_and_single_sample_jump():
    for settings, driver, status in [
        (config(board_z_mm=162.), FakeDriver(), 'INVALID_HEIGHT'),
        (config(), FakeDriver([(161., 0.), (160., 11.)]), 'INVALID_DEPTH'),
    ]:
        points = measurement_points(settings)
        assert not run_scan(driver, settings, points)
        assert points[0]['status'] == status
        assert not to_measure_point(points[0]).ok


def test_interrupt_aborts_before_next_point():
    class InterruptedDriver(FakeDriver):
        def enable_compliance(self, monitor):
            raise InterruptedError('Cancelled')

    driver = InterruptedDriver()
    settings = config()
    points = measurement_points(settings)
    with pytest.raises(InterruptedError):
        run_scan(driver, settings, points)
    assert driver.aborted and not driver.homed
    assert points[0]['status'] == 'ABORTED'
    assert points[1]['status'] == 'NOT_MEASURED'


def test_failed_point_is_pressed_once_more():
    class FlakyDriver(FakeDriver):
        fails = 1

        def enable_compliance(self, monitor):
            if self.fails:
                self.fails -= 1
                raise TimeoutError('No fresh RT data')
            monitor()

    settings = config()
    settings['point_retries'] = 1
    points = measurement_points(settings)
    logs = []
    driver = FlakyDriver()
    assert run_scan(driver, settings, points, log=logs.append)
    assert driver.aborted and points[0]['status'] == 'OK'
    assert points[0]['retry_errors'] == ['No fresh RT data']
    assert len(logs) == 1 and '다시 누름' in logs[0]

    driver = FlakyDriver()
    driver.fails = 2
    points = measurement_points(settings)
    with pytest.raises(TimeoutError):
        run_scan(driver, settings, points)
    assert points[0]['status'] == 'ABORTED'


def test_no_retry_after_a_force_limit_or_a_stop():
    class StopDriver(FakeDriver):
        def __init__(self, error, stop=None):
            super().__init__()
            self.error, self.check_interrupt = error, stop

        def enable_compliance(self, monitor):
            raise self.error

    settings = config()
    settings['point_retries'] = 1
    points = measurement_points(settings)
    with pytest.raises(ForceLimitError):
        run_scan(StopDriver(ForceLimitError('limit')), settings, points)
    assert points[0]['status'] == 'FORCE_LIMIT' and 'retry_errors' not in points[0]

    def stop():
        raise InterruptedError('paused')

    points = measurement_points(settings)
    with pytest.raises(InterruptedError, match='paused'):
        run_scan(StopDriver(RuntimeError('x'), stop), settings, points)
    assert 'retry_errors' not in points[0]


def test_check9_after_press27(tmp_path, monkeypatch):
    ref = tmp_path / 'good.json'
    ref.write_text(json.dumps({'mean_n_per_mm': 1., 'count': 54, 'spread_pct': 1.,
                               'contact_force_n': 2., 'target_force_n': 10.}))
    settings = config(stiffness_reference_file=str(ref))
    events = []

    def stroke(driver, settings, point, zero, hover):
        x, y = point['x_mm'], point['y_mm']
        assert driver.pose == hover
        assert point['target_pose'][2] == 174.7
        assert hover[:2] == [x, y] and hover[2] == 174.7
        k = {(455., -1.5): .75, (515., -1.5): .7, (475., -1.5): .6}.get((x, y), 1.)
        point.update(ok=True, status='OK', force_n=10., depth_mm=8 / k, contact_z_mm=60.)

    monkeypatch.setattr('seat_inspection.scan.measure_point', stroke)
    result = {}
    driver = FakeDriver()
    assert run_scan(driver, settings, measurement_points(settings, 42),
                    on_point=events.append, result=result)
    assert len(events) == 27 + 16
    assert len(result['analysis']['stiffness_map']) == 27
    assert [r['parent_idx'] for r in result['check9_regions']] == [12, 13]
    assert len({(p['x_mm'], p['y_mm']) for p in events}) == len(events)
    for point in result['check9_points']:
        assert point['item_id'] == 42 and point['point_idx'] == -1
        assert point['kind'] == MeasurePoint.CHECK9
        assert point['zone'] == point['parent_idx']
    json.dumps(result, allow_nan=False)


def test_uncalibrated_live_points(tmp_path, monkeypatch):
    from unittest.mock import Mock

    settings = config(item_id=37, board_z_mm=None, output_dir=str(tmp_path))
    node = Mock()
    driver = FakeDriver()
    points = measurement_points(settings)
    received = []

    def receive(msg):
        assert not driver.homed and msg.item_id == 37 and msg.ok
        assert msg.point_idx == len(received) + 1
        if msg.point_idx < 27:
            assert points[msg.point_idx]['status'] == 'NOT_MEASURED'
        wire = deserialize_message(serialize_message(msg), MeasurePoint)
        # no board_z_mm: thickness relative to the first point (the fake sheet is flat)
        assert wire.contact_z_mm == 0. and wire.force_n == 10. and wire.depth_mm == 8.
        received.append(wire)

    point_pub = Mock()
    point_pub.publish.side_effect = receive
    node.create_publisher.side_effect = (
        lambda kind, topic, qos: point_pub if topic == '/inspection/point' else Mock())
    monkeypatch.setattr('seat_inspection.scan.write_results', Mock())
    save_scan(node, settings, points, driver=driver)
    assert len(received) == 27


def test_horizontal_transfer_at_measurement_height():
    settings = config()
    points = measurement_points(settings)
    driver = FakeDriver()
    moves = []
    move = driver.move

    def record(target, **kwargs):
        if not kwargs.get('probe'):
            moves.append((driver.position(), target.copy()))
        move(target, **kwargs)

    driver.move = record
    assert run_scan(driver, settings, points)
    assert len(moves) == 27 + 26
    for index, (before, after) in enumerate(moves):
        assert after[2] == 174.7
        if index % 2:
            assert before[2] == after[2] and before[:2] != after[:2]
        else:
            assert before[2] < after[2] and before[:2] == after[:2]


def test_zero_is_local_to_each_point_after_compliance():
    settings = config()
    points = measurement_points(settings)[:2]
    driver = FakeDriver()
    driver.force = 5.
    offsets = iter([5., 8.])

    def enable(monitor):
        driver.force = offset = next(offsets)
        monitor()
        driver.samples = [(z, offset + load) for z, load in
                          [(174., 0.), (160., 2.), (158., 4.), (154., 8.), (150., 12.)]]

    driver.enable_compliance = enable
    assert run_scan(driver, settings, points)
    assert [p['baseline_fz_n'] for p in points] == [5., 8.]
    for point in points:
        assert point['samples'][0]['force_n'] == 0.
        assert point['contact_base_z_mm'] == 160.
        assert point['depth_mm'] == 8.


def test_interpolate_both_crossings_after_false_contact():
    settings = config()
    point = measurement_points(settings)[0]
    driver = FakeDriver([(163., 0.), (162., 2.2), (161., 1.5), (160., 2.5),
                         (159., 3.), (153., 9.), (152., 11.)])
    assert run_scan(driver, settings, [point])
    assert point['contact_base_z_mm'] == 160.5
    assert point['samples'][4]['depth_mm'] == 0.5
    assert point['read_base_z_mm'] == 152.5
    assert point['depth_mm'] == 8.
    assert to_measure_point(point).contact_z_mm == 60.5


def test_no_extrapolation_when_crossing_above_start():
    settings = config()
    point = measurement_points(settings)[0]
    driver = FakeDriver([(175., 2.3), (174., 2.4), (173., 3.)])
    with pytest.raises(RuntimeError, match='Missing sample below contact'):
        run_scan(driver, settings, [point])
    assert driver.aborted and not point['ok']


def test_point_five_uses_first_descent_and_never_rezeros():
    settings = config()
    point = measurement_points(settings)[4]
    driver = FakeDriver([(176., 4.6), (175.8, 4.6), (175.6, 4.6), (175., 4.6),
                         (174., 4.6), (161., 6.1), (160., 7.1), (153., 14.1), (152., 15.1)])
    driver.force = 5.1
    reads = []

    def enable(monitor):
        driver.force = 3.117
        monitor()
        driver.pose[2] = 176.218
        driver.force = 3.555
        driver.force_z = lambda: reads.append(driver.force) or driver.force

    driver.enable_compliance = enable
    assert run_scan(driver, settings, [point])
    assert reads[:2] == [3.555, 4.6]
    assert point['command_fz_n'] == 3.555
    assert point['baseline_fz_n'] == 4.6
    assert point['baseline_z_mm'] == 176.
    assert point['samples'][1]['phase'] == 'descent_start'
    for sample in point['samples'][1:]:
        assert sample['force_n'] == abs(sample['force_z_raw_n'] - 4.6)
    assert point['depth_mm'] == pytest.approx(8.)


def test_wait_then_take_last_force_once_per_point(monkeypatch):
    settings = config()
    driver = FakeDriver()
    points = measurement_points(settings)[:2]
    events = []

    def enable(monitor):
        driver.force = 2.
        monitor()
        events.append('compliance')

    def wait(seconds):
        events.append(seconds)
        driver.force = 4.5
        driver.samples = [(160., 6.5), (158., 8.5), (154., 12.5), (150., 16.5)]

    driver.enable_compliance = enable
    monkeypatch.setattr('seat_inspection.measurement.sleep', wait)
    assert run_scan(driver, settings, points)
    assert events == ['compliance', 1., 'compliance', 1.]
    for point in points:
        assert point['baseline_fz_n'] == 4.5
        assert point['samples'][0]['force_n'] == 0.
        assert point['depth_mm'] == 8.


def test_initial_rise_then_actual_descent():
    settings = config()
    point = measurement_points(settings)[0]
    # Observed startup followed by synthetic compression samples.
    driver = FakeDriver([(176.081, 3.139), (176.136, 3.141), (176.124, 4.574),
                         (176.049, 4.574), (175.891, 5.259), (174.686, 5.497),
                         (174.495, 5.443), (170., 6.074), (169., 7.074),
                         (162., 14.074), (161., 15.074)])
    driver.force = 3.139

    def enable(monitor):
        driver.pose[2] = 176.072
        monitor()

    driver.enable_compliance = enable
    assert run_scan(driver, settings, [point])
    assert point['baseline_z_mm'] == 176.124
    assert point['baseline_fz_n'] == 4.574
    assert point['samples'][6]['force_n'] == pytest.approx(.923)
    assert point['depth_mm'] == pytest.approx(8.)


def test_yaml_probe_thresholds_and_message():
    from seat_inspection.stiffness import point_stiffness
    settings = config(use_yaml=True)
    point = measurement_points(settings)[0]
    driver = FakeDriver([(166., 7.), (164., 9.), (149., 24.), (147., 26.)])
    assert run_scan(driver, settings, [point])
    assert (point['contact_base_z_mm'], point['read_base_z_mm']) == (165., 148.)
    msg = to_measure_point(point)
    assert (msg.depth_mm, msg.force_n) == (17., 25.)
    assert point_stiffness(point, settings['contact_force_n'])[0] == 1.


def test_yaml_probe_stop_separate_from_transfer():
    settings = config(use_yaml=True)
    assert settings['max_force_n'] == 20.
    assert settings['probe_max_force_n'] == 30.
    driver = FakeDriver([(166., 7.), (164., 9.), (158., 30.)])
    with pytest.raises(ForceLimitError):
        run_scan(driver, settings, measurement_points(settings))
    assert driver.aborted


@pytest.mark.parametrize('contact_z,stop_z', [(165., 135.), (135., 109.7)])
def test_yaml_first_depth_limit_wins(contact_z, stop_z):
    settings = config(use_yaml=True)
    assert settings['max_compliance_depth_mm'] == 30.
    assert settings['descent_depth_mm'] == 65.
    point = measurement_points(settings)[0]
    driver = FakeDriver([(contact_z, 8.), (contact_z - 1., 9.), (stop_z, 14.),
                         (stop_z - 1., 15.)])
    assert not run_scan(driver, settings, [point])
    assert point['status'] == 'TARGET_NOT_REACHED'
    assert point['samples'][-1]['z_mm'] == stop_z


@pytest.mark.parametrize('peak, expected', [(False, [12, 13, 7, 21]), (True, [12, 7, 21])])
def test_direct_check9_no_cap_and_post_check_skip(monkeypatch, peak, expected):
    settings = config(use_yaml=True)
    settings.update(gripper_scan=True, height_slope_x=0.)
    calls = []
    result = {}

    def stroke(driver, settings, point, zero, hover):
        xy = tuple(hover[:2])
        assert xy not in calls
        calls.append(xy)
        k = {12: .7, 13: .75, 7: .8, 21: .81}.get(point['point_idx'], 1.)
        if peak and xy == (485., -1.5):
            k = .6
        point.update(ok=True, status='OK', force_n=25., depth_mm=17 / k,
                     samples=[dict(z_mm=z, force_z_raw_n=4 + max(0, 165-z)*k)
                              for z in range(173, 120, -1)])

    monkeypatch.setattr('seat_inspection.scan.measure_point', stroke)
    assert run_scan(FakeDriver(), settings, measurement_points(settings), result=result)
    assert [p['point_idx'] for p in result['analysis']['suspects']] == [12, 13, 7, 21]
    assert [r['parent_idx'] for r in result['check9_regions']] == expected
    assert (485., 22.5) in calls and (425., -25.5) in calls
    assert [v['point_idx'] for v in result['analysis']['skipped_candidates']] == (
        [13] if peak else [])
    for p in result['check9_points']:
        assert p['zone'] == p['parent_idx'] and p['tool'] == MeasurePoint.FINGER
        assert p['kind'] == MeasurePoint.CHECK9
    json.dumps(result, allow_nan=False)


def test_on_start_comes_before_each_finished_point():
    settings = config()
    points = measurement_points(settings, item_id=42)[:3]
    events = []
    assert run_scan(FakeDriver(), settings, points,
                    on_start=lambda p: events.append(('start', p['point_idx'])),
                    on_point=lambda p: events.append(('done', p['point_idx'])))
    assert events == [(e, i) for i in (1, 2, 3) for e in ('start', 'done')]


def test_on_start_and_on_sample_work_together():
    settings = config()
    points = measurement_points(settings, item_id=42)[:2]
    events = []
    assert run_scan(FakeDriver(), settings, points,
                    on_start=lambda p: events.append(('start', p['point_idx'])),
                    on_sample=lambda p, s: events.append(('live', p['point_idx'])),
                    on_point=lambda p: events.append(('done', p['point_idx'])))
    assert list(dict.fromkeys(events)) == [
        (e, i) for i in (1, 2) for e in ('start', 'live', 'done')]
