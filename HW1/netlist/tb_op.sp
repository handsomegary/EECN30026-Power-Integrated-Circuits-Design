* HW1 LDO operating point: VIN=3.3, IL=1m (alter: 200m, 300m, and VIN=3.2/200m dropout corner)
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
.op
.measure dc dummy param=1
.alter il200
.param il=200m
.alter il300
.param il=300m
.alter vin32
.param il=200m vinp=3.2
.end
