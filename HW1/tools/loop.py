import sys, numpy as np, hsp
def loop_metrics(f, T):
    mag = 20*np.log10(np.abs(T))
    ph = np.unwrap(np.angle(T))*180/np.pi
    ph = ph - 360*np.round((ph[0]-180)/360)   # DC phase = 180 deg (negative feedback convention used in slides)
    g0 = mag[0]
    idx = np.where((mag[:-1] > 0) & (mag[1:] <= 0))[0]
    if len(idx) == 0:
        return g0, float('nan'), float('nan'), ph
    i = idx[0]
    fr = np.log10(f[i]) + (0 - mag[i])*(np.log10(f[i+1])-np.log10(f[i]))/(mag[i+1]-mag[i])
    ugf = 10**fr
    pm = np.interp(fr, np.log10(f[i:i+2]), ph[i:i+2])
    # gain margin: |T| where phase crosses 0
    return g0, ugf, pm, ph
if __name__ == '__main__':
    blocks = hsp.read_post2(sys.argv[1])
    labels = sys.argv[2].split(',') if len(sys.argv) > 2 else [str(i) for i in range(len(blocks))]
    for b, lab in zip(blocks, labels):
        d = b['data']; f = d['hertz']; T = d['v(fb)']
        g0, ugf, pm, ph = loop_metrics(f, T)
        print(f'{lab:>14s}  DC={g0:6.1f} dB  UGF={ugf/1e3:9.1f} kHz  PM={pm:6.1f} deg  minphase<UGF={ph[f<ugf].min() if ugf==ugf else float("nan"):6.1f}')


def lstb_metrics(f, db, ph):
    """Metrics from HSPICE .LSTB output (lstb(db), lstb(phase); phase starts at 180 deg).
    Returns DC gain, first 0 dB crossing, PM there, worst PM over all downward crossings, number of crossings."""
    f, db, ph = map(np.asarray, (f, db, ph))
    ph = np.degrees(np.unwrap(np.radians(ph)))
    ph = ph - 360 * np.round((ph[0] - 180) / 360)
    idx = np.where((db[:-1] > 0) & (db[1:] <= 0))[0]
    if len(idx) == 0:
        return float(db[0]), float('nan'), float('nan'), float('nan'), 0
    pms, ugfs = [], []
    for k in idx:
        fr = np.log10(f[k]) + (0 - db[k]) * (np.log10(f[k + 1]) - np.log10(f[k])) / (db[k + 1] - db[k])
        ugfs.append(10 ** fr); pms.append(float(np.interp(fr, np.log10(f[k:k + 2]), ph[k:k + 2])))
    return float(db[0]), float(ugfs[0]), pms[0], min(pms), int(len(np.where(np.diff(np.sign(db)) != 0)[0]))
