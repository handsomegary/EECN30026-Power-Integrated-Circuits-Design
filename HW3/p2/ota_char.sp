* HW3 Part II : OTA (cells.inc ota) characterisation: gm (AC, output shorted by a 0 V source to 0.5 V) and DC gain / output current range
.lib '../../models/cic018.l' TT
.include '../../HW2/cgm.inc'
.include '../../HW2/bgr.inc'
.include '../cells.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
vdd vdd 0 3.3
xbg vdd 0 vbg pg ng bgr
vp inp 0 0.4 ac 1
vn inn 0 0.4
xo inp inn vo vdd 0 pg ota
vo vo 0 0.5
.ac dec 5 10 1meg
.meas ac gm find ir(vo) at=100
* i(vo) = current from the OTA output into the 0 V source: gm > 0 and iout_hi > 0 for the correct polarity
.meas dc iout_hi find i(vo) at=0.5
.meas dc iout_lo find i(vo) at=0.3
.dc vp 0.3 0.5 1m
.print dc i(vo)
.end
