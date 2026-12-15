* HW3 Part II : load step 100 -> 500 -> 100 mA, line step 3.3 -> 4.3 V -- bk2_c1 (conventional ramp, Type I)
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
vin vin 0 pwl(0 0 10u 3.3 1300u 3.3 1305u 4.3)
vdvs dvs 0 0
istep vout 0 pwl(0 0 800u 0 800.1u 0.4 1050u 0.4 1050.1u 0)
.tran 5n 1600u
.print tran v(vout) v(x1.vc) i(lo) i(istep)
.meas tran v1 avg v(vout) from=770u to=800u
.meas tran vmn min v(vout) from=800u to=1050u
.meas tran v5 avg v(vout) from=1020u to=1050u
.meas tran vmx max v(vout) from=1050u to=1300u
.meas tran v1b avg v(vout) from=1270u to=1300u
.meas tran vlmx max v(vout) from=1300u to=1600u
.meas tran v43 avg v(vout) from=1570u to=1600u
.end
