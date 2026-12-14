* HW1 Part 2: operating point at IL = 10 uA (LP mode; alter: HP mode) for quiescent-current breakdown
.lib '../models/cic018.l' TT
.include 'hplp_module.inc'
.option post=2 probe nomod
.temp 25
.param il=10u enh=0 enl=3.3
VIN  vin 0 3.3
VREF vref 0 1.2
VENH enh 0 enh
VENL enl 0 enl
XHP vin 0 vref vout enh enl fbh fbh hplp_mod ib=0.5u wp=50u mp=100 wr=50u mr=4 rrep=30k cc=200p rc=150k
XLP vin 0 vref vout enl enh fbl fbl hplp_mod ib=100n wp=51u mp=4 wr=51u mr=4 rrep=1.2k cc=150p rc=1.5meg n17=20
IL   vout 0 il
.op

.alter hp
.param enh=3.3 enl=0
.end
