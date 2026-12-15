"""HW3 Part II analysis: conventional vs end-point prediction (EPP), Type III vs Type I.
Reads the newest run of each p2/tb_track_* and p2/tb_load_* bench and writes figures/p2_*.png,
p2_summary.json and report/p2_table.tex.
Note: after the analysis the .print tables are stripped from the .lis files; rerun the benches first."""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import hsp  # noqa: E402
import plotstyle as ps  # noqa: E402

ps.setup()
plt = ps.plt
FIG = os.path.join(HERE, 'figures')
VAR = [('c3', 'Conventional, Type III'), ('e3', 'EPP, Type III'), ('c1', 'Conventional, Type I'), ('e1', 'EPP, Type I')]
T0 = {'c3': 400e-6, 'e3': 400e-6, 'c1': 800e-6, 'e1': 800e-6}   # first event of each bench (gen_part2_tb.py)
BAND = 5e-3


def load(test, v):
    runs = sorted(glob.glob(os.path.join(HERE, 'p2', 'results', 'run_*_tb_%s_%s' % (test, v))))
    if not runs:
        return None, None
    chk = hsp.lis_check(runs[-1])
    if chk['errors']:
        sys.exit('run not clean: ' + runs[-1])
    if not chk['concluded']:
        print('skipped (not finished):', os.path.basename(runs[-1]))
        return None, None
    return hsp.read_prints(hsp.find_lis(runs[-1]))[0][1], os.path.basename(runs[-1])


def settle(t, v, t0, t1, vf, band):
    m = (t > t0) & (t < t1)
    out = np.where(m & (abs(v - vf) > band))[0]
    return (t[out[-1]] - t0) if len(out) else 0.0


def cavg(t, y, a, b, tsw=0.8e-6, dt=5e-9):
    """one-switching-period moving average of y on [a, b] (uniform grid)"""
    n = int(round(tsw / dt)); h = n // 2
    tt = np.arange(a - h * dt, b + h * dt, dt); yy = np.interp(tt, t, y)
    ya = np.convolve(yy, np.ones(n) / n, mode='same')
    return tt[h:-h], ya[h:-h]


def fmean(t, v, a, b):
    return v[(t > a) & (t < b)].mean()


S = {'band_mV': BAND * 1e3, 'track': {}, 'load': {}, 'runs': {}}
TR, LD = {}, {}
for v, name in VAR:
    a = T0[v]
    d, rn = load('track', v)
    if d is not None:
        TR[v] = d; S['runs']['track_' + v] = rn
        t, vo, vc = d[:, 0], d[:, 1], d[:, 3]
        b, e = a + 400e-6, a + 800e-6
        v12, v16, v12b = fmean(t, vo, a - 30e-6, a), fmean(t, vo, b - 30e-6, b), fmean(t, vo, e - 30e-6, e)
        _, vca = cavg(t, vc, a - 5e-6, b)
        S['track'][v] = dict(name=name, v12=v12, v16=v16, v12b=v12b,
                             t_up_us=settle(t, vo, a, b, v16, BAND) * 1e6,
                             t_dn_us=settle(t, vo, b, e, v12b, BAND) * 1e6,
                             ovs_up_mV=(vo[(t > a) & (t < b)].max() - v16) * 1e3,
                             und_dn_mV=(v12b - vo[(t > b) & (t < e)].min()) * 1e3,
                             vc12=fmean(t, vc, a - 30e-6, a), vc16=fmean(t, vc, b - 30e-6, b),
                             vc_swing_mV=(vca.max() - vca.min()) * 1e3)
    d, rn = load('load', v)
    if d is not None:
        LD[v] = d; S['runs']['load_' + v] = rn
        t, vo = d[:, 0], d[:, 1]
        b, c, e = a + 250e-6, a + 500e-6, a + 800e-6
        v1, v5, v1b, v43 = (fmean(t, vo, a - 30e-6, a), fmean(t, vo, b - 30e-6, b),
                            fmean(t, vo, c - 30e-6, c), fmean(t, vo, e - 30e-6, e))
        S['load'][v] = dict(name=name, drop_mV=(v1 - vo[(t > a) & (t < b)].min()) * 1e3,
                            rec_up_us=settle(t, vo, a, b, v5, BAND) * 1e6,
                            ovs_mV=(vo[(t > b) & (t < c)].max() - v5) * 1e3,
                            rec_dn_us=settle(t, vo, b, c, v1b, BAND) * 1e6,
                            line_dev_mV=(vo[(t > c) & (t < e)].max() - v1b) * 1e3,
                            line_rec_us=settle(t, vo, c, e, v43, BAND) * 1e6,
                            dv_line_mV=(v43 - v1b) * 1e3, dv_load_mV=(v1 - v5) * 1e3)
json.dump(S, open(os.path.join(HERE, 'p2_summary.json'), 'w'), indent=1, default=float)

# ---------------- figures ----------------
ROWS = (('Type III', ('c3', 'e3')), ('Type I', ('c1', 'e1')))
if TR:
    fig, ax = plt.subplots(4, 2, figsize=(6.8, 8.4), sharex='col',
                           gridspec_kw=dict(height_ratios=[1.3, 1, 1.3, 1]))
    for r, (tname, vs) in enumerate(ROWS):
        for v in vs:
            if v not in TR:
                continue
            k = [x[0] for x in VAR].index(v); name = dict(VAR)[v]; d = TR[v]
            for j, ts in enumerate((T0[v], T0[v] + 400e-6)):
                tt, vo = cavg(d[:, 0], d[:, 1], ts - 20e-6, ts + 380e-6)
                _, vc = cavg(d[:, 0], d[:, 3], ts - 20e-6, ts + 380e-6)
                _, vr = cavg(d[:, 0], d[:, 2], ts - 20e-6, ts + 380e-6)
                ax[2 * r, j].plot((tt - ts) * 1e6, vo, lw=1.2, label=name, **ps.style(k))
                ax[2 * r + 1, j].plot((tt - ts) * 1e6, vc, lw=1.2, **ps.style(k))
                if v == vs[0]:
                    ax[2 * r, j].plot((tt - ts) * 1e6, 3 * vr, color=ps.INK2, lw=0.8, ls=':', label='3 $V_{REF}$')
        ax[2 * r, 0].set_ylabel('$V_{OUT}$ (V)'); ax[2 * r + 1, 0].set_ylabel('$V_C$ / $V_{a1}$ (V)')
        ax[2 * r, 0].set_title('%s: $V_{REF}$ step up (1.2 $\\rightarrow$ 1.6 V)' % tname, loc='left')
        ax[2 * r, 1].set_title('%s: step down (1.6 $\\rightarrow$ 1.2 V)' % tname, loc='left')
        ax[2 * r + 1, 0].set_title('EA output', loc='left'); ax[2 * r + 1, 1].set_title('EA output', loc='left')
        ax[2 * r, 1].legend(loc='upper right', fontsize=7)
    for j in range(2):
        ax[3, j].set_xlabel('time after the $V_{REF}$ step ($\\mu$s)')
    ps.save(fig, os.path.join(FIG, 'p2_tracking.png'))
if LD:
    fig, ax = plt.subplots(2, 3, figsize=(7.0, 5.2))
    for r, (tname, vs) in enumerate(ROWS):
        for v in vs:
            if v not in LD:
                continue
            k = [x[0] for x in VAR].index(v); name = dict(VAR)[v]; d = LD[v]
            for j, (ts, w) in enumerate(((T0[v], 240e-6), (T0[v] + 250e-6, 240e-6), (T0[v] + 500e-6, 290e-6))):
                m = (d[:, 0] > ts - 10e-6) & (d[:, 0] < ts + w)
                c = ps.style(k).get('color')
                ax[r, j].plot((d[m, 0] - ts) * 1e6, d[m, 1] * 1e3, lw=0.4, alpha=0.25, color=c)
                tt, vo = cavg(d[:, 0], d[:, 1], ts - 10e-6, ts + w)
                ax[r, j].plot((tt - ts) * 1e6, vo * 1e3, lw=1.2, label=name, **ps.style(k))
        ax[r, 0].set_title('%s: 100$\\rightarrow$500 mA' % tname, loc='left')
        ax[r, 1].set_title('500$\\rightarrow$100 mA', loc='left')
        ax[r, 2].set_title('$V_{IN}$ 3.3$\\rightarrow$4.3 V', loc='left')
        ax[r, 0].set_ylabel('$V_{OUT}$ (mV)'); ax[r, 2].legend(loc='upper right', fontsize=6.5)
    for a in ax[1]:
        a.set_xlabel('time after the step ($\\mu$s)')
    ps.save(fig, os.path.join(FIG, 'p2_load_line.png'))

# ---------------- table ----------------
with open(os.path.join(HERE, 'report', 'p2_table.tex'), 'w', newline='\n') as f:
    for v, name in VAR:
        a, b = S['track'].get(v), S['load'].get(v)
        if not a or not b:
            continue
        f.write('%s & %.0f & %.0f & %.0f & %.0f & %.0f & %.1f & %.0f & %.1f \\\\\n' % (
            name, a['t_up_us'], a['t_dn_us'], a['ovs_up_mV'], a['vc_swing_mV'],
            b['drop_mV'], b['rec_up_us'], b['line_dev_mV'], b['line_rec_us']))
for k in ('track', 'load'):
    for v, r in S[k].items():
        print(k, v, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in r.items()})
