* HW1 Part 2: loop gain (.LSTB) of the HP module alone (other module disabled), 0 V probe between MUX output and M10 gate
*   Cout = 0.1 uF (ESR 10 mohm); HP: Cc = 200 pF, Rc = 150 kohm; LP: Cc = 150 pF, Rc = 1.5 Mohm, M17 x20 (2 uA minimum internal load)
.lib '../models/cic018.l' TT
.include 'hplp_module.inc'
.option post=2 probe nomod
.temp 25
.param il=1m cout=0.1u resr=0.01
VIN  vin 0 3.3
VREF vref 0 1.2
VENH enh 0 3.3
VENL enl 0 0
XHP vin 0 vref vout enh enl fbmh fbih hplp_mod ib=0.5u wp=50u mp=100 wr=50u mr=4 rrep=30k cc=200p rc=150k
XLP vin 0 vref vout enl enh fbml fbml hplp_mod ib=100n wp=51u mp=4 wr=51u mr=4 rrep=1.2k cc=150p rc=1.5meg n17=20
VLB  fbih fbmh 0
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.ac dec 40 0.001 100meg sweep il poi 10 0 2u 10u 0.1m 0.5m 1m 5m 10m 50m 100m
.lstb mode=single vsource=VLB
.probe ac lstb(db) lstb(p)
.end
