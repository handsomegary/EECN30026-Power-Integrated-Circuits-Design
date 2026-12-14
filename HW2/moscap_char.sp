* HW2(b): accumulation-mode PMOS capacitor (gate high, well + S/D low) -> capacitance vs size
.lib '../models/cic018.l' TT
.option ingold=2 numdgt=7 post=0
.temp 25
.param wl=14u
vg g 0 dc 1.35 ac 1
vb b 0 0.66
mc b g b b P_33 w='wl' l='wl'
.ac dec 1 1k 1k sweep wl poi 3 10u 14u 20u
.meas ac cg find par('-ii(vg)/(2*3.14159265*1e3)') at=1k
.alter
.temp -40
.alter
.temp 120
.end
