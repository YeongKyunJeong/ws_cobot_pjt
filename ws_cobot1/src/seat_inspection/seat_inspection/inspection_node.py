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
    recover_at_holder, release_at_holder, return_indenter, return_path,
    transfer_path, validate_return_speeds,
)
from .scan import measurement_points, save_scan
from .settings import read_settings


def run_cycle(node, driver, gripper, settings):
    """Keep one driver and the measured home orientation through the whole cycle."""
    log = node.get_logger()
    if settings.get('release_and_retreat') or settings.get('resume_to_start'):
        recover_at_holder(driver, gripper, settings, log.info)
        return
    if settings.get('release_at_holder_only'):
        release_at_holder(driver, gripper, settings)
        log.info('Holder release complete. No arm motion requested.')
        return
    home = pick_indenter(driver, gripper, settings, stage=log.info)
    if settings['pickup_scan_return']:
        def put_back(last_hover):
            log.info('indenter_return')
            return_indenter(driver, gripper, settings, home, last_hover)

        save_scan(node, settings, measurement_points(settings), driver=driver,
                  after_scan=put_back)
        log.info('Indenter released. Stopped 200 mm above holder.')
    elif settings.get('grip_only'):
        log.info('Stopped closed at holder. No seating or lift requested.')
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
        settings = read_settings(node, validate_motion=True)
        settings.update(read_pickup_settings(node))
        log = node.get_logger()
        cycle = settings['pickup_scan_return']
        transfer = settings['pickup_to_start'] or cycle or settings['resume_to_start']
        if sum((settings['pickup_only'], settings['pickup_to_start'], cycle,
                settings['grip_only'], settings['release_at_holder_only'],
                settings['release_and_retreat'], settings['resume_to_start'])) != 1:
            raise ValueError('Choose exactly one pickup mode')
        if settings['force_test']:
            raise ValueError('Disable force_test for pickup')
        above, pose = pickup_path(settings)
        if cycle:
            validate_return_speeds(settings)
        if transfer:
            transfer_route = transfer_path(settings)
            log.info(f"Direct transfer: {settings['travel_velocity_mm_s']} mm/s, "
                     f'target BASE {transfer_route[-1]}')
        seating = ('BASE -Z force, no velocity cap' if settings['seating_force_control']
                   else f"compliant MoveLine {settings['seating_velocity_mm_s']} mm/s, "
                   f"press={settings['seating_press_s']} s")
        if settings['release_and_retreat']:
            log.info('Holder return: position control, no application Fz check')
        else:
            log.info(f"Pickup configuration: grip={settings['indenter_grip_width_mm']} mm, "
                     f"target={settings['seating_target_n']} N,"
                     f" approach_limit={settings['pickup_approach_limit_n']} N, "
                     f"relative_limit={settings['seating_relative_limit_n']} N, "
                     f"stroke={settings['seating_travel_mm']} mm, "
                     f'seating={seating}, '
                     f"timeout={settings['seating_timeout_s']} s")
        if not settings['execute']:
            if settings['resume_to_start']:
                log.info(f'Preview only: keep grip, no home, resume -> {transfer_route}')
                return 0
            if settings['release_and_retreat']:
                log.info(f'Preview only: if on transfer line, return to {above}, '
                         f'descend via Z={pose[2]+10:.2f} '
                         f'to Z={pose[2]:.2f}, verify stop, open RG2, confirm open, '
                         f'lift vertically to Z={above[2]:.2f} mm, no home')
                return 0
            if settings['release_at_holder_only']:
                log.info(f'Preview only: open at {pose}, no home or arm movement')
                return 0
            xyz = settings.get('indenter_pose')
            if xyz is not None and len(xyz) >= 3:
                log.info(f'Holder BASE XYZ: {list(xyz[:3])}, home ABC, '
                         f'approach/return Z={xyz[2] + HOLDER_CLEARANCE_MM:.2f} mm')
                if cycle:
                    top, pause, release = return_path(settings, settings['pickup_home_pose'])
                    log.info(f'Preview return: last hover -> {top} -> Z={pause[2]:.2f} stop '
                             f'-> Z={release[2]:.2f} open -> Z={top[2]:.2f}')
            if transfer:
                log.info(f"Inspection start (BASE): {settings['start_pose']}")
            log.info('Preview only: if away from home, controller move_home(target=1) '
                     f'then verify BASE {settings["pickup_home_pose"]}')
            route = approach_path(settings['pickup_home_pose'], above)
            end = 'hold' if settings['grip_only'] else 'level'
            log.info(f'Preview only: home -> {route} -> open -> {pose} -> grip -> {end}')
            if transfer:
                path = transfer_route
                log.info(f'Preview only: transfer -> {path}')
            return 0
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
