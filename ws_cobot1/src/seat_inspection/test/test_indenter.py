"""Exercise the pickup sequence offline using synthetic poses and loads."""

from pathlib import Path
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
        'motion_timeout_s': 2., 'service_timeout_s': 0.2,
        'pickup_home_pose': [0., 0., 200., 10., 20., 30.],
        'indenter_pose': [20., 40., 50.],
        'indenter_grip_width_mm': 30., 'probe_velocity_mm_s': 2.5,
        'inspection_approach_mm_s': 5.0,
        'pickup_approach_limit_n': 5.0, 'pickup_descent_mm_s': 10.0,
        'seating_target_n': 0.6, 'seating_relative_limit_n': 1.2,
        'seating_press_s': 0.01, 'seating_travel_mm': 0.5,
        'seating_velocity_mm_s': 0.2, 'seating_timeout_s': 1.,
    }


class Arm:
    """Record call order and simulate the holder resisting the seating motion."""

    def __init__(self, settings):
        self.pose = settings['pickup_home_pose'].copy()
        self.actions = []
        self.load = 0.
        self.contact = 0.7
        self.compliance_active = False

    def return_to_user_home(self):
        pass

    def wait_home_motion(self):
        pass

    def pickup_tcp_pose(self):
        return self.position()

    def robot_state(self):
        return 1

    def wait_until_ready(self):
        pass

    def request(self, path):
        assert path == 'motion/check_motion'
        return SimpleNamespace(status=0)

    def position(self):
        return self.pose.copy()

    def force_z(self):
        return self.load

    def move(self, pose, *, monitor, probe=False, stop_when=None, speed_limit=None,
             pickup_lift=False, seating=False, precision=False):
        if pickup_lift:
            assert pose[:2] == self.pose[:2] and pose[2] > self.pose[2]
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


@pytest.mark.parametrize('delta', [-5., -2.111, 4.999, 5.])
def test_approach_limit(params, delta):
    arm, grip = Arm(params), Mock(spec=Gripper)
    move = arm.move

    def inject(pose, **kwargs):
        if not kwargs.get('probe') and kwargs.get('speed_limit') is None:
            arm.load = delta
        move(pose, **kwargs)
        if not kwargs.get('probe'):
            arm.load = 0.

    arm.move = inject
    if abs(delta) >= 5.:
        with pytest.raises(ForceLimitError, match='limit=5.000'):
            pick_indenter(arm, grip, params)
        grip.open_full.assert_not_called()
    else:
        pick_indenter(arm, grip, params)
        grip.open_full.assert_called_once()


def test_free_moves_use_local_reference(params):
    arm, grip = Arm(params), Mock(spec=Gripper)
    params['seating_relative_limit_n'] = 15.
    arm.load = 7.
    arm.contact = 13.7
    move = arm.move

    def drift(pose, **kwargs):
        if kwargs.get('speed_limit') is None:
            arm.load += 3.
        move(pose, **kwargs)

    arm.move = drift
    pick_indenter(arm, grip, params)
    grip.move.assert_called_once()


@pytest.mark.parametrize('when', ['holder descent', 'gripper close'])
def test_holder_delta_is_not_zeroed(params, when):
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.load = 4.326
    move = arm.move

    def descend(pose, **kwargs):
        if kwargs.get('speed_limit') == params['pickup_descent_mm_s']:
            arm.load = 13.294 if when == 'holder descent' else 8.326
        move(pose, **kwargs)

    arm.move = descend
    grip.move.side_effect = lambda width: setattr(arm, 'load', 13.294)
    reason = 'holder descent.*delta=8[.]968' if when == 'holder descent' else 'relative limit'
    with pytest.raises(ForceLimitError, match=reason):
        pick_indenter(arm, grip, params)
    assert 'enable' not in arm.actions


def test_descent_uses_motion_limit(params):
    params['seating_relative_limit_n'] = 10.
    arm, grip = Arm(params), Mock(spec=Gripper)
    move = arm.move

    def inject(pose, **kwargs):
        if kwargs.get('speed_limit') == params['pickup_descent_mm_s']:
            arm.load = 5.
        move(pose, **kwargs)

    arm.move = inject
    with pytest.raises(ForceLimitError, match='limit=5.000'):
        pick_indenter(arm, grip, params)
    grip.open_full.assert_called_once()
    grip.move.assert_not_called()


def test_sequence(params):
    arm = Arm(params)
    grip = Mock(spec=Gripper)
    grip.open_full.side_effect = lambda: arm.actions.append('open')
    grip.move.side_effect = lambda width: arm.actions.append(('close', width))
    pick_indenter(arm, grip, params, stage=arm.actions.append)
    assert arm.actions == [
        'pickup_home: controller move_home(target=1), joint motion',
        'pickup_home: controller motion complete',
        'indenter_pick: position control, home Z=200.00, Fz0=0.000 N',
        ('move', [0., 0., 250., 10., 20., 30.], False, None),
        ('move', [20., 40., 250., 10., 20., 30.], False, None),
        'open', ('move', [20., 40., 50., 10., 20., 30.], False, 10.), ('close', 30.),
        'grip: Fz before=0.000 N, after=0.000 N',
        'level: post-grip Fz=0.000 N', 'enable',
        ('move', [20., 40., 49.998, 10., 20., 30.], True, 0.2), 'disable',
    ]


@pytest.mark.parametrize('name', POSES + SCALARS)
def test_untaught(params, name):
    params[name] = None
    arm, grip = Mock(), Mock(spec=Gripper)
    with pytest.raises(ValueError, match=name):
        pick_indenter(arm, grip, params)
    assert not arm.mock_calls and not grip.mock_calls


@pytest.mark.parametrize('changes', [
    {'pickup_approach_limit_n': 5.1}, {'pickup_descent_mm_s': 40.1},
    {'execute': False}, {'force_test': True}, {'seating_relative_limit_n': 20.},
    {'seating_travel_mm': 10.}, {'seating_target_n': 1.2}, {'indenter_grip_width_mm': 111.},
    {'seating_velocity_mm_s': float('nan')}, {'seating_timeout_s': -1.},
])
def test_invalid_limits(params, changes):
    arm, grip = Mock(), Mock(spec=Gripper)
    with pytest.raises(ValueError):
        pick_indenter(arm, grip, {**params, **changes})
    assert not arm.mock_calls and not grip.mock_calls


@pytest.mark.parametrize('start', [
    [.186, .047, 201.218, 10., 20., 30.],
    [296.869, 255.170, 476.341, 95.653, 155.552, -80.754],
    [450.605, 203.365, 249.346, 171.466, 179.878, -8.504],
])
def test_controller_home_before_pickup(params, start):
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose = start.copy()

    def go_home():
        arm.actions.append('move_home')
        arm.pose = params['pickup_home_pose'].copy()

    arm.return_to_user_home = Mock(side_effect=go_home)
    home = pick_indenter(arm, grip, params, stage=arm.actions.append)
    arm.return_to_user_home.assert_called_once_with()
    assert arm.actions[0].startswith('pickup_home')
    assert arm.actions[1] == 'move_home'
    assert arm.actions[3].startswith('indenter_pick:')
    assert home == params['pickup_home_pose']
    grip.open_full.assert_called_once()


def test_home_waits_for_busy_and_idle(params):
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose[0] += 80.
    arm.return_to_user_home = Mock()
    states = iter([0, 1, 2, 2, 0])

    def status(path):
        state = next(states, 0)
        if state == 2:
            arm.pose = params['pickup_home_pose'].copy()
        return SimpleNamespace(status=state)

    arm.request = status
    pick_indenter(arm, grip, params)
    assert list(states) == []
    arm.return_to_user_home.assert_called_once()
    grip.open_full.assert_called_once()


def test_home_completion_uses_controller_only(params):
    from seat_inspection.indenter import wait_for_pickup_home
    arm = Arm(params)
    arm.position = Mock(side_effect=AssertionError('Unexpected home pose check'))
    arm.wait_home_motion = Mock()
    wait_for_pickup_home(arm, params)
    arm.wait_home_motion.assert_called_once()
    arm.position.assert_not_called()


@pytest.mark.parametrize('initial', [1, 7])
def test_home_xyz_before_controller_ready(params, monkeypatch, initial):
    monkeypatch.setattr('seat_inspection.indenter.sleep', lambda _: None)
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.return_to_user_home = Mock()
    # TCP is already at home, but the controller still reports homing for 2.5 s.
    params['motion_timeout_s'] = 30.
    arm.robot_state = Mock(side_effect=[initial] + [7] * 25 + [1] * 3)

    def force():
        assert arm.robot_state.call_count == 27
        return arm.load

    arm.force_z = force
    pick_indenter(arm, grip, params)
    assert arm.return_to_user_home.call_count == int(initial == 1)
    assert arm.actions[0][0] == 'move'


def test_busy_home_timeout_stops_before_grip(params):
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose[0] += 80.
    arm.return_to_user_home = Mock()
    params['motion_timeout_s'] = 0.02
    arm.request = Mock(side_effect=[SimpleNamespace(status=0), SimpleNamespace(status=2)])
    with pytest.raises(TimeoutError):
        pick_indenter(arm, grip, params)
    assert arm.actions == ['abort']
    grip.open_full.assert_not_called()


@pytest.mark.parametrize('departure', [10.903, 10.970])
def test_home_before_first_force_sample(params, monkeypatch, departure):
    monkeypatch.setattr('seat_inspection.indenter.sleep', lambda _: None)
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose = [447.4272, 238.4369, 182.5785, 88.6707, -110.0181, -5.0133]
    arm.load = departure
    arm.contact = 7.2
    arm.force_z = Mock(side_effect=lambda: arm.load)

    def arrive():
        arm.force_z.assert_not_called()
        arm.pose = params['pickup_home_pose'].copy()
        arm.load = 6.5

    arm.return_to_user_home = Mock(side_effect=arrive)
    pick_indenter(arm, grip, params)
    arm.return_to_user_home.assert_called_once_with()
    assert arm.force_z.called
    grip.open_full.assert_called_once()


def test_changed_home_does_not_trigger_coordinate_wait(params):
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose[2] += 1.22
    arm.return_to_user_home = Mock()
    home = pick_indenter(arm, grip, params)
    arm.return_to_user_home.assert_called_once()
    assert home[2] == pytest.approx(201.22)


def test_tcp_check_is_relative_to_flange():
    from seat_inspection.dsr_driver import DsrDriver
    arm = Mock()
    arm.settings = {'pickup_tcp_offset_mm': 208.}
    flange = [367.52, 6.17, 422.69, 0., 180., 0.]
    arm.request.return_value = SimpleNamespace(pos=flange, info='default')
    arm.position.return_value = flange
    with pytest.raises(RuntimeError, match='Pickup TCP mismatch'):
        DsrDriver.pickup_tcp_pose(arm)
    arm.position.return_value = [367.52, 6.17, 214.69, 0., 180., 0.]
    assert DsrDriver.pickup_tcp_pose(arm) == arm.position.return_value


def test_home_failure_prevents_pickup(params):
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose[0] += 10.
    arm.return_to_user_home = Mock(side_effect=RuntimeError('home failed'))
    with pytest.raises(RuntimeError, match='home failed'):
        pick_indenter(arm, grip, params)
    assert arm.actions == ['abort']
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


def test_seating_relative_to_closed_grip(params, monkeypatch):
    monkeypatch.setattr('seat_inspection.indenter.sleep', lambda _: None)
    arm, grip = Arm(params), Mock(spec=Gripper)
    params['seating_relative_limit_n'] = 15.
    arm.load = 4.326
    grip.move.side_effect = lambda width: setattr(arm, 'load', 6.326)
    arm.contact = 7.026
    pick_indenter(arm, grip, params)
    assert arm.actions[-1] == 'disable'


@pytest.mark.parametrize('baseline,force', [(10., 25.), (-10., -25.)])
def test_seating_relative_limit(params, baseline, force):
    params.update(seating_target_n=5., seating_relative_limit_n=15.)
    arm = Arm(params)
    arm.load, arm.contact = baseline, force
    with pytest.raises(ForceLimitError, match='relative limit'):
        pick_indenter(arm, Mock(spec=Gripper), params)


def test_recorded_grip_uses_relative_force(params):
    params.update(seating_target_n=5., seating_relative_limit_n=15.)
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.load = 6.325
    grip.move.side_effect = lambda width: setattr(arm, 'load', 12.451)
    arm.contact = 17.452
    pick_indenter(arm, grip, params)
    assert arm.actions[-1] == 'disable'


@pytest.mark.parametrize('settles', [True, False])
def test_close_transient_is_not_travel(params, monkeypatch, settles):
    from seat_inspection.indenter import post_grip_reference
    params.update(seating_target_n=5., seating_relative_limit_n=15., seating_timeout_s=2.)
    clock = iter([0., 0.1, 0.2, 0.3, 2.1])
    monkeypatch.setattr('seat_inspection.indenter.monotonic', lambda: next(clock))
    monkeypatch.setattr('seat_inspection.indenter.sleep', lambda _: None)
    arm = Mock()
    arm.force_z.side_effect = [12.451] + ([8.] if settles else [12.451]) * 3
    if settles:
        assert post_grip_reference(arm, params, 0.) == 8.
    else:
        with pytest.raises(ForceLimitError, match='post-grip'):
            post_grip_reference(arm, params, 0.)
    arm.move.assert_not_called()


def test_close_failure(params):
    arm, grip = Arm(params), Mock(spec=Gripper)
    grip.move.side_effect = RuntimeError('RG2 error')
    with pytest.raises(RuntimeError, match='RG2'):
        pick_indenter(arm, grip, params)
    assert arm.actions[-1] == 'abort'
    assert 'enable' not in arm.actions


def test_seating_timeout(params, monkeypatch):
    arm, grip = Arm(params), Mock(spec=Gripper)
    clock = iter([0.] * 6 + [2.])
    monkeypatch.setattr('seat_inspection.indenter.monotonic', lambda: next(clock))
    with pytest.raises(TimeoutError):
        pick_indenter(arm, grip, params)
    assert arm.actions[-2:] == ['abort', 'disable']


def test_transfer_after_seating(params):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)
    pick_indenter(arm, grip, params)
    moves = arm.actions[arm.actions.index('disable') + 1:]
    assert moves == [
        ('move', [20., 40., 250.] + params['pickup_home_pose'][3:], False, None),
        ('move', params['start_pose'], False, None)]
    assert arm.pose == params['start_pose']
    grip.open_full.assert_called_once()
    grip.move.assert_called_once()


@pytest.mark.parametrize('both,clearance', [(True, 443.), (False, float('nan'))])
def test_invalid_transfer_before_pickup(params, both, clearance):
    params.update(pickup_to_start=True, pickup_only=both, transfer_z_mm=clearance,
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    if not both:
        params['start_pose'][2] = float('nan')
    arm, grip = Mock(), Mock(spec=Gripper)
    with pytest.raises(ValueError):
        pick_indenter(arm, grip, params)
    assert not arm.mock_calls and not grip.mock_calls


def test_transfer_load_aborts_without_opening(params):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)

    def overload():
        arm.compliance_active = False
        arm.load = params['pickup_approach_limit_n']

    arm.disable_compliance = overload
    with pytest.raises(ForceLimitError):
        pick_indenter(arm, grip, params)
    assert arm.actions[-1] == 'abort'
    assert arm.pose[:3] == params['indenter_pose']
    grip.open_full.assert_called_once()


@pytest.mark.parametrize('home_z', [214.81, 249.42, 300.])
def test_actual_home_orientation_and_holder_clearance(params, home_z):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18],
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
    assert all(p[3:] == home[3:] for p in poses[:i + 3])
    for prev, curr in zip([home] + poses, poses[:i + 3]):
        if prev[:2] != curr[:2]:
            assert prev[2] == curr[2] >= 249.42
    assert poses[-1] == params['start_pose']


def test_stop_on_holder_drift(params):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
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
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    return params


def test_return_release_sequence(cycle):
    arm, grip = Arm(cycle), Mock(spec=Gripper)
    home = arm.position()
    arm.force_z = Mock(side_effect=AssertionError('Unexpected Fz on automatic return'))
    home[3] += .1
    arm.pose = [545., 142.5, 174.7, 47.85, 179.97, -132.18]
    grip.open_full.side_effect = lambda: arm.actions.append('open')
    return_indenter(arm, grip, cycle, home, arm.position())
    abc = home[3:]
    above = [471.19, 251.95, 249.42] + abc
    assert arm.actions == [
        ('move', above, False, None),
        ('move', [471.19, 251.95, 59.42] + abc, False, 15.),
        ('move', [471.19, 251.95, 49.42] + abc, False, 5.),
        'open', ('move', above, False, 15.),
    ]


@pytest.mark.parametrize('fault', ['moving', 'missed_release', 'controller_stop', 'open_failed'])
def test_return_faults(cycle, fault):
    arm, grip = Arm(cycle), Mock(spec=Gripper)
    home = arm.position()
    arm.pose = [545., 142.5, 174.7, 47.85, 179.97, -132.18]

    def status(path):
        moving = fault == 'moving' and arm.pose[2] == 59.42
        if arm.pose[2] == 49.42:
            if fault == 'missed_release':
                arm.pose[2] += 3.
            if fault == 'controller_stop':
                arm.robot_state = Mock(return_value=5)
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


@pytest.mark.parametrize('speed', [0., 16., 81., float('nan')])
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
        assert driver is arm and arm.position()[:3] == [335., -97.5, 174.7]
        assert len(points) == 27
        pose = [475., -1.5] + settings['start_pose'][2:]
        result['check9_points'] = [{'target_pose': pose}]
        driver.pose = pose.copy()
        driver.actions.append('scan')
        return complete

    monkeypatch.setattr('seat_inspection.scan.run_scan', scan)
    monkeypatch.setattr('seat_inspection.scan.write_results', Mock())
    if complete:
        run_cycle(node, arm, grip, cycle)
        assert arm.pose == [471.19, 251.95, 249.42, 10., 20., 30.]
        assert arm.actions[arm.actions.index('scan') + 1][1][:3] == [471.19, 251.95, 249.42]
        assert grip.open_full.call_count == 2
    else:
        with pytest.raises(RuntimeError, match='NOT_MEASURED'):
            run_cycle(node, arm, grip, cycle)
        assert arm.actions[-1] == 'scan'
        grip.open_full.assert_called_once()


@pytest.mark.parametrize('mode', ['pickup_only', 'pickup_to_start'])
def test_real_yaml_pickup(mode, monkeypatch, tmp_path):
    """Run the ROS entry point with production parameters and only simulated hardware."""
    from seat_inspection import inspection_node as entry

    monkeypatch.setenv('ROS_LOG_DIR', str(tmp_path))
    monkeypatch.setenv('ROS_AUTOMATIC_DISCOVERY_RANGE', 'OFF')
    config = Path(__file__).resolve().parents[1] / 'config' / 'seat_scan.yaml'
    grip = Mock(spec=Gripper)
    arms = []

    def offline_driver(node, settings):
        arm = Arm(settings)
        arm.client_group = None
        arm.contact = settings['seating_target_n']
        disable = arm.disable_compliance

        def release_contact():
            disable()
            arm.load = 0.

        arm.disable_compliance = release_contact
        arms.append((arm, settings))
        return arm

    monkeypatch.setattr(entry, 'DsrDriver', offline_driver)
    monkeypatch.setattr(entry, 'Gripper', Mock(return_value=grip))
    args = ['--ros-args', '--params-file', str(config), '-p', mode + ':=true']
    assert entry.main(args) == 0
    assert not arms
    assert entry.main(args + ['-p', 'execute:=true']) == 0
    arm, settings = arms[0]
    grip.move.assert_called_once_with(settings['indenter_grip_width_mm'])
    assert 'disable' in arm.actions
    if mode == 'pickup_to_start':
        assert arm.position() == settings['start_pose']
    else:
        assert arm.position()[:3] == settings['indenter_pose']


@pytest.mark.parametrize('execute', ['false', 'true'])
def test_missing_real_parameter_fails_before_driver(execute, monkeypatch, tmp_path):
    """Reject incomplete YAML in both modes before any driver can be created."""
    from seat_inspection import inspection_node as entry

    monkeypatch.setenv('ROS_LOG_DIR', str(tmp_path))
    monkeypatch.setenv('ROS_AUTOMATIC_DISCOVERY_RANGE', 'OFF')
    config = Path(__file__).resolve().parents[1] / 'config' / 'seat_scan.yaml'
    broken = tmp_path / 'missing.yaml'
    broken.write_text(''.join(line for line in config.read_text().splitlines(True)
                              if 'seating_target_n:' not in line))
    driver = Mock()
    monkeypatch.setattr(entry, 'DsrDriver', driver)
    monkeypatch.setattr(entry, 'Gripper', Mock())
    assert entry.main(['--ros-args', '--params-file', str(broken), '-p',
                       'pickup_to_start:=true', '-p', 'execute:=' + execute]) == 1
    driver.assert_not_called()


@pytest.mark.parametrize('fault', ['outside', 'no_feedback', 'none'])
def test_release_and_retreat_without_homing(params, monkeypatch, fault):
    params.update(release_and_retreat=True, release_only_limit_n=15., seating_travel_mm=5.)
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.force_z = Mock(side_effect=AssertionError('Unexpected Fz during retreat'))
    arm.pose[:3] = [20.1, 40., 52.]
    arm.return_to_user_home = Mock()
    if fault == 'outside':
        arm.pose[0] += 10.
    grip.confirm_open.return_value = 109.
    if fault == 'no_feedback':
        grip.confirm_open.side_effect = RuntimeError('no width feedback')
    monkeypatch.setattr('builtins.input', lambda _: pytest.fail('Unexpected prompt'))
    if fault == 'none':
        run_cycle(Mock(), arm, grip, params)
        grip.open_full.assert_called_once()
        grip.confirm_open.assert_called_once()
        assert arm.actions == [('move', [20.1, 40., 250., 10., 20., 30.], False, None)]
    else:
        with pytest.raises(RuntimeError):
            run_cycle(Mock(), arm, grip, params)
        assert not arm.actions
        if fault != 'no_feedback':
            grip.open_full.assert_not_called()
    arm.return_to_user_home.assert_not_called()
    grip.move.assert_not_called()


@pytest.mark.parametrize('lost', [False, True])
def test_press_window(params, monkeypatch, lost):
    from seat_inspection.indenter import seat_at_holder
    params.update(seating_press_s=2., seating_timeout_s=7., seating_velocity_mm_s=1.,
                  seating_travel_mm=5., seating_target_n=5., seating_relative_limit_n=15.)
    arm = Arm(params)
    arm.contact = 5.1
    clock = [0.]

    def advance(seconds):
        clock[0] += seconds
        if lost and clock[0] >= 1.:
            arm.load = 0.

    monkeypatch.setattr('seat_inspection.indenter.monotonic', lambda: clock[0])
    monkeypatch.setattr('seat_inspection.indenter.sleep', advance)
    if lost:
        with pytest.raises(RuntimeError, match='reaction lost'):
            seat_at_holder(arm, params, 0., 0.)
    else:
        seat_at_holder(arm, params, 0., 0.)
        assert arm.actions[-1] == 'disable'
    assert 2. <= clock[0] < 2.03
    assert arm.actions[1][1][2] == arm.position()[2] - 2.


def test_short_stop_diagnostics(params):
    from seat_inspection.indenter import seat_at_holder
    arm = Arm(params)
    arm.move = Mock(side_effect=RuntimeError('The linear move stopped before its target'))
    with pytest.raises(RuntimeError, match='stopped before its target.*Z start=.*peak delta'):
        seat_at_holder(arm, params, 0., 0.)


@pytest.mark.parametrize('detected,load,ok', [(True, 0., True), (False, 0.7, False),
                                              (None, 0., False), (None, 0.7, True)])
def test_grip_after_press(params, detected, load, ok):
    from seat_inspection.indenter import seat_at_holder
    arm = Arm(params)
    arm.contact = load
    if ok:
        seat_at_holder(arm, params, 0., 0., lambda: detected)
        assert not arm.compliance_active
    else:
        with pytest.raises(RuntimeError, match='RG2'):
            seat_at_holder(arm, params, 0., 0., lambda: detected)


@pytest.mark.parametrize('seating', [False, True])
def test_idle_short_of_target(params, seating):
    from seat_inspection.dsr_driver import DsrDriver
    arm = Mock()
    arm.settings = dict(params, acceleration_mm_s2=10.)
    arm.compliance_active = True
    arm.position.return_value = [0.] * 6
    arm.robot_state.return_value = 1
    arm.request.side_effect = [None, SimpleNamespace(status=2), SimpleNamespace(status=0)]
    options = {'probe': True, 'monitor': Mock(), 'stop_when': lambda: False, 'seating': seating}
    target = [0., 0., -4., 0., 0., 0.]
    if seating:
        DsrDriver.move(arm, target, **options)
        arm.robot_state.assert_called_once()
    else:
        with pytest.raises(RuntimeError, match='stopped before its target'):
            DsrDriver.move(arm, target, **options)


@pytest.mark.parametrize('answer', ['YES', 'NO', 'lost', 'moved', 'eof'])
def test_operator_after_missing_feedback(params, monkeypatch, answer):
    params.update(pickup_to_start=True, transfer_z_mm=443.,
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.contact = 0.
    grip.grip_detected.return_value = None

    def prompt(_):
        assert not arm.compliance_active
        assert arm.actions[-1] == 'disable'
        if answer == 'eof':
            raise EOFError
        if answer == 'lost':
            grip.grip_detected.return_value = False
        if answer == 'moved':
            arm.pose[0] += 5.
        return 'NO' if answer == 'NO' else 'YES'

    monkeypatch.setattr('builtins.input', prompt)
    if answer == 'YES':
        pick_indenter(arm, grip, params)
        assert arm.position() == params['start_pose']
    else:
        with pytest.raises(RuntimeError):
            pick_indenter(arm, grip, params)
        assert arm.actions[-2:] == ['disable', 'abort']


def test_delayed_grip_without_second_press(params):
    from seat_inspection.indenter import seat_at_holder
    arm = Arm(params)
    arm.contact = 0.
    feedback = Mock(side_effect=[None, None, True])
    prompt = Mock()
    assert seat_at_holder(arm, params, 0., 0., feedback, prompt) is True
    prompt.assert_not_called()
    assert len(arm.actions) == 3
    assert arm.actions[-1] == 'disable'


@pytest.mark.parametrize('fault', ['none', 'outside', 'cancel', 'lost'])
def test_resume_held(params, monkeypatch, fault):
    params.update(resume_to_start=True, release_only_limit_n=15., transfer_z_mm=443.,
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose[:3] = [20.1, 40., 50.1]
    arm.return_to_user_home = Mock()
    grip.grip_detected.return_value = False if fault == 'lost' else None
    if fault == 'outside':
        arm.pose[0] += 5.
    monkeypatch.setattr('builtins.input', lambda _: 'NO' if fault == 'cancel' else 'YES')
    if fault == 'none':
        run_cycle(Mock(), arm, grip, params)
        assert arm.actions[0][1][:3] == [20.1, 40., 250.]
        assert arm.position() == params['start_pose']
    else:
        with pytest.raises(RuntimeError):
            run_cycle(Mock(), arm, grip, params)
        assert not arm.actions
    arm.return_to_user_home.assert_not_called()
    grip.open_full.assert_not_called()
    grip.move.assert_not_called()


@pytest.mark.parametrize('resume', [True, False])
def test_resume_mid_lift_only(params, monkeypatch, resume):
    params.update(resume_to_start=resume, release_and_retreat=not resume,
                  release_only_limit_n=15., transfer_z_mm=443., seating_travel_mm=5.,
                  indenter_pose=[471.19, 251.95, 51.42],
                  pickup_home_pose=[367.11, 6.27, 214.44, 171.025436, 179.878403, -8.952692],
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)
    current = [471.83453369140625, 251.30067443847656, 237.60357666015625,
               177.55259704589844, -179.8391876220703, -2.4692211151123047]
    arm.pose = current.copy()
    grip.grip_detected.return_value = None
    monkeypatch.setattr('builtins.input', lambda _: 'YES')
    if resume:
        run_cycle(Mock(), arm, grip, params)
        assert arm.actions[0][1] == current[:2] + [251.42] + current[3:]
        assert arm.position() == params['start_pose']
    else:
        with pytest.raises(RuntimeError, match='Outside holder'):
            run_cycle(Mock(), arm, grip, params)
        assert not arm.actions
    grip.open_full.assert_not_called()
    grip.move.assert_not_called()


@pytest.mark.parametrize('state', [2, 5])
def test_transfer_uses_controller_state_not_seating_force(params, state):
    from seat_inspection.indenter import move_to_inspection, transfer_path
    params.update(transfer_z_mm=443., start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm = Arm(params)
    arm.pose[:3] = params['indenter_pose']
    arm.force_z = Mock(side_effect=AssertionError('Unexpected Fz during transfer'))
    arm.robot_state = Mock(return_value=state)
    path = transfer_path(params)
    if state == 5:
        with pytest.raises(RuntimeError, match='Controller stopped'):
            move_to_inspection(arm, path)
        assert not arm.actions
    else:
        move_to_inspection(arm, path)
        assert arm.position() == params['start_pose']
    arm.force_z.assert_not_called()


@pytest.mark.parametrize('mode', ['resume', 'release'])
def test_logged_holder_top(params, monkeypatch, mode):
    params.update(resume_to_start=mode == 'resume', release_and_retreat=mode != 'resume',
                  release_only_limit_n=15., travel_velocity_mm_s=60., seating_travel_mm=5.,
                  return_descent_mm_s=30., return_final_mm_s=10.,
                  indenter_pose=[471.19, 251.95, 51.42],
                  pickup_home_pose=[367.11, 6.27, 214.44, 171.025436, 179.878403, -8.952692],
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)
    if mode != 'resume':
        arm.force_z = Mock(side_effect=AssertionError('Unexpected Fz during return'))
    arm.pose = [471.611572265625, 251.05206298828125, 251.42056274414062,
                168.71920776367188, -179.82467651367188, -11.318412780761719]
    grip.grip_detected.return_value = True
    grip.confirm_open.return_value = 110.
    grip.open_full.side_effect = lambda: arm.actions.append('open')
    prompt = Mock(return_value='YES')
    monkeypatch.setattr('builtins.input', prompt)
    run_cycle(Mock(), arm, grip, params)
    if mode == 'resume':
        assert arm.actions == [('move', params['start_pose'], False, None)]
    else:
        prompt.assert_not_called()
        assert [a if a == 'open' else a[1][2] for a in arm.actions] == [
            61.42, 51.42, 'open', 251.42]


@pytest.mark.parametrize('fault', [
    'none', 'endpoint', 'past_by_half_mm', 'past_by_two_mm', 'off_line', 'lost_grip',
    'raised', 'past_old_limit', 'raised_off_xy', 'raised_rotated', 'below_start', 'lowered',
    'latest', 'upward_drift', 'recheck', 'above_route', 'outside_sheet', 'point_ten',
])
def test_interrupted_direct_return(params, monkeypatch, fault):
    params.update(release_and_retreat=True, travel_velocity_mm_s=60., seating_travel_mm=5.,
                  return_descent_mm_s=30., return_final_mm_s=10.,
                  indenter_pose=[471.19, 251.95, 51.42],
                  pickup_home_pose=[367.11, 6.27, 214.44, 171.025436, 179.878403, -8.952692],
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose = [403.095, 77.225, 213.06, 173.13893, -179.84294, -6.89641]
    grip.grip_detected.return_value = True
    grip.confirm_open.return_value = 110.
    grip.open_full.side_effect = lambda: arm.actions.append('open')
    if fault == 'lost_grip':
        grip.grip_detected.return_value = False
    prompt = Mock(side_effect=AssertionError('Unexpected prompt'))
    monkeypatch.setattr('builtins.input', prompt)
    if fault == 'off_line':
        arm.pose[0] += 10.
    if fault == 'outside_sheet':
        arm.pose[0] = 290.
    if fault == 'point_ten':
        arm.pose = [334.837006, -2.584006, 174.167908, 168.020935, -179.819717, -11.976755]
    if fault in ('endpoint', 'past_by_half_mm', 'past_by_two_mm'):
        arm.pose = params['start_pose'].copy()
        arm.pose[1] -= {'endpoint': 0., 'past_by_half_mm': .5, 'past_by_two_mm': 2.}[fault]
    if fault in ('raised', 'past_old_limit', 'raised_off_xy', 'raised_rotated', 'below_start'):
        arm.pose = [334.605713, -98.321312, 176.02829, 146.282684, -179.789078, -33.655273]
        if fault == 'past_old_limit':
            arm.pose[2] += 0.3
        if fault == 'raised_off_xy':
            arm.pose[1] -= 0.3
        if fault == 'raised_rotated':
            arm.pose[3] += 10.
        if fault == 'below_start':
            arm.pose[2] = 173.
    if fault == 'lowered':
        arm.pose = [334.607605, -98.392426, 174.423172, 144.016296, -179.802780, -35.916412]
    if fault in ('latest', 'upward_drift', 'recheck', 'above_route'):
        arm.pose = [334.681030, -98.331306, 176.260498, 144.893829, -179.754242, -35.051697]
        if fault == 'upward_drift':
            arm.pose[2] = 180.
        if fault == 'above_route':
            arm.pose[2] = 260.
        if fault == 'recheck':
            original = arm.position
            bad = arm.pose.copy()
            bad[1] -= 40.
            first = [bad]
            arm.position = lambda: first.pop() if first else original()
    if fault in ('none', 'endpoint', 'past_by_half_mm', 'raised', 'lowered', 'latest',
                 'upward_drift', 'recheck', 'past_old_limit', 'past_by_two_mm', 'raised_off_xy',
                 'off_line', 'point_ten'):
        run_cycle(Mock(), arm, grip, params)
        assert arm.actions[0][1][:3] == [471.19, 251.95, 251.42]
        assert [a if a == 'open' else a[1][2] for a in arm.actions] == [
            251.42, 61.42, 51.42, 'open', 251.42]
    else:
        with pytest.raises(RuntimeError):
            run_cycle(Mock(), arm, grip, params)
        assert not arm.actions
    prompt.assert_not_called()


@pytest.mark.parametrize('options,speed,acc', [
    ({}, 100., 65.),
    ({'pickup_lift': True}, 100., 65.),
    ({'precision': True, 'speed_limit': 40.}, 40., 10.),
    ({'precision': True, 'speed_limit': 80.}, 80., 10.),
    ({'probe': True}, 2.5, 10.),
    ({'probe': True, 'speed_limit': 2.}, 2., 10.),
])
def test_yaml_motion_speeds(options, speed, acc):
    import yaml
    from seat_inspection.dsr_driver import DsrDriver
    config = Path(__file__).resolve().parents[1] / 'config' / 'seat_scan.yaml'
    arm = Mock()
    arm.settings = yaml.safe_load(config.read_text())['/**']['ros__parameters']
    arm.settings.update(motion_timeout_s=30., service_timeout_s=5.)
    arm.compliance_active = False
    target = [60., 0., 0., 0., 0., 0.]
    arm.position.side_effect = [[0.] * 6, target]
    arm.request.side_effect = [None, SimpleNamespace(status=0)]
    DsrDriver.move(arm, target, monitor=Mock(), **options)
    command = arm.request.call_args_list[0].kwargs
    assert command['vel'][0] == speed
    assert command['acc'][0] == acc


@pytest.mark.parametrize('xyz', [
    [574.636963, -98.226425, 176.441757], [545., 142.5, 174.7],
    [355., -77.5, 174.7], [375., -57.5, 174.7],
])
def test_return_after_interrupted_scan(params, xyz):
    params.update(travel_velocity_mm_s=80.)
    params.update(release_and_retreat=True, return_descent_mm_s=30., return_final_mm_s=10.,
                  indenter_pose=[471.19, 251.95, 51.42],
                  pickup_home_pose=[367.11, 6.27, 214.44, 171.025436, 179.878403, -8.952692],
                  start_pose=[335., -97.5, 174.7, 47.85, 179.97, -132.18])
    arm, grip = Arm(params), Mock(spec=Gripper)
    arm.pose = xyz + [155.483246, -179.764526, -24.539879]
    grip.grip_detected.return_value = True
    grip.confirm_open.return_value = 110.
    run_cycle(Mock(), arm, grip, params)
    assert arm.actions[0][1][:3] == [471.19, 251.95, 251.42]
    grip.open_full.assert_called_once()


@pytest.mark.parametrize('mode', ['gripper_scan', 'pickup_scan_return'])
def test_direct_rg2_scan(mode, monkeypatch, tmp_path):
    from seat_inspection import inspection_node as entry
    from seat_inspection.dsr_driver import DsrDriver

    monkeypatch.setenv('ROS_LOG_DIR', str(tmp_path))
    monkeypatch.setenv('ROS_AUTOMATIC_DISCOVERY_RANGE', 'OFF')
    config = Path(__file__).resolve().parents[1] / 'config' / 'seat_scan.yaml'
    arm = Mock(compliance_active=False)
    arm.robot_state.return_value = 1
    arm.request.return_value.status = 0
    arm.position.return_value = [367., 6., 214., 171., 179., -9.]
    arm.force_z.return_value = 1.
    grip = Mock(spec=Gripper)
    events = []
    grip.move.side_effect = lambda width: events.append(('close', width))
    arm.move.side_effect = lambda pose, **kwargs: events.append(('move', pose))
    monkeypatch.setattr(entry, 'DsrDriver', Mock(return_value=arm))
    monkeypatch.setattr(entry, 'Gripper', Mock(return_value=grip))
    monkeypatch.setattr(entry, 'pickup_path', Mock(side_effect=AssertionError('holder')))
    monkeypatch.setattr('seat_inspection.scan.write_results', Mock())

    def scan(driver, settings, points, **kwargs):
        assert settings['gripper_scan'] and not settings['pickup_scan_return']
        driver.settings = settings
        DsrDriver.move_to_scan_start(driver, points[0]['target_pose'])
        events.append(('scan', len(points)))
        return True

    monkeypatch.setattr('seat_inspection.scan.run_scan', scan)
    args = ['--ros-args', '--params-file', str(config), '-p', mode + ':=true',
            '-p', f'output_dir:={tmp_path}']
    assert entry.main(args) == 0
    assert not events
    assert entry.main(args + ['-p', 'execute:=true']) == 0
    assert events == [('close', 0.), ('move', arm.settings['start_pose']), ('scan', 27)]
    grip.open_full.assert_not_called()
    arm.return_to_user_home.assert_not_called()
