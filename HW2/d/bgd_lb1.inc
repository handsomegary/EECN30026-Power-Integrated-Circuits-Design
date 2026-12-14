* ============================================================
* HW2(d) : low-IQ bandgap, modified from the handout p.9 structure
*   VREF = V(X) + VEB(IE)      V(X) = N * V1 ,  V1 ~ n*VT*ln(S_L/S_D)  (PTAT, subthreshold 2T cells), N = 10
*   stack devices are 1.8 V low-VT PMOS (P_LV_18, |VT0| = 0.23 V, every terminal pair < 1.8 V):
*   their weak-inversion current at VGS = 0 is about 1e6 x that of P_33 at -40 C, so the stack nodes settle
*   in ~ms at -40 C (with P_33 the stack time constant C*n*VT/I was tens of ms and the start-up failed)
*   stack : zero-VGS leakage PMOS (ML2 from VREF, ML1 from VDD) feed N diode-connected PMOS
*           (gate = drain, bulk = source) in series from X to ground
*   OP1 (NMOS-input 5T OTA) forces V(PTAT1D) = V(X) and drives the output PMOS MTOP
*   OP2 (two-stage: PMOS-input pair + NMOS CS output) buffers V(PTAT2D) = V(Y), Y = one cell below X, and sinks IR
*   R between PTAT1D and PTAT2D carries IR = V1/R (PTAT)
* Modifications w.r.t. the handout drawing (see report):
*   - PNP_V50X50 is a vertical substrate PNP -> collector must be ground:
*       emitter = VREF, base = PTAT1D, collector = 0  ->  IE = (beta+1) * IR   (beta ~ 1.4 in this model)
*   - op-amp bias is derived from the PTAT current IR (mirror of OP2's output device), no separate bias block
*   - zero-current start-up: leakage pull-up on node s pulls gt and pb low until VREF is up (MDS/MDK then pull s low)
*   - all subckt parameters carry the prefix bd_ : HSPICE parhier=global lets a top-level .param override
*     a subckt parameter of the same name (also the internal .param of rnhr1000, e.g. dw)
* Pins : vdd vss vref
* ============================================================
.subckt bgd_lb1 vdd vss vref acin
+ bd_nl=1 bd_lw=1u bd_ll=5u bd_w=0.71u bd_l=20u bd_rl=2500u bd_mt=8 bd_wp=4u bd_cg=45u bd_cgm=4 bd_c2=5u bd_stl=1u bd_kw=2u
* ---------- PTAT stack (10 cells) ----------
ml1  x   vdd  vdd  vdd  P_33 w=0.5u l=5u
ml2  x   vref vref vref P_LV_18 w='bd_lw' l='bd_ll' m='bd_nl'
md1  y   y   x   x   P_LV_18 w='bd_w' l='bd_l'
md2  c2  c2  y   y   P_LV_18 w='bd_w' l='bd_l'
md3  c3  c3  c2  c2  P_LV_18 w='bd_w' l='bd_l'
md4  c4  c4  c3  c3  P_LV_18 w='bd_w' l='bd_l'
md5  c5  c5  c4  c4  P_LV_18 w='bd_w' l='bd_l'
md6  c6  c6  c5  c5  P_LV_18 w='bd_w' l='bd_l'
md7  c7  c7  c6  c6  P_LV_18 w='bd_w' l='bd_l'
md8  c8  c8  c7  c7  P_LV_18 w='bd_w' l='bd_l'
md9  c9  c9  c8  c8  P_LV_18 w='bd_w' l='bd_l'
md10 vss vss c9  c9  P_LV_18 w='bd_w' l='bd_l'
* ---------- output branch : MTOP -> VREF -> PNP (E) ; base = PTAT1D ; collector = ground ----------
mtop vref gm  vdd vdd P_33 w=2u l=4u m='bd_mt'
q1   vss  p1  vref PNP_V50X50 m=1
xr1  p1  r1  vss rnhr1000 lr='bd_rl' wr=1u
xr2  r1  r2  vss rnhr1000 lr='bd_rl' wr=1u
xr3  r2  r3  vss rnhr1000 lr='bd_rl' wr=1u
xr4  r3  r4  vss rnhr1000 lr='bd_rl' wr=1u
xr5  r4  r5  vss rnhr1000 lr='bd_rl' wr=1u
xr6  r5  p2  vss rnhr1000 lr='bd_rl' wr=1u
* loop break at the MTOP gate : OP1 output gt -> gm (L = 1e13 H; gm drives only the MTOP gate)
lbk gt gm 1e13
cbk gm acin 1g
* ---------- bias : replica of the R current IR (M27 mirrors M25 1/8) -> PMOS line pb -> NMOS line nb ----------
*   (a tail mirrored from gt makes a positive loop inside OP1 with gain ~1 in subthreshold -> relaxation)
m27  pb  o2  vss vss N_33 w=1u l=4u
mpb  pb  pb  vdd vdd P_33 w=2u l=4u m=1
mpm  nb  pb  vdd vdd P_33 w=2u l=4u m=2
mnb  nb  nb  vss vss N_33 w=2u l=4u m=1
* ---------- OP1 : + = PTAT1D (diode side), - = X, output = gt ----------
m1t  t1  nb  vss vss N_33 w=2u l=4u m=1
m11  a1  p1  t1  vss N_33 w='bd_wp' l=2u
m12  gt  x   t1  vss N_33 w='bd_wp' l=2u
m13  a1  a1  vdd vdd P_33 w=2u l=4u
m14  gt  a1  vdd vdd P_33 w=2u l=4u
* OP1 dominant-pole capacitor at gt: accumulation-mode PMOS (gate = VDD, n-well + S/D = gt), ~27 pF.
*   Referenced to VDD so that gt follows VDD steps (MTOP VSG constant -> good PSR and VDD-step response);
*   a Miller cap across MTOP (gt -> VREF) was tried and gives large VREF jumps on VDD steps.
mcg  gt  vdd gt  gt  P_33 w='bd_cg' l='bd_cg' m='bd_cgm'
* ---------- OP2 : two-stage buffer, + = Y, output = PTAT2D (NMOS CS sinks IR) ----------
*   1st stage: PMOS-input pair (tail from pb), NMOS mirror load -> o2 can swing near ground
*   diode side M21 gate = PTAT2D, output side M22 gate = Y ; 2nd stage M25 (NMOS CS) + M26 pull-up
m2t  t2  pb  vdd vdd P_33 w=2u l=4u m=2
m21  a2  p2  t2  t2  P_33 w='bd_wp' l=2u
m22  o2  y   t2  t2  P_33 w='bd_wp' l=2u
m23  a2  a2  vss vss N_33 w=2u l=4u
m24  o2  a2  vss vss N_33 w=2u l=4u
m25  p2  o2  vss vss N_33 w=2u l=1u
m26  p2  pb  vdd vdd P_33 w=2u l=4u m=1
* OP2 Miller capacitor o2 -> p2: accumulation-mode PMOS (gate = p2, n-well + S/D = o2)
mc2  o2  p2  o2  o2  P_33 w='bd_c2' l='bd_c2'
* ---------- start-up (draws only leakage in steady state) ----------
*   MLK (3.3 V low-VT PMOS, VGS = 0) pulls s high while VREF is low, so MST / MST2 pull gt and pb low
*   (MTOP on, all tails on). MDS + diode MDK pull s down only when VREF > VT(N_33) + |VT(P_18)|
*   (about 1.3 V at -40 C, 0.9 V at 120 C), so the kick is not released while VREF is still far below
*   its final value; if the core collapses after release, VREF falls and MLK re-kicks within ~1 ms.
*   The detector sees VREF directly; a current-based detector (nb or o2) is fooled by the kick itself.
mlk  s   vdd vdd vdd P_LV_33 w='bd_kw' l=1u
mds  s   vref k3  vss N_33 w=0.5u l=5u
mdk  k3  vss vss k3  P_18 w=1u l=1u
mst  gt  s   vss vss N_33 w=1u l='bd_stl'
mst2 pb  s   vss vss N_33 w=1u l='bd_stl'
.ends bgd_lb1
