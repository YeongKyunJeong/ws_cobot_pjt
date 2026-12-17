"""Direct gripper scans and optional indenter cycles."""

from threading import Thread

import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from seat_motion.gripper import Gripper, MAX_WIDTH_MM

from .bands import validate_bands
from .dsr_driver import DsrDriver
from .indenter import (
    approach_path, pick_indenter, pickup_path, read_pickup_settings,
    recover_at_holder, release_at_holder, return_indenter, return_path,
    transfer_path, validate_return_speeds,
)
from .parameters import DEFAULTS
from .scan import measurement_points, save_scan
from .settings import read_settings


def run_cycle(node, driver, gripper, settings):
    """Keep one driver and the measured home orientation through the whole cycle."""
    log = node.get_logger()
    if settings.get('gripper_scan'):
        driver.wait_until_ready()
        if not gripper.ready():
            raise RuntimeError('RG2 driver unavailable')
        if (driver.compliance_active or driver.robot_state() != 1
                or driver.request('motion/check_motion').status != 0):
            raise RuntimeError('Direct scan requires stationary position control')
        driver.pickup_tcp_pose()
        gripper.move(settings['gripper_scan_width_mm'])
        save_scan(node, settings, measurement_points(settings), driver=driver)
        log.info('Direct scan complete. RG2 closed at last measurement clearance.')
        return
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
        log.info('Indenter released. Stopped at holder clearance.')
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
    # Blocking robot and RG2 calls run on main. Spin callbacks directly on one
    # dedicated thread so RT samples cannot pile up in a worker pool.
    executor = SingleThreadedExecutor()
    executor.add_node(node)
    spin = Thread(target=executor.spin)
    try:
        settings = read_settings(node, validate_motion=True)
        settings.update(read_pickup_settings(node))
        log = node.get_logger()
        for name in ('gripper_scan', 'gripper_scan_width_mm', 'use_indenter'):
            settings[name] = node.declare_parameter(name, DEFAULTS[name]).value
        cycle = settings['pickup_scan_return']
        transfer = settings['pickup_to_start'] or cycle or settings['resume_to_start']
        if sum((settings['gripper_scan'], settings['pickup_only'], settings['pickup_to_start'],
                cycle, settings['grip_only'], settings['release_at_holder_only'],
                settings['release_and_retreat'], settings['resume_to_start'])) != 1:
            raise ValueError('Choose exactly one inspection mode')
        if settings['force_test']:
            raise ValueError('Disable force_test for pickup')
        if settings['gripper_scan'] and settings['use_indenter']:
            raise ValueError('gripper_scan requires use_indenter=false')
        if cycle and not settings['use_indenter']:
            settings.update(gripper_scan=True, pickup_scan_return=False)
        if settings['gripper_scan']:
            if settings['gripper_check9']:
                validate_bands(settings)
                if (settings['count_x'], settings['count_y']) != (5, 6):
                    raise ValueError('Gripper CHECK9 requires the PRESS27 grid')
                mode = (f"targeted {settings['check9_targets']}" if settings['check9_targeted']
                        else 'blind, no region limit')
                log.info(f"physical_v1 PRESS27 -> CHECK9 {settings['check9_step_x_mm']} x "
                         f"{settings['check9_step_y_mm']} mm, {mode}")
            width = settings['gripper_scan_width_mm']
            if not 0 <= width <= MAX_WIDTH_MM:
                raise ValueError('Invalid RG2 scan width')
            log.info(f"Direct RG2 scan: close to {width} mm -> BASE {settings['start_pose']} "
                     '-> scan -> last hover. No home or holder motion.')
            if not settings['execute']:
                return 0
        elif preview_indenter(settings, log, cycle, transfer):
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


def preview_indenter(settings, log, cycle, transfer):
    """Validate the holder route only for operations that use the indenter."""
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
            return True
        if settings['release_and_retreat']:
            log.info(f'Preview only: if on transfer line, return to {above}, '
                     f"descend via Z={pose[2]+settings['release_approach_mm']:.2f} "
                     f'to Z={pose[2]:.2f}, verify stop, open RG2, confirm open, '
                     f'lift vertically to Z={above[2]:.2f} mm, no home')
            return True
        if settings['release_at_holder_only']:
            log.info(f'Preview only: open at {pose}, no home or arm movement')
            return True
        xyz = settings.get('indenter_pose')
        if xyz is not None and len(xyz) >= 3:
            log.info(f'Holder BASE XYZ: {list(xyz[:3])}, home ABC, '
                     f'approach/return Z={above[2]:.2f} mm')
            if cycle:
                top, pause, release = return_path(settings, settings['pickup_home_pose'])
                log.info(f'Preview return: last hover -> {top} -> Z={pause[2]:.2f} stop '
                         f'-> Z={release[2]:.2f} open -> Z={top[2]:.2f}')
        if transfer:
            log.info(f"Inspection start (BASE): {settings['start_pose']}")
        log.info('Preview only: controller user home -> move_wait -> standby. '
                 'Route below uses the nominal preview pose.')
        route = approach_path(settings['pickup_home_pose'], above)
        end = 'hold' if settings['grip_only'] else 'level'
        log.info(f'Preview only: home -> {route} -> open -> {pose} -> grip -> {end}')
        if transfer:
            path = transfer_route
            log.info(f'Preview only: transfer -> {path}')
        return True
    return False
