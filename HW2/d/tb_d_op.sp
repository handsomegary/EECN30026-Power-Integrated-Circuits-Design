* HW2(d): operating point (3.3 V, 25 C) and quick temperature / VDD sweep
.lib '../../models/cic018.l' TT
.include 'bgd.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18
.temp 25
.param vddv=3.3
vdd vdd 0 'vddv'
x1 vdd 0 vref bgd
.op
.dc temp -40 120 10 sweep vddv poi 2 2.7 3.6
.print dc v(vref) v(x1.x) v(x1.y) v(x1.p1) v(x1.p2) v(x1.gt)
.print dc i(vdd) ie(x1.q1) ib(x1.q1) i(x1.ml2)
.end
