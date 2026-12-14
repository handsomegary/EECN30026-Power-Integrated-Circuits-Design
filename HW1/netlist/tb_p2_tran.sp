* HW1 Part 2: mode transitions LP->HP (HP_EN up 0.5 ms, LP_EN down 1.0 ms) and HP->LP (LP_EN up 1.5 ms, HP_EN down 3.0 ms; LP needs ~0.9 ms to pre-bias)
*   load 1 mA (the current both replicas are scaled for: 1.2V/30k x 25 = 1.2V/1.2k = 1 mA), Cout 0.1 uF
*   alter 1: replica path disabled (plain overlap handover); alter 2: no replica and no overlap (break-before-make)
.lib '../models/cic018.l' TT
.include 'hplp_module.inc'
.option post=2 probe nomod runlvl=6 accurate delmax=20n
.temp 25
.param il=1m cout=0.1u resr=0.01 ur=1 th1=0.5m tl1=1.0m tl2=1.5m th2=3.0m tr=100n
VIN  vin 0 3.3
VREF vref 0 1.2
VENH enh 0 pwl(0 0 th1 0 'th1+tr' 3.3 th2 3.3 'th2+tr' 0)
VENL enl 0 pwl(0 3.3 tl1 3.3 'tl1+tr' 0 tl2 0 'tl2+tr' 3.3)
XHP vin 0 vref vout enh enl fbh fbh hplp_mod ib=0.5u wp=50u mp=100 wr=50u mr=4 rrep=30k cc=200p rc=150k userep=ur
XLP vin 0 vref vout enl enh fbl fbl hplp_mod ib=100n wp=51u mp=4 wr=51u mr=4 rrep=1.2k cc=150p rc=1.5meg n17=20 userep=ur
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.tran 10n 4m
.probe tran v(vout) v(enh) v(enl) v(xhp.e) v(xlp.e) v(xhp.vrep) v(xlp.vrep) v(xhp.tr) v(xlp.tr) v(xhp.q) v(xlp.q) i(xhp.m1) i(xlp.m1) i(VIN)
.measure tran vo_lp1 avg v(vout) from=0.4m to=0.5m
.measure tran vmin_h1 min v(vout) from=0.5m to=1.5m
.measure tran vmax_h1 max v(vout) from=0.5m to=1.5m
.measure tran vo_hp avg v(vout) from=1.4m to=1.5m
.measure tran vmin_l2 min v(vout) from=1.5m to=4.0m
.measure tran vmax_l2 max v(vout) from=1.5m to=4.0m
.measure tran vo_lp2 avg v(vout) from=3.9m to=4.0m
.alter norep
.param ur=0
.alter nooverlap
.param ur=0 tl1=0.5m tl2=3.0m
.end
