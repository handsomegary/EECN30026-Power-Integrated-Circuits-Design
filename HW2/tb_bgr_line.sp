* HW2(b) : line regulation (VDD 2.7-3.6 V, 25 C) and quiescent current at 3.3 V
.lib '../models/cic018.l' TT
.include 'cgm.inc'
.include 'bgr.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param vddv=3.3
vdd vdd 0 'vddv'
x1 vdd 0 vbg pg ng bgr
.op
.dc vddv 2.0 3.6 0.01
.print dc v(vbg) i(vdd)
.meas dc v27 find v(vbg) at=2.7
.meas dc v33 find v(vbg) at=3.3
.meas dc v36 find v(vbg) at=3.6
.meas dc lr_mvv param='(v36-v27)/0.9*1e3'
.meas dc iq33 find i(vdd) at=3.3
.end
