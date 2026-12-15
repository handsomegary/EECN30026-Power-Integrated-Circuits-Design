* HW3 Part I : load transient 100 mA -> 500 mA -> 100 mA (100 ns edges), Vin = 3.3 / 2.7 / 4.3 V
.lib '../models/cic018.l' TT
.include '../HW2/cgm.inc'
.include '../HW2/bgr.inc'
.include 'cells.inc'
.include 'buck.inc'
.option ingold=2 numdgt=7 post=0 runlvl=5 method=gear
.temp 25
.param vinv=3.3
vin vin 0 pwl(0 0 10u 'vinv')
x1 vin lx vout 0 buck
lo  lx  nl 4.7u
rdcr nl vout 0.15
resr vout nc 30m
co  nc 0 47u
* load : 100 mA DC part (12 ohm at 1.2 V) + 400 mA step from the electronic-load current source
rl vout 0 12
istep vout 0 pwl(0 0 250u 0 250.1u 0.4 400u 0.4 400.1u 0)
.tran 5n 550u
.print tran v(vout) i(lo) i(istep) v(x1.vc)
.meas tran v1 avg v(vout) from=230u to=250u
.meas tran vmn min v(vout) from=250u to=300u
.meas tran drop param='v1-vmn'
.meas tran v2 avg v(vout) from=380u to=400u
.meas tran vmx max v(vout) from=400u to=450u
.meas tran ovs param='vmx-v2'
.meas tran v3 avg v(vout) from=530u to=550u
.meas tran loadreg param='(v1-v2)/0.4'
.alter
.param vinv=2.7
.alter
.param vinv=4.3
.end
