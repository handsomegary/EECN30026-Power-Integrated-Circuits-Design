* Miller capacitor study (.LSTB): Cm (vout -> EA output) {0,1,2,5,10 pF} vs ESR x load, Cout = 4.7uF, buffer 400 uA
.lib '../models/cic018.l' TT
.include 'ldo_core.inc'
.option post=2 probe nomod
.temp 25
.param vinp=3.3 il=1m resr=0.1 cout=4.7u cmv=0
VIN  vin 0 vinp
VREF vref 0 1.2
IB   vin ib 1u
X1   vin 0 vref fbin fb vout ib ldo_core cm=cmv
VLB  fbin fb 0
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.ac dec 40 0.1 1g sweep data=pts
.data pts il resr cmv
1m 0.001 0
10m 0.001 0
100m 0.001 0
200m 0.001 0
300m 0.001 0
1m 0.1 0
10m 0.1 0
100m 0.1 0
200m 0.1 0
300m 0.1 0
1m 1 0
10m 1 0
100m 1 0
200m 1 0
300m 1 0
1m 5 0
10m 5 0
100m 5 0
200m 5 0
300m 5 0
1m 0.001 1p
10m 0.001 1p
100m 0.001 1p
200m 0.001 1p
300m 0.001 1p
1m 0.1 1p
10m 0.1 1p
100m 0.1 1p
200m 0.1 1p
300m 0.1 1p
1m 1 1p
10m 1 1p
100m 1 1p
200m 1 1p
300m 1 1p
1m 5 1p
10m 5 1p
100m 5 1p
200m 5 1p
300m 5 1p
1m 0.001 2p
10m 0.001 2p
100m 0.001 2p
200m 0.001 2p
300m 0.001 2p
1m 0.1 2p
10m 0.1 2p
100m 0.1 2p
200m 0.1 2p
300m 0.1 2p
1m 1 2p
10m 1 2p
100m 1 2p
200m 1 2p
300m 1 2p
1m 5 2p
10m 5 2p
100m 5 2p
200m 5 2p
300m 5 2p
1m 0.001 5p
10m 0.001 5p
100m 0.001 5p
200m 0.001 5p
300m 0.001 5p
1m 0.1 5p
10m 0.1 5p
100m 0.1 5p
200m 0.1 5p
300m 0.1 5p
1m 1 5p
10m 1 5p
100m 1 5p
200m 1 5p
300m 1 5p
1m 5 5p
10m 5 5p
100m 5 5p
200m 5 5p
300m 5 5p
1m 0.001 10p
10m 0.001 10p
100m 0.001 10p
200m 0.001 10p
300m 0.001 10p
1m 0.1 10p
10m 0.1 10p
100m 0.1 10p
200m 0.1 10p
300m 0.1 10p
1m 1 10p
10m 1 10p
100m 1 10p
200m 1 10p
300m 1 10p
1m 5 10p
10m 5 10p
100m 5 10p
200m 5 10p
300m 5 10p
.enddata
.lstb mode=single vsource=VLB
.probe ac lstb(db) lstb(p)
.end
