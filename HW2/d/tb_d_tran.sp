* HW2(d): start-up (VDD 0 -> 3.3 V in 20 us) and VDD steps (2.7 / 3.3 / 3.6 V, 1 us edges), 25 C
*   the handout step pattern (40/60/80/100 us) is applied after start-up, time axis stretched x100
*   because the nA-level loops settle in the ms range
.lib '../../models/cic018.l' TT
.include 'bgd.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18 runlvl=6
.temp 25
vdd vdd 0 pwl(0 0 20u 3.3 4m 3.3 4.001m 2.7 6m 2.7 6.001m 3.3 8m 3.3 8.001m 3.6 10m 3.6 10.001m 3.3 12m 3.3)
x1 vdd 0 vref bgd
.tran 1u 12m
.print tran v(vdd) v(vref) i(vdd) v(x1.gt)
.print tran v(x1.x) v(x1.p1) v(x1.p2) v(x1.o2)
.meas tran tup99 when v(vref)='0.99*1.398' rise=1
.meas tran v33a find v(vref) at=3.99m
.meas tran v27  find v(vref) at=5.99m
.meas tran v33b find v(vref) at=7.99m
.meas tran v36  find v(vref) at=9.99m
.meas tran v33c find v(vref) at=11.99m
.meas tran vmin_s min v(vref) from=4m to=12m
.meas tran vmax_s max v(vref) from=4m to=12m
.end
