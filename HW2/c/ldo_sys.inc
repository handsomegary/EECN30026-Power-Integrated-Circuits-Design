* ============================================================
* HW2(c) : HW1 LDO (HW1/netlist/ldo_core.inc, copied as ldo_core_hw2c with a MOS Miller cap)
*          biased by the constant-gm circuit of HW2(a) and referenced to the bandgap of HW2(b).
*   VREF = VBG (1.354 V instead of the ideal 1.2 V)  -> R1 retuned (c_rlr1) so that VOUT = 3.000 V at 1 mA
*   IB   = 1.06 uA sourced by a PMOS mirror of the constant-gm PMOS line (replaces the ideal 1 uA source)
* Pins: vin vout tap fb vss
*   tap = divider tap (ldo fb), fb = EA input (ldo fbin): tie together, or insert the loop break.
* ============================================================
.include 'ldo_core_hw2c.inc'
.include '../cgm.inc'
.include '../bgr.inc'
.subckt ldo_sys vin vout tap fb vss
+ c_rlr1=244.2u
xbg  vin vss vbg pg ng bgr
mib  ib  pg  vin vin P_33 w=2u l=5u
xldo vin vss vbg fb tap vout ib ldo_core_hw2c rlr1='c_rlr1'
.ends ldo_sys
