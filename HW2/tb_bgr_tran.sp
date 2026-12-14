* HW2(b) : VBG under VDD steps (handout p.7): 0->3.3 V (0-20us), 2.7 V (40-60us), 3.3 V, 3.6 V (80-100us), 3.3 V
.lib '../models/cic018.l' TT
.include 'cgm.inc'
.include 'bgr.inc'
.option ingold=2 numdgt=7 post=0 runlvl=6
.temp 25
vdd vdd 0 pwl(0 0 20u 3.3 40u 3.3 41u 2.7 60u 2.7 61u 3.3 80u 3.3 81u 3.6 100u 3.6 101u 3.3 140u 3.3)
x1 vdd 0 vbg pg ng bgr
.tran 5n 140u
.print tran v(vdd) v(vbg) i(x1.xcgm.mn2)
.meas tran v33a avg v(vbg) from=35u to=40u
.meas tran v27  avg v(vbg) from=55u to=60u
.meas tran v33b avg v(vbg) from=75u to=80u
.meas tran v36  avg v(vbg) from=95u to=100u
.meas tran v33c avg v(vbg) from=135u to=140u
.meas tran tset99 when v(vbg)='0.99*v33a' rise=1
.end
