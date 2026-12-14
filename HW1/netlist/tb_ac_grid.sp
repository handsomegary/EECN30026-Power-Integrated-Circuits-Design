* HW1 LDO loop gain grid (.LSTB, Tian method): ESR {0..5 ohm} x load, Cout = 4.7uF, Cm = 2 pF (default of ldo_core). ESR "0" = 1 uohm.
.lib '../models/cic018.l' TT
.include 'ldo_core.inc'
.option post=2 probe nomod
.temp 25
.param vinp=3.3 il=1m resr=0.1 cout=4.7u
VIN  vin 0 vinp
VREF vref 0 1.2
IB   vin ib 1u
X1   vin 0 vref fbin fb vout ib ldo_core
VLB  fbin fb 0
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.ac dec 40 0.1 1g sweep data=pts
.data pts il resr
1m 1u
10m 1u
100m 1u
200m 1u
300m 1u
1m 0.001
10m 0.001
100m 0.001
200m 0.001
300m 0.001
1m 0.01
10m 0.01
100m 0.01
200m 0.01
300m 0.01
1m 0.1
10m 0.1
100m 0.1
200m 0.1
300m 0.1
1m 0.5
10m 0.5
100m 0.5
200m 0.5
300m 0.5
1m 1
10m 1
100m 1
200m 1
300m 1
1m 5
10m 5
100m 5
200m 5
300m 5
.enddata
.lstb mode=single vsource=VLB
.probe ac lstb(db) lstb(p)
.end
