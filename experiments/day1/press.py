"""한 점 누르기와 착좌 확인. 화요일에 seat_motion 의 scan 액션으로 옮길 코드."""
from common import make_note, with_z
from robot import SafetyError


class NoContact(RuntimeError):
    """search_depth 안에서 접촉을 못 찾음."""


def _floor(robot, z):
    """목표 z 를 로봇 z 하한 안으로 자른다 (도마 기준점처럼 하한 가까운 곳)."""
    return z if robot.z_floor is None else max(z, robot.z_floor)


def press_point(robot, cfg, log, *, base_pose, point_id, xy, surface_z,
                target_n=None, mode='press', trial=0, rigid=False, unload=False,
                approach_vel=None, tare=None, note_extra=None):
    """한 점을 눌러 접촉 높이(두께)와 눌린 깊이(강성)를 잰다.

    base_pose : 그 점의 베이스 자세 (x, y, 자세만 씀)
    xy        : 기록용 좌표 (스펀지 좌표 또는 기준점 이름 대신 쓸 값)
    surface_z : 예측 표면 z
    mode      : 'press' 목표 힘까지 눌러 유지·판독 / 'curve' curve_max_n 까지 (z, f) 연속 기록
    rigid     : 도마처럼 딱딱한 곳 (최대 깊이 rigid_max_depth)
    unload    : 누른 뒤 같은 속도로 올리며 기록 (올릴 때·내릴 때 차이)
    반환 dict: contact_z, depth, f_read, fmax, air_f, dt, curve[(z, f, phase)]
    """
    pc = cfg['press']
    if target_n is None:
        target_n = pc['curve_max_n'] if mode == 'curve' else pc['target_n']
    if target_n > pc['force_max']:
        raise SafetyError(f'목표 힘 {target_n}N 이 상한 {pc["force_max"]}N 보다 큼')
    tare = pc['tare_each_point'] if tare is None else tare
    approach_vel = approach_vel or pc['approach_vel']
    max_depth = pc['rigid_max_depth'] if rigid else cfg['sponge']['thickness'] * pc['max_depth_ratio']
    x, y = xy
    t0 = robot.now()
    extra = note_extra or {}

    def rec(s, phase, contact_z=None):
        t, p, f = s
        log.log(t, trial, point_id, x, y, p[2], f, phase,
                make_note(depth=(contact_z - p[2]) if contact_z is not None else None))

    # 1) 점 위 안전 높이 → 정지 → 영점
    safe = with_z(base_pose, surface_z + pc['safe_height'])
    robot.move(safe)
    air_f = None
    if tare:
        before = robot.do_tare()
        air_f = before[2]
        log.log(robot.now(), trial, point_id, x, y, safe[2], air_f, 'air', make_note(tare=1))

    # 2) 예측 높이 + 여유까지 빠르게
    robot.move(with_z(base_pose, surface_z + pc['fast_margin']), vel=pc['fast_vel'])

    # 3) 접근 속도로 내려가며 contact_n 넘으면 정지
    hit, hit_pos, samples = robot.move_until(
        with_z(base_pose, _floor(robot, surface_z - pc['search_depth'])), pc['contact_n'], approach_vel)
    for s in samples:
        rec(s, 'approach')
    if not hit:
        robot.move(safe)
        log.log(robot.now(), trial, point_id, x, y, None, None, 'fail', make_note(reason='no_contact'))
        raise NoContact(f'{point_id}: 예측 표면 아래 {pc["search_depth"]}mm 까지 접촉 없음')
    contact_z = hit_pos[2]

    # 4) 목표 힘까지 누름
    curve = []
    floor_z = _floor(robot, contact_z - max_depth)
    try:
        if pc['method'] == 'force' and mode != 'curve':
            robot.compliance_on(pc['compliance_stx'])
            robot.force_on(target_n, ramp_s=1.0)
            load_end = robot.now() + 1.0
            while robot.now() < load_end:
                s = robot.sample()
                rec(s, 'load', contact_z)
                _check_limits(s, pc, floor_z, robot)
            method = 'force'
        else:
            hit, _, samples = robot.move_until(with_z(base_pose, floor_z), target_n, pc['press_vel'])
            for s in samples:
                rec(s, 'load', contact_z)
                curve.append((s[1][2], s[2], 'load'))
            if not hit:
                raise SafetyError(f'{point_id}: 최대 깊이 {max_depth:.1f}mm 까지 눌러도 {target_n}N 미달')
            method = 'velocity'

        # 5) 유지 → 판독 구간 평균
        hold = []
        end = robot.now() + pc['hold_s']
        last = None
        while robot.now() < end:
            s = robot.sample()
            _check_limits(s, pc, floor_z, robot)
            key = (round(s[1][2], 4), round(s[2], 4))
            if key != last:             # 값이 바뀐 샘플만 (힘 갱신 약 10Hz)
                hold.append(s)
                rec(s, 'hold', contact_z)
                last = key
        win = [s for s in hold if s[0] >= end - pc['read_s']] or hold[-1:]
        z_read = sum(s[1][2] for s in win) / len(win)
        f_read = sum(s[2] for s in win) / len(win)
    finally:
        robot.force_off()
        robot.compliance_off()

    # 6) 올리며 기록
    if unload:
        _, _, samples = robot.move_until(with_z(base_pose, contact_z + 2.0), 1e9, pc['press_vel'])
        for s in samples:
            rec(s, 'unload', contact_z)
            curve.append((s[1][2], s[2], 'unload'))

    # 7) 복귀
    robot.move(safe)
    fmax = max([c[1] for c in curve] + [s[2] for s in hold])
    depth = contact_z - z_read
    dt = robot.now() - t0
    log.log(robot.now(), trial, point_id, x, y, contact_z, f_read, 'result',
            make_note(depth=depth, contact_z=contact_z, f_read=f_read, fmax=fmax,
                      air_f=air_f, dt=dt, target=float(target_n), method=method,
                      mode=mode, **extra))
    return dict(contact_z=contact_z, depth=depth, f_read=f_read, fmax=fmax,
                air_f=air_f, dt=dt, curve=curve, method=method)


def _check_limits(s, pc, floor_z, robot):
    _, p, f = s
    if f > pc['force_max']:
        robot.stop()
        raise SafetyError(f'힘 상한 초과 {f:.1f}N > {pc["force_max"]}N')
    if p[2] < floor_z:
        robot.stop()
        raise SafetyError(f'깊이 상한 초과 z={p[2]:.2f} < {floor_z:.2f}')


def probe_height(robot, cfg, log, *, base_pose, point_id, xy, surface_z, trial=0,
                 approach_vel=None, note_extra=None, search_depth=None):
    """접촉 감지만 해서 끝 높이(접촉 z)를 잰다. 누르지 않음."""
    pc = cfg['press']
    safe = with_z(base_pose, surface_z + pc['safe_height'])
    robot.move(safe)
    if pc['tare_each_point']:
        robot.do_tare()
    robot.move(with_z(base_pose, surface_z + pc['fast_margin']), vel=pc['fast_vel'])
    vel = approach_vel or pc['approach_vel']
    hit, hit_pos, samples = robot.move_until(
        with_z(base_pose, _floor(robot, surface_z - (search_depth or pc['search_depth']))),
        pc['contact_n'], vel)
    for t, p, f in samples:
        log.log(t, trial, point_id, xy[0], xy[1], p[2], f, 'approach')
    robot.move(safe)
    if not hit:
        log.log(robot.now(), trial, point_id, xy[0], xy[1], None, None, 'fail',
                make_note(reason='no_contact'))
        raise NoContact(f'{point_id}: 접촉 없음')
    log.log(robot.now(), trial, point_id, xy[0], xy[1], hit_pos[2], None, 'result',
            make_note(contact_z=hit_pos[2], approach_vel=float(vel), **(note_extra or {})))
    return hit_pos[2]


def seat_check(robot, cfg, log, poses, trial=0, ref=None):
    """기준점 확인: 기준점을 seat_check_n(기본 5N, 28N)으로 눌러 끝 높이를 잰다.

    반환 dict: lo_z, hi_z (각 힘에서 끝 높이), delta (= lo_z − hi_z, 끝·사슬 눌림)

    그리퍼 끝: 손가락 끝(패드)이 큰 힘에서 더 눌리는 양.
    """
    ref = ref or cfg['press']['rigid_ref']
    pose = poses[ref]
    out = {}
    lo, hi = cfg['press']['seat_check_n']
    for n in (lo, hi):
        r = press_point(robot, cfg, log, base_pose=pose, point_id=f'seat_{ref}', xy=(0.0, 0.0),
                        surface_z=pose[2], target_n=float(n), trial=trial, rigid=True,
                        note_extra={'seat_n': float(n)})
        out[n] = r['contact_z'] - r['depth']
    delta = out[lo] - out[hi]
    log.log(robot.now(), trial, f'seat_{ref}', 0.0, 0.0, None, None, 'seat_check',
            make_note(seat_delta=delta, lo_z=out[lo], hi_z=out[hi]))
    return dict(lo_z=out[lo], hi_z=out[hi], delta=delta)
