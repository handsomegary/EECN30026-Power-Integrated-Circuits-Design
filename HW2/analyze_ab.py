"""HW2 (a) constant-gm and (b) bandgap: figures, tables, FOM."""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import hsp  # noqa: E402
import plotstyle as ps  # noqa: E402
from plotstyle import plt  # noqa: E402

ps.setup()
FIG = os.path.join(HERE, 'figures')
os.makedirs(FIG, exist_ok=True)


def latest(name):
    r = sorted(glob.glob(os.path.join(HERE, 'results', f'run_*_{name}')))[-1]
    c = hsp.lis_check(r)
    assert c['concluded'] and not c['errors'], (name, c['errors'][:3])
    return r


R = {}
# ---------------- (a) constant-gm ----------------
run = latest('tb_cgm_dc')
m = hsp.read_meas(glob.glob(run + '/*.ms0')[0])[0]
op = hsp.op_mosfets(hsp.find_lis(run))[0]
R['cgm'] = {'run': os.path.relpath(run, HERE), 'meas': m,
            'op': {k: {f: op[k].get(f) for f in ['region', 'id', 'vgs', 'vds', 'vth', 'gm']} for k in op}}
t = hsp.tables(hsp.find_lis(run), 7)[0]
fig, ax = plt.subplots(figsize=(6.0, 3.2))
ax.plot(t[:, 0], t[:, 1] * 1e6, label='I(N2)', **ps.style(0))
for v in (2.7, 3.3, 3.6):
    i = np.argmin(abs(t[:, 0] - v))
    ax.plot(t[i, 0], t[i, 1] * 1e6, 'o', color=ps.C[0], ms=5)
    ax.annotate(f'{t[i,1]*1e6:.3f} µA', (t[i, 0], t[i, 1] * 1e6), textcoords='offset points', xytext=(-18, 8), fontsize=8)
ax.axvspan(2.7, 3.6, color='#f0f0f0', zorder=0)
ax.set_xlabel('VDD (V)')
ax.set_ylabel('I(N2) (µA)')
ax.set_ylim(0, 1.4)
ax.set_title('Constant-gm bias: current of N2 vs VDD (25 °C)')
ps.save(fig, os.path.join(FIG, 'fig_cgm_vdd.png'))

run = latest('tb_cgm_tran')
mt = hsp.read_meas(glob.glob(run + '/*.mt0')[0])[0]
R['cgm_tran'] = {'run': os.path.relpath(run, HERE), 'meas': mt}
t = hsp.tables(hsp.find_lis(run), 4)[0]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.0, 4.0), sharex=True)
a1.plot(t[:, 0] * 1e6, t[:, 1], **ps.style(0)); a1.set_ylabel('VDD (V)')
a2.plot(t[:, 0] * 1e6, t[:, 2] * 1e6, **ps.style(0)); a2.set_ylabel('I(N2) (µA)')
a2.set_ylim(0, 1.4)
a2.set_xlabel('Time (µs)')
a1.set_title('Constant-gm: I(N2) under VDD steps (edges 1 µs)')
ps.save(fig, os.path.join(FIG, 'fig_cgm_tran.png'))

# ---------------- (b) bandgap ----------------
run = latest('tb_bgr_temp')
tm = hsp.read_meas(glob.glob(run + '/*.ms0')[0])
tt = hsp.read_prints(hsp.find_lis(run))
allv = np.concatenate([d[:, 1] for h, d in tt])
v33 = tt[6][1]
ppm33 = (v33[:, 1].max() - v33[:, 1].min()) / (160 * v33[np.argmin(abs(v33[:, 0] - 25)), 1]) * 1e6
ppm_all = (allv.max() - allv.min()) / (160 * v33[np.argmin(abs(v33[:, 0] - 25)), 1]) * 1e6
R['bgr_temp'] = {'run': os.path.relpath(run, HERE), 'per_vdd': tm, 'ppm_vdd33': ppm33, 'ppm_all_vdd': ppm_all}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.2))
for j, idx in enumerate([0, 3, 6, 9]):
    d = tt[idx][1]
    lab = f"VDD={tm[idx]['vddv']:.1f} V"
    a1.plot(d[:, 0], d[:, 1], label=lab, **ps.style(j))
    a2.plot(d[:, 0], (d[:, 1] - v33[np.argmin(abs(v33[:, 0] - 25)), 1]) * 1e3, label=lab, **ps.style(j))
a1.set_ylim(1.30, 1.40)
a1.set_xlabel('Temperature (°C)'); a1.set_ylabel('VBG (V)')
a1.set_title('VBG vs temperature')
a2.set_xlabel('Temperature (°C)'); a2.set_ylabel('VBG − VBG(25 °C, 3.3 V) (mV)')
a2.set_title(f'Zoom: {ppm33:.2f} ppm/°C @3.3 V, {ppm_all:.2f} ppm/°C all VDD')
a2.legend(loc='lower center')
ps.save(fig, os.path.join(FIG, 'fig_bgr_temp.png'))

run = latest('tb_bgr_line')
lm = hsp.read_meas(glob.glob(run + '/*.ms0')[0])[0]
R['bgr_line'] = {'run': os.path.relpath(run, HERE), 'meas': lm,
                 'op': {k: v.get('region') for k, v in hsp.op_mosfets(hsp.find_lis(run))[0].items()}}
t = hsp.tables(hsp.find_lis(run), 2)[0]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.0))
a1.plot(t[:, 0], t[:, 1], **ps.style(0)); a1.axvspan(2.7, 3.6, color='#f0f0f0', zorder=0)
a1.set_xlabel('VDD (V)'); a1.set_ylabel('VBG (V)'); a1.set_title('VBG vs VDD (25 °C)')
msk = (t[:, 0] >= 2.7)
a2.plot(t[msk, 0], (t[msk, 1] - lm['v33']) * 1e3, **ps.style(0))
a2.set_xlabel('VDD (V)'); a2.set_ylabel('ΔVBG (mV)'); a2.set_title(f"Line regulation {lm['lr_mvv']:.4f} mV/V")
ps.save(fig, os.path.join(FIG, 'fig_bgr_line.png'))

run = latest('tb_bgr_psrr')
pm = hsp.read_meas(glob.glob(run + '/*.ma0')[0])[0]
R['bgr_psrr'] = {'run': os.path.relpath(run, HERE), 'meas': pm}
t = hsp.read_prints(hsp.find_lis(run))[0][1]
fig, ax = plt.subplots(figsize=(6.0, 3.0))
ax.semilogx(t[:, 0], -t[:, 1], **ps.style(0))
for f0, k in [(1e3, 'psrr1k'), (1e6, 'psrr1m')]:
    ax.plot(f0, pm[k], 'o', color=ps.C[0], ms=5)
    ax.annotate(f'{pm[k]:.1f} dB', (f0, pm[k]), textcoords='offset points', xytext=(6, 6), fontsize=8)
ax.set_xlabel('Frequency (Hz)'); ax.set_ylabel('PSRR (dB)')
ax.set_title('Bandgap PSRR (no output capacitor, VDD = 3.3 V)')
ps.save(fig, os.path.join(FIG, 'fig_bgr_psrr.png'))

run = latest('tb_bgr_tran')
mt = hsp.read_meas(glob.glob(run + '/*.mt0')[0])[0]
R['bgr_tran'] = {'run': os.path.relpath(run, HERE), 'meas': mt}
t = hsp.tables(hsp.find_lis(run), 3)[0]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.0, 4.0), sharex=True)
a1.plot(t[:, 0] * 1e6, t[:, 1], **ps.style(0)); a1.set_ylabel('VDD (V)')
a2.plot(t[:, 0] * 1e6, t[:, 2], **ps.style(0)); a2.set_ylabel('VBG (V)')
a2.set_ylim(1.30, 1.40)
a2.set_xlabel('Time (µs)')
a1.set_title('Bandgap: VBG under VDD steps (edges 1 µs)')
ps.save(fig, os.path.join(FIG, 'fig_bgr_tran.png'))

run = latest('tb_bgr_loop')
lpm = [x for p in sorted(glob.glob(run + '/*.ma*')) for x in hsp.read_meas(p)]
vdd_of = {1.0: 3.3, 2.0: 2.7, 3.0: 3.6}
for x in lpm:
    x['vdd'] = vdd_of[x['alter#']]
R['bgr_loop'] = {'run': os.path.relpath(run, HERE), 'meas': lpm,
                 'pm_min': min(x['pm'] for x in lpm), 'pm_max': max(x['pm'] for x in lpm)}
blocks = hsp.read_prints(hsp.find_lis(run))[:3]          # alter 1 (VDD = 3.3 V): -40 / 25 / 120 C
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.0, 4.4), sharex=True)
for j, ((h, d), x) in enumerate(zip(blocks, lpm[:3])):
    p = np.degrees(np.unwrap(np.radians(d[:, 2])))
    p = p - 360 * np.round((p[0] - 180) / 360)
    lab = f"{x['temper']:.0f} °C: {x['dcgain']:.1f} dB, UGF {x['ugf']/1e6:.2f} MHz, PM {x['pm']:.1f}°"
    a1.semilogx(d[:, 0], d[:, 1], label=lab, **ps.style(j))
    a2.semilogx(d[:, 0], p, **ps.style(j))
a1.axhline(0, color=ps.INK2, lw=0.8)
a1.set_ylabel('Loop gain (dB)'); a2.set_ylabel('Phase (deg)'); a2.set_xlabel('Frequency (Hz)')
a1.set_title('Bandgap loop gain (break at OP output → M6 gate), VDD = 3.3 V')
a1.legend(loc='lower left', fontsize=7)
ps.save(fig, os.path.join(FIG, 'fig_bgr_loop.png'))

iq = -lm['iq33'] * 1e6
lr = lm['lr_mvv']
R['fom'] = {'ppm': ppm33, 'ppm_all_vdd': ppm_all, 'iq_uA': iq, 'lr_mV_per_V': lr,
            'FOM': ppm33 * iq * lr, 'FOM_all_vdd_ppm': ppm_all * iq * lr}
with open(os.path.join(HERE, 'results_ab.json'), 'w') as f:
    json.dump(R, f, indent=1, default=float)
print('CGM', {k: R['cgm']['meas'][k] for k in ['in2_27', 'in2_33', 'in2_36', 'idd_33', 'rs_ohm', 'lr_ppm']})
print('CGM op', {k: (v['region'], v['id']) for k, v in R['cgm']['op'].items()})
print('CGM tran', R['cgm_tran']['meas'])
print('BGR', R['fom'])
print('BGR psrr', pm, '\nBGR tran', mt, '\nBGR op regions', R['bgr_line']['op'])
