* HW3 : cmim (cells.inc) check, split into <= 10 pF plates: AC impedance of 0.8p, 25.5p, 151p at 1 MHz
.lib '../models/cic018.l' TT
.include 'cells.inc'
.option ingold=2 numdgt=7 post=0
v1 a 0 0 ac 1
xc1 a 0 cmim cval=0.8p
v2 b 0 0 ac 1
xc2 b 0 cmim cval=25.5p
v3 c 0 0 ac 1
xc3 c 0 cmim cval=151p
.ac dec 1 1meg 1meg
.meas ac c1 find par('ii(v1)/(-6.2831853e6)') at=1meg
.meas ac c2 find par('ii(v2)/(-6.2831853e6)') at=1meg
.meas ac c3 find par('ii(v3)/(-6.2831853e6)') at=1meg
.end
