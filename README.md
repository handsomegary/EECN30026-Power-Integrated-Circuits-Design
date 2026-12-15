# EECN30026 Power Integrated Circuits Design

Coursework for a power-management IC design course: transistor-level LDO regulators, a bias generator, bandgap references and a voltage-mode buck converter. All designs were simulated with HSPICE in the CIC 0.18 µm teaching process (3.3 V `N_33` / `P_33` devices, TT corner unless noted).

| Folder | Assignment | Contents |
|---|---|---|
| `HW1/` | Conventional LDO (Part I) and HP/LP dual-mode LDO (Part II) | `netlist/` circuits and testbenches, `tools/` analysis and report scripts, `figs/`, `report/report.pdf` |
| `HW2/` | (a) constant-gm bias, (b) bandgap reference, (c) HW1 LDO biased by (a)+(b), (d) low-IQ bandgap (bonus) | netlists and testbenches per part, `figures/`, `report/hw2_report.pdf` |
| `HW3/` | Voltage-mode buck converter with Type III compensation (Part I); end-point prediction (EPP), Type III vs Type I (Part II, bonus) | `cells.inc`, `buck.inc`, `part2.inc`, testbenches (Part II in `p2/`), analysis scripts, `figures/`, `report/hw3_report.pdf` |
| `tools/` | Shared helpers | HSPICE launcher (`run_hspice.ps1`, `run_many.ps1`), result parsers (`hsp.py`, `check_run.py`), plot style |

## Results summary

**HW1 Part I** (VIN = 3.3 V, Cout = 4.7 µF, C_M = 2 pF): dropout 95.4 mV at 200 mA, line regulation ≤ 4.02 mV/V (3.3→4.3 V, up to 300 mA), load regulation 94.5 mV/A (1→200 mA), phase margin ≥ 52° over ESR 0–5 Ω and 1–300 mA, 1→200 mA load step settles in 1.2 µs with 18.8 mV drop.

**HW1 Part II**: HP mode stable 0.1–100 mA, LP mode stable 2 µA–10 mA; with the replica power device the mode transitions disturb VOUT by less than 12 mV.

**HW2**

| Part | Key results |
|---|---|
| (a) | I(N2) = 1.052–1.066 µA over VDD 2.7–3.6 V |
| (b) | IQ 5.23 µA, PSRR 85.1 / 33.8 dB at 1 kHz / 1 MHz, line regulation 0.023 mV/V, 5.25 ppm/°C (−40…120 °C) |
| (c) | dropout 106 mV at 200 mA, load regulation 85.2 mV/A, worst-case phase margin 51.9° |
| (d) | IQ 26.4 nA, 146 ppm/°C, start-up within 3.7 ms at all 18 temperature/VDD/ramp corners |

**HW3 Part I** (VIN = 2.7 / 3.3 / 4.3 V, VOUT = 1.2 V, L = 4.7 µH, C = 47 µF, TT, 25 °C)

| Spec | Limit | Worst case |
|---|---|---|
| Output ripple | ≤ 5 mV | 4.48 mV (4.3 V) |
| Switching frequency | 0.5–2 MHz | 1.245–1.250 MHz |
| Drop, 100→500 mA step | ≤ 100 mV | 21.6 mV |
| Recovery to ±5 mV | ≤ 50 µs | 16.9 µs |
| Efficiency at 100 mA (controller current included) | ≥ 90 % | 94.3 % |
| Load regulation | ≤ 0.05 mV/A | 0.006 mV/A (3.3 V; near the simulation's resolution, see report) |

**HW3 Part II** (bonus): EPP mainly improves line steps (Type III overshoot 19 → 7 mV, recovery 44 → 22 µs). With Type I it roughly halves the reference-tracking time but overshoots by 108 mV; Type III tracking is limited by its compensation network and is unchanged by EPP.

Full tables, derivations and waveforms are in the report PDFs.

## Running the simulations

1. Install HSPICE and set `HSPICE_HOME` to its install folder (the one that contains `WIN64\hspice.exe`).
2. Obtain the CIC 0.18 µm model file `cic018.l` from the course or the CIC/TSRI teaching kit. It is **not** included in this repository. Copy it to both `models/cic018.l` and `HW1/models/cic018.l`; the testbenches reference it through relative paths.
3. Run a testbench, for example:

   ```powershell
   powershell -File tools/run_hspice.ps1 -Netlist HW2/tb_cgm_dc.sp -Wait
   powershell -File HW1/tools/run_hspice.ps1 -Netlist HW1/netlist/tb_op.sp
   ```

   HSPICE runs hidden in the background. Each run gets its own `results/run_<timestamp>_<name>/` folder: next to the netlist for `tools/run_hspice.ps1`, under `HW1/results/` for the HW1 launcher. Check the `.lis` file for errors before using the measurements.
4. The Python analysis scripts (`analyze_*.py`, `HW1/tools/*.py`) read those result folders and regenerate the figures and JSON summaries. They need Python 3 with `numpy` and `matplotlib`.

Simulator output (`.lis`, `.tr0`, `.ac0`, …) is not tracked; rerun the testbenches to regenerate it.
