* HW2(c): calibrate R1 (rnhr1000 length) for VOUT = 3.000 V with VREF = VBG, Vin 3.3 V, 1 mA, 25 C
.lib '../../models/cic018.l' TT
.include 'ldo_sys.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param p_rlr1=245u
vin vin 0 3.3
x1 vin vout tap tap 0 ldo_sys c_rlr1='p_rlr1'
rl vout 0 3k
.dc p_rlr1 235u 255u 0.5u
.print dc v(vout) v(x1.vbg) i(x1.mib)
.meas dc rcal when v(vout)=3.0
.end
