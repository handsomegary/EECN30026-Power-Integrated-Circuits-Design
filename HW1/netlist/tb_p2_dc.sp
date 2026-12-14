* HW1 Part 2: DC load regulation and quiescent current of each mode alone (VIN = 3.3 V)
.lib '../models/cic018.l' TT
.include 'hplp_module.inc'
.option post=2 probe nomod
.temp 25
.param il=1m enh=3.3 enl=0
VIN  vin 0 3.3
VREF vref 0 1.2
VENH enh 0 enh
VENL enl 0 enl
XHP vin 0 vref vout enh enl fbh fbh hplp_mod ib=0.5u wp=50u mp=100 wr=50u mr=4 rrep=30k cc=200p rc=150k
XLP vin 0 vref vout enl enh fbl fbl hplp_mod ib=100n wp=51u mp=4 wr=51u mr=4 rrep=1.2k cc=150p rc=1.5meg n17=20
IL   vout 0 il
.dc il dec 50 10u 100m
.probe dc v(vout) i(VIN)
.measure dc vo_10u find v(vout) at=10u
.measure dc vo_1m find v(vout) at=1m
.measure dc vo_10m find v(vout) at=10m
.measure dc vo_100m find v(vout) at=100m
.measure dc iin_10u find i(VIN) at=10u
.alter lp
.param enh=0 enl=3.3
.end
