"""HW3 Part II: write the test benches for the four converters (conventional / EPP x Type III / Type I).
track : reference tracking, VOUT 1.2 V -> 1.6 V -> 1.2 V (dvs step at T0 and T0 + 400 us), Vin = 3.3 V, 12 ohm load
load  : load step 100 -> 500 -> 100 mA (T0, T0 + 250 us) at VOUT = 1.2 V, then line step Vin 3.3 -> 4.3 V (T0 + 500 us, 5 us edge)
T0 = 400 us (Type III) or 800 us (Type I: the gm-C integrator slews slowly during start-up).
Run each file from the p2 folder (relative includes)."""
import os

HEAD = """* HW3 Part II : {title} -- {name} ({desc})
.lib '../../models/cic018.l' TT
.include '../../HW2/cgm.inc'
.include '../../HW2/bgr.inc'
.include '../cells.inc'
.include '../part2.inc'
.option ingold=2 numdgt=7 post=0 runlvl=5 method=gear
.temp 25
x1 vin lx vout 0 dvs {name}
lo  lx  nl 4.7u
rdcr nl vout 0.15
resr vout nc 30m
co  nc 0 47u
rl vout 0 12
"""
TRACK = """vin vin 0 pwl(0 0 10u 3.3)
vdvs dvs 0 pwl(0 0 {a}u 0 {a}.1u 3.3 {b}u 3.3 {b}.1u 0)
.tran 5n {e}u
.print tran v(vout) v(x1.vref) v(x1.vc) i(lo)
.meas tran v12 avg v(vout) from={a0}u to={a}u
.meas tran v16 avg v(vout) from={b0}u to={b}u
.meas tran v12b avg v(vout) from={e0}u to={e}u
.meas tran vmx max v(vout) from={a}u to={b}u
.meas tran vmn min v(vout) from={b}u to={e}u
"""
LOAD = """vin vin 0 pwl(0 0 10u 3.3 {c}u 3.3 {c5}u 4.3)
vdvs dvs 0 0
istep vout 0 pwl(0 0 {a}u 0 {a}.1u 0.4 {b}u 0.4 {b}.1u 0)
.tran 5n {e}u
.print tran v(vout) v(x1.vc) i(lo) i(istep)
.meas tran v1 avg v(vout) from={a0}u to={a}u
.meas tran vmn min v(vout) from={a}u to={b}u
.meas tran v5 avg v(vout) from={b0}u to={b}u
.meas tran vmx max v(vout) from={b}u to={c}u
.meas tran v1b avg v(vout) from={c0}u to={c}u
.meas tran vlmx max v(vout) from={c}u to={e}u
.meas tran v43 avg v(vout) from={e0}u to={e}u
"""
VARIANTS = [('bk2_c3', 'conventional ramp, Type III', 400), ('bk2_c1', 'conventional ramp, Type I', 800),
            ('bk2_e3', 'EPP, Type III', 400), ('bk2_e1', 'EPP, Type I', 800)]


def times(t0, test):
    if test == 'track':
        a, b, e = t0, t0 + 400, t0 + 800
        return dict(a=a, b=b, e=e, a0=a - 30, b0=b - 30, e0=e - 30)
    a, b, c, e = t0, t0 + 250, t0 + 500, t0 + 800
    return dict(a=a, b=b, c=c, c5=c + 5, e=e, a0=a - 30, b0=b - 30, c0=c - 30, e0=e - 30)


here = os.path.dirname(os.path.abspath(__file__))
if __name__ == '__main__':
    for test, body, title in (('track', TRACK, 'reference tracking 1.2 V -> 1.6 V -> 1.2 V'),
                              ('load', LOAD, 'load step 100 -> 500 -> 100 mA, line step 3.3 -> 4.3 V')):
        for name, desc, t0 in VARIANTS:
            fn = os.path.join(here, 'p2', 'tb_%s_%s.sp' % (test, name[4:]))
            with open(fn, 'w', newline='\n') as f:
                f.write(HEAD.format(title=title, name=name, desc=desc) + body.format(**times(t0, test)) + '.end\n')
            print(os.path.relpath(fn, here))
