"""Offline regression tests. No robot, service calls or motion commands."""

import csv
import json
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


def config(**overrides):
    path = Path(__file__).resolve().parents[1] / 'config' / 'seat_scan.yaml'
    params = yaml.safe_load(path.read_text())['/**']['ros__parameters']
    params.update(execute=True, board_z_mm=300.0)
    params.update(overrides)

    def declare(name, default):
        return SimpleNamespace(value=params.get(name, default))

    return read_settings(SimpleNamespace(declare_parameter=declare))


class FakeDriver:
    """Supply sampled (BASE Z, force) without running ROS."""

    def __init__(self, samples=((360., 2.), (358., 4.), (354., 8.), (350., 12.))):
        self.samples = samples
        self.force = 0.
        self.homed = self.aborted = False

    def wait_until_ready(self):
        pass

    def move_to_scan_start(self, target, **kwargs):
        self.pose = target.copy()

    def force_z(self):
        return self.force

    def position(self):
        return self.pose.copy()

    def move(self, target, *, monitor, probe=False, stop_when=None):
        if not probe:
            self.pose = target.copy()
            self.force = 0.
            monitor()
            return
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
    assert len(points) == 27 and all(p['target_pose'][2] == 374.2 for p in points)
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
    assert (point['read_base_z_mm'], point['depth_mm'], point['force_n']) == (355, 5, 7)
    assert point['contact_z_mm'] is None
    with pytest.raises(ValueError, match='board_z_mm'):
        to_measure_point(point)


@pytest.mark.parametrize('target', [2., 20., float('nan')])
def test_invalid_force(target):
    with pytest.raises(ValueError):
        config(target_force_n=target)


@pytest.mark.parametrize('samples,status', [
    ([(334., 0.)], 'NO_CONTACT'),
    ([(360., 2.), (358., 3.), (345., 5.)], 'TARGET_NOT_REACHED'),
])
def test_invalid_point_stops_scan(samples, status):
    settings = config()
    points = measurement_points(settings)
    assert not run_scan(FakeDriver(samples), settings, points)
    assert points[0]['status'] == status and not to_measure_point(points[0]).ok
    assert points[1]['status'] == 'NOT_MEASURED'


def test_force_limit_stops_before_notification():
    settings = config()
    driver = FakeDriver([(360., 20.)])
    events = []
    with pytest.raises(ForceLimitError):
        run_scan(driver, settings, measurement_points(settings),
                 on_point=lambda p: events.append((driver.aborted, p['status'], p['ok'])))
    assert events == [(True, 'FORCE_LIMIT', False)]
    assert not driver.homed


def test_curve_message():
    point = new_point([335., 0., 374.], item_id=2, kind=MeasurePoint.CURVE, zone=1)
    point.update(status='OK', ok=True, contact_z_mm=60., depth_mm=2., force_n=6.,
                 samples=[{'depth_mm': 0., 'force_n': 2.}, {'depth_mm': 2., 'force_n': 6.}])
    msg = to_measure_point(point)
    assert (msg.point_idx, msg.zone) == (-1, 1)
    assert list(msg.curve_disp_mm) == [0., 2.] and list(msg.curve_f_n) == [2., 6.]


@pytest.mark.parametrize('complete', [True, False])
def test_standalone_outputs(tmp_path, monkeypatch, complete):
    settings = config(output_dir=str(tmp_path))
    driver = FakeDriver() if complete else FakeDriver([(334., 0.)])
    monkeypatch.setattr('seat_inspection.scan.DsrDriver', lambda *_: driver)
    node = SimpleNamespace(get_logger=lambda: SimpleNamespace(info=lambda _: None),
                           get_clock=lambda: SimpleNamespace(now=lambda: SimpleNamespace(
                               nanoseconds=1000000000)))
    points = measurement_points(settings)
    if complete:
        save_scan(node, settings, points)
    else:
        with pytest.raises(RuntimeError, match='NO_CONTACT'):
            save_scan(node, settings, points)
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
        assert float(rows[0]['contact_base_z_mm']) == 360.
        assert float(rows[0]['contact_z_mm']) == 60.


def test_preview_never_moves():
    settings = config(execute=False)
    with pytest.raises(ValueError, match='Motion disabled'):
        run_scan(None, settings, measurement_points(settings))


def test_invalid_height_and_single_sample_jump():
    for settings, driver, status in [
        (config(board_z_mm=362.), FakeDriver(), 'INVALID_HEIGHT'),
        (config(), FakeDriver([(361., 0.), (360., 11.)]), 'INVALID_DEPTH'),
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


def test_check9_after_press27(tmp_path, monkeypatch):
    ref = tmp_path / 'good.json'
    ref.write_text(json.dumps({'mean_n_per_mm': 1., 'count': 54, 'spread_pct': 1.,
                               'contact_force_n': 2., 'target_force_n': 10.}))
    settings = config(stiffness_reference_file=str(ref))
    events = []

    def stroke(driver, settings, point, zero, hover):
        x, y = point['x_mm'], point['y_mm']
        assert driver.pose == hover
        assert hover[:2] == [x, y] and hover[2] == 394.2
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
    json.dumps(result, allow_nan=False)
