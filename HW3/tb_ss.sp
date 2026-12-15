* HW3 Part I : start-up and steady state at Iload = 100 mA (12 ohm), Vin = 3.3 / 2.7 / 4.3 V
*   Vout, ripple, switching frequency, efficiency (total input current incl. controller)
.lib '../models/cic018.l' TT
.include '../HW2/cgm.inc'
.include '../HW2/bgr.inc'
.include 'cells.inc'
.include 'buck.inc'
.option ingold=2 numdgt=7 post=0 runlvl=5 method=gear
.temp 25
.param vinv=3.3 rload=12
vin vin 0 pwl(0 0 10u 'vinv')
x1 vin lx vout 0 buck
lo  lx  nl 4.7u
rdcr nl vout 0.15
resr vout nc 30m
co  nc 0 47u
rl vout 0 'rload'
.tran 5n 300u
.print tran v(vout) i(lo) v(lx) v(x1.vc)
.print tran v(x1.ramp) v(x1.vref) i(vin)
.meas tran vavg avg v(vout) from=260u to=300u
.meas tran vpp  pp  v(vout) from=280u to=300u
.meas tran iin  avg i(vin) from=260u to=300u
.meas tran iout avg i(rl) from=260u to=300u
.meas tran pin  param='-iin*vinv'
.meas tran pout avg p(rl) from=260u to=300u
.meas tran eff  param='pout/pin'
.meas tran tper trig v(lx) val='vinv/2' td=270u rise=1 targ v(lx) val='vinv/2' td=270u rise=21
.meas tran fsw param='20/tper'
.meas tran ilpp pp i(lo) from=280u to=300u
.alter
.param vinv=2.7
.alter
.param vinv=4.3
.end
