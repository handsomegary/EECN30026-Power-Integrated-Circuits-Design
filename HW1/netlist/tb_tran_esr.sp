* HW1 LDO load transient vs ESR (VIN = 3.3 V DC, 1m->200m at 20us, 200m->1m at 60us, 1us edges)
.lib '../models/cic018.l' TT
.include 'ldo_core.inc'
.option post=2 probe nomod runlvl=6 accurate delmax=2n
.temp 25
.param resr=0.005 cout=4.7u
VIN  vin 0 3.3
VREF vref 0 1.2
IB   vin ib 1u
X1   vin 0 vref fb fb vout ib ldo_core
IL   vout 0 pwl(0 1m 20u 1m 21u 200m 60u 200m 61u 1m 100u 1m)
COUT vout ce cout
RESR ce 0 resr
.tran 1n 100u
.probe tran v(vout) i(IL)
.alter esr0p1
.param resr=0.1
.alter esr1
.param resr=1
.alter esr5
.param resr=5
.end
