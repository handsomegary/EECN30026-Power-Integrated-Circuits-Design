* HW1 LDO PSR: AC on VIN, closed loop, vs load and ESR
.lib '../models/cic018.l' TT
.include 'ldo_core.inc'
.option post=2 probe nomod
.temp 25
.param il=1m resr=0.1 cout=4.7u
VIN  vin 0 dc 3.3 ac 1
VREF vref 0 1.2
IB   vin ib 1u
X1   vin 0 vref fb fb vout ib ldo_core
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.ac dec 40 1 100meg sweep data=pts
.data pts il resr
1m 0.1
200m 0.1
1m 0.005
200m 0.005
1m 5
200m 5
.enddata
.probe ac vdb(vout)
.end
