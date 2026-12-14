* HW2(d): closed-loop stability check in the time domain: small current pulses injected into
*   PTAT2D (OP2 loop) at 1 ms and into gt (OP1 loop) at 11 ms, starting from the DC operating point,
*   VDD = 3.3 V, at -40 / 25 / 120 C. Ringing / growth would show a poorly damped or unstable loop.
.lib '../../models/cic018.l' TT
.include 'bgd.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18 runlvl=6
.temp 25
vdd vdd 0 3.3
x1 vdd 0 vref bgd
ik2 x1.p2 0 pwl(0 0 1m 0 1.001m 0.5n 1.011m 0.5n 1.012m 0)
ik1 0 x1.gt pwl(0 0 11m 0 11.001m 0.5n 11.011m 0.5n 11.012m 0)
.tran 2u 21m sweep temp poi 3 -40 25 120
.print tran v(vref) v(x1.p2) v(x1.gt)
.meas tran v0   find v(vref) at=0.99m
.meas tran pk2  max  v(vref) from=1m to=11m
.meas tran mn2  min  v(vref) from=1m to=11m
.meas tran v10  find v(vref) at=10.9m
.meas tran pk1  max  v(vref) from=11m to=21m
.meas tran mn1  min  v(vref) from=11m to=21m
.meas tran v20  find v(vref) at=20.9m
.end
