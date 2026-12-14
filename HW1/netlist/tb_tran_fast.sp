* HW1 LDO transient, fast-edge check: same as tb_tran.sp but 100 ns load edges (extra, not in spec)
.lib '../models/cic018.l' TT
.include 'ldo_core.inc'
.option post=2 probe nomod runlvl=6 accurate delmax=2n
.temp 25
.param resr=0.1 cout=4.7u
VIN  vin 0 pwl(0 0 50u 3.3)
VREF vref 0 1.2
IB   vin ib 1u
X1   vin 0 vref fb fb vout ib ldo_core
* 1 mA base load as a resistor (3 kOhm at 3 V) so the load is zero while VIN = 0 during power-on;
* IL adds the 199 mA / 299 mA steps on top of it.
RL   vout 0 3k
IL   vout 0 pwl(0 0 300u 0 300.1u 199m 350u 199m 350.1u 0 400u 0 400.1u 299m 450u 299m 450.1u 0 500u 0)
COUT vout ce cout
RESR ce 0 resr
.tran 2n 500u
.probe tran v(vout) v(vin) v(x1.vg) v(x1.vea) i(IL) i(RL) i(x1.mps) i(VIN)
.measure tran vss1 avg v(vout) from=280u to=300u
.measure tran vmin1 min v(vout) from=300u to=320u
.measure tran vss2 avg v(vout) from=330u to=350u
.measure tran vmax1 max v(vout) from=350u to=370u
.measure tran vmin2 min v(vout) from=400u to=420u
.measure tran vss3 avg v(vout) from=430u to=450u
.measure tran vmax2 max v(vout) from=450u to=470u
.measure tran vss4 avg v(vout) from=480u to=500u
.end
