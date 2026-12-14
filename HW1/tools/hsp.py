"""Small readers for HSPICE ASCII outputs (post=2: .tr0/.ac0/.sw0) and measure files (.mt0/.ma0/.ms0)."""
import re
import glob
import os
import numpy as np

_NUM = re.compile(r'[-+]?\d*\.\d+E[-+]\d\d')
_END = 1e30


def read_post2(path):
    """Return list of sweep blocks: each {'sweep': value or None, 'data': {name: array}}.
    Plain v(...)/i(...) outputs of AC analyses are complex; derived ones (vdb, vp, ...) are real."""
    txt = open(path, 'r', errors='replace').read()
    head, body = txt.split('$&%#', 1)
    lines = head.splitlines()
    line3 = lines[2] if len(lines) > 2 else ''
    toks = ' '.join(lines[3:]).split()
    # leading integer type codes, then independent variable name, then output names
    i = 0
    codes = []
    while i < len(toks) and re.fullmatch(r'\d+', toks[i]):
        codes.append(int(toks[i]))
        i += 1
    names = [t + ')' if ('(' in t and not t.endswith(')')) else t for t in toks[i:]]
    # 3rd 4-char field of line 1 = number of sweep-name tokens appended after the outputs
    try:
        nswn = int(lines[0][8:12])
    except ValueError:
        nswn = 0
    sweepnames = names[len(names) - nswn:] if nswn else []
    if nswn:
        names = names[:len(names) - nswn]
    indep = names[0]
    outs = names[1:]
    is_ac = codes and codes[0] == 2
    widths = []
    for n in outs:
        nl = n.lower()
        cplx = is_ac and (nl.startswith('v(') or nl.startswith('i(') or nl.startswith('i1(') or nl.startswith('i2('))
        widths.append(2 if cplx else 1)
    per = 1 + sum(widths)
    nums = np.array([float(x) for x in _NUM.findall(body)])
    ends_all = np.where(nums >= _END * 0.99)[0]
    # a data= sweep lists the data-set name too, which carries no value: try both counts
    nvals = 0
    for cand in ([nswn, nswn - 1] if nswn else [0]):
        ok, p = True, 0
        for e in ends_all:
            if (e - p - cand) % per != 0 or e - p - cand <= 0:
                ok = False
                break
            p = e + 1
        if ok:
            nvals = cand
            break
    vnames = sweepnames[len(sweepnames) - nvals:] if nvals else []
    blocks = []
    p = 0
    for e in ends_all:
        sw = {re.sub(r'^\d+:', '', n.lower()): v for n, v in zip(vnames, nums[p:p + nvals])}
        seg = nums[p + nvals:e]
        p = e + 1
        npts = len(seg) // per
        seg = seg[:npts * per].reshape(npts, per)
        d = {indep.lower(): seg[:, 0]}
        c = 1
        for n, w in zip(outs, widths):
            d[n.lower()] = seg[:, c] + 1j * seg[:, c + 1] if w == 2 else seg[:, c]
            c += w
        blocks.append({'sweep': sw, 'data': d})
    return blocks


def read_measure(path):
    """Read .mt0/.ma0/.ms0: returns list of dicts (one per alter/sweep row)."""
    lines = open(path, 'r', errors='replace').read().splitlines()
    # skip $DATA1 and .TITLE lines
    lines = [l for l in lines if not l.startswith('$') and not l.startswith('.TITLE')]
    toks = ' '.join(lines).split()
    # names are non-numeric tokens until 'alter#', then values
    names = []
    i = 0
    while i < len(toks):
        names.append(toks[i])
        i += 1
        if toks[i - 1].lower() == 'alter#':
            break
    vals = toks[i:]
    rows = []
    n = len(names)
    for k in range(0, len(vals) - n + 1, n):
        row = {}
        for nm, v in zip(names, vals[k:k + n]):
            try:
                row[nm.lower()] = float(v)
            except ValueError:
                row[nm.lower()] = float('nan')
        rows.append(row)
    return rows


def latest_run(results_dir, tag):
    """Latest run_<yyyymmdd>_<hhmmss>_<ms>_<tag> folder; the tag must match exactly."""
    pat = re.compile(r'run_\d{8}_\d{6}_\d{3}_' + re.escape(tag) + r'$')
    runs = sorted(r for r in glob.glob(os.path.join(results_dir, 'run_*')) if pat.search(os.path.basename(r)))
    return runs[-1] if runs else None


def lis_check(lis_path):
    """Return (errors, warnings) lines from a .lis."""
    errs, warns = [], []
    for l in open(lis_path, 'r', errors='replace'):
        if '**error**' in l or 'job aborted' in l:
            errs.append(l.strip())
        elif '**warning**' in l:
            warns.append(l.strip())
    return errs, warns
