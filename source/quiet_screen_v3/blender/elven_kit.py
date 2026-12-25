"""The shapes the elven halls are made of (25 December 2026), for the hidden valley (land_hidden.py) and, later, the city to walk in.

The owner's words (21 December 2026): "Please use these pictures as inspiration for the Elven valley and its open explorable, interactive
and navigable open world city". Only qualities are taken from the pictures: steep roofs swept out at the eaves, carved boards along
the gables, tall pointed windows with branching bars, slender columns like stems, galleries in tiers over the water, tall slim
towers, open round pavilions, long thin bridges. Every shape here is this file's own design, made of measures alone; it copies no
film, drawing or model.

Everything is built into a land_real.Builder, face by face, in metres. A place is an At: a to the right along the front, d away
behind the front, z up from its floor."""
import math, random
import numpy as np
import land_lib as L
import land_kit as K
import land_real as LR

# pale stones, slates and carved trim (linear colours; the scans add the grain)
STONES = [LR.srgb(0.86, 0.80, 0.69), LR.srgb(0.83, 0.77, 0.67), LR.srgb(0.88, 0.83, 0.74), LR.srgb(0.80, 0.75, 0.67), LR.srgb(0.85, 0.77, 0.63)]
SLATES = [LR.srgb(0.36, 0.45, 0.47), LR.srgb(0.33, 0.41, 0.45), LR.srgb(0.40, 0.47, 0.45), LR.srgb(0.37, 0.43, 0.40), LR.srgb(0.42, 0.45, 0.46)]
COPPER = [LR.srgb(0.40, 0.56, 0.52), LR.srgb(0.44, 0.58, 0.55)]
TIMBER = LR.srgb(0.46, 0.33, 0.21)
CARVED = LR.srgb(0.80, 0.70, 0.52)
GOLD = (1.0, 0.70, 0.36)
HONEY = (1.0, 0.60, 0.26)
CANDLE = (1.0, 0.76, 0.46)


class At:
    """a place and a turn: local (a, d, z) to the world"""
    def __init__(self, x, y, z, yaw=0.0):
        self.x, self.y, self.z, self.yaw = float(x), float(y), float(z), float(yaw)
        self.c, self.s = math.cos(yaw), math.sin(yaw)

    def p(self, a, d, z=0.0):
        return (self.x + a * self.c - d * self.s, self.y + a * self.s + d * self.c, self.z + z)

    def sub(self, a, d, z=0.0, turn=0.0):
        q = self.p(a, d, z)
        return At(q[0], q[1], q[2], self.yaw + turn)

    def faces_eye(self, least=0.05):
        """whether its front can be seen from the eye (at the origin)"""
        nx, ny = self.s, -self.c              # where the front looks: local -d
        r = math.hypot(self.x, self.y)
        return (-self.x * nx - self.y * ny) / max(r, 1e-6) > least


# ---------- small shapes ----------
def strip(B, P, Q, bid=0.0, kind=None, col=None, uvp=None, uvq=None, closed=False, top=None):
    """quads between two lines of points"""
    n = len(P)
    F = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
    U = None if uvp is None else [[uvp[i], uvp[i + 1], uvq[i + 1], uvq[i]] for i in range(n - 1)]
    if closed:
        F.append([n - 1, 0, n, 2 * n - 1])
        if U is not None:
            U.append([uvp[-1], uvp[0], uvq[0], uvq[-1]])
    B.add(list(P) + list(Q), F, U, bid, kind=kind, col=col, top=top)


_BF = [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [0, 1, 2, 3], [7, 6, 5, 4]]


def bars(B, segs, w, bid=0.0, kind=None, col=None, d=None):
    """square-cut bars, many at once: segs [(p, q), ...], w across (d: deep, if not as wide)"""
    V, F = [], []
    for (p, q) in segs:
        P, Q = np.asarray(p, float), np.asarray(q, float)
        v = Q - P
        ln = float(np.linalg.norm(v))
        if ln < 1e-6:
            continue
        v /= ln
        h0 = np.array((0.0, 0.0, 1.0)) if abs(v[2]) < 0.95 else np.array((1.0, 0.0, 0.0))
        s = np.cross(v, h0)
        s /= np.linalg.norm(s)
        u = np.cross(s, v)
        a, b = w / 2.0, (d if d is not None else w) / 2.0
        o = len(V)
        for e in (P, Q):
            V += [tuple(e + s * a + u * b), tuple(e - s * a + u * b), tuple(e - s * a - u * b), tuple(e + s * a - u * b)]
        F += [[o + i for i in f] for f in _BF]
    if F:
        B.add(V, F, None, bid, kind=kind, col=col)


def slab(B, at, a0, a1, d0, d1, z0, z1, bid=0.0, kind=None, col=None, top=None):
    """a block, from (a0, d0, z0) to (a1, d1, z1)"""
    V = [at.p(a, d, z) for z in (z0, z1) for (a, d) in ((a0, d0), (a1, d0), (a1, d1), (a0, d1))]
    B.add(V, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], None, bid, kind=kind, col=col,
          top=[z1 - z0] * 4 + [0.0, 0.0] if top is None else top)


def stem(B, x, y, z, h, r, bid=0.0, seg=8, kind=None, col=None):
    """a slender column like a stem: a small round foot, a shaft drawn in at its middle, a head opening like a bud"""
    k0, c0 = B.cur['kind'], B.cur['col']
    if kind is not None:
        B.cur['kind'] = kind
    if col is not None:
        B.cur['col'] = col
    K.lathe(B, x, y, [(1.8 * r, z), (1.8 * r, z + 0.9 * r), (1.25 * r, z + 1.4 * r), (r, z + 2.6 * r), (0.86 * r, z + 0.5 * h),
                      (0.92 * r, z + h - 3.6 * r), (1.25 * r, z + h - 2.0 * r), (1.95 * r, z + h - 0.5 * r), (1.95 * r, z + h)], seg=seg, bid=bid)
    B.cur['kind'], B.cur['col'] = k0, c0


def arch(w, zs, rise, n=12):
    """a pointed arch over an opening w wide: from its left springing, over its point, to its right: [(a, z), ...]"""
    m = max(2, n // 2)
    right = []
    for i in range(m + 1):
        t = math.radians(60.0) * (1.0 - i / m)
        right.append((-w / 2.0 + w * math.cos(t), zs + rise * math.sin(t) / 0.8660254))
    return [(-a, z) for a, z in right[:0:-1]] + right


def arch_bay(B, at, a0, a1, zs, rise, zt, th, bid=0.0, margin=0.0, kind=None, col=None, n=12, back=True):
    """the wall over an arched opening between a0 and a1 (springing at zs, the wall's top at zt), th thick"""
    m = (a0 + a1) / 2.0
    c = arch(a1 - a0 - 2.0 * margin, zs, rise, n)
    if margin > 0:
        c = [(a0 - m, zs)] + c + [(a1 - m, zs)]
    lf, tf = [at.p(m + a, 0.0, z) for a, z in c], [at.p(m + a, 0.0, zt) for a, z in c]
    lb, tb = [at.p(m + a, th, z) for a, z in c], [at.p(m + a, th, zt) for a, z in c]
    strip(B, lf, tf, bid, kind, col)
    if back:
        strip(B, tb, lb, bid, kind, col)
    strip(B, lb, lf, bid, kind, col)
    # a moulding along the arch's edge
    e = [(m + a, z) for a, z in c]
    bars(B, [(at.p(p[0], -0.05, p[1]), at.p(q[0], -0.05, q[1])) for p, q in zip(e[:-1], e[1:])], 0.13, bid, kind, col)


def pane(B, at, a, z, w, h, rise, lit, col, bid=0.0, proud=0.05, n=10):
    """a pointed window's glass, on the wall's face"""
    c = arch(w, z + h - rise, rise, n)
    pts = [(-w / 2.0, z)] + c + [(w / 2.0, z)]
    V = [at.p(a + p, -proud, q) for p, q in pts]
    U = [(p / w + 0.5, (q - z) / h) for p, q in pts]
    F = list(range(len(V)))
    v = np.asarray(V)
    nrm = np.cross(v[len(v) // 2] - v[0], v[-1] - v[0])
    if nrm[0] * at.s + nrm[1] * -at.c < 0:
        F, U = F[::-1], U[::-1]
    B.add(V, [F], [U], bid, kind=LR.OPENING, col=col, lit=lit, top=0.0)


def lancet(B, at, a, z, w, h, lit=0.0, col=GOLD, lights=2, bid=0.0, trim=None, frame=0.15, proud=0.05, bar=0.07):
    """a tall pointed window: its glass, a frame of carved stone, bars that branch into small arches at its head"""
    rise = min(w * 0.95, h * 0.5)
    zs = z + h - rise
    pane(B, at, a, z, w, h, rise, lit, col, bid, proud)
    c = [(-w / 2.0, z)] + arch(w, zs, rise, 10) + [(w / 2.0, z)]
    d = -proud - 0.07
    bars(B, [(at.p(a + p[0], d, p[1]), at.p(a + q[0], d, q[1])) for p, q in zip(c[:-1], c[1:])], frame, bid, LR.STONE, trim)
    bars(B, [(at.p(a - w / 2.0 - 0.12, d - 0.05, z - 0.05), at.p(a + w / 2.0 + 0.12, d - 0.05, z - 0.05))], frame * 1.3, bid, LR.STONE, trim)
    if lights > 1:
        S = []
        lw = w / lights
        zz = zs - 0.05
        for k in range(1, lights):
            x = -w / 2.0 + k * lw
            S.append((at.p(a + x, d + 0.03, z), at.p(a + x, d + 0.03, zz)))
        for k in range(lights):
            x = -w / 2.0 + (k + 0.5) * lw
            q = arch(lw, zz, lw * 0.95, 6)
            S += [(at.p(a + x + p0[0], d + 0.03, p0[1]), at.p(a + x + p1[0], d + 0.03, p1[1])) for p0, p1 in zip(q[:-1], q[1:])]
        # from the small arches' points, two bars that cross toward the great arch's point
        if lights == 2:
            S += [(at.p(a - lw / 2, d + 0.03, zz + lw * 0.95), at.p(a, d + 0.03, zs + rise * 0.92)),
                  (at.p(a + lw / 2, d + 0.03, zz + lw * 0.95), at.p(a, d + 0.03, zs + rise * 0.92))]
        n = int((zz - z) / 1.25)
        for k in range(1, n + 1):
            zt = z + k * (zz - z) / (n + 1)
            S.append((at.p(a - w / 2.0, d + 0.03, zt), at.p(a + w / 2.0, d + 0.03, zt)))
        bars(B, S, bar, bid, LR.WOOD, TIMBER)


def balustrade(B, pts, h=1.05, step=0.52, post=4.2, bid=0.0, kind=None, col=None):
    """a balustrade along a line of points on the floor: rails, thin balusters, a post with a small bud every few metres"""
    S0, S1, S2 = [], [], []
    acc = 0.0
    for p, q in zip(pts[:-1], pts[1:]):
        P, Q = np.asarray(p, float), np.asarray(q, float)
        ln = float(np.linalg.norm(Q - P))
        if ln < 1e-3:
            continue
        up = np.array((0.0, 0.0, 1.0))
        S0.append((P + up * (h - 0.08), Q + up * (h - 0.08)))
        S1.append((P + up * 0.13, Q + up * 0.13))
        t = (step - acc % step) % step
        while t < ln:
            e = P + (Q - P) * t / ln
            S2.append((e + up * 0.13, e + up * (h - 0.1)))
            t += step
        acc += ln
    bars(B, S0, 0.19, bid, kind, col)
    bars(B, S1, 0.13, bid, kind, col)
    bars(B, S2, 0.085, bid, kind, col)
    # posts
    tot, nxt = 0.0, 0.0
    PO = []
    for p, q in zip(pts[:-1], pts[1:]):
        P, Q = np.asarray(p, float), np.asarray(q, float)
        ln = float(np.linalg.norm(Q - P))
        while nxt <= tot + ln + 1e-6 and ln > 1e-3:
            PO.append(P + (Q - P) * (nxt - tot) / ln)
            nxt += post
        tot += ln
    PO.append(np.asarray(pts[-1], float))
    for e in PO:
        bars(B, [(e, e + np.array((0.0, 0.0, h + 0.12)))], 0.27, bid, kind, col)
        K.lathe(B, e[0], e[1], [(0.10, e[2] + h + 0.12), (0.17, e[2] + h + 0.27), (0.10, e[2] + h + 0.42), (0.0, e[2] + h + 0.62)], seg=6, bid=bid, cap=False)
    return PO


# ---------- roofs ----------
def _sweep(u):
    """a roof's rise over its half width: steep at the ridge, swept out at the eaves (u: 0 the ridge, 1 the eave)"""
    return 0.52 * (1.0 - u) + 0.48 * (1.0 - u) ** 2.3


def swept_gable(B, at, w, l, H, over=1.3, gable=1.5, th=0.26, lift=0.55, col=None, trim=CARVED, wall=None, bid=0.0, crest=True, n=10, m=9,
                truss=True, back=True):
    """a steep roof, its ridge running back from the front (at: the middle of the front wall's top), swept out at the eaves and lifted a
    little at both ends; carved boards along its gables, curling up at their feet and crossing at the point under a finial; an open
    pointed arch of timber within the gable. Returns the ridge's height over the wall's top"""
    hw = w / 2.0 + over
    uw = (w / 2.0) / hw
    s0 = H * _sweep(uw) - th
    d0, d1 = -gable, l + (gable if back else 0.0)
    col = SLATES[0] if col is None else col

    def z(u, t):
        return H * _sweep(u) - s0 + lift * (2.0 * t - 1.0) ** 2 * (1.0 - 0.6 * u)
    us = [i / n for i in range(n + 1)]
    ts = [j / m for j in range(m + 1)]
    sl = [0.0]
    for i in range(1, n + 1):
        sl.append(sl[-1] + math.hypot(hw / n, z(us[i], 0.5) - z(us[i - 1], 0.5)))
    for sg in (-1.0, 1.0):
        for lay in (0.0, -th):
            V, F, U = [], [], []
            for i, u in enumerate(us):
                for j, t in enumerate(ts):
                    V.append(at.p(sg * u * hw, d0 + (d1 - d0) * t, z(u, t) + lay))
            q = m + 1
            for i in range(n):
                for j in range(m):
                    F.append([i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j])
                    U.append([(d0 + (d1 - d0) * ts[jj], -sl[ii]) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))])
            B.add(V, F, U, bid, kind=LR.TILES if lay == 0.0 else LR.WOOD, col=col if lay == 0.0 else TIMBER, top=0.0)
        # the eave's edge, and a carved board under it
        e0 = [at.p(sg * hw, d0 + (d1 - d0) * t, z(1.0, t) + 0.02) for t in ts]
        e1 = [at.p(sg * hw, d0 + (d1 - d0) * t, z(1.0, t) - th - 0.10) for t in ts]
        strip(B, e0, e1, bid, LR.WOOD, trim)
    ends = ((d0, 0.0, -1.0),) + (((d1, 1.0, 1.0),) if back else ())
    for (dd, t, sg_d) in ends:
        line = []
        for k in range(-(n + 3), n + 4):
            u = abs(k) / n
            sg = -1.0 if k < 0 else 1.0
            if u <= 1.0:
                line.append((sg * u * hw, z(u, t)))
            else:                                       # past the eave, the board curls up
                e = (u - 1.0) * n / 3.0
                line.append((sg * hw * (1.0 + 0.10 * e), z(1.0, t) + 0.62 * e ** 1.8))
        hb = 0.58
        o = dd + sg_d * 0.10
        for (dz0, dz1, dep) in ((0.16, 0.16 - hb, 0.20), (0.24, 0.10, 0.34)):
            f0 = [at.p(a, o + sg_d * dep, zz + dz0) for a, zz in line]
            f1 = [at.p(a, o + sg_d * dep, zz + dz1) for a, zz in line]
            g0 = [at.p(a, o, zz + dz0) for a, zz in line]
            g1 = [at.p(a, o, zz + dz1) for a, zz in line]
            strip(B, f0, f1, bid, LR.WOOD, trim)
            strip(B, g0, f0, bid, LR.WOOD, trim)
            strip(B, f1, g1, bid, LR.WOOD, trim)
        # the finial where the boards meet
        ap = at.p(0.0, dd + sg_d * 0.2, 0.0)
        zr = at.z + z(0.0, t)
        k0, c0 = B.cur['kind'], B.cur['col']
        B.cur['kind'], B.cur['col'] = LR.GILT, (0.9, 0.7, 0.35)
        K.lathe(B, ap[0], ap[1], [(0.17, zr - 0.5), (0.24, zr + 0.1), (0.10, zr + 0.5), (0.19, zr + 0.85), (0.07, zr + 1.2), (0.0, zr + 2.4)], seg=6, bid=bid, cap=False)
        B.cur['kind'], B.cur['col'] = k0, c0
        if truss:
            # an open pointed arch of timber within the gable, tied to the boards by short struts
            zi = z(0.0, t)
            q = []
            for k in range(-9, 10):
                u = abs(k) / 9.0 * uw
                q.append((math.copysign(u * hw * 0.80, k) if k else 0.0, max(z(u, t), 0.0) * 0.74 - 0.10))
            ob = o + sg_d * 0.12
            S = [(at.p(p0[0], ob, p0[1]), at.p(p1[0], ob, p1[1])) for p0, p1 in zip(q[:-1], q[1:])]
            bars(B, S, 0.20, bid, LR.WOOD, trim)
            S = []
            for k in range(1, len(q) - 1):
                if k % 2:
                    a, zz = q[k]
                    u = min(abs(a) / hw + 0.10, 0.98)
                    S.append((at.p(a, ob, zz), at.p(math.copysign(u * hw, a) if abs(a) > 1e-6 else 0.0, ob, z(u, t) - 0.35)))
            S.append((at.p(0.0, ob, zi * 0.74 - 0.2), at.p(0.0, ob, zi - 0.3)))
            bars(B, S, 0.13, bid, LR.WOOD, trim)
    # the gable's wall under the roof
    if wall is not None:
        for (dd, t) in (((0.0, 0.5),) + (((l, 0.5),) if back else ())):
            zs = [(sg * u * hw) for sg, u in [(-1.0, uw * (1 - i / 8.0)) for i in range(9)] + [(1.0, uw * i / 8.0) for i in range(1, 9)]]
            up = [at.p(a, dd, max(z(abs(a) / hw, t) - th + 0.02, 0.0)) for a in zs]
            lo = [at.p(a, dd, -0.02) for a in zs]
            strip(B, lo, up, bid, wall[0], wall[1])
    # the ridge: a beam, small spikes along it
    rb = [at.p(0.0, d0 + (d1 - d0) * t, z(0.0, t) + 0.06) for t in ts]
    bars(B, list(zip(rb[:-1], rb[1:])), 0.26, bid, LR.WOOD, trim)
    if crest:
        k0, c0 = B.cur['kind'], B.cur['col']
        B.cur['kind'], B.cur['col'] = LR.WOOD, trim
        nk = int((d1 - d0) / 0.9)
        for k in range(1, nk):
            t = k / nk
            q = at.p(0.0, d0 + (d1 - d0) * t, z(0.0, t) + 0.10)
            K.lathe(B, q[0], q[1], [(0.05, q[2]), (0.12, q[2] + 0.20), (0.0, q[2] + 0.52)], seg=4, bid=bid, cap=False)
        B.cur['kind'], B.cur['col'] = k0, c0
    return z(0.0, 0.5)


def spire(B, x, y, z, r, h, bid=0.0, seg=8, kind=None, col=None, ribs=None, phase=0.0, pw=1.55):
    """a slender spire, drawn in like a flower's stalk; ribs along its edges; a gilded point"""
    k0, c0 = B.cur['kind'], B.cur['col']
    if kind is not None:
        B.cur['kind'] = kind
    if col is not None:
        B.cur['col'] = col
    n = 9
    prof = [(r * (1.0 - i / n) ** pw + 0.05, z + h * i / n) for i in range(n + 1)]
    K.lathe(B, x, y, prof, seg=seg, bid=bid, phase=phase)
    if ribs is not None:
        S = []
        for j in range(seg):
            a = 2 * math.pi * (j + phase) / seg
            for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
                S.append(((x + (r0 + 0.03) * math.cos(a), y + (r0 + 0.03) * math.sin(a), z0), (x + (r1 + 0.03) * math.cos(a), y + (r1 + 0.03) * math.sin(a), z1)))
        bars(B, S, max(0.10, 0.045 * r), bid, LR.STONE, ribs)
    B.cur['kind'], B.cur['col'] = LR.GILT, (0.9, 0.7, 0.35)
    k = max(0.6, r * 0.35)
    K.lathe(B, x, y, [(0.06, z + h - 0.1), (0.16 * k, z + h + 0.25 * k), (0.05, z + h + 0.55 * k), (0.0, z + h + 2.0 * k)], seg=6, bid=bid, cap=False)
    B.cur['kind'], B.cur['col'] = k0, c0


# ---------- buildings ----------
class Hands:
    """what every building needs: where its shapes go (B), where its lamps go (lamp(x, y, z, kind, colour)), its chance"""
    def __init__(self, B, lamp, seed=7, lit=0.62):
        self.B, self.lamp, self.lit = B, lamp, lit
        self.rnd = random.Random(seed)

    def glow(self, much=1.0):
        """a window's lamplight: its strength and colour (0: a dark room)"""
        r = self.rnd
        if r.random() > self.lit * much:
            return 0.0, (0.01, 0.01, 0.01)
        return r.uniform(0.8, 1.5), r.choice((GOLD, GOLD, HONEY, CANDLE))


def porch(H, at, w, h, depth, n, bid=0.0, col=None, r=0.19, rail=True, light=True, th=0.42):
    """an arcade before a wall (at: the wall's foot, its front): slender columns, pointed arches, a balcony with a balustrade over it"""
    B = H.B
    a0, bay = -w / 2.0, w / n
    q = at.sub(0.0, -depth, 0.0)
    for i in range(n + 1):
        p = q.p(a0 + i * bay, th / 2.0)
        stem(B, p[0], p[1], p[2], h * 0.60, r, bid, col=col, kind=LR.STONE)
    zt = h
    for i in range(n):
        arch_bay(B, q, a0 + i * bay, a0 + (i + 1) * bay, h * 0.60, min(bay * 0.82, h * 0.34), zt, th, bid, margin=r * 0.9, kind=LR.STONE, col=col, n=10)
    slab(B, q, a0 - 0.45, -a0 + 0.45, -0.35, depth + 0.2, zt, zt + 0.32, bid, LR.STONE, col)
    if rail:
        balustrade(B, [q.p(a0 - 0.3, depth, zt + 0.32), q.p(a0 - 0.3, -0.18, zt + 0.32), q.p(-a0 + 0.3, -0.18, zt + 0.32), q.p(-a0 + 0.3, depth, zt + 0.32)],
                   bid=bid, kind=LR.STONE, col=col)
    if light:
        for i in range(0, n, 2):
            p = q.p(a0 + (i + 0.5) * bay, depth * 0.55, h * 0.72)
            H.lamp(p[0], p[1], p[2], 'porch', GOLD)


def hall(H, at, w, l, h, rh, bays=None, bid=None, stone=None, slate=None, trim=CARVED, front='porch', sink=6.0, fleche=False, sides=(1, -1),
         side_porch=False, big=True, low=4.4):
    """a hall of pale stone (at: the middle of its front's foot): tall windows between thin buttresses, an arcade before its front with a
    balcony over it, a great branching window in its gable, a steep swept roof"""
    B, r = H.B, H.rnd
    bid = r.random() if bid is None else bid
    stone = tuple(c * r.uniform(0.95, 1.05) for c in (stone or r.choice(STONES)))
    slate = tuple(c * r.uniform(0.92, 1.08) for c in (slate or r.choice(SLATES)))
    B.cur.update(kind=LR.STONE, col=stone, open=None)
    slab(B, at, -w / 2.0, w / 2.0, 0.0, l, -sink, h, bid, LR.STONE, stone, top=[h] * 4 + [0.0, 0.0])
    # a plinth, a string course, a cornice
    for (z0, z1, o) in ((-sink, 0.55, 0.22), (low - 0.1, low + 0.14, 0.12), (h - 0.42, h - 0.02, 0.24)):
        slab(B, at, -w / 2.0 - o, w / 2.0 + o, -o, l + o, z0, z1, bid, LR.STONE, stone)
    n = bays or max(2, int(round(l / 3.4)))
    for sg in sides:
        s = at.sub(sg * w / 2.0, l / 2.0, 0.0, sg * math.pi / 2.0)
        if not s.faces_eye(-0.25):
            continue
        bay = l / n
        for i in range(n):
            a = -l / 2.0 + (i + 0.5) * bay
            lt, c = H.glow()
            lancet(B, s, a, low + 0.7, min(1.35, bay * 0.42), h - low - 1.4, lt, c, 2, bid, stone)
            lt, c = H.glow(0.7)
            lancet(B, s, a, 0.9, min(1.1, bay * 0.34), low - 1.5, lt, c, 1, bid, stone)
        for i in range(n + 1):
            a = -l / 2.0 + i * bay
            slab(B, s, a - 0.22, a + 0.22, -0.34, 0.0, -sink, h - 0.4, bid, LR.STONE, stone)
        if side_porch:
            porch(H, s, l * 0.94, low + 0.1, 2.6, n, bid, stone)
    # the front
    if at.faces_eye(-0.2):
        k = max(2, int(round(w / 3.0)))
        bay = w / k
        for i in range(k):
            a = -w / 2.0 + (i + 0.5) * bay
            lt, c = H.glow(1.3)
            lancet(B, at, a, low + 0.7, min(1.35, bay * 0.46), h - low - 1.4, lt, c, 2, bid, stone)
            if front == 'porch':
                lt, c = H.glow(1.4)
                lancet(B, at, a, 0.25, min(1.5, bay * 0.5), low - 1.0, lt, c, 1, bid, stone)
            else:
                lt, c = H.glow(0.9)
                lancet(B, at, a, 0.9, min(1.1, bay * 0.36), low - 1.5, lt, c, 1, bid, stone)
        if front == 'porch':
            porch(H, at, w * 0.98, low, 2.9, k, bid, stone)
    rt = at.sub(0.0, 0.0, h)
    zr = swept_gable(B, rt, w, l, rh, col=slate, trim=trim, wall=(LR.STONE, stone), bid=bid)
    if big and at.faces_eye(-0.2):
        gw = w * 0.34
        lancet(B, rt, 0.0, 0.45, gw, zr * 0.62, r.uniform(1.2, 1.7), GOLD, 3 if gw > 2.6 else 2, bid, stone, frame=0.2, bar=0.09)
    if fleche:
        p = at.p(0.0, l * 0.5, h + zr - 0.6)
        for i in range(6):
            a = 2 * math.pi * i / 6
            stem(B, p[0] + 0.8 * math.cos(a), p[1] + 0.8 * math.sin(a), p[2], 2.4, 0.09, bid, 6, LR.STONE, stone)
        K.lathe(B, p[0], p[1], [(1.05, p[2] - 0.8), (1.1, p[2])], seg=6, bid=bid)
        spire(B, p[0], p[1], p[2] + 2.4, 1.15, 6.5, bid, 6, LR.TILES, slate, trim)
        H.lamp(p[0], p[1], p[2] + 1.2, 'small', GOLD)
    return h + zr


def dormer(H, at, w, h, rh, l, bid, stone, slate, trim=CARVED):
    """a small gable standing out of a long roof (at: its front's foot), with a tall window"""
    B = H.B
    slab(B, at, -w / 2.0, w / 2.0, 0.0, l, -1.5, h, bid, LR.STONE, stone)
    lt, c = H.glow(1.2)
    lancet(B, at, 0.0, 0.3, w * 0.46, h + rh * 0.25, lt, c, 2, bid, stone)
    swept_gable(B, at.sub(0.0, 0.0, h), w, l, rh, over=0.55, gable=0.7, th=0.18, lift=0.2, col=slate, trim=trim, wall=(LR.STONE, stone), bid=bid, crest=False,
                n=7, m=3, truss=False, back=False)


def long_hall(H, at, w, l, h, rh, n_dorm=3, bid=None, stone=None, slate=None, trim=CARVED, low=4.4, arcade=True, sink=6.0, cross=None):
    """a hall seen along its side (at: the middle of its long front's foot; w along the front, l deep): an arcade below, tall windows over
    it, dormers in its roof; cross: a great cross gable (its width) at this place along the front (-1 to 1)"""
    B, r = H.B, H.rnd
    bid = r.random() if bid is None else bid
    stone = tuple(c * r.uniform(0.95, 1.05) for c in (stone or r.choice(STONES)))
    slate = tuple(c * r.uniform(0.92, 1.08) for c in (slate or r.choice(SLATES)))
    # the hall itself, turned so that its gables are to the sides
    q = at.sub(-w / 2.0, l / 2.0, 0.0, -math.pi / 2.0)          # its front looks to the left end
    B.cur.update(kind=LR.STONE, col=stone, open=None)
    slab(B, at, -w / 2.0, w / 2.0, 0.0, l, -sink, h, bid, LR.STONE, stone, top=[h] * 4 + [0.0, 0.0])
    for (z0, z1, o) in ((-sink, 0.55, 0.22), (low - 0.1, low + 0.14, 0.12), (h - 0.42, h - 0.02, 0.24)):
        slab(B, at, -w / 2.0 - o, w / 2.0 + o, -o, l + o, z0, z1, bid, LR.STONE, stone)
    n = max(3, int(round(w / 3.4)))
    bay = w / n
    for i in range(n):
        a = -w / 2.0 + (i + 0.5) * bay
        lt, c = H.glow(1.1)
        lancet(B, at, a, low + 0.7, min(1.4, bay * 0.44), h - low - 1.4, lt, c, 2, bid, stone)
        lt, c = H.glow(1.3)
        lancet(B, at, a, 0.25, min(1.4, bay * 0.44), low - 1.0, lt, c, 1, bid, stone)
    for i in range(n + 1):
        a = -w / 2.0 + i * bay
        slab(B, at, a - 0.22, a + 0.22, -0.34, 0.0, low, h - 0.4, bid, LR.STONE, stone)
    for sg in (-1, 1):                                             # the gable ends' windows
        s = at.sub(sg * w / 2.0, l / 2.0, 0.0, sg * math.pi / 2.0)
        if s.faces_eye(0.0):
            for i in range(2):
                lt, c = H.glow()
                lancet(B, s, (i - 0.5) * l * 0.42, low + 0.7, 1.3, h - low - 1.4, lt, c, 2, bid, stone)
            lancet(B, s.sub(0.0, 0.0, h), 0.0, 0.4, l * 0.30, rh * 0.55, r.uniform(1.0, 1.5), GOLD, 2, bid, stone, frame=0.18)
    if arcade:
        porch(H, at, w * 0.98, low, 3.0, n, bid, stone)
    zr = swept_gable(B, q.sub(0.0, 0.0, h), l, w, rh, col=slate, trim=trim, wall=(LR.STONE, stone), bid=bid, m=12)
    for k in range(n_dorm):
        a = -w / 2.0 + (k + 0.5) * w / n_dorm
        if cross is not None and abs(a - cross[0] * w / 2.0) < cross[1] * 0.75:
            continue
        dormer(H, at.sub(a, 0.35, h - 0.2), 2.5, 1.5, 3.2, l * 0.45, bid, stone, slate, trim)
    if cross is not None:
        a, cw = cross[0] * w / 2.0, cross[1]
        c_at = at.sub(a, -1.4, 0.0)
        slab(B, c_at, -cw / 2.0, cw / 2.0, 0.0, 2.0, -sink, h + 0.6, bid, LR.STONE, stone, top=[h] * 4 + [0.0, 0.0])
        lancet(B, c_at, 0.0, low + 0.5, cw * 0.42, h - low + rh * 0.42, 1.6, GOLD, 3, bid, stone, frame=0.22, bar=0.09)
        zr = max(zr, 0.6 + swept_gable(B, c_at.sub(0.0, 0.0, h + 0.6), cw, l * 0.62, rh * 0.98, col=slate, trim=trim, wall=(LR.STONE, stone), bid=bid, back=False))
        lancet(B, c_at, 0.0, 0.2, cw * 0.26, low - 0.8, 1.5, GOLD, 2, bid, stone)
    return h + zr


def tower(H, at, r, h, sp, bid=None, stone=None, slate=None, belfry=5.2, crown=True, seg=8, sink=8.0, rows=None):
    """a slim tower of eight sides (at: its middle's foot): tall windows, an open lantern room of columns and arches near its top, small
    pinnacles round the foot of a slender ribbed spire. Returns its height"""
    B, rd = H.B, H.rnd
    bid = rd.random() if bid is None else bid
    stone = tuple(c * rd.uniform(0.96, 1.05) for c in (stone or rd.choice(STONES)))
    slate = slate or rd.choice(SLATES + COPPER)
    B.cur.update(kind=LR.STONE, col=stone, open=None)
    ph = 0.5
    zb = h - belfry
    K.lathe(B, at.x, at.y, [(r * 1.30, at.z - sink), (r * 1.28, at.z + 0.2), (r * 1.10, at.z + 1.3), (r * 1.04, at.z + 2.0), (r * 0.95, at.z + zb * 0.55),
                            (r * 1.04, at.z + zb * 0.55 + 0.25), (r * 1.04, at.z + zb * 0.55 + 0.6), (r * 0.94, at.z + zb * 0.55 + 0.85),
                            (r * 0.90, at.z + zb - 0.9), (r * 1.18, at.z + zb - 0.25), (r * 1.18, at.z + zb)], seg=seg, bid=bid, phase=ph)
    ap = math.cos(math.pi / seg)
    side = 2.0 * r * math.sin(math.pi / seg)
    lev = rows or max(2, int(zb / 8.0))
    for j in range(seg):
        a = 2 * math.pi * (j + 0.5 + ph) / seg
        f = At(at.x + r * 0.97 * ap * math.cos(a), at.y + r * 0.97 * ap * math.sin(a), at.z, a + math.pi / 2.0)
        if not f.faces_eye(0.0):
            continue
        for k in range(lev):
            z0 = 2.8 + k * (zb - 4.5) / lev
            lt, c = H.glow(0.9)
            lancet(B, f, 0.0, z0, side * 0.42, min(4.6, (zb - 5.0) / lev * 0.72), lt, c, 1, bid, stone, frame=0.12, proud=0.12)
        # the lantern room's arches
    rb = r * 1.0
    pts = [(at.x + rb * math.cos(2 * math.pi * (j + ph) / seg), at.y + rb * math.sin(2 * math.pi * (j + ph) / seg)) for j in range(seg)]
    for j in range(seg):
        stem(B, pts[j][0], pts[j][1], at.z + zb, belfry * 0.52, 0.055 * r + 0.07, bid, 6, LR.STONE, stone)
        p, q = pts[j], pts[(j + 1) % seg]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        f = At(p[0], p[1], at.z + zb, math.atan2(q[1] - p[1], q[0] - p[0]))
        arch_bay(B, f, 0.0, ln, belfry * 0.52, ln * 0.80, belfry, 0.22, bid, margin=0.06, kind=LR.STONE, col=stone, n=8, back=False)
    ring = [(at.x + r * 1.16 * math.cos(2 * math.pi * (j + ph) / seg), at.y + r * 1.16 * math.sin(2 * math.pi * (j + ph) / seg), at.z + zb) for j in range(seg + 1)]
    balustrade(B, ring, 0.95, 0.42, 99.0, bid, LR.STONE, stone)
    H.lamp(at.x, at.y, at.z + zb + belfry * 0.45, 'belfry', GOLD)
    zt = at.z + h
    K.lathe(B, at.x, at.y, [(rb * 1.02, zt - 0.1), (rb * 1.22, zt + 0.25), (rb * 1.22, zt + 0.55), (rb * 1.0, zt + 0.7)], seg=seg, bid=bid, phase=ph)
    if crown:
        for j in range(seg):
            a = 2 * math.pi * (j + ph) / seg
            x, y = at.x + rb * 1.12 * math.cos(a), at.y + rb * 1.12 * math.sin(a)
            K.lathe(B, x, y, [(0.10 * r + 0.05, zt + 0.5), (0.10 * r + 0.05, zt + 1.3), (0.15 * r + 0.05, zt + 1.5), (0.0, zt + 1.5 + sp * 0.22)], seg=5, bid=bid, cap=False)
    spire(B, at.x, at.y, zt + 0.6, rb * 0.98, sp, bid, seg, LR.TILES, slate, stone, phase=ph)
    return h + sp


def rotunda(H, at, r, h, cols=10, bid=None, stone=None, dome='open', slate=None, foot=4.0, light=True):
    """a round open pavilion (at: its middle's floor): slender columns, pointed arches, a dome of stone ribs, open to the sky or shelled in
    verdigris copper, a gilded point"""
    B, rd = H.B, H.rnd
    bid = rd.random() if bid is None else bid
    stone = tuple(c * rd.uniform(0.98, 1.06) for c in (stone or rd.choice(STONES)))
    B.cur.update(kind=LR.STONE, col=stone, open=None)
    z = at.z
    K.lathe(B, at.x, at.y, [(r + 1.0, z - foot), (r + 0.9, z - 0.35), (r + 0.9, z - 0.18), (r + 0.55, z - 0.18), (r + 0.55, z)], seg=cols * 2, bid=bid)
    P = [(at.x + r * math.cos(2 * math.pi * (j + 0.5) / cols + at.yaw), at.y + r * math.sin(2 * math.pi * (j + 0.5) / cols + at.yaw)) for j in range(cols)]
    zs = h * 0.60
    for j in range(cols):
        stem(B, P[j][0], P[j][1], z, zs, 0.055 * r + 0.06, bid, 8, LR.STONE, stone)
        p, q = P[j], P[(j + 1) % cols]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        f = At(p[0], p[1], z, math.atan2(q[1] - p[1], q[0] - p[0]))
        arch_bay(B, f, 0.0, ln, zs, min(ln * 0.85, h * 0.32), h, 0.30, bid, margin=0.05, kind=LR.STONE, col=stone, n=10)
    K.lathe(B, at.x, at.y, [(r + 0.15, z + h), (r + 0.42, z + h + 0.18), (r + 0.42, z + h + 0.42), (r + 0.05, z + h + 0.55), (r - 0.3, z + h + 0.55), (r - 0.3, z + h)],
            seg=cols * 2, bid=bid, cap=False)
    zd, hd = z + h + 0.5, r * 1.30
    nr, nk = cols * 2, 9
    prof = []
    for k in range(nk + 1):
        t = (k / nk) * math.pi / 2.0
        prof.append((r * math.cos(t) ** 0.88 * (1.0 + 0.05 * math.sin(2 * t)), zd + hd * math.sin(t) ** 1.12))
    if dome != 'open':
        B.cur['kind'], B.cur['col'] = LR.GLAZE, slate or COPPER[0]
        K.lathe(B, at.x, at.y, [(max(a - 0.05, 0.02), b) for a, b in prof], seg=nr * 2, bid=bid, cap=False)
        B.cur['kind'], B.cur['col'] = LR.STONE, stone
    S = []
    rib = []
    for i in range(nr):
        a = 2 * math.pi * i / nr + at.yaw
        rib.append([(at.x + q * math.cos(a), at.y + q * math.sin(a), zz) for q, zz in prof])
        S += list(zip(rib[-1][:-1], rib[-1][1:]))
    bars(B, S, 0.045 * r + 0.03, bid, LR.STONE, stone)
    if dome == 'open':
        S = []
        for k in (2, 4, 6):
            for i in range(nr):
                S.append((rib[i][k], rib[(i + 1) % nr][k]))
        for i in range(nr):                        # a lace of small diamonds between the first two rings
            S += [(rib[i][2], rib[(i + 1) % nr][4]), (rib[i][4], rib[(i + 1) % nr][2])]
        bars(B, S, 0.026 * r + 0.03, bid, LR.STONE, stone)
    top = zd + hd
    B.cur['kind'], B.cur['col'] = LR.GILT, (0.9, 0.7, 0.35)
    K.lathe(B, at.x, at.y, [(0.09 * r, top - 0.15), (0.11 * r, top + 0.05 * r), (0.04 * r, top + 0.16 * r), (0.07 * r, top + 0.26 * r), (0.0, top + 0.62 * r)], seg=8, bid=bid, cap=False)
    B.cur['kind'], B.cur['col'] = LR.STONE, stone
    if light:
        H.lamp(at.x, at.y, z + h * 0.62, 'rotunda', GOLD)
    return h + hd + 0.6 * r


def gallery(H, pts, zf, foot, h=4.6, depth=4.2, bid=None, stone=None, r=0.20, upper=True, inner=True, low_h=None):
    """a gallery on a curved line of columns (pts: (x, y), from left to right as the eye sees them), hung over the water: tall arches from
    the rock (foot(x, y): how low each column stands) to its floor at zf, then an arcade (upper), then a walk with a balustrade on top"""
    B, rd = H.B, H.rnd
    bid = rd.random() if bid is None else bid
    stone = tuple(c * rd.uniform(0.97, 1.05) for c in (stone or rd.choice(STONES)))
    B.cur.update(kind=LR.STONE, col=stone, open=None)
    n = len(pts)
    # the inward side of each point
    nrm = []
    for i in range(n):
        p, q = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        tx, ty = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(tx, ty)
        nrm.append((-ty / ln, tx / ln))
    inn = [(p[0] + m[0] * depth, p[1] + m[1] * depth) for p, m in zip(pts, nrm)]
    if inn[n // 2][0] ** 2 + inn[n // 2][1] ** 2 < pts[n // 2][0] ** 2 + pts[n // 2][1] ** 2:
        nrm = [(-a, -b) for a, b in nrm]
        inn = [(p[0] + m[0] * depth, p[1] + m[1] * depth) for p, m in zip(pts, nrm)]

    def deck(z0, z1, o):
        a = [(p[0] - m[0] * o, p[1] - m[1] * o) for p, m in zip(pts, nrm)]
        strip(B, [(x, y, z0) for x, y in a], [(x, y, z1) for x, y in a], bid)
        strip(B, [(x, y, z1) for x, y in a], [(x, y, z1) for x, y in inn], bid)
        strip(B, [(x, y, z0) for x, y in inn], [(x, y, z0) for x, y in a], bid)
        return a

    def tier(z0s, zt, rr, th, frac):
        for i in range(n):
            z0 = z0s[i]
            stem(B, pts[i][0], pts[i][1], z0, (zt - z0) * frac, rr, bid, 8)
        for i in range(n - 1):
            p, q = pts[i], pts[i + 1]
            ln = math.hypot(q[0] - p[0], q[1] - p[1])
            f = At(p[0], p[1], 0.0, math.atan2(q[1] - p[1], q[0] - p[0]))
            zs = max(z0s[i] + (zt - z0s[i]) * frac, z0s[i + 1] + (zt - z0s[i + 1]) * frac)
            arch_bay(B, f, 0.0, ln, zs, min(ln * 0.80, zt - zs - 0.25), zt, th, bid, margin=rr * 0.8, n=12)
            for j, z0 in ((i, z0s[i]), (i + 1, z0s[i + 1])):          # the column goes on to the springing
                za = z0 + (zt - z0) * frac
                if zs - za > 0.02:
                    bars(B, [((pts[j][0], pts[j][1], za - 0.1), (pts[j][0], pts[j][1], zs + 0.05))], rr * 2.6, bid)
    z0s = [min(foot(p[0], p[1]), zf - 2.4) for p in pts]
    bay = math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
    zu = zf - 0.4
    tier([min(z, zu - 1.4 * bay) for z in z0s], zu, r * 1.75, 0.55, 0.0 if low_h is None else low_h)
    a = deck(zu, zf, 0.55)
    if upper:
        tier([zf] * n, zf + h, r, 0.34, 0.60)
        z1 = zf + h
        a = deck(z1, z1 + 0.34, 0.45)
        balustrade(B, [(x + m[0] * 0.15, y + m[1] * 0.15, z1 + 0.34) for (x, y), m in zip(a, nrm)], bid=bid, kind=LR.STONE, col=stone)
        a0 = [(p[0] - m[0] * 0.2, p[1] - m[1] * 0.2) for p, m in zip(pts, nrm)]
        balustrade(B, [(x, y, zf) for x, y in a0], h=0.95, post=99.0, bid=bid, kind=LR.STONE, col=stone)
        for i in range(0, n - 1, 1):
            p = ((pts[i][0] + inn[i + 1][0]) / 2.0, (pts[i][1] + inn[i + 1][1]) / 2.0)
            if i % 2 == 0:
                H.lamp(p[0], p[1], zf + h * 0.66, 'porch', GOLD if i % 4 else CANDLE)
    else:
        balustrade(B, [(x + m[0] * 0.15, y + m[1] * 0.15, zf) for (x, y), m in zip(a, nrm)], bid=bid, kind=LR.STONE, col=stone)
    if inner:
        for i in range(n - 1):
            p, q = inn[i], inn[i + 1]
            ln = math.hypot(q[0] - p[0], q[1] - p[1])
            f = At(p[0], p[1], zf, math.atan2(q[1] - p[1], q[0] - p[0]))
            slab(B, f, 0.0, ln, 0.0, 0.5, -3.0, h if upper else 0.0, bid, LR.STONE, stone)
            if upper:
                lt, c = H.glow(1.4)
                lancet(B, f, ln / 2.0, 0.1, ln * 0.40, h * 0.74, lt, c, 1, bid, stone)
    return nrm


def bridge(H, P0, P1, width=4.6, camber=2.4, bow=0.0, arches=((0.0, 1.0, None),), foot=None, th=1.0, bid=None, stone=None, lamps=5, n=72, pier=0.0,
           bays=0.0, ring=1.0, post=0.55):
    """a long thin bridge from P0 to P1 (x, y, z of its deck's middle), rising a little to its middle, bent sideways by bow; arches: (t0, t1,
    the springing's height) along it, each a tall pointed curve; th: how thin it is at an arch's point; bays: if not 0, its sides are open
    between the arch (ring thick) and the deck: slim posts this far apart (post wide), a pointed arch between each two"""
    B, rd = H.B, H.rnd
    bid = rd.random() if bid is None else bid
    stone = tuple(c * rd.uniform(0.97, 1.05) for c in (stone or rd.choice(STONES)))
    B.cur.update(kind=LR.STONE, col=stone, open=None)
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    ax = P1 - P0
    ln = math.hypot(ax[0], ax[1])
    side = np.array((-ax[1], ax[0], 0.0)) / ln
    ts = np.linspace(0.0, 1.0, n + 1)
    mid = [P0 + ax * t + side * bow * 4 * t * (1 - t) + np.array((0, 0, camber * 4 * t * (1 - t))) for t in ts]
    tan = [mid[min(i + 1, n)] - mid[max(i - 1, 0)] for i in range(n + 1)]
    sd = [np.array((-t[1], t[0], 0.0)) / max(math.hypot(t[0], t[1]), 1e-9) for t in tan]
    zu = []
    for i, t in enumerate(ts):
        zd = mid[i][2]
        z = foot(mid[i][0], mid[i][1]) - 2.0 if foot is not None else zd - 20.0
        for (t0, t1, spr) in arches:
            if t0 <= t <= t1:
                u = abs((t - t0) / (t1 - t0) * 2.0 - 1.0)
                tm = (t0 + t1) / 2.0
                zc = float(P0[2] + ax[2] * tm + camber * 4 * tm * (1 - tm)) - th
                s = spr if spr is not None else (foot(mid[i][0], mid[i][1]) if foot is not None else zc - 10.0)
                # two arcs meeting at a soft point
                k = math.sqrt(max(1.0 - ((u + 0.18) / 1.18) ** 2, 0.0)) / math.sqrt(1.0 - (0.18 / 1.18) ** 2)
                z = s + (zc - s) * k
                break
        zu.append(min(z, zd - th * 0.8))
    F0 = [m - s * width / 2.0 for m, s in zip(mid, sd)]
    F1 = [m + s * width / 2.0 for m, s in zip(mid, sd)]
    lo0 = [(p[0], p[1], z) for p, z in zip(F0, zu)]
    lo1 = [(p[0], p[1], z) for p, z in zip(F1, zu)]
    if not bays:
        strip(B, lo0, [tuple(p) for p in F0], bid)
        strip(B, [tuple(p) for p in F1], lo1, bid)
    else:
        # at each step: where the arch's back is (zr), and where the opening's head is (zo): solid when they meet
        nb = max(int(round(ln / bays)), 1)
        zr, zo = [], []
        for i, t in enumerate(ts):
            u = (t * nb) % 1.0
            d = abs(u - 0.5) * 2.0                                       # 0 in the bay's middle, 1 at its post
            half = 1.0 - post / bays
            top_ = mid[i][2] - 0.62
            if d < half:
                k = d / half
                hd = top_ - 0.62 * bays * (1.0 - math.sqrt(max(1.0 - ((k + 0.25) / 1.25) ** 2, 0.0)) / math.sqrt(1.0 - (0.25 / 1.25) ** 2))
            else:
                hd = -1e9
            r_ = zu[i] + ring
            zr.append(r_)
            zo.append(hd if hd - r_ > 0.7 else None)
        for F, lo, sg in ((F0, lo0, 1.0), (F1, lo1, -1.0)):
            for i in range(n):
                a, b = (i, i + 1) if sg > 0 else (i + 1, i)
                P_ = lambda j, z: (F[j][0], F[j][1], z)
                if zo[i] is None or zo[i + 1] is None:
                    B.add([lo[a], lo[b], tuple(F[b]), tuple(F[a])], [[0, 1, 2, 3]], None, bid)
                else:
                    B.add([lo[a], lo[b], P_(b, zr[b]), P_(a, zr[a])], [[0, 1, 2, 3]], None, bid)
                    B.add([P_(a, zo[a]), P_(b, zo[b]), tuple(F[b]), tuple(F[a])], [[0, 1, 2, 3]], None, bid)
        for i in range(n):
            q = [(F0[j][0], F0[j][1]) for j in (i, i + 1)] + [(F1[j][0], F1[j][1]) for j in (i + 1, i)]
            if zo[i] is not None and zo[i + 1] is not None:
                for zz in (zr, zo):
                    B.add([(q[0][0], q[0][1], zz[i]), (q[1][0], q[1][1], zz[i + 1]), (q[2][0], q[2][1], zz[i + 1]), (q[3][0], q[3][1], zz[i])], [[0, 1, 2, 3]], None, bid)
            elif (zo[i] is None) != (zo[i + 1] is None):                 # a post's side
                j = i if zo[i] is not None else i + 1
                B.add([(F0[j][0], F0[j][1], zr[j]), (F1[j][0], F1[j][1], zr[j]), (F1[j][0], F1[j][1], zo[j]), (F0[j][0], F0[j][1], zo[j])], [[0, 1, 2, 3]], None, bid)
    strip(B, lo1, lo0, bid)
    strip(B, [tuple(p) for p in F0], [tuple(p) for p in F1], bid)
    # a cornice along both sides, and a moulding along the arches
    for F, s in ((F0, -1.0), (F1, 1.0)):
        c = [p + v * s * 0.14 + np.array((0, 0, -0.18)) for p, v in zip(F, sd)]
        bars(B, list(zip(c[:-1], c[1:])), 0.32, bid)
        b = [tuple(p + v * s * -0.12) for p, v in zip(F, sd)]
        balustrade(B, b, bid=bid, kind=LR.STONE, col=stone)
        e = [(p[0] + v[0] * s * 0.08, p[1] + v[1] * s * 0.08, z + 0.12) for p, v, z in zip(F, sd, zu)]
        bars(B, [(a, b2) for a, b2, z0, z1 in zip(e[:-1], e[1:], zu[:-1], zu[1:]) if abs(z1 - z0) < ln / n * 4.0], 0.26, bid)
    if lamps:
        for k in range(1, lamps + 1):
            t = k / (lamps + 1.0)
            i = int(round(t * n))
            for F, s in ((F0, -1.0), (F1, 1.0)):
                p = F[i] - sd[i] * s * 0.0
                lantern(H, p[0], p[1], p[2], 3.0, bid)
    return mid


def lantern(H, x, y, z, h=3.0, bid=0.0, colour=CANDLE):
    """a lantern on a slender stand: its foot, its stem, a small cage with a pointed cap"""
    B = H.B
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur['kind'], B.cur['col'] = LR.WOOD, LR.srgb(0.30, 0.27, 0.22)
    K.lathe(B, x, y, [(0.16, z), (0.10, z + 0.25), (0.055, z + 0.5), (0.045, z + h - 0.35), (0.10, z + h - 0.25), (0.20, z + h - 0.12)], seg=6, bid=bid)
    K.lathe(B, x, y, [(0.26, z + h + 0.42), (0.12, z + h + 0.60), (0.03, z + h + 0.80), (0.0, z + h + 1.05)], seg=6, bid=bid, cap=False)
    S = []
    for i in range(6):
        a = 2 * math.pi * i / 6
        S.append(((x + 0.19 * math.cos(a), y + 0.19 * math.sin(a), z + h - 0.12), (x + 0.24 * math.cos(a), y + 0.24 * math.sin(a), z + h + 0.43)))
    bars(B, S, 0.028, bid, LR.WOOD, LR.srgb(0.30, 0.27, 0.22))
    B.cur['kind'], B.cur['col'] = k0, c0
    H.lamp(x, y, z + h + 0.12, 'lantern', colour)


def stairs(H, P0, P1, width=3.0, rise=0.17, bid=0.0, stone=None, rail=True, solid=3.0):
    """a flight of steps from P0 up to P1 (x, y, z), with a balustrade each side"""
    B = H.B
    stone = stone or STONES[1]
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    n = max(2, int(round((P1[2] - P0[2]) / rise)))
    dx, dy = P1[0] - P0[0], P1[1] - P0[1]
    ln = math.hypot(dx, dy)
    at = At(P0[0], P0[1], P0[2], math.atan2(dy, dx) - math.pi / 2.0)
    go = ln / n
    for k in range(n):
        slab(B, at, -width / 2.0, width / 2.0, k * go, (k + 1) * go + 0.05, (k + 1) * rise - solid, (k + 1) * rise, bid, LR.STONE, stone)
    if rail:
        for s in (-1.0, 1.0):
            balustrade(B, [at.p(s * width / 2.0, 0.0, rise), at.p(s * width / 2.0, ln, n * rise)], bid=bid, kind=LR.STONE, col=stone)


def plinth(H, at, w, d, h, bays, bid=None, stone=None, rail=True, blind=True):
    """a platform of dressed stone (at: the middle of its front, its top at z 0), h tall, blind arches along its front, a balustrade on top"""
    B, rd = H.B, H.rnd
    bid = rd.random() if bid is None else bid
    stone = tuple(c * rd.uniform(0.92, 1.0) for c in (stone or rd.choice(STONES)))
    B.cur.update(kind=LR.STONE, col=stone, open=None)
    slab(B, at, -w / 2.0, w / 2.0, 0.0, d, -h, 0.0, bid, LR.STONE, stone)
    slab(B, at, -w / 2.0 - 0.35, w / 2.0 + 0.35, -0.35, d + 0.35, -0.38, 0.0, bid, LR.STONE, stone)
    if blind:
        b = w / bays
        for i in range(bays):
            a0 = -w / 2.0 + i * b
            zs = -h + (h - 0.5) * 0.45
            arch_bay(B, at.sub(0.0, -0.45, 0.0), a0, a0 + b, zs, min(b * 0.75, -0.6 - zs), -0.38, 0.45, bid, margin=0.28, n=10, back=False)
            slab(B, at, a0 - 0.28, a0 + 0.28, -0.45, 0.0, -h, zs + 0.02, bid, LR.STONE, stone)
        slab(B, at, w / 2.0 - 0.28, w / 2.0 + 0.28, -0.45, 0.0, -h, zs + 0.02, bid, LR.STONE, stone)
    if rail:
        balustrade(B, [at.p(-w / 2.0, d, 0.0), at.p(-w / 2.0, -0.15, 0.0), at.p(w / 2.0, -0.15, 0.0), at.p(w / 2.0, d, 0.0)], bid=bid, kind=LR.STONE, col=stone)
