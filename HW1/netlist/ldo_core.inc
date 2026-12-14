* =====================================================================
* HW1 Part 1 : conventional LDO (dominant pole at VOUT), CIC 0.18um 3.3V devices
*   EA      : NMOS-input 5T OTA (MN1/MN2, PMOS mirror MP3/MP4, tail MN5)
*   buffer  : PMOS source follower MB (bias MPB from VIN) driving the power-MOS gate
*   power   : P_33 pass device MPS, w=50u l=0.35u, m=MPS_M fingers
*   divider : R1/R2 in rnhr1000 poly (non-ideal), VFB = VOUT*R2/(R1+R2)
*   bias    : one input reference current IB (1 uA nominal) sunk at node ib
*             EA tail = ntail*IB (100 uA), buffer = 4*nbuf*IB (400 uA)
* Ports: vin vss vref fbin fb vout ib
*   fbin = EA non-inverting input; fb = divider tap. Tie fbin=fb for closed loop,
*   or insert a 0 V source between them for .LSTB loop-gain analysis (tb_ac_slide.sp keeps the L=1G/C=1G break).
* =====================================================================
.subckt ldo_core vin vss vref fbin fb vout ib
+ mps_m=400 wps=50u lps=0.35u win=20u lin=0.5u wld=10u lld=1u
+ ntail=100 nbuf=100 wb=20u lb=0.35u mbm=4 cm=2p rlr1=301.3u rlr2=200u
* ---- bias: IB into diode MNB (ratio-mirrors set tail / buffer currents)
MNB   ib   ib   vss vss N_33 w=4u l=2u m=1
MN5   tail ib   vss vss N_33 w=4u l=2u m=ntail
MNBB  pbd  ib   vss vss N_33 w=4u l=2u m=nbuf
MPBD  pbd  pbd  vin vin P_33 w=32u l=1u m=1
MPB   vg   pbd  vin vin P_33 w=32u l=1u m=4
* ---- error amplifier (fbin on diode side = non-inverting w.r.t. vea)
MN1   d1   fbin tail vss N_33 w=win l=lin m=2
MN2   vea  vref tail vss N_33 w=win l=lin m=2
MP3   d1   d1   vin vin P_33 w=wld l=lld m=1
MP4   vea  d1   vin vin P_33 w=wld l=lld m=1
* ---- PMOS source-follower buffer (own n-well: bulk = source)
MB    vss  vea  vg  vg  P_33 w=wb l=lb m=mbm
* ---- power MOS
MPS   vout vg   vin vin P_33 w=wps l=lps m=mps_m
* ---- optional Miller capacitor VOUT -> EA output (0 = not used)
CM    vout vea  'cm+1e-18'
* ---- feedback divider, rnhr1000 poly resistors (n-well tied to vout side)
XR1   vout fb   vout rnhr1000 lr=rlr1 wr=2u
XR2   fb   vss  vout rnhr1000 lr=rlr2 wr=2u
.ends ldo_core
