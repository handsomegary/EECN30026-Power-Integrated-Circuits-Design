* Design sweep (.LSTB): HP module compensation Cc {100,200,300 pF} x Rc {0..300 kohm} x load (LP disabled)
.lib '../models/cic018.l' TT
.include 'hplp_module.inc'
.option post=2 probe nomod
.temp 25
.param il=1m cout=0.1u resr=0.01 rcx=1m ccx=100p
VIN  vin 0 3.3
VREF vref 0 1.2
VENH enh 0 3.3
VENL enl 0 0
XHP vin 0 vref vout enh enl fbmh fbih hplp_mod ib=0.5u wp=50u mp=100 wr=50u mr=4 rrep=30k cc=ccx rc=rcx
XLP vin 0 vref vout enl enh fbml fbml hplp_mod ib=100n wp=51u mp=4 wr=51u mr=4 rrep=1.2k cc=100p rc=300k
VLB fbih fbmh 0
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.ac dec 40 0.001 100meg sweep data=pts
.data pts il rcx ccx
0.01m 1m 100p
0.1m 1m 100p
0.5m 1m 100p
1m 1m 100p
10m 1m 100p
100m 1m 100p
0.01m 100k 100p
0.1m 100k 100p
0.5m 100k 100p
1m 100k 100p
10m 100k 100p
100m 100k 100p
0.01m 150k 100p
0.1m 150k 100p
0.5m 150k 100p
1m 150k 100p
10m 150k 100p
100m 150k 100p
0.01m 200k 100p
0.1m 200k 100p
0.5m 200k 100p
1m 200k 100p
10m 200k 100p
100m 200k 100p
0.01m 300k 100p
0.1m 300k 100p
0.5m 300k 100p
1m 300k 100p
10m 300k 100p
100m 300k 100p
0.01m 1m 200p
0.1m 1m 200p
0.5m 1m 200p
1m 1m 200p
10m 1m 200p
100m 1m 200p
0.01m 100k 200p
0.1m 100k 200p
0.5m 100k 200p
1m 100k 200p
10m 100k 200p
100m 100k 200p
0.01m 150k 200p
0.1m 150k 200p
0.5m 150k 200p
1m 150k 200p
10m 150k 200p
100m 150k 200p
0.01m 200k 200p
0.1m 200k 200p
0.5m 200k 200p
1m 200k 200p
10m 200k 200p
100m 200k 200p
0.01m 300k 200p
0.1m 300k 200p
0.5m 300k 200p
1m 300k 200p
10m 300k 200p
100m 300k 200p
0.01m 1m 300p
0.1m 1m 300p
0.5m 1m 300p
1m 1m 300p
10m 1m 300p
100m 1m 300p
0.01m 100k 300p
0.1m 100k 300p
0.5m 100k 300p
1m 100k 300p
10m 100k 300p
100m 100k 300p
0.01m 150k 300p
0.1m 150k 300p
0.5m 150k 300p
1m 150k 300p
10m 150k 300p
100m 150k 300p
0.01m 200k 300p
0.1m 200k 300p
0.5m 200k 300p
1m 200k 300p
10m 200k 300p
100m 200k 300p
0.01m 300k 300p
0.1m 300k 300p
0.5m 300k 300p
1m 300k 300p
10m 300k 300p
100m 300k 300p
.enddata
.lstb mode=single vsource=VLB
.probe ac lstb(db) lstb(p)
.end
