* HW2(c): line regulation and dropout, Vin 2.7..4.3 V at IL = 1m / 200m (HW1 definitions)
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
.dc vinp 2.7 4.3 2m sweep il poi 2 1m 200m
.print dc v(vout) v(x1.vbg) i(vin)
.meas dc vo_27 find v(vout) at=2.7
.meas dc vo_33 find v(vout) at=3.3
.meas dc vo_36 find v(vout) at=3.6
.meas dc vo_43 find v(vout) at=4.3
.meas dc lnr_33_36 param='(vo_36-vo_33)/0.3*1e3'
.meas dc lnr_33_43 param='(vo_43-vo_33)/1.0*1e3'
.meas dc vin_do when v(vout)='vo_43-0.03' rise=1
.meas dc vo_do find v(vout) when v(vout)='vo_43-0.03' rise=1
.meas dc vdropout param='(vin_do-vo_do)*1e3'
.meas dc vin_do36 when v(vout)='vo_36-0.03' rise=1
.meas dc vdropout36 param='(vin_do36-(vo_36-0.03))*1e3'
.end
