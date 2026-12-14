* HW2(b): bandgap loop gain, loop broken between OP output (o1) and the M6 gate (L = 1G / C = 1G)
*   loop gain T = -v(o1)/v(acin) ; reported as vdb(o1) and phase vp(o1) (starts at 180 deg)
.lib '../models/cic018.l' TT
.include 'cgm.inc'
.include 'bgr_lb.inc'
.option ingold=2 numdgt=7 post=0
.param vddv=3.3
.temp 25
vdd vdd 0 'vddv'
vac acin 0 dc 0 ac 1
x1 vdd 0 vbg pg ng acin bgr_lb
.ac dec 40 1 1g sweep temp poi 3 -40 25 120
.meas ac dcgain find vdb(x1.o1) at=1
.meas ac ugf when vdb(x1.o1)=0
.meas ac pm find vp(x1.o1) at=ugf
.print ac vdb(x1.o1) vp(x1.o1)
.alter
.param vddv=2.7
.alter
.param vddv=3.6
.end
