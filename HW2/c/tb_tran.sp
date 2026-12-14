* HW2(c): power-on (Vin 0 -> 3.3 V in 50 us; bandgap and bias start by themselves), then load steps
*   1m -> 200m -> 1m and 1m -> 300m -> 1m (1 us edges), Cout 4.7 uF / ESR 0.1 ohm (same pattern as HW1 tb_tran)
.lib '../../models/cic018.l' TT
.include 'ldo_sys.inc'
.option ingold=2 numdgt=7 post=0 runlvl=6 accurate delmax=5n
.temp 25
vin vin 0 pwl(0 0 50u 3.3)
x1 vin vout tap tap 0 ldo_sys
rl vout 0 3k
il vout 0 pwl(0 0 300u 0 301u 199m 350u 199m 351u 0 400u 0 401u 299m 450u 299m 451u 0 500u 0)
cout vout ce 4.7u
resr ce 0 0.1
.tran 10n 500u
.print tran v(vout) v(vin) v(x1.vbg) i(il)
.meas tran vss1  avg v(vout) from=280u to=300u
.meas tran vmin1 min v(vout) from=300u to=320u
.meas tran vss2  avg v(vout) from=330u to=350u
.meas tran vmax1 max v(vout) from=350u to=370u
.meas tran vmin2 min v(vout) from=400u to=420u
.meas tran vss3  avg v(vout) from=430u to=450u
.meas tran vmax2 max v(vout) from=450u to=470u
.meas tran vss4  avg v(vout) from=480u to=500u
.end
