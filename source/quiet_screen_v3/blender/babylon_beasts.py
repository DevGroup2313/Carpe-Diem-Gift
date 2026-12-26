"""babylon_beasts.py: the three animals of Babylon's glazed bricks, as low relief (26 December 2026): the striding lion of the Processional Way, the bull
and the dragon (mushhushshu) of the Ishtar Gate. Each is drawn here from measures: bodies, legs, manes and tails as rounded shapes laid over one another,
the near ones higher than the far ones, each with its own colour. No relief is copied; the kinds of animal and their colours follow the descriptions of
the gate. beast(kind, step) gives the heights, the colours and the outline on a grid; python babylon_beasts.py OUT.png draws all three."""
import math, sys
import numpy as np

IVORY, GOLDEN, TURQ, BLACK, RUST, DEEP = (0.90, 0.85, 0.72), (0.83, 0.60, 0.24), (0.30, 0.62, 0.62), (0.10, 0.10, 0.11), (0.62, 0.32, 0.18), (0.62, 0.42, 0.15)


def cap(X, Y, p, q, r0, r1):
    vx, vy = q[0] - p[0], q[1] - p[1]
    t = np.clip(((X - p[0]) * vx + (Y - p[1]) * vy) / (vx * vx + vy * vy + 1e-9), 0.0, 1.0)
    return np.hypot(X - p[0] - t * vx, Y - p[1] - t * vy) - (r0 + (r1 - r0) * t)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def limb(X, Y, P, k=0.05):
    """a limb: [(x, y, r), ...], rounded where its pieces meet"""
    d = None
    for a, b in zip(P[:-1], P[1:]):
        c = cap(X, Y, a[:2], b[:2], a[2], b[2])
        d = c if d is None else smin(d, c, k)
    return d


def curve(P, n=24):
    """a smooth line through its points [(x, y, r), ...]"""
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        for t in np.linspace(0, 1, max(3, n // (len(P) - 1)), endpoint=False):
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return [tuple(q) for q in out]


def lion(X, Y):
    """2.3 m long, 1.25 m high, striding to the right"""
    L = lambda *P: limb(X, Y, P)
    parts = []
    parts.append(('far', L((0.50, 0.82, 0.17), (0.36, 0.52, 0.095), (0.15, 0.30, 0.058), (0.105, 0.09, 0.05), (0.20, 0.052, 0.052), (0.27, 0.045, 0.040)), 0.055, IVORY))
    parts.append(('far', L((1.44, 0.78, 0.15), (1.33, 0.48, 0.085), (1.22, 0.20, 0.062), (1.20, 0.085, 0.056), (1.33, 0.052, 0.052)), 0.055, IVORY))
    tail = curve([(0.36, 1.03, 0.050), (0.20, 0.98, 0.036), (0.06, 0.80, 0.030), (0.01, 0.58, 0.028), (-0.06, 0.45, 0.028), (-0.17, 0.47, 0.030)])
    parts.append(('tail', limb(X, Y, tail, 0.01), 0.05, IVORY))
    parts.append(('tuft', limb(X, Y, curve([(-0.13, 0.455, 0.040), (-0.20, 0.52, 0.052), (-0.215, 0.62, 0.018)]), 0.02), 0.06, GOLDEN))
    body = smin(L((0.52, 0.92, 0.215), (0.90, 0.90, 0.185), (1.35, 0.95, 0.235)), cap(X, Y, (0.45, 1.02), (1.30, 1.06), 0.13, 0.15), 0.06)
    parts.append(('body', body, 0.115, IVORY))
    parts.append(('haunch', smin(cap(X, Y, (0.53, 0.94), (0.60, 0.78), 0.205, 0.17), L((0.58, 0.80, 0.18), (0.76, 0.53, 0.112), (0.61, 0.29, 0.064), (0.625, 0.10, 0.055), (0.73, 0.056, 0.056), (0.82, 0.046, 0.042)), 0.06), 0.150, IVORY))
    parts.append(('shoulder', smin(cap(X, Y, (1.44, 0.98), (1.50, 0.80), 0.20, 0.155), L((1.50, 0.82, 0.155), (1.66, 0.52, 0.090), (1.76, 0.22, 0.066), (1.80, 0.090, 0.060), (1.92, 0.056, 0.056), (2.00, 0.046, 0.042)), 0.06), 0.150, IVORY))
    mane = smin(smin(cap(X, Y, (1.42, 1.09), (1.74, 1.16), 0.20, 0.262), cap(X, Y, (1.68, 0.96), (1.74, 0.76), 0.200, 0.085), 0.06), cap(X, Y, (1.32, 1.10), (1.14, 1.06), 0.13, 0.06), 0.08)
    parts.append(('mane', mane, 0.175, GOLDEN))
    head = smin(smin(cap(X, Y, (1.86, 1.19), (1.93, 1.20), 0.150, 0.132), cap(X, Y, (1.97, 1.155), (2.09, 1.135), 0.112, 0.100), 0.04), cap(X, Y, (1.84, 1.05), (1.92, 1.04), 0.085, 0.06), 0.05)
    parts.append(('head', head, 0.200, IVORY))
    parts.append(('jaw', cap(X, Y, (1.92, 0.985), (2.07, 0.955), 0.056, 0.044), 0.165, IVORY))
    parts.append(('mouth', cap(X, Y, (1.95, 1.045), (2.09, 1.015), 0.046, 0.036), 0.090, RUST))
    parts.append(('ear', cap(X, Y, (1.80, 1.345), (1.775, 1.385), 0.056, 0.044), 0.215, IVORY))
    return parts, dict(eye=(1.960, 1.250, 0.022), nose=(2.165, 1.185, 0.030), strands=('mane', (1.86, 1.16)))


def bull(X, Y):
    """2.1 m long, 1.6 m to the horn's tip: a wild bull walking to the right"""
    L = lambda *P: limb(X, Y, P)
    parts = []
    parts.append(('far', L((0.44, 0.88, 0.16), (0.33, 0.55, 0.090), (0.19, 0.30, 0.055), (0.17, 0.12, 0.048), (0.20, 0.050, 0.056)), 0.055, GOLDEN))
    parts.append(('far', L((1.32, 0.82, 0.14), (1.22, 0.52, 0.080), (1.13, 0.28, 0.054), (1.10, 0.12, 0.047), (1.13, 0.050, 0.055)), 0.055, GOLDEN))
    parts.append(('tail', limb(X, Y, curve([(0.28, 1.16, 0.040), (0.17, 1.06, 0.030), (0.125, 0.80, 0.026), (0.11, 0.56, 0.024)]), 0.01), 0.05, GOLDEN))
    parts.append(('tuft', limb(X, Y, [(0.11, 0.56, 0.030), (0.105, 0.44, 0.052), (0.10, 0.33, 0.016)], 0.02), 0.06, TURQ))
    body = smin(L((0.50, 1.00, 0.235), (0.90, 0.95, 0.225), (1.34, 1.02, 0.270)), cap(X, Y, (0.45, 1.13), (1.32, 1.20), 0.11, 0.14), 0.07)
    parts.append(('body', body, 0.120, GOLDEN))
    parts.append(('back', limb(X, Y, curve([(0.42, 1.235, 0.026), (0.90, 1.20, 0.026), (1.25, 1.31, 0.034), (1.55, 1.42, 0.034)]), 0.01), 0.150, TURQ))
    parts.append(('haunch', smin(cap(X, Y, (0.50, 1.00), (0.56, 0.84), 0.21, 0.165), L((0.55, 0.86, 0.17), (0.68, 0.56, 0.098), (0.56, 0.30, 0.058), (0.56, 0.12, 0.050), (0.595, 0.050, 0.058)), 0.06), 0.150, GOLDEN))
    parts.append(('shoulder', smin(cap(X, Y, (1.36, 1.04), (1.42, 0.86), 0.215, 0.155), L((1.42, 0.88, 0.155), (1.53, 0.55, 0.086), (1.56, 0.29, 0.058), (1.575, 0.12, 0.050), (1.61, 0.050, 0.058)), 0.06), 0.150, GOLDEN))
    neck = smin(cap(X, Y, (1.42, 1.14), (1.70, 1.28), 0.215, 0.140), cap(X, Y, (1.52, 0.98), (1.66, 1.10), 0.12, 0.10), 0.06)
    parts.append(('neck', neck, 0.165, GOLDEN))
    parts.append(('beard', limb(X, Y, curve([(1.36, 0.80, 0.030), (1.52, 0.80, 0.040), (1.66, 0.96, 0.040), (1.76, 1.10, 0.030)]), 0.01), 0.170, TURQ))
    head = smin(cap(X, Y, (1.76, 1.32), (1.86, 1.27), 0.128, 0.105), cap(X, Y, (1.88, 1.22), (1.97, 1.05), 0.082, 0.066), 0.05)
    parts.append(('head', head, 0.200, GOLDEN))
    parts.append(('ear', cap(X, Y, (1.70, 1.42), (1.60, 1.45), 0.042, 0.020), 0.210, GOLDEN))
    parts.append(('horn', limb(X, Y, curve([(1.80, 1.42, 0.034), (1.92, 1.48, 0.030), (2.02, 1.58, 0.024), (2.00, 1.72, 0.012)]), 0.005), 0.215, TURQ))
    return parts, dict(eye=(1.855, 1.295, 0.020), nose=(2.005, 1.045, 0.020), hoofs=TURQ)


def dragon(X, Y):
    """2.0 m long, 1.95 m high: a scaled body, a snake's head and tongue, a lion's forefeet, an eagle's hind feet, a tail that stands up with a sting"""
    L = lambda *P: limb(X, Y, P)
    parts = []
    parts.append(('far', L((0.46, 0.86, 0.125), (0.35, 0.60, 0.072), (0.185, 0.33, 0.040), (0.19, 0.12, 0.034), (0.21, 0.060, 0.036)), 0.055, IVORY))
    parts.append(('claw', smin(cap(X, Y, (0.21, 0.050), (0.33, 0.028), 0.026, 0.014), cap(X, Y, (0.20, 0.050), (0.13, 0.026), 0.022, 0.012), 0.01), 0.05, GOLDEN))
    parts.append(('far', L((1.24, 0.86, 0.105), (1.14, 0.56, 0.066), (1.05, 0.26, 0.050), (1.04, 0.095, 0.046), (1.14, 0.050, 0.048)), 0.055, IVORY))
    tail = curve([(0.42, 1.02, 0.060), (0.26, 1.06, 0.045), (0.13, 1.20, 0.036), (0.10, 1.40, 0.029), (0.155, 1.56, 0.022), (0.13, 1.68, 0.018)])
    parts.append(('tail', limb(X, Y, tail, 0.01), 0.07, IVORY))
    parts.append(('sting', smin(cap(X, Y, (0.13, 1.68), (0.06, 1.75), 0.026, 0.008), cap(X, Y, (0.13, 1.68), (0.19, 1.77), 0.022, 0.006), 0.01), 0.07, GOLDEN))
    body = smin(L((0.50, 0.95, 0.165), (0.88, 0.92, 0.145), (1.26, 0.98, 0.180)), cap(X, Y, (0.46, 1.03), (1.24, 1.08), 0.08, 0.10), 0.05)
    parts.append(('body', body, 0.110, IVORY))
    parts.append(('haunch', smin(cap(X, Y, (0.50, 0.96), (0.56, 0.84), 0.155, 0.125), L((0.56, 0.86, 0.13), (0.70, 0.60, 0.078), (0.565, 0.33, 0.042), (0.575, 0.12, 0.036), (0.60, 0.060, 0.038)), 0.05), 0.140, IVORY))
    parts.append(('claw', smin(smin(cap(X, Y, (0.60, 0.050), (0.74, 0.030), 0.028, 0.014), cap(X, Y, (0.60, 0.050), (0.70, 0.075), 0.022, 0.010), 0.01), cap(X, Y, (0.58, 0.050), (0.50, 0.026), 0.022, 0.012), 0.01), 0.09, GOLDEN))
    parts.append(('shoulder', smin(cap(X, Y, (1.29, 1.00), (1.34, 0.86), 0.155, 0.115), L((1.34, 0.88, 0.115), (1.45, 0.58, 0.070), (1.50, 0.27, 0.053), (1.505, 0.095, 0.048), (1.60, 0.052, 0.050), (1.67, 0.042, 0.036)), 0.05), 0.140, IVORY))
    neck = limb(X, Y, curve([(1.30, 1.06, 0.150), (1.47, 1.24, 0.108), (1.585, 1.45, 0.082), (1.64, 1.64, 0.074)]), 0.03)
    parts.append(('neck', neck, 0.150, IVORY))
    parts.append(('curl', smin(cap(X, Y, (1.50, 1.60), (1.43, 1.48), 0.032, 0.020), cap(X, Y, (1.44, 1.44), (1.35, 1.33), 0.030, 0.018), 0.01), 0.120, GOLDEN))
    head = smin(cap(X, Y, (1.67, 1.71), (1.75, 1.72), 0.088, 0.074), cap(X, Y, (1.78, 1.71), (1.94, 1.675), 0.056, 0.036), 0.04)
    parts.append(('head', head, 0.180, IVORY))
    parts.append(('horn', limb(X, Y, curve([(1.68, 1.78, 0.026), (1.69, 1.90, 0.021), (1.64, 1.98, 0.012)]), 0.005), 0.185, GOLDEN))
    parts.append(('ear', cap(X, Y, (1.61, 1.78), (1.55, 1.85), 0.030, 0.012), 0.185, GOLDEN))
    parts.append(('tongue', smin(smin(cap(X, Y, (1.96, 1.660), (2.05, 1.650), 0.012, 0.010), cap(X, Y, (2.05, 1.650), (2.12, 1.690), 0.010, 0.006), 0.005), cap(X, Y, (2.05, 1.650), (2.12, 1.612), 0.010, 0.006), 0.005), 0.06, RUST))
    return parts, dict(eye=(1.775, 1.735, 0.017), scales=('body', 'neck', 'haunch', 'shoulder', 'tail'))


SIZE = dict(lion=(-0.28, 2.26, 0.0, 1.46), bull=(0.0, 2.10, 0.0, 1.78), dragon=(0.0, 2.16, 0.0, 2.04))
MAKE = dict(lion=lion, bull=bull, dragon=dragon)


def beast(kind, step=0.02, mane=GOLDEN, body=None):
    """-> x (nx), y (ny), height (ny, nx) in metres over the wall, colour (ny, nx, 3), inside (ny, nx)"""
    x0, x1, y0, y1 = SIZE[kind]
    x, y = np.arange(x0, x1 + step * 0.5, step), np.arange(y0, y1 + step * 0.5, step)
    X, Y = np.meshgrid(x, y)
    parts, ex = MAKE[kind](X, Y)
    H = np.zeros(X.shape)
    C_ = np.zeros(X.shape + (3,))
    who = np.full(X.shape, -1)
    for i, (nm, d, amp, col) in enumerate(parts):
        ins = np.maximum(-d, 0.0)
        s = 0.030 + 0.14 * amp
        h = np.where(d < 0, amp * (0.34 + 0.66 * (1.0 - np.exp(-ins / s))), 0.0)
        c = np.array(col if not (body and col is IVORY) else body, float)
        if nm in ('mane', 'tuft') and kind == 'lion':
            c = np.array(mane, float)
        up = h > H
        H = np.where(up, h, H)
        C_ = np.where(up[..., None], c, C_)
        who = np.where(up, i, who)
    names = [p[0] for p in parts]
    if 'strands' in ex:                                            # the mane's locks, combed away from the face
        nm, (cx, cy) = ex['strands']
        m = np.isin(who, [i for i, n in enumerate(names) if n in (nm, 'tuft')])
        a, r = np.arctan2(Y - cy, X - cx), np.hypot(X - cx, Y - cy)
        w = 0.5 + 0.5 * np.sin(30.0 * a + 3.0 * np.sin(r * 16.0 + 2.0 * a))
        H = np.where(m, H - 0.030 * w, H)
        C_ = np.where(m[..., None], C_ * (1.08 - 0.45 * w[..., None]), C_)
    if 'scales' in ex:                                             # rows of scales
        m = np.isin(who, [i for i, n in enumerate(names) if n in ex['scales']])
        w = np.abs(np.sin(X * 62.0 + (np.floor(Y * 24.0) % 2) * 1.57)) * np.abs(np.sin(Y * 75.4))
        H = np.where(m, H - 0.010 * (1 - w), H)
        C_ = np.where(m[..., None], C_ * (0.80 + 0.26 * w[..., None]), C_)
    if 'hoofs' in ex:
        m = (Y < 0.105) & (H > 0)
        C_ = np.where(m[..., None], np.array(ex['hoofs']), C_)
    # the far limbs a little darker, a soft dark line where one part lies over another
    far = np.isin(who, [i for i, n in enumerate(names) if n in ('far',)])
    C_ = np.where(far[..., None], C_ * 0.86, C_)
    for k in ('eye', 'nose'):
        if k in ex:
            cx, cy, r = ex[k]
            C_ = np.where((np.hypot(X - cx, Y - cy) < r)[..., None], np.array(BLACK), C_)
    return x, y, H, np.clip(C_, 0, 1), H > 0


if __name__ == '__main__':
    from PIL import Image
    P = []
    for k in ('lion', 'bull', 'dragon'):
        x, y, H, C_, ins = beast(k, 0.004)
        gy, gx = np.gradient(H, 0.004)
        n = np.stack([-gx, -gy, np.ones_like(H)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        l = np.array((-0.45, 0.62, 0.64))
        sh = np.clip((n * l).sum(-1), 0, 1) * 1.15 + 0.22
        bg = np.array((0.08, 0.30, 0.52))
        im = np.where(ins[..., None], C_, bg) * sh[..., None]
        im = (np.clip(im, 0, 1) * 255).astype(np.uint8)[::-1]
        P.append(im)
    W, Hh = sum(p.shape[1] for p in P) + 40, max(p.shape[0] for p in P)
    o = np.zeros((Hh, W, 3), np.uint8)
    o[:] = (15, 45, 80)
    a = 0
    for p in P:
        o[Hh - p.shape[0]:, a:a + p.shape[1]] = p
        a += p.shape[1] + 20
    Image.fromarray(o).save(sys.argv[1])
    print(o.shape)
