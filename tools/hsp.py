"""Helpers for Windows HSPICE output: .lis checks, .print tables, .mt*/.ms*/.ma* measurement files."""
import glob
import json
import os
import re
import sys

import numpy as np

SUFFIX = {'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'm': 1e-3, 'k': 1e3,
          'x': 1e6, 'g': 1e9, 't': 1e12, 'a': 1e-18}
_num = re.compile(r'^([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)([a-zA-Z]*)$')


def num(tok):
    tok = tok.strip()
    m = _num.match(tok)
    if not m:
        raise ValueError(tok)
    v = float(m.group(1))
    s = m.group(2).lower()
    if s.startswith('meg'):
        return v * 1e6
    if s and s[0] in SUFFIX:
        return v * SUFFIX[s[0]]
    return v


def find_lis(run):
    l = glob.glob(os.path.join(run, '*.lis'))
    return l[0] if l else None


def lis_check(run):
    """Return dict with errors, warnings, concluded flag and a few lines of context."""
    lis = find_lis(run)
    res = {'lis': lis, 'errors': [], 'warnings': [], 'concluded': False, 'aborted': False}
    if not lis:
        res['errors'].append('no .lis file')
        return res
    with open(lis, errors='replace') as f:
        lines = f.readlines()
    for i, ln in enumerate(lines):
        low = ln.lower()
        if '**error**' in low or low.strip().startswith('error') or 'error:' in low:
            res['errors'].append(ln.rstrip())
        elif '**warning**' in low or 'warning:' in low:
            res['warnings'].append(ln.rstrip())
        if 'job concluded' in low:
            res['concluded'] = True
        if 'job aborted' in low or 'run aborted' in low:
            res['aborted'] = True
    return res


def read_prints(lis):
    """Parse .print blocks (between lines 'x' and 'y') in a .lis file.
    Returns list of (header_lines, ndarray)."""
    out = []
    with open(lis, errors='replace') as f:
        lines = f.readlines()
    i = 0
    n = len(lines)
    while i < n:
        if lines[i].strip() == 'x':
            # header: following non-empty lines until data begins
            j = i + 1
            hdr = []
            data = []
            while j < n and lines[j].strip() == '':
                j += 1
            while j < n:
                s = lines[j].strip()
                if s == 'y':
                    break
                if s == '':
                    j += 1
                    continue
                toks = s.split()
                try:
                    vals = [num(t) for t in toks]
                    data.append(vals)
                except ValueError:
                    if not data:
                        hdr.append(lines[j].rstrip())
                j += 1
            if data:
                w = max(len(r) for r in data)
                data = [r for r in data if len(r) == w]
                out.append((hdr, np.array(data)))
            i = j + 1
        else:
            i += 1
    return out


def tables(lis, nvars):
    """HSPICE splits a .print with >4 outputs into several blocks.  Merge consecutive
    blocks until each table holds `nvars` output columns (plus the sweep column)."""
    blocks = read_prints(lis)
    out = []
    cur = None
    for hdr, d in blocks:
        if cur is None:
            cur = d.copy()
        else:
            cur = np.hstack([cur, d[:, 1:]])
        if cur.shape[1] - 1 >= nvars:
            out.append(cur)
            cur = None
    return out


def read_meas(path):
    """Read an HSPICE measurement file (.mt0/.ms0/.ma0...). Returns list of dict rows."""
    with open(path, errors='replace') as f:
        txt = f.read().splitlines()
    k = 0
    while k < len(txt) and not txt[k].startswith('.TITLE'):
        k += 1
    k += 1
    toks = ' '.join(txt[k:]).split()
    # names end at token 'alter#'
    try:
        a = toks.index('alter#')
    except ValueError:
        return []
    names = toks[:a + 1]
    vals = toks[a + 1:]
    rows = []
    nn = len(names)
    for r in range(len(vals) // nn):
        row = {}
        for c in range(nn):
            t = vals[r * nn + c]
            try:
                row[names[c]] = float(t)
            except ValueError:
                row[names[c]] = float('nan') if t.lower() == 'failed' else t
        rows.append(row)
    return rows


def all_meas(run):
    res = {}
    for p in sorted(glob.glob(os.path.join(run, '*.m[tsa][0-9]*'))):
        res[os.path.basename(p)] = read_meas(p)
    return res


def strip_lis(run):
    """Remove .print data blocks from the .lis (keep header, errors, op, summary)."""
    lis = find_lis(run)
    if not lis:
        return
    with open(lis, errors='replace') as f:
        lines = f.readlines()
    out = []
    skip = False
    for ln in lines:
        s = ln.strip()
        if s == 'x' and not skip:
            skip = True
            out.append('  [print table removed after analysis]\n')
            continue
        if skip:
            if s == 'y':
                skip = False
            continue
        out.append(ln)
    with open(lis, 'w') as f:
        f.writelines(out)


if __name__ == '__main__':
    r = sys.argv[1]
    print(json.dumps(lis_check(r), indent=1))


def op_mosfets(lis):
    """Parse the '**** mosfets' operating-point tables of a .lis.
    Returns a list (one per .op / .alter) of {element: {field: value}}."""
    with open(lis, errors='replace') as f:
        lines = f.readlines()
    res = []
    cur = None
    names = None
    for ln in lines:
        s = ln.rstrip('\n')
        if s.strip().startswith('**** mosfets'):
            cur = {}
            res.append(cur)
            names = None
            continue
        if cur is None:
            continue
        toks = s.split()
        if not toks:
            continue
        if toks[0] == 'element':
            names = [t.split(':', 1)[-1] for t in toks[1:]]
            for n in names:
                cur.setdefault(n, {})
            continue
        if names is None:
            continue
        if toks[0].startswith('****') or toks[0].startswith('***'):
            cur = None
            names = None
            continue
        key = toks[0]
        vals = toks[1:]
        if len(vals) == len(names):
            for n, v in zip(names, vals):
                try:
                    cur[n][key] = float(v)
                except ValueError:
                    cur[n][key] = v
    return res
