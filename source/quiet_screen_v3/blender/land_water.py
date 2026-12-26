"""land_water.py: real falling water and real mist, laid over a finished render of a landscape, and set down for the Quiet Screen to move.

usage: python land_water.py DIR [name=value ...]            the water and the mist of one render (by Night or by Day)
       python land_water.py pack NIGHT_DIR DAY_DIR PREFIX   what the Quiet Screen needs to set them moving (DAY_DIR: '-' without one)
       python land_water.py pattern OUT.json                the falling water's own pattern, shared by every place (once)

  DIR holds what the scene wrote: channels.npz (the render, dry), water_scene.npz and waters.json (land_hidden.py: the rock's relief as the eye
  sees it, where each stream leaves the rock, the lamps, where the great light reaches, the banks of mist). Writes DIR/dry.npz (the same
  channels, the rock wet where water runs) and DIR/wet.npz (with the water and the mist in them), both for land_export.py, and DIR/live.npz.

The owner's words (25 December 2026): "The waterfalls and fogs and mist still look really bad and fake please fix it."

How: water_sim.c (built here, with gcc) follows some tens of thousands of drops from each stream's lip down the measured rock, and lays them on
the picture: how much water stands before each point, how long since it left the lip, from where across the lip it came. A fall's look comes
from what the air does to it: the water leaves the lip in clumps, heavy clumps fall almost freely, the fine spray torn from them hangs back
behind them in long pale tails; pattern() makes that, for three depths of a fall, over one loop of time. The mist is billows of noise, worn at
their edges, walked through line of sight by line of sight in the light of the lamps and of the moon or the sun.
"""
import base64
import ctypes
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import time
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, map_coordinates, maximum_filter, zoom

HERE = os.path.dirname(os.path.abspath(__file__))
C_F = ctypes.c_float
FP = ctypes.POINTER(C_F)

LOOP = 6.0                                     # the falls' loop (s)
WIDE = 12.0                                    # the pattern's width (m), then it begins again
NS, NU = 1024, 256                             # the pattern: along the time, and across
DEPTHS = (3.0, 14.0, 50.0)                     # metres fallen (red, green, blue of the pattern's picture)
PMAX = 7.0                                     # white in the pattern's picture: so many times its average
TAU_MAX, SPRAY_MAX, MIST_MAX = 8.0, 3.0, 4.0   # white in the maps (the square root is kept)
AGE_MAX, ACROSS = 9.0, 24.0


def lib():
    so = os.path.join(os.environ.get('WATER_BUILD', '/tmp'), 'water_sim.so')
    src = os.path.join(HERE, 'water_sim.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', '-o', so, src, '-lm'], check=True)
    return ctypes.CDLL(so)


class Pic(ctypes.Structure):
    _fields_ = [('w', ctypes.c_int), ('h', ctypes.c_int), ('az0', C_F), ('az1', C_F), ('el0', C_F), ('el1', C_F)]


class Rel(ctypes.Structure):
    _fields_ = [('w', ctypes.c_int), ('h', ctypes.c_int), ('a0', C_F), ('e0', C_F), ('s', C_F), ('r', FP)]


class Lit(ctypes.Structure):
    _fields_ = [('nx', ctypes.c_int), ('ny', ctypes.c_int), ('nz', ctypes.c_int), ('x0', C_F), ('y0', C_F), ('z0', C_F), ('s', C_F), ('rgb', FP)]


class Air(ctypes.Structure):
    _fields_ = [('nx', ctypes.c_int), ('ny', ctypes.c_int), ('nz', ctypes.c_int), ('x', FP), ('y', FP), ('z', FP), ('v', FP)]


class Puff(ctypes.Structure):
    _fields_ = [(k, C_F) for k in ('x', 'y', 'z', 'rx', 'ry', 'h', 'd', 'k', 'kind', 'dx', 'dy', 'dz', 'er', 'sd')]


def fp(a):
    return a.ctypes.data_as(FP)


def lum(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


# ---------- the water's own pattern ----------
def field(rs, nt, nu, lt, lu, octs, fall, rough=0.55):
    """a smooth random field that tiles both ways: its largest shapes lt (of the loop) long and lu (of the width) wide"""
    kt, ku = np.fft.fftfreq(nt) * nt, np.fft.fftfreq(nu) * nu
    KT, KU = np.meshgrid(kt, ku, indexing='ij')
    out = np.zeros((nt, nu))
    a = 1.0
    for o in range(octs):
        n = rs.standard_normal((nt, nu))
        s = 2.0 ** o
        g = np.exp(-0.5 * ((KT * lt / s) ** 2 + (KU * lu / s ** fall) ** 2) * 6.0) * (np.hypot(KT * lt / s, KU * lu / s ** fall) > 0.02)
        f = np.fft.ifft2(np.fft.fft2(n) * g).real
        out += a * f / (f.std() + 1e-9)
        a *= rough
    return out / out.std()


def fall_time(z, vt):
    """how long a drop takes to fall z metres, its terminal speed vt"""
    q = 9.81 * z / vt ** 2
    return vt / 9.81 * np.arccosh(np.exp(np.minimum(q, 50.0)))


def comets(rs, n, wide, long_):
    """n bursts of water in one loop: each a sharp round head, and behind it (later in time, higher in the fall) a tail that widens and
    thins. wide: a head's half width (m); long_: how long its tail takes to pass (s)"""
    out = np.zeros((NS, NU))
    dt, dx = LOOP / NS, WIDE / NU
    for _ in range(n):
        uc, tc = rs.uniform(0, WIDE), rs.uniform(0, LOOP)
        w = wide * math.exp(0.40 * rs.standard_normal())
        l = long_ * math.exp(0.45 * rs.standard_normal())
        a = math.exp(0.55 * rs.standard_normal())
        lean = rs.uniform(-0.35, 0.35) * w / max(l, 1e-3)
        nt, nx = min(NS, int(6.5 * l / dt) + 3), min(NU, int(9.0 * w * 2.0 / dx) | 1)
        i0, j0 = int(tc / dt), int(uc / dx) - nx // 2
        ds = (np.arange(nt) + i0 + 0.5) * dt - tc
        du = (np.arange(nx) + j0 + 0.5) * dx - uc
        du2 = du[None, :] - lean * ds[:, None]
        x = np.maximum(ds[:, None] - l * 0.55 * np.minimum((du2 / w) ** 2, 40.0), 0.0)      # the head is round: its sides pass a little later
        ww = w * np.sqrt(1.0 + 1.6 * x / l)
        q = a * np.exp(-x / l) * (1.0 - np.exp(-x / (0.05 * l + 0.004))) * np.exp(-0.5 * (du2 / ww) ** 2) * (w / ww)
        out[np.ix_((np.arange(nt) + i0) % NS, (np.arange(nx) + j0) % NU)] += q
    return out / out.mean()


def pattern(seed=5):
    """how thick the water is, against its average, at each moment of the loop (rows) and place across (columns), for each of DEPTHS"""
    rs = np.random.RandomState(seed)
    big, mid, small = comets(rs, 100, 0.50, 0.26), comets(rs, 560, 0.22, 0.12), comets(rs, 3000, 0.095, 0.055)
    clumps = field(rs, NS, NU, 0.0333, 0.040, 6, 0.85, 0.66)          # what is uneven in the water before it tears
    clumps = clumps + 0.55 * field(np.random.RandomState(seed + 72), NS, NU, 0.085, 0.10, 3, 0.9, 0.6)       # and the slower pulses a large fall comes down in
    ropes = field(rs, 1, NU, 1.0, 0.0325, 5, 1.0, 0.72)[0]            # and the ropes, which stay where the lip lets more water through
    vts = np.geomspace(11.0, 80.0, 14)
    own = [field(rs, NS, NU, 0.0060, 0.0085, 3, 0.75, 0.75) for _ in vts]                    # each size of drop has its own fine grain
    KU = np.fft.fftfreq(NU) * NU
    KT = np.fft.fftfreq(NS) * NS
    out = []
    for z in DEPTHS:
        k = 1.0 - math.exp(-z / 9.0)                                  # how far it is torn
        fine = 0.06 + 0.50 * (1.0 - math.exp(-z / 30.0))              # how much of it is spray
        w = np.exp(-0.5 * ((np.log(vts) - np.log(80.0 - 50.0 * fine)) / (0.30 + 0.70 * fine)) ** 2)
        w = 0.62 * w / w.sum()
        w[-1] += 0.38                                                 # (the heads of the comets stay heavy all the way down)
        sheet = np.exp((0.34 + 0.25 * k) * clumps + 0.42 * ropes[None, :] * (1.0 - 0.35 * k))
        torn = 0.36 * big + 0.40 * mid + 0.24 * small
        body = sheet * ((1.0 - k) + k * torn)
        acc = np.zeros((NS, NU))
        t0 = fall_time(z, 80.0)
        for j, vt in enumerate(vts):
            lag = float(fall_time(z, vt) - t0)
            e = body * np.exp((0.22 + 0.45 * k) * own[j])
            e /= e.mean()
            su = (0.012 + 0.225 * min(lag, 1.2)) / WIDE               # spray wanders sideways
            st = 0.003 + 0.045 * lag
            f = np.fft.fft2(e) * np.exp(-0.5 * (2 * math.pi) ** 2 * ((KU[None, :] * su) ** 2 + (KT[:, None] * st / LOOP) ** 2))
            f = f * np.exp(-2j * math.pi * KT[:, None] * lag / LOOP)
            acc += w[j] * np.fft.ifft2(f).real
        acc = np.maximum(acc, 0.0)
        # the eye (and a camera) keeps a moment, not an instant: a fortieth of a second
        m = max(1, int(round(0.022 / LOOP * NS)))
        ker = np.ones(m) / m
        acc = np.apply_along_axis(lambda c: np.convolve(np.concatenate([c[-m:], c, c[:m]]), ker, 'same')[m:-m], 0, acc)
        out.append((acc / acc.mean()).astype(np.float32))
    return np.stack(out)                                              # (depth, time, across)


def noise3(N=64, seed=3):
    """two nets of noise that tile: billows, and a finer grain to wear their edges"""
    rs = np.random.RandomState(seed)
    k = np.fft.fftfreq(N) * N
    KX, KY, KZ = np.meshgrid(k, k, k, indexing='ij')
    K = np.sqrt(KX ** 2 + KY ** 2 + KZ ** 2)

    def band(k0, beta, kmax):
        n = rs.standard_normal((N, N, N))
        g = np.where(K >= k0, (np.maximum(K, 1e-6) / k0) ** (-beta), 0.0) * np.exp(-(K / kmax) ** 2)
        f = np.fft.ifftn(np.fft.fftn(n) * g).real
        return f / f.std()
    # billows: the folded noise has round tops and creased hollows
    b = np.zeros((N, N, N))
    a = 1.0
    for k0 in (2.0, 4.0, 8.0, 16.0):
        b += a * (1.0 - np.abs(band(k0, 4.0, k0 * 1.6)) * 0.9)
        a *= 0.52
    c = band(3.0, 1.9, 24.0)

    def flat(f):                                                      # each value as often as any other, 0..1
        r = np.argsort(np.argsort(f.reshape(-1))) / (f.size - 1.0)
        return r.reshape(f.shape).astype(np.float32)
    return np.ascontiguousarray(flat(b)), np.ascontiguousarray(flat(c))


# ---------- the water, painted (the very sums the Quiet Screen's shader makes: apply_water.py) ----------
def weights(age):
    """how much of each depth's pattern, from how long the water has fallen; and the same for the spray, which is torn sooner"""
    z = np.log(np.maximum(4.905 * age ** 2, 0.3))
    l = [math.log(q) for q in DEPTHS]
    a1 = np.clip((z - l[0]) / (l[1] - l[0]), 0, 1)
    a2 = np.clip((z - l[1]) / (l[2] - l[1]), 0, 1)
    return np.stack([1 - a1, a1 * (1 - a2), a2], 0), np.stack([np.zeros_like(a1), 1 - a2, a2], 0)


def look(p, c, s, w):
    """the pattern at c (m across) and s (of the loop), its depths in the shares w"""
    y, x = (s % 1.0) * NS, (c / WIDE % 1.0) * NU
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    v, h = y - y0, x - x0
    y0, x0 = y0 % NS, x0 % NU
    y1, x1 = (y0 + 1) % NS, (x0 + 1) % NU
    out = np.zeros(c.shape, np.float32)
    for k in range(3):
        q = p[k]
        out += w[k] * ((q[y0, x0] * (1 - h) + q[y0, x1] * h) * (1 - v) + (q[y1, x0] * (1 - h) + q[y1, x1] * h) * v)
    return out


def paint(p, tau, spray, across, phase, age, T, side, sure=1.0):
    """the water at time T: how much it hides, and how much of the light on it it gives back"""
    w, w2 = weights(age)
    s = T / LOOP - phase
    p1 = look(p, across, s, w)                                                                # the clumps and their tails
    p2 = look(p, 0.37 * WIDE - across * 0.577, s + 0.37 - 0.12 * age / LOOP, w2)              # the spray behind them, slower
    p3 = look(p, 0.19 * WIDE + across * 2.0, s * 2.0 + 0.61, w2)                              # the grain of the drops
    dx = (look(p, across + 0.24, s, w) - p1) * sure
    p1, p2, p3 = (1.0 + (k - 1.0) * sure for k in (p1, p2, p3))
    q = 0.73 * p1 + 0.16 * p2 + 0.11 * p3
    tt = tau * q ** 1.35
    a = 1.0 - np.exp(-(tt + spray * (0.40 + 0.35 * p2 + 0.25 * p3)))
    # where it is dense it is white, between the clumps it is grey; the side toward the light is a very little brighter
    return a, np.clip(0.31 + 0.91 * (1.0 - np.exp(-0.82 * q)) - 0.05 * side * dx * np.minimum(tau, 1.5), 0.30, 1.25)


def one_render(d_, o):
    F = lambda k, v: float(o.get(k, v))
    Lb = lib()
    ch = {k: v.astype(np.float32) for k, v in np.load(os.path.join(d_, 'channels.npz')).items() if k != 'W'}
    H, W = ch['A'].shape
    sc = np.load(os.path.join(d_, 'water_scene.npz'))
    js = json.load(open(os.path.join(d_, 'waters.json')))
    DAY, cam = js['day'], float(js['cam'])
    px = W / 90.0                                                     # points a degree
    P = Pic(W, H, -45.0, 45.0, -0.75, 21.75)
    rel = np.ascontiguousarray(sc['rel'].astype(np.float32))
    R = Rel(rel.shape[1], rel.shape[0], float(sc['rel_az'][0]), float(sc['rel_el'][0]), float(sc['rel_az'][1] - sc['rel_az'][0]), fp(rel))
    # how far each point of the picture stands (m); the sky: very far
    D = np.where(ch['A'] > 0.35, ch['D'] * 1000.0, 1e6).astype(np.float32)
    POOL = np.zeros((H, W), bool)
    for q in js.get('pools', ()):
        # a river's own floor, seen from under the water's level (the screen's lake begins lower than the scene's): it is water there, away to the
        # fall's foot, and looks as what stands just over it does
        a_, e_ = -45.0 + (np.arange(W) + 0.5) / px, 21.75 - (np.arange(H) + 0.5) / px
        floor = (D > q['r'][0]) & (D < q['r'][1]) & (e_[:, None] < q['el']) & (a_[None, :] > q['az'][0]) & (a_[None, :] < q['az'][1])
        floor = maximum_filter(floor.astype(np.uint8), 3) > 0
        POOL |= floor
        up_ = (e_ > q['el'] + 0.06) & (e_ < q['el'] + 0.40)
        free = (np.median(D[up_], 0) > q['r'][0]) & (a_ > q['az'][0]) & (a_ < q['az'][1])          # (where no rock of the banks stands before it)
        for c in ('Mr', 'Mg', 'Mb', 'Gr', 'Gg', 'Gb', 'Er', 'Eg', 'Eb'):
            row = np.interp(np.arange(W), np.nonzero(free)[0], ch[c][up_].mean(0)[free])
            row = gaussian_filter(row, 8.0 * px / 22.75)
            ch[c] = np.where(floor, row[None, :], ch[c]).astype(np.float32)
        sink = cam - q['z']
        D = np.where(floor, np.minimum(q['far'], sink / np.tan(np.radians(np.maximum(-e_, 1e-3)))[:, None]), D).astype(np.float32)
        ch['D'] = np.where(floor, D / 1000.0, ch['D']).astype(np.float32)
    full = np.ascontiguousarray(D)
    # (the screen draws the lake from 0.75 degrees under the horizon down: what falls, and what mist lies there, reaches down to it)
    level = lambda r: cam - r * math.tan(math.radians(0.75))
    for w in js['waters']:
        if w['foot'] < 0.6:
            w['foot'] = level(math.hypot(w['x'], w['y'])) - 0.2
    t_ = time.time()
    n_core, n_fine = int(F('n', 26000) * (W / 2048.0)), int(F('nf', 14000) * (W / 2048.0))
    # (a stream may stand before rock nearer than its lip, if that rock is part of its own way down; nearer rock hides it)
    NEAR = dict(dict(g=0.0, u=200.0, p=150.0, e=100.0, v=300.0, r=560.0), **js.get('near', {}))
    KEYS = ('rho', 'age', 'u', 'dist', 'hit')
    s_ = px / 22.75                                                   # how much larger the picture is than the half-size one
    key = hashlib.md5(open(os.path.join(HERE, 'water_sim.c'), 'rb').read() + json.dumps(js['waters']).encode() + full.tobytes() + rel.tobytes()
                      + repr((n_core, n_fine)).encode() + (b'brim' if js.get('brim') else b'')).hexdigest()[:12]
    cache = os.path.join(d_, 'drops_%s' % key)
    os.makedirs(cache, exist_ok=True)

    def one(i):
        """a stream's drops followed down: two lots (the water; the spray torn from it), each as maps of the part of the picture it is in"""
        cf = os.path.join(cache, '%d.npz' % i)
        if os.path.exists(cf):
            z = np.load(cf)
            return i, z['box'], [({k: z['%s%d' % (k, j)] for k in KEYS}, z['feet%d' % j]) for j in (0, 1)], z['seen'], z['rim']
        w = js['waters'][i]
        r = math.hypot(w['x'], w['y'])
        ax = np.array([w['y'] / r, -w['x'] / r], np.float32)
        to = np.array([-w['x'] / r, -w['y'] / r], np.float32)
        rs = np.random.RandomState(900 + i)
        turn = rs.uniform(-0.35, 0.35)
        out = (to * math.cos(turn) + ax * math.sin(turn)).astype(np.float32)
        lip = np.array([w['x'], w['y'], w['z']], np.float32)
        # the edge the water leaves by: at NE places across the lip, the rock's own rim there. The water stands behind it as behind a weir, and
        # leaves by its low places, in tongues, the more the lower each lies
        NE, span, flow, rim = 65, 1.0, None, np.zeros((2, 65), np.float32)
        edge = np.zeros((NE, 2), np.float32)
        if w['kind'] in 'pver':
            span = 1.7
            re_, ra_ = sc['rel_el'], sc['rel_az']
            stp, stp_e = float(ra_[1] - ra_[0]), float(re_[1] - re_[0])
            high = max(3, int(math.ceil(4.5 / (stp_e * r / 57.3))))   # how far up and down its rim is looked for
            j0 = int(round((w['el'] - float(re_[0])) / stp_e))
            z_ = np.full(NE, 1e3)
            for k in range(NE):
                o_ = (k / (NE - 1.0) - 0.5) * span * w['w']
                a_ = math.degrees(math.atan2(w['x'] + ax[0] * o_, w['y'] + ax[1] * o_))
                q = (a_ - float(ra_[0])) / stp
                c = rel[:, int(np.clip(round(q), 0, rel.shape[1] - 1))]
                j = j0
                near = lambda g: 0 <= g < len(c) and np.isfinite(c[g]) and abs(c[g] - r) < 9.0
                while near(j + 1) and j - j0 < high:
                    j += 1
                if js.get('brim') and j - j0 >= high and near(j0):
                    j = j0                                     # (no rim to be found: the rock goes on rising behind it, and it leaves by the edge that was measured)
                while not near(j) and j0 - j < high:
                    j -= 1
                rim[:, k] = a_, float(re_[0]) + j * stp_e + 0.5 * stp_e
                if near(j):
                    z_[k] = cam + c[j] * math.tan(math.radians(float(re_[0]) + j * stp_e)) - w['z']
                    edge[k, 1] = np.clip(c[j] - r, -3.0, 3.0)
            rim[1] = gaussian_filter(rim[1], 1.4, mode='nearest')
            z_ = gaussian_filter(np.minimum(z_, 12.0), 1.0, mode='nearest')
            # the water's level: the lowest that wets the stream's own width
            lv_ = np.sort(z_)[min(NE - 1, int(round(NE / span * 0.94)))] + 0.12
            lv_ = min(lv_, float(z_.min()) + 1.7)
            flow = np.maximum(lv_ - z_, 0.0) ** 1.5
            # (what the rim's measure is too coarse to tell: the unevenness of its stones)
            grain = gaussian_filter(rs.standard_normal(NE), 2.2)
            flow = np.ascontiguousarray((flow * np.exp(0.50 * grain / grain.std())).astype(np.float32))
            edge[:, 0] = np.clip(z_, -1.6, lv_ + 0.1)
            edge[:, 1] = gaussian_filter(edge[:, 1], 1.6)
        else:
            # from the dark under a floor: each thread from its own height
            edge[:, 0] = np.interp(np.linspace(0, 16, NE), np.arange(17), gaussian_filter(rs.uniform(-2.6, 0.6, 17), 1.0))
        res = []
        seen = np.zeros(2, np.float32)
        for (n, vt0, vt1, gu, sct, bed) in ((n_core, 24.0, 80.0, 0.30, 0.035, 2.2), (n_fine, 5.0, 14.0, 1.0, 0.10, 0.8)):
            m = {k: np.zeros((H, W), np.float32) for k in KEYS}
            feet = np.zeros((4000, 4), np.float32)
            Lb.drops(ctypes.byref(P), ctypes.byref(R), C_F(cam), fp(lip), C_F(w['w']), fp(ax), fp(out), C_F(w['v0']), C_F(w['foot']), n, C_F(9.0), C_F(0.010),
                     C_F(vt0), C_F(vt1), C_F(gu), C_F(NEAR[w['kind']]), C_F(1.7 * i), C_F(sct), C_F(bed), fp(edge), NE, C_F(span), fp(flow) if flow is not None else None,
                     ctypes.c_uint64(1000 + i), fp(full),
                     fp(m['rho']), fp(m['age']), fp(m['u']), fp(m['dist']), fp(m['hit']), fp(feet), len(feet), fp(seen))
            res.append((m, feet[feet[:, 3] > 0]))
        al = res[0][0]['rho'] + res[1][0]['rho'] > 0
        pad = int(26 * s_)
        if al.any():
            ys, xs = np.nonzero(al.any(1))[0], np.nonzero(al.any(0))[0]
            box = np.array([max(0, ys[0] - pad), min(H, ys[-1] + pad), max(0, xs[0] - pad), min(W, xs[-1] + pad)])
        else:
            box = np.array([0, 1, 0, 1])
        cut = (slice(box[0], box[1]), slice(box[2], box[3]))
        res = [({k: v[cut] for k, v in m.items()}, f) for (m, f) in res]
        np.savez(cf, box=box, seen=seen, rim=rim, **{'%s%d' % (k, j): res[j][0][k] for j in (0, 1) for k in KEYS}, feet0=res[0][1], feet1=res[1][1])
        return i, box, res, seen, rim
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        streams = list(ex.map(one, [int(k) for k in o['only'].split(',')] if 'only' in o else range(len(js['waters']))))
    print('  the drops followed: %.0f s' % (time.time() - t_), flush=True)
    t_ = time.time()

    # ---------- the light ----------
    to = sc['to_light']
    if DAY:
        dj = json.load(open(os.path.join(d_, 'day.json')))            # the sun and the sky as the scene had them
        E_great = np.array(dj['sun_colour'], np.float32) * float(dj['sun_energy']) / math.pi
        E_sky = np.array(dj['sky'], np.float32) * float(dj['sky_strength']) * F('sky', 1.0)
        # (white water scatters the sun's light many times over: what comes back is paler than the sun)
        E_white = E_great * 0.58 + float(lum(E_great[None])[0]) * np.array([0.98, 1.0, 1.03], np.float32) * 0.42
    else:
        E_great = 1.35 * np.array([0.74, 0.82, 1.0], np.float32) / math.pi
        E_sky = np.array([0.012, 0.017, 0.034], np.float32) * F('sky', 1.6)
        E_white = E_great
    lamps = np.ascontiguousarray(sc['lamps'].astype(np.float32))
    G = Lit(*js.get('net', (120, 84, 34, -178.0, 236.0, -1.0, 3.0)), None)                    # (a scene may say where its lamps are: points, corner, step)
    lit = np.zeros((G.nz, G.ny, G.nx, 3), np.float32)
    if not DAY:
        Lb.lamps_net(fp(lamps), len(lamps), ctypes.byref(G), fp(lit), C_F(F('soft', 1.6)), C_F(46.0))
    G.rgb = fp(lit)
    fl = sc['face_lit'].astype(np.float32)
    # the great light on the rock's face, for the water before it, over the picture (some of it always finds its way through the water)
    az = -45.0 + (np.arange(W) + 0.5) / px
    el = 21.75 - (np.arange(H) + 0.5) / px
    fi = np.clip((az - float(sc['rel_az'][0])) / 0.18, 0, fl.shape[1] - 1)
    fj = np.clip((el - float(sc['rel_el'][0])) / 0.18, 0, fl.shape[0] - 1)
    face = map_coordinates(gaussian_filter(fl, (9.0, 4.0)), np.meshgrid(fj, fi, indexing='ij'), order=1, mode='nearest').astype(np.float32)
    face = 0.30 + 0.70 * face
    AZ, EL = np.meshgrid(np.radians(az), np.radians(el))

    def lamp_light(dist, cut):
        """the lamps' light on white water, dist metres off (0: none), in a part of the picture"""
        c = np.zeros(dist.shape + (3,), np.float32)
        on = dist > 1.0
        if DAY or not on.any():
            return c
        dd, A_, E_ = dist[on], AZ[cut][on], EL[cut][on]
        x, y, z = dd * np.sin(A_) * np.cos(E_), dd * np.cos(A_) * np.cos(E_), cam + dd * np.sin(E_)
        q = [np.clip((z - G.z0) / G.s, 0, G.nz - 1.01), (y - G.y0) / G.s, (x - G.x0) / G.s]
        for k in range(3):
            c[..., k][on] = map_coordinates(lit[..., k], q, order=1, mode='constant')
        return c

    # ---------- the falls, as maps over the picture: how thick (the water, the spray), where across, when it left the lip, how long ago ----------
    TAU, SPR = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    ACR, PHI, AGE, FAR, WHO = (np.zeros((H, W), np.float32) for _ in range(5))
    WM, WL = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32)          # the light white water has there: the moon's or the sun's; the lamps'
    WET, DARK = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    TOP = np.zeros((H, W), np.float32)
    RUNS = gaussian_filter(np.random.RandomState(77).standard_normal((H, W)).astype(np.float32), (26.0 * s_, 1.7 * s_))
    RUNS = np.clip(0.5 + 0.28 * RUNS / RUNS.std(), 0, 1)                # (wet rock is wet in runs)
    feet_all = []
    # how thick each kind is where it is thickest (1: two thirds of the light behind it is hidden)
    THICK = dict(g=F('tg', 1.4), u=0.8, p=F('tp', 1.7), e=F('te', 1.4), v=F('tv', 1.4), r=F('tr', 1.7))
    for (i, box, res, seen, rim) in sorted(streams, key=lambda q: -math.hypot(js['waters'][q[0]]['x'], js['waters'][q[0]]['y'])):
        w = js['waters'][i]
        (m, f1), (sp, f2) = res
        vis = seen[0] / max(seen[1], 1.0)
        if m['rho'].sum() <= 0 or vis < F('vis', 0.25):
            print('  stream %d (%s, bearing %.1f) left out: %.0f in a hundred of it can be seen' % (i, w['kind'], w['az'], 100 * vis))
            continue
        cut = (slice(box[0], box[1]), slice(box[2], box[3]))
        rho = gaussian_filter(m['rho'], 0.50 * s_)
        bare = m['rho'] + sp['rho']
        rh2 = gaussian_filter(sp['rho'], (1.5 * s_, 1.2 * s_))
        # its thickness: the part of the picture's rows where it is widest and whitest is brought to THICK
        rows = np.percentile(rho, 100.0 * (1.0 - min(0.9, 0.7 * w['w'] / math.hypot(w['x'], w['y']) * 57.3 * px / rho.shape[1])), axis=1)
        usual = float(np.percentile(rows[rows > 0], 75)) if (rows > 0).any() else 0.0
        # (a stream half hidden by a tower or a tree has rows with hardly any water in them: its thickest points then say how thick it is)
        nc = max(2, int(round(0.7 * w['w'] / math.hypot(w['x'], w['y']) * 57.3 * px)))
        best = np.sort(rho, axis=1)[:, -nc:].mean(1)
        best = float(np.percentile(best[best > 0], 75)) if (best > 0).any() else 1.0
        if o.get('say'):
            print('  stream %d (%s, bearing %.1f): usual / best %.3f' % (i, w['kind'], w['az'], usual / best))
        k = THICK[w['kind']] * (0.55 + 0.45 * w['q']) / max(usual, F('thin', js.get('thin', 0.20)) * best, 1e-9)
        rho, rh2 = rho * k, rh2 * k * F('ks', 0.75)
        if w['kind'] in 'pver':
            # nothing of it shows above the rock's own rim
            top = np.interp(az[cut[1]], rim[0], rim[1])[None, :]
            over = np.clip((top - el[cut[0]][:, None]) * px + 0.5, 0, 1).astype(np.float32)
            rho, rh2 = rho * over, rh2 * over
            # (a scrap of its top that shows alone, over a neck where trees or rock hide it, is left out: the fall begins where it shows whole)
            row = gaussian_filter(rho.sum(1), 1.0 * s_)
            some_ = np.nonzero(row > 0)[0]
            if len(some_) > 20:
                body = float(np.median(row[some_]))
                a_, b_ = int(some_[0]), int(some_[0] + 0.30 * (some_[-1] - some_[0]))
                thin = np.nonzero(row[a_:b_] < 0.16 * body)[0]         # the rows, down its first third, where hardly any of it shows
                if len(thin):
                    neck = a_ + int(thin[-1])
                    if neck - a_ > 2.5 * s_ and row[a_:neck].max() > 0.16 * body and row[a_:neck].sum() < 0.12 * row.sum():
                        rho[:neck], rh2[:neck + int(2 * s_)] = 0.0, 0.0
        on = rho > 1e-4
        g_ = lambda a, b, sg: gaussian_filter(a, sg) / np.maximum(gaussian_filter(b, sg), 1e-12)
        al = m['rho'] + sp['rho']
        some = gaussian_filter(al, 1.5 * s_) > 1e-9
        # (smoothed: where drops mix on the rock, the lines the water's pattern follows would curl like marble)
        age = np.where(on, g_(m['age'], m['rho'], (3.0 * s_, 4.0 * s_)), 0.0)
        u = np.where(on, g_(m['u'], m['rho'], (9.0 * s_, 3.0 * s_)), 0.0)
        dist = np.where(some, g_(m['dist'] + sp['dist'], al, 1.5 * s_), 0.0)
        # (where only spray is, its age and place are the nearest water's)
        if on.any():
            at = distance_transform_edt(~on, return_distances=False, return_indices=True)
            age, u = age[at[0], at[1]], u[at[0], at[1]]
            at = distance_transform_edt(~some, return_distances=False, return_indices=True)
            dist = dist[at[0], at[1]]
        # it runs over the small tips of its own rock (the relief the drops follow is coarser than the picture)
        near_by = gaussian_filter(on.astype(np.float32), 4.0 * s_)
        mean = gaussian_filter(rho, 4.0 * s_) / np.maximum(near_by, 0.1)
        tip = (rho < 0.45 * mean) & (near_by > 0.80) & (D[cut] < dist) & (D[cut] > dist - 9.0)
        tip = gaussian_filter(maximum_filter(tip.astype(np.float32), int(2 * s_) + 1), 0.7 * s_)
        rho = rho * (1 - tip) + np.maximum(rho, 0.9 * mean) * tip
        # and a scrap of it that shows alone, over a tree or between two, is left out
        spots, n_ = label(rho + rh2 > 0.012)
        if n_ > 1:
            size = np.bincount(spots.ravel())
            size[0] = 0
            few = np.isin(spots, np.nonzero(size < min(150.0 * s_ * s_, 0.09 * size.max()))[0]) & (spots > 0)
            rho, rh2 = np.where(few, 0.0, rho), np.where(few, 0.0, rh2)
        # (a lamp that hangs in the spray is taken away)
        DARK[cut] = np.maximum(DARK[cut], (np.clip(gaussian_filter(rho, 3.0 * s_) * 8.0 - 0.4, 0, 1) * (D[cut] > dist - 2.5) * (D[cut] < dist + 7.0)).astype(np.float32))
        # where across the stream each point is, in metres: half by where its drops left the lip, half by where they are now (against the
        # stream's own middle in that row), so that the pattern is not drawn out where the water spreads
        lat = (AZ[cut] - math.radians(w['az'])) * dist
        mid = (lat * rho).sum(1) / np.maximum(rho.sum(1), 1e-9)
        good = rho.sum(1) > 1e-3
        mid = np.interp(np.arange(len(mid)), np.nonzero(good)[0], mid[good]) if good.any() else mid
        mid = gaussian_filter(mid, 20.0 * s_)
        c = 0.45 * u * w['w'] + 0.55 * (lat - mid[:, None])
        rs = np.random.RandomState(300 + i)
        c = np.clip(c, -ACROSS / 2 + 0.2, ACROSS / 2 - 0.2)
        see = rho + rh2 > 0.01
        lo, hi = (float(c[see].min()), float(c[see].max())) if see.any() else (0.0, 0.0)
        c = np.clip(c + rs.uniform(0.1 - lo, max(ACROSS - 0.1 - hi, 0.1 - lo)), 0.0, ACROSS)
        # at the lip the water is still clear, and dark as the rock and the sky it shows; it whitens as the air enters it, one tongue sooner
        # than the next
        own_ = gaussian_filter(rs.standard_normal(160), 1.5)
        sooner = np.exp(0.80 * np.interp(np.clip(u, -1, 1), np.linspace(-1, 1, 160), own_ / own_.std()))
        # (soon mixed: a little lower all of it is white, and no dark line stands still in the moving water)
        air_ = age * sooner ** np.exp(-(age / 0.85) ** 2)
        white = 1.0 - np.exp(-(air_ / F('clear', 0.70)) ** 1.6)
        glass = 1.0 - np.exp(-(air_ / F('glass', 1.05)) ** 1.6)
        if w['kind'] in 'pver':
            k = np.clip((age - 0.45) / 1.6, 0, 1)
            wide_ = gaussian_filter(rho, (3.0 * s_, 4.5 * s_))
            rho = rho * (1 - 0.8 * k) + np.minimum(wide_, rho + 0.55 * wide_) * 0.8 * k
        # (what stands before the water, a bridge, a tree, a tower, stays before it)
        hid = gaussian_filter(((bare < 1e-9) & (D[cut] < dist - 1.5)).astype(np.float32), 0.35 * s_)
        rho, rh2 = rho * (1.0 - hid), rh2 * (1.0 - hid)
        hit = gaussian_filter(m['hit'] + 0.5 * sp['hit'], (1.6 * s_, 1.3 * s_))                # where it strikes the rock it bursts
        hit = hit / max(float(np.percentile(hit[on], 99)) if on.any() else 1.0, 1e-12)
        # (slow water stands thicker before the eye, but clear water hides nothing: what hides is the air in it)
        if w['kind'] in 'pver':
            rho = rho * np.clip((1.2 + 9.81 * age) / 12.0, 0.0, 1.0)
        tau = rho * (0.10 + 0.90 * white) * (1.0 + 0.9 * np.clip(hit, 0, 1.5))
        rh2 = rh2 * white
        lg = face[cut][..., None] * E_white * F('kw', 1.0 if DAY else 1.3) + E_sky
        ll = lamp_light(dist, cut) * F('kl', 0.32)
        ll = ll / (1.0 + ll.max(-1, keepdims=True) / F('cap', 0.30))
        if w['kind'] in 'pver':
            lg, ll = lg * (0.16 + 0.84 * glass)[..., None], ll * (0.16 + 0.84 * glass)[..., None]
        if w['kind'] in 'gu':
            # under the floor it comes out of the dark
            top = cam + dist * np.sin(EL[cut])
            dim = np.clip((w['z'] + 0.8 - top) / 5.5, 0.06, 1.0)[..., None]
            lg, ll = lg * dim, ll * dim
        # the rock it runs over is wet: darker
        near = np.abs(D[cut] - dist) < 9.0
        damp = np.clip(gaussian_filter(rho + 1.5 * rh2, (3.5 * s_, 6.0 * s_)) * 1.5, 0, 1)
        if w['kind'] in 'pver':
            damp = damp * np.clip((top - el[cut[0]][:, None]) * 0.9, 0, 1)
        WET[cut] = np.maximum(WET[cut], np.clip(damp * 1.5 - 0.95 * RUNS[cut], 0, 1) * near)
        # into the maps: the thicker stream tells where and when
        own = tau + rh2
        take = own >= TOP[cut]
        for (M_, v) in ((ACR, c), (PHI, (age / LOOP + rs.uniform(0, 1)) % 1.0), (AGE, age), (FAR, math.hypot(w['x'], w['y'])), (WHO, i + 1.0)):
            M_[cut] = np.where(take, v, M_[cut])
        for (M_, v) in ((WM, lg), (WL, ll)):
            M_[cut] = np.where(take[..., None], v, M_[cut])
        TOP[cut] = np.maximum(TOP[cut], own)
        TAU[cut] += tau
        SPR[cut] += rh2
        feet_all.append((i, w, w['q'] * w['w'] * 0.3, np.concatenate([f1, f2])))
    M = np.stack([ch['Mr'], ch['Mg'], ch['Mb']], -1)
    GL = np.stack([ch['Gr'], ch['Gg'], ch['Gb']], -1)
    EM = np.stack([ch['Er'], ch['Eg'], ch['Eb']], -1)
    M, GL = M * (1.0 - 0.55 * WET[..., None]), GL * (1.0 - 0.35 * WET[..., None])
    # (where a lamp was taken out of the spray, its place takes the look of what stands round it)
    gone = maximum_filter(((DARK > 0.05) & (lum(EM) > 0.004)).astype(np.float32), int(2 * s_) + 1)
    if gone.any():
        rest = gaussian_filter(1.0 - gone, 2.5 * s_)[..., None] + 1e-6
        put = lambda q: q * (1 - gone[..., None]) + gaussian_filter(q * (1 - gone[..., None]), (2.5 * s_, 2.5 * s_, 0)) / rest * gone[..., None]
        M, GL = put(M), put(GL)
    EM = EM * (1.0 - DARK[..., None])
    dry = dict(ch)
    for k, c in enumerate('rgb'):
        dry['M' + c], dry['G' + c], dry['E' + c] = M[..., k], GL[..., k], EM[..., k]
    print('  the falls laid out: %.0f s' % (time.time() - t_), flush=True)
    t_ = time.time()
    # the still picture: the water at one moment (the pattern first made as coarse as the picture's own points)
    side = math.copysign(1.0, float(to[0]))
    pat = pattern(int(F('seed', 5)))
    point = 290.0 / 57.3 / px                                         # metres a point
    patf = np.stack([gaussian_filter(q, (0.40 * point / 16.0 / (LOOP / NS), 0.40 * point / (WIDE / NU)), mode='wrap') for q in pat])
    on = TAU + SPR > 0.002
    a, li = np.zeros((H, W), np.float32), np.ones((H, W), np.float32)
    a[on], li[on] = paint(patf, TAU[on], SPR[on], ACR[on], PHI[on], AGE[on], F('t', 0.0), side, seams(fill(WHO, on), W)[on])
    a3, l3 = a[..., None], li[..., None]
    Mw, Gw, Ew = M * (1 - a3) + WM * l3 * a3, GL * (1 - a3) + WL * l3 * a3, EM * (1 - a3)

    # ---------- the mist ----------
    N1, N2 = noise3(64)
    pf = []
    rs = np.random.RandomState(4)

    def puff(x, y, z, rx, ry, h, d, k, kind, er):
        pf.append(Puff(x, y, z, rx, ry, h, d, k, kind, 0.0, 0.0, 0.0, er, float(rs.uniform(0, 7))))
    for (i, w, q, f) in feet_all:
        if len(f) < 60 or w['kind'] == 'u':
            continue
        r = math.hypot(w['x'], w['y'])
        drop = max(w['z'] - float(np.median(f[:, 2])), 4.0)
        x, y, z = (float(np.median(f[:, k])) for k in range(3))
        sx = float(np.std(np.clip((f[:, 0] - x) * w['y'] / r - (f[:, 1] - y) * w['x'] / r, -9, 9))) + 0.35 * w['w']
        big = min(1.5, 0.55 + 0.45 * q ** 0.6) * min(1.35, 0.55 + drop / 70.0)
        rx = 2.1 * sx + 2.4 * big + 0.02 * drop
        h = (1.3 + 0.115 * drop) * big
        puff(x, y - 0.8, z, rx, 0.8 * rx, h, 0.30 * F('kp', 1.0) * min(1.2, big), 0.55 * rx + 1.2, 0, 0.80)
        # and it drifts off along the water, thin
        puff(x + rs.uniform(-0.5, 0.5) * rx, y - 0.9 * rx, z, 2.1 * rx, 1.4 * rx, 0.55 * h + 0.6, 0.022 * F('kp', 1.0), 0.6 * rx + 1.0, 1, 1.25)
    n_pl = len(pf)
    for b in js['banks']:
        t = math.radians(b[0])
        puff(b[1] * math.sin(t), b[1] * math.cos(t), b[2] + (level(b[1]) if b[2] < 0.5 and b[1] < 400 else 0.0), b[3], b[4], b[5], b[6] * F('kb', 0.62 if DAY else 1.25), b[7], 1, b[8])
    x_, y_, z_, v_ = (np.ascontiguousarray(sc[k].astype(np.float32)) for k in ('air_x', 'air_y', 'air_z', 'air_lit'))
    v_ = np.ascontiguousarray(gaussian_filter(v_, (0.5, 0.6, 0.6)).astype(np.float32))
    AI = Air(len(x_), len(y_), len(z_), fp(x_), fp(y_), fp(z_), fp(v_))
    # (mist gives back most of what falls on it, evenly; light that has been scattered many times in it loses the great light's own colour)
    wh = float(lum(E_great[None])[0])
    pale = F('pale', 0.65 if DAY else 0.25)
    great = np.ascontiguousarray(((E_great * (1 - pale) + wh * np.array([0.97, 1.0, 1.04], np.float32) * pale) * F('kf', 0.52)).astype(np.float32))
    sky = np.ascontiguousarray((E_sky * F('kfs', 1.7 if DAY else 1.0)).astype(np.float32))
    lit2 = np.ascontiguousarray(lit * F('kfl', 0.50))
    G2 = Lit(G.nx, G.ny, G.nz, G.x0, G.y0, G.z0, G.s, fp(lit2))
    # (at half the picture's size, twice: up to the nearest and up to the farthest of each four points; mist is soft, what stands in it is not)
    P2 = Pic(W // 2, H // 2, -45.0, 45.0, -0.75, 21.75)
    f2 = np.ascontiguousarray(np.minimum(np.minimum(full[0::2, 0::2], full[1::2, 0::2]), np.minimum(full[0::2, 1::2], full[1::2, 1::2])).astype(np.float32))
    f3 = np.ascontiguousarray(np.maximum(np.maximum(full[0::2, 0::2], full[1::2, 0::2]), np.maximum(full[0::2, 1::2], full[1::2, 1::2])).astype(np.float32))

    def walk(puffs, far):
        arr = (Puff * len(puffs))(*puffs)
        g, l, t = np.zeros((H // 2, W // 2, 3), np.float32), np.zeros((H // 2, W // 2, 3), np.float32), np.ones((H // 2, W // 2), np.float32)
        Lb.mist(ctypes.byref(P2), C_F(cam), fp(far), arr, len(puffs), fp(N1), fp(N2), 64, ctypes.byref(G2), ctypes.byref(AI), fp(great), fp(sky), C_F(1600.0), C_F(F('step', 1.1)), fp(g), fp(l), fp(t))
        sg = 0.45 * s_
        return gaussian_filter(g, (sg, sg, 0)), gaussian_filter(l, (sg, sg, 0)), gaussian_filter(t, sg)
    near_, far_ = walk(pf, f2), walk(pf, f3)
    up = lambda q: np.repeat(np.repeat(q, 2, 0), 2, 1)
    smooth = lambda q: zoom(q, (2, 2) + (1,) * (q.ndim - 2), order=1, mode='nearest', grid_mode=True)
    dn, df = up(np.minimum(f2, 5e3)), up(np.minimum(f3, 5e3))
    k = np.where(df - dn < 1.0, 0.5, np.clip((np.minimum(full, 5e3) - dn) / np.maximum(df - dn, 1.0), 0, 1))
    k = gaussian_filter(k, 0.55 * s_)                                 # (among leaves, one point is a leaf and the next the mist behind: the eye sees both)
    gm, lm, tm = (smooth(near_[q]) * (1 - (k[..., None] if q < 2 else k)) + smooth(far_[q]) * (k[..., None] if q < 2 else k) for q in range(3))
    # how much of it is thrown up by the falls (it rises and boils; the banks only drift)
    tp = smooth(walk(pf[:n_pl], f3)[2])
    MIST = -np.log(np.clip(tm, 1e-3, 1.0)).astype(np.float32)
    PLUME = np.clip(-np.log(np.clip(tp, 1e-3, 1.0)) / np.maximum(MIST, 1e-3), 0, 1).astype(np.float32)
    t3 = tm[..., None]
    Mw, Gw, Ew = Mw * t3 + gm, Gw * t3 + lm, Ew * t3
    print('  the mist: %.0f s' % (time.time() - t_), flush=True)
    wet = dict(ch)
    for k, c in enumerate('rgb'):
        wet['M' + c], wet['G' + c], wet['E' + c] = Mw[..., k], Gw[..., k], Ew[..., k]
    # the lake's bed, where the scene shows it under the level at which the screen's own lake begins: there it is the lake already, and mirrors
    # what stands over it, broken a little by its ripples
    if js.get('bed'):
        e_ = 21.75 - (np.arange(H) + 0.5) / px
        z_ = cam + D * np.tan(np.radians(e_))[:, None]
        bed = ((z_ < js['bed'] - 0.02) | POOL) & (e_[:, None] < -0.42)
        first = np.where(bed.any(0), bed.argmax(0), H)                # its upper line at each bearing (smoothed: water lies level)
        first = np.minimum(first, np.round(gaussian_filter(first.astype(float), 3.0 * s_))).astype(int)
        I, J = np.nonzero(bed & (np.arange(H)[:, None] >= first[None, :]))
        rs = np.random.RandomState(9)
        waver = gaussian_filter(rs.standard_normal((H, W)), (0.5 * s_, 9.0 * s_))
        waver = waver / waver.std()
        J2 = np.clip(J + np.round(1.6 * s_ * waver[I, J]).astype(int), 0, W - 1)
        I2 = np.clip(2 * first[J] - I - 1 - np.round(0.8 * s_ * np.abs(waver[I, J])).astype(int), 0, H - 1)
        for c in ('Mr', 'Mg', 'Mb', 'Gr', 'Gg', 'Gb', 'Er', 'Eg', 'Eb'):
            v = gaussian_filter(wet[c], (0.8 * s_, 1.6 * s_))[I2, J2] * (0.80 + 0.10 * waver[I, J]).clip(0.55, 1.0)
            wet[c], dry[c] = wet[c].copy(), dry[c].copy()
            wet[c][I, J] = v
            dry[c][I, J] = v
        for d in (wet, dry):
            d['A'] = d['A'].copy()
            d['A'][I, J] = 1.0
        for m_ in (TAU, SPR, MIST):
            m_[I, J] = 0.0
    cov = ch['A'] > 0.5
    base = np.percentile(ch['S'][cov], 99.5)
    for (n, d) in (('dry.npz', dry), ('wet.npz', wet)):
        d['S'] = lum(np.stack([d['Mr'], d['Mg'], d['Mb']], -1))
        d['A'] = np.clip(d['A'], 0, 1)
        d['p99k'] = np.float32(np.percentile(d['S'][cov], 99.5) / base)
        np.savez(os.path.join(d_, n), **{k: v.astype(np.float16) if k not in ('D', 'p99k') else v for k, v in d.items()})
    o_ = np.maximum(1.0 - tm[..., None], 1e-3)
    np.savez(os.path.join(d_, 'live.npz'), tau=TAU, spray=SPR, across=ACR, phase=PHI, age=AGE, far=FAR, who=WHO, wm=WM, wl=WL, mist=MIST, plume=PLUME, cm=gm / o_, cl=lm / o_, D=ch['D'], side=side)
    print('wet: %d streams, %d clouds of mist' % (len(feet_all), len(pf)), flush=True)


# ---------- for the Quiet Screen ----------
def fill(v, on):
    """a map carried on past where it holds: each point beyond takes the nearest one's"""
    if on.all() or not on.any():
        return v
    at = distance_transform_edt(~on, return_distances=False, return_indices=True)
    return v[at[0], at[1]]


def seams(who, W):
    """0 where one stream's water meets another's, 1 a little away from there: the place and the moment jump from one to the other"""
    seam = np.zeros(who.shape, bool)
    seam[:, 1:] |= who[:, 1:] != who[:, :-1]
    seam[1:] |= who[1:] != who[:-1]
    if not seam.any():
        return np.ones(who.shape, np.float32)
    q = np.clip((distance_transform_edt(~seam) - 1.0) / (2.5 * W / 4096.0 + 1.0), 0, 1)
    return (q * q * (3 - 2 * q)).astype(np.float32)


def half(v, n=2):
    H, W = v.shape[0] // n * n, v.shape[1] // n * n
    v = v[:H, :W]
    return v.reshape((H // n, n, W // n, n) + v.shape[2:]).mean((1, 3))


def pack(night, day, pre, o):
    """PREFIX_flow.webp (red: the square root of how thick the water is; green: of its spray; blue: where across it is), PREFIX_path.webp (half
    size: the moment of the loop the water there left the lip, as a cosine and a sine, shorter where two streams meet; how long ago), PREFIX_air.webp (half size: the square
    root of how thick the mist is; how much of it the falls throw up; how far off the stream there is, in kilometres), PREFIX_wl.jpg and
    PREFIX_day_wl.jpg (a quarter of the size, four side by side: white water in the great light there; what the lamps add to it; the mist in
    the great light; what the lamps add to it; all as the screen shows them), PREFIX_still.jpg and PREFIX_day_still.jpg (1024 x 256: the land
    with its water at one moment, for the lake's mirror). The land itself (PREFIX_land.jpg and the rest) was exported from dry.npz; the wet
    export's pictures give the still ones (wet=WET_PREFIX) and the glow. Reads the land's own note (PREFIX.json) and adds its measures to it."""
    from PIL import Image
    import shutil
    import land_tone as T
    meta = json.load(open(pre + '.json'))
    lv = np.load(os.path.join(night, 'live.npz'))
    H, W = lv['tau'].shape
    c0 = int(round((45.0 + meta['az'][0]) / 90.0 * W))
    c1 = W - c0
    r0 = H - meta['size'][1]
    if [c1 - c0, H - r0] != meta['size'] or (c1 - c0) % 4 or (H - r0) % 4:
        sys.exit('the water (%d x %d) is not the size of its land %s, or does not divide by four' % (c1 - c0, H - r0, meta['size']))
    sl = (slice(r0, H), slice(c0, c1))
    b8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    exact = lambda a, f: Image.fromarray(a).save(f, 'WEBP', lossless=True, quality=100, method=6, exact=True)
    tau, spr = lv['tau'][sl], lv['spray'][sl]
    on = tau + spr > 0.003
    acr, phi, age, far = (fill(lv[k][sl], on) for k in ('across', 'phase', 'age', 'far'))
    keep = distance_transform_edt(~on) < 10
    exact(np.stack([b8(np.sqrt(tau / TAU_MAX)), b8(np.sqrt(spr / SPRAY_MAX)), b8(np.where(keep, acr, 0) / ACROSS)], -1), pre + '_flow.webp')
    # (the phase goes round: its cosine and its sine are averaged, not the phase itself. Where two streams meet, the place and the moment jump
    # from one to the other: there both are drawn in towards nothing, and the shader shows the water's average instead of its pattern)
    sure = half(seams(fill(lv['who'][sl], on), W))
    q = half(np.stack([np.cos(phi * 2 * np.pi), np.sin(phi * 2 * np.pi), np.clip(age / AGE_MAX, 0, 1)], -1))
    n = np.maximum(np.hypot(q[..., 0], q[..., 1]), 1e-6) / np.maximum(sure, 0.02)
    k2 = half(keep.astype(np.float32)) > 0
    exact(b8(np.stack([q[..., 0] / n * 0.5 + 0.5, q[..., 1] / n * 0.5 + 0.5, q[..., 2]], -1) * k2[..., None]), pre + '_path.webp')
    ms = half(lv['mist'][sl])
    exact(b8(np.stack([np.sqrt(ms / MIST_MAX), half(lv['plume'][sl]) * (ms > 0.004), half(far) / 1000.0 * k2], -1)), pre + '_air.webp')

    def lights(d_, out, opts):
        l = np.load(os.path.join(d_, 'live.npz'))
        dch = {k: v.astype(np.float32) for k, v in np.load(os.path.join(d_, 'dry.npz')).items()}
        f = os.path.join(d_, 'info.json')
        info = json.load(open(f)) if os.path.exists(f) else {}
        hz, rm = float(opts.get('haze_km', info.get('haze_km', 9.0))), tuple(info.get('moon_colour', T.RENDER_MOON))[:3]
        base = T.parts(dch, opts, hz, render_moon=rm)
        air = base['halo'] + base['glow'] * float(opts.get('dome', 1.0))                  # the lights' own glow lies over the water too
        rows = []
        for (gr, la, on_) in ((l['wm'], l['wl'], l['tau'] + l['spray'] > 0.02), (l['cm'], l['cl'], l['mist'] > 0.02)):
            z = np.zeros((H, W), np.float32)
            fake = dict(Mr=gr[..., 0], Mg=gr[..., 1], Mb=gr[..., 2], Gr=la[..., 0], Gg=la[..., 1], Gb=la[..., 2], Er=z, Eg=z, Eb=z, A=np.ones((H, W), np.float32),
                        D=l['D'].astype(np.float32), p99a=np.float32(base['p99']))
            q = T.parts(fake, opts, hz, render_moon=rm)
            a = T.tone(q['land'], q['expo'])
            b = np.clip(T.tone(q['land'] + q['G'] + air, q['expo']) - a, 0, 1)
            rows += [gaussian_filter(half(fill(v, on_)[sl], 4), (1, 1, 0)) for v in (a, b)]
        Image.fromarray(b8(np.concatenate(rows, 1))).save(out, quality=90, subsampling=0)
    note = dict(loop=LOOP, wide=WIDE, across=ACROSS, age=AGE_MAX, tau=TAU_MAX, spray=SPRAY_MAX, mist=MIST_MAX, side=float(lv['side']))
    small = lambda f: Image.open(f).convert('RGB').resize((1024, 256), Image.LANCZOS)
    lights(night, pre + '_wl.jpg', dict(a.split('=', 1) for a in o.get('night', '').split()))
    small(o['wet'] + '_land.jpg').save(pre + '_still.jpg', quality=88, subsampling=0)
    shutil.copy(o['wet'] + '_glow.jpg', pre + '_glow.jpg')
    if day != '-':
        note['sideDay'] = float(np.load(os.path.join(day, 'live.npz'))['side'])
        dd = dict(a.split('=', 1) for a in o.get('day', '').split())
        dd.setdefault('km', '1.5')
        dd.setdefault('sat', '1.10')
        lights(day, pre + '_day_wl.jpg', dd)
        small(o['wet'] + '_day_land.jpg').save(pre + '_day_still.jpg', quality=88, subsampling=0)
    meta['water'] = note
    meta.pop('flow', None)
    json.dump(meta, open(pre + '.json', 'w'), separators=(',', ':'))
    for f in ('_flow.webp', '_path.webp', '_air.webp', '_wl.jpg', '_day_wl.jpg', '_still.jpg', '_day_still.jpg'):
        if os.path.exists(pre + f):
            print('wrote', os.path.basename(pre + f), os.path.getsize(pre + f), Image.open(pre + f).size)


def pattern_block(out, seed=5):
    """the pattern as the Quiet Screen carries it (its block qsc-water-data): a picture of 1024 moments (rows) by four times 256 places across
    (four columns: the pattern as fine as it is, then made for points twice, four and eight times as wide, so that far water does not
    glitter); in each column four points either side repeat the other edge; its three colours are the three depths"""
    from PIL import Image
    p = pattern(seed)
    tiles = []
    for l in range(4):
        wide = WIDE / 248.0 * 2 ** l                                  # metres a point
        q = [gaussian_filter(k, (0.40 * wide / 16.0 / (LOOP / NS), 0.40 * wide / (WIDE / NU)), mode='wrap') for k in p]
        x = ((np.arange(256) - 4 + 0.5) / 248.0 % 1.0) * NU
        x0 = np.floor(x).astype(int)
        h = (x - x0).astype(np.float32)
        tiles.append(np.stack([k[:, x0 % NU] * (1 - h) + k[:, (x0 + 1) % NU] * h for k in q], -1))
    im = Image.fromarray((np.clip(np.concatenate(tiles, 1) / PMAX, 0, 1) * 255 + 0.5).astype(np.uint8))
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=88, subsampling=0, optimize=True)
    json.dump(dict(a='data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode('ascii'), m=dict(loop=LOOP, wide=WIDE, max=PMAX, depths=DEPTHS)), open(out, 'w'), separators=(',', ':'))
    im.save(os.path.splitext(out)[0] + '.png')
    print('the pattern', im.size, len(b.getvalue()), 'bytes; how much of it is past white: %.4f' % float((p > PMAX).mean()))


if __name__ == '__main__':
    a = [v for v in sys.argv[1:] if '=' not in v or os.path.exists(v)]
    o = dict(v.split('=', 1) for v in sys.argv[1:] if '=' in v and not os.path.exists(v))
    if a[0] == 'pattern':
        pattern_block(a[1], int(o.get('seed', 5)))
    elif a[0] == 'pack':
        pack(a[1], a[2], a[3], o)
    else:
        one_render(a[0], o)
