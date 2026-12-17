"""Shared point metadata and conversion to the team's ROS message."""

from math import isfinite

from seat_interfaces.msg import MeasurePoint


def new_point(pose, *, item_id, kind, point_idx=-1, zone=0):
    """Keep the target pose in BASE, including the approach orientation."""
    return {
        'item_id': item_id, 'kind': kind, 'point_idx': point_idx, 'zone': zone,
        'tool': MeasurePoint.INDENTER, 'target_pose': list(pose),
        'x_mm': float(pose[0]), 'y_mm': float(pose[1]), 'ok': False,
        'status': 'NOT_MEASURED',
    }


def stiffness_pct(point):
    """Stiffness %, + = harder. NaN until the reference is known, never 0."""
    # Gripper scan: the 7-22 N band stiffness loss against the same-sheet group
    # median (physical_loss_pct['late_k'], + = softer), sign flipped.
    # Indenter scan: relative_stiffness_pct against the good-sheet reference.
    value = point.get('relative_stiffness_pct')
    if value is None:
        loss = (point.get('physical_loss_pct') or {}).get('late_k')
        value = None if loss is None else -loss
    return float(value) if value is not None and isfinite(value) else float('nan')


def to_measure_point(point, *, uncalibrated=False):
    """Convert a completed attempt. Missing thickness must never appear as valid zero."""
    msg = MeasurePoint()
    if point['status'] in ('NOT_MEASURED', 'IN_PROGRESS'):
        raise ValueError('Measurement is not finished')
    if point['kind'] == MeasurePoint.PRESS27:
        if not 1 <= point['point_idx'] <= 27:
            raise ValueError('PRESS27 requires point_idx 1..27')
    elif point['point_idx'] != -1:
        raise ValueError('Additional measurements require point_idx=-1')
    for key in ('item_id', 'kind', 'point_idx', 'zone', 'tool', 'x_mm', 'y_mm', 'ok'):
        setattr(msg, key, point[key])
    for key in ('contact_z_mm', 'depth_mm', 'force_n'):
        value = point.get(key)
        if key == 'contact_z_mm' and value is None and uncalibrated:
            msg.contact_z_mm = float('nan')
            continue
        if value is None and not msg.ok:
            continue
        if value is None or not isfinite(value):
            raise ValueError(f'Missing or invalid {key}. Check board_z_mm and measurement.')
        setattr(msg, key, float(value))
    msg.stiffness_pct = stiffness_pct(point)
    if msg.kind == MeasurePoint.CURVE and msg.ok:
        samples = point['samples']
        if not samples:
            raise ValueError('CURVE requires paired displacement and force samples')
        msg.curve_disp_mm = [float(s['depth_mm']) for s in samples]
        msg.curve_f_n = [float(s['force_n']) for s in samples]
    return msg


def to_live_point(point, sample):
    """
    One sample of a stroke in progress for /inspection/live (HMI live view).

    ok is always false and contact_z_mm, stiffness_pct are NaN: only the finished
    point on /inspection/point carries the result.
    """
    msg = MeasurePoint()
    for key in ('item_id', 'kind', 'point_idx', 'zone', 'tool', 'x_mm', 'y_mm'):
        setattr(msg, key, point[key])
    msg.ok = False
    msg.force_n = float(sample['force_n'])
    msg.depth_mm = float(sample['depth_mm'])
    msg.contact_z_mm = float('nan')
    msg.stiffness_pct = float('nan')
    return msg
