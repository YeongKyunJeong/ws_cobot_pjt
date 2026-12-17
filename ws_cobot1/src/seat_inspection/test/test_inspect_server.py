from unittest.mock import MagicMock, patch

import rclpy
from seat_inspection import inspect_server
from seat_inspection.inspect_server import InspectServer, read_scan_settings
from seat_interfaces.action import Inspect
from seat_interfaces.msg import InspectionResult as R, MeasurePoint


def test_reads_gripper_scan_settings():
    rclpy.init()
    try:
        node = rclpy.create_node('inspect_settings_test')
        s = read_scan_settings(node)
        assert s['execute'] and s['gripper_scan'] and s['gripper_check9']
        node.destroy_node()
    finally:
        rclpy.shutdown()


def server():
    s = InspectServer.__new__(InspectServer)
    s.node, s.gripper, s.cell = MagicMock(), MagicMock(), None
    s.settings = {'check9_step_x_mm': 30., 'check9_step_y_mm': 24., 'height_deviation_mm': 2.5,
                  'gripper_scan_width_mm': 0.0}
    s.busy = inspect_server.Lock()
    s.go_home = MagicMock()
    return s


def scan(*_, on_point=None, **__):
    on_point({'kind': MeasurePoint.PRESS27, 'point_idx': 1})
    return {'analysis': {'method': 'bands', 'points': []}, 'check9_regions': [],
            'points': [{'contact_z_mm': 61.0}] * 27}


@patch('seat_inspection.inspect_server.measurement_points', return_value=[])
@patch('seat_inspection.inspect_server.save_scan', side_effect=scan)
@patch('seat_inspection.inspect_server.DsrDriver')
def test_scan_grade_and_home(driver, save, points):
    driver.return_value.compliance_active = False
    driver.return_value.robot_state.return_value = 1
    driver.return_value.request.return_value.status = 0
    s, h = server(), MagicMock(request=Inspect.Goal(item_id=4), is_cancel_requested=False)
    r = s.execute(h)
    assert r.ok and r.grade == R.PASS and r.thickness_map[0] == 61.0
    s.go_home.assert_called_once()
    assert [c.args[0] for c in s.gripper.move.call_args_list] == [0.0, 96.0]
    assert h.publish_feedback.call_args_list[1].args[0].detail == 'PRESS27 1/27'
    h.succeed.assert_called_once()


@patch('seat_inspection.inspect_server.measurement_points', return_value=[])
@patch('seat_inspection.inspect_server.save_scan', side_effect=RuntimeError('Point 5: NO_CONTACT'))
@patch('seat_inspection.inspect_server.DsrDriver')
def test_failed_scan_goes_home_and_reports_not_ok(driver, save, points):
    driver.return_value.compliance_active = False
    driver.return_value.robot_state.return_value = 1
    driver.return_value.request.return_value.status = 0
    s, h = server(), MagicMock(request=Inspect.Goal(item_id=4), is_cancel_requested=False)
    r = s.execute(h)
    assert not r.ok and 'Point 5' in r.note
    h.succeed.assert_called_once()                  # home again: task_manager -> MANUAL
    s.go_home.side_effect = RuntimeError('no home')
    h2 = MagicMock(request=Inspect.Goal(item_id=5), is_cancel_requested=False)
    s.execute(h2)
    h2.abort.assert_called_once()                   # robot not home: stop the cell


def test_rt_probe_replaces_the_driver_stream_and_clears_it():
    """The probe runs on its own node; each scan drops the driver's subscription."""
    rt = inspect_server.RtProbe.__new__(inspect_server.RtProbe)
    rt.stream = MagicMock()
    rt.stream.frames = [1, 2]
    rt.stream.error = 'old'
    rt.stream.last_stamp = 5.0
    driver = MagicMock()
    old = driver.probe_stream
    rt.attach(driver)
    driver.node.destroy_subscription.assert_called_once_with(old.subscription)
    assert driver.probe_stream is rt.stream
    assert rt.stream.frames == [] and rt.stream.error is None and rt.stream.last_stamp is None


def test_scan_thread_keeps_the_single_executor_free():
    """execute_async: the blocking scan waits on a service the same executor serves."""
    import threading
    from rclpy.action import ActionClient, ActionServer
    from rclpy.executors import SingleThreadedExecutor
    from std_srvs.srv import Trigger

    rclpy.init()
    try:
        node = rclpy.create_node('inspect_async_test')
        node.create_service(Trigger, 'async_test_ping',
                            lambda _q, r: (setattr(r, 'success', True), r)[1])
        ping = node.create_client(Trigger, 'async_test_ping')
        s = InspectServer.__new__(InspectServer)
        s.node = node

        def execute(handle):
            assert threading.current_thread().name == 'inspect_scan'
            done = threading.Event()
            future = ping.call_async(Trigger.Request())
            future.add_done_callback(lambda _: done.set())
            assert done.wait(5.0) and future.result().success
            handle.succeed()
            return Inspect.Result(ok=True, note=str(handle.request.item_id))

        s.execute = execute
        ActionServer(node, Inspect, 'async_test_inspect', s.execute_async)
        client = ActionClient(node, Inspect, 'async_test_inspect')
        ex = SingleThreadedExecutor()
        ex.add_node(node)
        spin = threading.Thread(target=ex.spin, daemon=True)
        spin.start()
        assert client.wait_for_server(5.0)
        got = threading.Event()
        sent = client.send_goal_async(Inspect.Goal(item_id=7))
        sent.add_done_callback(lambda f: f.result().get_result_async().add_done_callback(
            lambda r: (setattr(got, 'result', r.result().result), got.set())))
        assert got.wait(10.0)
        assert got.result.ok and got.result.note == '7'
        ex.shutdown()
        node.destroy_node()
    finally:
        rclpy.try_shutdown()


def scan_with_start(*_, on_point=None, on_start=None, **__):
    check9 = {'kind': MeasurePoint.CHECK9, 'parent_idx': 15, 'x_mm': 485.0, 'y_mm': -25.5}
    on_start(check9)
    on_point(check9)
    return scan(on_point=lambda _p: None)


@patch('seat_inspection.inspect_server.measurement_points', return_value=[])
@patch('seat_inspection.inspect_server.save_scan', side_effect=scan_with_start)
@patch('seat_inspection.inspect_server.DsrDriver')
def test_feedback_names_the_point_being_pressed(driver, save, points):
    driver.return_value.compliance_active = False
    driver.return_value.robot_state.return_value = 1
    driver.return_value.request.return_value.status = 0
    s, h = server(), MagicMock(request=Inspect.Goal(item_id=4), is_cancel_requested=False)
    assert s.execute(h).ok
    details = [c.args[0].detail for c in h.publish_feedback.call_args_list]
    assert 'CHECK9 #15 누르는 중 (485.0, -25.5)' in details


def scan_with_events(*_, on_point=None, on_start=None, on_event=None, **__):
    on_event('suspects', [9, 15])
    on_event('region', {'parent_idx': 15, 'status': 'ANOMALY'})
    on_event('region', {'parent_idx': 9, 'status': 'ANOMALY', 'small': True})
    on_start({'kind': MeasurePoint.CHECK9, 'parent_idx': 9, 'x_mm': 545.0, 'y_mm': -49.5})
    return scan(on_point=lambda _p: None)


@patch('seat_inspection.inspect_server.measurement_points', return_value=[])
@patch('seat_inspection.inspect_server.save_scan', side_effect=scan_with_events)
@patch('seat_inspection.inspect_server.DsrDriver')
def test_check9_details_carry_suspects_and_results(driver, save, points):
    driver.return_value.compliance_active = False
    driver.return_value.robot_state.return_value = 1
    driver.return_value.request.return_value.status = 0
    s, h = server(), MagicMock(request=Inspect.Goal(item_id=4), is_cancel_requested=False)
    assert s.execute(h).ok
    details = [c.args[0].detail for c in h.publish_feedback.call_args_list]
    assert 'CHECK9 시작 · 의심 9, 15' in details
    assert 'CHECK9 #15 이상 · 의심 9, 15 · 이상 15' in details
    assert ('CHECK9 #9 누르는 중 (545.0, -49.5) · 의심 9, 15 · 이상 15 · 작은 기공 9'
            in details)
