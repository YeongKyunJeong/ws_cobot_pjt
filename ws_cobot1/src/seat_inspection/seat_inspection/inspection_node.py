"""Standalone indenter cycles. No inspection goal is accepted by this entry point yet."""

from threading import Thread

import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from seat_motion.gripper import Gripper

from .dsr_driver import DsrDriver
from .indenter import (
    approach_path, HOLDER_CLEARANCE_MM, pick_indenter, pickup_path, read_pickup_settings,
    RELEASE_APPROACH_MM, return_indenter, transfer_path, validate_return_speeds,
)
from .scan import measurement_points, save_scan
from .settings import read_settings


def run_cycle(node, driver, gripper, settings):
    """Keep one driver and the measured home orientation through the whole cycle."""
    log = node.get_logger()
    home = pick_indenter(driver, gripper, settings, stage=log.info)
    if settings['pickup_scan_return']:
        def put_back(last_hover):
            log.info('indenter_return')
            return_indenter(driver, gripper, settings, home, last_hover)

        save_scan(node, settings, measurement_points(settings), driver=driver,
                  after_scan=put_back)
        log.info('Indenter released. Stopped 200 mm above holder.')
    elif settings['pickup_to_start']:
        log.info('At inspection start with gripper closed. No measurement started.')
    else:
        log.info('Seating complete. Gripper remains closed at the holder.')


def main(args=None):
    """Preview by default. Run only the selected cycle."""
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = Node('inspection_node')
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(node)
    spin = Thread(target=executor.spin)
    try:
        settings = read_settings(node)
        settings.update(read_pickup_settings(node))
        log = node.get_logger()
        cycle = settings['pickup_scan_return']
        transfer = settings['pickup_to_start'] or cycle
        if sum((settings['pickup_only'], settings['pickup_to_start'], cycle)) > 1:
            raise ValueError('Choose exactly one pickup mode')
        if not settings['execute']:
            xyz = settings.get('indenter_pose')
            if xyz is not None and len(xyz) >= 3:
                log.info(f'Holder BASE XYZ: {list(xyz[:3])}, home ABC, '
                         f'approach/return Z={xyz[2] + HOLDER_CLEARANCE_MM:.2f} mm')
                if cycle:
                    log.info(f'Preview return Z (mm): {xyz[2] + HOLDER_CLEARANCE_MM:.2f} -> '
                             f'{xyz[2] + RELEASE_APPROACH_MM:.2f} stop -> '
                             f'{xyz[2]:.2f} open -> {xyz[2] + HOLDER_CLEARANCE_MM:.2f}')
            if transfer:
                log.info(f"Inspection start (BASE): {settings['start_pose']}")
            try:
                above, pose = pickup_path(settings)
                route = approach_path(settings['pickup_home_pose'], above)
                log.info(f'Preview only: home -> {route} -> open -> {pose} -> grip -> level')
                if transfer:
                    route = transfer_path(settings)
                    log.info(f'Preview only: transfer -> {route[:-1] if cycle else route}')
            except ValueError as error:
                log.info(f'Preview only. {error}')
            return 0
        if not (settings['pickup_only'] or transfer) or settings['force_test']:
            raise ValueError('Select one pickup mode and disable force_test')
        if cycle:
            validate_return_speeds(settings)
        pickup_path(settings)
        driver = DsrDriver(node, settings)
        gripper = Gripper(node, callback_group=driver.client_group)
        spin.start()
        run_cycle(node, driver, gripper, settings)
        return 0
    except (Exception, KeyboardInterrupt) as error:
        node.get_logger().error(str(error) or type(error).__name__)
        return 1
    finally:
        executor.shutdown()
        if spin.is_alive():
            spin.join()
        node.destroy_node()
        rclpy.try_shutdown()
