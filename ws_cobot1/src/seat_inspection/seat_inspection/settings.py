"""측정 파라미터의 기본값과 모드별 실행 조건을 관리한다."""

import math

from rclpy.parameter import Parameter


DEFAULTS = {
    'start_pose': [335.0, -97.5, 174.7, 47.85, 179.97, -132.18],
    'transfer_z_mm': 443.0,
    'item_id': 0,
    'count_x': 5,
    'count_y': 6,
    'spacing_x_mm': 60.0,
    'spacing_y_mm': 48.0,
    'execute': False,
    'force_test': False,
    'robot_namespace': 'dsr01',
    'controller_name': 'dsr_controller2',
    'output_dir': 'seat_test_results',
    'descent_depth_mm': 40.0,
    'max_compliance_depth_mm': 0.0,
    'contact_force_n': 2.0,
    'target_force_n': 10.0,
    'stiffness_reference_file': '',
    'board_z_mm': Parameter.Type.DOUBLE,
    'max_force_n': 20.0,
    'travel_velocity_mm_s': 0.0,
    'travel_acceleration_mm_s2': 0.0,
    'probe_velocity_mm_s': 0.0,
    'acceleration_mm_s2': 0.0,
    'depth_range_start_mm': 0.0,
    'depth_range_end_mm': 0.0,
    'compliance_stiffness': [3000.0, 3000.0, 3000.0, 200.0, 200.0, 200.0],
    'service_timeout_s': 2.0,
    'motion_timeout_s': 30.0,
}


# YAML과 명령행 값을 읽어 힘·거리·속도 제한을 검증한다.
def read_settings(node, *, validate_motion=False):
    """Read a fixed configuration for this scan and validate its limits."""
    settings = {
        name: node.declare_parameter(name, default).value
        for name, default in DEFAULTS.items()
    }
    if not 0 <= settings['item_id'] <= 0xffffffff:
        raise ValueError('item_id must fit uint32')
    pose = settings['start_pose']
    if len(pose) != 6 or not all(map(math.isfinite, pose)):
        raise ValueError('start_pose must contain six finite values (mm and degrees)')
    board_z = settings['board_z_mm']
    if board_z is not None and (not math.isfinite(board_z) or board_z >= pose[2]):
        raise ValueError('board_z_mm must be finite and below the measurement start')
    if settings['force_test']:
        settings.update(count_x=1, count_y=1, descent_depth_mm=10.0)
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
        for name in ('max_compliance_depth_mm', 'contact_force_n'):
            require_positive(settings, name)
        if not settings['contact_force_n'] < settings['target_force_n'] < settings['max_force_n']:
            raise ValueError('Require contact_force_n < target_force_n < max_force_n')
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
