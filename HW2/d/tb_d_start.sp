* HW2(d): start-up robustness: VDD ramp 20 us / 1 ms to 2.7 / 3.3 / 3.6 V, at -40 / 25 / 120 C, 50 ms window
*   pass: VREF within 1 % of its DC value (tb_d_temp at the same T and VDD) before 50 ms and stays there
.lib '../../models/cic018.l' TT
.include 'bgd.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18 runlvl=6
.param p_tr=20u p_vdd=3.3
.temp 25
vdd vdd 0 pwl(0 0 'p_tr' 'p_vdd' 50m 'p_vdd')
x1 vdd 0 vref bgd
.tran 5u 50m sweep temp poi 3 -40 25 120
.print tran v(vref) v(x1.s)
.meas tran vmax  max v(vref) from=0 to=50m
.meas tran vend  find v(vref) at=49.9m
.alter
.param p_tr=1m p_vdd=3.3
.alter
.param p_tr=20u p_vdd=2.7
.alter
.param p_tr=1m p_vdd=2.7
.alter
.param p_tr=20u p_vdd=3.6
.alter
.param p_tr=1m p_vdd=3.6
.end
