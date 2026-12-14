* ============================================================
* HW2(a) : constant-gm (beta-multiplier) bias, ~1 uA, 3.3V devices, Rs = rnhr1000
* Topology per handout p.3: P1 (diode) / N1 (m=K) + Rs  ;  P2 / N2 (diode)
* pg = PMOS gate line, ng = NMOS gate line (used by current mirrors elsewhere)
* Start-up: weak PMOS stack charges node su, Msu injects current pg -> ng when the
*           core is off; Mdet (gate = ng) pulls su low once the core runs.
* ============================================================
.subckt cgm vdd vss pg ng
+ ln=5u wn=2u kn=4 lpp=5u wpp=2u rsl=330u rsw=4u
mp1 pg pg vdd vdd P_33 w='wpp' l='lpp'
mp2 ng pg vdd vdd P_33 w='wpp' l='lpp'
mn1 pg ng s1  vss N_33 w='wn' l='ln' m='kn'
mn2 ng ng vss vss N_33 w='wn' l='ln'
xrs s1 vss vss rnhr1000 lr='rsl' wr='rsw'
* start-up
msa1 vdd vss sa1 vdd P_33 w=0.5u l=40u
msa2 sa1 vss sa2 vdd P_33 w=0.5u l=40u
msa3 sa2 vss sa3 vdd P_33 w=0.5u l=40u
msa4 sa3 vss su  vdd P_33 w=0.5u l=40u
mdet su  ng  vss vss N_33 w=2u l=1u
msu  pg  su  ng  vss N_33 w=1u l=1u
.ends cgm
