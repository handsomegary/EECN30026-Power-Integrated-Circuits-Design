* HW3 Part II : load step 100 -> 500 -> 100 mA, line step 3.3 -> 4.3 V -- bk2_c3 (conventional ramp, Type III)
.lib '../../models/cic018.l' TT
.include '../../HW2/cgm.inc'
.include '../../HW2/bgr.inc'
.include '../cells.inc'
.include '../part2.inc'
.option ingold=2 numdgt=7 post=0 runlvl=5 method=gear
.temp 25
x1 vin lx vout 0 dvs bk2_c3
lo  lx  nl 4.7u
rdcr nl vout 0.15
resr vout nc 30m
co  nc 0 47u
rl vout 0 12
vin vin 0 pwl(0 0 10u 3.3 900u 3.3 905u 4.3)
vdvs dvs 0 0
istep vout 0 pwl(0 0 400u 0 400.1u 0.4 650u 0.4 650.1u 0)
.tran 5n 1200u
.print tran v(vout) v(x1.vc) i(lo) i(istep)
.meas tran v1 avg v(vout) from=370u to=400u
.meas tran vmn min v(vout) from=400u to=650u
.meas tran v5 avg v(vout) from=620u to=650u
.meas tran vmx max v(vout) from=650u to=900u
.meas tran v1b avg v(vout) from=870u to=900u
.meas tran vlmx max v(vout) from=900u to=1200u
.meas tran v43 avg v(vout) from=1170u to=1200u
.end
