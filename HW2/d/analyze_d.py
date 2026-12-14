"""HW2 (d) low-IQ (nA) bandgap reference: figures, tables, FOM.  Reads the latest run of each test bench.
The .print tables of the archived runs were removed after analysis; rerun the tb_d_*.sp benches before rerunning this script."""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import hsp  # noqa: E402
import plotstyle as ps  # noqa: E402
from plotstyle import plt  # noqa: E402

ps.setup()
sys.stdout.reconfigure(encoding="utf-8")
FIG = os.path.join(HERE, '..', 'figures')
os.makedirs(FIG, exist_ok=True)


def latest(name):
    r = sorted(glob.glob(os.path.join(HERE, 'results', f'run_*_{name}')))[-1]
    c = hsp.lis_check(r)
    assert c['concluded'] and not c['errors'], (name, c['errors'][:3])
    return r


def meas(run, pat):
    return [x for p in sorted(glob.glob(os.path.join(run, pat))) for x in hsp.read_meas(p)]


def rel(run):
    return os.path.relpath(run, HERE).replace('\\', '/')


R = {}

# ---------------- operating point vs temperature ----------------
run = latest('tb_d_op')
b = hsp.read_prints(hsp.find_lis(run))
op = {}
for k, vdd in enumerate((2.7, 3.6)):
    v4, v2, ii = b[3 * k][1], b[3 * k + 1][1], b[3 * k + 2][1]
    op[vdd] = {'temp': v4[:, 0].tolist(), 'vref': v4[:, 1].tolist(), 'x': v4[:, 2].tolist(), 'y': v4[:, 3].tolist(),
               'p1': v4[:, 4].tolist(), 'p2': v2[:, 1].tolist(), 'gt': v2[:, 2].tolist(),
               'iq': (-ii[:, 1]).tolist(), 'ie': np.abs(ii[:, 2]).tolist(), 'ib': np.abs(ii[:, 3]).tolist(),
               'i_l2': np.abs(ii[:, 4]).tolist()}
R['op'] = {'run': rel(run), 'by_vdd': op}
d = op[2.7]
T = np.array(d['temp'])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.2))
a1.plot(T, np.array(d['p1']) - np.array(d['p2']), label='VPTAT1D − VPTAT2D (across R)', **ps.style(0))
a1.plot(T, np.array(d['vref']) - np.array(d['p1']), label='VEB of PNP', **ps.style(1))
a1.plot(T, np.array(d['x']), label='V(X)', **ps.style(2))
a1.set_xlabel('Temperature (°C)'); a1.set_ylabel('Voltage (V)'); a1.set_title('Internal voltages (VDD = 2.7 V)')
a1.legend(fontsize=7)
a2.semilogy(T, np.array(d['iq']) * 1e9, label='IQ (total)', **ps.style(0))
a2.semilogy(T, np.array(d['ie']) * 1e9, label='PNP IE', **ps.style(1))
a2.semilogy(T, np.array(d['ib']) * 1e9, label='PNP IB = IR', **ps.style(2))
a2.semilogy(T, np.array(d['i_l2']) * 1e9, label='leakage source L2 (VREF → X)', **ps.style(3))
a2.set_xlabel('Temperature (°C)'); a2.set_ylabel('Current (nA)'); a2.set_title('Branch currents (VDD = 2.7 V)')
a2.legend(fontsize=7)
ps.save(fig, os.path.join(FIG, 'fig_d_op.png'))

# ---------------- temperature coefficient ----------------
run = latest('tb_d_temp')
tm = meas(run, '*.ms0')
tt = hsp.read_prints(hsp.find_lis(run))
i33 = [i for i, x in enumerate(tm) if abs(x['vddv'] - 3.3) < 1e-6][0]
v33 = tt[i33][1]
v25 = v33[np.argmin(abs(v33[:, 0] - 25)), 1]
allv = np.concatenate([dd[:, 1] for h, dd in tt])
ppm_all = (allv.max() - allv.min()) / (160 * v25) * 1e6
msk = v33[:, 0] <= 90
ppm_90 = (v33[msk, 1].max() - v33[msk, 1].min()) / (130 * v25) * 1e6
R['temp'] = {'run': rel(run), 'per_vdd': tm, 'ppm_vdd33': tm[i33]['ppm'], 'ppm_max_over_vdd': max(x['ppm'] for x in tm),
             'ppm_all_vdd_envelope': ppm_all, 'ppm_m40_to_90_vdd33': ppm_90, 'vref25_vdd33': v25}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.2))
for j, vv in enumerate((2.7, 3.0, 3.3, 3.6)):
    i = [k for k, x in enumerate(tm) if abs(x['vddv'] - vv) < 1e-6][0]
    dd = tt[i][1]
    a1.plot(dd[:, 0], dd[:, 1], label=f'VDD={vv:.1f} V', **ps.style(j))
    a2.plot(dd[:, 0], (dd[:, 1] - v25) * 1e3, label=f'VDD={vv:.1f} V', **ps.style(j))
a1.set_xlabel('Temperature (°C)'); a1.set_ylabel('VREF (V)'); a1.set_title('VREF vs temperature')
a2.set_xlabel('Temperature (°C)'); a2.set_ylabel('VREF − VREF(25 °C, 3.3 V) (mV)')
a2.set_title(f"{tm[i33]['ppm']:.0f} ppm/°C (−40…120 °C); {ppm_90:.0f} ppm/°C (−40…90 °C)", fontsize=9)
a2.legend(loc='upper center', fontsize=7)
ps.save(fig, os.path.join(FIG, 'fig_d_temp.png'))

# ---------------- line regulation / IQ ----------------
run = latest('tb_d_line')
lm = meas(run, '*.ms*')
tl = hsp.read_prints(hsp.find_lis(run))
R['line'] = {'run': rel(run), 'meas': lm}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.2))
for j, ((h, dd), x) in enumerate(zip(tl, lm)):
    lab = f"{x['temper']:.0f} °C"
    a1.plot(dd[:, 0], dd[:, 1], label=lab, **ps.style(j))
    a2.semilogy(dd[:, 0], np.maximum(-dd[:, 2], 1e-12) * 1e9, label=lab, **ps.style(j))
for a in (a1, a2):
    a.axvspan(2.7, 3.6, color='#f0f0f0', zorder=0); a.set_xlabel('VDD (V)'); a.legend(fontsize=7)
a1.set_ylabel('VREF (V)'); a1.set_title(f"VREF vs VDD; LR(25 °C) = {lm[0]['lr_mvv']:.3f} mV/V", fontsize=9)
a2.set_ylabel('IQ (nA)'); a2.set_title(f"Supply current; IQ(3.3 V, 25 °C) = {-lm[0]['iq33']*1e9:.1f} nA", fontsize=9)
ps.save(fig, os.path.join(FIG, 'fig_d_line.png'))

# ---------------- PSRR ----------------
run = latest('tb_d_psrr')
pm = meas(run, '*.ma0')[0]
R['psrr'] = {'run': rel(run), 'meas': pm}
dd = hsp.read_prints(hsp.find_lis(run))[0][1]
fig, ax = plt.subplots(figsize=(6.0, 3.0))
ax.semilogx(dd[:, 0], -dd[:, 1], **ps.style(0))
for f0, k in [(10, 'psrr10'), (1e3, 'psrr1k'), (1e6, 'psrr1m')]:
    ax.plot(f0, pm[k], 'o', color=ps.C[0], ms=5)
    ax.annotate(f'{pm[k]:.1f} dB', (f0, pm[k]), textcoords='offset points', xytext=(6, 6), fontsize=8)
ax.set_xlabel('Frequency (Hz)'); ax.set_ylabel('PSRR (dB)')
ax.set_title('Low-IQ bandgap PSRR (no output capacitor, VDD = 3.3 V, 25 °C)')
ps.save(fig, os.path.join(FIG, 'fig_d_psrr.png'))

# ---------------- loop gains ----------------
fig, axs = plt.subplots(2, 2, figsize=(8.4, 5.0), sharex=True)
for col, (name, node, title) in enumerate([('tb_d_loop1', 'gt', 'Loop 1 (OP1 + MTOP), break at MTOP gate'),
                                            ('tb_d_loop2', 'p2', 'Loop 2 (OP2 buffer), break at OP2 (−) gate')]):
    run = latest(name)
    lp = meas(run, '*.ma*')
    R[name[5:]] = {'run': rel(run), 'meas': lp, 'pm_min_nominal': min(x['pm'] for x in lp if x['alter#'] == 1)}
    blocks = hsp.read_prints(hsp.find_lis(run))[:3]
    for j, ((h, dd), x) in enumerate(zip(blocks, lp[:3])):
        p = np.degrees(np.unwrap(np.radians(dd[:, 2])))
        p = p - 360 * np.round((p[0] - 180) / 360)
        lab = f"{x['temper']:.0f} °C: {x['dcgain']:.1f} dB, UGF {x['ugf']:.3g} Hz, PM {x['pm']:.0f}°"
        axs[0, col].semilogx(dd[:, 0], dd[:, 1], label=lab, **ps.style(j))
        axs[1, col].semilogx(dd[:, 0], p, **ps.style(j))
    axs[0, col].axhline(0, color=ps.INK2, lw=0.8)
    axs[0, col].set_title(title, fontsize=9); axs[0, col].legend(fontsize=6.5, loc='lower left')
    axs[1, col].set_xlabel('Frequency (Hz)')
axs[0, 0].set_ylabel('Loop gain (dB)'); axs[1, 0].set_ylabel('Phase (deg)')
ps.save(fig, os.path.join(FIG, 'fig_d_loop.png'))

# ---------------- transient: start-up and VDD steps ----------------
run = latest('tb_d_tran')
mt = meas(run, '*.mt0')[0]
b = hsp.read_prints(hsp.find_lis(run))
a, c = b[0][1], b[1][1]
t = a[:, 0] * 1e3
settle = {}
for t0, t1 in [(4, 6), (6, 8), (8, 10), (10, 12)]:
    m = (t > t0 + 0.002) & (t < t1)
    vend = a[m, 2][-1]
    dev = abs(a[m, 2] - vend) > 0.01 * vend
    settle[f'{t0}ms'] = {'v_end': vend, 'peak_dev_mV': float(np.max(abs(a[m, 2] - vend)) * 1e3),
                         't_1pct_ms': float(t[m][dev][-1] - t0) if dev.any() else 0.0}
R['tran'] = {'run': rel(run), 'meas': mt, 'steps': settle}
fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(6.4, 5.4), sharex=True)
a1.plot(t, a[:, 1], **ps.style(0)); a1.set_ylabel('VDD (V)')
a2.plot(t, a[:, 2], label='VREF', **ps.style(0)); a2.set_ylabel('VREF (V)'); a2.set_ylim(0, 3.4)
a3.plot(t, a[:, 2], **ps.style(0)); a3.set_ylim(settle['4ms']['v_end'] - 0.08, settle['4ms']['v_end'] + 0.06); a3.set_ylabel('VREF zoom (V)')
a3.set_xlabel('Time (ms)')
a1.set_title('Low-IQ bandgap: start-up and VDD steps 3.3→2.7→3.3→3.6→3.3 V (25 °C)', fontsize=9)
ps.save(fig, os.path.join(FIG, 'fig_d_tran.png'))

# ---------------- start-up robustness ----------------
# pass: VREF within 1 % of its DC value (tb_d_temp at the same T and VDD) before the 50 ms window ends and stays there
run = latest('tb_d_start')
sm = meas(run, '*.mt*')
case = {1.0: ('20 µs', 3.3), 2.0: ('1 ms', 3.3), 3.0: ('20 µs', 2.7), 4.0: ('1 ms', 2.7), 5.0: ('20 µs', 3.6), 6.0: ('1 ms', 3.6)}


def vdc(temp, vdd):
    i = [k for k, x in enumerate(tm) if abs(x['vddv'] - vdd) < 1e-6][0]
    dd = tt[i][1]
    return float(dd[np.argmin(abs(dd[:, 0] - temp)), 1])


b = hsp.read_prints(hsp.find_lis(run))
blocks = [dd for h, dd in b]
assert len(blocks) == len(sm) == 18, (len(blocks), len(sm))
for x, dd in zip(sm, blocks):
    x['ramp'], x['vdd'] = case[x['alter#']]
    x['vdc'] = vdc(x['temper'], x['vdd'])
    t, v = dd[:, 0], dd[:, 1]
    bad = np.where(abs(v - x['vdc']) > 0.01 * x['vdc'])[0]
    x['t_1pct_ms'] = float(t[bad[-1] + 1] * 1e3) if len(bad) and bad[-1] + 1 < len(t) else (0.0 if not len(bad) else float('inf'))
    x['pass'] = bool(x['t_1pct_ms'] < 50.0)
R['start'] = {'run': rel(run), 'meas': sm, 'all_pass': all(x['pass'] for x in sm),
              't_1pct_max_ms': max(x['t_1pct_ms'] for x in sm)}
fig, axs = plt.subplots(1, 3, figsize=(8.6, 3.0), sharey=True)
for x, dd in zip(sm, blocks):
    ti = (-40, 25, 120).index(round(x['temper']))
    j = int(x['alter#']) - 1
    lab = f"{x['vdd']:.1f} V, {x['ramp']}" if ti == 0 else None
    axs[ti].plot(dd[:, 0] * 1e3, dd[:, 1], label=lab, **ps.style(j))
for ti, T0 in enumerate((-40, 25, 120)):
    tmax = max(x['t_1pct_ms'] for x in sm if round(x['temper']) == T0)
    axs[ti].set_title(f'{T0} °C: 1 % settling ≤ {tmax:.1f} ms', fontsize=9); axs[ti].set_xlabel('Time (ms)')
    axs[ti].set_xlim(0, 10)
axs[0].set_ylabel('VREF (V)'); axs[0].legend(fontsize=6.5)
ps.save(fig, os.path.join(FIG, 'fig_d_start.png'))


# ---------------- closed-loop kick test ----------------
run = latest('tb_d_kick')
km = meas(run, '*.mt0')
b = hsp.read_prints(hsp.find_lis(run))
kick = []
for (h, dd), x in zip(b, km):
    t = dd[:, 0] * 1e3
    for t0, t1, where in ((1, 11, 'PTAT2D (loop 2)'), (11, 21, 'gt (loop 1)')):
        m = (t > t0) & (t < t1)
        e = dd[m, 1] - dd[m, 1][-1]
        sg = np.sign(e[abs(e) > 2e-4])
        kick.append({'temp': x['temper'], 'node': where, 'dev_max_mV': float(abs(e).max() * 1e3),
                     'sign_changes_over_0.2mV': int(np.sum(sg[1:] != sg[:-1]))})
R['kick'] = {'run': rel(run), 'meas': km, 'summary': kick}
fig, ax = plt.subplots(figsize=(6.4, 3.0))
for j, ((h, dd), x) in enumerate(zip(b, km)):
    ax.plot(dd[:, 0] * 1e3, (dd[:, 1] - x['v0']) * 1e3, label=f"{x['temper']:.0f} °C", **ps.style(j))
ax.set_xlabel('Time (ms)'); ax.set_ylabel('VREF − VREF(0) (mV)')
ax.set_title('0.5 nA × 10 µs current pulses into PTAT2D (1 ms) and gt (11 ms)', fontsize=9)
ax.legend(fontsize=7)
ps.save(fig, os.path.join(FIG, 'fig_d_kick.png'))

# ---------------- FOM ----------------
ppm = R['temp']['ppm_max_over_vdd']
iq_ua = -R['line']['meas'][0]['iq33'] * 1e6
lr = abs(R['line']['meas'][0]['lr_mvv'])
R['fom'] = {'ppm': ppm, 'iq_uA': iq_ua, 'lr_mV_per_V': lr, 'FOM_ppm_x_uA_x_mVperV': ppm * iq_ua * lr}

with open(os.path.join(HERE, 'results_d.json'), 'w') as f:
    json.dump(R, f, indent=1, default=float)
print(json.dumps({k: R[k] for k in ('fom',)}, indent=1))
print('temp', {k: R['temp'][k] for k in ('ppm_vdd33', 'ppm_max_over_vdd', 'ppm_all_vdd_envelope', 'ppm_m40_to_90_vdd33', 'vref25_vdd33')})
print('tran steps', settle)
print('loop pm', R['loop1']['pm_min_nominal'], R['loop2']['pm_min_nominal'])
for x in sm:
    print('start %5.0f C %.1f V %-6s vdc=%.4f vend=%.4f vmax=%.2f t1%%=%.2f ms %s' % (x['temper'], x['vdd'], x['ramp'], x['vdc'], x['vend'], x['vmax'], x['t_1pct_ms'], 'PASS' if x['pass'] else 'FAIL'))
