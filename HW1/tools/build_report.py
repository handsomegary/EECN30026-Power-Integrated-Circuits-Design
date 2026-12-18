"""Legacy HTML report (superseded by report/hw1_report.tex, built with build_tex.py).
Builds report/_old/report.html from the simulation summaries and figures and, if a Chromium-based browser is
found (environment variable BROWSER_EXE, or msedge / chrome on PATH), prints it to report/_old/report.pdf."""
import json, os, shutil, subprocess, datetime

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, FIG, REP = (os.path.join(HW, x) for x in ('results', 'figs', os.path.join('report', '_old')))
os.makedirs(REP, exist_ok=True)
S1 = json.load(open(os.path.join(RES, 'summary_part1.json'), encoding='utf-8'))
S2 = json.load(open(os.path.join(RES, 'summary_part2.json'), encoding='utf-8'))

SCHOOL, SID, NAME = '&lt;SCHOOL&gt;', '&lt;STUDENT_ID&gt;', '&lt;NAME&gt;'


def g(il, esr=0.1):
    return next(r for r in S1['loop_grid'] if abs(r['il'] - il) < 1e-9 and abs(r['esr'] - esr) < 1e-9)


def f(x, n=1):
    return f'{x:.{n}f}'


def ugf(hz):
    return f'{hz/1e6:.2g} MHz' if hz >= 1e6 else f'{hz/1e3:.3g} kHz'


L1, L200 = g(0.001), g(0.2)
LR = {r['vinp']: r for r in S1['loadreg']}
LN = {round(r['il'], 3): r for r in S1['linereg']}
T = S1['tran']; PO = S1['power_on']
PSR = {(round(r['il'], 3), r['esr']): r for r in S1['psr']}
pm_rng = lambda esr, ils=(0.001, 0.01, 0.1, 0.2, 0.3): (min(g(i, esr)['pm_deg'] for i in ils), max(g(i, esr)['pm_deg'] for i in ils))
P2L = S2['loop']; HPL = {r['il']: r for r in P2L['HP module alone']}; LPL = {r['il']: r for r in P2L['LP module alone']}
D2 = S2['dc']; TR2 = S2['tran']
rep, nrep, nov = TR2['Replica-assisted (proposed)'], TR2['No replica, EN overlap'], TR2['No replica, no overlap']
TF = S1['tran_fast_100ns']; TE = {e['esr']: e for e in S1['tran_esr']}
PMMIN = min(x['pm_deg'] for x in S1['loop_grid'])
IQ1 = 1617.7 - 1000.0   # tb_op.lis: I(VIN) = 1.6177 mA at 1 mA load
COUTM = {(x['cout'], x['esr']): x['worst_pm_deg'] for x in S1['cout_map']}
SLIDE = {round(x['il'], 3): x for x in S1['loop_slide']}

# Miller-capacitor exploration (tb_ac_cm.sp): worst PM over 1-300 mA for each (Cm, ESR)
import sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hsp
from loop import lstb_metrics
CMX = {}; CMU = {}
_r = hsp.latest_run(RES, 'accm'); _js = os.path.join(RES, 'summary_cm.json')
_ac = glob.glob(os.path.join(_r, '*.ac0'))
if _ac:   # waveform still present: compute and store
    for _b in hsp.read_post2(_ac[0]):
        _d = _b['data']; _m = lstb_metrics(_d['hertz'], _d[[x for x in _d if 'db' in x][0]], _d[[x for x in _d if 'ph' in x][0]])
        _k = (round(float(_b['sweep']['cmv']) * 1e12, 3), float(_b['sweep']['resr']))
        CMX[_k] = min(CMX.get(_k, 999.0), float(_m[3]))
        if abs(float(_b['sweep']['il']) - 0.2) < 1e-9:
            CMU[_k] = float(_m[1])
    json.dump(dict(run=os.path.basename(_r), method='.LSTB', worst_pm_deg_over_1m_to_300m=[dict(cm_pf=k[0], esr=k[1], pm=v) for k, v in sorted(CMX.items())],
                   ugf_hz_at_200m=[dict(cm_pf=k[0], esr=k[1], ugf=v) for k, v in sorted(CMU.items())]),
              open(_js, 'w', encoding='utf-8'), indent=1)
else:     # waveform cleaned up: use the stored summary
    _j = json.load(open(_js, encoding='utf-8'))
    CMX = {(x['cm_pf'], x['esr']): x['pm'] for x in _j['worst_pm_deg_over_1m_to_300m']}
    CMU = {(x['cm_pf'], x['esr']): x['ugf'] for x in _j['ugf_hz_at_200m']}
CMS = sorted({k[0] for k in CMX}); ESRS = sorted({k[1] for k in CMX})


def svg(name):
    s = open(os.path.join(FIG, name), encoding='utf-8').read()
    return s


def fig(name, cap, num, width='100%'):
    return (f'<figure><img src="../../figs/{name}" style="width:{width}"><figcaption><b>Fig. {num}.</b> {cap}</figcaption></figure>')


def svgfig(name, cap, num):
    return f'<figure class="schem">{svg(name)}<figcaption><b>Fig. {num}.</b> {cap}</figcaption></figure>'


css = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
body { font-family: 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 10.2pt; line-height: 1.42; color: #191919; }
h1 { font-size: 20pt; margin: 0 0 4pt 0; }
h2 { font-size: 14pt; margin: 18pt 0 6pt 0; border-bottom: 1.5px solid #257de0; padding-bottom: 2pt; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt 0; break-after: avoid; }
p { margin: 4pt 0 6pt 0; text-align: justify; }
table { border-collapse: collapse; margin: 6pt 0 10pt 0; width: 100%; break-inside: avoid; font-size: 9.4pt; }
th, td { border: 1px solid #c8c8c8; padding: 3pt 6pt; text-align: left; vertical-align: top; }
th { background: #eef4fc; }
td.n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.ok { color: #008a17; font-weight: 600; }
.warn { color: #b25e00; font-weight: 600; }
figure { margin: 8pt 0 12pt 0; break-inside: avoid; text-align: center; }
figure img { max-width: 100%; }
figcaption { font-size: 8.8pt; color: #444; margin-top: 3pt; text-align: left; }
.schem svg { width: 100%; height: auto; }
.cover { border: 1px solid #c8c8c8; padding: 10pt 14pt; margin: 8pt 0 14pt 0; }
.cover td { border: none; padding: 1pt 10pt 1pt 0; }
.note { background: #f6f6f6; border-left: 3px solid #f2a600; padding: 5pt 9pt; margin: 6pt 0; font-size: 9.3pt; }
.pb { break-before: page; }
code { font-family: Consolas, monospace; font-size: 9pt; }
ul, ol { margin: 3pt 0 6pt 18pt; padding: 0; }
li { margin: 1.5pt 0; }
"""

n = iter(range(1, 100))
H = []
a = H.append
a(f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>PIC HW1 report</title><style>{css}</style></head><body>')
a('<h1>Power Management IC Design — Homework 1</h1>')
a('<div style="font-size:12pt;color:#444">Low-dropout regulator design (Part I) and HP/LP dual-mode LDO with replica pre-biasing (Part II)</div>')
a(f'<div class="cover"><table><tr><td><b>School</b></td><td>{SCHOOL}</td></tr><tr><td><b>Student ID</b></td><td>{SID}</td></tr>'
  f'<tr><td><b>Name</b></td><td>{NAME}</td></tr><tr><td><b>Process / simulator</b></td><td>CIC 0.18 µm (<code>cic018.l</code>, 3.3 V devices N_33 / P_33, TT corner, 25 °C) / HSPICE S-2021.09</td></tr>'
  f'<tr><td><b>Date</b></td><td>{datetime.date.today().isoformat()}</td></tr></table></div>')

# ---------------------------------------------------------------- Part I
a('<h2>Part I — Conventional LDO (output-dominant pole)</h2>')
a('<h3>1. Architecture</h3>')
a('<p>The regulator is a conventional PMOS-pass LDO whose dominant pole is at the output (C<sub>OUT</sub> = 4.7 µF). '
  'Of the three allowed options (VCCS, buffer, slew-rate enhancement) a <b>buffer</b> is used: a PMOS source follower (MB, biased by MPB at 400 µA) drives the 20 mm-wide pass gate. '
  'The buffer isolates the large pass-gate capacitance (≈ 30 pF) from the high-impedance error-amplifier output, so the gate pole moves from the tens-of-kHz range to several MHz, well above the loop crossover. '
  'The error amplifier is an NMOS-input five-transistor OTA (100 µA tail) whose inverting input senses the divider tap. '
  'V<sub>REF</sub> = 1.2 V and the 1 µA reference current are ideal sources, as the assignment allows; all bias currents are mirrored from the 1 µA reference (×100 for the EA tail, ×100 and then ×4 for the buffer).</p>')
a(svgfig('p1_schematic.svg', 'Part I LDO schematic, drawn from the simulated netlist (<code>ldo_core.inc</code>). The pass device MPS is shown in red.', next(n)))
a('<table><tr><th>Device</th><th>W/L (µm) × m</th><th>Role / operating point (V<sub>IN</sub> = 3.3 V)</th></tr>'
  '<tr><td>MPS</td><td>50/0.35 × 400 (W = 20 mm)</td><td>Pass device; subthreshold at 1 mA, triode (|V<sub>DS</sub>| ≈ 0.3 V) at 200–300 mA</td></tr>'
  '<tr><td>MB</td><td>20/0.35 × 4</td><td>PMOS source-follower buffer driving the pass gate</td></tr>'
  '<tr><td>MPB / MPBD</td><td>32/1 × 4 / × 1</td><td>Buffer current source (400 µA) and its diode reference</td></tr>'
  '<tr><td>MN1, MN2</td><td>20/0.5 × 2</td><td>EA input pair (MN1 = feedback, MN2 = V<sub>REF</sub>)</td></tr>'
  '<tr><td>MP3, MP4</td><td>10/1 × 1</td><td>EA current-mirror load</td></tr>'
  '<tr><td>MN5, MNBB, MNB</td><td>4/2 × 100, × 100, × 1</td><td>EA tail (100 µA), buffer-bias branch (100 µA), 1 µA reference diode</td></tr>'
  '<tr><td>R1, R2</td><td>rnhr1000, L = 301.3 / 200, W = 2</td><td>Feedback divider, ≈ 191 kΩ / 127 kΩ (9.4 µA); R1 trimmed so V<sub>OUT</sub> = 3.000 V at 1 mA</td></tr>'
  '<tr><td>C<sub>M</sub></td><td>2 pF (V<sub>OUT</sub> → EA output)</td><td>Miller capacitor; keeps PM ≥ 50° over the whole 0–5 Ω ESR range (Section 3)</td></tr>'
  '<tr><td>C<sub>OUT</sub>, R<sub>ESR</sub></td><td>4.7 µF, 0.1 Ω nominal</td><td>From the allowed ranges (0–4.7 µF, 0–5 Ω); ESR swept 0 (1 µΩ)–5 Ω; C<sub>OUT</sub> swept 1 pF–4.7 µF</td></tr></table>')
a(f'<p>The ideal divider ratio gives V<sub>OUT</sub> = V<sub>REF</sub>(1 + R1/R2); the drawn ratio 301.3/200 corresponds to 3.008 V, and the remaining 7 mV is the systematic offset of the EA, which is why R1 was trimmed in simulation instead of using exactly 300/200. '
  f'The quiescent current is {f(IQ1,0)} µA (EA 100 µA + buffer 400 µA + buffer-bias branch 100 µA + divider 9.4 µA + reference 1 µA, plus mirror errors), measured as I(V<sub>IN</sub>) − I<sub>LOAD</sub> at 1 mA.</p>')

a('<h3>2. Performance summary</h3>')
a('<table><tr><th>Parameter</th><th>Specification</th><th>Simulated (TT, 25 °C)</th><th></th></tr>'
  f'<tr><td>Output voltage</td><td>3 V</td><td class="n">{f(LR[3.3]["vo_1m"],4)} V @1 mA, {f(LR[3.3]["vo_200m"],4)} V @200 mA</td><td class="ok">✓</td></tr>'
  f'<tr><td>Input voltage</td><td>2.7–4.3 V</td><td>Regulates for V<sub>IN</sub> ≥ {f(LN[0.2]["vin_do"],2)} V @200 mA (≥ {f(LN[0.3]["vin_do"],2)} V @300 mA); below that V<sub>OUT</sub> tracks V<sub>IN</sub> − V<sub>DO</sub> (see note 1)</td><td class="warn">note</td></tr>'
  f'<tr><td>Dropout voltage @200 mA</td><td>≤ 200 mV</td><td class="n">{f(LN[0.2]["vdropout"],1)} mV ({f(LN[0.3]["vdropout"],1)} mV @300 mA)</td><td class="ok">✓</td></tr>'
  f'<tr><td>Maximum load current</td><td>300 mA</td><td class="n">300 mA (V<sub>OUT</sub> = {f(LR[3.3]["vo_300m"],4)} V)</td><td class="ok">✓</td></tr>'
  f'<tr><td>Line regulation (3.3→4.3 V)</td><td>≤ 20 mV/V</td><td class="n">{f(LN[0.001]["lnr_33_43"],2)} / {f(LN[0.2]["lnr_33_43"],2)} / {f(LN[0.3]["lnr_33_43"],2)} mV/V @1 / 200 / 300 mA</td><td class="ok">✓</td></tr>'
  f'<tr><td>Load regulation</td><td>≤ 150 mV/A</td><td class="n">{f(LR[3.3]["ldr_200"],1)} mV/A (1→200 mA), {f(LR[3.3]["ldr_300"],1)} mV/A (1→300 mA); worst {f(LR[3.2]["ldr_200"],1)} mV/A at V<sub>IN</sub> = 3.2 V</td><td class="ok">✓</td></tr>'
  f'<tr><td>Output capacitor / ESR / Miller cap</td><td>0–4.7 µF / 0–5 Ω / 0–10 pF</td><td>4.7 µF / stable for ESR 0–5 Ω (PM ≥ {f(PMMIN,0)}° at every load 1–300 mA) / 2 pF (smaller C<sub>OUT</sub>: Section 3)</td><td class="ok">✓</td></tr>'
  f'<tr><td>Load step 1→300→1 mA (1 µs edges)</td><td>stable</td><td class="n">drop {f(T["1m_to_300m"]["drop_mv"])} mV, T<sub>R</sub> {f(T["1m_to_300m"]["t_r_us"],2)} µs / rise {f(T["300m_to_1m"]["rise_mv"])} mV, T<sub>R</sub> {f(T["300m_to_1m"]["t_r_us"])} µs</td><td class="ok">✓</td></tr>'
  f'<tr><td>Quiescent current</td><td>—</td><td class="n">{f(IQ1,0)} µA</td><td></td></tr></table>')

a('<p><b>Required table</b> (V<sub>IN</sub> = 3.3 V, C<sub>OUT</sub> = 4.7 µF, ESR = 0.1 Ω, C<sub>M</sub> = 2 pF):</p>')
a('<table><tr><th></th><th>I<sub>LOAD</sub> = 1 mA</th><th>I<sub>LOAD</sub> = 200 mA</th></tr>'
  f'<tr><td>Loop DC gain</td><td class="n">{f(L1["dc_gain_db"])} dB</td><td class="n">{f(L200["dc_gain_db"])} dB</td></tr>'
  f'<tr><td>Phase margin</td><td class="n">{f(L1["pm_deg"])}°</td><td class="n">{f(L200["pm_deg"])}°</td></tr>'
  f'<tr><td>Unity-gain frequency</td><td class="n">{ugf(L1["ugf_hz"])}</td><td class="n">{ugf(L200["ugf_hz"])}</td></tr></table>')
a('<table><tr><th>Load step (1 µs edges)</th><th>T<sub>R</sub> (settle to ±1 mV)</th><th>V<sub>OUT</sub> drop / overshoot</th></tr>'
  f'<tr><td>1 mA → 200 mA</td><td class="n">{f(T["1m_to_200m"]["t_r_us"],2)} µs</td><td class="n">drop {f(T["1m_to_200m"]["drop_mv"])} mV (no undershoot below the new level)</td></tr>'
  f'<tr><td>200 mA → 1 mA</td><td class="n">{f(T["200m_to_1m"]["t_r_us"],1)} µs</td><td class="n">rise {f(T["200m_to_1m"]["rise_mv"])} mV (overshoot above the new level {f(T["200m_to_1m"]["overshoot_beyond_final_mv"],2)} mV)</td></tr></table>')
a(f'<div class="note"><b>Definitions.</b> Loop gain is measured with HSPICE <code>.LSTB</code> (a 0 V probe source between the divider tap and the EA input, single-ended Middlebrook/Tian method); the phase starts at 180° and PM is the phase at the 0 dB crossing (the lowest one if there were several; every case here has a single crossing). '
  f'The lecture method (L = 1 GH from the divider tap, C = 1 GF to an AC source, <code>tb_ac_slide.sp</code>) gives the same 1 mA result ({f(SLIDE[0.001]["pm_deg"])}°) and {f(SLIDE[0.2]["pm_deg"])}° at 200 mA; it was replaced because the L/C break gave isolated numerical spikes in the Part II light-load cases. '
  'T<sub>R</sub> is the time from the start of the load edge until V<sub>OUT</sub> stays within ±1 mV of its new steady value. Drop and rise are measured from the steady level before the step. '
  'Dropout is V<sub>IN</sub> − V<sub>OUT</sub> at the V<sub>IN</sub> where V<sub>OUT</sub> has fallen 30 mV below its value at V<sub>IN</sub> = 4.3 V. '
  'The assignment table lists the 200 mA DC-gain and PM units in swapped positions; the values here are given in dB and degrees.</div>')

a('<h3>3. Stability</h3>')
a(f'<p>Fig. 2 shows the loop gain for 1–300 mA. At light load the output pole is very low (the pass-device g<sub>ds</sub> is small) and the loop is a clean one-pole system with UGF = {ugf(L1["ugf_hz"])}. '
  f'At heavy load the output pole moves up and the DC gain falls (the pass device enters triode); the ESR zero (1/2πR<sub>ESR</sub>C<sub>OUT</sub> = 339 kHz for 0.1 Ω) keeps the phase high and the buffer keeps the pass-gate pole above the crossover (UGF = {ugf(L200["ugf_hz"])} at 200 mA), '
  f'so PM stays at {f(min(g(i)["pm_deg"] for i in (0.001,0.01,0.1,0.2,0.3)),0)}–{f(max(g(i)["pm_deg"] for i in (0.001,0.01,0.1,0.2,0.3)),0)}° for every load.</p>')
a(fig('p1_loop_bode.png', 'Loop gain magnitude and phase vs load current (ESR = 0.1 Ω, C<sub>OUT</sub> = 4.7 µF, C<sub>M</sub> = 2 pF).', next(n)))
lo1, hi1 = pm_rng(1.0); lo5, hi5 = pm_rng(5.0); lo01, _ = pm_rng(0.1); lo001, _ = pm_rng(0.001)
a(f'<p><b>ESR dependence and the Miller capacitor.</b> ESR was swept over 0 (1 µΩ), 1 mΩ … 5 Ω for every load (Figs. 3–4). Without C<sub>M</sub> the loop is well damped only at very low ESR ({f(CMX[(0.0, 0.001)],0)}° at 1 mΩ, {f(CMX[(0.0, 0.1)],0)}° at 0.1 Ω) and is unstable at 1–5 Ω ({f(CMX[(0.0, 1.0)],0)}° / {f(CMX[(0.0, 5.0)],0)}°): '
  'the ESR zero (6.8 kHz for 5 Ω) flattens the loop gain, so the crossover moves up to tens of MHz where the buffer and gate poles are. '
  'A Miller capacitor from V<sub>OUT</sub> to the EA output feeds the output back to the high-impedance node and lowers the high-frequency loop gain; the trade-off is a lower PM at very low ESR, where the ESR zero no longer helps. '
  f'The table gives the worst PM over 1–300 mA for each C<sub>M</sub>. <b>C<sub>M</sub> = 2 pF</b> gives the best worst case; it also lowers the 200 mA crossover (ESR 0.1 Ω) from {ugf(CMU[(0.0, 0.1)])} to {ugf(CMU[(2.0, 0.1)])}:</p>')
a('<table><tr><th>C<sub>M</sub></th>' + ''.join(f'<th>ESR = {e:g} Ω</th>' for e in ESRS) + '</tr>'
  + ''.join('<tr><td>' + (f'<b>{c:g} pF</b>' if c == 2 else f'{c:g} pF') + '</td>' + ''.join(f'<td class="n">{f(CMX[(c, e)],0)}°</td>' for e in ESRS) + '</tr>' for c in CMS)
  + '</table>')
lo0, _ = pm_rng(1e-6)
a(f'<p>With C<sub>M</sub> = 2 pF the worst PM is {f(lo0,0)}° at ESR ≈ 0 and {f(lo001,0)}° at 1 mΩ (both at heavy load), {f(lo01,0)}° at 0.1 Ω, {f(lo1,0)}° at 1 Ω and {f(lo5,0)}° at 5 Ω, so the full specified ESR range is covered. '
  'A larger buffer current (800 µA) would raise the 5 Ω case by about 10° but adds 400 µA of I<sub>Q</sub>; changing the divider impedance had no useful effect.</p>')
a(fig('p1_loop_esr.png', 'Loop gain for ESR = 0 … 5 Ω at 1 mA and 200 mA.', next(n)))
a(fig('p1_pm_vs_esr.png', 'Phase margin vs ESR for each load current.', next(n), '78%'))
CW = lambda c: min(v for (cc, e), v in COUTM.items() if abs(cc - c) < 1e-15)
a(f'<p><b>Smaller output capacitors</b> (<code>tb_ac_cout.sp</code>, Fig. 5). The assignment allows C<sub>OUT</sub> = 0–4.7 µF; 4.7 µF was chosen because this is an output-dominant-pole LDO. '
  f'The worst PM over 1–300 mA and ESR 0–5 Ω is {f(CW(4.7e-6),0)}° at 4.7 µF and {f(CW(2.2e-6),0)}° at 2.2 µF (both at ESR ≈ 0). With 1 µF the loop needs ESR ≥ 0.1 Ω ({f(min(COUTM[(1e-6, e)] for e in (0.1, 1.0, 5.0)),0)}°), and 0.47 µF needs ESR ≥ 1 Ω. '
  f'Between 10 nF and 0.1 µF with low ESR the output pole meets the buffer and EA poles and the loop is unstable (PM down to {f(min(COUTM[(1e-8, 1e-6)], COUTM[(1e-7, 1e-6)]),0)}°). '
  f'With no capacitor (1 pF) the EA/Miller node becomes dominant and PM is {f(CW(1e-12),0)}°, stable but under-damped. A capacitor-less design would need a different compensation (EA-dominant pole), which is outside this "P<sub>dom</sub> at V<sub>OUT</sub>" assignment.</p>')
a(fig('p1_pm_vs_cout.png', 'Worst phase margin over 1–300 mA vs C<sub>OUT</sub> for each ESR (C<sub>M</sub> = 2 pF). The dotted line marks the chosen 4.7 µF.', next(n), '78%'))

a('<h3>4. Power-supply rejection</h3>')
a(f'<p>PSR (Fig. 6) is about {f(PSR[(0.001,0.1)]["psr_1000hz_db"],0)} dB at 1 kHz for 1 mA and {f(PSR[(0.2,0.1)]["psr_1000hz_db"],0)} dB at 200 mA, where the loop gain is lower. '
  f'Because the output pole is dominant, the rejection at high frequency is set by the output capacitor and ESR (at 1 MHz: {f(PSR[(0.001,0.1)]["psr_1000000hz_db"],0)} dB at 1 mA, {f(PSR[(0.2,0.1)]["psr_1000000hz_db"],0)} dB at 200 mA; worst point below 100 MHz with ESR = 0.1 Ω: −24 dB at 6 MHz, 200 mA). '
  'With ESR = 5 Ω the resistor isolates C<sub>OUT</sub> above ≈ 7 kHz, and at 200 mA the PSR rises to about 0 dB above 10 MHz (peak +0.4 dB at 18 MHz), so a high-ESR capacitor gives poor high-frequency rejection even though the loop is stable.</p>')
a(fig('p1_psr.png', 'PSR (V<sub>OUT</sub>/V<sub>IN</sub>) for 1 mA and 200 mA with ESR = 5 mΩ, 0.1 Ω and 5 Ω.', next(n), '80%'))

a('<h3>5. Load regulation, line regulation and dropout</h3>')
a(fig('p1_loadreg.png', 'V<sub>OUT</sub> vs load current at V<sub>IN</sub> = 3.2, 3.3 and 4.3 V.', next(n), '80%'))
a(fig('p1_linereg_dropout.png', 'Left: V<sub>OUT</sub> vs V<sub>IN</sub> (dropout region). Right: line regulation in the regulated range.', next(n)))

a('<h3>6. Power-on and load transients</h3>')
a(f'<p>V<sub>IN</sub> ramps 0→3.3 V in 50 µs, then the load steps 1→200→1 mA and 1→300→1 mA with 1 µs edges (Figs. 9–10). '
  f'V<sub>OUT</sub> starts to rise when V<sub>IN</sub> ≈ 1.9 V, reaches 99 % of 3 V at {f(PO["t_reach_99pct_us"],1)} µs and has no overshoot. '
  f'There is no soft-start, so charging C<sub>OUT</sub> causes an inrush peak of {f(PO["inrush_peak_ma"]/1e3,2)} A through the pass device; a soft-start ramp on V<sub>REF</sub> would limit this in a real design. '
  f'The load-step drop ({f(T["1m_to_200m"]["drop_mv"])} mV for 1→200 mA) equals the static load-regulation step: with UGF ≈ {ugf(L200["ugf_hz"])} at heavy load the loop follows the 1 µs edge and V<sub>OUT</sub> never goes below its new steady level. '
  f'The unloading transient is slower ({f(T["200m_to_1m"]["t_r_us"],1)} µs) because the loop bandwidth at 1 mA is only {ugf(L1["ugf_hz"])}. '
  f'With 100 ns edges (faster than specified) the drop grows to {f(TF["1m_to_200m"]["drop_mv"])} mV ({f(TF["1m_to_200m"]["dip_beyond_final_mv"])} mV below the new level) and T<sub>R</sub> = {f(TF["1m_to_200m"]["t_r_us"],2)} / {f(TF["200m_to_1m"]["t_r_us"],1)} µs.</p>')
a(fig('p1_tran_full.png', 'Power-on followed by load transients (base load 3 kΩ = 1 mA at 3 V, plus 199/299 mA current steps).', next(n), '78%'))
a(fig('p1_tran_zoom.png', 'Zoomed load-step responses with T<sub>R</sub> and drop/rise annotated.', next(n)))
te = TE
a(f'<p><b>Transient vs ESR</b> (Fig. 11, V<sub>IN</sub> = 3.3 V, 1→200→1 mA, 1 µs edges). Drop / rise: ESR 5 mΩ {f(te[0.005]["up"]["drop_mv"])} / {f(te[0.005]["down"]["rise_mv"])} mV, 0.1 Ω {f(te[0.1]["up"]["drop_mv"])} / {f(te[0.1]["down"]["rise_mv"])} mV, '
  f'1 Ω {f(te[1]["up"]["drop_mv"])} / {f(te[1]["down"]["rise_mv"])} mV, 5 Ω {f(te[5]["up"]["drop_mv"])} / {f(te[5]["down"]["rise_mv"])} mV. '
  f'At 5 Ω the dip below the new level ({f(te[5]["up"]["dip_beyond_final_mv"])} mV) and the overshoot ({f(te[5]["down"]["overshoot_beyond_final_mv"])} mV) come from the ESR voltage step (ΔI·R<sub>ESR</sub>, filtered by the loop); '
  f'the response settles without sustained ringing because C<sub>M</sub> keeps the PM at {f(lo5,0)}° or more there.</p>')
a(fig('p1_tran_esr.png', 'Load transient for ESR = 5 mΩ, 0.1 Ω, 1 Ω and 5 Ω.', next(n), '88%'))

a('<h3>7. Discussion</h3><ul>'
  f'<li><b>V<sub>IN</sub> range vs V<sub>OUT</sub> = 3 V.</b> The specified minimum input (2.7 V) is below the output voltage, so no LDO can regulate there. The design regulates down to V<sub>IN</sub> ≈ 3.05 V at 200 mA (dropout {f(LN[0.2]["vdropout"],0)} mV); below that the pass device is fully on and V<sub>OUT</sub> follows V<sub>IN</sub>. Line regulation is therefore reported over 3.3–4.3 V (3.3–3.6 V: {f(LN[0.001]["lnr_33_36"],2)} / {f(LN[0.2]["lnr_33_36"],2)} mV/V at 1 / 200 mA).</li>'
  '<li><b>Load-step amplitude.</b> The specification asks for 1→300→1 mA while the performance table asks for 1→200→1 mA; both were simulated.</li>'
  f'<li><b>Pass-device size.</b> W = 20 mm is set by the dropout ({f(LN[0.2]["vdropout"],0)} mV at 200 mA) and by keeping load regulation below 150 mV/A at 300 mA, where the device is in triode.</li>'
  f'<li><b>Trade-offs.</b> The 400 µA buffer current is what keeps the gate pole above the heavy-load crossover; it dominates I<sub>Q</sub>. C<sub>M</sub> = 2 pF trades heavy-load bandwidth (UGF {ugf(CMU[(0.0, 0.1)])} → {ugf(CMU[(2.0, 0.1)])} at 200 mA, ESR 0.1 Ω) for stability over the whole 0–5 Ω ESR range; the load-step response at the specified 1 µs edges is not degraded.</li>'
  '<li><b>Output capacitor.</b> The design is meant for C<sub>OUT</sub> = 2.2–4.7 µF (any ESR up to 5 Ω) or ≥ 1 µF with ESR ≥ 0.1 Ω; it is not stable for 10–100 nF with low ESR.</li>'
  '<li><b>Not covered.</b> Only the TT corner at 25 °C was simulated; V<sub>REF</sub> and the 1 µA reference are ideal (HW2 replaces them with a bandgap and a constant-g<sub>m</sub> bias).</li></ul>')

# ---------------------------------------------------------------- Part II
a('<h2 class="pb">Part II — HP/LP dual-mode LDO with replica pre-biasing</h2>')
a('<h3>1. What the circuit does</h3>')
a('<p>A single LDO cannot be efficient over the whole load range: a high-power (HP) loop that can deliver 100 mA needs a large pass device and µA-level bias, which is wasted at light load. '
  'The dual-mode LDO therefore has two complete regulators on the same output: an <b>HP module</b> (I<sub>BIAS</sub> = 0.5 µA, M1 = 5000/0.34) for heavy loads and an <b>LP module</b> (I<sub>BIAS</sub> = 100 nA, M2 = 204/0.34) for light loads, sharing V<sub>REF</sub> and C<sub>OUT</sub>. '
  'Both use an NMOS source-follower pass device driven by a single-stage EA (Fig. 11).</p>')
a('<p>The difficulty is the hand-over. A disabled module has its pass gate at 0 V; when it is enabled its EA must charge the compensation capacitor and the large gate up to the operating point with only a fraction of a µA, '
  'so for tens to hundreds of µs nobody regulates the output if the old module is switched off immediately, and the output collapses. Three blocks solve this:</p><ol>'
  '<li><b>Power-FET replica (M<sub>rep</sub> + R<sub>1,2</sub>).</b> A scaled copy of the pass device shares the EA output e. Its load R sets a current that mirrors the expected load: HP 1.2 V / 30 kΩ = 40 µA in a 1/25-size replica (≙ 1 mA in M1); LP 1.2 V / 1.2 kΩ = 1 mA in a 1:1 replica. '
  'While the incoming module regulates V<sub>rep</sub> = V<sub>REF</sub>, its gate e settles to the voltage that would make its own pass device deliver the transition current at V<sub>OUT</sub> = 1.2 V, without touching V<sub>OUT</sub>.</li>'
  '<li><b>Feedback MUX.</b> Selects the EA feedback: V<sub>rep</sub> during a transition (pre-biasing), V<sub>OUT</sub> in normal operation. M14 enables the replica load only during the transition, so the replica costs no quiescent current in steady state.</li>'
  '<li><b>Transition logic.</b> Generates the MUX select (TR) from the two enables. Both modules are enabled together for an overlap interval; only the incoming module uses its replica, while the module already in charge keeps regulating V<sub>OUT</sub>. When the old module is disabled, the incoming one switches its feedback to V<sub>OUT</sub>; its gate is already at the right voltage, so the output disturbance is small.</li></ol>')
a(svgfig('p2_schematic.svg', 'One module of the dual-mode LDO as simulated (<code>hplp_module.inc</code>). The EA is the transistor-level circuit of the lecture slide; the replica path is shown in red.', next(n)))
a('<h3>2. Design choices</h3>')
a('<table><tr><th></th><th>HP module</th><th>LP module</th></tr>'
  '<tr><td>I<sub>BIAS</sub> (given)</td><td>0.5 µA</td><td>100 nA</td></tr>'
  '<tr><td>Pass device (given 0.34 µm → 0.35 µm)</td><td>M1 5000/0.35 (50 × 100)</td><td>M2 204/0.35 (51 × 4)</td></tr>'
  '<tr><td>Replica M<sub>rep</sub> / R (given)</td><td>200/0.35, 30 kΩ (40 µA ≙ 1 mA)</td><td>204/0.35, 1.2 kΩ (1 mA ≙ 1 mA)</td></tr>'
  '<tr><td>EA (designed)</td><td colspan="2">M5/M6 4/2, M10/M12 8/2, M18 2/4, M19 and M17 2/4 × 4 (tail and output sink = 4 I<sub>BIAS</sub>)</td></tr>'
  '<tr><td>Compensation (designed)</td><td>C<sub>C</sub> = 200 pF, R<sub>C</sub> = 150 kΩ (zero 5.3 kHz)</td><td>C<sub>C</sub> = 150 pF, R<sub>C</sub> = 1.5 MΩ (zero 0.71 kHz)</td></tr>'
  '<tr><td>Minimum internal load M17 (designed)</td><td>× 4 → 2 µA</td><td>× 20 → 2 µA</td></tr>'
  f'<tr><td>Quiescent current (simulated, 10 µA load)</td><td>{f(-D2["HP"]["iin_10u"]*1e6-10,1)} µA</td><td>{f(-D2["LP"]["iin_10u"]*1e6-10,2)} µA</td></tr>'
  '<tr><td>Shared</td><td colspan="2">V<sub>IN</sub> = 3.3 V, V<sub>REF</sub> = V<sub>OUT</sub> = 1.2 V, C<sub>OUT</sub> = 0.1 µF (ESR 10 mΩ), transition load 1 mA</td></tr></table>')
a('<ul><li><b>Channel length.</b> The given L = 0.34 µm is below L<sub>MIN</sub> = 0.35 µm of the 3.3 V devices in <code>cic018.l</code> (no model bin), so 0.35 µm is used for all given devices.</li>'
  '<li><b>Polarity.</b> The pass device and replica are NMOS followers, so the EA output must be taken from the non-diode side: the feedback input M10 drives e, and the diode-connected load M6 is on the V<sub>REF</sub> side. A rising V<sub>OUT</sub> lowers e and the pass gate, so the loop is negative feedback.</li>'
  '<li><b>Enable circuitry (added).</b> EN gates I<sub>BIAS</sub>; MEPD pulls e to ground and MSUP opens the EA supply when a module is disabled. Without MSUP the disabled EA leaked ≈ 55 µA from V<sub>OUT</sub> through M10.</li>'
  '<li><b>Transition logic (designed).</b> The slides only show the decision block "Transition = 1?". It is implemented with CMOS gates and an SR latch per module: S = EN·EN̅<sub>o</sub> (this module is enabled alone, so it owns V<sub>OUT</sub>), R = EN̅, and TR = EN·EN<sub>o</sub>·Q̅. '
  'During an overlap only the module that was enabled second (Q = 0) uses its replica. A first version without the latch put both modules on their replicas during the overlap, which left V<sub>OUT</sub> unregulated (+37 mV).</li>'
  '<li><b>Compensation.</b> C<sub>C</sub> at the EA output is the dominant pole and the follower output pole (g<sub>m,pass</sub>/C<sub>OUT</sub>) is the second pole; it falls with the load current, so light load is the critical case. '
  'R<sub>C</sub> adds a zero that cancels the output pole at light load. C<sub>C</sub>, R<sub>C</sub> were chosen from a <code>.LSTB</code> sweep (C<sub>C</sub> 100–300 pF × R<sub>C</sub> 0–2 MΩ × load) so that each module keeps PM ≥ 54° over its own load range; a larger R<sub>C</sub> helps light load but costs PM at 10 mA. '
  'M17 (the 4·I<sub>BIAS</sub> sink at V<sub>OUT</sub>) was raised to 20·I<sub>BIAS</sub> in the LP module, a 2 µA minimum load that keeps the LP output pole away from 0 at no load (cost: 1.6 µA of I<sub>Q</sub>).</li></ul>')
a('<table><tr><th>Interval</th><th>HP_EN</th><th>LP_EN</th><th>HP: Q / TR / feedback</th><th>LP: Q / TR / feedback</th></tr>'
  '<tr><td>0–0.5 ms (LP only)</td><td>0</td><td>1</td><td>0 / 0 / off</td><td>1 / 0 / V<sub>OUT</sub></td></tr>'
  '<tr><td>0.5–1 ms (LP→HP overlap)</td><td>1</td><td>1</td><td>0 / 1 / <b>V<sub>rep</sub></b></td><td>1 / 0 / V<sub>OUT</sub></td></tr>'
  '<tr><td>1–1.5 ms (HP only)</td><td>1</td><td>0</td><td>1 / 0 / V<sub>OUT</sub></td><td>0 / 0 / off</td></tr>'
  '<tr><td>1.5–3 ms (HP→LP overlap)</td><td>1</td><td>1</td><td>1 / 0 / V<sub>OUT</sub></td><td>0 / 1 / <b>V<sub>rep</sub></b></td></tr>'
  '<tr><td>3–4 ms (LP only)</td><td>0</td><td>1</td><td>0 / 0 / off</td><td>1 / 0 / V<sub>OUT</sub></td></tr></table>')

a('<h3>3. Simulation results</h3>')
hpr = [HPL[k]['pm_deg'] for k in (0.0001, 0.0005, 0.001, 0.005, 0.01, 0.05, 0.1)]; lpr = [LPL[k]['pm_deg'] for k in (2e-06, 1e-05, 0.0001, 0.0005, 0.001, 0.005, 0.01)]
a(f'<p><b>Stability</b> (Fig. 13, each module alone, <code>.LSTB</code> probe at the EA feedback input, <code>tb_p2_ac_hp.sp</code> / <code>tb_p2_ac_lp.sp</code>). '
  f'HP: DC gain {f(HPL[0.001]["dc_gain_db"])} dB; PM {f(min(hpr),0)}–{f(max(hpr),0)}° from 0.1 to 100 mA ({f(HPL[0.001]["pm_deg"],0)}° at 1 mA), falling to {f(HPL[1e-05]["pm_deg"],0)}° at 10 µA and {f(HPL[0.0]["pm_deg"],0)}° at no load. '
  f'LP: DC gain {f(LPL[0.001]["dc_gain_db"])} dB; PM {f(min(lpr),0)}–{f(max(lpr),0)}° from 2 µA to 10 mA ({f(LPL[0.0]["pm_deg"],0)}° at no external load). '
  'The LP module cannot supply 50 mA (its 204 µm pass device leaves regulation), which is why the HP module exists; the HP module is used from 0.1 mA up, so the 1 mA transition point is inside both ranges. '
  'Before the compensation was retuned (C<sub>C</sub> = 100 pF for both, R<sub>C</sub> = 0 / 300 kΩ) the PM was only 22° (HP, 0.1 mA) and 28° (LP, 10 µA).</p>')
a(fig('p2_loop.png', 'Loop gain of the HP and LP modules vs load current.', next(n)))
a(f'<p><b>DC regulation</b> (Fig. 14). HP: V<sub>OUT</sub> = {f(D2["HP"]["vo_10u"],4)} → {f(D2["HP"]["vo_100m"],4)} V from 10 µA to 100 mA. LP: {f(D2["LP"]["vo_10u"],4)} → {f(D2["LP"]["vo_10m"],4)} V from 10 µA to 10 mA; at 100 mA the LP module falls out of regulation ({f(D2["LP"]["vo_100m"],2)} V).</p>')
a(fig('p2_dc.png', 'V<sub>OUT</sub> vs load current for each module alone.', next(n), '72%'))
a(f'<p><b>Mode transitions</b> (Figs. 15–16, I<sub>LOAD</sub> = 1 mA). HP_EN rises at 0.5 ms and LP_EN falls at 1.0 ms (LP→HP); LP_EN rises at 1.5 ms and HP_EN falls at 3.0 ms (HP→LP). '
  'The HP→LP overlap is longer because the LP EA (100 nA bias) needs ≈ 0.9 ms to pre-bias its gate through the 150 pF C<sub>C</sub>, against ≈ 0.26 ms for HP. '
  f'With the replica, the incoming gate is pre-biased during the overlap, and the hand-over disturbs V<sub>OUT</sub> by only {f(rep["lp_to_hp_min_mv"])} / +{f(rep["lp_to_hp_max_mv"])} mV (LP→HP) and {f(rep["hp_to_lp_min_mv"])} / +{f(rep["hp_to_lp_max_mv"])} mV (HP→LP). '
  f'The +{f(rep["lp_to_hp_max_mv"],0)} mV bump at ≈ 0.8 ms is not a hand-over glitch: the pre-biased HP pass device already delivers ≈ 1 mA while the slow LP loop (100 nA bias) needs ≈ 0.2 ms to back off, so the two pass devices briefly supply more than the load. '
  f'Without the replica the incoming EA starts from e = 0 and must slew C<sub>C</sub> with a 2 µA (HP) or 0.4 µA (LP) tail: V<sub>OUT</sub> dips by {f(-nrep["lp_to_hp_min_mv"],0)} / {f(-nrep["hp_to_lp_min_mv"],0)} mV with the same enable overlap, and by {f(-nov["lp_to_hp_min_mv"],0)} / {f(-nov["hp_to_lp_min_mv"],0)} mV with no overlap.</p>')
a(fig('p2_tran_replica.png', 'Replica-assisted transitions: enables, MUX select (TR), V<sub>OUT</sub>, pass gates, replica outputs and pass-device currents.', next(n), '82%'))
a(fig('p2_tran_compare.png', 'V<sub>OUT</sub> during LP→HP and HP→LP transitions with the replica, without the replica (enables overlapped) and without overlap.', next(n)))
a('<table><tr><th>V<sub>OUT</sub> disturbance (mV)</th><th>LP→HP min / max</th><th>HP→LP min / max</th></tr>'
  + ''.join(f'<tr><td>{k}</td><td class="n">{f(v["lp_to_hp_min_mv"])} / +{f(v["lp_to_hp_max_mv"])}</td><td class="n">{f(v["hp_to_lp_min_mv"])} / +{f(v["hp_to_lp_max_mv"])}</td></tr>' for k, v in TR2.items())
  + '</table>')
a('<h3>4. Discussion</h3><ul>'
  f'<li>The replica reduces the worst hand-over dip from about {f(-nov["hp_to_lp_min_mv"]/1e3,1)} V (no overlap) or {f(-nrep["hp_to_lp_min_mv"],0)} mV (no replica, overlapped enables) to {f(-rep["hp_to_lp_min_mv"],0)} mV at 1 mA, at a cost of only the replica current during the overlap (40 µA HP, 1 mA LP), which flows only while TR = 1.</li>'
  '<li>The replica pre-biases the pass gate for one load current (1 mA here, set by R<sub>1,2</sub>). Far from that current the incoming gate is mis-biased and the residual error has to be corrected by the loop; a programmable R or a load-current-sensing replica would extend this.</li>'
  f'<li>The remaining +{f(rep["lp_to_hp_max_mv"],0)} mV LP→HP bump could be reduced with a shorter overlap or by making the outgoing module back off faster (larger LP bias during the transition).</li>'
  '<li>The behaviour of the transition logic is inferred from the lecture block diagram and is our own implementation. V<sub>REF</sub>, I<sub>BIAS</sub> and the replica resistors are ideal elements; only TT at 25 °C was simulated.</li></ul>')

a('<h2>Appendix — Files and simulation set-up</h2>')
a('<table><tr><th>File</th><th>Content</th></tr>'
  '<tr><td><code>ldo_core.inc</code></td><td>Part I LDO subcircuit (pins: vin vss vref fbin fb vout ib)</td></tr>'
  '<tr><td><code>tb_ac_grid.sp</code></td><td>Loop gain (<code>.LSTB</code>), ESR {0 … 5 Ω} × load {1 … 300 mA}</td></tr>'
  '<tr><td><code>tb_ac_slide.sp</code></td><td>Loop gain with the lecture L/C loop break, ESR 0.1 Ω (cross-check)</td></tr>'
  '<tr><td><code>tb_ac_cm.sp</code></td><td>Miller-capacitor study: C<sub>M</sub> {0, 1, 2, 5, 10 pF} × ESR × load</td></tr>'
  '<tr><td><code>tb_ac_cout.sp</code></td><td>Robustness: C<sub>OUT</sub> {1 pF … 4.7 µF} × ESR {0 … 5 Ω} × load</td></tr>'
  '<tr><td><code>tb_sweep_buf_cm.sp</code></td><td>Design sweep: divider impedance × buffer current × C<sub>M</sub> × C<sub>OUT</sub> × ESR × load</td></tr>'
  '<tr><td><code>tb_psr.sp</code>, <code>tb_loadreg.sp</code>, <code>tb_linereg.sp</code>, <code>tb_op.sp</code></td><td>PSR, load regulation, line regulation and dropout, operating points</td></tr>'
  '<tr><td><code>tb_tran.sp</code>, <code>tb_tran_fast.sp</code>, <code>tb_tran_esr.sp</code></td><td>Power-on and load transients (1 µs and 100 ns edges), transient vs ESR</td></tr>'
  '<tr><td><code>hplp_module.inc</code></td><td>Part II module (EA, replica, MUX, transition logic, enable circuitry)</td></tr>'
  '<tr><td><code>tb_p2_ac_hp.sp</code>, <code>tb_p2_ac_lp.sp</code>, <code>tb_p2_dc.sp</code>, <code>tb_p2_op.sp</code>, <code>tb_p2_tran.sp</code></td><td>Part II loop gain, DC regulation, quiescent current, mode transitions (with / without replica, with / without overlap)</td></tr>'
  '<tr><td><code>tb_p2_sweep_comp_hp.sp</code>, <code>tb_p2_sweep_comp_lp.sp</code></td><td>Part II compensation sweeps (C<sub>C</sub> × R<sub>C</sub> × load)</td></tr></table>')
a('<p>All netlists include the model with <code>.lib \'../models/cic018.l\' TT</code> (the model file itself is not included in the archive). Simulations were run with HSPICE S-2021.09 in batch mode.</p>')
a('</body></html>')

html = os.path.join(REP, 'report.html')
open(html, 'w', encoding='utf-8').write('\n'.join(H))
pdf = os.path.join(REP, 'report.pdf')
edge = os.environ.get('BROWSER_EXE') or shutil.which('msedge') or shutil.which('chrome')
if not edge:
    raise SystemExit(html + ' written; no browser found for the PDF (set BROWSER_EXE)')
subprocess.run([edge, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}',
                'file:///' + html.replace('\\', '/')], check=True, capture_output=True, timeout=180)
print(pdf, os.path.getsize(pdf))
