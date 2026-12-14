* HW2(c) check: is the lower PM at ESR 5 mOhm / 200 mA caused by the MOS Miller cap? same system with the ideal 2 pF CM
.lib '../../models/cic018.l' TT
.include 'ldo_sys.inc'
.include 'chk_ldo_sys_idealcm.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param il=200m resr=0.005
vin vin 0 3.3
x1 vin vout tap fb 0 ldo_sys
lbrk tap fb 1g
cbrk fb acs 1g
vac acs 0 dc 0 ac 1
iload vout 0 'il'
cout vout ce 4.7u
rr ce 0 'resr'
x2 vin vout2 tap2 fb2 0 ldo_sys_idealcm
lbrk2 tap2 fb2 1g
cbrk2 fb2 acs 1g
iload2 vout2 0 'il'
cout2 vout2 ce2 4.7u
rr2 ce2 0 'resr'
.op
.ac dec 20 0.1 1g
.meas ac ugf_mos when vdb(tap)=0
.meas ac pm_mos find vp(tap) at=ugf_mos
.meas ac ugf_id when vdb(tap2)=0
.meas ac pm_id find vp(tap2) at=ugf_id
.end
