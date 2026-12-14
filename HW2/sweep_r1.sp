* HW2(b) design sweep: R1 length vs TC at VDD = 3.3 V
.lib '../models/cic018.l' TT
.include 'cgm.inc'
.include 'bgr.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param vddv=3.3 r1x=1930u
vdd vdd 0 'vddv'
x1 vdd 0 vbg pg ng bgr r1l='r1x'
.dc temp -40 120 1 sweep r1x poi 6 2440u 2450u 2460u 2470u 2480u 2490u
.print dc v(vbg)
.meas dc vmax max v(vbg)
.meas dc vmin min v(vbg)
.meas dc v25  find v(vbg) at=25
.meas dc ppm param='(vmax-vmin)/(160*v25)*1e6'
.end
