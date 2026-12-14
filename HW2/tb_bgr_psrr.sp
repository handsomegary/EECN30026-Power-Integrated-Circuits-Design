* HW2(b) : PSRR (no output capacitor), VDD = 3.3 V + 1 V AC, 25 C
.lib '../models/cic018.l' TT
.include 'cgm.inc'
.include 'bgr.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
vdd vdd 0 dc 3.3 ac 1
x1 vdd 0 vbg pg ng bgr
.ac dec 40 1 100meg
.print ac vdb(vbg)
.meas ac psrr1k  find par('-vdb(vbg)') at=1k
.meas ac psrr1m  find par('-vdb(vbg)') at=1meg
.meas ac psrr10  find par('-vdb(vbg)') at=10
.meas ac psrrmin min par('-vdb(vbg)') from=1 to=100meg
.end
