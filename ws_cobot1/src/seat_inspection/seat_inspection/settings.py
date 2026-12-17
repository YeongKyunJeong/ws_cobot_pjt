"""측정 파라미터의 기본값과 모드별 실행 조건을 관리한다."""

import math

from rclpy.parameter import Parameter

from .parameters import DEFAULTS


SCAN_KEYS = """
    gripper_check9 check9_step_x_mm check9_step_y_mm gripper_footprint_x_mm
    gripper_footprint_y_mm check9_merge_mm check9_overlap_mm band_forces_n
    check9_targeted check9_targets inner_scale_pct edge_scale_pct
    inner_normal_max_pct edge_normal_max_pct press_scale_multiplier check9_scale_multiplier
    work_depths_mm slope_grid_mm height_deviation_mm height_slope_x sample_bin_mm air_z_mm
    start_pose transfer_z_mm count_x count_y item_id spacing_x_mm spacing_y_mm
    robot_namespace controller_name output_dir descent_depth_mm max_compliance_depth_mm
    contact_force_n target_force_n stiffness_reference_file max_force_n travel_velocity_mm_s
    travel_acceleration_mm_s2 probe_velocity_mm_s acceleration_mm_s2 depth_range_start_mm
    depth_range_end_mm compliance_stiffness service_timeout_s motion_timeout_s
    motion_poll_s standby_poll_s feedback_poll_s
    force_test_depth_mm sheet_side_mm check9_step_mm stiffness_min_pct
    stiffness_mad_multiplier thickness_threshold_mm travel_rotation_deg_s compliance_transition_s
    probe_start_delay_s probe_max_force_n probe_rt_topic probe_rt_timeout_s probe_rt_queue_size
""".split()


# YAML과 명령행 값을 읽어 힘·거리·속도 제한을 검증한다.
def read_settings(node, *, validate_motion=False):
    """Read a fixed configuration for this scan and validate its limits."""
    settings = {
        name: node.declare_parameter(name, DEFAULTS[name]).value
        for name in SCAN_KEYS
    }
    require_positive(settings, 'probe_rt_timeout_s')
    if type(settings['probe_rt_queue_size']) is not int or settings['probe_rt_queue_size'] < 2:
        raise ValueError('Invalid probe_rt_queue_size')
    if not settings['probe_rt_topic']:
        raise ValueError('Missing probe_rt_topic')
    # Never activate motion implicitly from the packaged defaults.
    for mode in ('execute', 'force_test'):
        settings[mode] = node.declare_parameter(mode, False).value
    settings['board_z_mm'] = node.declare_parameter('board_z_mm', Parameter.Type.DOUBLE).value
    for key, upper in (('motion_poll_s', 0.02), ('standby_poll_s', 0.1),
                       ('feedback_poll_s', 0.05)):
        if not 0 < settings[key] <= upper:
            raise ValueError(f'{key} must be positive and at most {upper} seconds')
    for name in ('force_test_depth_mm', 'sheet_side_mm', 'check9_step_mm', 'stiffness_min_pct',
                 'stiffness_mad_multiplier', 'thickness_threshold_mm', 'travel_rotation_deg_s',
                 'compliance_transition_s', 'probe_start_delay_s'):
        require_positive(settings, name)
    if settings['travel_rotation_deg_s'] > 60 or settings['force_test_depth_mm'] > 10:
        raise ValueError('Rotation speed or force test depth exceeds its limit')
    if not 0 <= settings['item_id'] <= 0xffffffff:
        raise ValueError('item_id must fit uint32')
    pose = settings['start_pose']
    if len(pose) != 6 or not all(map(math.isfinite, pose)):
        raise ValueError('start_pose must contain six finite values (mm and degrees)')
    board_z = settings['board_z_mm']
    if board_z is not None and (not math.isfinite(board_z) or board_z >= pose[2]):
        raise ValueError('board_z_mm must be finite and below the measurement start')
    if settings['force_test']:
        settings.update(count_x=1, count_y=1, descent_depth_mm=settings['force_test_depth_mm'])
    for axis in ('x', 'y'):
        if settings[f'count_{axis}'] < 1:
            raise ValueError(f'count_{axis} must be positive')
        require_positive(settings, f'spacing_{axis}_mm')

    if settings['execute'] or validate_motion:
        transfer_z = settings['transfer_z_mm']
        if not math.isfinite(transfer_z) or transfer_z <= pose[2]:
            raise ValueError('transfer_z_mm must be above the measurement start height')
        for name in (
            'descent_depth_mm',
            'max_force_n', 'travel_velocity_mm_s', 'probe_velocity_mm_s',
            'acceleration_mm_s2', 'service_timeout_s', 'motion_timeout_s',
        ):
            require_positive(settings, name)
        if settings['travel_acceleration_mm_s2'] != 0:
            require_positive(settings, 'travel_acceleration_mm_s2')
        if settings['force_test']:
            return settings
        for name in ('max_compliance_depth_mm', 'contact_force_n', 'probe_max_force_n'):
            require_positive(settings, name)
        if not (settings['contact_force_n'] < settings['target_force_n']
                < settings['probe_max_force_n']):
            raise ValueError('Require contact_force_n < target_force_n < probe_max_force_n')
        start = settings['depth_range_start_mm']
        end = settings['depth_range_end_mm']
        if not 0.0 <= start < end <= settings['max_compliance_depth_mm']:
            raise ValueError('Set a valid depth comparison interval within max compliance depth')
        stiffness = settings['compliance_stiffness']
        if len(stiffness) != 6 or not all(math.isfinite(v) and v > 0 for v in stiffness):
            raise ValueError('compliance_stiffness must have six positive finite values')
    return settings


# 거리, 힘, 시간처럼 양수여야 하는 설정에서 0 이하와 비유한 값을 거른다.
def require_positive(settings, name):
    """Reject unset and invalid positive numeric parameters."""
    if not math.isfinite(settings[name]) or settings[name] <= 0:
        raise ValueError(f'{name} must be positive and finite')
