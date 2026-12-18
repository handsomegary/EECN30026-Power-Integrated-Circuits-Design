"""HW3: averaged small-signal design check of the compensation (voltage-mode buck, CCM).
Naming follows the handout schematic (p.2): between Vc and Vfb  C2 || (R2 + C1); between Vout and Vfb
Rf1 || (R3 + C3); Rf2 from Vfb to ground.  Values are the ones used in buck.inc / part2.inc
(rnhr1000 resistors: about 1.04 kOhm per square).
Type I (Part II): OTA (gm, simulated in p2/ota_char.sp) driving Cc to ground, divider ratio 1/3 -> A(s) = gm/(3 s Cc).
Loop gain T(s) = A(s) * (VIN / Vramp) * H(s), with A(s) = Zf/Zi (ideal EA) and H(s) the LC filter with
DCR + switch resistance, ESR and the load.  Writes figures/p1_loop.png and comp_design.json."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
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


L, DCR, C, ESR, RON = 4.7e-6, 0.15, 47e-6, 30e-3, 0.15   # RON: average switch resistance (estimate)
RSQ = 1039.0                                              # rnhr1000 ohm per square (W = 1 um)
T3 = dict(R2=240.6 * RSQ, C1=25.5e-12, C2=0.80e-12, R3=5.65 * RSQ, C3=151e-12, Rf1=92.3 * RSQ)
T1 = dict(gm=3.86e-6, Cc=200e-12, beta=1 / 3)
VRAMP_CONV = 1.354 - 0.145        # conventional ramp VH - VL
F0 = 1 / (2 * np.pi * np.sqrt(L * C))
FESR = 1 / (2 * np.pi * ESR * C)


def H(f, rl):
    s = 2j * np.pi * f
    zl = 1 / (1 / rl + 1 / (ESR + 1 / (s * C)))
    return zl / (zl + s * L + DCR + RON)


def A3(f, p):
    s = 2j * np.pi * f
    zf = 1 / (s * p['C2'] + 1 / (p['R2'] + 1 / (s * p['C1'])))
    zi = 1 / (1 / p['Rf1'] + 1 / (p['R3'] + 1 / (s * p['C3'])))
    return zf / zi


def A1(f, p):
    return p['gm'] * p['beta'] / (2j * np.pi * f * p['Cc'])


def margins(f, T):
    m = abs(T); ph = np.degrees(np.unwrap(np.angle(T)))
    i = np.where(m < 1)[0][0]
    j = np.where(ph < -180)[0]
    return f[i], 180 + ph[i], (-20 * np.log10(m[j[0]]) if len(j) else np.inf)


f = np.logspace(1, 6.5, 6000)
res = {'f0_kHz': F0 / 1e3, 'fesr_kHz': FESR / 1e3, 'type3': {}, 'type1': {}}
p = T3
res['type3']['values'] = {k: v for k, v in p.items()}
res['type3']['fz1_kHz'] = 1 / (2 * np.pi * p['R2'] * p['C1']) / 1e3
res['type3']['fz2_kHz'] = 1 / (2 * np.pi * p['C3'] * (p['Rf1'] + p['R3'])) / 1e3
res['type3']['fp1_kHz'] = 1 / (2 * np.pi * p['R3'] * p['C3']) / 1e3
res['type3']['fp2_kHz'] = 1 / (2 * np.pi * p['R2'] * p['C1'] * p['C2'] / (p['C1'] + p['C2'])) / 1e3
res['type1']['values'] = dict(T1)
res['type1']['f_int_kHz'] = T1['gm'] * T1['beta'] / (2 * np.pi * T1['Cc']) / 1e3
cases = []
for mod, gain in (('conv', None), ('epp', 3.0)):
    for typ in ('3', '1'):
        for vin in (2.7, 3.3, 4.3):
            for il in (0.1, 0.5):
                g = vin / VRAMP_CONV if gain is None else gain
                A = A3(f, T3) if typ == '3' else A1(f, T1)
                fc, pm, gm = margins(f, A * g * H(f, 1.2 / il))
                cases.append(dict(mod=mod, type=typ, vin=vin, iload=il, fc_kHz=fc / 1e3, pm=pm, gm_dB=gm))
res['cases'] = cases
json.dump(res, open(os.path.join(HERE, 'comp_design.json'), 'w'), indent=1)

fig, ax = plt.subplots(2, 1, figsize=(COL, 3.6), sharex=True)
k = 0
for typ, A in (('III', A3(f, T3)), ('I', A1(f, T1))):
    for vin in (2.7, 4.3):
        T = A * (vin / VRAMP_CONV) * H(f, 12)
        lab = 'Type %s, %.1f V' % (typ, vin)
        ax[0].semilogx(f, 20 * np.log10(abs(T)), label=lab, **ps.style(k))
        ax[1].semilogx(f, np.degrees(np.unwrap(np.angle(T))), **ps.style(k))
        k += 1
ax[0].axhline(0, color=ps.INK2, lw=0.8); ax[1].axhline(-180, color=ps.INK2, lw=0.8)
ax[0].set_ylim(-60, 100); ax[0].set_ylabel('$|T|$ (dB)'); ax[0].legend(loc='upper right', ncol=1)
ax[0].set_title('(a) magnitude', loc='left'); ax[1].set_title('(b) phase', loc='left')
ax[1].set_ylabel('phase (deg)'); ax[1].set_xlabel('frequency (Hz)'); ax[1].set_ylim(-300, 0)
save(fig, os.path.join(HERE, 'figures', 'p1_loop.png'))
print('f0 = %.2f kHz, ESR zero = %.1f kHz' % (F0 / 1e3, FESR / 1e3))
print({k: round(v, 2) for k, v in res['type3'].items() if k != 'values'}, 'Type I f_int = %.2f kHz' % res['type1']['f_int_kHz'])
for c in cases:
    print('%s T%s Vin=%.1f I=%.1f  fc=%.1f kHz PM=%.1f GM=%.1f' % (c['mod'], c['type'], c['vin'], c['iload'], c['fc_kHz'], c['pm'], c['gm_dB']))
