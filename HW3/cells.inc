* ============================================================
* HW3 building blocks (3.3V devices N_33/P_33, MIM capacitors, rnhr1000 resistors)
* ============================================================
* --- MIM capacitor (process MIMCAPS model, 1 fF/um^2 + fringe) ---
*     built from m equal square plates of at most 10 pF (<= 100 um side): the model's series-inductance
*     formula is only valid for a plate footprint below ~135 um
.subckt cmim a b cval=1p
xc a b MIMCAPS nx=1 ny=1 l='sqrt(cval/int(cval/1e-11+0.999)/1e-3)' w='sqrt(cval/int(cval/1e-11+0.999)/1e-3)' m='int(cval/1e-11+0.999)'
.ends cmim

* --- logic cells ---
.subckt inv in out vdd vss wn=1u wp=2u mm=1
mn out in vss vss N_33 w='wn' l=0.35u m='mm'
mp out in vdd vdd P_33 w='wp' l=0.35u m='mm'
.ends inv
.subckt nand2 a b out vdd vss wn=2u wp=2u mm=1
mna out a  x   vss N_33 w='wn' l=0.35u m='mm'
mnb x   b  vss vss N_33 w='wn' l=0.35u m='mm'
mpa out a  vdd vdd P_33 w='wp' l=0.35u m='mm'
mpb out b  vdd vdd P_33 w='wp' l=0.35u m='mm'
.ends nand2
.subckt nor2 a b out vdd vss wn=1u wp=4u mm=1
mna out a  vss vss N_33 w='wn' l=0.35u m='mm'
mnb out b  vss vss N_33 w='wn' l=0.35u m='mm'
mpa x   a  vdd vdd P_33 w='wp' l=0.35u m='mm'
mpb out b  x   vdd P_33 w='wp' l=0.35u m='mm'
.ends nor2

* --- two-stage comparator (PMOS input), out = HIGH when inp > inn, rail-to-rail via 2 inverters ---
* bias: pg = constant-gm PMOS gate line (1.06 uA per w=2u/l=5u)
.subckt comp inp inn out vdd vss pg ntl=10 n2=20
mt  tl pg vdd vdd P_33 w=2u l=5u m='ntl'
m1  d1 inn tl tl P_33 w=10u l=0.5u
m2  o1 inp tl tl P_33 w=10u l=0.5u
m3  d1 d1 vss vss N_33 w=2u l=1u
m4  o1 d1 vss vss N_33 w=2u l=1u
m6  o2 o1 vss vss N_33 w=4u l=0.5u
m7  o2 pg vdd vdd P_33 w=2u l=5u m='n2'
xi1 o2 o3 vdd vss inv wn=1u wp=2u
xi2 o3 out vdd vss inv wn=2u wp=4u
.ends comp
* note on polarity: inp up -> M2 current down -> o1 down -> o2 up -> o3 down -> out up

* --- error amplifier : two-stage Miller op-amp, PMOS input (VCM ~ 0.6 V), output vo ---
* inverting input inn, non-inverting inp
.subckt opamp inp inn vo vdd vss pg ntl=19 n2=95 cc=3p rzl=20u
mt  tl pg vdd vdd P_33 w=2u l=5u m='ntl'
m1  d1 inn tl tl P_33 w=20u l=1u
m2  o1 inp tl tl P_33 w=20u l=1u
m3  d1 d1 vss vss N_33 w=10u l=2u
m4  o1 d1 vss vss N_33 w=10u l=2u
m6  vo o1 vss vss N_33 w=40u l=1u
m7  vo pg vdd vdd P_33 w=2u l=5u m='n2'
xrz o1 oz vss rnhr1000 lr='rzl' wr=2u
xcc oz vo cmim cval='cc'
.ends opamp
* polarity: inp up -> M2 current down -> o1 down -> M6 off -> vo up (inp = non-inverting)

* --- 2-input AND / OR built from NAND/NOR + inverter ---
.subckt and2 a b out vdd vss
xn a b nb vdd vss nand2
xi nb out vdd vss inv
.ends and2
.subckt or2 a b out vdd vss
xn a b nb vdd vss nor2
xi nb out vdd vss inv
.ends or2

* --- transconductance error amplifier (5-transistor OTA, PMOS input), out = HIGH when inp > inn ---
*     tail from the bias line pg (1u/5u) ; PMOS input: the gate on the diode (m3) side is the non-inverting input
*     gm ~ 3.9 uS, output current +-0.33 uA ; drives a capacitor (gm-C integrator)
.subckt ota inp inn vo vdd vss pg
mt  tl pg vdd vdd P_33 w=1u l=5u
m1  d1 inp tl tl P_33 w=20u l=2u
m2  vo inn tl tl P_33 w=20u l=2u
m3  d1 d1 vss vss N_33 w=2u l=8u
m4  vo d1 vss vss N_33 w=2u l=8u
.ends ota
