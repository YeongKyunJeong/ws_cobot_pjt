"""시험 1 (t11~t110) 과 시험 2 (t2_cycle). 각 함수는 ctx 를 받는다.

ctx: robot, cfg, poses, log(CsvLogger), args(argparse), ask(확인 함수)
"""
from algo import boundary_search
from common import (grid27, make_note, offset_xy, require_poses, serpentine,
                    sponge_to_base, with_z)
from press import NoContact, press_point, probe_height, seat_check


def _sponge_press(ctx, xy, point_id, trial, **kw):
    cfg, poses = ctx.cfg, ctx.poses
    pose = sponge_to_base(cfg, poses, xy[0], xy[1])
    return press_point(ctx.robot, cfg, ctx.log, base_pose=pose, point_id=point_id, xy=xy,
                       surface_z=poses['sponge_origin'][2], trial=trial, **kw)


def _rest(ctx, seconds, why=''):
    if seconds > 0:
        print(f'  … {seconds:.0f}초 쉼 {why}')
        ctx.robot.sleep(seconds)


def _n(ctx, default):
    return ctx.args.n if getattr(ctx.args, 'n', None) else default


# ---------------------------------------------------------------- 0
def t0_check(ctx):
    """스펀지 좌표가 실제와 맞는지 눈으로 확인: 꼭짓점·E1·E2·가운데 위 hover_mm 로 차례로 이동."""
    require_poses(ctx.poses, ['sponge_origin'])
    size = ctx.cfg['sponge']['size']
    hover = 10.0
    pts = [('원점', (0, 0)), ('x변 끝', (size, 0)), ('반대 꼭짓점', (size, size)), ('y변 끝', (0, size))]
    pts += [(k, tuple(v)) for k, v in ctx.cfg['tests']['t11']['points'].items()]
    pts += [('가운데', (size / 2, size / 2))]
    ctx.ask(f'좌표 확인: {len(pts)}곳을 스펀지 윗면 {hover:g}mm 위로 차례로 이동 (누르지 않음)')
    r = ctx.robot
    top = ctx.poses['sponge_origin'][2]
    r.move(with_z(sponge_to_base(ctx.cfg, ctx.poses, *pts[0][1]), top + ctx.cfg['press']['safe_height']))
    for name, xy in pts:
        b = sponge_to_base(ctx.cfg, ctx.poses, *xy)
        r.move(with_z(b, top + ctx.cfg['press']['safe_height']))
        r.move(with_z(b, top + hover))
        msg = f'  {name} {xy} → 베이스 ({b[0]:.1f}, {b[1]:.1f}): 손가락 끝이 이 점 바로 위인지 보세요'
        ctx.log.log(r.now(), 0, name, xy[0], xy[1], top + hover, None, 'check')
        if ctx.args.yes:
            print(msg)
        else:
            input(msg + ' → 엔터 ')
        r.move(with_z(b, top + ctx.cfg['press']['safe_height']))


# ---------------------------------------------------------------- 1-1
def t11_chain(ctx):
    """윗면 두 점을 스펀지 있을 때·없을 때 각각: 높이 찾기 1회 → 3mm 위에서 target_n 까지 누르기 N회.

    스펀지 있음: 접촉 z = 스펀지 윗면, 깊이 = 스펀지 + 받침 + 팔·손가락
    스펀지 없음: 접촉 z = 블럭판 윗면, 깊이 = 받침 + 팔·손가락 (= 측정 사슬)
    → 두 점의 두께(윗면 − 블럭판), 받침 기울기, 측정 사슬 변위, 반복성
    """
    c = ctx.cfg['tests']['t11']
    require_poses(ctx.poses, ['sponge_origin'])
    trials = _n(ctx, c['trials'])
    pts = c['points']
    top = ctx.poses['sponge_origin'][2]
    bed_pred = top - ctx.cfg['sponge']['thickness']
    ctx.ask(f'측정 사슬: 점 {", ".join(f"{k}{tuple(v)}" for k, v in pts.items())} (스펀지 좌표)\n'
            f'  ① 스펀지 있음 → ② 스펀지 치우고, 각 점 높이 찾기 1회 + 3mm 위에서 {c["target_n"]}N 까지 {trials}회')
    r = ctx.robot
    for cond in ('sponge', 'bed'):
        if cond == 'bed':
            print('\n  ① 끝. 이제 스펀지를 블럭판에서 치워 주세요 (로봇은 위에서 기다림).')
            if hasattr(r, 'set_sponge'):
                r.set_sponge(False)
            if not ctx.args.yes:
                input('  → 스펀지 치웠으면 엔터 ')
        for name, xy in pts.items():
            pid = f'{name}_{cond}'
            pose = sponge_to_base(ctx.cfg, ctx.poses, *xy)
            # 높이 찾기: 스펀지 없을 때는 예측(원점 z − 두께)이 불확실하므로 위에서 넓게 찾는다
            pred, search = (top, None) if cond == 'sponge' else (bed_pred + c['bed_margin'],
                                                                   c['bed_margin'] * 2)
            z0 = probe_height(r, ctx.cfg, ctx.log, base_pose=pose, point_id=pid, xy=tuple(xy),
                              surface_z=pred, search_depth=search,
                              note_extra={'kind': 'probe', 'cond': cond})
            print(f'  {pid}: 높이 {z0:.2f}')
            for k in range(1, trials + 1):
                res = press_point(r, ctx.cfg, ctx.log, base_pose=pose, point_id=pid, xy=tuple(xy),
                                  surface_z=z0, target_n=c['target_n'], mode='curve', trial=k,
                                  rigid=(cond == 'bed'), unload=True,
                                  note_extra={'kind': 'press', 'cond': cond})
                print(f'    #{k}: 접촉 z={res["contact_z"]:.3f}  {c["target_n"]:.0f}N 깊이 {res["depth"]:.3f}')
    print('\n  끝. 스펀지를 가이드에 맞춰 다시 올리고, sponge_origin 이 바뀌었으면 다시 찍으세요.')


# ---------------------------------------------------------------- 1-2
def t12_tare(ctx):
    """27점 접근 높이에서 공중 힘 3회 (영점 주기 결정)."""
    require_poses(ctx.poses, ['sponge_origin'])
    reads = _n(ctx, ctx.cfg['tests']['t12']['reads'])
    pc = ctx.cfg['press']
    ctx.ask(f'공중 힘: 27점 접근 높이(표면+{pc["safe_height"]}mm)에서 {reads}회씩. 누르지 않음')
    r = ctx.robot
    z = ctx.poses['sponge_origin'][2] + pc['safe_height']
    # 시작할 때 한 번만 영점 → 점마다 남는 공중 힘이 자세에 따른 변화
    r.move(sponge_to_base(ctx.cfg, ctx.poses, 150, 150, z))
    r.do_tare()
    for k in range(1, reads + 1):
        for pid, x, y in serpentine(grid27()):
            r.move(sponge_to_base(ctx.cfg, ctx.poses, x, y, z))
            r.sleep(pc['tare_settle_s'])
            vals = [r.force()[2] for _ in range(pc['tare_samples'])]
            f = sum(vals) / len(vals)
            ctx.log.log(r.now(), k, pid, x, y, z, f, 'air')
        print(f'  {k}/{reads} 회 완료')


# ---------------------------------------------------------------- 1-3
def t13_speed(ctx):
    """도마와 스펀지 위에서 접근 속도별 접촉 높이."""
    c = ctx.cfg['tests']['t13']
    ref = ctx.cfg['press']['rigid_ref']
    require_poses(ctx.poses, [ref, 'sponge_origin'])
    trials = _n(ctx, c['trials'])
    ctx.ask(f'접근 속도 {c["speeds"]} mm/s × {trials}회, 단단한 면 {ref} 와 스펀지 {c["sponge_point"]}')
    sxy = c['sponge_point']
    targets = [('board', ctx.poses[ref], (0.0, 0.0), ctx.poses[ref][2]),
               ('sponge', sponge_to_base(ctx.cfg, ctx.poses, *sxy), tuple(sxy),
                ctx.poses['sponge_origin'][2])]
    for surface, pose, xy, sz in targets:
        for v in c['speeds']:
            for k in range(1, trials + 1):
                z = probe_height(ctx.robot, ctx.cfg, ctx.log, base_pose=pose, point_id=surface,
                                 xy=xy, surface_z=sz, trial=k, approach_vel=float(v),
                                 note_extra={'speed': float(v), 'surface': surface})
                print(f'  {surface} {v}mm/s #{k}: 접촉 z={z:.3f}')


# ---------------------------------------------------------------- 1-4
def t14_force(ctx):
    c = ctx.cfg['tests']['t14']
    require_poses(ctx.poses, ['sponge_origin'])
    trials = _n(ctx, c['trials'])
    ctx.ask(f'목표 힘 {c["forces"]}N × {trials}회, 점 {c["point"]}, 회차 사이 {c["rest_s"]}초')
    for f in c['forces']:
        for k in range(1, trials + 1):
            r = _sponge_press(ctx, c['point'], 'F', k, target_n=float(f),
                              note_extra={'force_set': float(f)})
            print(f'  {f}N #{k}: 깊이 {r["depth"]:.2f}mm')
            _rest(ctx, c['rest_s'], '(회복)')


# ---------------------------------------------------------------- 1-5
def t15_recovery(ctx):
    c = ctx.cfg['tests']['t15']
    require_poses(ctx.poses, ['sponge_origin'])
    trials = _n(ctx, c['trials'])
    ctx.ask(f'회복: 같은 점 {c["point"]} 20N, 간격 {c["intervals"]}초, 간격마다 {trials}회 연속')
    for i, gap in enumerate(c['intervals']):
        if i > 0:
            _rest(ctx, 60, '(간격 바꾸기 전 충분히 회복)')
        for k in range(1, trials + 1):
            r = _sponge_press(ctx, c['point'], f'gap{gap}', k, note_extra={'interval': float(gap)})
            print(f'  간격 {gap}s #{k}: 깊이 {r["depth"]:.2f}mm')
            if k < trials:
                _rest(ctx, gap)


# ---------------------------------------------------------------- 1-6
def t16_repeat(ctx):
    c = ctx.cfg['tests']['t16']
    require_poses(ctx.poses, ['sponge_origin'])
    trials = _n(ctx, c['trials'])
    ctx.ask(f'반복성: 같은 점 {c["point"]} {trials}회')
    for k in range(1, trials + 1):
        r = _sponge_press(ctx, c['point'], 'R', k)
        print(f'  #{k}: 깊이 {r["depth"]:.2f}mm  접촉 z={r["contact_z"]:.2f}')


# ---------------------------------------------------------------- 1-7
def t17_scan(ctx):
    """27점 스캔. --rep 회 반복, 회마다 --angle 만큼 돌려 다시 놓는 건 사람이 하고 엔터."""
    require_poses(ctx.poses, ['sponge_origin'])
    reps, angle, sheet = ctx.args.rep, ctx.args.angle, ctx.args.sheet
    ctx.ask(f'27점 스캔 {reps}회, 시트 {sheet}, 회마다 {angle}° 돌려 재정렬 (사람)')
    pts = serpentine(grid27())
    for k in range(1, reps + 1):
        if k > 1:
            ctx.ask(f'스펀지를 {angle}° 돌려 ㄱ자 가이드에 다시 맞춘 뒤 엔터 ({k}/{reps})', summary=False)
        t0 = ctx.robot.now()
        for pid, x, y in pts:
            try:
                r = _sponge_press(ctx, (x, y), pid, k,
                                  note_extra={'sheet': sheet, 'angle': float(angle * (k - 1))})
                print(f'  {k}회 {pid} ({x:.0f},{y:.0f}): 깊이 {r["depth"]:.2f}  '
                      f'접촉 {r["contact_z"]:.2f}  {r["dt"]:.2f}s')
            except NoContact as e:
                print(f'  {pid}: {e}')
        dt = ctx.robot.now() - t0
        ctx.log.log(ctx.robot.now(), k, 'scan', None, None, None, None, 'scan_time',
                    make_note(total_s=dt, per_point_s=dt / len(pts), sheet=sheet))
        print(f'  {k}회 스캔 {dt:.1f}s (점당 {dt / len(pts):.2f}s)')


# ---------------------------------------------------------------- 1-9
def t19_finger(ctx):
    """1-9 손가락 끝 점검: ① 닫았을 때 틈 ② 누를 때 폼 끼임 관찰 ③ 그리퍼 열고 닫은 뒤 기준점 5N·30N 높이."""
    c = ctx.cfg['tests']['t19']
    ref = ctx.cfg['press']['rigid_ref']
    require_poses(ctx.poses, [ref, 'sponge_origin'])
    lo, hi = ctx.cfg['press']['seat_check_n']
    ctx.ask(f'손가락 끝 점검: ① 틈 입력 ② 스펀지 {c["point"]} {c["pinch_presses"]}회 누르며 끼임 관찰 '
            f'③ 그리퍼 열고 닫기 → 기준점({ref}) {lo:g}N·{hi:g}N 높이 {c["regrip"]}회')
    r, cfg, poses, log = ctx.robot, ctx.cfg, ctx.poses, ctx.log
    ask = not (ctx.args.yes or ctx.args.dry_run)

    # ① 틈
    gap = None
    if ask:
        v = input('  ① 손가락을 끝까지 닫은 상태에서 끝 사이 틈(mm)을 재서 입력 (모르면 엔터): ').strip()
        gap = float(v) if v else None
    log.log(r.now(), 0, 'gap', None, None, None, None, 'gap', make_note(gap_mm=gap))

    # ② 끼임
    r.grip()
    pinch = []
    for k in range(1, c['pinch_presses'] + 1):
        res = _sponge_press(ctx, c['point'], 'pinch', k)
        p = None
        if ask:
            v = input(f'  ② #{k} 깊이 {res["depth"]:.2f}mm. 손가락 사이에 폼이 끼었나요? (y/엔터=아니오): ')
            p = 1 if v.strip().lower().startswith('y') else 0
        pinch.append(p)
        log.log(r.now(), k, 'pinch', None, None, None, None, 'pinch',
                make_note(pinch=p, depth=res['depth']))
    n_pinch = sum(x for x in pinch if x)
    print(f'  ② 끼임 {n_pinch}/{len(pinch)}회' + ('' if ask else ' (관찰 안 함)'))

    # ③ 열고 닫은 뒤 기준점 높이
    for k in range(1, c['regrip'] + 1):
        r.move(with_z(poses[ref], poses[ref][2] + cfg['press']['safe_height']))
        r.release()
        r.grip()
        d = seat_check(r, cfg, log, poses, trial=k, ref=ref)
        print(f'  ③ #{k}: {lo:g}N z={d["lo_z"]:.3f}  {hi:g}N z={d["hi_z"]:.3f}  차 {d["delta"]:.3f}mm')


# ---------------------------------------------------------------- 1-10
def t110_signal(ctx):
    c = ctx.cfg['tests']['t110']
    require_poses(ctx.poses, ['sponge_origin'])
    v25, v20 = ctx.cfg['voids']['V25'], ctx.cfg['voids']['V20']
    parts = ctx.args.part or 'abc'
    ctx.ask(f'기공 신호 (시편 ③): 부분 {parts}. ⓐ V25 중심에서 {c["distances"]}mm '
            f'ⓑ V25·V20·정상점 curve ⓒ 경계 탐색')
    if hasattr(ctx.robot, 'set_specimen'):
        ctx.robot.set_specimen('voids')
    # 정상점 기준 깊이
    ref = [_sponge_press(ctx, c['normal_point'], 'normal', k)['depth'] for k in range(1, 4)]
    ref_depth = sum(ref) / len(ref)
    print(f'  정상점 기준 깊이 {ref_depth:.2f}mm')
    ctx.log.log(ctx.robot.now(), 0, 'normal', *c['normal_point'], None, None, 'ref',
                make_note(ref_depth=ref_depth))

    if 'a' in parts:
        for dist in c['distances']:
            xy = offset_xy(v25['center'], dist, c['direction_deg'])
            for k in range(1, c['trials'] + 1):
                r = _sponge_press(ctx, xy, f'd{dist}', k, note_extra={'dist': float(dist)})
                rate = (r['depth'] - ref_depth) / ref_depth
                ctx.log.log(ctx.robot.now(), k, f'd{dist}', *xy, None, None, 'rate',
                            make_note(dist=float(dist), rate=rate))
                print(f'  ⓐ {dist}mm #{k}: 증가율 {rate * 100:+.1f}%')
    if 'b' in parts:
        for name, xy in (('V25', v25['center']), ('V20', v20['center']),
                         ('normal', c['normal_point'])):
            for k in range(1, c['curve_trials'] + 1):
                r = _sponge_press(ctx, xy, f'curve_{name}', k, mode='curve')
                print(f'  ⓑ {name} #{k}: 곡선 {len(r["curve"])}점')
    if 'c' in parts:
        for name, v in (('V25', v25), ('V20', v20)):
            for k in range(1, c['search_trials'] + 1):
                counter = {'i': 0}

                def measure(x, y, name=name, k=k, counter=counter):
                    counter['i'] += 1
                    r = _sponge_press(ctx, (x, y), f'bs_{name}_{counter["i"]:02d}', k,
                                      note_extra={'search': name})
                    return (r['depth'] - ref_depth) / ref_depth

                res = boundary_search(measure, v['center'], r_max=c['search_r_max'],
                                      n_bisect=c['search_bisect'],
                                      inside_ratio=c['inside_ratio'])
                if res['ok']:
                    ctx.log.log(ctx.robot.now(), k, f'bs_{name}', *res['center'], None, None,
                                'search', make_note(void=name, cx=res['center'][0],
                                                    cy=res['center'][1], two_r=res['two_r'],
                                                    true_d=float(v['diameter']),
                                                    true_x=float(v['center'][0]),
                                                    true_y=float(v['center'][1]),
                                                    presses=len(res['probes'])))
                    print(f'  ⓒ {name} #{k}: 중심 ({res["center"][0]:.1f},{res["center"][1]:.1f}) '
                          f'2r={res["two_r"]:.1f} (정답 {v["diameter"]})')
                else:
                    print(f'  ⓒ {name} #{k}: 실패 - {res["reason"]}')


# ---------------------------------------------------------------- 시험 2
T2_POSES = ['home', 'input_slot_above', 'input_grasp_above', 'input_grasp', 'transfer_via',
            'bed_place_above', 'bed_place', 'push_x_start', 'push_y_start', 'edge_x_probe',
            'edge_y_probe', 'eject_push_start', 'eject_push_end', 'eject_grasp',
            'sort_1', 'sort_2', 'sort_3', 'sponge_origin']


def t2_cycle(ctx):
    c = ctx.cfg['tests']['t2']
    require_poses(ctx.poses, T2_POSES)
    cycles = ctx.args.cycles
    ctx.ask(f'한 사이클 × {cycles}회 ({"연속" if ctx.args.auto else "단계마다 엔터"}). '
            '도구 = 그리퍼 끝')
    r, p, log = ctx.robot, ctx.poses, ctx.log

    for cyc in range(1, cycles + 1):
        sort_slot = f'sort_{(cyc - 1) % 3 + 1}'
        steps = [
            ('1_slot_check', lambda: _slot_check(ctx, c)),
            ('2_pick_carry', lambda: _pick_carry(ctx)),
            ('3_place', lambda: _place(ctx, c)),
            ('4_align', lambda: _align(ctx, c)),
            ('5_ref_scan', lambda: _ref_scan(ctx, cyc)),
            ('6_pen_pick', lambda: _pen_step(ctx, c, '펜 집기·끝 높이')),
            ('7_mark', lambda: _pen_step(ctx, c, '표시 X·△·O')),
            ('8_pen_return', lambda: _pen_step(ctx, c, '펜 반납')),
            ('9_eject', lambda: _eject(ctx, c)),
            ('10_sort', lambda: _sort(ctx, c, sort_slot)),
        ]
        limit = c['cycle_limit_mark_s'] if c['pen'] else c['cycle_limit_s']
        t_cycle = r.now()
        manual = 0
        for name, fn in steps:
            if not ctx.args.auto:
                ctx.ask(f'[사이클 {cyc}] {name} 진행', summary=False)
            t0 = r.now()
            ok, detail = True, ''
            try:
                out = fn()
                detail = out if isinstance(out, str) else ''
                if isinstance(out, tuple):
                    ok, detail = out
            except NoContact as e:
                ok, detail = False, str(e)
            dt = r.now() - t0
            log.log(r.now(), cyc, name, None, None, None, None, 'step',
                    make_note(step=name, dt=dt, ok=int(ok), detail=detail.replace(';', ',')))
            print(f'  [사이클 {cyc}] {name}: {"통과" if ok else "실패"} {dt:.1f}s {detail}')
            if not ok:
                manual += 1
                if ctx.args.auto:
                    break
                ctx.ask('실패. 사람이 정리한 뒤 엔터 (수동 개입 1회로 기록)', summary=False)
        total = r.now() - t_cycle
        log.log(r.now(), cyc, 'cycle', None, None, None, None, 'cycle',
                make_note(total_s=total, manual=manual, limit=limit, pen=int(c['pen'])))
        print(f'  사이클 {cyc}: {total:.1f}s (기준 ≤{limit:g}s{", 표시 포함" if c["pen"] else ""}), '
              f'수동 개입 {manual}회')
        r.move(p['home'])


def _slot_check(ctx, c):
    r, p = ctx.robot, ctx.poses
    a = p['input_slot_above']
    r.move(a)
    r.do_tare()
    hit, pos, _ = r.move_until(with_z(a, a[2] - c['slot_check_depth']), c['slot_check_n'],
                               ctx.cfg['press']['approach_vel'] * 4)
    r.move(a)
    return (True, f'스펀지 있음 z={pos[2]:.1f}') if hit else (False, '빈 칸 (감지 없음)')


def _pick_carry(ctx):
    r, p = ctx.robot, ctx.poses
    r.release()
    r.move(p['input_grasp_above'])
    r.move(p['input_grasp'], vel=30)
    r.grip()
    r.move(p['input_grasp_above'])
    r.move(p['transfer_via'])       # TODO: 연속 경로(블렌딩)로 바꾸면 시간 단축
    r.move(p['bed_place_above'])
    return True, ''


def _place(ctx, c):
    r, p = ctx.robot, ctx.poses
    r.move(p['bed_place'], vel=50)
    r.do_tare()
    r.compliance_on(ctx.cfg['press']['compliance_stx'])
    try:
        hit, pos, samples = r.move_until(with_z(p['bed_place'], p['bed_place'][2] - 20),
                                         c['place_n'], 10.0)
    finally:
        r.compliance_off()
    fmax = max(s[2] for s in samples)
    r.release()
    r.move(p['bed_place_above'])
    ok = hit and fmax <= c['place_n'] * 1.5
    return ok, f'닿은 힘 {fmax:.1f}N'


def _push(ctx, start, axis, force_n, travel):
    r = ctx.robot
    r.move(with_z(start, start[2] + 30))
    r.move(start)
    r.do_tare()
    tgt = list(start)
    tgt[axis] += travel
    hit, pos, _ = r.move_until(tgt, force_n, 10.0, axis=axis)
    back = r.posx()
    back[axis] -= 5
    r.move(back)
    r.move(with_z(back, back[2] + 30))
    return hit, pos


def _align(ctx, c):
    p = ctx.poses
    _push(ctx, p['push_x_start'], 0, c['push_n'], c['push_travel'])
    _push(ctx, p['push_y_start'], 1, c['push_n'], c['push_travel'])
    hx, px = _push(ctx, p['edge_x_probe'], 0, c['edge_n'], c['edge_travel'])
    hy, py = _push(ctx, p['edge_y_probe'], 1, c['edge_n'], c['edge_travel'])
    if not (hx and hy):
        return False, '가장자리 짚기 실패'
    # 가이드 쪽 변은 가이드에 막혀 짚을 수 없으므로 반대쪽 변(스펀지 좌표 x=size, y=size)을 짚는다.
    # 기대 위치 = 그 변의 베이스 좌표. 차이 = 스펀지가 기대보다 밀려 있는 양.
    size = ctx.cfg['sponge']['size']
    far = sponge_to_base(ctx.cfg, p, size, size)
    dx, dy = px[0] - far[0], py[1] - far[1]
    ctx.log.log(ctx.robot.now(), 0, 'edge', px[0], py[1], None, None, 'edge',
                make_note(dx=dx, dy=dy, expect_x=far[0], expect_y=far[1]))
    # TODO: 손가락 끝 반경만큼의 오프셋은 실측으로 확정 (지금은 반영 안 함)
    return True, f'반대쪽 변 기대 대비 dx={dx:+.1f} dy={dy:+.1f}mm'


def _ref_scan(ctx, cyc):
    """기준점 확인(5N·30N) → 27점 스캔."""
    d = seat_check(ctx.robot, ctx.cfg, ctx.log, ctx.poses, trial=cyc)
    ok, detail = _scan27(ctx, cyc)
    return ok, f'기준점 차 {d["delta"]:.3f}mm, 스캔 {detail}'


def _pen_step(ctx, c, what):
    if not c['pen']:
        return f'skip: 펜 없음 ({what})'
    raise NotImplementedError(f'{what}: 1-11 펜 표시를 만든 뒤 연결 (TODO)')


def _scan27(ctx, cyc):
    n = 0
    for pid, x, y in serpentine(grid27()):
        try:
            _sponge_press(ctx, (x, y), pid, cyc)
            n += 1
        except NoContact:
            pass
    return n == 27, f'{n}/27점'


def _eject(ctx, c):
    r, p = ctx.robot, ctx.poses
    r.release()
    r.move(with_z(p['eject_push_start'], p['eject_push_start'][2] + 30))
    r.move(p['eject_push_start'])
    r.move(p['eject_push_end'], vel=30)
    r.move(with_z(p['eject_push_end'], p['eject_push_end'][2] + 30))
    r.move(with_z(p['eject_grasp'], p['eject_grasp'][2] + 30))
    r.move(p['eject_grasp'], vel=30)
    r.grip()
    r.move(with_z(p['eject_grasp'], p['eject_grasp'][2] + 50))
    return True, ''


def _sort(ctx, c, slot):
    r, p = ctx.robot, ctx.poses
    a = p[slot]
    r.move(a)
    r.do_tare()
    hit, pos, _ = r.move_until(with_z(a, a[2] - 150), c['sort_n'], 20.0)
    r.release()
    r.move(a)
    return hit, f'{slot}' + (f' 접촉 z={pos[2]:.1f}' if hit else ' 접촉 없음')


COMMANDS = {
    't0_check': t0_check, 't11_chain': t11_chain, 't12_tare': t12_tare, 't13_speed': t13_speed,
    't14_force': t14_force, 't15_recovery': t15_recovery, 't16_repeat': t16_repeat,
    't17_scan': t17_scan, 't19_finger': t19_finger, 't110_signal': t110_signal,
    't2_cycle': t2_cycle,
}

# 소요 시간 추정 (README·요약용, 분)
ESTIMATE_MIN = {'t0_check': 3, 't11_chain': 10, 't12_tare': 10, 't13_speed': 25, 't14_force': 15,
                't15_recovery': 15, 't16_repeat': 5, 't17_scan': 25, 't19_finger': 15,
                't110_signal': 40, 't2_cycle': 15}
