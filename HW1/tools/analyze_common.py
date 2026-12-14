import os, glob
import hsp

HERE = os.path.dirname(os.path.abspath(__file__))
HW1 = os.path.dirname(HERE)
RES = os.path.join(HW1, 'results')
FIG = os.path.join(HW1, 'figs')
os.makedirs(FIG, exist_ok=True)


def run(tag):
    """Latest run folder for a tag; refuses to continue if its .lis has errors."""
    r = hsp.latest_run(RES, tag)
    if r is None:
        raise SystemExit('no run for ' + tag)
    lis = glob.glob(os.path.join(r, '*.lis'))[0]
    errs, warns = hsp.lis_check(lis)
    if errs:
        raise SystemExit('errors in ' + lis + ': ' + str(errs[:3]))
    return r


def one(r, ext):
    return glob.glob(os.path.join(r, '*.' + ext))[0]
