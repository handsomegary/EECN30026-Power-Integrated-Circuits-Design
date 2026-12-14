* HW2(c): loop gain, break between divider tap and EA input (L = 1G / C = 1G), Cout 4.7 uF
*   IL 1m/200m/300m x ESR 5m/0.1/5 ohm at Vin 3.3 V, plus Vin 3.6 V at ESR 0.1 (same grid style as HW1)
.lib '../../models/cic018.l' TT
.include 'ldo_sys.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param vinp=3.3 il=1m resr=0.1
vin vin 0 'vinp'
x1 vin vout tap fb 0 ldo_sys
lbrk tap fb 1g
cbrk fb acs 1g
vac  acs 0 dc 0 ac 1
iload vout 0 'il'
cout vout ce 4.7u
rr ce 0 'resr'
.data pts il resr vinp
1m 0.1 3.3
200m 0.1 3.3
300m 0.1 3.3
1m 0.005 3.3
200m 0.005 3.3
300m 0.005 3.3
1m 5 3.3
200m 5 3.3
300m 5 3.3
1m 0.1 3.6
200m 0.1 3.6
.enddata
.ac dec 20 0.1 1g sweep data=pts
.meas ac dcgain find vdb(tap) at=1
.meas ac ugf when vdb(tap)=0
.meas ac pm  find vp(tap) at=ugf
.print ac vdb(tap) vp(tap)
.end
