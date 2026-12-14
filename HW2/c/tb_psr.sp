* HW2(c): PSR, 1 V AC on Vin (bandgap and bias see the ripple too), IL 1m / 200m, ESR 0.1 ohm
.lib '../../models/cic018.l' TT
.include 'ldo_sys.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param il=1m
vin vin 0 dc 3.3 ac 1
x1 vin vout tap tap 0 ldo_sys
iload vout 0 'il'
cout vout ce 4.7u
resr ce 0 0.1
.ac dec 40 1 100meg sweep il poi 2 1m 200m
.meas ac psr1k   find vdb(vout) at=1k
.meas ac psr100k find vdb(vout) at=100k
.meas ac psr1meg find vdb(vout) at=1meg
.print ac vdb(vout)
.end
