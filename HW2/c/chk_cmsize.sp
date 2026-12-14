* HW2(c) check: PM at ESR 5 mOhm / 200 mA vs MOS Miller-cap size (16u / 20u / 24u square)
.lib '../../models/cic018.l' TT
.include 'ldo_sys.inc'
.include 'chk_ldo_20u.inc'
.include 'chk_ldo_16u.inc'
.include 'chk_ldo_24u.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param il=200m resr=0.005
vin vin 0 3.3
* each LDO copy has its own bandgap/bias (a shared VBG node couples the three AC loop breaks)
xbg1 vin 0 vbg1 pg1 ng1 bgr
xbg2 vin 0 vbg2 pg2 ng2 bgr
xbg3 vin 0 vbg3 pg3 ng3 bgr
mib1 ib1 pg1 vin vin P_33 w=2u l=5u
mib2 ib2 pg2 vin vin P_33 w=2u l=5u
mib3 ib3 pg3 vin vin P_33 w=2u l=5u
vac acs 0 dc 0 ac 1
xa vin 0 vbg1 fa ta va ib1 ldo_core_hw2c_20u rlr1=244.2u
xb vin 0 vbg2 fb tb vb ib2 ldo_core_hw2c_16u rlr1=244.2u
xc vin 0 vbg3 fc tc vc ib3 ldo_core_hw2c_24u rlr1=244.2u
la ta fa 1g
ca fa acs 1g
lb tb fb 1g
cb fb acs 1g
lc tc fc 1g
cc fc acs 1g
ila va 0 'il'
ilb vb 0 'il'
ilc vc 0 'il'
coa va ea 4.7u
rea ea 0 'resr'
cob vb eb 4.7u
reb eb 0 'resr'
coc vc ec 4.7u
rec ec 0 'resr'
.ac dec 20 0.1 1g
.meas ac u20 when vdb(ta)=0
.meas ac p20 find vp(ta) at=u20
.meas ac u16 when vdb(tb)=0
.meas ac p16 find vp(tb) at=u16
.meas ac u24 when vdb(tc)=0
.meas ac p24 find vp(tc) at=u24
.end
