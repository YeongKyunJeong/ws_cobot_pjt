"""
Dense position-control scan for the cell (12-17 local tests, 12-18 first cell run).

inspect_server runs this instead of PRESS27 -> CHECK9 when scan_method is
'dense' (cell.launch scan_method:=dense; the default stays 'press27').

Scan (local_tests/dense_press.py v5c): 11 x 11 points, 24 mm apart, over the
PRESS27 area, each pressed 18 mm past the 1.5 N contact in one planned stroke
(25 mm/s, ramp 150 mm/s^2), no compliance. The hover follows the neighbours'
contact (+12 mm) and may go up to 10 mm above the start Z.

Judge (local_tests/analyze_dense.py v3): every point re-zeroed from the air
just above the touch; deep stiffness F(end-1)-F(6) and F(end)-F(end-4) against
its group (EDGE ring / INNER), robust z (+ = softer). Void (12-18, 30 mm minimum):
a pair of touching points whose force-depth curve (slope 5-14 mm, % softer than
the group median curve) is soft on both: see PAIR_PCT / PAIR_MIN_PCT. No score
(12-18 16:20). Grade (12-18 17:35, see LARGE_POINTS / LARGE_SPAN):
LARGE = 5+ points, or spanning 4+ rows or columns (a 55 mm+ void: the
plan's VL). FAIL: any LARGE void. REWORK: only small voids (up to 4 points
within 3 x 3), any number. PASS: none. The result note gives each criterion's
strongest pair, so a near miss shows.

Messages (no interface change): each pressed point goes to /inspection/point as
CHECK9 (point_idx -1, zone = nearest PRESS27 point) while scanning; after the
judge the 27 PRESS27 points follow with the nearest dense point's thickness and
stiffness, and Inspect.Result carries the grade, marks and 27-point maps.
"""
import json
import math
from pathlib import Path
from statistics import median
import time

import numpy as np
from seat_interfaces.msg import InspectionResult as R, Mark, MeasurePoint
from seat_motion.gripper import MAX_WIDTH_MM

from .parameters import value

# LARGE (FAIL): LARGE_POINTS+ points, or spanning LARGE_SPAN+ rows or columns (72 mm+
# from first to last point). A 30 mm void touched 3 points in an L (12-18 16:57
# [63, 64, 70]) and 4 in a T over 3 columns (17:18 [30, 36, 37, 38]); the 12-18 big
# clusters were 7-10 points over 3-4 rows.
LARGE_POINTS = 5
LARGE_SPAN = 4
NX, NY = 11, 11
AIR_SKIP_MM, AIR_MM = 1.2, 3.0
SEARCH_MM, LIMIT_N = 25.0, 30.0
TOUCH_MM = 4.0              # the sponge is touched ~3 mm (90 %: 4 mm) above the 1.5 N contact
REPRESS_GAP_MM = TOUCH_MM + 1.0 - AIR_MM   # press again only without 1 mm of air
HOVER_CAP_MM = 10.0         # the hover may go this far above the start Z
DEBOUNCE = 3
SPEED, ACC, DECEL = 25.0, 300.0, 150.0
# 12-18 timing (cell run, 3.62 s a point): stroke 1.35 s + 0.35 s creep at the end,
# 0.1 s bottom, lift 0.85 s (acc 120), 0.25 s idle, sideways 0.6 s (acc 250).
# Now: stop the stroke 0.15 mm before its end (< 6 mm/s), no bottom or hover wait,
# lift only out of the sponge (OUT_MM above the contact) at acc 250, then one
# diagonal move to the next hover at acc 400; hover 10 mm above the prediction
# (the online zero needs ramp 2.4 + 3 mm; the judge re-zeroes from >= 1 mm of air).
DEPTH, CONTACT_N, CLEAR = 18.0, 1.5, 10.0
BOTTOM_S, SETTLE_S = 0.0, 0.0
LIFT_ACC, TRAVEL_ACC, GRIP_TOL = 250.0, 400.0, 1.0
OUT_MM = 6.0                # lift to this far above the contact before moving sideways
ARRIVE_MM = 0.15            # stop the planned stroke this close to its end
MIN_AIR_MM = 1.0
# Void criterion (12-18 16:20, curve only, the score is gone). A = force-depth curve:
# the slope dF/dd over 3 mm steps from 5 to 14 mm past the contact against its group's
# median curve (EDGE ring 40 / INNER 81), % softer. A 30 mm void always reaches two
# touching grid points (24 mm apart, diagonals too): a pair is a void when its mean is
# >= PAIR_PCT and the weaker point alone >= PAIR_MIN_PCT (both are soft; one soft
# point with a normal neighbour is the sheet's creep at a corner, not a void).
# Replayed on the 11 cell scans of 12-18: normal sheets' strongest such pair 14.3 %
# (161139 [55, 56]); the test sheet's voids 18.9 % ([52, 53] 16:02, [51, 52] 14:18)
# to 43 %; the corner void [10, 11, 13] 23.5 %. The 20 % pair / 22 % + score single
# rule missed [52, 53] at 16:02 (20.1 / 17.8 %) and called the last corner's creep
# (#121 49.5 %, its neighbours 5.5 / 5.8 %) a large void at 16:11.
CURVE_D = np.arange(0.0, 16.01, 0.5)
CURVE_LO, CURVE_HI, CURVE_STEP = 5.0, 14.0, 3.0
PAIR_PCT, PAIR_MIN_PCT = 18.0, 10.0
# 12-18 13:30: the sponge creeps -x during the scan (12:50: the last corner,
# x 575, read 22.7-57.1 % on a normal area). Halfway, right after the middle row ends
# at its -x point, push the sheet back the way Load aligns it (motion_server '1차 밀기'):
# closed fingers, the alignment's tool orientation, TCP z 128 (12 mm above the table, the
# whole sheet moves), straight +x to the alignment's end, TCP x 299.2. 14:40 the first
# version (scan orientation, z 155.5 = 8 mm into the top, to x 290) did not push it home:
# the top layer gave instead. Only +x here (the alignment also turns 10 deg on the way).
RESEAT = True
# 12-18 16:20: once was not enough (the sheet crept again before the end). Three times,
# at the -x ends of rows 3, 5 and 7 (points 44, 66, 88 of the -x edge line).
RESEAT_AFTER = ((3, 0), (5, 0), (7, 0))   # (row, col): these rows end here, at -x
RESEAT_TO = (299.2, 27.0)       # TCP x, y at the end of '1차 밀기' (P['x1'] + GripperDA 208)
RESEAT_Z = 128.0                # motion_server ALIGN_TCP_Z_MM
RESEAT_ABC = (11.33, -178.73, 101.29)   # P['x1'] orientation
RESEAT_RUN_MM = 30.0            # go down this far -x of the end (sheet crept <= ~20 mm)
RESEAT_SPEED = 40.0             # mm/s, the push itself
RESEAT_BACK_MM = 10.0           # back off -x before lifting (clear of the sheet edge)
# 12-18: then a quick +y push like '2차 밀기' (P['y1']): its TCP end, orientation, from
# RESEAT_RUN_MM -y of it, at RESEAT_Y_SPEED; back RESEAT_BACK_MM -y, up. False: +x only.
RESEAT_Y = True
RESEAT_Y_TO = (472.4, -135.3)   # TCP x, y at the end of '2차 밀기' (P['y1'] + GripperDA 208)
RESEAT_Y_ABC = (134.12, 177.37, -47.8)  # P['y1'] orientation
RESEAT_Y_SPEED = 80.0           # mm/s (quick)
# 12-18 17:10: after the +y push the finger backs 10 mm (-y), then goes straight up this
# far without turning, and only then turns back on the rest of the lift: the turn no
# longer sweeps the finger over the sheet edge right after the back-off.
RESEAT_Y_CLEAR_MM = 20.0
# 12-18 16:09: after the +y lift a separate ~3 deg turn back to the scan orientation
# ran in ~0.2 s (wrist 30 deg/s, a click). Now the lift itself turns back (over 57 mm)
# and every reseat move turns at most RESEAT_TURN_DEG_S.
RESEAT_TURN_DEG_S = 30.0
# 12-18 16:40: each reseat took 12.9 s (3 a sheet) at the scan's travel 100 mm/s,
# 65 mm/s^2. Moves in the air now go RESEAT_TRAVEL (the Load alignment's fast profile
# runs 200 mm/s, 300 mm/s^2), turning at RESEAT_TURN (Load '2차 상공': 60 deg/s,
# 120 deg/s^2); the lift that turns back stays at RESEAT_TURN_DEG_S. The pushes keep
# their speed (RESEAT_SPEED / RESEAT_Y_SPEED).
RESEAT_TRAVEL = (150.0, 300.0)          # mm/s, mm/s^2
RESEAT_TURN = (60.0, 120.0)             # deg/s, deg/s^2
MARK_SIZE_MM = 30.0


class LimitError(RuntimeError):
    pass


def grid(start_pose, spacing=24.0):
    x0, y0 = start_pose[0], start_pose[1]
    pts = []
    for r in range(NY):
        cols = range(NX) if r % 2 == 0 else range(NX - 1, -1, -1)   # serpentine
        for c in cols:
            pts.append({'row': r, 'col': c, 'x_mm': x0 + c * spacing, 'y_mm': y0 + r * spacing})
    return pts


def reseat(driver, hover, contacts, top, monitor, log):
    """Push the sheet back +x, then +y, like the Load alignment (see RESEAT)."""
    def mv(pose, speed=None, turn=RESEAT_TURN):
        driver.move(pose, monitor=monitor, speed_limit=speed, travel=RESEAT_TRAVEL,
                    rotation=turn)

    t = time.monotonic()
    x1, y = RESEAT_TO
    z = RESEAT_Z
    x0 = x1 - RESEAT_RUN_MM
    mv([x0, y, top, *RESEAT_ABC])                        # turn the wrist up here
    mv([x0, y, z, *RESEAT_ABC])
    mv([x1, y, z, *RESEAT_ABC], RESEAT_SPEED)
    mv([x1 - RESEAT_BACK_MM, y, z, *RESEAT_ABC])
    info = {'x_from': x0, 'x_to': x1, 'y': y, 'z': z}
    if RESEAT_Y:
        mv([x1 - RESEAT_BACK_MM, y, top, *RESEAT_ABC])
        xy, y1 = RESEAT_Y_TO
        y0 = y1 - RESEAT_RUN_MM
        mv([xy, y0, top, *RESEAT_Y_ABC])                 # over, turned
        mv([xy, y0, z, *RESEAT_Y_ABC])
        mv([xy, y1, z, *RESEAT_Y_ABC], RESEAT_Y_SPEED)
        mv([xy, y1 - RESEAT_BACK_MM, z, *RESEAT_Y_ABC])              # back 10 mm (-y)
        mv([xy, y1 - RESEAT_BACK_MM, min(z + RESEAT_Y_CLEAR_MM, top), *RESEAT_Y_ABC])
        mv([xy, y1 - RESEAT_BACK_MM, top, *hover[3:]],   # up, turning back on the way
           turn=(RESEAT_TURN_DEG_S, RESEAT_TURN[1]))
        info.update(y_from=y0, y_to=y1, x_y=xy)
    else:
        mv([x1 - RESEAT_BACK_MM, y, top, *hover[3:]], turn=(RESEAT_TURN_DEG_S, RESEAT_TURN[1]))
    info['s'] = time.monotonic() - t
    log.info(f"dense: sheet pushed back +x {x0:.0f} -> {x1:.1f} at y {y:.1f} z {z:.0f}"
             + (f", +y {info['y_from']:.0f} -> {info['y_to']:.1f} at x {info['x_y']:.1f}"
                if RESEAT_Y else '') + f" (Load alignment) ({info['s']:.1f} s)")
    return info


def _sd(v):
    if len(v) < 2:
        return float('nan')
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def press(driver, s, hover, bottom_z=None, speed=SPEED, acc=DECEL, over=0.5):
    """One stroke from the hover (bottom_z: planned stroke, else search and stop)."""
    stream = driver.probe_stream
    stream.read(fresh=True, timeout=1.0)
    t0 = time.monotonic()
    samples, st = [], {'zero': None, 'air': [], 'contact_z': None, 'stop': False, 'run': []}
    top = hover[2]
    skip = max(AIR_SKIP_MM, speed ** 2 / (2 * acc) + 0.3)

    def monitor():
        stamp, z, raw = stream.read()
        samples.append((stamp, z, raw))
        if st['zero'] is None:
            if z <= top - skip:
                st['air'].append(raw)
            if z <= top - skip - AIR_MM:
                st['zero'] = median(st['air'])
            return
        f = raw - st['zero']
        if f >= LIMIT_N:
            raise LimitError(f'force {f:.1f} N at Z={z:.2f}')
        if st['contact_z'] is None:
            st['run'] = st['run'] + [z] if f >= CONTACT_N else []
            if len(st['run']) >= DEBOUNCE:
                st['contact_z'] = st['run'][0]
        if bottom_z is None:
            if st['contact_z'] is not None and z <= st['contact_z'] - (DEPTH - over):
                st['stop'] = True
            if st['contact_z'] is None and z <= top - SEARCH_MM:
                st['stop'] = st['no_contact'] = True
            return
        if z <= bottom_z + ARRIVE_MM:
            st['stop'] = True                       # the last creep (0.35 s, 12-18)
        if st['contact_z'] is None and z <= bottom_z + DEPTH - 5.0:
            st['stop'] = st['no_contact'] = True
        if st['contact_z'] is not None and z < st['contact_z'] - DEPTH - 3.0:
            st['stop'] = st['too_deep'] = True

    target = list(hover)
    target[2] = top - SEARCH_MM - DEPTH - 3.0 if bottom_z is None else bottom_z
    rot = min(speed, value(s, 'travel_rotation_deg_s'))
    driver.request('motion/move_line', pos=target, vel=[speed, rot], acc=[acc, acc],
                   ref=0, sync_type=1)
    deadline = time.monotonic() + (SEARCH_MM + DEPTH) / speed + 10.0
    try:
        driver.monitor_probe(monitor, lambda: st['stop'], deadline)
    except RuntimeError as e:
        if isinstance(e, LimitError) or bottom_z is None or 'idle before' not in str(e):
            raise
    if st.get('no_contact') or st['contact_z'] is None:
        raise RuntimeError(f'no contact within {SEARCH_MM:.0f} mm')
    end = time.monotonic() + 0.08
    for _ in range(8):
        if time.monotonic() >= end:
            break
        try:
            samples.append(stream.read(timeout=0.05))
        except Exception:
            break
    bottom = min(z for _, z, _ in samples)
    return samples, {
        'zero_fz_n': st['zero'], 'air_sd_n': float(_sd(st['air'])),
        'contact_z_mm': st['contact_z'], 'depth_mm': st['contact_z'] - bottom,
        'zero_gap_mm': top - skip - AIR_MM - st['contact_z'],
        'max_force_n': max(r for _, _, r in samples) - st['zero'],
        'stroke_s': time.monotonic() - t0, 'too_deep': bool(st.get('too_deep'))}


def scan(driver, gripper, settings, *, log, on_start=None, on_point=None, on_done=None,
         open_mm=None):
    """
    Press the 121 points. Returns the run dict (same layout as dense_press.py).

    on_done(run) runs at the end, also after a failure (the points so far). With
    open_mm the RG2 opens once the fingers are confirmed out of the sponge (12-18:
    the fresh grip closed to raw 10.7 mm and motion_server's home check refused the
    corrected width -3.2 mm).
    """
    s = dict(settings)
    s.update(travel_velocity_mm_s=200.0, travel_acceleration_mm_s2=TRAVEL_ACC,
             probe_acceleration=ACC)
    driver.settings = s          # lift / travel accelerations change per move below
    sp = s['start_pose']
    pose = driver.position()
    if pose[2] < sp[2] - 1.0:
        raise RuntimeError(f'TCP Z {pose[2]:.1f} below the scan height')
    gripper.move(MAX_WIDTH_MM)                      # fresh grip (12-17: snapped half open)
    gripper.move(s['gripper_scan_width_mm'])
    time.sleep(0.3)
    closed = gripper.width_mm()
    log.info(f'dense: RG2 closed at {closed} mm')

    pts = grid(sp)
    hovers = [[p['x_mm'], p['y_mm'], sp[2], *sp[3:]] for p in pts]
    driver.move_to_scan_start(hovers[0], grid_hovers=hovers)
    scan_zero = median(driver.force_z() for _ in range(3))

    def transfer():
        if abs(driver.force_z() - scan_zero) >= s['max_force_n']:
            raise LimitError('force limit during transfer')

    def lift_out():
        if abs(driver.force_z() - scan_zero) >= s['probe_max_force_n']:
            raise LimitError('force limit while lifting')

    def lift_to(pose):
        s['travel_acceleration_mm_s2'] = LIFT_ACC
        try:
            driver.move(pose, monitor=lift_out)
        finally:
            s['travel_acceleration_mm_s2'] = TRAVEL_ACC

    result = {'args': {'speed': SPEED, 'acc': ACC, 'decel': DECEL, 'depth': DEPTH,
                       'contact': CONTACT_N, 'clear': CLEAR}, 'points': []}
    started = time.monotonic()
    top, last, contacts, overs = sp[2] + HOVER_CAP_MM, None, {}, []
    try:
        for i, (p, hover) in enumerate(zip(pts, hovers)):
            if on_start:
                on_start(i + 1, p)
            near = [contacts[k] for k in ((p['row'], p['col'] - 1), (p['row'], p['col'] + 1),
                                          (p['row'] - 1, p['col'])) if k in contacts]
            pred = median(near) if near else None
            t = time.monotonic()
            hover[2] = sp[2] if last is None else min(top, (pred or last) + CLEAR)
            driver.move(hover, monitor=transfer)
            time.sleep(SETTLE_S)
            over = median(overs[-5:]) if overs else 0.5
            try:
                if pred is None:
                    samples, r = press(driver, s, hover, speed=10.0, acc=ACC, over=over)
                else:
                    samples, r = press(driver, s, hover, bottom_z=pred - DEPTH)
            except LimitError:
                driver.abort()
                raise
            r['predicted_contact_z_mm'] = pred
            if r['too_deep']:
                # 12-18 cell run #11 (575, -97.5): the corner by the guides stood ~10 mm
                # above its neighbour after the Load push. Search again from the top.
                log.warn(f"dense #{i + 1}: contact {r['contact_z_mm']:.1f} far above the "
                         f'prediction {pred:.1f}: searching again from the top')
                time.sleep(BOTTOM_S)
                hover[2] = top
                lift_to(hover)
                time.sleep(SETTLE_S)
                first = r
                try:
                    samples, r = press(driver, s, hover, speed=10.0, acc=ACC, over=over)
                except LimitError:
                    driver.abort()
                    raise
                r['predicted_contact_z_mm'] = None
                r['first_try'] = first
            if r['zero_gap_mm'] < REPRESS_GAP_MM:
                c = r['contact_z_mm']
                log.warn(f"dense #{i + 1}: zero window {r['zero_gap_mm']:.1f} mm above contact, "
                         'pressing again higher')
                time.sleep(BOTTOM_S)
                hover[2] = min(top, c + CLEAR + 4.0)
                lift_to(hover)
                time.sleep(SETTLE_S)
                first = r
                samples, r = press(driver, s, hover, bottom_z=c - DEPTH)
                r['predicted_contact_z_mm'] = c
                r['first_try'] = first
            overs.append(max(0.0, r['depth_mm'] - (DEPTH - over)))
            width = gripper.width_mm()
            r['grip_width_mm'] = width
            if closed is not None and width is not None and width > closed + GRIP_TOL:
                log.warn(f'dense #{i + 1}: RG2 {width:.1f} mm (closed {closed:.1f}): re-grip')
                time.sleep(BOTTOM_S)
                hover[2] = min(top, r['contact_z_mm'] + CLEAR)
                driver.move(hover, monitor=lift_out)
                gripper.move(MAX_WIDTH_MM)
                gripper.move(s['gripper_scan_width_mm'])
                time.sleep(0.3)
                closed = gripper.width_mm() or closed
                first, c = r, r['contact_z_mm']
                samples, r = press(driver, s, hover, bottom_z=c - DEPTH)
                r['predicted_contact_z_mm'] = c
                r['grip_before_mm'] = width
                r['grip_width_mm'] = gripper.width_mm()
                r['regrip_first'] = first
            time.sleep(BOTTOM_S)
            last = r['contact_z_mm']
            contacts[p['row'], p['col']] = last
            lift = list(hover)
            lift[2] = min(top, last + OUT_MM)        # the next hover move goes up the rest
            lift_to(lift)
            r.update(p, idx=i + 1, point_s=time.monotonic() - t,
                     samples=[{'t': a, 'z_mm': b, 'fz_raw_n': c} for a, b, c in samples])
            result['points'].append(r)
            if on_point:
                on_point(r)
            if RESEAT and (p['row'], p['col']) in RESEAT_AFTER and i + 1 < len(pts):
                result.setdefault('reseats', []).append(
                    reseat(driver, hover, contacts, top, transfer, log))
                result['reseat'] = result['reseats'][0]
    finally:
        result['total_s'] = time.monotonic() - started
        lifted = False
        try:
            pose = driver.position()
            if pose[2] < top - 0.5:
                driver.move(pose[:2] + [top] + pose[3:], monitor=lift_out)
            lifted = driver.position()[2] >= top - 1.0
        except Exception as e:      # the caller sends /motion/home next
            log.error(f'dense final lift: {e}')
        if lifted and open_mm is not None:
            try:                    # in the air, 10+ mm above the highest hover
                gripper.move(open_mm)
            except Exception as e:
                log.error(f'dense RG2 open: {e}')
        if on_done is not None:
            try:
                on_done(result)
            except Exception as e:
                log.error(f'dense save: {e}')
    return result


# ----------------------------------------------------------------- judge


def rezero(z, raw, start, skip):
    """Return zero, contact, air mm from the air just above the touch (or None)."""
    moving = z <= start - skip               # after the start ramp (at rest Fz is ~2 N off)
    z, raw = z[moving], raw[moving]
    if len(z) < 10:
        return None
    zero = float(np.median(raw[z >= z[0] - 3.0]))
    contact = None
    for _ in range(4):
        hit = np.convolve(raw - zero >= CONTACT_N, np.ones(DEBOUNCE), 'valid') >= DEBOUNCE
        if not hit.any():
            return None
        contact = float(z[int(np.argmax(hit))])
        air = z >= contact + TOUCH_MM
        if air.sum() < 4:
            break
        zero = float(np.median(raw[air]))
    return zero, contact, float(start - skip - contact - TOUCH_MM)


def curves(run):
    a = run.get('args', {})
    speed, acc = a.get('speed', 20.0), a.get('decel') or a.get('acc', 200.0)
    skip = max(AIR_SKIP_MM, speed ** 2 / (2 * acc) + 0.3)
    end = 15.0 if a.get('depth', 14.0) >= 17.0 else 13.0
    rows = []
    for p in run['points']:
        z = np.array([v['z_mm'] for v in p['samples']])
        raw = np.array([v['fz_raw_n'] for v in p['samples']])
        i = int(np.argmin(z))
        z, raw = z[:i + 1], raw[:i + 1]
        got = rezero(z, raw, z[0], skip)
        if got is None:
            continue
        zero, contact, air_mm = got
        f = np.maximum.accumulate(raw - zero)
        depth = contact - z
        f6, f9, f12, f13 = np.interp([6.0, end - 4.0, end - 1.0, end], depth, f, right=np.nan)
        rows.append({'idx': p['idx'], 'x': p['x_mm'], 'y': p['y_mm'], 'row': p['row'],
                     'col': p['col'], 'contact': contact, 'air': air_mm,
                     'valid': air_mm >= MIN_AIR_MM, 'depth': float(depth[-1]),
                     'force': float(f[-1]), 'k1': f12 - f6, 'k2': f13 - f9,
                     'curve': np.interp(CURVE_D, depth, f, right=np.nan)})
    return rows


def _robust(v):
    v = np.asarray(v, float)
    sd = 1.4826 * np.nanmedian(np.abs(v - np.nanmedian(v)))
    return (v - np.nanmedian(v)) / sd if sd > 0 else v * 0.0


def curve_softness(rows):
    """curve_pct: % softer slope than the group's median curve, CURVE_LO..CURVE_HI mm."""
    step = int(round(CURVE_STEP / 0.5))
    idx = [i for i, d in enumerate(CURVE_D) if CURVE_LO <= d <= CURVE_HI - CURVE_STEP]
    for r in rows:
        r['slope'] = np.array([r['curve'][i + step] - r['curve'][i] for i in idx])
        r['curve_pct'] = float('nan')
    for edge in (True, False):
        g = [r for r in rows if r['edge'] == edge and r['valid']]
        if not g:
            continue
        with np.errstate(all='ignore'):
            med = np.nanmedian([r['slope'] for r in g], 0)
            for r in g:
                r['curve_pct'] = float(100 * (1 - np.nanmean(r['slope'] / med)))


def judge(run):
    """(rows, voids). rows: curve_pct (+ = softer), loss_pct (deep stiffness, + = softer)."""
    rows = curves(run)
    if not rows:
        return rows, []
    nr = max(r['row'] for r in rows) + 1
    nc = max(r['col'] for r in rows) + 1
    for r in rows:
        r['edge'] = r['row'] in (0, nr - 1) or r['col'] in (0, nc - 1)
        r['loss_pct'] = float('nan')
    # loss_pct only for the 27-point stiffness map (not for the judge).
    use = [r for r in rows if r['valid'] and np.isfinite(r['k1']) and np.isfinite(r['k2'])]
    for r in use:
        r['lk'] = []
    for key in ('k1', 'k2'):
        for edge in (True, False):
            g = [r for r in use if r['edge'] == edge]
            if not g:
                continue
            loss = 1 - np.array([r[key] for r in g]) / np.median([r[key] for r in g])
            for r, lo in zip(g, loss):
                r['lk'].append(lo)
    for r in use:
        r['loss_pct'] = float(100 * np.mean(r['lk']))
    curve_softness(rows)
    return rows, group_voids(rows)


def group_voids(rows):
    """Void pairs (curve_pct) -> touching groups with size / span; rows[0]['top_a'] for the log."""
    at = {(r['row'], r['col']): r for r in rows
          if r['valid'] and np.isfinite(r['curve_pct'])}
    pairs = []
    for k, r in at.items():
        for d in ((0, 1), (1, 0), (1, 1), (1, -1)):
            q = at.get((k[0] + d[0], k[1] + d[1]))
            if q is None:
                continue
            a = (r['curve_pct'] + q['curve_pct']) / 2
            lo = min(r['curve_pct'], q['curve_pct'])
            pairs.append({'keys': (k, (q['row'], q['col'])), 'a': a, 'min': lo,
                          'hit': a >= PAIR_PCT and lo >= PAIR_MIN_PCT})
    hit = [p for p in pairs if p['hit']]
    # Touching hit pairs form one void.
    seen, voids = set(), []
    for p in sorted(hit, key=lambda p: -p['a']):
        if p['keys'][0] in seen:
            continue
        group, todo = set(), set(p['keys'])
        while todo:
            c = todo.pop()
            if c in group:
                continue
            group.add(c)
            for h in hit:
                if c in h['keys']:
                    todo |= set(h['keys']) - group
        seen |= group
        mine = [h for h in hit if set(h['keys']) <= group]
        w = np.array([max(at[c]['curve_pct'], 0.1) for c in group])
        span = max(max(c[0] for c in group) - min(c[0] for c in group),
                   max(c[1] for c in group) - min(c[1] for c in group)) + 1
        voids.append({
            'size': 'LARGE' if len(group) >= LARGE_POINTS or span >= LARGE_SPAN else 'SMALL',
            'span': int(span),
            'x': float(np.average([at[c]['x'] for c in group], weights=w)),
            'y': float(np.average([at[c]['y'] for c in group], weights=w)),
            'points': sorted(at[c]['idx'] for c in group),
            'curve_pct': round(max(h['a'] for h in mine), 1)})
    # For the log: the strongest pair (both points soft), also below the line.
    top = max((p for p in pairs if p['min'] >= PAIR_MIN_PCT), key=lambda p: p['a'],
              default=None) or max(pairs, key=lambda p: p['a'], default=None)
    if top is not None:
        rows[0]['top_a'] = {'value': round(top['a'], 2), 'min': round(top['min'], 2),
                            'points': sorted(at[c]['idx'] for c in top['keys'])}
    return voids


def grade(rows, voids, press27, board_z=None):
    """Inspect.Result fields (+ reasons) from the judged dense scan."""
    nan = float('nan')
    out = {'grade': R.PASS, 'defect_type': R.NONE, 'defect_x_mm': nan, 'defect_y_mm': nan,
           'defect_d_mm': nan, 'defect_depth_mm': nan, 'defect_side': R.UNKNOWN,
           'thickness_map': [nan] * 27, 'stiffness_map': [nan] * 27, 'marks': [],
           'reasons': []}
    good = [r for r in rows if r['valid']]
    if len(good) < 0.8 * NX * NY:
        out.update(grade=R.MANUAL, reasons=[f'유효 점 {len(good)}/{NX * NY}'])
        return out
    ref = board_z if board_z is not None and math.isfinite(board_z) else \
        median(r['contact'] for r in good)
    for i, p in enumerate(press27[:27]):
        r = min(good, key=lambda r: math.hypot(r['x'] - p['x_mm'], r['y'] - p['y_mm']))
        out['thickness_map'][i] = float(r['contact'] - ref)
        out['stiffness_map'][i] = -r['loss_pct'] if math.isfinite(r['loss_pct']) else nan
    large = [v for v in voids if v['size'] == 'LARGE']
    if large:
        out['grade'] = R.FAIL
    elif voids:
        out['grade'] = R.REWORK
    for v in voids:
        # 12-18 19:56: each void gets its own symbol (large X, small triangle), so a
        # FAIL sheet with a small void too shows which one is which.
        symbol = Mark.X if v['size'] == 'LARGE' else Mark.TRI
        out['marks'].append(Mark(symbol=symbol, x_mm=v['x'], y_mm=v['y'],
                                 size_mm=MARK_SIZE_MM, drawn=Mark.PENDING))
        span = v.get('span', 0)
        out['reasons'].append(f"{'큰' if v['size'] == 'LARGE' else '작은'} 기공 "
                              f"({v['x']:.0f}, {v['y']:.0f}) 점 {v['points']} "
                              f"곡선 {v['curve_pct']}% 걸친 줄 {span}")
    if large:
        out['reasons'].insert(0, f'불합격: 큰 기공 {len(large)}곳 ({LARGE_POINTS}점 이상 또는 '
                                 f'{LARGE_SPAN}줄/열 이상)')
    elif voids:
        out['reasons'].insert(0, f'재작업: 작은 기공 {len(voids)}곳 (모두 {LARGE_POINTS - 1}점 이하)')
    if voids:
        main = max(voids, key=lambda v: (v['size'] == 'LARGE', len(v['points']),
                                         v['curve_pct']))
        out.update(defect_type=R.VOID, defect_x_mm=main['x'], defect_y_mm=main['y'])
    else:
        out['reasons'].append('기공 없음 (고밀도 121점)')
    if rows:
        ta = rows[0].get('top_a')
        if ta:
            out['reasons'].append(f"최대 곡선 {ta['value']:.1f}%/{PAIR_PCT:g} 점 {ta['points']}"
                                  f" (약한 점 {ta['min']:.1f}%/{PAIR_MIN_PCT:g})")
    return out


def to_msg(item, kind, idx, zone, x, y, contact, depth, force, stiffness, ok=True):
    m = MeasurePoint()
    m.item_id, m.kind, m.point_idx, m.zone = int(item), kind, int(idx), int(zone)
    m.tool, m.ok = MeasurePoint.FINGER, bool(ok)
    m.x_mm, m.y_mm = float(x), float(y)
    m.contact_z_mm, m.depth_mm, m.force_n = float(contact), float(depth), float(force)
    m.stiffness_pct = float(stiffness)
    return m


def save_judge(path, rows, voids, judged):
    """Write the judge beside the scan file: per point values, voids, thresholds, grade."""
    keep = ('idx', 'x', 'y', 'row', 'col', 'contact', 'air', 'valid', 'depth', 'force',
            'k1', 'k2', 'loss_pct', 'curve_pct', 'edge')

    def num(v):
        if isinstance(v, (bool, np.bool_)):
            return bool(v)
        if isinstance(v, (int, float, np.floating, np.integer)):
            v = float(v)
            return v if math.isfinite(v) else None
        return v
    out = {
        'thresholds': {'pair_pct': PAIR_PCT, 'pair_min_pct': PAIR_MIN_PCT,
                       'curve_mm': [CURVE_LO, CURVE_HI, CURVE_STEP]},
        'grade': int(judged['grade']), 'reasons': judged.get('reasons', []),
        'voids': voids,
        'top_curve': rows[0].get('top_a') if rows else None,
        'points': [{k: num(r.get(k)) for k in keep} for r in rows],
    }
    p = Path(path)
    target = p.with_name(p.stem + '_judge.json')
    target.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return target


def save(run, settings, item):
    folder = Path(settings['output_dir']).expanduser()
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"dense_{time.strftime('%Y%m%d_%H%M%S')}_item{item}.json"
    out.write_text(json.dumps(run))
    return out
