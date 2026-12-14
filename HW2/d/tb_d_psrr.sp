* HW2(d): PSRR (no output capacitor), VDD = 3.3 V, 25 C
.lib '../../models/cic018.l' TT
.include 'bgd.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18
.temp 25
vdd vdd 0 dc 3.3 ac 1
x1 vdd 0 vref bgd
.ac dec 20 1 100meg
.print ac vdb(vref)
.meas ac psrr10  find par('-vdb(vref)') at=10
.meas ac psrr1k  find par('-vdb(vref)') at=1k
.meas ac psrr1m  find par('-vdb(vref)') at=1meg
.meas ac psrrmin min par('-vdb(vref)') from=1 to=100meg
.end
