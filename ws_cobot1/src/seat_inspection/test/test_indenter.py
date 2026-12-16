"""Exercise the pickup sequence offline using synthetic poses and loads."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from seat_inspection.indenter import pick_indenter, POSES, return_indenter, SCALARS
from seat_inspection.inspection_node import run_cycle
from seat_inspection.measurement import ForceLimitError
from seat_motion.gripper import Gripper


@pytest.fixture
def params():
    return {
        'execute': True, 'force_test': False,
        'pickup_home_pose': [0., 0., 200., 10., 20., 30.],
        'indenter_pose': [20., 40., 50.],
        'indenter_grip_width_mm': 30., 'probe_velocity_mm_s': 2.5,
        'seating_target_n': 0.6, 'seating_limit_n': 1.2,
        'seating_travel_mm': 0.5, 'seating_velocity_mm_s': 0.2, 'seating_timeout_s': 1.,
    }


class Arm:
    """Record call order and simulate the holder resisting the seating motion."""

    def __init__(self, settings):
        self.pose = settings['pickup_home_pose'].copy()
        self.actions = []
        self.load = 0.
        self.contact = 0.7
        self.compliance_active = False

    def wait_until_ready(self):
        pass

    def request(self, path):
        assert path == 'motion/check_motion'
        return SimpleNamespace(status=0)

    def position(self):
        return self.pose.copy()

    def force_z(self):
        return self.load

    def move(self, pose, *, monitor, probe=False, stop_when=None, speed_limit=None):
        monitor()
        self.actions.append(('move', pose.copy(), probe, speed_limit))
        if self.compliance_active:
            self.load = self.contact
            monitor()
            if stop_when():
                return
        self.pose = pose.copy()
        monitor()

    def enable_compliance(self, monitor):
        self.actions.append('enable')
        self.compliance_active = True
        monitor()

    def disable_compliance(self):
        self.actions.append('disable')
        self.compliance_active = False

    def abort(self):
        self.actions.append('abort')
        if self.compliance_active:
            self.disable_compliance()


def test_sequence(params):
    arm = Arm(params)
    grip = Mock(spec=Gripper)
    grip.open_full.side_effect = lambda: arm.actions.append('open')
    grip.move.side_effect = lambda width: arm.actions.append(('close', width))
    pick_indenter(arm, grip, params, stage=arm.actions.append)
    assert arm.actions == [
        'indenter_pick', ('move', [0., 0., 250., 10., 20., 30.], False, None),
        ('move', [20., 40., 250., 10., 20., 30.], False, None),
        'open', ('move', [20., 40., 50., 10., 20., 30.], True, None), ('close', 30.),
        'level', 'enable', ('move', [20., 40., 49.5, 10., 20., 30.], True, 0.2), 'disable',
    ]


@pytest.mark.parametrize('name', POSES + SCALARS)
def test_untaught(params, name):
    params[name] = None
    arm, grip = Mock(), Mock(spec=Gripper)
    with pytest.raises(ValueError, match=name):
        pick_indenter(arm, grip, params)
    assert not arm.mock_calls and not grip.mock_calls


@pytest.mark.parametrize('changes', [
    {'execute': False}, {'force_test': True}, {'seating_limit_n': 20.},
    {'seating_travel_mm': 10.}, {'seating_target_n': 1.2}, {'indenter_grip_width_mm': 111.},
    {'seating_velocity_mm_s': float('nan')}, {'seating_timeout_s': -1.},
])
def test_invalid_limits(params, changes):
    arm, grip = Mock(), Mock(spec=Gripper)
    with pytest.raises(ValueError):
        pick_indenter(arm, grip, {**params, **changes})
    assert not arm.mock_calls and not grip.mock_calls


def test_not_home(params):
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose[0] += 10.
    with pytest.raises(RuntimeError, match='home'):
        pick_indenter(arm, grip, params)
    assert not arm.actions
    grip.open_full.assert_not_called()


@pytest.mark.parametrize('load,error', [(0., RuntimeError), (1.2, ForceLimitError)])
def test_missed_or_excessive_load(params, load, error):
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.contact = load
    with pytest.raises(error):
        pick_indenter(arm, grip, params)
    assert arm.actions[-2:] == ['abort', 'disable']
    grip.open_full.assert_called_once()
    grip.move.assert_called_once()


def test_close_failure(params):
    arm, grip = Arm(params), Mock(spec=Gripper)
    grip.move.side_effect = RuntimeError('RG2 error')
    with pytest.raises(RuntimeError, match='RG2'):
        pick_indenter(arm, grip, params)
    assert arm.actions[-1] == 'abort'
    assert 'enable' not in arm.actions


def test_seating_timeout(params, monkeypatch):
    arm, grip = Arm(params), Mock(spec=Gripper)
    clock = iter([0., 2.])
    monkeypatch.setattr('seat_inspection.indenter.monotonic', lambda: next(clock))
    with pytest.raises(TimeoutError):
        pick_indenter(arm, grip, params)
    assert arm.actions[-2:] == ['abort', 'disable']


def test_transfer_after_seating(params):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 374.2, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)
    pick_indenter(arm, grip, params)
    moves = arm.actions[arm.actions.index('disable') + 1:]
    assert [move[1][:3] for move in moves] == [
        [20., 40., 250.], [20., 40., 443.], [335., -97.5, 443.], [335., -97.5, 443.],
        [335., -97.5, 394.2], [335., -97.5, 374.2]]
    assert all(move[1][3:] == params['pickup_home_pose'][3:] for move in moves[:3])
    assert moves[3][1][3:] == params['start_pose'][3:]
    assert [move[2] for move in moves] == [False, False, False, False, True, True]
    assert arm.pose == params['start_pose']
    grip.open_full.assert_called_once()
    grip.move.assert_called_once()


@pytest.mark.parametrize('both,clearance', [(True, 443.), (False, 394.)])
def test_invalid_transfer_before_pickup(params, both, clearance):
    params.update(pickup_to_start=True, pickup_only=both, transfer_z_mm=clearance,
                  start_pose=[335., -97.5, 374.2, 47.85, 179.97, -132.18])
    arm, grip = Mock(), Mock(spec=Gripper)
    with pytest.raises(ValueError):
        pick_indenter(arm, grip, params)
    assert not arm.mock_calls and not grip.mock_calls


def test_transfer_load_aborts_without_opening(params):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 374.2, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)

    def overload():
        arm.compliance_active = False
        arm.load = params['seating_limit_n']

    arm.disable_compliance = overload
    with pytest.raises(ForceLimitError):
        pick_indenter(arm, grip, params)
    assert arm.actions[-1] == 'abort'
    assert arm.pose[:3] == params['indenter_pose']
    grip.open_full.assert_called_once()


@pytest.mark.parametrize('home_z', [214.81, 249.42, 300.])
def test_actual_home_orientation_and_holder_clearance(params, home_z):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 374.2, 47.85, 179.97, -132.18],
                  indenter_pose=[471.19, 251.95, 49.42, 99., 88., 77.])
    params['pickup_home_pose'][2] = home_z
    arm = Arm(params)
    arm.pose[3] += 0.1
    home = arm.pose.copy()
    pick_indenter(arm, Mock(spec=Gripper), params)
    poses = [a[1] for a in arm.actions if a[0] == 'move']
    above = [471.19, 251.95, 249.42] + home[3:]
    grasp = [471.19, 251.95, 49.42] + home[3:]
    i = poses.index(grasp)
    if home_z == 249.42:
        assert i == 1
    assert poses[i - 1] == above
    assert poses[i + 2] == above
    assert all(p[3:] == home[3:] for p in poses[:i + 4])
    for prev, curr in zip([home] + poses, poses[:i + 4]):
        if prev[:2] != curr[:2]:
            assert prev[2] == curr[2] >= 249.42
    assert poses[-1] == params['start_pose']


def test_stop_on_holder_drift(params):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 374.2, 47.85, 179.97, -132.18])
    arm = Arm(params)
    disable = arm.disable_compliance

    def drift():
        disable()
        arm.pose[0] += 5.

    arm.disable_compliance = drift
    with pytest.raises(RuntimeError, match='at holder'):
        pick_indenter(arm, Mock(spec=Gripper), params)
    assert arm.actions[-2:] == ['disable', 'abort']


@pytest.fixture
def cycle(params):
    params.update(pickup_scan_return=True, transfer_z_mm=443., travel_velocity_mm_s=65.,
                  return_descent_mm_s=15., return_final_mm_s=5.,
                  indenter_pose=[471.19, 251.95, 49.42],
                  start_pose=[335., -97.5, 374.2, 47.85, 179.97, -132.18])
    return params


def test_return_release_sequence(cycle):
    arm, grip = Arm(cycle), Mock(spec=Gripper)
    home = arm.position()
    home[3] += .1
    arm.pose = [545., 142.5, 394.2, 47.85, 179.97, -132.18]
    grip.open_full.side_effect = lambda: arm.actions.append('open')
    return_indenter(arm, grip, cycle, home, arm.position())
    abc = home[3:]
    above = [471.19, 251.95, 249.42] + abc
    assert arm.actions == [
        ('move', [545., 142.5, 443., 47.85, 179.97, -132.18], False, None),
        ('move', [545., 142.5, 443.] + abc, False, None),
        ('move', [471.19, 251.95, 443.] + abc, False, None),
        ('move', above, False, 15.),
        ('move', [471.19, 251.95, 59.42] + abc, False, 15.),
        ('move', [471.19, 251.95, 49.42] + abc, False, 5.),
        'open', ('move', above, False, 15.),
    ]


@pytest.mark.parametrize('fault', ['moving', 'missed_release', 'overload', 'open_failed'])
def test_return_faults(cycle, fault):
    arm, grip = Arm(cycle), Mock(spec=Gripper)
    home = arm.position()
    arm.pose = [545., 142.5, 394.2, 47.85, 179.97, -132.18]

    def status(path):
        moving = fault == 'moving' and arm.pose[2] == 59.42
        if arm.pose[2] == 49.42:
            if fault == 'missed_release':
                arm.pose[2] += 3.
            if fault == 'overload':
                arm.load = cycle['seating_limit_n']
        return SimpleNamespace(status=int(moving))

    arm.request = status
    if fault == 'open_failed':
        grip.open_full.side_effect = RuntimeError('RG2 failure')
    with pytest.raises(RuntimeError):
        return_indenter(arm, grip, cycle, home, arm.position())
    assert arm.actions[-1] == 'abort'
    if fault == 'open_failed':
        assert arm.pose[2] == 49.42
    else:
        grip.open_full.assert_not_called()
    if fault == 'moving':
        assert arm.pose[2] == 59.42


@pytest.mark.parametrize('speed', [0., 15., 16., float('nan')])
def test_bad_return_speed_before_pickup(cycle, speed):
    cycle['return_final_mm_s'] = speed
    arm, grip = Arm(cycle), Mock(spec=Gripper)
    with pytest.raises(ValueError):
        pick_indenter(arm, grip, cycle)
    assert not arm.actions and not grip.mock_calls


@pytest.mark.parametrize('complete', [True, False])
def test_full_cycle_uses_last_check9_hover(cycle, tmp_path, monkeypatch, complete):
    cycle.update(count_x=5, count_y=6, spacing_x_mm=60., spacing_y_mm=48.,
                 output_dir=str(tmp_path))
    arm, grip = Arm(cycle), Mock(spec=Gripper)
    node = Mock()
    node.get_clock.return_value.now.return_value.nanoseconds = 1_000_000_000
    grip.open_full.side_effect = lambda: arm.actions.append('open')

    def scan(driver, settings, points, *, result, **kwargs):
        assert driver is arm and arm.position()[:3] == [335., -97.5, 394.2]
        assert len(points) == 27
        pose = [475., -1.5] + settings['start_pose'][2:]
        result['check9_points'] = [{'target_pose': pose}]
        driver.pose = pose.copy()
        driver.pose[2] += 20.
        driver.actions.append('scan')
        return complete

    monkeypatch.setattr('seat_inspection.scan.run_scan', scan)
    monkeypatch.setattr('seat_inspection.scan.write_results', Mock())
    if complete:
        run_cycle(node, arm, grip, cycle)
        assert arm.pose == [471.19, 251.95, 249.42, 10., 20., 30.]
        assert arm.actions[arm.actions.index('scan') + 1][1][:3] == [475., -1.5, 443.]
        assert grip.open_full.call_count == 2
    else:
        with pytest.raises(RuntimeError, match='NOT_MEASURED'):
            run_cycle(node, arm, grip, cycle)
        assert arm.actions[-1] == 'scan'
        grip.open_full.assert_called_once()
