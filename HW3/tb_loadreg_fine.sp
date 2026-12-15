* HW3 Part I : load regulation, long-window run, Vin = 3.3 V
*   100 -> 300 -> 500 mA, 200 us per level ; Vout averaged 100 ... 200 us after each step (whole cycles, analyze_hw3.py)
.lib '../models/cic018.l' TT
.include '../HW2/cgm.inc'
.include '../HW2/bgr.inc'
.include 'cells.inc'
.include 'buck.inc'
.option ingold=2 numdgt=7 post=0 runlvl=5 method=gear
.temp 25
.param vinv=3.3
vin vin 0 pwl(0 0 10u 'vinv')
x1 vin lx vout 0 buck
lo  lx  nl 4.7u
rdcr nl vout 0.15
resr vout nc 30m
co  nc 0 47u
rl vout 0 12
istep vout 0 pwl(0 0 450u 0 450.1u 0.2 650u 0.2 650.1u 0.4)
.tran 5n 850u
.print tran v(vout) v(lx) i(vin) i(lo)
.print tran i(rl) i(istep)
.meas tran v1 avg v(vout) from=350u to=450u
.meas tran v3 avg v(vout) from=550u to=650u
.meas tran v5 avg v(vout) from=750u to=850u
.meas tran loadreg param='(v1-v5)/0.4'
.end
