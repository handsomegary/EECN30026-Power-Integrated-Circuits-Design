"""HW2 (c): HW1 LDO biased by HW2 (a)+(b). Comparison table HW1 (ideal VREF/IB) vs HW2(c), and figures.
HW1 values are read from the HW1 deliverable summary (../../HW1/results/summary_part1.json; read only).
The previous version of this script (built on the superseded ldo_conv draft) is in old_ldo_conv_draft/."""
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
# print-size figures for the two-column report: one column 3.5 in, full width 7.16 in, all text 8 pt
COL, FULL = 3.5, 7.16
plt.rcParams.update({'font.size': 8, 'axes.titlesize': 8, 'axes.labelsize': 8, 'xtick.labelsize': 8,
                     'ytick.labelsize': 8, 'legend.fontsize': 8, 'lines.linewidth': 1.1, 'savefig.dpi': 300,
                     'legend.handlelength': 1.8, 'legend.borderaxespad': 0.3, 'legend.columnspacing': 1.0})


def save(fig, path):
    fig.tight_layout(pad=0.2)
    fig.savefig(path, bbox_inches='tight', pad_inches=0.02)
    plt.close(fig)


sys.stdout.reconfigure(encoding='utf-8')
FIG = os.path.join(HERE, '..', 'figures')
HW1 = json.load(open(os.path.join(HERE, '..', '..', 'HW1', 'results', 'summary_part1.json')))
HW1_IQ_UA = 618.0   # HW1 LDO quiescent current (618 uA, from the HW1 results; summary_part1.json has iq_ua = null)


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
run = latest('tb_op'); R['op'] = {'run': rel(run), 'meas': meas(run, '*.ms*')}
run = latest('tb_line'); R['line'] = {'run': rel(run), 'meas': meas(run, '*.ms0')}
tl = hsp.read_prints(hsp.find_lis(run))
run = latest('tb_load'); R['load'] = {'run': rel(run), 'meas': meas(run, '*.ms0')}
tld = hsp.read_prints(hsp.find_lis(run))
run = latest('tb_psr'); R['psr'] = {'run': rel(run), 'meas': meas(run, '*.ma0')}
tp = hsp.read_prints(hsp.find_lis(run))
run = latest('tb_ac'); R['ac'] = {'run': rel(run), 'meas': meas(run, '*.ma0')}
ta = hsp.read_prints(hsp.find_lis(run))

# ---- transient: same definitions as HW1 (T_R = time from the step start until VOUT stays within +-1 mV of its final value)
run = latest('tb_tran')
tt = hsp.read_prints(hsp.find_lis(run))[0][1]
t, v = tt[:, 0], tt[:, 1]


def step(t0, pre, fin, up):
    vp = v[(t > pre[0]) & (t < pre[1])].mean()
    vf = v[(t > fin[0]) & (t < fin[1])].mean()
    m = (t >= t0) & (t <= fin[1])
    out = np.abs(v[m] - vf) > 1e-3
    tr = (t[m][out][-1] - t0) * 1e6 if out.any() else 0.0
    w = (t >= t0) & (t <= t0 + 30e-6)
    d = {'t_r_us': tr, 'v_pre': vp, 'v_final': vf}
    if up:
        d['drop_mv'] = (vp - v[w].min()) * 1e3
    else:
        d['rise_mv'] = (v[w].max() - vp) * 1e3
    return d


tran = {'1m_to_200m': step(300e-6, (280e-6, 300e-6), (330e-6, 350e-6), True),
        '200m_to_1m': step(350e-6, (330e-6, 350e-6), (380e-6, 400e-6), False),
        '1m_to_300m': step(400e-6, (380e-6, 400e-6), (430e-6, 450e-6), True),
        '300m_to_1m': step(450e-6, (430e-6, 450e-6), (480e-6, 500e-6), False)}
R['tran'] = {'run': rel(run), 'meas': meas(run, '*.mt0'), 'steps': tran,
             'power_on': {'vout_peak_V': float(v[t < 280e-6].max()),
                          't_99pct_us': float(t[np.argmax(v > 0.99 * tran['1m_to_200m']['v_pre'])] * 1e6)}}

# ---- comparison table
op1 = R['op']['meas'][0]
ac = {(x['il'], x['resr'], x['vinp']): x for x in R['ac']['meas']}
g1 = {(x['il'], x['esr']): x for x in HW1['loop_grid']}
ln = {x['il']: x for x in R['line']['meas']}
ln1 = {x['il']: x for x in HW1['linereg']}
ld = {x['vinp']: x for x in R['load']['meas']}
ld1 = {x['vinp']: x for x in HW1['loadreg']}
ps1 = {(x['il'], x['esr']): x for x in HW1['psr']}
psr = {x['il']: x for x in R['psr']['meas']}
T1 = HW1['tran']
rows = [
    ('VREF / IBIAS', '1.200 V ideal / 1 µA ideal', f"VBG {op1['vbg']:.3f} V / {-op1['ib']*1e6:.3f} µA (mirror)"),
    ('VOUT @1 mA / 200 mA (Vin 3.3 V)', f"{ln1[0.001]['vo_33']:.4f} / {ln1[0.2]['vo_33']:.4f} V", f"{ln[0.001]['vo_33']:.4f} / {ln[0.2]['vo_33']:.4f} V"),
    ('IQ (HW2(c) incl. bias + bandgap)', f'{HW1_IQ_UA:.0f} µA', f"{op1['iq']*1e6:.1f} µA"),
    ('Dropout @200 mA (VOUT −30 mV)', f"{ln1[0.2]['vdropout']:.1f} mV", f"{ln[0.2]['vdropout']:.1f} mV"),
    ('Line reg. 3.3→3.6 V, 1 / 200 mA', f"{ln1[0.001]['lnr_33_36']:.2f} / {ln1[0.2]['lnr_33_36']:.2f} mV/V", f"{ln[0.001]['lnr_33_36']:.2f} / {ln[0.2]['lnr_33_36']:.2f} mV/V"),
    ('Line reg. 3.3→4.3 V, 1 / 200 mA', f"{ln1[0.001]['lnr_33_43']:.2f} / {ln1[0.2]['lnr_33_43']:.2f} mV/V", f"{ln[0.001]['lnr_33_43']:.2f} / {ln[0.2]['lnr_33_43']:.2f} mV/V"),
    ('Load reg. 1→200 mA (Vin 3.3 V)', f"{ld1[3.3]['ldr_200']:.1f} mV/A", f"{ld[3.3]['ldr_200']:.1f} mV/A"),
    ('DC gain / PM @1 mA (ESR 0.1 Ω)', f"{g1[(0.001, 0.1)]['dc_gain_db']:.1f} dB / {g1[(0.001, 0.1)]['pm_deg']:.1f}°",
     f"{ac[(0.001, 0.1, 3.3)]['dcgain']:.1f} dB / {ac[(0.001, 0.1, 3.3)]['pm']:.1f}°"),
    ('UGF @1 mA', f"{g1[(0.001, 0.1)]['ugf_hz']/1e3:.1f} kHz", f"{ac[(0.001, 0.1, 3.3)]['ugf']/1e3:.1f} kHz"),
    ('DC gain / PM @200 mA (ESR 0.1 Ω)', f"{g1[(0.2, 0.1)]['dc_gain_db']:.1f} dB / {g1[(0.2, 0.1)]['pm_deg']:.1f}°",
     f"{ac[(0.2, 0.1, 3.3)]['dcgain']:.1f} dB / {ac[(0.2, 0.1, 3.3)]['pm']:.1f}°"),
    ('UGF @200 mA', f"{g1[(0.2, 0.1)]['ugf_hz']/1e6:.2f} MHz", f"{ac[(0.2, 0.1, 3.3)]['ugf']/1e6:.2f} MHz"),
    ('1→200 mA: T_R / drop', f"{T1['1m_to_200m']['t_r_us']:.2f} µs / {T1['1m_to_200m']['drop_mv']:.1f} mV",
     f"{tran['1m_to_200m']['t_r_us']:.2f} µs / {tran['1m_to_200m']['drop_mv']:.1f} mV"),
    ('200→1 mA: T_R / rise', f"{T1['200m_to_1m']['t_r_us']:.2f} µs / {T1['200m_to_1m']['rise_mv']:.1f} mV",
     f"{tran['200m_to_1m']['t_r_us']:.2f} µs / {tran['200m_to_1m']['rise_mv']:.1f} mV"),
    ('PSR @1 kHz, 1 / 200 mA', f"{ps1[(0.001, 0.1)]['psr_1000hz_db']:.1f} / {ps1[(0.2, 0.1)]['psr_1000hz_db']:.1f} dB",
     f"{psr[0.001]['psr1k']:.1f} / {psr[0.2]['psr1k']:.1f} dB"),
]
R['table'] = [{'item': a, 'hw1': b, 'hw2c': c} for a, b, c in rows]
R['pm_min_grid'] = min(x['pm'] for x in R['ac']['meas'])


def tex(s):
    for a, b in [('T_R', r'$T_R$'), ('µ', r'$\mu$'), ('°', r'$^\circ$'), ('Ω', r'$\Omega$'), ('→', r'$\to$'), ('−', r'$-$')]:
        s = s.replace(a, b)
    return s


with open(os.path.join(HERE, 'results_c.json'), 'w', encoding='utf-8') as f:
    json.dump(R, f, indent=1, ensure_ascii=False, default=float)
with open(os.path.join(HERE, 'table_c.tex'), 'w', encoding='utf-8') as f:
    for a, b, c in rows:
        f.write(f'{tex(a)} & {tex(b)} & {tex(c)}\\\\\n')
for a, b, c in rows:
    print(f'{a:36s} | {b:28s} | {c}')
print('loop grid PM min', R['pm_min_grid'])
print('power-on', R['tran']['power_on'], {k: {kk: round(vv, 3) for kk, vv in tran[k].items()} for k in tran})

# ---- figures
fig, axs = plt.subplots(2, 1, figsize=(COL, 3.1), sharex=True)
for j, key in enumerate([(0.001, 0.1, 3.3), (0.2, 0.1, 3.3), (0.2, 0.005, 3.3), (0.2, 5, 3.3)]):
    i = [n for n, x in enumerate(R['ac']['meas']) if (x['il'], x['resr'], x['vinp']) == key][0]
    d = ta[i][1]
    p = np.degrees(np.unwrap(np.radians(d[:, 2]))); p = p - 360 * np.round((p[0] - 180) / 360)
    x = R['ac']['meas'][i]
    lab = f"{key[0]*1e3:g} mA, {key[1]*1e3:g} mΩ: PM {x['pm']:.0f}°" if key[1] < 1 else f"{key[0]*1e3:g} mA, {key[1]:g} Ω: PM {x['pm']:.0f}°"
    axs[0].semilogx(d[:, 0], d[:, 1], label=lab, **ps.style(j)); axs[1].semilogx(d[:, 0], p, **ps.style(j))
axs[0].axhline(0, color=ps.INK2, lw=0.8); axs[0].set_ylabel('Loop gain (dB)'); axs[1].set_ylabel('Phase (deg)')
axs[1].set_xlabel('Frequency (Hz)'); axs[1].set_ylim(-330, 200); axs[1].legend(*axs[0].get_legend_handles_labels(), loc='lower left', title='load, ESR', title_fontsize=8)
save(fig, os.path.join(FIG, 'fig_c_loop.png'))

fig, (a1, a2) = plt.subplots(2, 1, figsize=(COL, 3.0))
for j, (h, d) in enumerate(tl):
    a1.plot(d[:, 0], d[:, 1], label=f"{[1, 200][j]} mA", **ps.style(j))
a1.axvspan(2.7, 3.6, color='#f0f0f0', zorder=0); a1.set_xlabel('Vin (V)'); a1.set_ylabel('VOUT (V)'); a1.legend()
a1.set_title('(a) VOUT versus Vin', loc='left')
for j, (h, d) in enumerate(tld):
    a2.plot(d[:, 0] * 1e3, d[:, 1], label=f"Vin {[3.3, 3.6][j]} V", **ps.style(j))
a2.set_xlabel('IL (mA)'); a2.set_ylabel('VOUT (V)'); a2.legend(); a2.set_title('(b) VOUT versus load', loc='left')
save(fig, os.path.join(FIG, 'fig_c_dc.png'))

fig, ax = plt.subplots(figsize=(COL, 2.2))
for j, (h, d) in enumerate(tp):
    ax.semilogx(d[:, 0], d[:, 1], label=f"{[1, 200][j]} mA", **ps.style(j))
ax.set_xlabel('Frequency (Hz)'); ax.set_ylabel('VOUT/Vin (dB)'); ax.legend()
save(fig, os.path.join(FIG, 'fig_c_psr.png'))

fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(COL, 3.4), sharex=True)
a1.plot(t * 1e6, tt[:, 2], label='Vin', **ps.style(0)); a1.plot(t * 1e6, tt[:, 1], label='VOUT', **ps.style(1))
a1.plot(t * 1e6, tt[:, 3], label='VBG', **ps.style(2)); a1.legend(ncol=3, loc='lower right'); a1.set_ylabel('V'); a1.set_title('(a) power-on', loc='left')
a2.plot(t * 1e6, tt[:, 1], **ps.style(1)); a2.set_ylim(2.95, 3.02); a2.set_ylabel('VOUT (V)'); a2.set_title('(b) VOUT zoom', loc='left')
a3.plot(t * 1e6, (tt[:, 4] + tt[:, 1] / 3e3) * 1e3, **ps.style(3)); a3.set_ylabel('Load (mA)'); a3.set_xlabel('Time (µs)'); a3.set_title('(c) load current', loc='left')
save(fig, os.path.join(FIG, 'fig_c_tran.png'))
