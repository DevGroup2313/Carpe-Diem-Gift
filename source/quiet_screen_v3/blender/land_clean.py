"""land_clean.py DIR [WINDOWS_DIR] : a finished render (DIR/channels.npz) made ready for the falls of land_falls.py -> DIR/clean.npz

26 December 2026. The pictures used to come out of land_water.py ('dry.npz'), which darkens the rock wherever its computed water ran: about
18 parts in 100 of the elven valley and 5 of Velaris. With real, filmed falls in other places those dark, upright stains would stand on the rock
for no reason (the owner's words of an earlier version: "there is a grey shadow that does not move"). So the pictures now come from the render
itself. Two things are done to it here:

  the lake's bed    where the scene shows it under the level at which the screen's own lake begins, it is the lake already, and mirrors what
                    stands over it, broken a little by its ripples (as in land_water.py; DIR/waters.json says how deep the bed lies);
  the windows       parts of the view rendered again (land_hidden.py with LAND_WINDOWS: WINDOWS_DIR/NAME/channels.npz and at.json), with a tree
                    more or a tree less, laid in with soft edges.

export it with land_export.py DIR/clean.npz ..., then land_falls.py set ..."""
import glob
import json
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter

EL_TOP, SPAN_AZ = 21.75, 90.0
COLOURS = ('Mr', 'Mg', 'Mb', 'Gr', 'Gg', 'Gb', 'Er', 'Eg', 'Eb')
SOFT = 14                    # points over which a window's edge passes into the picture


def windows(ch, folder):
    for f in sorted(glob.glob(os.path.join(folder, '*', 'at.json'))):
        at = json.load(open(f))
        (c0, c1), (r0, r1) = at['cols'], at['rows']
        w = np.load(os.path.join(os.path.dirname(f), 'channels.npz'))
        h, n = w['A'].shape
        c1, r1 = c0 + n, r0 + h
        ramp = lambda k: np.clip((np.minimum(np.arange(k), np.arange(k)[::-1]) + 0.5) / SOFT, 0, 1)
        m = np.minimum(ramp(h)[:, None], ramp(n)[None]).astype(np.float32)
        m = m * m * (3 - 2 * m)
        off = []
        for k in list(w.files):
            a, b = ch[k][r0:r1, c0:c1], w[k].astype(np.float32)
            if k == 'D':                                             # what stands nearer now than before: the new trees (N), which the falls go behind
                ch['N'][r0:r1, c0:c1] = np.maximum(ch['N'][r0:r1, c0:c1], gaussian_filter(np.clip((a - b - 0.0008) / 0.0010, 0, 1), 0.45) * (m > 0.02))
            if k == 'Mg':
                e = (m < 0.5) & (a > 1e-4)
                off = [float(np.median(b[e] / a[e]))]                # (the two must agree at the edge)
            ch[k][r0:r1, c0:c1] = np.where(m > 0.5, b, a) if k == 'D' else a * (1 - m) + b * m
        print('  window %s: %d x %d at %d, %d; its light at the edge %.3f of the picture\'s' % (os.path.basename(os.path.dirname(f)), n, h, c0, r0, off[0]))


def bed(ch, d):
    """as land_water.py lays it"""
    f = os.path.join(d, 'waters.json')
    js = json.load(open(f)) if os.path.exists(f) else {}
    if not js.get('bed'):
        return
    H, W = ch['A'].shape
    px = W / SPAN_AZ
    s_ = W / 4096.0
    e_ = EL_TOP - (np.arange(H) + 0.5) / px
    a_ = -SPAN_AZ / 2 + (np.arange(W) + 0.5) / px
    cam = js.get('cam', 0.42)
    D = np.where(ch['A'] > 0.35, ch['D'] * 1000.0, 1e6)
    pool = np.zeros((H, W), bool)
    for q in js.get('pools', ()):                                     # a river's own floor, seen from under the water's level: water there
        floor = (D > q['r'][0]) & (D < q['r'][1]) & (e_[:, None] < q['el']) & (a_[None, :] > q['az'][0]) & (a_[None, :] < q['az'][1])
        floor = maximum_filter(floor.astype(np.uint8), 3) > 0
        pool |= floor
        up = (e_ > q['el'] + 0.06) & (e_ < q['el'] + 0.40)
        free = (np.median(D[up], 0) > q['r'][0]) & (a_ > q['az'][0]) & (a_ < q['az'][1])
        for c in COLOURS:
            row = np.interp(np.arange(W), np.nonzero(free)[0], ch[c][up].mean(0)[free])
            ch[c] = np.where(floor, gaussian_filter(row, 8.0 * px / 22.75)[None, :], ch[c]).astype(np.float32)
        D = np.where(floor, np.minimum(q['far'], (cam - q['z']) / np.tan(np.radians(np.maximum(-e_, 1e-3)))[:, None]), D)
        ch['D'] = np.where(floor, D / 1000.0, ch['D']).astype(np.float32)
    z_ = cam + D * np.tan(np.radians(e_))[:, None]
    on = ((z_ < js['bed'] - 0.02) | pool) & (e_[:, None] < -0.42)
    first = np.where(on.any(0), on.argmax(0), H)
    first = np.minimum(first, np.round(gaussian_filter(first.astype(float), 3.0 * s_))).astype(int)
    i, j = np.nonzero(on & (np.arange(H)[:, None] >= first[None, :]))
    if not len(i):
        return
    rs = np.random.RandomState(9)
    waver = gaussian_filter(rs.standard_normal((H, W)), (0.5 * s_, 9.0 * s_))
    waver = waver / waver.std()
    j2 = np.clip(j + np.round(1.6 * s_ * waver[i, j]).astype(int), 0, W - 1)
    i2 = np.clip(2 * first[j] - i - 1 - np.round(0.8 * s_ * np.abs(waver[i, j])).astype(int), 0, H - 1)
    for c in COLOURS:
        v = gaussian_filter(ch[c], (0.8 * s_, 1.6 * s_))[i2, j2] * (0.80 + 0.10 * waver[i, j]).clip(0.55, 1.0)
        ch[c][i, j] = v
    ch['A'][i, j] = 1.0
    print('  the bed: %d points' % len(i))


if __name__ == '__main__':
    d = sys.argv[1]
    z = np.load(os.path.join(d, 'channels.npz'))
    ch = {k: z[k].astype(np.float32) for k in z.files}
    ch['N'] = np.zeros(ch['A'].shape, np.float32)
    before = float(np.percentile(ch['S'][ch['A'] > 0.5], 99.5))
    if len(sys.argv) > 2:
        windows(ch, sys.argv[2])
    bed(ch, d)
    ch['S'] = 0.2126 * ch['Mr'] + 0.7152 * ch['Mg'] + 0.0722 * ch['Mb']
    ch['A'] = np.clip(ch['A'], 0, 1)
    out = {k: v.astype(np.float16) if k != 'D' else v for k, v in ch.items()}
    out['p99k'] = np.float32(np.percentile(ch['S'][ch['A'] > 0.5], 99.5) / before)
    np.savez(os.path.join(d, 'clean.npz'), **out)
    print('clean', ch['A'].shape, 'p99k %.4f' % float(out['p99k']))
