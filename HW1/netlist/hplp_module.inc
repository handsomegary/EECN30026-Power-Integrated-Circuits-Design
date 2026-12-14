* =====================================================================
* HW1 Part 2 : one module of the HP/LP dual-mode LDO (slides 17-18), CIC 0.18um 3.3V devices
*   EA      : M6 (diode) / M5 PMOS mirror, M12 (VREF) / M10 (feedback) NMOS pair, tail M19,
*             bias diode M18 fed by IBIAS; output node e drives the NMOS source-follower pass
*             device M1,2 and its replica Mrep; Cc + Rc from e to ground (dominant pole at e).
*   M17     : NMOS current sink at VOUT (same bias line).
*   replica : Mrep (gate = e) -> Vrep -> R1,2 -> M14 (on only while Transition = 1).
*   MUX     : two transmission gates; SEL = Transition: 1 -> Vrep, 0 -> Vout.
*   logic   : Transition = EN_self AND EN_other AND (NOT Q) AND USEREP, where Q is an SR latch that is
*             set while this module is the only one enabled (S = EN_self AND NOT EN_other) and reset
*             when it is disabled (R = NOT EN_self). So only the module being brought in uses its
*             replica during the EN overlap; the module already in control keeps regulating VOUT.
*             USEREP = 0 disables the replica path to compare with a plain dual-module handover.
*   enable  : EN = 0 switches IBIAS off, opens the EA supply switch MSUP and pulls e (pass +
*             replica gates) to ground, so a disabled module draws no static current.
*   L = 0.34 um in the slides is below LMIN = 0.35 um of N_33/P_33, so 0.35 um is used.
* Ports: vin vss vref vout en eno fbm fbin
*   fbm  = MUX output, fbin = M10 gate. Tie them for closed loop; break them for loop-gain AC.
* =====================================================================
.subckt hplp_mod vin vss vref vout en eno fbm fbin
+ ib=0.5u n19=4 n17=4 wp=50u mp=100 wr=50u mr=4 rrep=30k cc=20p rc=0 userep=1
* ---- enable-gated bias current (ideal reference current, as allowed in HW1)
GIB   vin nb  cur='ib*min(max(v(en,vss)/3.3,0),1)'
M18   nb  nb  vss vss N_33 w=2u l=4u m=1
M19   j   nb  vss vss N_33 w=2u l=4u m=n19
M17   vout nb vss vss N_33 w=2u l=4u m=n17
MNBD  nb  enb vss vss N_33 w=1u l=0.35u
* ---- error amplifier
MSUP  vs5 enb vin vin P_33 w=10u l=0.35u
M6    c   c   vs5 vin P_33 w=4u l=2u
M5    e   c   vs5 vin P_33 w=4u l=2u
M12   c   vref j  vss N_33 w=8u l=2u
M10   e   fbin j  vss N_33 w=8u l=2u
CC    e   ec  cc
RC    ec  vss 'rc+1m'
MEPD  e   enb vss vss N_33 w=1u l=0.35u
* ---- pass device and replica (NMOS source followers, bulk = vss)
M1    vin e   vout vss N_33 w=wp l=0.35u m=mp
MREP  vin e   vrep vss N_33 w=wr l=0.35u m=mr
RREP  vrep h  rrep
M14   h   tr  vss vss N_33 w=10u l=0.35u
* ---- feedback select MUX (transmission gates), SEL = tr
MT1N  vrep tr  fbm vss N_33 w=2u l=0.35u
MT1P  vrep trb fbm vin P_33 w=4u l=0.35u
MT0N  vout trb fbm vss N_33 w=2u l=0.35u
MT0P  vout tr  fbm vin P_33 w=4u l=0.35u
* ---- transition logic (VDD = vin):  tr = en & eno & qb & userep
EUR   ur  vss vin vss 'userep'
XI3   en  enb vin vss inv
XI4   eno enob vin vss inv
XN3   en  enob sb vin vss nand2
XI5   sb  s   vin vss inv
XL1   enb qb  q   vin vss nor2
XL2   s   q   qb  vin vss nor2
XN1   en  eno x1b vin vss nand2
XI1   x1b x1  vin vss inv
XN4   qb  ur  x2b vin vss nand2
XI6   x2b x2  vin vss inv
XN2   x1  x2  trb vin vss nand2
XI2   trb tr  vin vss inv
.ends hplp_mod

.subckt inv a y vdd vss
MP y a vdd vdd P_33 w=2u l=0.35u
MN y a vss vss N_33 w=1u l=0.35u
.ends inv

.subckt nor2 a b y vdd vss
MPA m a vdd vdd P_33 w=4u l=0.35u
MPB y b m   vdd P_33 w=4u l=0.35u
MNA y a vss vss N_33 w=1u l=0.35u
MNB y b vss vss N_33 w=1u l=0.35u
.ends nor2

.subckt nand2 a b y vdd vss
MPA y a vdd vdd P_33 w=2u l=0.35u
MPB y b vdd vdd P_33 w=2u l=0.35u
MNA y a m   vss N_33 w=2u l=0.35u
MNB m b vss vss N_33 w=2u l=0.35u
.ends nand2
