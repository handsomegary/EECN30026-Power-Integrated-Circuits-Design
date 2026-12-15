* ============================================================
* HW3 Part II : end-point prediction (EPP) voltage-mode buck vs. conventional, Type III and Type I compensation
* Same devices and building blocks as Part I (cells.inc, HW2 bias/bandgap). Four complete converters:
*   bk2_c3 : conventional ramp (VL..VH fixed),      Type III
*   bk2_c1 : conventional ramp,                      Type I (OTA, Cc to ground)
*   bk2_e3 : EPP (VH = VIN/3 + VL, Va = Va1 + VREF), Type III
*   bk2_e1 : EPP,                                    Type I (OTA, Cc to ground)
* Type III uses the op-amp EA with the Part I network ; Type I uses an OTA with Cc to ground (handout Part II figure)
* Feedback divider : VOUT = 3 VREF (Rf1 = 2 Rf2), VREF = 0.4 V (dvs = 0) or 0.533 V (dvs = 1) -> 1.2 V / 1.6 V
* EPP (end-point prediction, voltage-mode buck): D = (Va - VL)/(VH - VL) = (VREF + Va1 - VL)/(VIN/3) ;
*   with Va1 = VL (minus a constant set by the ramp-reset time) the duty is VOUT/VIN, so the EA output does not need to move when VREF or VIN change.
* Parameter prefixes are unique per block (HSPICE parhier=global).
* ============================================================

* ---------- bias, bandgap, power-on enable, VREF with DVS select and soft start ----------
.subckt p2ref vin vss vbg pg vref en enb dvs
xbg  vin vss vbg pg ng bgr
xrpo vin por vss rnhr1000 lr=4000u wr=1u
xcpo por vss cmim cval=10p
xe1  por enb vin vss inv wn=1u wp=1u
xe2  enb en  vin vss inv
* string from VBG (1.354 V): taps t53 = 0.533 V, t40 = 0.400 V
xs1  vbg t53 vss rnhr1000 lr=4408u wr=1u
xs2  t53 t40 vss rnhr1000 lr=716u wr=1u
xs3  t40 vss vss rnhr1000 lr=2148u wr=1u
* tap select (transmission gates), dvs = 1 -> 0.533 V
xdi  dvs dvsb vin vss inv
mn1  vref dvsb t40 vss N_33 w=1u l=0.35u
mp1  vref dvs  t40 vin P_33 w=1u l=0.35u
mn2  vref dvs  t53 vss N_33 w=1u l=0.35u
mp2  vref dvsb t53 vin P_33 w=1u l=0.35u
xcrf vref vss cmim cval=5p
mss  vref enb vss vss N_33 w=2u l=0.35u
.ends p2ref

* ---------- compensation networks (EA: inp = VREF, inn = vfb, out = vc) ----------
* Type III : same R2, C1, C2, R3, C3, Rf1 as Part I ; Rf2 = Rf1/2
.subckt t3net vout vfb vc vss
xrf1 vout vfb  vss rnhr1000 lr=92.3u wr=1u
xrf2 vfb  vss  vss rnhr1000 lr=46.15u wr=1u
xr3  vout n3   vss rnhr1000 lr=5.65u wr=1u
xc3  n3   vfb  cmim cval=151p
xr2  vc   n2   vss rnhr1000 lr=240.6u wr=1u
xc1  n2   vfb  cmim cval=25.5p
xc2  vc   vfb  cmim cval=0.80p
.ends t3net
* Type I (handout Part II figure) : transconductance EA (cells.inc ota, gm ~ 3.9 uS) with Cc = 200 pF to ground,
*   divider Rf1 = 1.5 Mohm, Rf2 = 0.75 Mohm ; Va1 = gm/(s Cc) * (VREF - Vfb) -> unity-gain of gm/(2 pi Cc)/3 ~ 1.0 kHz
*   (unlike an op-amp integrator, the output carries no copy of VREF)
.subckt t1ota vin vss pg vref vout va1
xrf1 vout vfb  vss rnhr1000 lr=1444u wr=1u
xrf2 vfb  vss  vss rnhr1000 lr=722u wr=1u
xea  vref vfb va1 vin vss pg ota
xcc  va1  vss  cmim cval=200p
.ends t1ota

* ---------- PWM latch (common) : set by clock (rst), reset by PWM comparator or end of ramp ----------
.subckt pwml vin vss pcmp rcmp rst en qe
xro  pcmp rcmp rr vin vss or2
xl1  rr  qb  q  vin vss nor2
xl2  rst q   qb vin vss nor2
xqe  q   en  qe vin vss and2
.ends pwml

* ---------- two-threshold ramp core : CT charged by ich, reset (switch to node vls) from VH down to VL ----------
.subckt rcore vin vss pg ramp vh vl vls rcmp rst rc_ntl=10 rc_n2=20
mrst ramp rst vls vss N_33 w=10u l=0.35u
xcr  ramp vh  rcmp vin vss pg comp ntl='rc_ntl' n2='rc_n2'
xcl  vl  ramp lcmp vin vss pg comp ntl='rc_ntl' n2='rc_n2'
xk1  lcmp ckb ck  vin vss nor2
xk2  rcmp ck  ckb vin vss nor2
xd1  ck   d1  vin vss inv
xd2  d1   rst vin vss inv wn=2u wp=4u
.ends rcore

* ---------- conventional modulator (Part I) : ramp 0.145 V ... VBG, PWM comparator ramp vs vc ----------
.subckt modc vin vss vbg pg vc en qe
xrl1 vbg vl  vss rnhr1000 lr=3400u wr=1u
xrl2 vl  vss vss rnhr1000 lr=400u wr=1u
mich ramp pg vin vin P_33 w=2u l=5u m=8
xct  ramp vss cmim cval=4.3p
xrc  vin vss pg ramp vbg vl vss rcmp rst rcore
xpc  ramp vc  pcmp vin vss pg comp
xlt  vin vss pcmp rcmp rst en qe pwml
.ends modc

* ---------- EPP modulator ----------
*   VL = 0.45 V (buffered; sinks the VH-resistor current and the ramp current) ; I = (VIN/3)/R1 ;
*   VH = VL + I R1 = VL + VIN/3 ; CT sits between ramp and VL and the reset switch shorts it to VL (as in the
*   handout VCO), so the ramp cannot undershoot VL ; the reset ends at VLC = VL + 50 mV ; T ~ CT R1
*   comparators biased 4x higher than in the conventional modulator (shorter delay -> Va1 stays close to VL)
*   Va = VREF + Va1 : Va1 (EA output) -> I_A = Va1/RA -> mirrored into RA on top of the buffered VREF
.subckt mode vin vss vbg pg vc vref en qe
+ me_ct=3.6p me_r1l=192.5u me_ral=192.5u
xvl1 vbg vlc vss rnhr1000 lr=2397u wr=1u
xvl0 vlc vlt vss rnhr1000 lr=140u wr=1u
xvl2 vlt vss vss rnhr1000 lr=1263u wr=1u
xbl  vlt vl  vl  vin vss pg opamp
xcvl vl  vss cmim cval=10p
xcvt vlt vss cmim cval=2p
xcvc vlc vss cmim cval=1p
xd1  vin vb3 vss rnhr1000 lr=1924u wr=1u
xd2  vb3 vss vss rnhr1000 lr=962u wr=1u
xa1  vb3 s1  g1  vin vss pg opamp ntl=6 n2=30
mv1  d1  g1  s1  vss N_33 w=4u l=1u
xr1  s1  vss vss rnhr1000 lr='me_r1l' wr=1u
mpd  d1  d1  vin vin P_33 w=8u l=4u
mpr  ramp d1 vin vin P_33 w=8u l=4u
mph  vh  d1  vin vin P_33 w=8u l=4u
xrh  vh  vl  vss rnhr1000 lr='me_r1l' wr=1u
xct  ramp vl cmim cval='me_ct'
xrc  vin vss pg ramp vh vlc vl rcmp rst rcore rc_ntl=40 rc_n2=80
xbr  vref vrb vrb vin vss pg opamp ntl=6 n2=30
xa2  vc  s2  g2  vin vss pg opamp ntl=6 n2=30
mv2  d2  g2  s2  vss N_33 w=4u l=1u
xra  s2  vss vss rnhr1000 lr='me_ral' wr=1u
mpa  d2  d2  vin vin P_33 w=8u l=4u
mpb  va  d2  vin vin P_33 w=8u l=4u
xrb  va  vrb vss rnhr1000 lr='me_ral' wr=1u
xpc  ramp va pcmp vin vss pg comp ntl=40 n2=80
xlt  vin vss pcmp rcmp rst en qe pwml
.ends mode

* ---------- dead-time logic, tapered drivers, power switches (Part I) ----------
.subckt pstg vin lx vss qe
xna  qe  gnbd gpp vin vss nand2
xno  qe  gpbd gnp vin vss nor2
xfn1 gn  gnb  vin vss inv
xfn2 gnb gnb2 vin vss inv
xfn3 gnb2 gnbd vin vss inv
xfp1 gp  gpb  vin vss inv
xfp2 gpb gpb2 vin vss inv
xfp3 gpb2 gpbd vin vss inv
xpd1 gpp p1 vin vss inv wn=1u wp=2u
xpd2 p1  p2 vin vss inv wn=6u wp=12u
xpd3 p2  p3 vin vss inv wn=36u wp=72u
xpd4 p3  gp vin vss inv wn=27u wp=54u mm=8
xnd1 gnp n1 vin vss inv wn=1u wp=2u
xnd2 n1  n2x vin vss inv wn=6u wp=12u
xnd3 n2x n3x vin vss inv wn=36u wp=72u
xnd4 n3x gn vin vss inv wn=27u wp=54u mm=8
mp lx gp vin vin P_33 w=50u l=0.35u m=400
mn lx gn vss vss N_33 w=50u l=0.35u m=160
.ends pstg

* ---------- complete converters ----------
.subckt bk2_c3 vin lx vout vss dvs
xr  vin vss vbg pg vref en enb dvs p2ref
xea vref vfb vc vin vss pg opamp
xn  vout vfb vc vss t3net
xm  vin vss vbg pg vc en qe modc
xp  vin lx vss qe pstg
.ends bk2_c3
.subckt bk2_c1 vin lx vout vss dvs
xr  vin vss vbg pg vref en enb dvs p2ref
xn  vin vss pg vref vout vc t1ota
xm  vin vss vbg pg vc en qe modc
xp  vin lx vss qe pstg
.ends bk2_c1
.subckt bk2_e3 vin lx vout vss dvs
xr  vin vss vbg pg vref en enb dvs p2ref
xea vref vfb vc vin vss pg opamp
xn  vout vfb vc vss t3net
xm  vin vss vbg pg vc vref en qe mode
xp  vin lx vss qe pstg
.ends bk2_e3
.subckt bk2_e1 vin lx vout vss dvs
xr  vin vss vbg pg vref en enb dvs p2ref
xn  vin vss pg vref vout vc t1ota
xm  vin vss vbg pg vc vref en qe mode
xp  vin lx vss qe pstg
.ends bk2_e1
