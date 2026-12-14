* ============================================================
* HW2(b) : bandgap reference (handout p.4 structure: R1, R2, R3, Q1, Q2 + OP)
*   VBG = VEB1 + (R1/R3) * VT * ln(N),  R1 = R2,  Q2 = N x Q1 (N = 8), PNP_V50X50
*   OP : two-stage, PMOS input pair, NMOS mirror load, NMOS CS 2nd stage, Miller Cc (MOS cap) + Rz
*   Bias from the constant-gm block (cgm.inc) through PMOS mirrors (no ideal sources).
*   Start-up : weak PMOS stack -> node xs ; Mst pulls VBG up while VBG < ~0.6 V.
* Pins : vdd vss vbg pg ng   (pg/ng = constant-gm gate lines, exported for other blocks)
* ============================================================
.subckt bgr_lb vdd vss vbg pg ng acin
+ r1l=2465u r3l=203u rw=2u nq=8 cwl=18u rzl=200u
xcgm vdd vss pg ng cgm
* ---- core ----
xr1 vbg va  vss rnhr1000 lr='r1l' wr='rw'
xr2 vbg vb  vss rnhr1000 lr='r1l' wr='rw'
xr3 vb  vq2 vss rnhr1000 lr='r3l' wr='rw'
q1  vss vss va  PNP_V50X50 m=1
q2  vss vss vq2 PNP_V50X50 m='nq'
* ---- opamp (VA -> non-inverting input = gate of M2, VB -> gate of M1) ----
m5  tl  pg  vdd vdd P_33 w=1u l=5u
m1  d1  vb  tl  tl  P_33 w=4u l=2u
m2  o1  va  tl  tl  P_33 w=4u l=2u
m3  d1  d1  vss vss N_33 w=2u l=4u
m4  o1  d1  vss vss N_33 w=2u l=4u
m6  vbg g6  vss vss N_33 w=4u l=1u
lbk o1 g6 1g
cbk g6 acin 1g
m7  vbg pg  vdd vdd P_33 w=2u l=5u m=2
xrz o1  oz  vss rnhr1000 lr='rzl' wr='rw'
* Miller Cc = accumulation-mode PMOS capacitor (gate at VBG ~1.35 V, n-well + S/D at oz ~0.66 V): 18u x 18u ~ 1.1 pF (simulated, moscap_char.sp)
mcc oz  vbg oz  oz  P_33 w='cwl' l='cwl'
* ---- start-up ----
mss1 vdd vss s1  vdd P_33 w=0.5u l=40u
mss2 s1  vss s2  vdd P_33 w=0.5u l=40u
mss3 s2  vss s3  vdd P_33 w=0.5u l=40u
mss4 s3  vss xs  vdd P_33 w=0.5u l=40u
mdt  xs  vbg vss vss N_33 w=2u l=1u
mst  vdd xs  vbg vss N_33 w=1u l=1u
.ends bgr_lb
