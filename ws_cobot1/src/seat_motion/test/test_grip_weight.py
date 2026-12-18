import itertools
import json
from unittest.mock import MagicMock, patch

import pytest
from seat_interfaces.msg import CellState
from seat_motion import grip_weight as gw
from seat_motion.motion_server_VR19 import LIFT_STEP, MotionServer, TILT_PREFIX


@pytest.mark.parametrize('sign', [-1, 1])
@pytest.mark.parametrize('grams', [0, 79, 80.5, 81, 120, 200])
def test_cutoff(grams, sign):
    empty = 4.2
    ref = empty + sign * 1.176798
    fz = empty + sign * (grams * .00980665)
    if grams < gw.MIN_G:
        with pytest.raises(gw.WeightFault):
            gw.judge(fz, empty, ref)
    else:
        assert gw.judge(fz, empty, ref) == pytest.approx(grams)


def test_no_calibration_or_bad_reference(tmp_path):
    path = tmp_path / 'cal.json'
    with pytest.raises(gw.WeightFault):
        gw.calibration(path, 'load_1')
    for value in [None, float('nan'), 0., 4.]:
        path.write_text(json.dumps({'load_1': {'empty_n': 0., 'ref120_n': value}}))
        with pytest.raises(gw.WeightFault):
            gw.calibration(path, 'load_1')
    with pytest.raises(gw.WeightFault):
        gw.judge(-2., 0., 1.18)


@pytest.mark.parametrize('frame', [None, (), (1., 2., 3.), (2., 2., float('nan')),
                                   (1.99, 2., 3.), (3., 2., 3.)])
def test_bad_frame(frame):
    g = gw.GripWeight.__new__(gw.GripWeight)
    g.frame = frame
    with patch.object(gw, 'time', return_value=2.), pytest.raises(gw.WeightFault):
        g.fresh(1.99)


@pytest.mark.parametrize('noise', [.1, 1.])
def test_sample(noise):
    g = gw.GripWeight.__new__(gw.GripWeight)
    g.node = MagicMock()
    g.node.state.call.return_value.robot_state = 1
    now = [100.]
    # 12-18: the window slides, so a swing has to last to fail
    values = itertools.chain([3.] * 9, itertools.cycle([3. + noise, 3.]))

    def tick(seconds):
        now[0] += seconds
        if seconds == .05:
            g.frame = (now[0], 356., next(values))

    with patch.object(gw, 'time', lambda: now[0]), patch.object(gw, 'sleep', tick):
        if noise > .5:
            with pytest.raises(gw.WeightFault):
                g.sample(lambda: None)
        else:
            assert g.sample(lambda: None) == 3.


def test_stop_before_tilt():
    node = MagicMock(real=True, fast_motion=False)
    target = (1., 2., 3., 4., 5., 6.)
    steps = [(LIFT_STEP, target, 20), (TILT_PREFIX, target, 20)]

    def fault():
        node.verify_pose.assert_called_once_with(LIFT_STEP, target)
        raise gw.WeightFault('119 g')

    with pytest.raises(gw.WeightFault):
        MotionServer.execute_cycle(node, None, steps, 'tcp', after_lift=fault)
    assert node.call_driver.call_count == 1
    node.move_home.assert_not_called()


def test_stop_latches_on_failure():
    g = gw.GripWeight.__new__(gw.GripWeight)
    g.node = MagicMock(uncertain=False)
    g.node.get_clock.return_value.now.return_value.to_msg.return_value = gw.Alarm().stamp
    g.node.unload.cell = (0., CellState(state=CellState.ESTOP))
    g.fault = MagicMock()
    g.trip(4, 'unload', gw.WeightFault('119 g'))
    msg = g.fault.publish.call_args.args[0]
    assert g.node.uncertain and msg.item_id == 4 and '119 g' in msg.message


def test_calibration_pose():
    from seat_motion.motion_server_VR19 import gripper_tcp, plan
    from seat_motion.unload.path import POINTS
    g = gw.GripWeight.__new__(gw.GripWeight)
    g.node = MagicMock(offsets=(0., -90.))
    point = g.node.call_driver.return_value.task_pos_info[0]
    for i, dx in enumerate(g.node.offsets, 1):
        point.data = next(gripper_tcp(p) for name, p, _ in plan(offset_mm=dx)
                          if name == LIFT_STEP)
        assert g.lift_pose() == f'load_{i}'
    point.data = POINTS['lift'][0]
    assert g.lift_pose() == 'unload'
    point.data = POINTS['transfer'][0]
    with pytest.raises(gw.WeightFault):
        g.lift_pose()


def test_sample_waits_for_the_swing_to_settle():
    # 12-18: +-0.3 N swing for 0.5 s after the lift (12-18 11:56 run), then steady
    g = gw.GripWeight.__new__(gw.GripWeight)
    g.node = MagicMock()
    g.node.state.call.return_value.robot_state = 1
    now = [100.]
    values = itertools.chain([6.5, 5.9] * 5, itertools.repeat(6.1))

    def tick(seconds):
        now[0] += seconds
        if seconds == .05:
            g.frame = (now[0], 356., next(values))

    with patch.object(gw, 'time', lambda: now[0]), patch.object(gw, 'sleep', tick):
        assert g.sample(lambda: None) == pytest.approx(6.1)
