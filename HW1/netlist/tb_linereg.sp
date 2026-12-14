* HW1 LDO line regulation and dropout: VIN 2.7..4.3 at IL = 1m/200m/300m
.lib '../models/cic018.l' TT
.include 'ldo_core.inc'
.option post=2 probe nomod
.temp 25
.param vinp=3.3 il=1m resr=0.1 cout=4.7u
VIN  vin 0 vinp
VREF vref 0 1.2
IB   vin ib 1u
X1   vin 0 vref fb fb vout ib ldo_core
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.dc VIN 2.7 4.3 2m sweep il poi 3 1m 200m 300m
.probe dc v(vout) v(x1.vg) v(x1.vea) i(vin)
.measure dc vo_33 find v(vout) at=3.3
.measure dc vo_43 find v(vout) at=4.3
.measure dc vo_36 find v(vout) at=3.6
.measure dc lnr_33_43 param='(vo_43-vo_33)/1.0*1e3'
.measure dc lnr_33_36 param='(vo_36-vo_33)/0.3*1e3'
.measure dc vin_do when v(vout)='vo_43-0.03' rise=1
.measure dc vo_do find v(vout) when v(vout)='vo_43-0.03' rise=1
.measure dc vdropout param='(vin_do-vo_do)*1e3'
.end
