* HW1 LDO load regulation: IL 1m..300m at VIN = 3.2/3.3/4.3
.lib '../models/cic018.l' TT
.include 'ldo_core.inc'
.option post=2 probe nomod
.temp 25
.param vinp=3.3 il=1m resr=0.1 cout=4.7u
VIN  vin 0 vinp
VREF vref 0 1.2
IB   vin ib 1u
X1   vin 0 vref fb fb vout ib ldo_core
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.dc il 1m 300m 1m sweep vinp poi 3 3.2 3.3 4.3
.probe dc v(vout) v(x1.vg) v(x1.vea) i(vin)
.measure dc vo_1m  find v(vout) at=1m
.measure dc vo_200m find v(vout) at=200m
.measure dc vo_300m find v(vout) at=300m
.measure dc ldr_200 param='(vo_1m-vo_200m)/0.199*1e3'
.measure dc ldr_300 param='(vo_1m-vo_300m)/0.299*1e3'
.end
