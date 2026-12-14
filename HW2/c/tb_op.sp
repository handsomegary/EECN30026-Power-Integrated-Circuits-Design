* HW2(c): operating point, Vin = 3.3 V, IL = 1 mA (alter 200 mA), Cout 4.7 uF / ESR 0.1 ohm
.lib '../../models/cic018.l' TT
.include 'ldo_sys.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param vinp=3.3 il=1m
vin vin 0 'vinp'
x1 vin vout tap tap 0 ldo_sys
iload vout 0 'il'
cout vout ce 4.7u
resr ce 0 0.1
.op
.dc vinp 3.3 3.3 1
.meas dc vout find v(vout) at=3.3
.meas dc vbg  find v(x1.vbg) at=3.3
.meas dc ib   find i(x1.mib) at=3.3
.meas dc iin  find i(vin) at=3.3
.meas dc iq   param='-iin-il'
.alter
.param il=200m
.end
