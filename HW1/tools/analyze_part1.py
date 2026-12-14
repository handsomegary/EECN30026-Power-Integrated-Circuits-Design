"""HW1 Part 1 analysis: reads the latest run of each testbench, writes figures to ../figs and
the performance-table values to ../results/summary_part1.json."""
import os, glob, json
import numpy as np
import hsp, loop
from style import plt, C, note

HERE = os.path.dirname(os.path.abspath(__file__))
HW1 = os.path.dirname(HERE)
RES = os.path.join(HW1, 'results')
FIG = os.path.join(HW1, 'figs')
os.makedirs(FIG, exist_ok=True)


def run(tag):
    r = hsp.latest_run(RES, tag)
    if r is None:
        raise SystemExit('no run for ' + tag)
    lis = glob.glob(os.path.join(r, '*.lis'))[0]
    errs, warns = hsp.lis_check(lis)
    if errs:
        raise SystemExit('errors in ' + lis + ': ' + str(errs[:3]))
    return r


def one(r, ext):
    return glob.glob(os.path.join(r, '*.' + ext))[0]


S = {'runs': {}}

# ---------------- loop gain grid (ESR x load) ----------------
r = run('acgrid'); S['runs']['acgrid'] = os.path.basename(r)
grid = []
curves = {}
def lstb(d):
    """.LSTB output -> f, |T| (dB), phase (deg, 180 at DC), metrics (worst PM over all 0 dB crossings)."""
    f = d['hertz']; db = d[[k for k in d if 'db' in k][0]]; ph = d[[k for k in d if 'ph' in k][0]]
    g0, ugf, pm1, pmw, nx = loop.lstb_metrics(f, db, ph)
    phn = np.degrees(np.unwrap(np.radians(ph))); phn = phn - 360 * np.round((phn[0] - 180) / 360)
    return f, db, phn, g0, ugf, pmw, nx


for b in hsp.read_post2(one(r, 'ac0')):
    f, mag, ph, g0, ugf, pm, nx = lstb(b['data'])
    il, esr = float(b['sweep']['il']), float(b['sweep']['resr'])
    grid.append(dict(il=il, esr=esr, dc_gain_db=g0, ugf_hz=ugf, pm_deg=pm, n_cross=nx))
    curves[(round(il, 4), round(esr, 6))] = (f, mag, ph, ugf, pm)
S['loop_grid'] = grid
# lecture method (L/C break) at ESR 0.1 ohm, for comparison
r2 = run('acslide'); S['runs']['acslide'] = os.path.basename(r2)
S['loop_slide'] = []
for b in hsp.read_post2(one(r2, 'ac0')):
    g0, ugf, pm, _ = loop.loop_metrics(b['data']['hertz'], b['data']['v(fb)'])
    S['loop_slide'].append(dict(il=float(b['sweep']['il']), esr=float(b['sweep']['resr']), dc_gain_db=g0, ugf_hz=ugf, pm_deg=pm))

# Bode at the nominal ESR (0.1 ohm) for 1/10/100/200/300 mA
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 5.2), sharex=True)
for k, il in enumerate([0.001, 0.01, 0.1, 0.2, 0.3]):
    f, mag, ph, ugf, pm = curves[(il, 0.1)]
    lab = f'{il*1e3:g} mA (PM {pm:.0f}°, UGF {ugf/1e6:.2g} MHz)' if ugf >= 1e5 else f'{il*1e3:g} mA (PM {pm:.0f}°, UGF {ugf/1e3:.3g} kHz)'
    a1.semilogx(f, mag, color=C[k], label=lab)
    a2.semilogx(f, ph, color=C[k])
a1.axhline(0, color='#9c9c9c', lw=0.8)
a1.set_ylabel('Loop gain (dB)'); a1.legend(loc='lower left'); a1.set_ylim(-60, 80)
a2.set_ylabel('Phase (deg)'); a2.set_xlabel('Frequency (Hz)'); a2.set_ylim(-90, 200)
a1.set_title('Loop gain (.LSTB), C$_{OUT}$ = 4.7 µF, R$_{ESR}$ = 0.1 Ω, V$_{IN}$ = 3.3 V')
a2.set_xlim(0.1, 1e9)
fig.savefig(os.path.join(FIG, 'p1_loop_bode.png')); plt.close(fig)

# Bode at 1 mA and 200 mA vs ESR (mis-cancellation of the ESR zero)
fig, ax = plt.subplots(2, 2, figsize=(9, 5.2), sharex=True)
for j, il in enumerate([0.001, 0.2]):
    for k, esr in enumerate([1e-6, 0.001, 0.01, 0.1, 0.5, 1.0, 5.0]):
        f, mag, ph, ugf, pm = curves[(il, esr)]
        ax[0, j].semilogx(f, mag, color=C[k], label=(f'ESR {esr:g} Ω' if esr > 1e-5 else 'ESR ≈ 0') + f': PM {pm:.0f}°')
        ax[1, j].semilogx(f, ph, color=C[k])
    ax[0, j].axhline(0, color='#9c9c9c', lw=0.8)
    ax[0, j].set_title(f'I$_{{LOAD}}$ = {il*1e3:g} mA'); ax[0, j].legend(loc='lower left', fontsize=7)
    ax[0, j].set_ylim(-60, 80); ax[1, j].set_ylim(-90, 200); ax[1, j].set_xlabel('Frequency (Hz)')
    ax[1, j].set_xlim(0.1, 1e9)
ax[0, 0].set_ylabel('Loop gain (dB)'); ax[1, 0].set_ylabel('Phase (deg)')
fig.savefig(os.path.join(FIG, 'p1_loop_esr.png')); plt.close(fig)

# PM vs ESR summary
fig, a = plt.subplots(figsize=(6, 3.4))
esrs = sorted(set(g['esr'] for g in grid))
for k, il in enumerate([0.001, 0.01, 0.1, 0.2, 0.3]):
    pms = [next(g['pm_deg'] for g in grid if abs(g['il'] - il) < 1e-6 and g['esr'] == e) for e in esrs]
    a.semilogx(esrs, pms, 'o-', color=C[k], ms=4, label=f'{il*1e3:g} mA')
a.axhline(45, color='#9c9c9c', ls='--', lw=0.8); a.text(1.1e-6, 47, '45°', color='#666666', fontsize=8)
a.set_xlabel('R$_{ESR}$ (Ω)  (1 µΩ plotted for ESR ≈ 0)'); a.set_ylabel('Phase margin (deg)'); a.legend(ncol=5, loc='lower left')
a.set_title('Phase margin vs ESR and load (C$_{OUT}$ = 4.7 µF)')
fig.savefig(os.path.join(FIG, 'p1_pm_vs_esr.png')); plt.close(fig)

# ---------------- PSR ----------------
r = run('psr'); S['runs']['psr'] = os.path.basename(r)
fig, a = plt.subplots(figsize=(6.4, 3.6))
psr = []
for k, b in enumerate(hsp.read_post2(one(r, 'ac0'))):
    d = b['data']; f = d['hertz']; p = d['vdb(vout)']
    il, esr = b['sweep']['il'], b['sweep']['resr']
    a.semilogx(f, p, color=C[k], label=f'{il*1e3:g} mA, ESR {esr:g} Ω')
    psr.append(dict(il=il, esr=esr, **{f'psr_{int(fx)}hz_db': float(np.interp(np.log10(fx), np.log10(f), p)) for fx in (100, 1e3, 1e4, 1e5, 1e6)}))
a.set_xlabel('Frequency (Hz)'); a.set_ylabel('PSR = v$_{out}$/v$_{in}$ (dB)'); a.legend(fontsize=7, ncol=2)
a.set_title('Power-supply rejection (C$_{OUT}$ = 4.7 µF)')
fig.savefig(os.path.join(FIG, 'p1_psr.png')); plt.close(fig)
S['psr'] = psr

# ---------------- DC: load regulation ----------------
r = run('loadreg'); S['runs']['loadreg'] = os.path.basename(r)
ms = hsp.read_measure(one(r, 'ms0'))
S['loadreg'] = ms
fig, a = plt.subplots(figsize=(6, 3.4))
for k, b in enumerate(hsp.read_post2(one(r, 'sw0'))):
    d = b['data']; x = d['il'] if 'il' in d else list(d.values())[0]
    a.plot(x * 1e3, d['v(vout)'], color=C[k], label=f'V$_{{IN}}$ = {b["sweep"].get("vinp", 0):g} V')
a.set_xlabel('I$_{LOAD}$ (mA)'); a.set_ylabel('V$_{OUT}$ (V)'); a.legend()
m33 = [m for m in ms if abs(m['vinp'] - 3.3) < 1e-6][0]
note(a, f'V$_{{IN}}$=3.3 V: 1→200 mA {m33["ldr_200"]:.1f} mV/A, 1→300 mA {m33["ldr_300"]:.1f} mV/A', xy=(0.02, 0.12))
a.set_title('Load regulation')
fig.savefig(os.path.join(FIG, 'p1_loadreg.png')); plt.close(fig)

# ---------------- DC: line regulation + dropout ----------------
r = run('linereg'); S['runs']['linereg'] = os.path.basename(r)
ms = hsp.read_measure(one(r, 'ms0'))
S['linereg'] = ms
fig, (a, b2) = plt.subplots(1, 2, figsize=(9, 3.4))
for k, b in enumerate(hsp.read_post2(one(r, 'sw0'))):
    d = b['data']; x = list(d.values())[0]
    lab = f'{b["sweep"]["il"]*1e3:g} mA'
    a.plot(x, d['v(vout)'], color=C[k], label=lab)
    msk = x >= 3.2
    b2.plot(x[msk], (d['v(vout)'][msk] - d['v(vout)'][msk][-1]) * 1e3, color=C[k], label=lab)
a.plot([2.7, 4.3], [2.7, 4.3], color='#9c9c9c', ls=':', lw=0.8, label='V$_{OUT}$ = V$_{IN}$')
a.set_xlabel('V$_{IN}$ (V)'); a.set_ylabel('V$_{OUT}$ (V)'); a.set_ylim(2.6, 3.1); a.legend(loc='lower right')
m200 = [m for m in ms if abs(m['il'] - 0.2) < 1e-6][0]
note(a, f'Dropout @200 mA = {m200["vdropout"]:.0f} mV\n(V$_{{IN}}$ where V$_{{OUT}}$ falls 30 mV)')
a.set_title('V$_{OUT}$ vs V$_{IN}$ (dropout)')
b2.set_xlabel('V$_{IN}$ (V)'); b2.set_ylabel('V$_{OUT}$ − V$_{OUT}$(4.3 V)  (mV)'); b2.legend(loc='lower right')
b2.set_title('Line regulation, regulated range')
fig.savefig(os.path.join(FIG, 'p1_linereg_dropout.png')); plt.close(fig)

# ---------------- transient ----------------
def settle_time(t, v, t0, t1, tol=1e-3):
    m = (t >= t0) & (t <= t1)
    tt, vv = t[m], v[m]
    vfin = np.mean(vv[tt >= t1 - 5e-6])
    out = np.where(np.abs(vv - vfin) > tol)[0]
    ts = (tt[out[-1]] - t0) if len(out) else 0.0
    return ts, vfin


def step_metrics(t, v, tstep, tend, rising_load):
    pre = np.mean(v[(t >= tstep - 10e-6) & (t < tstep)])
    m = (t >= tstep) & (t <= tend)
    ts, vfin = settle_time(t, v, tstep, tend)
    if rising_load:
        drop = (pre - v[m].min()) * 1e3          # total dip from the pre-step level
        dyn = (vfin - v[m].min()) * 1e3          # dip beyond the new steady state
        return dict(t_r_us=ts * 1e6, drop_mv=drop, dip_beyond_final_mv=dyn, v_pre=pre, v_final=vfin)
    over = (v[m].max() - pre) * 1e3              # total rise from the pre-step level
    dyn = (v[m].max() - vfin) * 1e3              # overshoot above the new steady state
    return dict(t_r_us=ts * 1e6, rise_mv=over, overshoot_beyond_final_mv=dyn, v_pre=pre, v_final=vfin)


r = run('tran'); S['runs']['tran'] = os.path.basename(r)
d = hsp.read_post2(one(r, 'tr0'))[0]['data']
t = d['time']; v = d['v(vout)']
S['tran'] = {
    '1m_to_200m': step_metrics(t, v, 300e-6, 350e-6, True),
    '200m_to_1m': step_metrics(t, v, 350e-6, 400e-6, False),
    '1m_to_300m': step_metrics(t, v, 400e-6, 450e-6, True),
    '300m_to_1m': step_metrics(t, v, 450e-6, 500e-6, False),
}
S['iq_ua'] = None
d['iload'] = d['i(il)'] + d.get('i(rl)', 0 * t)
pm_ = t < 300e-6
vfin0 = float(np.mean(v[(t > 250e-6) & (t < 300e-6)]))
S['power_on'] = dict(
    vout_peak=float(v[pm_].max()), overshoot_mv=float((v[pm_].max() - vfin0) * 1e3),
    t_reach_99pct_us=float(t[np.argmax(v > 0.99 * vfin0)] * 1e6),
    inrush_peak_ma=float((-d['i(x1.mps)'][pm_]).max() * 1e3), vout_min=float(v[pm_].min()))
# power-on + full view
fig, ax = plt.subplots(5, 1, figsize=(6.6, 7.6), sharex=True)
sig = [('v(vin)', 'V$_{IN}$ (V)', 1), ('v(vout)', 'V$_{OUT}$ (V)', 1), ('v(x1.vg)', 'V$_G$ (V)', 1),
       ('i(x1.mps)', 'I$_{MPS}$ (mA)', -1e3), ('iload', 'I$_{LOAD}$ (mA)', 1e3)]
for k, (n, lab, sc) in enumerate(sig):
    ax[k].plot(t * 1e6, d[n] * sc, color=C[k % 8]); ax[k].set_ylabel(lab)
ax[-1].set_xlabel('Time (µs)'); ax[0].set_title('Power-on (V$_{IN}$ 0→3.3 V in 50 µs) and load transients')
fig.savefig(os.path.join(FIG, 'p1_tran_full.png')); plt.close(fig)
# zooms
fig, ax = plt.subplots(2, 4, figsize=(11, 4.6))
wins = [(300e-6, '1→200 mA', True), (350e-6, '200→1 mA', False), (400e-6, '1→300 mA', True), (450e-6, '300→1 mA', False)]
keys = ['1m_to_200m', '200m_to_1m', '1m_to_300m', '300m_to_1m']
for j, ((t0, lab, up), key) in enumerate(zip(wins, keys)):
    span = 8e-6 if up else 40e-6
    msk = (t >= t0 - 1e-6) & (t <= t0 + span)
    ax[0, j].plot((t[msk] - t0) * 1e6, v[msk] * 1e3 - 3000, color=C[0])
    ax[1, j].plot((t[msk] - t0) * 1e6, d['iload'][msk] * 1e3, color=C[1], label='I$_{LOAD}$')
    ax[1, j].plot((t[msk] - t0) * 1e6, -d['i(x1.mps)'][msk] * 1e3, color=C[2], label='I$_{MPS}$')
    mm = S['tran'][key]
    txt = (f'T$_R$ = {mm["t_r_us"]:.2f} µs\nDrop = {mm["drop_mv"]:.1f} mV' if up else
           f'T$_R$ = {mm["t_r_us"]:.1f} µs\nRise = {mm["rise_mv"]:.1f} mV')
    note(ax[0, j], txt, xy=(0.40, 0.95) if up else (0.40, 0.40))
    ax[0, j].set_title(lab); ax[1, j].set_xlabel('t − t$_{step}$ (µs)')
ax[0, 0].set_ylabel('V$_{OUT}$ − 3 V (mV)'); ax[1, 0].set_ylabel('Current (mA)'); ax[1, 0].legend(loc='center right')
fig.savefig(os.path.join(FIG, 'p1_tran_zoom.png')); plt.close(fig)

# fast-edge check
r = run('tranfast'); S['runs']['tranfast'] = os.path.basename(r)
d2 = hsp.read_post2(one(r, 'tr0'))[0]['data']
S['tran_fast_100ns'] = {
    '1m_to_200m': step_metrics(d2['time'], d2['v(vout)'], 300e-6, 350e-6, True),
    '200m_to_1m': step_metrics(d2['time'], d2['v(vout)'], 350e-6, 400e-6, False),
}

# ESR sweep transient
r = run('tranesr'); S['runs']['tranesr'] = os.path.basename(r)
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
S['tran_esr'] = []
for k, (ext, esr) in enumerate(zip(['tr0', 'tr1', 'tr2', 'tr3'], [0.005, 0.1, 1, 5])):
    dd = hsp.read_post2(one(r, ext))[0]['data']
    tt, vv = dd['time'], dd['v(vout)']
    for j, t0 in enumerate([20e-6, 60e-6]):
        msk = (tt >= t0 - 1e-6) & (tt <= t0 + (6e-6 if j == 0 else 30e-6))
        ax[j].plot((tt[msk] - t0) * 1e6, (vv[msk] - 3) * 1e3, color=C[k], label=f'ESR {esr:g} Ω')
    S['tran_esr'].append(dict(esr=esr, up=step_metrics(tt, vv, 20e-6, 60e-6, True), down=step_metrics(tt, vv, 60e-6, 100e-6, False)))
ax[0].set_title('1→200 mA (1 µs edge)'); ax[1].set_title('200→1 mA (1 µs edge)')
for a in ax: a.set_xlabel('t − t$_{step}$ (µs)')
ax[0].set_ylabel('V$_{OUT}$ − 3 V (mV)'); ax[0].legend(fontsize=7)
fig.savefig(os.path.join(FIG, 'p1_tran_esr.png')); plt.close(fig)

# Cout x ESR robustness map (tb_ac_cout.sp): worst PM over 1-300 mA for each (Cout, ESR)
r = run('accout'); S['runs']['accout'] = os.path.basename(r)
cm_ = {}
for b in hsp.read_post2(one(r, 'ac0')):
    pm = lstb(b['data'])[5]
    k = (float(b['sweep']['cout']), float(b['sweep']['resr']))
    cm_[k] = min(cm_.get(k, 999.0), float(pm))
S['cout_map'] = [dict(cout=k[0], esr=k[1], worst_pm_deg=v) for k, v in sorted(cm_.items())]
fig, a = plt.subplots(figsize=(6.4, 3.4))
for j, e in enumerate(sorted({k[1] for k in cm_})):
    cs = sorted(c for c, ee in cm_ if ee == e and c > 1e-9)
    a.semilogx([c * 1e6 for c in cs], [cm_[(c, e)] for c in cs], 'o-', color=C[j], ms=4, label=f'ESR {e:g} Ω' if e > 1e-5 else 'ESR ≈ 0')
a.axhline(45, color='#999999', lw=0.8, ls='--'); a.text(0.0105, 47, '45°', color='#777777', fontsize=8)
a.axvline(4.7, color='#999999', lw=0.8, ls=':'); a.set_ylim(-30, 120)
a.set_xlabel('C$_{OUT}$ (µF)'); a.set_ylabel('Worst PM over 1–300 mA (deg)'); a.legend(fontsize=7, ncol=3, loc='lower right')
a.set_title('Stability vs output capacitor and ESR')
fig.savefig(os.path.join(FIG, 'p1_pm_vs_cout.png')); plt.close(fig)

json.dump(S, open(os.path.join(RES, 'summary_part1.json'), 'w'), indent=1, default=float)
print(json.dumps({k: S[k] for k in ('tran', 'tran_fast_100ns')}, indent=1, default=float))
for g in grid:
    if g['esr'] == 0.1:
        print(g)
print([ (e['esr'], round(e['up']['drop_mv'],1), round(e['up']['dip_beyond_final_mv'],1), round(e['up']['t_r_us'],2), round(e['down']['overshoot_beyond_final_mv'],1), round(e['down']['t_r_us'],1)) for e in S['tran_esr']])
print(S['psr'][:2])
