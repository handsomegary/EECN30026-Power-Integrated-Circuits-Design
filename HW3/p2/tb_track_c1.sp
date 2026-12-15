* HW3 Part II : reference tracking 1.2 V -> 1.6 V -> 1.2 V -- bk2_c1 (conventional ramp, Type I)
.lib '../../models/cic018.l' TT
.include '../../HW2/cgm.inc'
.include '../../HW2/bgr.inc'
.include '../cells.inc'
.include '../part2.inc'
.option ingold=2 numdgt=7 post=0 runlvl=5 method=gear
.temp 25
x1 vin lx vout 0 dvs bk2_c1
lo  lx  nl 4.7u
rdcr nl vout 0.15
resr vout nc 30m
co  nc 0 47u
rl vout 0 12
vin vin 0 pwl(0 0 10u 3.3)
vdvs dvs 0 pwl(0 0 800u 0 800.1u 3.3 1200u 3.3 1200.1u 0)
.tran 5n 1600u
.print tran v(vout) v(x1.vref) v(x1.vc) i(lo)
.meas tran v12 avg v(vout) from=770u to=800u
.meas tran v16 avg v(vout) from=1170u to=1200u
.meas tran v12b avg v(vout) from=1570u to=1600u
.meas tran vmx max v(vout) from=800u to=1200u
.meas tran vmn min v(vout) from=1200u to=1600u
.end
