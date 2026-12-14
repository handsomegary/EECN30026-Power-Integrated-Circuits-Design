* HW2(c): load regulation, IL 1m..300m at Vin = 3.3 / 3.6 V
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
.dc il 1m 300m 1m sweep vinp poi 2 3.3 3.6
.print dc v(vout)
.meas dc vo_1m   find v(vout) at=1m
.meas dc vo_200m find v(vout) at=200m
.meas dc vo_300m find v(vout) at=300m
.meas dc ldr_200 param='(vo_1m-vo_200m)/0.199*1e3'
.meas dc ldr_300 param='(vo_1m-vo_300m)/0.299*1e3'
.end
