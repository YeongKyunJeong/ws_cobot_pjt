"""
Grade one scan from its PRESS27 analysis and CHECK9 regions (no diameter).

DETAIL is gone, so size is read as how many CHECK9 lattice lines the
anomalous readings span (step x 30 mm, y 24 mm; RG2 tip 30 x 20 mm). A reading
is anomalous when its check9_reasons are not empty.

- PASS: no ANOMALY region and thickness within +-3 mm of the sheet median.
- REWORK: one ANOMALY region spanning at most 2 columns and 2 rows, or a
  PRESS27 point more than 3 mm thicker (plan section 3). A void
  spanning 3 columns needs d + 30 >= 60 mm (d >= ~30), so a void under ~28 mm
  is never failed; the GM repair evidence is 1-10 cm3, about 12-34 mm.
- FAIL: an ANOMALY region spanning 3+ columns or 3+ rows, two or more ANOMALY
  regions, or a PRESS27 point more than 3 mm thinner.
- MANUAL: nothing above, but an INCONCLUSIVE region (or no analysis).
The worst one decides. height_deviation_mm (2.5) only makes a point a suspect.

Marks: REWORK = triangle at the peak, FAIL = X at each peak. Thickness is
recorded only (no mark), as in the plan.
"""
import math

from seat_interfaces.msg import InspectionResult as R, Mark

from .point_data import stiffness_pct

MAX_SPAN = 2            # columns or rows a REWORK region may span
THICKNESS_MM = 3.0      # + more than this = REWORK, - more than this = FAIL
MARK_SIZE_MM = 30.0


def _nan(v):
    return float(v) if v is not None and math.isfinite(v) else float('nan')


def span(region, center, step_x, step_y):
    """(columns, rows) the anomalous readings of one region cover."""
    readings = [s for s in region['samples'] if s.get('check9_reasons')]
    if center.get('check9_reasons'):
        readings.append(center)
    x0, y0 = center['x_mm'], center['y_mm']
    cols = {round((p['x_mm'] - x0) / step_x) for p in readings}
    rows = {round((p['y_mm'] - y0) / step_y) for p in readings}
    return len(cols), len(rows)


def grade(analysis, regions, settings, raw_points):
    """Return a dict with the Inspect.Result fields (no ok / note)."""
    nan = float('nan')
    out = {'grade': R.PASS, 'defect_type': R.NONE, 'defect_x_mm': nan, 'defect_y_mm': nan,
           'defect_d_mm': nan, 'defect_depth_mm': nan, 'defect_side': R.UNKNOWN,
           'thickness_map': [_nan(p.get('contact_z_mm')) for p in raw_points],
           'stiffness_map': [nan] * 27, 'marks': [], 'reasons': []}
    if not analysis or analysis.get('method') != 'bands':
        out.update(grade=R.MANUAL, reasons=['판정용 분석 없음'])
        return out
    points = {p['point_idx']: p for p in analysis['points']}
    out['stiffness_map'] = [stiffness_pct(points[i]) if i in points else float('nan')
                            for i in range(1, 28)]
    if not any(math.isfinite(v) for v in out['thickness_map']):
        # No board_z_mm: relative thickness instead, mm vs the same sheet and group
        # median, tilt corrected (the value the suspect test uses). + = thicker.
        out['thickness_map'] = [_nan(points[i].get('thickness_delta_mm')) if i in points
                                else nan for i in range(1, 28)]
    sx, sy = settings['check9_step_x_mm'], settings['check9_step_y_mm']

    anomalies = [r for r in regions if r.get('status') == 'ANOMALY' and r.get('peak')]
    delta = [(p, p.get('thickness_delta_mm') or 0.0) for p in analysis['points']]
    thick = [p for p, d in delta if d > THICKNESS_MM]
    thin = [p for p, d in delta if d < -THICKNESS_MM]
    wide = []
    for r in anomalies:
        cols, rows = span(r, points[r['parent_idx']], sx, sy)
        r['span'] = [cols, rows]
        if cols > MAX_SPAN or rows > MAX_SPAN:
            wide.append(r)

    def mark(symbol, p):
        out['marks'].append(Mark(symbol=symbol, x_mm=float(p['x_mm']), y_mm=float(p['y_mm']),
                                 size_mm=MARK_SIZE_MM, drawn=Mark.PENDING))

    if wide:
        out['reasons'].append(f'이상 영역이 {MAX_SPAN}칸 넘게 퍼짐')
    if len(anomalies) > 1:
        out['reasons'].append(f'이상 영역 {len(anomalies)}곳')
    if len(anomalies) == 1 and not wide:
        out['reasons'].append('이상 영역 1곳 (작음)')
    if thin:
        out['reasons'].append(f'두께 -{THICKNESS_MM:g}mm 초과 {len(thin)}점')
    if thick:
        out['reasons'].append(f'두께 +{THICKNESS_MM:g}mm 초과 {len(thick)}점')
    if wide or len(anomalies) > 1 or thin:
        out['grade'] = R.FAIL
        for r in anomalies:
            mark(Mark.X, r['peak'])
    elif anomalies or thick:
        out['grade'] = R.REWORK
        for r in anomalies:
            mark(Mark.TRI, r['peak'])
    elif any(r.get('status') == 'INCONCLUSIVE' for r in regions):
        out.update(grade=R.MANUAL, reasons=['CHECK9 판정 불가 (INCONCLUSIVE)'])
        return out

    if anomalies:                       # the largest region is the main defect
        main = max(anomalies, key=lambda r: (sum(r['span']), r['peak'].get('check9_score', 0)))
        out.update(defect_type=R.VOID, defect_x_mm=float(main['peak']['x_mm']),
                   defect_y_mm=float(main['peak']['y_mm']))
    elif thin or thick:
        worst = max(thin + thick, key=lambda p: abs(p['thickness_delta_mm']))
        out.update(defect_type=R.THICK if worst['thickness_delta_mm'] > 0 else R.THIN,
                   defect_x_mm=float(worst['x_mm']), defect_y_mm=float(worst['y_mm']))
    return out
