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
its group (EDGE ring / INNER), robust z (+ = softer). Void = touching points
all z >= 2.0 with the strongest >= 2.8, or one inner point >= 2.8 (a corner
alone never). LARGE = 3+ points or 2+ points >= 2.8. FAIL: a LARGE void or 2+
voids, REWORK: one small void, PASS: none. 12-17: all three large voids found,
no false void on the normal sheet; the small voids (z 0.9-1.4) are not seen.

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

NX, NY = 11, 11
AIR_SKIP_MM, AIR_MM = 1.2, 3.0
SEARCH_MM, LIMIT_N = 25.0, 30.0
TOUCH_MM = 4.0              # the sponge is touched ~3 mm (90 %: 4 mm) above the 1.5 N contact
REPRESS_GAP_MM = TOUCH_MM + 1.0 - AIR_MM   # press again only without 1 mm of air
HOVER_CAP_MM = 10.0         # the hover may go this far above the start Z
DEBOUNCE = 3
SPEED, ACC, DECEL = 25.0, 300.0, 150.0
DEPTH, CONTACT_N, CLEAR = 18.0, 1.5, 12.0
BOTTOM_S, SETTLE_S = 0.1, 0.05
LIFT_ACC, TRAVEL_ACC, GRIP_TOL = 120.0, 250.0, 1.0
Z_CORE, Z_NEAR, Z_ALONE = 2.8, 2.0, 2.8
MIN_AIR_MM = 1.0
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
                log.warn(f"dense #{i+1}: contact {r['contact_z_mm']:.1f} far above the "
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
                log.warn(f"dense #{i+1}: zero window {r['zero_gap_mm']:.1f} mm above contact, "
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
                log.warn(f'dense #{i+1}: RG2 {width:.1f} mm (closed {closed:.1f}): re-grip')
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
            lift[2] = min(top, last + CLEAR)
            lift_to(lift)
            r.update(p, idx=i + 1, point_s=time.monotonic() - t,
                     samples=[{'t': a, 'z_mm': b, 'fz_raw_n': c} for a, b, c in samples])
            result['points'].append(r)
            if on_point:
                on_point(r)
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
                     'force': float(f[-1]), 'k1': f12 - f6, 'k2': f13 - f9})
    return rows


def _robust(v):
    v = np.asarray(v, float)
    sd = 1.4826 * np.nanmedian(np.abs(v - np.nanmedian(v)))
    return (v - np.nanmedian(v)) / sd if sd > 0 else v * 0.0


def judge(run):
    """(rows, voids). rows: z (+ = softer, NaN = not used), loss_pct (+ = softer)."""
    rows = curves(run)
    if not rows:
        return rows, []
    nr = max(r['row'] for r in rows) + 1
    nc = max(r['col'] for r in rows) + 1
    for r in rows:
        r['edge'] = r['row'] in (0, nr - 1) or r['col'] in (0, nc - 1)
        r['z'] = r['loss_pct'] = float('nan')
    use = [r for r in rows if r['valid'] and np.isfinite(r['k1']) and np.isfinite(r['k2'])]
    for r in use:
        r['zk'], r['lk'] = [], []
    for key in ('k1', 'k2'):
        for edge in (True, False):
            g = [r for r in use if r['edge'] == edge]
            if not g:
                continue
            loss = 1 - np.array([r[key] for r in g]) / np.median([r[key] for r in g])
            for r, v, lo in zip(g, _robust(loss), loss):
                r['zk'].append(v)
                r['lk'].append(lo)
    for r, v in zip(use, _robust([np.mean(r['zk']) for r in use])):
        r['z'] = float(v)
        r['loss_pct'] = float(100 * np.mean(r['lk']))
    at = {(r['row'], r['col']): r for r in rows}
    near = {k for k, r in at.items() if r['z'] >= Z_NEAR}
    seen, voids = set(), []
    for k in sorted(near, key=lambda k: -at[k]['z']):
        if k in seen:
            continue
        group, todo = [], [k]
        while todo:
            c = todo.pop()
            if c in seen:
                continue
            seen.add(c)
            group.append(c)
            todo += [(c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)
                     if (c[0] + a, c[1] + b) in near]
        zs = sorted((at[c]['z'] for c in group), reverse=True)
        # A 25 mm+ void spans 2+ points; a corner alone stood out with no void (12-17).
        lone_ok = not all(at[c]['row'] in (0, nr - 1) and at[c]['col'] in (0, nc - 1)
                          for c in group)
        if (len(group) >= 2 and zs[0] >= Z_CORE) or (zs[0] >= Z_ALONE and lone_ok):
            w = np.array([at[c]['z'] for c in group])
            large = len(group) >= 3 or sum(v >= Z_CORE for v in zs) >= 2
            voids.append({
                'size': 'LARGE' if large else 'SMALL',
                'x': float(np.average([at[c]['x'] for c in group], weights=w)),
                'y': float(np.average([at[c]['y'] for c in group], weights=w)),
                'points': sorted(at[c]['idx'] for c in group), 'z': round(zs[0], 1)})
    return rows, voids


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
    if large or len(voids) >= 2:
        out['grade'], symbol = R.FAIL, Mark.X
    elif voids:
        out['grade'], symbol = R.REWORK, Mark.TRI
    for v in voids:
        out['marks'].append(Mark(symbol=symbol, x_mm=v['x'], y_mm=v['y'],
                                 size_mm=MARK_SIZE_MM, drawn=Mark.PENDING))
        out['reasons'].append(f"{'큰' if v['size'] == 'LARGE' else '작은'} 기공 "
                              f"({v['x']:.0f}, {v['y']:.0f}) 점 {v['points']} z {v['z']}")
    if voids:
        main = max(voids, key=lambda v: (v['size'] == 'LARGE', len(v['points']), v['z']))
        out.update(defect_type=R.VOID, defect_x_mm=main['x'], defect_y_mm=main['y'])
    else:
        out['reasons'].append('기공 없음 (고밀도 121점)')
    return out


def to_msg(item, kind, idx, zone, x, y, contact, depth, force, stiffness, ok=True):
    m = MeasurePoint()
    m.item_id, m.kind, m.point_idx, m.zone = int(item), kind, int(idx), int(zone)
    m.tool, m.ok = MeasurePoint.FINGER, bool(ok)
    m.x_mm, m.y_mm = float(x), float(y)
    m.contact_z_mm, m.depth_mm, m.force_n = float(contact), float(depth), float(force)
    m.stiffness_pct = float(stiffness)
    return m


def save(run, settings, item):
    folder = Path(settings['output_dir']).expanduser()
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"dense_{time.strftime('%Y%m%d_%H%M%S')}_item{item}.json"
    out.write_text(json.dumps(run))
    return out
