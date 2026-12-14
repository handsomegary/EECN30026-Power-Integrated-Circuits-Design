"""HW1 Part 2 analysis (HP/LP dual-mode LDO): figures to ../figs, values to ../results/summary_part2.json."""
import os, glob, json
import numpy as np
import hsp, loop
from style import plt, C, note
from analyze_common import run, one, RES, FIG

S = {'runs': {}}

# ---------------- loop gain of each module ----------------
fig, ax = plt.subplots(2, 2, figsize=(9.5, 5.4), sharex=True)
S['loop'] = {}
for j, (tag, name, loads) in enumerate([('p2achp', 'HP module alone', [0.0001, 0.001, 0.01, 0.1]),
                                         ('p2aclp', 'LP module alone', [2e-6, 0.0001, 0.001, 0.01])]):
    r = run(tag); S['runs'][tag] = os.path.basename(r)
    S['loop'][name] = []
    k = 0
    for b in hsp.read_post2(one(r, 'ac0')):
        il = float(b['sweep']['il']); d = b['data']; f = d['hertz']
        db = d[[x for x in d if 'db' in x][0]]; phr = d[[x for x in d if 'ph' in x][0]]
        g0, ugf, pm1, pm, nx = loop.lstb_metrics(f, db, phr)
        ph = np.degrees(np.unwrap(np.radians(phr))); ph = ph - 360 * np.round((ph[0] - 180) / 360)
        S['loop'][name].append(dict(il=il, dc_gain_db=g0, ugf_hz=ugf, pm_deg=pm, n_cross=nx))
        if any(abs(il - x) < 1e-12 for x in loads):
            lab = f'{il*1e3:g} mA' if il >= 1e-4 else f'{il*1e6:g} µA'
            ax[0, j].semilogx(f, db, color=C[k], label=f'{lab}: PM {pm:.0f}°, UGF {ugf/1e3:.3g} kHz')
            ax[1, j].semilogx(f, ph, color=C[k]); k += 1
    ax[0, j].axhline(0, color='#9c9c9c', lw=0.8); ax[0, j].set_title(name); ax[0, j].legend(loc='lower left', fontsize=7)
    ax[0, j].set_ylim(-60, 70); ax[1, j].set_ylim(-90, 200); ax[1, j].set_xlabel('Frequency (Hz)'); ax[1, j].set_xlim(0.001, 1e8)
ax[0, 0].set_ylabel('Loop gain (dB)'); ax[1, 0].set_ylabel('Phase (deg)')
fig.savefig(os.path.join(FIG, 'p2_loop.png')); plt.close(fig)

# ---------------- DC load regulation / IQ ----------------
r = run('p2dc'); S['runs']['p2dc'] = os.path.basename(r)
fig, a = plt.subplots(figsize=(6, 3.4))
S['dc'] = {}
for k, (ext, name) in enumerate([('sw0', 'HP'), ('sw1', 'LP')]):
    d = hsp.read_post2(one(r, ext))[0]['data']
    x = list(d.values())[0]
    a.semilogx(x * 1e3, d['v(vout)'], color=C[k], label=f'{name} mode')
    ms = hsp.read_measure(one(r, 'ms' + ext[-1]))[0]
    S['dc'][name] = ms
a.set_xlabel('I$_{LOAD}$ (mA)'); a.set_ylabel('V$_{OUT}$ (V)'); a.set_ylim(1.15, 1.22); a.legend()
a.set_title('DC output vs load, each mode alone (V$_{IN}$ = 3.3 V, V$_{REF}$ = 1.2 V)')
fig.savefig(os.path.join(FIG, 'p2_dc.png')); plt.close(fig)

# ---------------- mode transitions ----------------
r = run('p2tran'); S['runs']['p2tran'] = os.path.basename(r)
cases = [('tr0', 'Replica-assisted (proposed)'), ('tr1', 'No replica, EN overlap'), ('tr2', 'No replica, no overlap')]
D = {}
for ext, name in cases:
    D[name] = hsp.read_post2(one(r, ext))[0]['data']
S['tran'] = {}
for (ext, name), mt in zip(cases, ['mt0', 'mt1', 'mt2']):
    m = hsp.read_measure(one(r, mt))[0]
    d = D[name]; t = d['time']; v = d['v(vout)']
    def win(a, b):
        msk = (t >= a) & (t <= b); return v[msk]
    S['tran'][name] = dict(
        lp_to_hp_min_mv=(win(0.5e-3, 1.5e-3).min() - m['vo_lp1']) * 1e3,
        lp_to_hp_max_mv=(win(0.5e-3, 1.5e-3).max() - m['vo_lp1']) * 1e3,
        hp_to_lp_min_mv=(win(1.5e-3, 4.0e-3).min() - m['vo_hp']) * 1e3,
        hp_to_lp_max_mv=(win(1.5e-3, 4.0e-3).max() - m['vo_hp']) * 1e3,
        vo_lp=m['vo_lp1'], vo_hp=m['vo_hp'])

d = D['Replica-assisted (proposed)']; t = d['time'] * 1e3
fig, ax = plt.subplots(6, 1, figsize=(7.2, 9.6), sharex=True)
ax[0].plot(t, d['v(enh)'], color=C[0], label='HP_EN'); ax[0].plot(t, d['v(enl)'], color=C[1], ls='--', label='LP_EN')
ax[0].set_ylabel('EN (V)'); ax[0].legend(ncol=2, loc='center right')
ax[1].plot(t, d['v(xhp.tr)'], color=C[0], label='Transition$_{HP}$ (SEL$_{HP}$)'); ax[1].plot(t, d['v(xlp.tr)'], color=C[1], ls='--', label='Transition$_{LP}$ (SEL$_{LP}$)')
ax[1].set_ylabel('SEL (V)'); ax[1].legend(ncol=2, loc='center right')
ax[2].plot(t, d['v(vout)'], color=C[0]); ax[2].set_ylabel('V$_{OUT}$ (V)'); ax[2].set_ylim(1.18, 1.23)
ax[3].plot(t, d['v(xhp.e)'], color=C[0], label='V$_G$ HP (M1)'); ax[3].plot(t, d['v(xlp.e)'], color=C[1], ls='--', label='V$_G$ LP (M2)')
ax[3].set_ylabel('Gate (V)'); ax[3].legend(ncol=2, loc='center right')
ax[4].plot(t, d['v(xhp.vrep)'], color=C[0], label='V$_{rep}$ HP'); ax[4].plot(t, d['v(xlp.vrep)'], color=C[1], ls='--', label='V$_{rep}$ LP')
ax[4].set_ylabel('V$_{rep}$ (V)'); ax[4].set_ylim(0, 2.2); ax[4].legend(ncol=2, loc='lower right')
ax[5].plot(t, d['i(xhp.m1)'] * 1e3, color=C[0], label='I(M1) HP'); ax[5].plot(t, d['i(xlp.m1)'] * 1e3, color=C[1], ls='--', label='I(M2) LP')
ax[5].set_ylabel('Pass current (mA)'); ax[5].set_xlabel('Time (ms)'); ax[5].set_ylim(-0.1, 2.6); ax[5].legend(ncol=2, loc='upper left')
ax[0].set_title('Replica-assisted mode transitions, I$_{LOAD}$ = 1 mA, C$_{OUT}$ = 0.1 µF')
fig.savefig(os.path.join(FIG, 'p2_tran_replica.png')); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
for k, (ext, name) in enumerate(cases):
    dd = D[name]; tt = dd['time'] * 1e3
    for j, (a, b) in enumerate([(0.4, 1.4), (1.4, 3.6)]):
        msk = (tt >= a) & (tt <= b)
        ax[j].plot(tt[msk], dd['v(vout)'][msk], color=C[k], label=name, ls=['-', '--', ':'][k])
ax[0].set_title('LP → HP (HP_EN↑ 0.5 ms, LP_EN↓ 1.0 ms)'); ax[1].set_title('HP → LP (LP_EN↑ 1.5 ms, HP_EN↓ 3.0 ms)')
for a in ax: a.set_xlabel('Time (ms)')
ax[0].set_ylabel('V$_{OUT}$ (V)'); ax[0].legend(loc='lower left', fontsize=7)
fig.savefig(os.path.join(FIG, 'p2_tran_compare.png')); plt.close(fig)

json.dump(S, open(os.path.join(RES, 'summary_part2.json'), 'w'), indent=1, default=float)
print(json.dumps(S['tran'], indent=1, default=float))
print(json.dumps(S['dc'], indent=1, default=float))
for k, v in S['loop'].items():
    print(k, [(round(x['il'] * 1e3, 3), round(x['pm_deg'], 1), round(x['dc_gain_db'], 1)) for x in v])
