* HW2(b) : VBG vs temperature (-40..120 C) for VDD = 2.7..3.6 V (handout p.12 instruction)
.lib '../models/cic018.l' TT
.include 'cgm.inc'
.include 'bgr.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param vddv=3.3
vdd vdd 0 'vddv'
x1 vdd 0 vbg pg ng bgr
.dc temp -40 120 1 sweep vddv 2.7 3.6 0.1
.print dc v(vbg)
.meas dc vmax max v(vbg)
.meas dc vmin min v(vbg)
.meas dc v25  find v(vbg) at=25
.meas dc ppm param='(vmax-vmin)/(160*v25)*1e6'
.end
