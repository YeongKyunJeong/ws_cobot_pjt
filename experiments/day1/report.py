"""CSV → report.md + 그래프 PNG. ROS 없이 동작한다.

python3 report.py data/2026-12-15        (또는 python3 day1.py report data/2026-12-15)
결과: data/2026-12-15/report/report.md, *.png
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

from algo import estimate_k, find_knee  # noqa: E402
from common import load_config, read_csv  # noqa: E402

plt.rcParams['axes.unicode_minus'] = False
for _font in ('NanumGothic', 'Noto Sans CJK KR', 'UnDotum'):
    from matplotlib import font_manager
    if any(_font in f.name for f in font_manager.fontManager.ttflist):
        plt.rcParams['font.family'] = _font
        break


# ---------------------------------------------------------------- 도우미
def results(rows, phase='result'):
    return [r for r in rows if r['phase'] == phase]


def cv(vals):
    v = np.asarray(vals, dtype=float)
    return float(v.std(ddof=1) / v.mean()) if len(v) > 1 and v.mean() else float('nan')


def curves_by(rows, phases=('load',)):
    """{(point_id, trial): [(disp, f, phase)]}  disp = 접촉 z − z."""
    contact = {(r['point_id'], r['trial']): r['note_d'].get('contact_z')
               for r in results(rows)}
    out = defaultdict(list)
    for r in rows:
        if r['phase'] in phases and r['z_mm'] is not None:
            key = (r['point_id'], r['trial'])
            cz = contact.get(key)
            if cz is not None:
                out[key].append((cz - r['z_mm'], r['fz_n'], r['phase']))
    return out


def disp_at(curve, f_target):
    """곡선에서 힘이 f_target 을 처음 넘는 변위 (선형 보간)."""
    pts = sorted([(d, f) for d, f, *_ in curve], key=lambda x: x[0])
    for (d0, f0), (d1, f1) in zip(pts, pts[1:]):
        if (f0 - f_target) * (f1 - f_target) <= 0 and f1 != f0:
            return d0 + (f_target - f0) * (d1 - d0) / (f1 - f0)
    return None


def fmt(v, nd=3):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return '-'
    return f'{v:.{nd}f}' if isinstance(v, (float, np.floating)) else str(v)


def pf(ok):
    return 'PASS' if ok else 'FAIL'


def scatter_map(ax, xs, ys, vals, title, cmap='viridis'):
    sc = ax.scatter(xs, ys, c=vals, s=260, cmap=cmap, edgecolors='k')
    for x, y, v in zip(xs, ys, vals):
        ax.annotate(fmt(v, 2), (x, y), ha='center', va='center', fontsize=7, color='w')
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 300)
    ax.set_aspect('equal')
    ax.set_xlabel('x (mm)')
    ax.set_ylabel('y (mm)')
    ax.set_title(title)
    plt.colorbar(sc, ax=ax, shrink=0.8)


# ---------------------------------------------------------------- 시험별 요약
class Out:
    def __init__(self, folder):
        self.folder = folder
        self.md = []
        self.decide = []

    def fig(self, name, fig):
        fig.tight_layout()
        fig.savefig(self.folder / name, dpi=110)
        plt.close(fig)
        self.md.append(f'![{name}]({name})\n')
        return name


def s_t11(rows, cfg, o):
    c = cfg['criteria']
    tn = cfg['tests']['t11']['target_n']
    res = [r for r in results(rows) if r['note_d'].get('kind') == 'press']
    probes = {r['point_id']: r['note_d']['contact_z'] for r in results(rows)
              if r['note_d'].get('kind') == 'probe'}
    by = defaultdict(list)
    for r in res:
        by[r['point_id']].append(r['note_d'])
    # 힘-변위 그림
    curves = curves_by(rows, ('load', 'unload'))
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.5))
    cols = {}
    for (pid, trial), cur in sorted(curves.items()):
        ax = axs[0] if pid.endswith('_sponge') else axs[1]
        col = cols.setdefault(pid, f'C{len(cols)}')
        for ph, ls in (('load', '-'), ('unload', '--')):
            pts = [x for x in cur if x[2] == ph]
            ax.plot([x[0] for x in pts], [x[1] for x in pts], color=col, lw=0.8, ls=ls,
                    label=pid if int(trial) == 1 and ph == 'load' else None)
    for ax, t in zip(axs, ('스펀지 있음', '스펀지 없음 (받침+팔·손가락)')):
        ax.set_xlabel('변위 (mm)')
        ax.set_ylabel('힘 (N)')
        ax.set_title(f't11 {t} (실선 누름, 점선 올림)')
        ax.legend()
    name = o.fig('t11_chain.png', fig)

    o.md.append(f'| 점 | 처음 찾은 높이 | 접촉 z 평균 | 접촉 z σ | {tn:g}N 깊이 평균 | 깊이 σ | 판정 |\n'
                '|---|---|---|---|---|---|---|')
    stat, sig_ok = {}, True
    for pid in sorted(by):
        z = [d['contact_z'] for d in by[pid]]
        dp = [d['depth'] for d in by[pid]]
        sz = float(np.std(z, ddof=1)) if len(z) > 1 else float('nan')
        sd = float(np.std(dp, ddof=1)) if len(dp) > 1 else float('nan')
        stat[pid] = (float(np.mean(z)), float(np.mean(dp)), sd)
        ok = sd <= c['t11_sigma_mm'] if pid.endswith('_bed') else sd / max(np.mean(dp), 1e-9) <= c['cv_max']
        sig_ok &= bool(ok)
        o.md.append(f'| {pid} | {fmt(probes.get(pid), 2)} | {fmt(np.mean(z), 2)} | {fmt(sz)} | '
                    f'{fmt(np.mean(dp))} | {fmt(sd)} | {pf(ok)} |')
    o.md.append('\n(판정: 스펀지 없음은 깊이 σ ≤ {0}mm, 스펀지 있음은 깊이 CV ≤ {1:.0%})\n'
                .format(c['t11_sigma_mm'], c['cv_max']))
    names = sorted({p.rsplit('_', 1)[0] for p in stat})
    o.md.append('| 점 | 스펀지 두께 (윗면 − 블럭판) | 받침+사슬 변위 | 스펀지만 눌린 깊이 (보정) |\n|---|---|---|---|')
    chain = []
    for n in names:
        s_, b_ = stat.get(f'{n}_sponge'), stat.get(f'{n}_bed')
        th = s_[0] - b_[0] if s_ and b_ else None
        if b_:
            chain.append(b_[1])
        o.md.append(f'| {n} | {fmt(th, 2)} | {fmt(b_[1] if b_ else None)} | '
                    f'{fmt(s_[1] - b_[1] if s_ and b_ else None)} |')
    beds = [stat[f'{n}_bed'][0] for n in names if f'{n}_bed' in stat]
    if len(beds) == 2:
        o.md.append(f'\n블럭판 높이 차 (두 점): {fmt(beds[0] - beds[1], 2)} mm')
    worst = max(chain) if chain else float('nan')
    warn = worst > c['t11_warn_mm']
    o.md.append(f'\n받침+사슬 변위 최대 {fmt(worst)}mm → '
                f'{"⚠️ 경고: 무시 못 함 (받침 보강 또는 보정)" if warn else "무시해도 됨"}\n')
    o.decide.append(('측정 사슬', f'{tn:g}N 받침+사슬 변위 최대 {fmt(worst)}mm{" ⚠️" if warn else ""}',
                     name, pf(sig_ok)))


def s_t12(rows, cfg, o):
    air = [r for r in rows if r['phase'] == 'air']
    by = defaultdict(list)
    pos = {}
    for r in air:
        by[r['point_id']].append(r['fz_n'])
        pos[r['point_id']] = (r['x_mm'], r['y_mm'])
    ids = sorted(by)
    means = [float(np.mean(by[i])) for i in ids]
    spread = max(means) - min(means) if means else float('nan')
    within = max((max(by[i]) - min(by[i]) for i in ids), default=float('nan'))
    fig, ax = plt.subplots(figsize=(5.5, 5))
    scatter_map(ax, [pos[i][0] for i in ids], [pos[i][1] for i in ids], means,
                't12 점별 공중 힘 평균 (N)', 'coolwarm')
    name = o.fig('t12_air.png', fig)
    ok = spread <= cfg['criteria']['t12_range_n']
    rec = '장마다 영점 (tare_each_point: false)' if ok else '점마다 영점 (tare_each_point: true)'
    o.md.append(f'점별 평균의 최대−최소 **{fmt(spread)}N**, 한 점 안 반복 최대 차 {fmt(within)}N → '
                f'추천: **{rec}**\n')
    o.decide.append(('영점 주기', rec, name, 'INFO'))


def s_t13(rows, cfg, o):
    res = results(rows)
    data = defaultdict(lambda: defaultdict(list))
    for r in res:
        n = r['note_d']
        data[n.get('surface')][n.get('speed')].append(n.get('contact_z'))
    lim = cfg['criteria']['t13_err_mm']
    fig, ax = plt.subplots(figsize=(7, 4))
    o.md.append('| 면 | 속도 mm/s | 접촉 z 평균 | 가장 느린 속도 대비 | σ |\n|---|---|---|---|---|')
    ok_speeds = None
    for k, (surf, d) in enumerate(sorted(data.items())):
        speeds = sorted(d)
        base = np.mean(d[speeds[0]])
        errs = []
        for sp in speeds:
            m = float(np.mean(d[sp]))
            e = m - base
            errs.append(e)
            o.md.append(f'| {surf} | {fmt(sp, 0)} | {fmt(m)} | {e:+.3f} | {fmt(np.std(d[sp], ddof=1) if len(d[sp]) > 1 else None)} |')
        good = {sp for sp, e in zip(speeds, errs) if abs(e) <= lim}
        ok_speeds = good if ok_speeds is None else ok_speeds & good
        ax.bar(np.arange(len(speeds)) + k * 0.4, errs, width=0.4, label=surf)
        ax.set_xticks(np.arange(len(speeds)) + 0.2, [f'{s:g}' for s in speeds])
    ax.axhline(lim, color='r', ls=':')
    ax.axhline(-lim, color='r', ls=':')
    ax.set_xlabel('접근 속도 (mm/s)')
    ax.set_ylabel('접촉 높이 차 (mm)')
    ax.set_title('t13 속도별 접촉 높이 (가장 느린 속도 대비)')
    ax.legend()
    name = o.fig('t13_speed.png', fig)
    best = max(ok_speeds) if ok_speeds else None
    o.md.append(f'\n오차 ≤ {lim}mm 인 가장 빠른 속도: **{fmt(best, 0)} mm/s**\n')
    o.decide.append(('접근 속도', f'{fmt(best, 0)} mm/s', name, pf(best is not None)))


def s_t14(rows, cfg, o):
    by = defaultdict(list)
    for r in results(rows):
        by[r['note_d'].get('force_set')].append(r['note_d']['depth'])
    lo, hi = cfg['criteria']['t14_depth_mm']
    fs = sorted(by)
    means = [float(np.mean(by[f])) for f in fs]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.errorbar(fs, means, yerr=[np.std(by[f]) for f in fs], marker='o', capsize=3)
    ax.axhspan(lo, hi, color='g', alpha=0.15, label=f'목표 깊이 {lo}~{hi}mm')
    ax.set_xlabel('목표 힘 (N)')
    ax.set_ylabel('깊이 (mm)')
    ax.set_title('t14 힘-깊이')
    ax.legend()
    name = o.fig('t14_force.png', fig)
    o.md.append('| 힘 N | 깊이 평균 | CV |\n|---|---|---|')
    for f, m in zip(fs, means):
        o.md.append(f'| {fmt(f, 0)} | {fmt(m, 2)} | {fmt(cv(by[f]) * 100, 1)}% |')
    inside = [(abs(m - (lo + hi) / 2), f) for f, m in zip(fs, means) if lo <= m <= hi]
    best = min(inside)[1] if inside else None
    o.md.append(f'\n추천 목표 힘: **{fmt(best, 0)} N**\n')
    o.decide.append(('목표 힘', f'{fmt(best, 0)} N', name, pf(best is not None)))


def s_t15(rows, cfg, o):
    by = defaultdict(list)
    for r in results(rows):
        by[r['note_d'].get('interval')].append((r['trial'], r['note_d']['depth']))
    lim = cfg['criteria']['t15_change']
    gaps = sorted(by)
    changes = []
    o.md.append('| 간격 s | 깊이(회차 순) | 첫 회 대비 최대 변화 |\n|---|---|---|')
    for g in gaps:
        d = [v for _, v in sorted(by[g], key=lambda x: int(x[0]))]
        ch = max(abs(x - d[0]) / d[0] for x in d[1:]) if len(d) > 1 else float('nan')
        changes.append(ch)
        o.md.append(f'| {fmt(g, 0)} | {", ".join(fmt(x, 2) for x in d)} | {fmt(ch * 100, 2)}% |')
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(gaps, [c * 100 for c in changes], marker='o')
    ax.axhline(lim * 100, color='r', ls=':')
    ax.set_xlabel('누름 간격 (s)')
    ax.set_ylabel('깊이 변화율 (%)')
    ax.set_title('t15 간격별 회복')
    name = o.fig('t15_recovery.png', fig)
    best = next((g for g, c in zip(gaps, changes) if c <= lim), None)
    o.md.append(f'\n변화 ≤ {lim * 100:.0f}% 인 최소 간격: **{fmt(best, 0)} s**\n')
    o.decide.append(('회복 간격', f'{fmt(best, 0)} s', name, pf(best is not None)))


def s_t16(rows, cfg, o, title='t16', key='같은 점 CV'):
    d = [r['note_d']['depth'] for r in results(rows) if r['point_id'] == 'R']
    c = cv(d)
    ok = c <= cfg['criteria']['cv_max']
    o.md.append(f'{title} 같은 점 {len(d)}회: 깊이 평균 {fmt(np.mean(d) if d else None, 2)}mm, '
                f'CV **{fmt(c * 100, 2)}%** → {pf(ok)}\n')
    if key:
        o.decide.append((key, f'{fmt(c * 100, 2)}%', f'{title} 표', pf(ok)))
    return c


def s_t17(rows, cfg, o):
    c = cfg['criteria']
    res = [r for r in results(rows) if r['point_id'].startswith('P')]
    by = defaultdict(list)
    pos = {}
    for r in res:
        by[r['point_id']].append(r)
        pos[r['point_id']] = (r['x_mm'], r['y_mm'])
    ids = sorted(by)
    if not ids:
        return
    dm = [float(np.mean([r['note_d']['depth'] for r in by[i]])) for i in ids]
    cz = [float(np.mean([r['note_d']['contact_z'] for r in by[i]])) for i in ids]
    cvs = [cv([r['note_d']['depth'] for r in by[i]]) for i in ids]
    zsd = [float(np.std([r['note_d']['contact_z'] for r in by[i]], ddof=1))
           if len(by[i]) > 1 else float('nan') for i in ids]
    fig, axs = plt.subplots(1, 3, figsize=(16, 5))
    xs, ys = [pos[i][0] for i in ids], [pos[i][1] for i in ids]
    scatter_map(axs[0], xs, ys, dm, '깊이 평균 (mm)')
    scatter_map(axs[1], xs, ys, [z - min(cz) for z in cz], '접촉 높이 (최저 대비 mm)')
    scatter_map(axs[2], xs, ys, [v * 100 for v in cvs], '깊이 CV (%)', 'magma')
    name = o.fig('t17_scan.png', fig)
    max_cv = float(np.nanmax(cvs))
    max_zsd = float(np.nanmax(zsd)) if not all(np.isnan(zsd)) else float('nan')
    sheets = defaultdict(list)
    for r in res:
        sheets[r['note_d'].get('sheet', '-')].append(r['note_d']['depth'])
    sm = {k: float(np.mean(v)) for k, v in sheets.items()}
    sheet_diff = (max(sm.values()) - min(sm.values())) / np.mean(list(sm.values())) if len(sm) > 1 else None
    per_pt = [r['note_d'].get('per_point_s') for r in rows if r['phase'] == 'scan_time']
    pp = float(np.mean(per_pt)) if per_pt else None
    o.md.append(f'점별 깊이 CV 최대 **{fmt(max_cv * 100, 2)}%** ({pf(max_cv <= c["cv_max"])}), '
                f'두께(접촉 높이) σ 최대 **{fmt(max_zsd)}mm** ({pf(max_zsd <= c["thickness_sigma_mm"])}), '
                f'시트 간 차 {fmt(sheet_diff * 100 if sheet_diff is not None else None, 1)}% '
                f'({"시트 1장뿐" if sheet_diff is None else pf(sheet_diff <= c["t17_sheet_diff"])}), '
                f'점당 {fmt(pp, 2)}s ({pf(pp is not None and pp <= c["t17_point_s"])})\n')
    o.decide.append(('스캔 점별 CV / 점당 시간', f'{fmt(max_cv * 100, 2)}% / {fmt(pp, 2)}s', name,
                     pf(max_cv <= c['cv_max'] and pp is not None and pp <= c['t17_point_s'])))
    o.decide.append(('두께 반복성 σ (1-8)', f'{fmt(max_zsd)}mm', name, pf(max_zsd <= c['thickness_sigma_mm'])))


def s_t19(rows, cfg, o):
    c = cfg['criteria']
    gap = next((r['note_d'].get('gap_mm') for r in rows if r['phase'] == 'gap'), None)
    pin = [r['note_d'].get('pinch') for r in rows if r['phase'] == 'pinch']
    seen = [p for p in pin if p is not None]
    n_pinch = int(sum(seen))
    seat = [r['note_d'] for r in rows if r['phase'] == 'seat_check']
    lo = [s['lo_z'] for s in seat]
    hi = [s['hi_z'] for s in seat]
    dl = [s['seat_delta'] for s in seat]
    sd = lambda v: float(np.std(v, ddof=1)) if len(v) > 1 else float('nan')
    s_lo, s_hi = sd(lo), sd(hi)
    ok_sig = max(s_lo, s_hi) <= c['t19_ref_sigma_mm']
    ok_pin = n_pinch <= c['t19_pinch_max'] if seen else None
    lo_n, hi_n = cfg['press']['seat_check_n']
    o.md.append('| 항목 | 값 | 기준 | 판정 |\n|---|---|---|---|')
    o.md.append(f'| 닫았을 때 틈 | {fmt(gap, 2)} mm | 기록 | - |')
    o.md.append(f'| 폼 끼임 | {n_pinch}/{len(seen)}회' + ('' if seen else ' (관찰 안 함)') +
                f' | {c["t19_pinch_max"]}회 | {pf(ok_pin) if ok_pin is not None else "-"} |')
    o.md.append(f'| 기준점 {lo_n:g}N 높이 σ | {fmt(s_lo)} mm | ≤{c["t19_ref_sigma_mm"]} | {pf(s_lo <= c["t19_ref_sigma_mm"])} |')
    o.md.append(f'| 기준점 {hi_n:g}N 높이 σ | {fmt(s_hi)} mm | ≤{c["t19_ref_sigma_mm"]} | {pf(s_hi <= c["t19_ref_sigma_mm"])} |')
    o.md.append(f'| {lo_n:g}N↔{hi_n:g}N 차 (기준점 확인 기준값) | 평균 {fmt(np.mean(dl) if dl else None)} mm, '
                f'σ {fmt(sd(dl))} | 기록 | - |\n')
    ok = ok_sig and (ok_pin is not False)
    o.decide.append(('손가락 끝', f'끼임 {n_pinch}회, 기준점 σ {fmt(max(s_lo, s_hi))}mm, '
                     f'기준점 차 {fmt(np.mean(dl) if dl else None)}mm (매 장 ±0.3mm)', 't19 표', pf(ok)))


def s_t110(rows, cfg, o):
    c = cfg['criteria']
    # ⓐ 거리별 증가율
    by = defaultdict(list)
    for r in rows:
        if r['phase'] == 'rate':
            by[r['note_d']['dist']].append(r['note_d']['rate'])
    if by:
        ds = sorted(by)
        ms = [float(np.mean(by[d])) for d in ds]
        radius = None
        for d, m in zip(ds, ms):
            if m >= c['t110_detect_ratio']:
                radius = d
            else:
                break
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(ds, [m * 100 for m in ms], marker='o')
        ax.axhline(c['t110_detect_ratio'] * 100, color='r', ls=':')
        ax.set_xlabel('V25 중심에서 거리 (mm)')
        ax.set_ylabel('깊이 증가율 (%)')
        ax.set_title('t110ⓐ 거리-증가율')
        name = o.fig('t110_rate.png', fig)
        o.md.append('거리별 증가율: ' + ', '.join(f'{d:g}mm {m * 100:+.1f}%' for d, m in zip(ds, ms))
                    + f' → 감지 반경 **{fmt(radius, 0)} mm**\n')
        o.decide.append(('감지 반경', f'{fmt(radius, 0)} mm', name, pf(radius is not None)))
    # ⓑ 하중 곡선과 꺾임점
    curves = {k: v for k, v in curves_by(rows).items() if k[0].startswith('curve_')}
    if curves:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        knees = defaultdict(list)
        cols = {}
        for (pid, trial), cur in sorted(curves.items()):
            d = [x[0] for x in cur]
            f = [x[1] for x in cur]
            col = cols.setdefault(pid, f'C{len(cols)}')
            ax.plot(d, f, color=col, lw=0.8, label=pid[6:] if int(trial) == 1 else None)
            k = find_knee(d, f)
            knees[pid].append(k)
            if k:
                ax.plot(k['disp'], k['force'], 'x', color=col, ms=10, mew=2)
        ax.set_xlabel('변위 (mm)')
        ax.set_ylabel('힘 (N)')
        ax.set_title('t110ⓑ 하중 곡선 (× 꺾임점)')
        ax.legend()
        name = o.fig('t110_curves.png', fig)
        o.md.append('| 곡선 | 꺾임 검출 | 꺾임 변위 평균 |\n|---|---|---|')
        for pid, ks in sorted(knees.items()):
            found = [k for k in ks if k]
            o.md.append(f'| {pid[6:]} | {len(found)}/{len(ks)} | '
                        f'{fmt(np.mean([k["disp"] for k in found]) if found else None, 1)} |')
        void_ok = all(all(k for k in ks) for p, ks in knees.items() if not p.endswith('normal'))
        normal_ok = not any(k for p, ks in knees.items() if p.endswith('normal') for k in ks)
        use = void_ok and normal_ok
        o.md.append(f'\n기공에서 모두 검출 {void_ok}, 정상에서 오검출 없음 {normal_ok} → '
                    f'꺾임점 **{"사용" if use else "사용 보류"}**\n')
        o.decide.append(('꺾임점 사용 여부', '사용' if use else '보류', name, pf(use)))
    # ⓒ 경계 탐색
    srch = [dict(r['note_d'], trial=r['trial']) for r in rows if r['phase'] == 'search']
    if srch:
        k = estimate_k([(s['two_r'], s['true_d']) for s in srch])
        fig, ax = plt.subplots(figsize=(5.5, 5))
        o.md.append('| 기공 | 회차 | 중심 오차 mm | 2r | k 보정 후 지름 | 지름 오차 | 누름 수 |\n|---|---|---|---|---|---|---|')
        for s in srch:
            err = float(np.hypot(s['cx'] - s['true_x'], s['cy'] - s['true_y']))
            dcor = s['two_r'] - k
            o.md.append(f'| {s["void"]} | {s["trial"]} | {fmt(err, 1)} | {fmt(s["two_r"], 1)} | '
                        f'{fmt(dcor, 1)} | {fmt(dcor - s["true_d"], 1)} | {int(s["presses"])} |')
            ax.add_patch(plt.Circle((s['true_x'], s['true_y']), s['true_d'] / 2, fill=False, color='k'))
            ax.add_patch(plt.Circle((s['cx'], s['cy']), dcor / 2, fill=False, color='C1', ls='--'))
        probes = [r for r in results(rows) if r['point_id'].startswith('bs_')]
        ax.scatter([r['x_mm'] for r in probes], [r['y_mm'] for r in probes], s=8, c='C0')
        ax.set_xlim(0, 300)
        ax.set_ylim(0, 300)
        ax.set_aspect('equal')
        ax.set_title('t110ⓒ 정답(검정) vs 추정(주황), 점 = 누른 곳')
        name = o.fig('t110_search.png', fig)
        o.md.append(f'\n지름 보정 **k = {k:.1f} mm** (추정 2r − 실제 지름 평균)\n')
        o.decide.append(('지름 보정 k', f'{k:.1f} mm', name, 'INFO'))


def s_t2(rows, cfg, o):
    steps = defaultdict(list)
    for r in rows:
        if r['phase'] == 'step':
            steps[r['point_id']].append(r['note_d'])
    cyc = [r['note_d'] for r in rows if r['phase'] == 'cycle']
    o.md.append('| 단계 | 평균 시간 s | 통과 |\n|---|---|---|')
    for s, v in sorted(steps.items(), key=lambda kv: int(kv[0].split('_')[0]) if kv[0][0].isdigit() else 99):
        o.md.append(f'| {s} | {fmt(np.mean([x["dt"] for x in v]), 1)} | '
                    f'{sum(int(x["ok"]) for x in v)}/{len(v)} |')
    lim = cfg['tests']['t2']['cycle_limit_s']
    ok = bool(cyc) and all(x['total_s'] <= x.get('limit', lim) and x['manual'] == 0 for x in cyc)
    lim = cyc[0].get('limit', lim) if cyc else lim
    o.md.append('\n사이클: ' + ', '.join(f'{x["total_s"]:.1f}s(수동 {int(x["manual"])})' for x in cyc)
                + f' → {pf(ok)} (기준 ≤{lim:g}s, 수동 0)\n')
    o.decide.append(('한 사이클', ', '.join(f'{x["total_s"]:.0f}s' for x in cyc), 't2 표', pf(ok)))


SUMMARIZERS = [('t11_chain', '1-1 측정 사슬', s_t11), ('t12_tare', '1-2 공중 힘·영점', s_t12),
               ('t13_speed', '1-3 접근 속도', s_t13), ('t14_force', '1-4 목표 힘', s_t14),
               ('t15_recovery', '1-5 회복 간격', s_t15), ('t16_repeat', '1-6 같은 점 반복', s_t16),
               ('t17_scan', '1-7 27점 스캔', s_t17), ('t19_finger', '1-9 손가락 끝', s_t19),
               ('t110_signal', '1-10 기공 신호', s_t110), ('t2_cycle', '시험 2 한 사이클', s_t2)]


def quick_summary(test_id, rows, cfg, out_dir):
    """시험 직후 터미널에 보여줄 요약 (그래프는 out_dir 에 저장)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    o = Out(out_dir)
    for tid, _, fn in SUMMARIZERS:
        if tid == test_id:
            try:
                fn(rows, cfg, o)
            except Exception as e:
                o.md.append(f'분석 실패: {e}')
    return [m for m in o.md if not m.startswith('![')], o.decide


def build_report(folder, cfg=None):
    folder = Path(folder)
    cfg = cfg or load_config()
    out_dir = folder / 'report'
    out_dir.mkdir(exist_ok=True)
    files = defaultdict(list)
    for p in sorted(folder.glob('*.csv')):
        meta, rows = read_csv(p)
        files[meta.get('test_id') or p.stem.rsplit('_', 1)[0]].append((p, meta, rows))
    o = Out(out_dir)
    body = []
    for tid, title, fn in SUMMARIZERS:
        if tid not in files:
            continue
        rows = [r for _, _, rs in files[tid] for r in rs]
        names = ', '.join(f'`{p.name}` ({m.get("sample_hz", "?")}Hz)' for p, m, _ in files[tid])
        o.md = []
        try:
            fn(rows, cfg, o)
        except Exception as e:  # 한 시험 분석 실패가 전체 보고서를 막지 않게
            o.md.append(f'⚠️ 분석 실패: {e}\n')
        body.append(f'## {title}\n\n파일: {names}\n\n' + '\n'.join(o.md))
    head = ['# 1일차 시험 보고서', '', f'데이터: `{folder}`', '', '## 확정할 값', '',
            '| 항목 | 값 | 근거 | 판정 |', '|---|---|---|---|']
    head += [f'| {a} | {b} | {c} | {d} |' for a, b, c, d in o.decide]
    if not o.decide:
        head.append('| (데이터 없음) | | | |')
    text = '\n'.join(head) + '\n\n' + '\n\n'.join(body) + '\n'
    path = out_dir / 'report.md'
    path.write_text(text, encoding='utf-8')
    return path, o.decide


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        raise SystemExit('사용법: python3 report.py <data 폴더>')
    path, decide = build_report(argv[0])
    print(f'보고서: {path}')
    for a, b, _, d in decide:
        print(f'  {a}: {b} [{d}]')


if __name__ == '__main__':
    main()
