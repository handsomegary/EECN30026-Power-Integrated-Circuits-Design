* Design sweep (.LSTB): LP module compensation Cc {100,150 pF} x Rc {0.3..2 Mohm} x load (HP disabled), M17 x4 as before the 2 uA minimum load was added
.lib '../models/cic018.l' TT
.include 'hplp_module.inc'
.option post=2 probe nomod
.temp 25
.param il=1m cout=0.1u resr=0.01 rcx=1m ccx=100p
VIN  vin 0 3.3
VREF vref 0 1.2
VENH enh 0 0
VENL enl 0 3.3
XHP vin 0 vref vout enh enl fbmh fbmh hplp_mod ib=0.5u wp=50u mp=100 wr=50u mr=4 rrep=30k cc=100p rc=0
XLP vin 0 vref vout enl enh fbml fbil hplp_mod ib=100n wp=51u mp=4 wr=51u mr=4 rrep=1.2k cc=ccx rc=rcx
VLB fbil fbml 0
IL   vout 0 il
COUT vout ce cout
RESR ce 0 resr
.ac dec 40 0.001 100meg sweep data=pts
.data pts il rcx ccx
0.002m 300k 100p
0.01m 300k 100p
0.1m 300k 100p
1m 300k 100p
5m 300k 100p
10m 300k 100p
0.002m 600k 100p
0.01m 600k 100p
0.1m 600k 100p
1m 600k 100p
5m 600k 100p
10m 600k 100p
0.002m 1meg 100p
0.01m 1meg 100p
0.1m 1meg 100p
1m 1meg 100p
5m 1meg 100p
10m 1meg 100p
0.002m 1.5meg 100p
0.01m 1.5meg 100p
0.1m 1.5meg 100p
1m 1.5meg 100p
5m 1.5meg 100p
10m 1.5meg 100p
0.002m 2meg 100p
0.01m 2meg 100p
0.1m 2meg 100p
1m 2meg 100p
5m 2meg 100p
10m 2meg 100p
0.002m 300k 150p
0.01m 300k 150p
0.1m 300k 150p
1m 300k 150p
5m 300k 150p
10m 300k 150p
0.002m 600k 150p
0.01m 600k 150p
0.1m 600k 150p
1m 600k 150p
5m 600k 150p
10m 600k 150p
0.002m 1meg 150p
0.01m 1meg 150p
0.1m 1meg 150p
1m 1meg 150p
5m 1meg 150p
10m 1meg 150p
0.002m 1.5meg 150p
0.01m 1.5meg 150p
0.1m 1.5meg 150p
1m 1.5meg 150p
5m 1.5meg 150p
10m 1.5meg 150p
0.002m 2meg 150p
0.01m 2meg 150p
0.1m 2meg 150p
1m 2meg 150p
5m 2meg 150p
10m 2meg 150p
.enddata
.lstb mode=single vsource=VLB
.probe ac lstb(db) lstb(p)
.end
