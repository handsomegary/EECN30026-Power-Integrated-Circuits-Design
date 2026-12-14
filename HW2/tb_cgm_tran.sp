* HW2(a) : constant-gm, current of N2 under VDD steps (handout p.6):
* VDD 0 -> 3.3 V (0-20us), 2.7 V (40-60us), 3.3 V, 3.6 V (80-100us), 3.3 V ; edges 1 us
.lib '../models/cic018.l' TT
.include 'cgm.inc'
.option ingold=2 numdgt=7 post=0 runlvl=6
.temp 25
vdd vdd 0 pwl(0 0 20u 3.3 40u 3.3 41u 2.7 60u 2.7 61u 3.3 80u 3.3 81u 3.6 100u 3.6 101u 3.3 120u 3.3)
x1 vdd 0 pg ng cgm
.tran 5n 120u
.print tran v(vdd) i(x1.mn2) v(x1.pg) v(x1.ng)
.meas tran i33a avg i(x1.mn2) from=35u to=40u
.meas tran i27  avg i(x1.mn2) from=55u to=60u
.meas tran i33b avg i(x1.mn2) from=75u to=80u
.meas tran i36  avg i(x1.mn2) from=95u to=100u
.meas tran i33c avg i(x1.mn2) from=115u to=120u
.meas tran ion  when i(x1.mn2)='0.9*i33a' rise=1
.end
