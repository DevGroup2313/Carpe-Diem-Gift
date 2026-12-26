"""The town houses, quays and bridges of the city of starlight (26 December 2026), for land_starlight.py.

The owner's words (21 December 2026): "I want you to use these pictures as inspiration for Velaris/ The Starlit City." Only qualities are
taken from the pictures: tall houses packed on terraces, their windows gold by night, steep blue roofs, arcades lit from within along the
water, stone bridges one behind the other. Every shape is this file's own design, made of measures alone; it copies no picture and no model.

Everything is built into a land_real.Builder, face by face, in metres, with elven_kit's At for a place and its turn: a to the right along a
front, d away behind it, z up from its floor. A wall has real openings (the glass stands back in the wall, a frame of stone round it), since
a painted window looks painted from any distance."""
import math, random
from bisect import bisect_left
import numpy as np
import land_lib as L
import land_kit as K
import land_real as LR
import elven_kit as E
from elven_kit import At

S = LR.srgb
# walls: pale stone and old plaster, a few painted (linear colours; the scans add the grain): (kind, colour, weight)
WALLS = [(LR.STONE, S(0.73, 0.66, 0.54), 6), (LR.STONE, S(0.67, 0.62, 0.53), 5), (LR.STONE, S(0.76, 0.68, 0.53), 4), (LR.STONE, S(0.61, 0.58, 0.52), 2), (LR.PLASTER, S(0.78, 0.72, 0.60), 5),
         (LR.PLASTER, S(0.79, 0.75, 0.67), 4), (LR.PLASTER, S(0.74, 0.62, 0.43), 4), (LR.PLASTER, S(0.68, 0.53, 0.42), 2), (LR.PLASTER, S(0.70, 0.59, 0.52), 2), (LR.PLASTER, S(0.56, 0.58, 0.58), 1.4),
         (LR.PLASTER, S(0.62, 0.62, 0.53), 1.4)]
SLATES = [S(0.29, 0.32, 0.36), S(0.25, 0.28, 0.33), S(0.33, 0.34, 0.36), S(0.29, 0.33, 0.35), S(0.35, 0.33, 0.31), S(0.26, 0.30, 0.37), S(0.31, 0.32, 0.33)]
TEAL = [S(0.25, 0.48, 0.50), S(0.29, 0.52, 0.52)]
TRIM = [S(0.77, 0.72, 0.63), S(0.72, 0.68, 0.61), S(0.80, 0.76, 0.69)]
SHUT = [S(0.27, 0.33, 0.38), S(0.30, 0.37, 0.36), S(0.34, 0.37, 0.31), S(0.38, 0.31, 0.25), S(0.50, 0.50, 0.48)]
JOINERY = [S(0.80, 0.78, 0.72), S(0.36, 0.28, 0.21), S(0.28, 0.34, 0.38)]
IRON = S(0.16, 0.17, 0.19)
DARK = (0.012, 0.011, 0.010)


def boxes(B, f, items, bid=0.0, kind=None, col=None):
    """many blocks at once in one frame: items [(a0, a1, d0, d1, z0, z1), ...]"""
    V, F, T = [], [], []
    for (a0, a1, d0, d1, z0, z1) in items:
        o = len(V)
        V += [f.p(a, d, z) for z in (z0, z1) for (a, d) in ((a0, d0), (a1, d0), (a1, d1), (a0, d1))]
        F += [[o, o + 1, o + 5, o + 4], [o + 1, o + 2, o + 6, o + 5], [o + 2, o + 3, o + 7, o + 6], [o + 3, o, o + 4, o + 7], [o + 4, o + 5, o + 6, o + 7], [o + 3, o + 2, o + 1, o]]
    if F:
        B.add(V, F, None, bid, kind=kind, col=col, top=0.0)


def head(u0, u1, vs, rise, n=None):
    """the line of an opening's round or low-arched head, from its left springing to its right: [(a, z), ...]; the wider, the finer"""
    n = n or (8 if u1 - u0 < 2.6 else 14 if u1 - u0 < 6.0 else 32)
    m, w = (u0 + u1) / 2.0, (u1 - u0) / 2.0
    return [(m - w * math.cos(math.pi * i / n), vs + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]


def op(u0, u1, v0, v1, rise=0.0, lit=0.0, lc=DARK, bars=(2, 3), frame=0.17, sill=True, shut=None, box=False, open_=False, hood=False, door=False, joinery=None):
    return dict(u0=u0, u1=u1, v0=v0, v1=v1, rise=rise, lit=lit, lc=lc, bars=bars, frame=frame, sill=sill, shut=shut, box=box, open=open_, hood=hood, door=door,
                joinery=joinery)


def facade(B, f, ln, zb, zt, ops, bid=0.0, kind=None, col=None, depth=0.26, trim=None, detail=2, rnd=None, gable=None):
    """a wall from (0, zb) to (ln, zt) of the frame f, its face at d = 0, with real openings: the wall in strips round them, each with its
    reveal, its glass set back in the wall, glazing bars, a frame of stone, a sill, shutters, a box of flowers. gable: a line [(a, z), ...]
    over the wall's top, closed with it, for a gabled front"""
    kind = B.cur['kind'] if kind is None else kind
    col = B.cur['col'] if col is None else col
    trim = trim or TRIM[0]
    V, F, K_, C, LT, T, U = [], [], [], [], [], [], []
    h = zt - max(zb, 0.0) if zb < 0 else zt - zb

    def face(pts, uv, k, c, lit=0.0, top=0.0):
        o = len(V)
        V.extend(pts)
        F.append(list(range(o, o + len(pts))))
        K_.append(k)
        C.append(c)
        LT.append(lit)
        T.append(top)
        U.append(uv)
    us = sorted({0.0, ln} | {o['u0'] for o in ops} | {o['u1'] for o in ops})
    vs = sorted({zb, zt} | {o['v0'] for o in ops} | {o['v1'] for o in ops})
    holes = set()
    for o in ops:
        for i in range(bisect_left(us, o['u0']), bisect_left(us, o['u1'])):
            for j in range(bisect_left(vs, o['v0']), bisect_left(vs, o['v1'])):
                holes.add((i, j))
    for j in range(len(vs) - 1):
        va, vb = vs[j], vs[j + 1]
        run = None
        for i in range(len(us)):
            if i < len(us) - 1 and (i, j) not in holes:
                run = us[i] if run is None else run
            elif run is not None:
                a, b = run, us[i]
                face([f.p(a, 0, va), f.p(b, 0, va), f.p(b, 0, vb), f.p(a, 0, vb)], [(a, va), (b, va), (b, vb), (a, vb)], kind, col, 0.0, h)
                run = None
    if gable:
        g = [(0.0, zt), (ln, zt)] + list(gable)[::-1]
        face([f.p(a, 0, z) for a, z in g], g, kind, col, 0.0, h)
    stone, wood, shut = [], {}, {}
    flowers = []
    for o in ops:
        u0, u1, v0, v1, r = o['u0'], o['u1'], o['v0'], o['v1'], o['rise']
        d = depth if not o['open'] else max(depth, 0.45)
        s_ = v1 - r
        hd = head(u0, u1, s_, r) if r > 0 else [(u0, v1), (u1, v1)]
        if r > 0:                                                 # the wall's corners over the arch
            m = len(hd) // 2
            for q in ([(u0, v1)] + hd[:m + 1], hd[m:] + [(u1, v1)]):
                face([f.p(a, 0, z) for a, z in q], q, kind, col, 0.0, h)
        # the reveal: foot, sides, head
        face([f.p(u0, 0, v0), f.p(u1, 0, v0), f.p(u1, d, v0), f.p(u0, d, v0)], [(u0, v0), (u1, v0), (u1, v0 + d), (u0, v0 + d)], kind, col)
        face([f.p(u0, 0, v0), f.p(u0, d, v0), f.p(u0, d, s_), f.p(u0, 0, s_)], [(0, v0), (d, v0), (d, s_), (0, s_)], kind, col)
        face([f.p(u1, d, v0), f.p(u1, 0, v0), f.p(u1, 0, s_), f.p(u1, d, s_)], [(0, v0), (d, v0), (d, s_), (0, s_)], kind, col)
        for p, q in zip(hd[:-1], hd[1:]):
            face([f.p(p[0], 0, p[1]), f.p(p[0], d, p[1]), f.p(q[0], d, q[1]), f.p(q[0], 0, q[1])], [(p[0], 0), (p[0], d), (q[0], d), (q[0], 0)], kind, col)
        w, hh = u1 - u0, v1 - v0
        if not o['open']:
            pts = [(u0, v0), (u1, v0)] + ([(u1, s_)] + hd[::-1][1:-1] + [(u0, s_)] if r > 0 else [(u1, v1), (u0, v1)])
            face([f.p(a, d, z) for a, z in pts], [((a - u0) / w, (z - v0) / hh) for a, z in pts], LR.OPENING, o['lc'], o['lit'], 0.0)
            if detail >= 1:
                j_ = o['joinery'] or JOINERY[0]
                nx, nz = o['bars']
                bw = 0.075 if w < 1.6 else 0.10
                it = [(u0, u0 + bw, d - 0.07, d - 0.01, v0, s_), (u1 - bw, u1, d - 0.07, d - 0.01, v0, s_), (u0, u1, d - 0.07, d - 0.01, v0, v0 + bw * (4.0 if o['door'] else 1.2))]
                if detail >= 2:
                    it += [(u0 + w * k / nx - bw / 2, u0 + w * k / nx + bw / 2, d - 0.08, d - 0.01, v0, s_ if r > 0 else v1) for k in range(1, nx)]
                    it += [(u0, u1, d - 0.075, d - 0.01, v0 + (s_ - v0) * k / nz - bw * 0.4, v0 + (s_ - v0) * k / nz + bw * 0.4) for k in range(1, nz + (1 if r > 0 else 0))]
                wood.setdefault(j_, []).extend(it)
        fr = o['frame']
        if fr > 0 and detail >= 1:
            pr = -0.07
            stone += [(u0 - fr, u0, pr, 0.02, v0, s_), (u1, u1 + fr, pr, 0.02, v0, s_)]
            if r > 0:
                for p, q in zip(hd[:-1], hd[1:]):                 # voussoirs
                    m_, cx, cz = (u0 + u1) / 2.0, 0.0, 0.0
                    n0 = np.array((p[0] - m_, (p[1] - s_) * (w / 2.0) / max(r, 1e-6)))
                    n1 = np.array((q[0] - m_, (q[1] - s_) * (w / 2.0) / max(r, 1e-6)))
                    n0, n1 = n0 / max(np.hypot(*n0), 1e-9), n1 / max(np.hypot(*n1), 1e-9)
                    a = [f.p(p[0], pr, p[1]), f.p(q[0], pr, q[1]), f.p(q[0] + n1[0] * fr, pr, q[1] + n1[1] * fr), f.p(p[0] + n0[0] * fr, pr, p[1] + n0[1] * fr)]
                    b = [f.p(q[0] + n1[0] * fr, 0.0, q[1] + n1[1] * fr), f.p(p[0] + n0[0] * fr, 0.0, p[1] + n0[1] * fr)]
                    face(a, [(p[0], p[1]), (q[0], q[1]), (q[0], q[1] + fr), (p[0], p[1] + fr)], LR.STONE, trim)
                    face([a[3], a[2], b[0], b[1]], [(0, 0), (1, 0), (1, 0.1), (0, 0.1)], LR.STONE, trim)
            else:
                stone.append((u0 - fr, u1 + fr, pr - 0.01, 0.02, v1, v1 + fr * 1.15))
            if o['sill']:
                stone.append((u0 - fr - 0.05, u1 + fr + 0.05, pr - 0.10, 0.02, v0 - 0.14, v0))
            if o['hood']:
                z_ = v1 + fr * 1.15
                stone.append((u0 - fr - 0.14, u1 + fr + 0.14, pr - 0.18, 0.02, z_, z_ + 0.13))
        if o['shut'] and detail >= 1:
            sw = w * 0.52
            shut.setdefault(o['shut'], []).extend([(u0 - fr - sw + 0.03, u0 - fr + 0.03, -0.12, -0.05, v0 + 0.02, s_), (u1 + fr - 0.03, u1 + fr + sw - 0.03, -0.12, -0.05, v0 + 0.02, s_)])
        if o['box'] and detail >= 2:
            wood.setdefault(JOINERY[1], []).append((u0 - 0.05, u1 + 0.05, -0.42, -0.17, v0 - 0.12, v0 + 0.10))
            flowers.append((u0, u1, v0))
    B.add(V, F, U, bid, kind=K_, col=C, lit=LT, top=T)
    boxes(B, f, stone, bid, LR.STONE, trim)
    for c, it in wood.items():
        boxes(B, f, it, bid, LR.WOOD, c)
    for c, it in shut.items():
        boxes(B, f, it, bid, LR.WOOD, c)
    if flowers:
        rs = rnd or B.rs
        for (u0, u1, v0) in flowers:
            tuft(B, rs, lambda: f.p(rs.uniform(u0 - 0.1, u1 + 0.1), rs.uniform(-0.52, -0.12), v0 + rs.uniform(-0.12, 0.34)), 34, 0.10, bid)


BLOOM = [S(0.62, 0.52, 0.78), S(0.90, 0.88, 0.92), S(0.80, 0.46, 0.55), S(0.52, 0.50, 0.80)]
LEAF = [S(0.22, 0.32, 0.14), S(0.28, 0.38, 0.17), S(0.18, 0.27, 0.13), S(0.34, 0.40, 0.20)]


def tuft(B, rs, where, n, size, bid=0.0, bloom=0.35):
    """leaves and flowers: n small faces, each its own turn"""
    V, F, C = [], [], []
    fl = rs.choice(BLOOM)
    for _ in range(n):
        p = np.asarray(where())
        a, b = np.array([rs.gauss(0, 1) for _ in range(3)]), np.array([rs.gauss(0, 1) for _ in range(3)])
        a /= np.linalg.norm(a)
        b -= a * float(np.dot(a, b))
        b /= max(np.linalg.norm(b), 1e-6)
        q = size * rs.uniform(0.6, 1.3)
        o = len(V)
        V += [tuple(p + a * q), tuple(p + b * q * 0.7), tuple(p - a * q), tuple(p - b * q * 0.7)]
        F.append([o, o + 1, o + 2, o + 3])
        C.append(fl if rs.random() < bloom else rs.choice(LEAF))
    B.add(V, F, None, bid, kind=LR.CLOTH, col=C, top=0.0)


# ---------- roofs ----------
def slope(B, P, th, bid, col, under=None):
    """one slope of a roof, th thick: P its four corners from the eave's left, seen from outside, over its top (eave left, eave right, ridge right,
    ridge left)"""
    P = [np.asarray(p, float) for p in P]
    n = np.cross(P[1] - P[0], P[3] - P[0])
    n /= max(np.linalg.norm(n), 1e-9)
    if n[2] < 0:
        n = -n
    Q = [p - n * th for p in P]
    w0, w1 = float(np.linalg.norm(P[1] - P[0])), float(np.linalg.norm(P[2] - P[3]))
    s_ = float(np.linalg.norm((P[2] + P[3]) / 2 - (P[0] + P[1]) / 2))
    o = (w0 - w1) / 2.0
    V = [tuple(p) for p in P + Q]
    B.add(V, [[0, 1, 2, 3]], [[(0, 0), (w0, 0), (w0 - o, s_), (o, s_)]], bid, kind=LR.TILES, col=col, top=0.0)
    u = under or TRIM[1]
    B.add(V, [[4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3], [7, 6, 5, 4]], None, bid, kind=LR.WOOD, col=u, top=0.0)


def ridge(B, p, q, bid, col, r=0.14):
    E.bars(B, [(p, q)], 2 * r, bid, LR.TILES, tuple(c * 0.85 for c in col))


def chimney(B, f, a, d, z0, z1, bid, col, w=0.62, l=0.95, pots=2):
    boxes(B, f, [(a - w / 2, a + w / 2, d - l / 2, d + l / 2, z0, z1), (a - w / 2 - 0.09, a + w / 2 + 0.09, d - l / 2 - 0.09, d + l / 2 + 0.09, z1 - 0.28, z1 - 0.10)], bid, LR.STONE, col)
    for k in range(pots):
        p = f.p(a, d + (k - (pots - 1) / 2.0) * 0.42, 0.0)
        k0, c0 = B.cur['kind'], B.cur['col']
        B.cur['kind'], B.cur['col'] = LR.PLASTER, S(0.62, 0.40, 0.28)
        K.lathe(B, p[0], p[1], [(0.13, f.z + z1 - 0.05), (0.15, f.z + z1 + 0.30), (0.11, f.z + z1 + 0.42)], seg=6, bid=bid)
        B.cur['kind'], B.cur['col'] = k0, c0


def dormer(H, f, a, d, z, w, h, rh, back, bid, wall, wkind, slate, trim, joinery):
    """a dormer: its front at (a, d), its sill's floor at z, its little gabled roof running back into the slope"""
    B = H.B
    q = f.sub(a - w / 2.0, d, z)
    lt, lc = H.glow(0.9)
    ww = w - 0.62
    facade(B, q, w, 0.0, h, [op((w - ww) / 2, (w + ww) / 2, 0.28, h - 0.16, 0.0, lt, lc, (2, 2), 0.10, joinery=joinery)], bid, wkind, wall, 0.12, trim, 2,
           gable=[(0.0, h), (w / 2.0, h + rh), (w, h)])
    boxes(B, q, [(0.0, 0.10, 0.0, back, 0.0, h), (w - 0.10, w, 0.0, back, 0.0, h)], bid, wkind, wall)
    o, g = 0.20, 0.26
    k = rh / (w / 2.0)
    for sg in (-1, 1):
        e, m = (-o, w / 2.0) if sg < 0 else (w + o, w / 2.0)
        P = [q.p(e, -g, h - o * k + 0.10), q.p(e, back, h - o * k + 0.10), q.p(m, back, h + rh + 0.10), q.p(m, -g, h + rh + 0.10)]
        slope(B, P if sg > 0 else [P[1], P[0], P[3], P[2]], 0.10, bid, slate, trim)


# ---------- houses ----------
def style(rnd, stone=None):
    """a house's colours: its walls, its trim, its roof, its shutters, its joinery"""
    ws = WALLS if stone is None else [q for q in WALLS if (q[0] == LR.STONE) == stone]
    k, c, _ = rnd.choices(ws, [q[2] for q in ws])[0]
    j = rnd.uniform(0.90, 1.06)
    c = tuple(v * j * rnd.uniform(0.985, 1.015) for v in c)
    s_ = rnd.choice(SLATES)
    j = rnd.uniform(0.86, 1.14)
    return dict(kind=k, col=c, trim=rnd.choice(TRIM), slate=tuple(v * j for v in s_), shut=rnd.choice(SHUT), joinery=rnd.choices(JOINERY, (5, 3, 2))[0],
                base=rnd.choice((S(0.70, 0.67, 0.61), S(0.66, 0.63, 0.58), S(0.74, 0.70, 0.63))))


def rows(H, st, ln, floors, fh, base=0.0, dens=1.0, shutters=0.4, boxes_=0.2, ground='plain', side=False, tall=1.0, first=0):
    """the openings of a wall ln long: bay by bay, floor by floor (fh: each floor's height), the windows of a floor alike, one over another"""
    r = H.rnd
    n = max(1, int(round(ln / r.uniform(2.05, 2.65))))
    bay = ln / n
    ww = min(bay - 0.80, r.uniform(0.98, 1.25)) * (0.85 if side else 1.0)
    if ww < 0.45:
        return []
    sh = st['shut'] if r.random() < shutters and bay > ww * 2.05 + 0.40 else None
    arched = r.random() < 0.34
    ops = []
    z = base
    for k in range(floors):
        hk = fh[k]
        gone = r.random() < 0.10
        for i in range(n):
            a = (i + 0.5) * bay
            if side and r.random() < 0.45:
                continue
            if r.random() > dens or (gone and r.random() < 0.3):
                continue
            lt, lc = H.glow(1.0 if k else 1.25)
            if k == first and ground != 'plain' and not side:
                w_ = min(bay - 0.55, 1.75)
                hh = min(hk - 0.75, 2.75)
                dr = ground == 'door' and i == n // 2
                lt, lc = H.glow(1.45)
                ops.append(op(a - w_ / 2, a + w_ / 2, z + (0.06 if dr else 0.50), z + hh, w_ * 0.5 if arched else 0.28, lt * 1.15, lc, (2, 2), 0.20, sill=not dr, door=dr,
                              joinery=st['joinery']))
                continue
            if k == first and not side and i == (n // 2 if n % 2 else r.choice((0, n - 1))):       # the door
                w_ = min(1.25, bay - 0.7)
                ops.append(op(a - w_ / 2, a + w_ / 2, z + 0.05, z + min(2.55, hk - 0.5), w_ * 0.5 if arched else 0.0, lt * 0.8, lc, (2, 1), 0.20, sill=False, hood=not arched,
                              door=True, joinery=st['joinery']))
                continue
            hw = min(hk - 1.12, (2.10 if k == first + 1 else 1.78) * tall)
            sill = z + (0.62 if k == first + 1 else 0.80)
            ops.append(op(a - ww / 2, a + ww / 2, sill, sill + hw, ww * 0.5 if arched and k <= first + 1 else 0.0, lt, lc, (2, 3 if hw > 1.7 else 2), 0.15, shut=sh,
                          box=boxes_ > 0 and k > first and r.random() < boxes_, hood=(k == first + 1 and not arched), joinery=st['joinery']))
        z += hk
    return ops


def house(H, at, w, l, floors=3, roof='gable', st=None, sink=8.0, detail=2, arcade=False, bid=None, sides=(1, -1), turret=0, balcony=0.22, gable='plain', pitch=None, lamp=False):
    """a tall town house (at: the middle of its front's foot, its front toward -d): stone below, plaster or stone above, real openings floor by
    floor, courses between them, a cornice, a steep roof of slates with dormers and chimneys. sink: how far its walls go down the slope (their
    lower part has its own small windows where it shows). Returns its height"""
    B, r = H.B, H.rnd
    bid = r.random() if bid is None else bid
    st = st or style(r)
    B.cur.update(kind=st['kind'], col=st['col'], open=None)
    fh = [r.uniform(3.5, 4.0) if arcade else r.uniform(3.2, 3.7)] + [r.uniform(2.95, 3.35)] + [r.uniform(2.75, 3.0)] * max(floors - 2, 0)
    fh = fh[:floors]
    h = sum(fh) + 0.25
    fr = at.sub(-w / 2.0, 0.0, 0.0)
    front, trim = at.faces_eye(-0.05), st['trim']
    P = pitch or r.uniform(1.12, 1.42)                             # the roof's rise over its run
    # the front
    gab = None
    if roof == 'gable':
        rh = w / 2.0 * P
        if gable == 'step':
            m = max(3, int(rh / 1.05))
            g = []
            for i in range(m):
                a = w / 2.0 * i / m
                g += [(a, h + rh * i / m + 0.75), (w / 2.0 * (i + 1) / m, h + rh * i / m + 0.75)]
            g += [(w - a, z) for a, z in g[::-1]]
            gab = [(0.0, h)] + g + [(w, h)]
        elif gable == 'curve':
            g = [(0.0, h + 0.9), (w * 0.10, h + 1.0)]
            g += [(w * (0.10 + 0.24 * t), h + 1.0 + (rh * 0.62) * (t ** 1.9)) for t in (0.25, 0.5, 0.75, 1.0)]
            g += [(w * 0.34, h + rh * 0.80), (w * 0.38, h + rh * 0.95), (w * 0.44, h + rh * 1.08), (w * 0.5, h + rh * 1.13)]
            gab = [(0.0, h)] + g + [(w - a, z) for a, z in g[::-1][1:]] + [(w, h)]
        else:
            gab = [(0.0, h), (w / 2.0, h + rh), (w, h)]
    if front:
        ground = 'plain' if arcade else r.choices(('plain', 'shop', 'door'), (0.5, 0.25, 0.25))[0]
        ops = rows(H, st, w, floors, fh, 0.0, 0.97, 0.42, 0.16 if detail >= 2 else 0.0, ground)
        if arcade:
            ops = [o for o in ops if o['v0'] > fh[0]]
            n = max(2, int(round(w / 3.1)))
            b = w / n
            zt_ = fh[0] - 0.55
            ops += [op(i * b + 0.42, (i + 1) * b - 0.42, -0.02, zt_, min((b - 0.84) / 2.0, zt_ - 1.6), open_=True, frame=0.24, sill=False) for i in range(n)]
        if roof == 'gable' and rh > 3.2:                             # windows in the gable
            k = 2 if w > 7.4 and rh > 4.8 and r.random() < 0.6 else 1
            for i in range(k):
                a = w / 2.0 + (i - (k - 1) / 2.0) * 1.9
                lt, lc = H.glow(0.8)
                gw, gh = 0.95, min(1.55, rh * 0.36)
                boxed = op(a - gw / 2, a + gw / 2, h + 0.55, h + 0.55 + gh, gw * 0.5 if r.random() < 0.6 else 0.0, lt, lc, (2, 2), 0.14, joinery=st['joinery'])
                gable_window(B, fr, boxed, bid, trim, st)
        facade(B, fr, w, -sink, h, ops, bid, st['kind'], st['col'], 0.24, trim, detail, r, gab)
        if arcade:
            # behind the arches: a walk, its ceiling, shops lit within, a lamp
            q = fr.sub(0.0, 2.9, 0.0)
            n = max(2, int(round(w / 3.1)))
            b = w / n
            so = []
            for i in range(n):
                lt, lc = H.glow(1.5)
                so.append(op(i * b + 0.55, (i + 1) * b - 0.55, 0.30, fh[0] - 1.05, 0.0, lt * 1.1, lc, (3, 2), 0.0, joinery=st['joinery']))
            facade(B, q, w, -0.2, fh[0], so, bid, LR.PLASTER, S(0.86, 0.80, 0.70), 0.12, trim, 1)
            boxes(B, fr, [(0.0, w, 0.0, 3.0, fh[0] - 0.12, fh[0]), (0.0, w, 0.0, 3.0, -0.25, -0.02)], bid, LR.STONE, st['base'])
            p = fr.p(w / 2.0, 1.5, fh[0] - 0.75)
            H.lamp(p[0], p[1], p[2], 'arcade', E.GOLD)
        else:
            boxes(B, fr, [(-0.05, w + 0.05, -0.10, 0.05, -sink, 0.42)], bid, LR.STONE, st['base'])
        # courses between the floors, corner stones, a cornice
        z = 0.0
        it = []
        for k, hk in enumerate(fh[:-1]):
            z += hk
            if k == 0 or r.random() < 0.35:
                it.append((-0.04, w + 0.04, -0.11, 0.05, z + 0.05, z + 0.24))
        boxes(B, fr, it, bid, LR.STONE, trim)
        if st['kind'] == LR.PLASTER and detail >= 2 and r.random() < 0.55:
            q = []
            k = 0
            z = fh[0] + 0.3
            while z + 0.55 < h:
                wq = 0.52 if k % 2 else 0.34
                q += [(-0.03, wq, -0.05, 0.03, z, z + 0.42), (w - wq, w + 0.03, -0.05, 0.03, z, z + 0.42)]
                z += 0.46
                k += 1
            boxes(B, fr, q, bid, LR.STONE, trim)
        if roof != 'gable':
            boxes(B, fr, [(-0.18, w + 0.18, -0.22, 0.05, h - 0.42, h - 0.22), (-0.30, w + 0.30, -0.36, 0.05, h - 0.22, h + 0.02)], bid, LR.STONE, trim)
        if not arcade and floors >= 3 and r.random() < balcony and detail >= 2:
            bw = min(w * r.uniform(0.35, 0.8), w - 0.6)
            z = fh[0] + 0.12
            boxes(B, fr, [(w / 2 - bw / 2, w / 2 + bw / 2, -1.05, 0.0, z, z + 0.16)] + [(w / 2 + s_ * (bw / 2 - 0.35) - 0.09, w / 2 + s_ * (bw / 2 - 0.35) + 0.09, -0.75, 0.0, z - 0.45, z) for s_ in (-1, 1)],
                  bid, LR.STONE, trim)
            a0, a1 = w / 2 - bw / 2 + 0.05, w / 2 + bw / 2 - 0.05
            it = [(a0, a1, -1.02, -0.97, z + 1.02, z + 1.08), (a0, a0 + 0.05, -1.0, 0.0, z + 1.02, z + 1.08), (a1 - 0.05, a1, -1.0, 0.0, z + 1.02, z + 1.08)]
            m = int(bw / 0.16)
            it += [(a0 + (a1 - a0) * i / m - 0.014, a0 + (a1 - a0) * i / m + 0.014, -1.01, -0.98, z + 0.16, z + 1.04) for i in range(m + 1)]
            boxes(B, fr, it, bid, LR.WOOD, IRON)
            if r.random() < 0.5:
                tuft(B, r, lambda: fr.p(r.uniform(a0, a1), r.uniform(-1.16, -0.9), z + r.uniform(0.3, 1.1)), 90, 0.10, bid)
    else:
        boxes(B, fr, [(0.0, w, 0.0, 0.05, -sink, h)], bid, st['kind'], st['col'])
        if gab:
            B.add([fr.p(a, 0.0, z) for a, z in gab], [list(range(len(gab)))], [gab], bid, kind=st['kind'], col=st['col'], top=h)
    # the sides
    for sg in (1, -1):
        s_ = at.sub(w / 2.0, 0.0, 0.0, math.pi / 2.0) if sg > 0 else at.sub(-w / 2.0, l, 0.0, -math.pi / 2.0)
        gs = None
        if roof == 'eaves':
            gs = [(0.0, h), (l / 2.0, h + l / 2.0 * P), (l, h)]
        if sg in sides and s_.faces_eye(0.02):
            ops = rows(H, st, l, floors, fh, 0.0, 0.8, 0.15, 0.0, 'plain', True)
            facade(B, s_, l, -sink, h, ops, bid, st['kind'], st['col'], 0.24, trim, min(detail, 1), r, gs)
        elif s_.faces_eye(-0.02):
            facade(B, s_, l, -sink, h, [], bid, st['kind'], st['col'], 0.24, trim, 0, r, gs)
    b_ = at.sub(w / 2.0, l, 0.0, math.pi)
    boxes(B, b_, [(0.0, w, 0.0, 0.05, -1.0, h)], bid, st['kind'], st['col'])
    # the roof
    sl, th = st['slate'], 0.16
    ch = tuple(c * 0.92 for c in st['base'])
    if roof == 'gable':
        o, g = 0.38, 0.34 if gable == 'plain' else -0.30
        for sg in (-1, 1):
            e = sg * (w / 2.0 + o)
            ze = h - o * P + 0.14
            zr = h + rh + 0.14
            Q = [at.p(e, -g, ze), at.p(e, l + 0.3, ze), at.p(0.0, l + 0.3, zr), at.p(0.0, -g, zr)]
            slope(B, Q if sg > 0 else [Q[1], Q[0], Q[3], Q[2]], th, bid, sl, trim)
        ridge(B, at.p(0.0, -g, h + rh + 0.12), at.p(0.0, l + 0.3, h + rh + 0.12), bid, sl)
        if front and gable != 'plain':                                 # coping on the gable's edge
            pts = [fr.p(a, 0.12, z) for a, z in gab]
            E.bars(B, [(p, q) for p, q in zip(pts[:-1], pts[1:]) if math.dist(p, q) > 0.05], 0.30, bid, LR.STONE, trim, 0.14)
            K.lathe(B, *fr.p(w / 2.0, 0.12, 0.0)[:2], [(0.10, at.z + max(z for _, z in gab)), (0.20, at.z + max(z for _, z in gab) + 0.3), (0.0, at.z + max(z for _, z in gab) + 0.8)], seg=6, bid=bid, cap=False)
        elif front:                                                    # bargeboards
            for sg in (-1, 1):
                E.bars(B, [(at.p(sg * (w / 2.0 + o), -g - 0.03, h - o * P + 0.03), at.p(0.0, -g - 0.03, h + rh + 0.05))], 0.10, bid, LR.WOOD, trim, 0.30)
        for (sg, k) in ((r.choice((-1, 1)), 0.32), (r.choice((-1, 1)), 0.74)):
            if r.random() < 0.72:
                a = sg * w * 0.20
                chimney(B, at, a, l * k, h + rh * 0.35, h + rh + r.uniform(0.5, 1.2), bid, ch, pots=r.choice((1, 2, 2)))
        top = h + rh
    elif roof == 'eaves':
        rh = l / 2.0 * P
        o, g = 0.42, 0.30
        for sg in (-1, 1):
            d0 = l / 2.0 + sg * (l / 2.0 + o)
            ze, zr = h - o * P + 0.14, h + rh + 0.14
            Q = [at.p(-w / 2.0 - g, d0, ze), at.p(w / 2.0 + g, d0, ze), at.p(w / 2.0 + g, l / 2.0, zr), at.p(-w / 2.0 - g, l / 2.0, zr)]
            slope(B, Q, th, bid, sl, trim)
        ridge(B, at.p(-w / 2.0 - g, l / 2.0, h + rh + 0.12), at.p(w / 2.0 + g, l / 2.0, h + rh + 0.12), bid, sl)
        if front:
            n = max(1, int(round(w / r.uniform(2.7, 3.6))))
            for i in range(n):
                if r.random() < 0.86:
                    d = 0.85
                    dormer(H, at, -w / 2.0 + (i + 0.5) * w / n, d, h + d * P - 0.10, 1.5, 1.55, 0.95, 2.2, bid, st['col'], st['kind'], sl, trim, st['joinery'])
        for k in (-0.38, 0.38):
            if r.random() < 0.8:
                chimney(B, at, k * w, l / 2.0 + r.uniform(-0.9, 0.9), h + rh * 0.55, h + rh + r.uniform(0.7, 1.4), bid, ch, pots=r.choice((2, 2, 3)))
        top = h + rh
    else:                                                              # a steep hipped roof with a short ridge
        rh = min(w, l) / 2.0 * P
        o = 0.45
        hw, r0 = w / 2.0 + o, max(w / 2.0 - l / 2.0, 0.0) + 0.02
        d0, d1 = -o, l + o
        r1 = max(l / 2.0 - w / 2.0, 0.0)
        ze, zr = h - o * P + 0.14, h + rh + 0.14
        c_ = [at.p(-hw, d0, ze), at.p(hw, d0, ze), at.p(hw, d1, ze), at.p(-hw, d1, ze)]
        t_ = [at.p(-r0, l / 2.0 - r1, zr), at.p(r0, l / 2.0 - r1, zr), at.p(r0, l / 2.0 + r1, zr), at.p(-r0, l / 2.0 + r1, zr)]
        for i in range(4):
            j = (i + 1) % 4
            slope(B, [c_[i], c_[j], t_[j], t_[i]], th, bid, sl, trim)
        E.bars(B, [(c_[i], t_[i]) for i in range(4)], 0.18, bid, LR.TILES, tuple(c * 0.85 for c in sl))
        if front:
            n = max(1, int(w / 3.6))
            for i in range(n):
                d = 0.8
                dormer(H, at, -w / 2.0 + (i + 0.5) * w / n, d, h + d * P - 0.10, 1.45, 1.5, 0.9, 2.0, bid, st['col'], st['kind'], sl, trim, st['joinery'])
        for k in (-0.3, 0.3):
            chimney(B, at, k * w, l * 0.55, h + rh * 0.35, h + rh + r.uniform(0.4, 1.0), bid, ch)
        K.lathe(B, *at.p(0.0, l / 2.0, 0.0)[:2], [(0.12, at.z + zr), (0.18, at.z + zr + 0.35), (0.0, at.z + zr + 1.3)], seg=6, bid=bid, cap=False)
        top = h + rh
    if turret and front:
        corner_turret(H, at.sub(turret * w / 2.0, 0.15, 0.0), r.uniform(1.25, 1.6), fh[0] * 0.9, h + r.uniform(0.6, 2.2), bid, st)
    if lamp and front:
        p = at.p(r.choice((-1, 1)) * w * 0.36, -0.55, min(3.0, fh[0] - 0.4))
        H.lamp(p[0], p[1], p[2], 'wall', r.choice((E.GOLD, E.CANDLE, E.HONEY)))
    return top


def gable_window(B, f, o, bid, trim, st):
    """a window set on a gable's face (the gable itself is one plane, so this one stands a little before it)"""
    q = f.sub(o['u0'] - 0.20, -0.24, o['v0'] - 0.20)
    w, h = o['u1'] - o['u0'] + 0.40, o['v1'] - o['v0'] + 0.38
    o = dict(o, u0=0.20, u1=w - 0.20, v0=0.20, v1=h - 0.18, frame=0.0, sill=False)
    facade(B, q, w, 0.0, h, [o], bid, LR.STONE, trim, 0.19, trim, 2)
    boxes(B, q, [(-0.01, 0.02, 0.0, 0.26, 0.0, h), (w - 0.02, w + 0.01, 0.0, 0.26, 0.0, h), (-0.05, w + 0.05, -0.04, 0.26, h, h + 0.12), (-0.09, w + 0.09, -0.10, 0.26, -0.10, 0.06)],
          bid, LR.STONE, trim)


def corner_turret(H, at, r, z0, z1, bid, st, seg=10):
    """a round turret on a corner, corbelled out over the ground floor, under a tall cone of slates"""
    B, rd = H.B, H.rnd
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur['kind'], B.cur['col'] = LR.STONE, st['trim']
    x, y, z = at.x, at.y, at.z
    K.lathe(B, x, y, [(0.25, z + z0 - 1.6), (r * 0.62, z + z0 - 0.9), (r * 0.95, z + z0 - 0.3), (r + 0.12, z + z0), (r + 0.12, z + z0 + 0.25)], seg=seg, bid=bid)
    B.cur['kind'], B.cur['col'] = st['kind'], st['col']
    K.lathe(B, x, y, [(r, z + z0 + 0.2), (r, z + z1)], seg=seg, bid=bid)
    B.cur['kind'], B.cur['col'] = LR.STONE, st['trim']
    K.lathe(B, x, y, [(r + 0.02, z + z1 - 0.3), (r + 0.26, z + z1 - 0.05), (r + 0.26, z + z1 + 0.12)], seg=seg, bid=bid)
    B.cur['kind'], B.cur['col'] = LR.TILES, st['slate']
    sp = r * rd.uniform(3.0, 3.8)
    K.lathe(B, x, y, [(r + 0.34, z + z1 + 0.05), (r * 0.80, z + z1 + sp * 0.26), (r * 0.42, z + z1 + sp * 0.58), (0.05, z + z1 + sp)], seg=seg * 2, bid=bid, cap=False)
    B.cur['kind'], B.cur['col'] = LR.GILT, (0.9, 0.7, 0.35)
    K.lathe(B, x, y, [(0.05, z + z1 + sp - 0.1), (0.12, z + z1 + sp + 0.15), (0.0, z + z1 + sp + 0.9)], seg=6, bid=bid, cap=False)
    B.cur['kind'], B.cur['col'] = k0, c0
    n = max(1, int((z1 - z0) / 3.1))
    for j in range(seg):
        a = 2 * math.pi * (j + 0.5) / seg
        f = At(x + r * math.cos(math.pi / seg) * math.cos(a), y + r * math.cos(math.pi / seg) * math.sin(a), z, a + math.pi / 2.0)
        if not f.faces_eye(0.05):
            continue
        for k in range(n):
            if rd.random() < 0.7:
                lt, lc = H.glow(1.1)
                zz = z0 + (k + 0.35) * (z1 - z0) / n
                w_ = 2 * r * math.sin(math.pi / seg) * 0.62
                E.pane(B, f, 0.0, zz, w_, 1.45, w_ * 0.5, lt, lc, bid, 0.02, 8)
                E.bars(B, [(f.p(s_ * w_ / 2, -0.04, zz), f.p(s_ * w_ / 2, -0.04, zz + 1.1)) for s_ in (-1, 1)] + [(f.p(-w_ / 2 - 0.05, -0.06, zz - 0.05), f.p(w_ / 2 + 0.05, -0.06, zz - 0.05))],
                       0.10, bid, LR.STONE, st['trim'])


# ---------- the water's side ----------
def courses(B, f, a0, a1, z0, z1, hz, r, bid, col, d=-0.03, z_wet=None, clear=()):
    """a wall's face laid in single stones, each in its own tone and proud of the wall by a hair (f: its frame, the face at d 0): from a0 to a1,
    z0 to z1, in rows about hz high; darker and greener where the water reaches (under z_wet); none where an opening is (clear: (a0, a1, z0, z1))"""
    V, F, U, C = {}, {}, {}, {}
    z, row = z0, 0
    j = 0.02
    while z < z1 - 0.05:
        h_ = min(hz * r.uniform(0.85, 1.12), z1 - z)
        if z1 - z - h_ < 0.3 * hz:
            h_ = z1 - z
        a = a0 - r.uniform(0.0, hz * 1.5)
        while a < a1:
            w_ = hz * r.uniform(1.5, 2.9)
            b0, b1 = max(a, a0), min(a + w_, a1)
            a += w_
            if b1 - b0 < 0.12 or any(b1 > c[0] and b0 < c[1] and z + h_ > c[2] and z < c[3] for c in clear):
                continue
            wet = 0.0 if z_wet is None else min(max((z_wet + r.uniform(-0.25, 0.25) - z) / 0.7, 0.0), 1.0)
            g = r.uniform(0.80, 1.14) * (1.0 - 0.42 * wet)
            t = (1.0 - 0.10 * wet, r.uniform(0.985, 1.015), r.uniform(0.94, 1.04) * (1.0 - 0.10 * wet))
            q = [f.p(b0 + j, d, z + j), f.p(b1 - j, d, z + j), f.p(b1 - j, d, z + h_ - j), f.p(b0 + j, d, z + h_ - j)]
            B.add(q, [[0, 1, 2, 3]], [[(b0, z), (b1, z), (b1, z + h_), (b0, z + h_)]], bid + 0.37 * r.random(), kind=LR.STONE, col=tuple(c * g * k for c, k in zip(col, t)), top=0.0)
        z += h_
        row += 1


def quay(H, pts, z1, z0, bid=0.3, col=None, arches=0.22, steps=True, rail=False, blocks=0.0, lantern=0.0):
    """a quay's wall along a line of points (left to right as the eye sees them): courses of stone, a coping, buttresses, dark low arches for
    boats here and there, stairs down to the water. blocks: the height of its courses, each stone laid and toned by itself (0: one plain
    face); lantern: how many of its buttresses carry a lantern low over the water (0 to 1)"""
    B, r = H.B, H.rnd
    col = col or S(0.62, 0.60, 0.55)
    B.cur.update(kind=LR.STONE, col=col, open=None)
    dark = tuple(c * 0.55 for c in col)
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        f = At(p[0], p[1], 0.0, math.atan2(q[1] - p[1], q[0] - p[0]))
        ops = []
        if ln > 7.0 and r.random() < arches:
            w = min(3.2, ln * 0.4)
            ops = [op(ln / 2 - w / 2, ln / 2 + w / 2, z0 + 0.4, z0 + 0.4 + w * 0.95, w * 0.5, 0.0, DARK, (1, 1), 0.30, sill=False)]
        facade(B, f, ln, z0 - 3.0, z1, ops, bid + 0.013 * i, LR.STONE, tuple(c * (0.55 if blocks else r.uniform(0.93, 1.05)) for c in col), 0.9, tuple(c * 1.1 for c in col), 1)
        if blocks:
            courses(B, f, 0.0, ln, z0 - 0.5, z1 - 0.02, blocks, r, bid, col, -0.03, z0 + 0.7, [(o['u0'] - 0.36, o['u1'] + 0.36, o['v0'] - 0.5, o['v1'] + 0.36) for o in ops])
        boxes(B, f, [(-0.05, ln + 0.05, -0.16, 0.75, z1 - 0.02, z1 + 0.30)], bid, LR.STONE, tuple(c * 1.18 for c in col))
        # where the water has stood: a darker foot
        if not blocks:
            boxes(B, f, [(0.0, ln, -0.03, 0.02, z0 - 3.0, z0 + 0.75)], bid + 0.3, LR.STONE, dark)
        if ln > 5.0:
            boxes(B, f, [(-0.55, 0.55, -0.45, 0.2, z0 - 3.0, z1 - 0.25)], bid + 0.1, LR.STONE, tuple(c * (0.55 if blocks else 1.04) for c in col))
            if blocks:
                courses(B, f, -0.57, 0.57, z0 - 0.5, z1 - 0.26, blocks, r, bid, tuple(c * 1.06 for c in col), -0.48, z0 + 0.7)
            if lantern and r.random() < lantern:                # an iron arm and its lantern, over the water
                zl = z1 - r.uniform(0.9, 1.3)
                E.bars(B, [(f.p(0.0, -0.45, zl + 0.45), f.p(0.0, -1.05, zl + 0.45)), (f.p(0.0, -0.45, zl + 0.05), f.p(0.0, -0.95, zl + 0.43))], 0.05, 0.0, LR.WOOD, IRON)
                p = f.p(0.0, -1.0, zl)
                k0, c0 = B.cur['kind'], B.cur['col']
                B.cur['kind'], B.cur['col'] = LR.WOOD, IRON
                K.lathe(B, p[0], p[1], [(0.27, zl + 0.20), (0.14, zl + 0.36), (0.0, zl + 0.52)], seg=6, bid=0.0, cap=False)
                K.lathe(B, p[0], p[1], [(0.10, zl - 0.30), (0.19, zl - 0.22), (0.19, zl - 0.18)], seg=6, bid=0.0)
                B.cur['kind'], B.cur['col'] = k0, c0
                H.lamp(p[0], p[1], p[2], 'quay', E.CANDLE if r.random() < 0.5 else E.GOLD)
        if steps and not ops and ln > 8.0 and r.random() < 0.30:
            n = max(6, int((z1 - z0) / 0.21))
            sw, a0 = 0.34, r.uniform(0.8, max(0.9, ln - n * 0.34 - 0.8))
            boxes(B, f, [(a0 + k * sw, a0 + (k + 1) * sw + 0.02, -1.6, 0.0, z0 - 2.5, z1 - (k + 1) * (z1 - z0) / n) for k in range(n)], bid + 0.2, LR.STONE, tuple(c * 1.05 for c in col))
        if rail:
            E.balustrade(B, [f.p(0.0, 0.25, z1 + 0.30), f.p(ln, 0.25, z1 + 0.30)], 0.95, 0.42, 5.0, bid, LR.STONE, tuple(c * 1.15 for c in col))


def stone_bridge(H, P0, P1, width, camber, arches, z_water, bid=0.6, col=None, n=120, lamps=0.0, ring=0.55, pier=1.0, colour=None, towers=False, blocks=0.0):
    """a stone bridge from P0 to P1 (x, y, z of its walk's middle), rising to its middle. arches: [(t0, t1, springing's height, rise), ...] along
    it, each round or low; between them piers with pointed cutwaters; a parapet, lanterns on posts (lamps: how far apart). blocks: the height
    of its courses, each stone laid and toned by itself (0: one plain face)"""
    B, r = H.B, H.rnd
    col = col or S(0.80, 0.76, 0.68)
    trim = tuple(c * 1.10 for c in col)
    B.cur.update(kind=LR.STONE, col=col, open=None)
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    ax = P1 - P0
    ln = math.hypot(ax[0], ax[1])
    side = np.array((-ax[1], ax[0], 0.0)) / ln
    ts = sorted(set(np.linspace(0, 1, n + 1).tolist() + [t for a in arches for t in (a[0], a[1])]))
    top = lambda t: P0[2] + ax[2] * t + camber * 4 * t * (1 - t)

    def under(t):
        for (t0, t1, zs, rise) in arches:
            if t0 <= t <= t1:
                u = abs((t - t0) / (t1 - t0) * 2 - 1)
                return zs + rise * math.sqrt(max(1 - u * u, 0.0))
        return None
    for sg in (-1.0, 1.0):
        o = side * sg * width / 2.0
        up, lo, hi = [], [], []
        V, F, U = [], [], []
        for t0, t1 in zip(ts[:-1], ts[1:]):
            tm = (t0 + t1) / 2
            solid = under(tm) is None
            a, b = P0 + ax * t0 + o, P0 + ax * t1 + o
            z0a, z0b = (z_water - 3.0, z_water - 3.0) if solid else (under(t0 + 1e-9), under(t1 - 1e-9))
            i = len(V)
            za, zb = top(t0), top(t1)
            V += [(a[0], a[1], z0a), (b[0], b[1], z0b), (b[0], b[1], zb), (a[0], a[1], za)]
            F.append([i, i + 1, i + 2, i + 3])
            U.append([(t0 * ln, z0a), (t1 * ln, z0b), (t1 * ln, zb), (t0 * ln, za)])
        if blocks:
            low = lambda t: z_water - 3.0 if under(t) is None else under(t)
            z, row = z_water - 0.6, 0
            zt_ = max(top(t) for t in ts)
            while z < zt_:
                hz = blocks * r.uniform(0.85, 1.12)
                u = -r.uniform(0.0, 1.6)
                while u < ln:
                    w_ = blocks * r.uniform(1.6, 2.9)
                    t0, t1 = max(u, 0.0) / ln, min(u + w_, ln) / ln
                    u += w_
                    if t1 - t0 < 1e-5:
                        continue
                    q = []
                    for t, e in ((t0, 1e-6), (t1, -1e-6)):
                        lo_, hi_ = low(t + e), top(t)
                        q.append((min(max(z, lo_), hi_), max(min(z + hz, hi_), min(lo_, hi_))))
                    if q[0][1] - q[0][0] < 0.02 and q[1][1] - q[1][0] < 0.02:
                        continue
                    a, b = P0 + ax * t0 + o, P0 + ax * t1 + o
                    g = r.uniform(0.80, 1.12) * (0.94 + 0.12 * math.sin(u / 7.0 + row)) * (0.55 if z < z_water + 0.7 else 0.80 if z < z_water + 1.6 else 1.0)
                    j = 0.022                                   # (the joints: a hair of the darker core shows between the stones)
                    d_ = side * sg * 0.03
                    B.add([(a[0] + d_[0] + ax[0] / ln * j, a[1] + d_[1] + ax[1] / ln * j, q[0][0] + j), (b[0] + d_[0] - ax[0] / ln * j, b[1] + d_[1] - ax[1] / ln * j, q[1][0] + j),
                           (b[0] + d_[0] - ax[0] / ln * j, b[1] + d_[1] - ax[1] / ln * j, q[1][1] - j), (a[0] + d_[0] + ax[0] / ln * j, a[1] + d_[1] + ax[1] / ln * j, q[0][1] - j)], [[0, 1, 2, 3]],
                          [[(t0 * ln, q[0][0]), (t1 * ln, q[1][0]), (t1 * ln, q[1][1]), (t0 * ln, q[0][1])]], bid, kind=LR.STONE, col=tuple(c * g * k_ for c, k_ in zip(col, (1.0, r.uniform(0.985, 1.015), r.uniform(0.95, 1.04)))), top=0.0)
                z += hz
                row += 1
        B.add(V, F, U, bid, kind=LR.STONE, col=tuple(c * 0.55 for c in col) if blocks else col, top=0.0)
        # the arches' rings, a string course, the parapet and its coping
        S0 = []
        for (t0, t1, zs, rise) in arches:
            m = 26 if not blocks else max(21, int((t1 - t0) * ln * 1.25 / (blocks * 1.05)) | 1)
            q = []
            for k in range(m + 1):
                th = math.pi * k / m
                t = (t0 + t1) / 2 - (t1 - t0) / 2 * math.cos(th)
                p = P0 + ax * t + side * sg * (width / 2.0 + 0.04)
                q.append((p[0], p[1], zs + rise * math.sin(th) + ring * 0.5))
            S0 += list(zip(q[:-1], q[1:]))
        if blocks:                                             # (each stone of the ring by itself, a little proud, in its own tone)
            for g in (0.84, 0.95, 1.04, 1.14):
                S1 = [s_ for i_, s_ in enumerate(S0) if (i_ * 7 + int(s_[0][2] * 13)) % 4 == (0.84, 0.95, 1.04, 1.14).index(g)]
                E.bars(B, S1, ring, bid, LR.STONE, tuple(c * g for c in trim), 0.16)
        else:
            E.bars(B, S0, ring, bid, LR.STONE, trim, 0.16)
        m = 40
        ln_ = [P0 + ax * k / m + side * sg * (width / 2.0 + 0.02) for k in range(m + 1)]
        E.bars(B, [((p[0], p[1], top(k / m) + 0.05), (q[0], q[1], top((k + 1) / m) + 0.05)) for k, (p, q) in enumerate(zip(ln_[:-1], ln_[1:]))], 0.22, bid, LR.STONE, trim, 0.22)
        ln_ = [P0 + ax * k / m + side * sg * (width / 2.0 - 0.16) for k in range(m + 1)]
        E.bars(B, [((p[0], p[1], top(k / m) + 0.55), (q[0], q[1], top((k + 1) / m) + 0.55)) for k, (p, q) in enumerate(zip(ln_[:-1], ln_[1:]))], 0.30, bid, LR.STONE, col, 0.95)
        E.bars(B, [((p[0], p[1], top(k / m) + 1.07), (q[0], q[1], top((k + 1) / m) + 1.07)) for k, (p, q) in enumerate(zip(ln_[:-1], ln_[1:]))], 0.44, bid, LR.STONE, trim, 0.14)
        if lamps:
            k = max(2, int(round(ln / lamps)))
            for i in range(k + 1):
                t = min(max(i / k, 0.012), 0.988)
                p = P0 + ax * t + side * sg * (width / 2.0 - 0.16)
                z = top(t) + 1.05
                E.bars(B, [((p[0], p[1], z), (p[0], p[1], z + 0.55))], 0.50, bid, LR.STONE, trim)
                E.bars(B, [((p[0], p[1], z + 0.5), (p[0], p[1], z + 2.2))], 0.10, bid, LR.WOOD, IRON)
                H.lamp(p[0], p[1], z + 2.42, 'bridge', colour or E.CANDLE)
    # the walk, the arches' undersides, the piers' cutwaters
    m = 40
    q = [P0 + ax * k / m for k in range(m + 1)]
    E.strip(B, [(p[0] - side[0] * width / 2, p[1] - side[1] * width / 2, top(k / m)) for k, p in enumerate(q)],
            [(p[0] + side[0] * width / 2, p[1] + side[1] * width / 2, top(k / m)) for k, p in enumerate(q)], bid, LR.STONE, tuple(c * 0.85 for c in col))
    for (t0, t1, zs, rise) in arches:
        m = 26
        a, b = [], []
        for k in range(m + 1):
            th = math.pi * k / m
            t = (t0 + t1) / 2 - (t1 - t0) / 2 * math.cos(th)
            p = P0 + ax * t
            z = zs + rise * math.sin(th)
            a.append((p[0] - side[0] * width / 2, p[1] - side[1] * width / 2, z))
            b.append((p[0] + side[0] * width / 2, p[1] + side[1] * width / 2, z))
        E.strip(B, a, b, bid, LR.STONE, tuple(c * 0.9 for c in col))
        for t in (t0, t1):                                              # the pier's cheek under the springing
            p = P0 + ax * t
            E.strip(B, [(p[0] - side[0] * width / 2, p[1] - side[1] * width / 2, z_water - 3.0), (p[0] + side[0] * width / 2, p[1] + side[1] * width / 2, z_water - 3.0)],
                    [(p[0] - side[0] * width / 2, p[1] - side[1] * width / 2, zs), (p[0] + side[0] * width / 2, p[1] + side[1] * width / 2, zs)], bid, LR.STONE, col)
    if pier > 0:
        ed = sorted(arches)
        for (a, b) in zip(ed[:-1], ed[1:]):
            tm, hw = (a[1] + b[0]) / 2, (b[0] - a[1]) / 2 * ln + 0.05
            c_ = P0 + ax * tm
            u = ax / ln
            zt = min(a[2], b[2]) + 0.6
            for sg in (-1.0, 1.0):
                e = c_ + side * sg * width / 2
                tip = e + side * sg * hw * 1.25
                l0, l1 = e - u * hw, e + u * hw
                V = [(l0[0], l0[1], z_water - 3), (tip[0], tip[1], z_water - 3), (l1[0], l1[1], z_water - 3), (l0[0], l0[1], zt), (tip[0], tip[1], zt), (l1[0], l1[1], zt), (e[0], e[1], zt + hw * 1.4)]
                B.add(V, [[0, 1, 4, 3], [1, 2, 5, 4], [3, 4, 6], [4, 5, 6]], None, bid, kind=LR.STONE, col=trim, top=0.0)


def boat(H, x, y, z, length, yaw, col=None, lantern=True, bid=0.0):
    """a small rowing boat, moored: a hull of planks with its sheer, thwarts, a lantern on a post at its bow"""
    B, r = H.B, H.rnd
    col = col or r.choice((S(0.30, 0.22, 0.16), S(0.22, 0.30, 0.36), S(0.42, 0.30, 0.20), S(0.60, 0.56, 0.48)))
    at = At(x, y, z, yaw)
    n = 12
    bw = length * 0.15
    L0, L1, L2 = [], [], []
    for i in range(n + 1):
        t = i / n * 2 - 1
        w = bw * max(1 - abs(t) ** 2.4, 0.0) ** 0.72 + 0.02
        sh = 0.42 + 0.34 * t * t
        L0.append((t * length / 2, w, sh))
    for sg in (-1, 1):
        rail_ = [at.p(a, sg * w, s_) for a, w, s_ in L0]
        bil = [at.p(a * 0.97, sg * w * 0.80, s_ * 0.35) for a, w, s_ in L0]
        keel = [at.p(a * 0.92, sg * w * 0.10, -0.12) for a, w, s_ in L0]
        E.strip(B, bil, rail_, bid, LR.WOOD, col)
        E.strip(B, keel, bil, bid, LR.WOOD, tuple(c * 0.7 for c in col))
        inn = [at.p(a * 0.985, sg * max(w - 0.09, 0.0), s_ - 0.02) for a, w, s_ in L0]
        E.strip(B, rail_, inn, bid, LR.WOOD, tuple(min(c * 1.5, 0.8) for c in col))
        flo = [at.p(a * 0.9, sg * w * 0.55, 0.06) for a, w, s_ in L0]
        E.strip(B, inn, flo, bid, LR.WOOD, tuple(c * 0.8 for c in col))
    boxes(B, at, [(a - 0.13, a + 0.13, -bw * 0.86, bw * 0.86, 0.34, 0.39) for a in (-length * 0.2, length * 0.02, length * 0.24)] + [(-length * 0.42, length * 0.42, -bw * 0.5, bw * 0.5, 0.02, 0.06)], bid, LR.WOOD,
          tuple(c * 0.9 for c in col))
    if lantern:
        boxes(B, at, [(length * 0.40 - 0.035, length * 0.40 + 0.035, -0.035, 0.035, 0.5, 1.75)], bid, LR.WOOD, IRON)
        p = at.p(length * 0.40, 0.0, 1.92)
        H.lamp(p[0], p[1], p[2], 'boat', E.HONEY)


def wall_line(H, pts, h, sink, bid=0.4, col=None, rail=True):
    """a terrace's wall along a line of points (x, y, z of its top): coursed stone, a coping, a balustrade over it"""
    B, r = H.B, H.rnd
    col = col or S(0.66, 0.63, 0.57)
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        if ln < 0.3:
            continue
        zt = (p[2] + q[2]) / 2.0
        f = At(p[0], p[1], zt, math.atan2(q[1] - p[1], q[0] - p[0]))
        boxes(B, f, [(-0.02, ln + 0.02, 0.0, 0.6, -h - sink, 0.0)], bid + 0.017 * i, LR.STONE, tuple(c * r.uniform(0.92, 1.06) for c in col))
        boxes(B, f, [(-0.04, ln + 0.04, -0.12, 0.70, 0.0, 0.20)], bid, LR.STONE, tuple(c * 1.15 for c in col))
        if rail:
            E.balustrade(B, [f.p(0.0, 0.28, 0.20), f.p(ln, 0.28, 0.20)], 0.90, 0.46, 6.0, bid, LR.STONE, tuple(c * 1.15 for c in col))


def lamp_post(H, x, y, z, h=3.6, colour=None, kind='street'):
    """a street lantern on an iron post"""
    B = H.B
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur['kind'], B.cur['col'] = LR.WOOD, IRON
    K.lathe(B, x, y, [(0.16, z), (0.16, z + 0.25), (0.07, z + 0.55), (0.05, z + h - 0.35), (0.12, z + h - 0.28)], seg=6, bid=0.0)
    s = 0.17
    E.bars(B, [((x + a * s, y + b * s, z + h - 0.3), (x + a * s * 1.25, y + b * s * 1.25, z + h + 0.25)) for a in (-1, 1) for b in (-1, 1)], 0.035, 0.0, LR.WOOD, IRON)
    K.lathe(B, x, y, [(0.30, z + h + 0.25), (0.16, z + h + 0.42), (0.0, z + h + 0.62)], seg=6, bid=0.0, cap=False)
    B.cur['kind'], B.cur['col'] = k0, c0
    H.lamp(x, y, z + h - 0.02, kind, colour or E.CANDLE)


def dome_hall(H, at, r, drum, cols=16, bid=None, stone=None, dome=None, wings=0.0, lantern=True):
    """a round hall under a great dome (at: its middle's floor): a drum of tall round-headed windows between columns, a ring of statues' plinths
    and a balustrade over its cornice, a ribbed dome of verdigris copper, a small lantern room on its top. Returns its height"""
    B, rd = H.B, H.rnd
    bid = rd.random() if bid is None else bid
    stone = tuple(c * rd.uniform(0.97, 1.05) for c in (stone or S(0.86, 0.81, 0.72)))
    dome = dome or rd.choice(TEAL)
    B.cur.update(kind=LR.STONE, col=stone, open=None)
    x, y, z = at.x, at.y, at.z
    K.lathe(B, x, y, [(r + 1.6, z - 9.0), (r + 1.5, z + 0.1), (r + 1.0, z + 0.1), (r + 1.0, z + 0.55), (r + 0.5, z + 0.55), (r + 0.5, z + 0.9)], seg=cols * 2, bid=bid)
    side = 2 * r * math.tan(math.pi / cols)
    for j in range(cols):
        a = 2 * math.pi * (j + 0.5) / cols + at.yaw
        f = At(x + r * math.cos(a), y + r * math.sin(a), z, a + math.pi / 2.0).sub(-side / 2.0, 0.0, 0.0)
        if not At(x + r * math.cos(a), y + r * math.sin(a), z, a + math.pi / 2.0).faces_eye(-0.12):
            continue
        lt, lc = H.glow(1.6)
        w = side * 0.46
        facade(B, f, side, 0.0, drum, [op(side / 2 - w / 2, side / 2 + w / 2, 1.6, drum - 1.7, w / 2, lt * 1.1, lc, (2, 5), 0.20)], bid, LR.STONE, stone, 0.35, stone, 2)
        for a_ in (0.0,):
            p = f.p(a_, -0.62, 0.0)
            K.column(B, p[0], p[1], z + 0.9, 0.30, drum - 1.9, 10, bid)
    B.cur['kind'], B.cur['col'] = LR.STONE, stone
    K.lathe(B, x, y, [(r + 0.35, z + drum - 1.0), (r + 1.10, z + drum - 0.85), (r + 1.10, z + drum - 0.35), (r + 1.35, z + drum - 0.1), (r + 1.35, z + drum + 0.10), (r + 0.4, z + drum + 0.12)], seg=cols * 2, bid=bid, cap=False)
    E.balustrade(B, [(x + (r + 1.05) * math.cos(2 * math.pi * j / (cols * 2)), y + (r + 1.05) * math.sin(2 * math.pi * j / (cols * 2)), z + drum + 0.10) for j in range(cols * 2 + 1)], 1.0, 0.5, 5.2, bid, LR.STONE, stone)
    z1, r1 = z + drum + 0.1, r * 0.97
    K.lathe(B, x, y, [(r1, z1), (r1, z1 + r * 0.22), (r1 + 0.18, z1 + r * 0.24), (r1 + 0.18, z1 + r * 0.29)], seg=cols * 2, bid=bid, cap=False)
    z1 += r * 0.29
    nk, hd = 14, r * 1.12
    prof = [(r1 * math.cos(k / nk * math.pi / 2) ** 0.93, z1 + hd * math.sin(k / nk * math.pi / 2)) for k in range(nk)]
    prof = [p for p in prof if p[0] > r * 0.17] + [(r * 0.17, z1 + hd * 0.985)]
    B.cur['kind'], B.cur['col'] = LR.GLAZE, dome
    K.lathe(B, x, y, prof, seg=cols * 4, bid=bid, cap=False)
    S_ = []
    for j in range(cols * 2):
        a = 2 * math.pi * j / (cols * 2)
        q = [(x + (p + 0.05) * math.cos(a), y + (p + 0.05) * math.sin(a), zz) for p, zz in prof]
        S_ += list(zip(q[:-1], q[1:]))
    E.bars(B, S_, 0.16 + 0.012 * r, bid, LR.GLAZE, tuple(c * 1.25 for c in dome))
    zt = z1 + hd * 0.985
    if lantern:
        rr, hh = r * 0.17, r * 0.34
        for j in range(8):
            a = 2 * math.pi * j / 8
            B.cur['kind'], B.cur['col'] = LR.STONE, stone
            K.column(B, x + rr * math.cos(a), y + rr * math.sin(a), zt, 0.10 + 0.01 * r, hh, 6, bid)
        K.lathe(B, x, y, [(rr * 1.35, zt + hh), (rr * 1.35, zt + hh + 0.25)], seg=16, bid=bid)
        B.cur['kind'], B.cur['col'] = LR.GLAZE, dome
        K.lathe(B, x, y, [(rr * 1.2, zt + hh + 0.2), (rr * 0.95, zt + hh + rr * 0.8), (rr * 0.4, zt + hh + rr * 1.5), (0.05, zt + hh + rr * 1.8)], seg=16, bid=bid, cap=False)
        B.cur['kind'], B.cur['col'] = LR.GILT, (0.9, 0.7, 0.35)
        K.lathe(B, x, y, [(0.06, zt + hh + rr * 1.75), (0.2 + 0.01 * r, zt + hh + rr * 1.75 + 0.5), (0.05, zt + hh + rr * 1.75 + 0.9), (0.0, zt + hh + rr * 1.75 + 3.0)], seg=8, bid=bid, cap=False)
        H.lamp(x, y, zt + hh * 0.5, 'belfry', E.GOLD)
        return zt + hh + rr * 1.75 + 3.0 - z
    return zt - z


# ---------- the landmarks ----------
def ring_panes(H, x, y, z, r, seg, zs, w, h, st, much=1.1, every=1, phase=0):
    """round-headed windows round a tower of seg flat sides, r to its corners, at the heights zs"""
    B = H.B
    rr = r * math.cos(math.pi / seg)
    for j in range(seg):
        if (j + phase) % every:
            continue
        a = 2 * math.pi * (j + 0.5) / seg
        f = At(x + rr * math.cos(a), y + rr * math.sin(a), z, a + math.pi / 2.0)
        if not f.faces_eye(0.02):
            continue
        for zz in zs:
            lt, lc = H.glow(much)
            E.pane(B, f, 0.0, zz, w, h, w * 0.5, lt, lc, 0.0, 0.03, 8)
            E.bars(B, [(f.p(s_ * (w / 2 + 0.05), -0.05, zz), f.p(s_ * (w / 2 + 0.05), -0.05, zz + h - w * 0.5)) for s_ in (-1, 1)]
                   + [(f.p(-w / 2 - 0.12, -0.08, zz - 0.08), f.p(w / 2 + 0.12, -0.08, zz - 0.08)), (f.p(-w / 2, -0.05, zz + h - w * 0.45), f.p(0.0, -0.05, zz + h + 0.04)),
                      (f.p(w / 2, -0.05, zz + h - w * 0.45), f.p(0.0, -0.05, zz + h + 0.04))], 0.12, 0.0, LR.STONE, st['trim'])


def round_tower(H, at, r, h, cone, st, seg=14, sink=10.0, lamp=False, little=0, flare=1.24):
    """a round tower: a battered foot, two string courses, windows in rows, a corbelled head, a tall cone of slates with a gilded tip; little:
    how many small turrets hang round its head. Returns its height"""
    B, rd = H.B, H.rnd
    x, y, z = at.x, at.y, at.z
    bid = rd.random()
    k0, c0 = B.cur['kind'], B.cur['col']

    def put(kind, col, prof, sg=seg, cap=True):
        B.cur['kind'], B.cur['col'] = kind, col
        K.lathe(B, x, y, prof, seg=sg, bid=bid, cap=cap)
    put(st['kind'], st['col'], [(r * 1.16, z - sink), (r * 1.10, z + 0.6), (r, z + 2.4), (r * 0.98, z + h)])
    for zz in (2.3, h * 0.52):
        put(LR.STONE, st['trim'], [(r + 0.02, z + zz), (r + 0.17, z + zz + 0.10), (r + 0.17, z + zz + 0.32), (r, z + zz + 0.40)], seg * 2, False)
    hd = max(1.4, r * 0.55)
    put(LR.STONE, st['trim'], [(r * 0.99, z + h - hd), (r * 1.08, z + h - hd * 0.72), (r * flare, z + h - hd * 0.34), (r * flare, z + h + 0.15), (r * flare + 0.10, z + h + 0.2), (r * flare + 0.10, z + h + 0.42)], seg * 2)
    zc = z + h + 0.40
    put(LR.TILES, st['slate'], [(r * flare + 0.42, zc - 0.12), (r * 1.02, zc + cone * 0.17), (r * 0.72, zc + cone * 0.38), (r * 0.36, zc + cone * 0.70), (0.06, zc + cone)], seg * 2, False)
    put(LR.GILT, (0.92, 0.72, 0.36), [(0.07, zc + cone - 0.15), (0.17 + 0.02 * r, zc + cone + 0.22), (0.05, zc + cone + 0.45), (0.0, zc + cone + 1.7)], 6, False)
    nr = max(1, int((h - hd - 3.2) / 3.5))
    w = min(1.05, 2 * r * math.sin(math.pi / seg) * 0.62)
    ring_panes(H, x, y, z, r, seg, [3.3 + (k + 0.1) * (h - hd - 3.4) / nr for k in range(nr)], w, 1.75, st, 1.15, 2, rd.randrange(2))
    ring_panes(H, x, y, z, r * flare, seg, [h - hd * 0.30], w * 0.9, hd * 0.42, st, 1.5)
    for j in range(little):
        a = 2 * math.pi * (j + 0.5) / little - math.pi / 2
        q = At(x + r * 1.10 * math.cos(a), y + r * 1.10 * math.sin(a), z, 0.0)
        corner_turret(H, q, r * 0.27, h - hd * 1.6, h + hd * 0.9, bid, st, 8)
    if lamp:
        H.lamp(x, y - r * flare - 0.5, z + h - hd * 0.2, 'belfry', E.GOLD)
    B.cur['kind'], B.cur['col'] = k0, c0
    return h + 0.4 + cone + 1.7


def keep(H, at, w, l, h, rh, st, bays, rows_=2, sink=8.0, dorm=True, crest=True, bid=None):
    """a great hall of dressed stone (at: the middle of its front's foot): two rows of tall round-headed windows between buttresses, a cornice
    with a balustrade, a steep roof on four slopes with dormers and a crest of gilded iron. Returns its height"""
    B, rd = H.B, H.rnd
    bid = rd.random() if bid is None else bid
    B.cur.update(kind=st['kind'], col=st['col'], open=None)
    fr = at.sub(-w / 2.0, 0.0, 0.0)
    b = w / bays
    ops = []
    zz = 0.9
    hs = [h * 0.46, h * 0.40] if rows_ == 2 else [h * 0.80]
    for k, hk in enumerate(hs):
        for i in range(bays):
            lt, lc = H.glow(1.35)
            ww = min(b * 0.50, 1.9)
            ops.append(op((i + 0.5) * b - ww / 2, (i + 0.5) * b + ww / 2, zz, zz + hk - 1.0, ww / 2, lt, lc, (2, 4), 0.20, joinery=st['joinery']))
        zz += hk + 0.35
    facade(B, fr, w, -sink, h, ops, bid, st['kind'], st['col'], 0.40, st['trim'], 2)
    for sg in (1, -1):
        s_ = at.sub(w / 2.0, 0.0, 0.0, math.pi / 2.0) if sg > 0 else at.sub(-w / 2.0, l, 0.0, -math.pi / 2.0)
        if s_.faces_eye(-0.02):
            n = max(1, int(l / b))
            o2 = []
            zz = 0.9
            for k, hk in enumerate(hs):
                for i in range(n):
                    lt, lc = H.glow(1.2)
                    ww = min(b * 0.50, 1.9)
                    c = (i + 0.5) * l / n
                    o2.append(op(c - ww / 2, c + ww / 2, zz, zz + hk - 1.0, ww / 2, lt, lc, (2, 4), 0.20, joinery=st['joinery']))
                zz += hk + 0.35
            facade(B, s_, l, -sink, h, o2, bid, st['kind'], st['col'], 0.40, st['trim'], 1)
    b_ = at.sub(w / 2.0, l, 0.0, math.pi)
    boxes(B, b_, [(0.0, w, 0.0, 0.05, -1.0, h)], bid, st['kind'], st['col'])
    it = [(-0.2, w + 0.2, -0.24, 0.05, h - 0.55, h - 0.30), (-0.42, w + 0.42, -0.5, 0.3, h - 0.30, h + 0.05), (-0.05, w + 0.05, -0.16, 0.05, hs[0] + 0.95, hs[0] + 1.18)]
    it += [(i * b - 0.26, i * b + 0.26, -0.55, 0.05, -sink, h * 0.80) for i in range(bays + 1)] + [(i * b - 0.20, i * b + 0.20, -0.34, 0.05, h * 0.80, h - 0.5) for i in range(bays + 1)]
    boxes(B, fr, it, bid, LR.STONE, st['trim'])
    E.balustrade(B, [fr.p(-0.35, 0.0, h + 0.05), fr.p(-0.35, -0.38, h + 0.05), fr.p(w + 0.35, -0.38, h + 0.05), fr.p(w + 0.35, 0.0, h + 0.05)], 0.95, 0.5, b, bid, LR.STONE, st['trim'])
    # the roof
    o = 0.1
    hw, r1 = w / 2.0 + o, max(w / 2.0 - l * 0.42, 0.6)
    d0, d1 = 0.35, l + 0.2
    ze, zr = h + 0.10, h + rh
    dm = (d0 + d1) / 2.0
    c_ = [at.p(-hw, d0, ze), at.p(hw, d0, ze), at.p(hw, d1, ze), at.p(-hw, d1, ze)]
    t_ = [at.p(-r1, dm - 0.35, zr), at.p(r1, dm - 0.35, zr), at.p(r1, dm + 0.35, zr), at.p(-r1, dm + 0.35, zr)]
    for i in range(4):
        j = (i + 1) % 4
        slope(B, [c_[i], c_[j], t_[j], t_[i]], 0.18, bid, st['slate'], st['trim'])
    E.bars(B, [(c_[i], t_[i]) for i in range(4)], 0.22, bid, LR.TILES, tuple(c * 0.85 for c in st['slate']))
    boxes(B, at, [(-r1 - 0.1, r1 + 0.1, dm - 0.5, dm + 0.5, zr - 0.05, zr + 0.15)], bid, LR.TILES, tuple(c * 0.8 for c in st['slate']))
    if crest:
        n = max(4, int(2 * r1 / 0.8))
        E.bars(B, [(at.p(-r1 + 2 * r1 * i / n, dm, zr + 0.1), at.p(-r1 + 2 * r1 * i / n, dm, zr + (1.0 if i % 2 else 1.5))) for i in range(n + 1)] + [(at.p(-r1, dm, zr + 0.65), at.p(r1, dm, zr + 0.65))],
               0.09, bid, LR.GILT, (0.92, 0.72, 0.36))
    if dorm:
        run = dm - 0.35 - d0
        k = rh / max(run, 0.5)
        n = max(1, bays - 2)
        for i in range(n):
            a = (i - (n - 1) / 2.0) * b
            d = d0 + 0.55
            dormer(H, at, a, d, ze + 0.55 * k - 0.2, 1.7, 1.9, 1.5, min(run, 2.4), bid, st['col'], st['kind'], st['slate'], st['trim'], st['joinery'])
    return h + rh + 1.5


def laid_plinth(H, at, w, h, bays, col, hz=0.78):
    """the face of a platform (E.plinth, the same measures) laid in single stones: over its blind arches, and in them up to where they spring"""
    B, r = H.B, H.rnd
    b = w / bays
    zs = -h + (h - 0.5) * 0.45
    za = zs + min(b * 0.75, -0.6 - zs) + 0.42
    f = at.sub(-w / 2.0, 0.0, 0.0)
    courses(B, f, 0.0, w, za, -0.42, hz * 0.92, r, 0.2, col, d=-0.48)
    for i in range(bays):
        courses(B, f, i * b + 0.30, (i + 1) * b - 0.30, -h, zs + 0.3, hz, r, 0.2, tuple(c * 0.96 for c in col), d=-0.03)


def palace(H, at, st, k=1.0):
    """a palace of spires on its terrace (at: the middle of the terrace's front, its floor at z 0), 52 k metres wide: a great hall, two wings,
    ten round towers of different heights, the tallest behind the hall. Returns the height of its highest point"""
    B = H.B
    E.plinth(H, at, 52.0 * k, 30.0 * k, 15.0 * k, 11, stone=tuple(c * 0.78 for c in st['trim']))
    laid_plinth(H, at, 52.0 * k, 15.0 * k, 11, tuple(c * 0.92 for c in st['trim']))
    q = lambda a, d, z=0.0: at.sub(a * k, d * k, z)
    keep(H, q(0.0, 9.0), 17.0 * k, 11.0 * k, 11.0 * k, 9.0 * k, st, 5)
    for s_ in (-1, 1):
        keep(H, q(s_ * 17.4, 11.0), 12.6 * k, 9.0 * k, 8.0 * k, 6.4 * k, st, 4, 1 if s_ < 0 else 2)
        round_tower(H, q(s_ * 9.4, 8.2), 2.5 * k, (13.5 + 1.2 * s_) * k, 8.6 * k, st)
        round_tower(H, q(s_ * 24.4, 9.8), 2.1 * k, (10.5 - 1.6 * s_) * k, 7.4 * k, st, 12)
    top_ = round_tower(H, q(1.2, 23.5), 3.9 * k, 22.0 * k, 13.0 * k, st, 16, little=5, lamp=True)
    round_tower(H, q(-10.4, 21.0), 2.3 * k, 19.5 * k, 10.0 * k, st)
    round_tower(H, q(11.8, 22.0), 2.0 * k, 16.5 * k, 9.4 * k, st)
    round_tower(H, q(-19.5, 23.0), 1.7 * k, 13.5 * k, 7.6 * k, st, 12)
    round_tower(H, q(19.0, 24.0), 1.6 * k, 18.0 * k, 8.4 * k, st, 12)
    for i in range(9):
        p = q(-23.0 + 46.0 * i / 8.0, 1.2).p(0, 0, 2.2)
        H.lamp(p[0], p[1], p[2], 'terrace', E.CANDLE if i % 2 else E.GOLD)
    return top_


def star_house(H, at, st, k=1.0):
    """a house for watching the stars (at: the middle of its terrace's front, its floor at z 0), 50 k metres wide: a round hall under a great dome,
    open galleries of tall arches to each side, a smaller domed pavilion at each end. Returns its height"""
    B = H.B
    E.plinth(H, at, 50.0 * k, 24.0 * k, 11.0 * k, 11, stone=tuple(c * 0.78 for c in st['trim']))
    laid_plinth(H, at, 50.0 * k, 11.0 * k, 11, tuple(c * 0.92 for c in st['trim']))
    col = st['col']
    h_ = dome_hall(H, at.sub(0.0, 11.5 * k, 0.0), 8.2 * k, 11.5 * k, 16, stone=col)
    for s_ in (-1, 1):
        dome_hall(H, at.sub(s_ * 20.6 * k, 7.0 * k, 0.0), 3.9 * k, 7.6 * k, 10, stone=col)
        ln, n, h = 7.6 * k, 3, 7.4 * k
        f = at.sub((s_ * 12.7 - 3.8) * k, 7.4 * k, 0.0)
        b = ln / n
        facade(B, f, ln, -1.0, h, [op(i * b + 0.42, (i + 1) * b - 0.42, 0.0, h - 1.2, (b - 0.84) / 2, open_=True, frame=0.22, sill=False) for i in range(n)], 0.4, LR.STONE, col, 0.6, st['trim'], 1)
        so = []
        for i in range(n):
            lt, lc = H.glow(1.6)
            so.append(op(i * b + 0.62, (i + 1) * b - 0.62, 0.9, h - 2.0, (b - 1.24) / 2, lt * 1.15, lc, (2, 4), 0.14, joinery=st['joinery']))
        facade(B, f.sub(0.0, 4.4 * k, 0.0), ln, -1.0, h, so, 0.4, LR.STONE, tuple(c * 0.95 for c in col), 0.2, st['trim'], 1)
        boxes(B, f, [(-0.2, ln + 0.2, -0.3, 5.4 * k, h, h + 0.45)], 0.4, LR.STONE, st['trim'])
        E.balustrade(B, [f.p(0.0, 0.0, h + 0.45), f.p(ln, 0.0, h + 0.45)], 1.0, 0.5, 5.0, 0.4, LR.STONE, st['trim'])
        p = f.p(ln / 2.0, 2.2 * k, h * 0.7)
        H.lamp(p[0], p[1], p[2], 'arcade', E.GOLD)
    for i in range(8):
        p = at.p((-21.0 + 42.0 * i / 7.0) * k, 1.1, 2.1)
        H.lamp(p[0], p[1], p[2], 'terrace', E.CANDLE)
    return h_


def bell_tower(H, at, w, h, sp, st, sink=8.0):
    """a square bell tower (at: the middle of its front's foot): blind below, long narrow windows, an open belfry with a lamp in it, a spire of
    slates between four small pinnacles. Returns its height"""
    B, rd = H.B, H.rnd
    bid = rd.random()
    B.cur.update(kind=st['kind'], col=st['col'], open=None)
    zb = h - w * 1.35
    for k in range(4):
        s_ = (at.sub(-w / 2.0, 0.0, 0.0), at.sub(w / 2.0, 0.0, 0.0, math.pi / 2), at.sub(w / 2.0, w, 0.0, math.pi), at.sub(-w / 2.0, w, 0.0, -math.pi / 2))[k]
        if not s_.faces_eye(-0.05):
            boxes(B, s_, [(0.0, w, 0.0, 0.05, -1.0, zb)], bid, st['kind'], st['col'])
        ops = []
        n = max(1, int((zb - 5.0) / 5.0))
        for i in range(n):
            lt, lc = H.glow(0.9)
            z0 = 4.0 + (i + 0.15) * (zb - 5.0) / n
            ops.append(op(w / 2 - 0.5, w / 2 + 0.5, z0, z0 + 2.6, 0.5, lt, lc, (2, 3), 0.18, joinery=st['joinery']))
        b = w * 0.30
        ops += [op(w / 2 + c - b / 2, w / 2 + c + b / 2, zb + 0.9, h - 1.0, b / 2, open_=True, frame=0.18, sill=False) for c in (-w * 0.21, w * 0.21)]
        facade(B, s_, w, -sink, h, ops, bid, st['kind'], st['col'], 0.55, st['trim'], 1)
        boxes(B, s_, [(-0.15, w + 0.15, -0.15, 0.05, zb - 0.1, zb + 0.25), (-0.35, w + 0.35, -0.35, 0.05, h - 0.25, h + 0.12), (-0.14, 0.55, -0.14, 0.1, -sink, h), (w - 0.55, w + 0.14, -0.14, 0.1, -sink, h)], bid, LR.STONE, st['trim'])
        p = s_.p(0.0, 0.0, h)
        B.cur['kind'], B.cur['col'] = LR.STONE, st['trim']
        K.lathe(B, p[0], p[1], [(0.42, p[2]), (0.42, p[2] + 1.0), (0.55, p[2] + 1.1), (0.05, p[2] + 3.0)], seg=6, bid=bid, cap=False)
    c = at.p(0.0, w / 2.0, 0.0)
    B.cur['kind'], B.cur['col'] = LR.TILES, st['slate']
    K.lathe(B, c[0], c[1], [(w * 0.70, at.z + h + 0.1), (w * 0.44, at.z + h + sp * 0.20), (w * 0.22, at.z + h + sp * 0.58), (0.05, at.z + h + sp)], seg=8, bid=bid, cap=False, phase=0.5)
    B.cur['kind'], B.cur['col'] = LR.GILT, (0.92, 0.72, 0.36)
    K.lathe(B, c[0], c[1], [(0.06, at.z + h + sp - 0.1), (0.24, at.z + h + sp + 0.3), (0.0, at.z + h + sp + 1.8)], seg=6, bid=bid, cap=False)
    H.lamp(c[0], c[1], at.z + zb + (h - zb) * 0.45, 'belfry', E.GOLD)
    return h + sp + 1.8
