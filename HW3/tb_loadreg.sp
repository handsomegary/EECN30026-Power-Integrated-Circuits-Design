* HW3 Part I : load regulation, staircase 100 -> 200 -> 300 -> 400 -> 500 mA (80 us per step), Vin = 3.3 / 2.7 / 4.3 V
*   Vout of each step is averaged over whole switching cycles in analyze_hw3.py ; efficiency per load from Pin/Pout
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
istep vout 0 pwl(0 0 250u 0 250.1u 0.1 330u 0.1 330.1u 0.2 410u 0.2 410.1u 0.3 490u 0.3 490.1u 0.4)
.tran 5n 570u
.print tran v(vout) v(lx) i(vin) i(lo)
.print tran i(rl) i(istep)
.meas tran v1 avg v(vout) from=210u to=250u
.meas tran v5 avg v(vout) from=530u to=570u
.meas tran loadreg param='(v1-v5)/0.4'
.alter
.param vinv=2.7
.alter
.param vinv=4.3
.end
