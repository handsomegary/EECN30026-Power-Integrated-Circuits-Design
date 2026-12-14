* HW2(d): VREF vs temperature (-40 ~ 120 C) for VDD = 2.7 ~ 3.6 V (handout p.12 statement, swept downward)
.lib '../../models/cic018.l' TT
.include 'bgd.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18
.temp 25
.param vddv=3.3
vdd vdd 0 'vddv'
x1 vdd 0 vref bgd
.dc temp 120 -40 -1 sweep vddv 2.7 3.6 0.1
.print dc v(vref)
.meas dc vmax max v(vref)
.meas dc vmin min v(vref)
.meas dc v25 find v(vref) at=25
.meas dc ppm param='(vmax-vmin)/(160*v25)*1e6'
.end
