* HW1 LDO loop gain, lecture method (L = C = 1G break at the EA input), ESR 0.1 ohm, for comparison with .LSTB
.lib '../models/cic018.l' TT
.include 'ldo_core.inc'
.option post=2 probe nomod
.temp 25
.param vinp=3.3 il=1m resr=0.1 cout=4.7u
VIN  vin 0 vinp
VREF vref 0 1.2
IB   vin ib 1u
X1   vin 0 vref fbin fb vout ib ldo_core
LBRK fb fbin 1G
CBRK fbin ac 1G
VAC  ac 0 dc 0 ac 1
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.ac dec 40 0.1 1g sweep data=pts
.data pts il resr
1m 0.1
10m 0.1
100m 0.1
200m 0.1
300m 0.1
.enddata
.probe ac v(fb)
.end
