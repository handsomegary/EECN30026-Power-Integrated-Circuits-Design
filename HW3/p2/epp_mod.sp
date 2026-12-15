* EPP modulator open-loop check: vref = 0.4 V, vc = 0.45 V (Va1 = VL) -> expected D = 1.2/VIN
.lib '../../models/cic018.l' TT
.include '../../HW2/cgm.inc'
.include '../../HW2/bgr.inc'
.include '../cells.inc'
.include '../part2.inc'
.option ingold=2 numdgt=7 post=0 runlvl=5 method=gear
.temp 25
.param vinv=3.3
vin vin 0 pwl(0 0 5u 'vinv')
ven en 0 pwl(0 0 5u 'vinv')
vrf vref 0 pwl(0 0 5u 0.4)
vcc vc 0 pwl(0 0 5u 0.45)
xbg vin 0 vbg pg ng bgr
xm vin 0 vbg pg vc vref en qe mode
.tran 2n 120u

.print tran v(xm.ramp) v(xm.vh) v(xm.va) v(qe)
.print tran v(vbg) v(xm.vlc) v(xm.vl) v(xm.vb3)
.meas tran vhv avg v(xm.vh) from=100u to=120u
.meas tran vlv avg v(xm.vl) from=100u to=120u
.meas tran vav avg v(xm.va) from=100u to=120u
.meas tran duty avg v(qe) from=100u to=120u
.meas tran dd param='duty/vinv'
.meas tran tper trig v(qe) val='vinv/2' td=100u rise=1 targ v(qe) val='vinv/2' td=100u rise=11
.meas tran fsw param='10/tper'
.alter
.param vinv=2.7
.alter
.param vinv=4.3
.end
