* HW2(d): loop gain of loop 2 (OP2 unity-gain buffer), break at OP2 feedback gate, L = 1e13 / C = 1G
.lib '../../models/cic018.l' TT
.include 'bgd_lb2.inc'
.option ingold=2 numdgt=7 post=0 gmindc=1e-18 gmin=1e-18
.temp 25
.param p_cg=45u p_cm=4 p_c2=5u
vdd vdd 0 3.3
vac acin 0 dc 0 ac 1
x1 vdd 0 vref acin bgd_lb2 bd_cg='p_cg' bd_cgm='p_cm' bd_c2='p_c2'
.ac dec 40 0.01 10meg sweep temp poi 3 -40 25 120
.meas ac dcgain find vdb(x1.p2) at=0.01
.meas ac ugf when vdb(x1.p2)=0
.meas ac pm find vp(x1.p2) at=ugf
.print ac vdb(x1.p2) vp(x1.p2)
.alter
.param p_cg=45u p_cm=2 p_c2=5u
.end
