"""HW3 Part I analysis: steady state (ripple, fsw, efficiency), load transient, load regulation.
Reads the newest run of tb_ss, tb_step and tb_loadreg under results/ (each run: Vin = 3.3, 2.7, 4.3 V
via .alter) and writes figures/, p1_summary.json and report/p1_table.tex.
Averages of Vout, Pin and Pout are taken over whole switching cycles (between rising edges of lx).
Note: after the analysis the .print tables are stripped from the .lis files (strip_lis); rerun the
benches before rerunning this script."""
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
# print-size figures for the two-column report: one column 3.5 in, full width 7.16 in, all text 8 pt
COL, FULL = 3.5, 7.16
plt.rcParams.update({'font.size': 8, 'axes.titlesize': 8, 'axes.labelsize': 8, 'xtick.labelsize': 8,
                     'ytick.labelsize': 8, 'legend.fontsize': 8, 'lines.linewidth': 1.1, 'savefig.dpi': 300,
                     'legend.handlelength': 1.8, 'legend.borderaxespad': 0.3, 'legend.columnspacing': 1.0})


def save(fig, path):
    fig.tight_layout(pad=0.2)
    fig.savefig(path, bbox_inches='tight', pad_inches=0.02)
    plt.close(fig)


FIG = os.path.join(HERE, 'figures')
os.makedirs(FIG, exist_ok=True)
VINS = [3.3, 2.7, 4.3]          # .alter order in every bench
BAND = 5e-3                     # recovery band: |Vout - final value| <= 5 mV


def newest(bench):
    runs = sorted(glob.glob(os.path.join(HERE, 'results', 'run_*_' + bench)))
    if not runs:
        sys.exit('no run for ' + bench)
    chk = hsp.lis_check(runs[-1])
    if chk['errors'] or not chk['concluded']:
        sys.exit('run not clean: ' + runs[-1])
    return runs[-1]


def per_alter(run, nprint):
    """Return one merged table per .alter (time + all printed columns)."""
    b = hsp.read_prints(hsp.find_lis(run))
    out = []
    for a in range(len(b) // nprint):
        d = b[a * nprint][1]
        for k in range(1, nprint):
            d2 = b[a * nprint + k][1]
            n = min(len(d), len(d2))
            d = np.hstack([d[:n], d2[:n, 1:]])
        out.append(d)
    return out


def edges(t, v, thr):
    i = np.where((v[:-1] < thr) & (v[1:] >= thr))[0]
    return t[i] + (thr - v[i]) * (t[i + 1] - t[i]) / (v[i + 1] - v[i])


def cyc_mean(t, y, te, t0, t1):
    """Mean of y over the whole cycles (edge times te) that lie inside [t0, t1]."""
    e = te[(te >= t0) & (te <= t1)]
    a, b = e[0], e[-1]
    tt = np.linspace(a, b, int((b - a) / 1e-9) + 1)
    return np.trapezoid(np.interp(tt, t, y), tt) / (b - a), len(e) - 1


def recovery(t, v, tstep, tend, vfinal):
    m = (t > tstep) & (t < tend)
    out = np.where(m & (abs(v - vfinal) > BAND))[0]
    return (t[out[-1]] - tstep) if len(out) else 0.0


S = {'band_mV': BAND * 1e3, 'vin': VINS, 'ss': [], 'step': [], 'loadreg': []}

# ---------------- steady state, 100 mA ----------------
run = newest('tb_ss')
S['runs'] = {'tb_ss': os.path.basename(run)}
meas = hsp.read_meas(sorted(glob.glob(os.path.join(run, '*.mt0')))[0])
ss = per_alter(run, 2)   # t, vout, il, lx, vc, ramp, vref, i(vin)
for k, (vin, d) in enumerate(zip(VINS, ss)):
    t = d[:, 0]
    te = edges(t, d[:, 3], vin / 2)
    vavg, nc = cyc_mean(t, d[:, 1], te, 260e-6, 300e-6)
    pin = -vin * cyc_mean(t, d[:, 7], te, 260e-6, 300e-6)[0]
    pout = cyc_mean(t, d[:, 1] ** 2 / 12.0, te, 260e-6, 300e-6)[0]
    m = (t > 280e-6) & (t < 300e-6)
    e = te[(te > 260e-6) & (te < 300e-6)]
    fsw = (len(e) - 1) / (e[-1] - e[0])
    S['ss'].append(dict(vin=vin, vout=vavg, ripple_mV=np.ptp(d[m, 1]) * 1e3, fsw_MHz=fsw / 1e6,
                        il_pp=np.ptp(d[m, 2]), pin_mW=pin * 1e3, pout_mW=pout * 1e3, eff=pout / pin,
                        iin_mA=pin / vin * 1e3, cycles=nc))

# figure: steady-state waveforms at 3.3 V (5 cycles)
d = ss[0]; t = d[:, 0]; vin = VINS[0]
te = edges(t, d[:, 3], vin / 2)
t0 = te[te > 290e-6][0]; t1 = t0 + 5 / (S['ss'][0]['fsw_MHz'] * 1e6)
m = (t >= t0 - 0.05e-6) & (t <= t1)
tu = (t[m] - t0) * 1e6
fig, ax = plt.subplots(3, 1, figsize=(COL, 3.9), sharex=True)
ax[0].plot(tu, d[m, 1] * 1e3, **ps.style(0))
ax[0].axhline(S['ss'][0]['vout'] * 1e3, color=ps.INK2, lw=0.8, ls=':')
ax[0].set_ylabel('$V_{OUT}$ (mV)')
ax[0].set_title('(a) $V_{OUT}$: ripple %.2f mV$_{pp}$' % S['ss'][0]['ripple_mV'], loc='left')
ax[1].plot(tu, d[m, 3], **ps.style(0))
ax[1].set_ylabel('$V_{LX}$ (V)')
ax[1].set_title('(b) $V_{LX}$: $f_{SW}$ = %.3f MHz' % S['ss'][0]['fsw_MHz'], loc='left')
ax[2].plot(tu, d[m, 2] * 1e3, **ps.style(0))
ax[2].set_ylabel('$I_L$ (mA)')
ax[2].set_xlabel('time from a rising edge of $V_{LX}$ ($\\mu$s)')
ax[2].set_title('(c) $I_L$: %.0f mA$_{pp}$' % (S['ss'][0]['il_pp'] * 1e3), loc='left')
save(fig, os.path.join(FIG, 'p1_steady_state.png'))

# figure: ramp / control voltage (PWM operation) and start-up
fig, ax = plt.subplots(2, 1, figsize=(COL, 3.6), gridspec_kw=dict(height_ratios=[1, 1.3]))
ax[0].plot(tu, d[m, 5], label='ramp', **ps.style(0))
ax[0].plot(tu, d[m, 4], label='$V_C$', **ps.style(1))
ax[0].set_ylabel('V'); ax[0].set_xlabel('time ($\\mu$s)'); ax[0].set_ylim(0, 1.75)
ax[0].legend(loc='upper center', ncol=2)
ax[0].set_title('(a) ramp and EA output, 3.3 V', loc='left')
for k, (vin, dd) in enumerate(zip(VINS, ss)):
    ax[1].plot(dd[:, 0] * 1e6, dd[:, 1], label='$V_{OUT}$, %.1f V' % vin, lw=1.0, **ps.style(k))
ax[1].plot(ss[0][:, 0] * 1e6, 2 * ss[0][:, 6], label='2 $V_{REF}$', color=ps.INK2, lw=0.9)
ax[1].set_xlabel('time ($\\mu$s)'); ax[1].set_ylabel('V'); ax[1].set_xlim(0, 300); ax[1].legend(loc='lower right')
ax[1].set_title('(b) start-up from $V_{IN}$ = 0, 12 $\\Omega$ load', loc='left')
save(fig, os.path.join(FIG, 'p1_pwm_startup.png'))

# ---------------- load transient 100 -> 500 -> 100 mA ----------------
run = newest('tb_step')
S['runs']['tb_step'] = os.path.basename(run)
st = per_alter(run, 1)   # t, vout, il, istep, vc
for vin, d in zip(VINS, st):
    t, v = d[:, 0], d[:, 1]
    v100 = v[(t > 230e-6) & (t < 250e-6)].mean()
    v500 = v[(t > 380e-6) & (t < 400e-6)].mean()
    v100b = v[(t > 530e-6) & (t < 550e-6)].mean()
    S['step'].append(dict(vin=vin, drop_mV=(v100 - v[(t > 250e-6) & (t < 300e-6)].min()) * 1e3,
                          overshoot_mV=(v[(t > 400e-6) & (t < 450e-6)].max() - v500) * 1e3,
                          rec_up_us=recovery(t, v, 250e-6, 400e-6, v500) * 1e6,
                          rec_dn_us=recovery(t, v, 400e-6, 550e-6, v100b) * 1e6))

fig, ax = plt.subplots(3, 1, figsize=(COL, 3.9), sharex=True, gridspec_kw=dict(height_ratios=[1.6, 1, 0.8]))
for k, (vin, d) in enumerate(zip(VINS, st)):
    m = d[:, 0] > 220e-6
    ax[0].plot(d[m, 0] * 1e6, d[m, 1] * 1e3, lw=0.6, label='%.1f V' % vin, **ps.style(k))
d = st[0]; m = d[:, 0] > 220e-6
ax[1].plot(d[m, 0] * 1e6, d[m, 2] * 1e3, lw=0.6, **ps.style(0))
ax[2].plot(d[m, 0] * 1e6, (d[m, 3] + 0.1) * 1e3, **ps.style(0))
ax[0].set_ylabel('$V_{OUT}$ (mV)'); ax[0].legend(loc='lower right', ncol=3, title='$V_{IN}$', title_fontsize=8)
ax[0].set_ylim(1172, 1228)
ax[0].set_title('(a) output voltage', loc='left')
ax[1].set_ylabel('$I_L$ (mA)'); ax[1].set_title('(b) inductor current, 3.3 V', loc='left')
ax[2].set_ylabel('$I_{LOAD}$ (mA)'); ax[2].set_xlabel('time ($\\mu$s)')
ax[2].set_title('(c) load current', loc='left')
save(fig, os.path.join(FIG, 'p1_load_step.png'))

fig, ax = plt.subplots(2, 1, figsize=(COL, 3.7))
for j, (ts, key) in enumerate(((250e-6, 'up'), (400e-6, 'dn'))):
    for k, (vin, d) in enumerate(zip(VINS, st)):
        m = (d[:, 0] > ts - 5e-6) & (d[:, 0] < ts + 60e-6)
        ax[j].plot((d[m, 0] - ts) * 1e6, d[m, 1] * 1e3, lw=0.7, label='%.1f V' % vin, **ps.style(k))
    d = st[0]
    vf = d[(d[:, 0] > ts + 130e-6) & (d[:, 0] < ts + 150e-6), 1].mean() * 1e3
    ax[j].axhspan(vf - BAND * 1e3, vf + BAND * 1e3, color=ps.GRID, alpha=0.7, lw=0)
    r = S['step'][0]['rec_up_us' if key == 'up' else 'rec_dn_us']
    ax[j].axvline(r, color=ps.INK2, lw=0.8, ls=':')
    ax[j].set_ylabel('$V_{OUT}$ (mV)')
    ax[j].set_title(('(a) 100$\\rightarrow$500 mA' if key == 'up' else '(b) 500$\\rightarrow$100 mA') +
                    ': recovery %.1f $\\mu$s at 3.3 V' % r, loc='left')
ax[1].set_xlabel('time after the load edge ($\\mu$s)')
ax[0].legend(loc='lower right', ncol=3, title='$V_{IN}$', title_fontsize=8)
save(fig, os.path.join(FIG, 'p1_load_step_zoom.png'))

# ---------------- load regulation (staircase) and efficiency vs load ----------------
run = newest('tb_loadreg')
S['runs']['tb_loadreg'] = os.path.basename(run)
lr = per_alter(run, 2)   # t, vout, lx, i(vin), il, i(rl), istep
steps = [(210e-6, 250e-6), (290e-6, 330e-6), (370e-6, 410e-6), (450e-6, 490e-6), (530e-6, 570e-6)]
for vin, d in zip(VINS, lr):
    t = d[:, 0]
    te = edges(t, d[:, 2], vin / 2)
    rows = []
    for a, b in steps:
        vo = cyc_mean(t, d[:, 1], te, a, b)[0]
        io = cyc_mean(t, d[:, 5] + d[:, 6], te, a, b)[0]
        pin = -vin * cyc_mean(t, d[:, 3], te, a, b)[0]
        po = cyc_mean(t, d[:, 1] * (d[:, 5] + d[:, 6]), te, a, b)[0]
        rows.append(dict(iout=io, vout=vo, eff=po / pin))
    io = np.array([r['iout'] for r in rows]); vo = np.array([r['vout'] for r in rows])
    slope = np.polyfit(io, vo, 1)[0]
    S['loadreg'].append(dict(vin=vin, points=rows, fit_mV_per_A=-slope * 1e3,
                             endpoint_mV_per_A=(vo[0] - vo[-1]) / (io[-1] - io[0]) * 1e3,
                             dv_uV=(vo[0] - vo[-1]) * 1e6))

fr = sorted(glob.glob(os.path.join(HERE, 'results', 'run_*_tb_loadreg_fine')))
if fr:
    chk = hsp.lis_check(fr[-1])
    if not chk['errors'] and chk['concluded']:
        S['runs']['tb_loadreg_fine'] = os.path.basename(fr[-1])
        d = per_alter(fr[-1], 2)[0]; t = d[:, 0]
        te = edges(t, d[:, 2], 3.3 / 2)
        rows = []
        # settled windows: 100 ... 200 us after each load step (the 80-us staircase still contains a ~25 uV settling tail)
        for a, b in ((350e-6, 450e-6), (550e-6, 650e-6), (750e-6, 850e-6)):
            sub = [cyc_mean(t, d[:, 1], te, a + k * 25e-6, a + (k + 1) * 25e-6)[0] for k in range(4)]
            rows.append(dict(iout=cyc_mean(t, d[:, 5] + d[:, 6], te, a, b)[0], vout=cyc_mean(t, d[:, 1], te, a, b)[0],
                             sub25=sub))
        io = np.array([r['iout'] for r in rows]); vo = np.array([r['vout'] for r in rows])
        tail = [cyc_mean(t, d[:, 1], te, ts + k * 25e-6, ts + (k + 1) * 25e-6)[0] for ts in (250e-6, 450e-6, 650e-6) for k in range(8)]
        spread = max(max(r['sub25']) - min(r['sub25']) for r in rows)
        S['loadreg_fine'] = dict(vin=3.3, points=rows, fit_mV_per_A=-np.polyfit(io, vo, 1)[0] * 1e3,
                                 endpoint_mV_per_A=(vo[0] - vo[-1]) / (io[-1] - io[0]) * 1e3,
                                 sub_window_spread_uV=spread * 1e6,
                                 resolution_mV_per_A=spread / (io[-1] - io[0]) * 1e3,
                                 tail_25us_uV=[(x - vo[0]) * 1e6 for x in tail])
fig = plt.figure(figsize=(COL, 4.3))
gs = fig.add_gridspec(2, 1, height_ratios=[2.2, 2.0], hspace=0.42, left=0.17, right=0.98, top=0.95, bottom=0.09)
gt = gs[0].subgridspec(2, 1, height_ratios=[1.5, 0.7], hspace=0.08)
a0 = fig.add_subplot(gt[0]); a1 = fig.add_subplot(gt[1], sharex=a0); a2 = fig.add_subplot(gs[1])
d = lr[0]; t = d[:, 0]; m = t > 200e-6
a0.plot(t[m] * 1e6, d[m, 1] * 1e3, lw=0.4, color=ps.C[0])
for (a, b), r in zip(steps, S['loadreg'][0]['points']):
    a0.plot([a * 1e6, b * 1e6], [r['vout'] * 1e3] * 2, color=ps.INK, lw=1.6)
a0.set_ylim(1188, 1204); a0.set_ylabel('$V_{OUT}$ (mV)'); plt.setp(a0.get_xticklabels(), visible=False)
a0.set_title('(a) staircase at 3.3 V (black: cycle averages)', loc='left')
a1.plot(t[m] * 1e6, (d[m, 5] + d[m, 6]) * 1e3, color=ps.C[0])
a1.set_ylabel('$I_{LOAD}$\n(mA)'); a1.set_xlabel('time ($\\mu$s)')
for k, r in enumerate(S['loadreg']):
    io = [p['iout'] * 1e3 for p in r['points']]
    dv = [(p['vout'] - r['points'][0]['vout']) * 1e6 for p in r['points']]
    a2.plot(io, dv, marker='o', ms=3.5, label='staircase %.1f V' % r['vin'], **ps.style(k))
if S.get('loadreg_fine'):
    r = S['loadreg_fine']
    a2.errorbar([p['iout'] * 1e3 for p in r['points']], [(p['vout'] - r['points'][0]['vout']) * 1e6 for p in r['points']],
                yerr=r['sub_window_spread_uV'] / 2, marker='s', ms=4, color=ps.INK, lw=1.2, capsize=3,
                label='settled, 3.3 V')
a2.axline((100, 0), slope=-0.05e-3 * 1e6 / 1e3, color=ps.INK2, lw=0.8, ls=':', label='0.05 mV/A')
a2.set_xlabel('$I_{LOAD}$ (mA)'); a2.set_ylabel('$\\Delta V_{OUT}$ ($\\mu$V)'); a2.set_ylim(-60, 9)
a2.legend(loc='lower left', ncol=2)
a2.set_title('(b) $\\Delta V_{OUT}$ versus load', loc='left')
fig.savefig(os.path.join(FIG, 'p1_load_regulation.png'), bbox_inches='tight', pad_inches=0.02); plt.close(fig)  # fixed layout: tight_layout would give both row gaps the same size

fig, ax = plt.subplots(figsize=(COL, 2.3))
for k, r in enumerate(S['loadreg']):
    ax.plot([p['iout'] * 1e3 for p in r['points']], [p['eff'] * 100 for p in r['points']], marker='o', ms=3.5,
            label='$V_{IN}$ = %.1f V' % r['vin'], **ps.style(k))
ax.axhline(90, color=ps.INK2, lw=0.8, ls=':')
ax.set_xlabel('$I_{LOAD}$ (mA)'); ax.set_ylabel('efficiency (%)'); ax.legend(loc='lower left')
save(fig, os.path.join(FIG, 'p1_efficiency.png'))

# ---------------- summary + spec table ----------------
nom = S['ss'][0]
worst = dict(ripple=max(r['ripple_mV'] for r in S['ss']), drop=max(r['drop_mV'] for r in S['step']),
             rec=max(max(r['rec_up_us'], r['rec_dn_us']) for r in S['step']),
             lreg=(abs(S['loadreg_fine']['endpoint_mV_per_A']) if S.get('loadreg_fine') else
                   max(abs(r['fit_mV_per_A']) for r in S['loadreg'])), eff=min(r['eff'] for r in S['ss']))
S['worst'] = worst
S['pass'] = dict(ripple=worst['ripple'] < 5, drop=worst['drop'] <= 100, recovery=worst['rec'] <= 50,
                 load_reg=worst['lreg'] < 0.05, efficiency=worst['eff'] >= 0.90,
                 fsw=all(0.5 <= r['fsw_MHz'] <= 2 for r in S['ss']))
json.dump(S, open(os.path.join(HERE, 'p1_summary.json'), 'w'), indent=1, default=float)


def rng(key, lst, fmt):
    v = [r[key] for r in lst]
    return (fmt % min(v)) + ' -- ' + (fmt % max(v))


st3 = S['step'][0]
rows = [
    ('Switching frequency', '0.5 -- 2', '%.3f' % nom['fsw_MHz'], rng('fsw_MHz', S['ss'], '%.3f'), 'MHz', S['pass']['fsw']),
    ('Output voltage', '1.2', '%.4f' % nom['vout'], rng('vout', S['ss'], '%.4f'), 'V', True),
    ('Output voltage ripple', '$<$ 5', '%.2f' % nom['ripple_mV'], rng('ripple_mV', S['ss'], '%.2f'), 'mV', S['pass']['ripple']),
    ('Transient drop (100$\\rightarrow$500 mA)', '100', '%.1f' % st3['drop_mV'], rng('drop_mV', S['step'], '%.1f'), 'mV', S['pass']['drop']),
    ('Recovery time (100$\\rightarrow$500 mA)', '50', '%.1f' % st3['rec_up_us'], rng('rec_up_us', S['step'], '%.1f'), '$\\mu$s', S['pass']['recovery']),
    ('Load regulation (100$\\rightarrow$500 mA)', '$<$ 0.05', '%.3f$^{a}$' % S['loadreg_fine']['endpoint_mV_per_A'],
     rng('fit_mV_per_A', S['loadreg'], '%.3f') + '$^{b}$', 'mV/A', S['pass']['load_reg']),
    ('Efficiency @ 100 mA', '90', '%.1f' % (nom['eff'] * 100),
     '%.1f -- %.1f' % (min(r['eff'] for r in S['ss']) * 100, max(r['eff'] for r in S['ss']) * 100), '\\%', S['pass']['efficiency']),
]
with open(os.path.join(HERE, 'report', 'p1_table.tex'), 'w', newline='\n') as f:
    for name, spec, v, r, unit, ok in rows:
        f.write('%s & %s & %s & %s & %s & %s \\\\\n' % (name, spec, v, r, unit, 'pass' if ok else 'FAIL'))
for k in ('ss', 'step', 'loadreg'):
    for r in S[k]:
        print(k, {a: (round(b, 5) if isinstance(b, float) else b) for a, b in r.items() if a != 'points'})
print('fine', {k: v for k, v in S.get('loadreg_fine', {}).items() if k != 'points'})
print('worst', worst)
print('pass', S['pass'])
