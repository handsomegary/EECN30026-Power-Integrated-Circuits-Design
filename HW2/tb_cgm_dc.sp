* HW2(a) : constant-gm, current vs VDD (2.7-3.6 V) at 25 C ; op table at 3.3 V
.lib '../models/cic018.l' TT
.include 'cgm.inc'
.option ingold=2 numdgt=7 post=0
.temp 25
.param vddv=3.3
vdd vdd 0 'vddv'
x1 vdd 0 pg ng cgm
* output mirrors (handout dashed box): IPB1/IPB2 sourced, INB1/INB2 sunk, into 1.2 V test loads
mpb1 ipb1 pg vdd vdd P_33 w=2u l=5u
vpb1 ipb1 0 1.2
mnb1 inb1 ng 0 0 N_33 w=2u l=5u
vnb1 vdd inb1 dc 2.1
.op
.dc vddv 2.0 3.6 0.01
.print dc i(x1.mn2) i(x1.mn1) i(x1.mp1) i(x1.mp2) i(vpb1) i(vnb1) i(vdd)
.meas dc in2_27 find i(x1.mn2) at=2.7
.meas dc in2_33 find i(x1.mn2) at=3.3
.meas dc in2_36 find i(x1.mn2) at=3.6
.meas dc ipb_33 find i(vpb1) at=3.3
.meas dc inb_33 find i(vnb1) at=3.3
.meas dc idd_33 find i(vdd) at=3.3
.meas dc vs1_33 find v(x1.s1) at=3.3
.meas dc in1_33 find i(x1.mn1) at=3.3
.meas dc rs_ohm param='vs1_33/in1_33'
.meas dc lr_ppm param='(in2_36-in2_27)/0.9/in2_33*1e6'
.end
