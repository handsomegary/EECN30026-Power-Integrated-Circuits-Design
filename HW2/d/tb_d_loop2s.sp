* HW2(d): loop 2 (break at the OP2 feedback gate) vs Miller capacitor size, -40 / 25 / 120 C
.lib '../../models/cic018.l' TT
.include 'bgd_lb2.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18
.temp 25
.param p_cg=10u p_cm=1
vdd vdd 0 3.3
vac acin 0 dc 0 ac 1
x1 vdd 0 vref acin bgd_lb2 bd_cg='p_cg' bd_cgm='p_cm'
.ac dec 40 0.01 10meg sweep temp poi 3 -40 25 120
.meas ac dcgain find vdb(x1.p2) at=0.01
.meas ac ugf when vdb(x1.p2)=0
.meas ac pm find vp(x1.p2) at=ugf
.alter
.param p_cg=20u p_cm=1
.alter
.param p_cg=30u p_cm=1
.alter
.param p_cg=30u p_cm=3
.end
