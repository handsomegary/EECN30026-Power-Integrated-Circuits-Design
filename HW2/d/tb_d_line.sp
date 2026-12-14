* HW2(d): VREF and IQ vs VDD (25 C), line regulation 2.7 ~ 3.6 V, and cold-start .op at -40 / 25 / 120 C
.lib '../../models/cic018.l' TT
.include 'bgd.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18
.temp 25
.param vddv=3.3
vdd vdd 0 'vddv'
x1 vdd 0 vref bgd
.op
.dc vddv 0 3.6 0.01
.print dc v(vref) i(vdd)
.meas dc v27 find v(vref) at=2.7
.meas dc v33 find v(vref) at=3.3
.meas dc v36 find v(vref) at=3.6
.meas dc lr_mvv param='(v36-v27)/0.9*1e3'
.meas dc iq33 find i(vdd) at=3.3
.alter
.temp -40
.alter
.temp 120
.end
