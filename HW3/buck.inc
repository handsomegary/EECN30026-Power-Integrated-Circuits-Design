* ============================================================
* HW3 Part I : voltage-mode buck converter, Type-III compensation, transistor level (CIC 0.18 um, 3.3 V devices)
* blocks : constant-gm bias + bandgap (HW2 (a)+(b)) -> VBG = 1.354 V, PMOS bias line pg (1.06 uA per 2u/5u)
*          power-on enable (RC delay from VIN) : switches off and soft-start held at 0 V until the bias is up
*          VREF = 0.6 V (rnhr divider of VBG) with RC soft start
*          EA (two-stage op-amp) + Type-III network (C1, C2, C3, R2, R3, Rf1, Rf2)
*          ramp / clock : constant current into CT, discharged from VH = VBG to VL = 0.145 V (SR latch)
*          PWM : comparator (ramp > Vc) ; NOR SR latch, set by the clock pulse, reset by PWM comparator or end of ramp (max duty)
*          dead-time (non-overlap) logic + tapered drivers, power PMOS / NMOS
* Pins: vin lx vout vss   (lx = switching node; L, DCR, C, ESR and the load are outside)
* Compensation naming follows the handout schematic (p.2):
*   between Vc and Vfb : C2 || (R2 + C1) ;   between Vout and Vfb : Rf1 || (R3 + C3) ;   Rf2 from Vfb to ground
* All subckt parameters carry the prefix k_ (HSPICE parhier=global: a top-level .param of the same name would override them).
* ============================================================
.subckt buck vin lx vout vss
+ k_r2l=240.6u k_r3l=5.65u k_rf1l=92.3u k_c1=25.5p k_c2=0.80p k_c3=151p
+ k_nich=8 k_ct=4.3p k_np=400 k_nn=160 k_porl=4000u k_cpor=10p k_css=5p
* ---------- reference & bias ----------
xbg  vin vss vbg pg ng bgr
* ---------- power-on enable : en goes high ~0.7 tau after VIN (tau = Rpor * Cpor ~ 40 us) ----------
xrpo vin por vss rnhr1000 lr='k_porl' wr=1u
xcpo por vss cmim cval='k_cpor'
xe1  por enb vin vss inv wn=1u wp=1u
xe2  enb en  vin vss inv
* ---------- reference with soft start (held at 0 V while en is low) ----------
xra  vbg vref vss rnhr1000 lr=4050u wr=1u
xrb  vref vss vss rnhr1000 lr=3222u wr=1u
xcrf vref vss cmim cval='k_css'
mss  vref enb vss vss N_33 w=2u l=0.35u
* ---------- error amplifier + Type III ----------
xea  vref vfb vc vin vss pg opamp
xrf1 vout vfb  vss rnhr1000 lr='k_rf1l' wr=1u
xrf2 vfb  vss  vss rnhr1000 lr='k_rf1l' wr=1u
xr3  vout n3   vss rnhr1000 lr='k_r3l' wr=1u
xc3  n3   vfb  cmim cval='k_c3'
xr2  vc   n2   vss rnhr1000 lr='k_r2l' wr=1u
xc1  n2   vfb  cmim cval='k_c1'
xc2  vc   vfb  cmim cval='k_c2'
* ---------- ramp / clock generator (handout p.9/10 style: two thresholds + SR latch) ----------
*   CT is charged by k_nich x 1.06 uA ; when the ramp reaches VH = VBG the latch sets rst, MRST discharges CT
*   until the ramp falls below VL = 0.145 V, then the latch clears rst. Ramp VL ... VH = 1.21 V p-p.
xrl1 vbg vl  vss rnhr1000 lr=3400u wr=1u
xrl2 vl  vss vss rnhr1000 lr=400u wr=1u
mich ramp pg vin vin P_33 w=2u l=5u m='k_nich'
xct  ramp vss cmim cval='k_ct'
mrst ramp rst vss vss N_33 w=10u l=0.35u
xcr  ramp vbg rcmp vin vss pg comp
xcl  vl  ramp lcmp vin vss pg comp
xk1  lcmp ckb ck  vin vss nor2
xk2  rcmp ck  ckb vin vss nor2
xd1  ck   d1  vin vss inv
xd2  d1   rst vin vss inv wn=2u wp=4u
* ---------- PWM comparator + SR latch (NOR) ----------
*   S = rst (clock pulse at the end of the ramp), R = pcmp (ramp > Vc) OR rcmp (ramp > VH: maximum duty)
*   q = NOR(R, qb), qb = NOR(S, q) ; q high = high-side on ; gated with en
xpc  ramp vc  pcmp vin vss pg comp
xro  pcmp rcmp rr vin vss or2
xl1  rr  qb  q  vin vss nor2
xl2  rst q   qb vin vss nor2
xqe  q   en  qe vin vss and2
* ---------- dead-time (non-overlap) logic ----------
*   P on (gp low) only when gn has gone low ; N on (gn high) only when gp has gone high
xna  qe  gnbd gpp vin vss nand2
xno  qe  gpbd gnp vin vss nor2
xfn1 gn  gnb  vin vss inv
xfn2 gnb gnb2 vin vss inv
xfn3 gnb2 gnbd vin vss inv
xfp1 gp  gpb  vin vss inv
xfp2 gpb gpb2 vin vss inv
xfp3 gpb2 gpbd vin vss inv
* ---------- tapered drivers (x1, x6, x36, x216) ----------
xpd1 gpp p1 vin vss inv wn=1u wp=2u
xpd2 p1  p2 vin vss inv wn=6u wp=12u
xpd3 p2  p3 vin vss inv wn=36u wp=72u
xpd4 p3  gp vin vss inv wn=27u wp=54u mm=8
xnd1 gnp n1 vin vss inv wn=1u wp=2u
xnd2 n1  n2x vin vss inv wn=6u wp=12u
xnd3 n2x n3x vin vss inv wn=36u wp=72u
xnd4 n3x gn vin vss inv wn=27u wp=54u mm=8
* ---------- power switches ----------
mp lx gp vin vin P_33 w=50u l=0.35u m='k_np'
mn lx gn vss vss N_33 w=50u l=0.35u m='k_nn'
.ends buck
