"""babylon_kit.py: the parts of Babylon's buildings (26 December 2026), for land_ishtar.py: walls of glazed brick with rows of animals and rosettes, stepped
merlons, walls of baked brick with their buttresses, gate towers, terraces of gardens on arches, the stepped tower, houses of mud brick with flat roofs.
Every shape is made here from measures; no model of a building is copied, and no relief. It stands on classic_kit.py's surfaces, with one more: glazed
brick, which takes the place of the roof tiles (no roof here has tiles).

Everything goes into land_real.Builder meshes, in metres, with elven_kit's At: a to the right along a front, d behind it, z up from its floor."""
import math, os, random
import numpy as np
import bpy
import land_lib as L
import land_kit as K
import land_real as LR
import elven_kit as E
import town_kit as T
import classic_kit as CK
import babylon_beasts as BB
from elven_kit import At

S = LR.srgb
GLZ, BRICK, PAVE, BRONZE, MARBLE = LR.TILES, CK.BRICK, CK.PAVE, CK.BRONZE, CK.MARBLE
LAPIS = S(0.080, 0.280, 0.480)                # the gate's blue
DEEPB = S(0.055, 0.185, 0.340)                # its foot, darker
AQUA = S(0.200, 0.520, 0.600)
IVORY, GOLDEN, TURQ, BLACK = S(0.90, 0.84, 0.70), S(0.84, 0.62, 0.26), S(0.24, 0.56, 0.58), S(0.13, 0.13, 0.15)
BAKED = S(0.745, 0.605, 0.420)                # baked brick in the sun
MUDP = S(0.780, 0.650, 0.480)                 # mud plaster
LIME = S(0.880, 0.830, 0.730)                 # lime wash


def glaze_mat(name='glazed', brick=(0.50, 0.165)):
    """glazed brick: each brick its own tone, some nearer to turquoise, worn at the edges, the joints dark, a sheen that gives back the sky"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    col, bid = LR.attr(N, 'col', 'Color'), LR.attr(N, 'bid')
    geo = N.n('ShaderNodeNewGeometry')
    P = geo.outputs['Position']
    uv = N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector']
    noise = lambda v, sc, dt=4.0, ro=0.55: N.n('ShaderNodeTexNoise', v, None, sc, dt, ro).outputs['Factor']
    bt = N.n('ShaderNodeTexBrick')
    N.link(uv, bt.inputs['Vector'])
    bt.offset = 0.5
    for k, v in (('Scale', 1.0), ('Mortar Size', 0.010), ('Mortar Smooth', 0.4), ('Bias', 0.0), ('Brick Width', brick[0]), ('Row Height', brick[1])):
        bt.inputs[k].default_value = v
    bt.inputs['Color1'].default_value, bt.inputs['Color2'].default_value, bt.inputs['Mortar'].default_value = (0.50,) * 3 + (1.0,), (1.42,) * 3 + (1.0,), (0.36, 0.36, 0.38, 1.0)
    alb = LR.cmul(N, col, bt.outputs['Color'])
    big = noise(P, 1.0 / 5.0, 5.0, 0.6)
    alb = LR.cscale(N, alb, N.math('ADD', 0.60, N.math('MULTIPLY', big, 0.80)))
    # some courses nearer to turquoise, as kilns give them; worn places where the clay shows
    tq = LR.smoothstep(N, noise(N.vmath('MULTIPLY', P, (0.9, 0.9, 3.2)), 0.55, 4.0, 0.6), 0.52, 0.72)
    alb = LR.cmix(N, N.math('MULTIPLY', tq, 0.40), alb, LR.cmul(N, alb, (1.45, 1.30, 1.02)))
    worn = LR.smoothstep(N, noise(N.vmath('ADD', P, (13.0, 5.0, 2.0)), 1.7, 6.0, 0.68), 0.66, 0.78)
    alb = LR.cmix(N, N.math('MULTIPLY', worn, 0.55), alb, (0.36, 0.25, 0.155))
    run = LR.smoothstep(N, noise(N.vmath('MULTIPLY', P, (1.0 / 0.6, 1.0 / 0.6, 1.0 / 8.0)), 1.0, 4.0, 0.6), 0.54, 0.76)
    alb = LR.cscale(N, alb, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', run, 0.20)))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(alb, b.inputs['Base Color'])
    N.link(N.math('ADD', 0.24, N.math('ADD', N.math('MULTIPLY', worn, 0.5), N.math('MULTIPLY', noise(P, 3.0, 3.0), 0.16))), b.inputs['Roughness'])
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value, bn.inputs['Distance'].default_value = 0.20, 0.02
    N.link(N.math('ADD', noise(P, 5.0, 3.0), N.math('MULTIPLY', bt.outputs['Fac'], -1.4)), bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def baked_mat(name='baked', brick=(0.44, 0.125), mats=2.35):
    """baked brick in the sun: each brick its own tone, thin dark lines where mats of reed and bitumen lie between the courses, whole stretches paler or darker,
    streaks under the wall's top, damp and dirt at its foot, bricks lost here and there"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    col, bid, top = LR.attr(N, 'col', 'Color'), LR.attr(N, 'bid'), LR.attr(N, 'top')
    P = N.n('ShaderNodeNewGeometry').outputs['Position']
    fac = N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector']
    V = N.n('ShaderNodeSeparateXYZ', fac).outputs['Y']
    Z = N.n('ShaderNodeSeparateXYZ', P).outputs['Z']
    noise = lambda v, sc, dt=4.0, ro=0.55: N.n('ShaderNodeTexNoise', v, None, sc, dt, ro).outputs['Factor']
    bt = N.n('ShaderNodeTexBrick')
    N.link(fac, bt.inputs['Vector'])
    bt.offset = 0.5
    for k, v in (('Scale', 1.0), ('Mortar Size', 0.012), ('Mortar Smooth', 0.4), ('Bias', 0.0), ('Brick Width', brick[0]), ('Row Height', brick[1])):
        bt.inputs[k].default_value = v
    bt.inputs['Color1'].default_value, bt.inputs['Color2'].default_value, bt.inputs['Mortar'].default_value = (0.70, 0.69, 0.68, 1.0), (1.24, 1.23, 1.20, 1.0), (0.60, 0.57, 0.52, 1.0)
    alb = LR.cmul(N, col, bt.outputs['Color'])
    d1, r1, h1 = LR.scans(N, ('seaworn_sandstone_brick',), N.n('ShaderNodeSeparateXYZ', fac).outputs['X'], V, 0.0, scale=1.7)
    alb = LR.cmul(N, alb, LR.cmix(N, 0.55, (1.0, 1.0, 1.0), d1))
    big = noise(P, 1.0 / 11.0, 5.0, 0.62)
    alb = LR.cscale(N, alb, N.math('ADD', 0.62, N.math('MULTIPLY', big, 0.78)))
    # newer repairs, redder or paler
    rep = LR.smoothstep(N, noise(N.vmath('ADD', P, (21.0, 3.0, 8.0)), 1.0 / 4.5, 4.0, 0.6), 0.56, 0.62)
    alb = LR.cmix(N, N.math('MULTIPLY', rep, 0.42), alb, LR.cmul(N, alb, (1.20, 0.99, 0.83)))
    # the mats between the courses
    ln = N.math('ABSOLUTE', N.math('SUBTRACT', N.math('FRACT', N.math('DIVIDE', N.math('ADD', Z, N.math('MULTIPLY', noise(P, 0.35, 2.0), 0.10)), mats)), 0.5))
    mat_ = N.math('MULTIPLY', LR.smoothstep(N, ln, 0.030, 0.012), LR.smoothstep(N, noise(N.vmath('MULTIPLY', P, (0.5, 0.5, 2.0)), 0.6, 3.0), 0.36, 0.52))
    alb = LR.cscale(N, alb, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', mat_, 0.46)))
    run = LR.smoothstep(N, noise(N.vmath('MULTIPLY', P, (1.0 / 0.7, 1.0 / 0.7, 1.0 / 9.0)), 1.0, 4.0, 0.6), 0.50, 0.74)
    alb = LR.cscale(N, alb, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', run, 0.30)))
    foot = N.math('MULTIPLY', N.math('EXPONENT', N.math('DIVIDE', N.math('MAXIMUM', V, 0.0), -1.3)), N.math('GREATER_THAN', top, 0.1))
    alb = LR.cscale(N, alb, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', foot, 0.42)))
    lost = LR.smoothstep(N, noise(N.vmath('ADD', P, (5.0, 11.0, 2.0)), 1.1, 6.0, 0.7), 0.68, 0.76)
    alb = LR.cscale(N, alb, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', lost, 0.38)))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(alb, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.92
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value, bn.inputs['Distance'].default_value = 0.45, 0.035
    N.link(N.math('ADD', N.math('ADD', h1, N.math('MULTIPLY', bt.outputs['Fac'], -0.9)), N.math('MULTIPLY', lost, -1.2)), bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def materials(M):
    """classic_kit's surfaces, with glazed brick for the tiles and the baked brick of Babylon"""
    M[GLZ] = glaze_mat()
    M[BRICK] = baked_mat()
    return M


# ---------------------------------------------------------------------------------------------------------------------
# the animals and the flowers, made once and set down many times
_BEAST = {}


def beast(kind, fine=0.028, thick=1.0):
    """a relief made ready for classic_kit.stamp: its foot at z = 0, its middle at a = 0, looking to the right; mirrored: 'lion-' and so on"""
    key = (kind, fine, thick)
    if key in _BEAST:
        return _BEAST[key]
    flip = kind.endswith('-')
    x, y, H, C_, ins = BB.beast(kind.rstrip('-'), fine)
    C_ = np.clip(np.where(C_ <= 0.04045, C_ / 12.92, ((C_ + 0.055) / 1.055) ** 2.4), 0, 1)
    x = x - (x[0] + x[-1]) / 2.0
    if flip:
        x = -x
    ny, nx = H.shape
    idx = np.full(H.shape, -1)
    use = np.zeros(H.shape, bool)
    cell = ins[:-1, :-1] | ins[1:, :-1] | ins[:-1, 1:] | ins[1:, 1:]
    use[:-1, :-1] |= cell
    use[1:, :-1] |= cell
    use[:-1, 1:] |= cell
    use[1:, 1:] |= cell
    idx[use] = np.arange(use.sum())
    X, Y = np.meshgrid(x, y)
    V = np.stack([X[use], -H[use] * thick, Y[use]], -1)
    R = CK.rec(GLZ)
    F, U, Cc = [], [], []
    for j, i in zip(*np.nonzero(cell)):
        q = (idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], idx[j + 1, i])
        p = ((x[i], y[j]), (x[i + 1], y[j]), (x[i + 1], y[j + 1]), (x[i], y[j + 1]))
        if flip:
            q, p = q[::-1], p[::-1]
        F.append(list(map(int, q)))
        U.append([(a + 40.0, b) for a, b in p])
        cs = [C_[a, b] for a, b in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)) if ins[a, b]]
        Cc.append(tuple(np.mean(cs, 0)) if cs else tuple(LAPIS))
    R.add(V, F, U, 0.0, kind=GLZ, col=Cc, top=0.0)
    _BEAST[key] = R
    return R


_ROSE = [None]


def rosette():
    """a daisy of glazed clay, one metre across: white petals round a yellow eye, raised a little from the wall"""
    if _ROSE[0] is None:
        R = CK.rec(GLZ)
        n = 10
        V, F, C_ = [], [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            o = len(V)
            for (r, da, h) in ((0.13, 0.0, 0.05), (0.30, -0.24, 0.045), (0.44, -0.17, 0.02), (0.49, 0.0, 0.0), (0.44, 0.17, 0.02), (0.30, 0.24, 0.045), (0.30, 0.0, 0.075)):
                V.append((r * math.sin(a + da), -h, r * math.cos(a + da)))
            for j in range(6):
                F.append([o + 6, o + (j + 1) % 6, o + j])
                C_.append(IVORY)
        o = len(V)
        V += [(0.0, -0.10, 0.0)] + [(0.14 * math.sin(2 * math.pi * i / 10), -0.05, 0.14 * math.cos(2 * math.pi * i / 10)) for i in range(10)]
        F += [[o, o + 1 + (i + 1) % 10, o + 1 + i] for i in range(10)]
        C_ += [GOLDEN] * 10
        R.add(V, F, [[(50.2, 50.08)] * 3 for _ in F], 0.0, kind=GLZ, col=C_, top=0.0)
        _ROSE[0] = R
    return _ROSE[0]


def rose_band(B, f, a0, a1, z, r=0.62, bid=0.0, step=None):
    """a row of rosettes between two lines of yellow and white"""
    n = max(1, int(round((a1 - a0) / (step or r * 1.42))))
    for i in range(n):
        CK.stamp(B, rosette(), f.sub(a0 + (a1 - a0) * (i + 0.5) / n, -0.02, z), r, bid)
    for sg in (-1, 1):
        zz = z + sg * r * 0.66
        T.boxes(B, f, [(a0, a1, -0.035, 0.02, zz - 0.05, zz + 0.05)], bid, GLZ, GOLDEN)
        zz += sg * 0.12
        T.boxes(B, f, [(a0, a1, -0.035, 0.02, zz - 0.045, zz + 0.045)], bid, GLZ, IVORY)


def merlons(B, f, ln, z, w=1.5, h=1.55, t=0.55, bid=0.0, kind=GLZ, col=LAPIS, edge=None, gap=0.42, d0=0.0, ends=True):
    """a row of stepped merlons along a wall's top: each of three steps, its steps drawn in white where edge is given"""
    n = max(1, int(round((ln + gap) / (w + gap))))
    b = (ln + gap) / n
    w_ = b - gap
    it, ed = [], []
    for i in range(n):
        m = (i + 0.5) * b - gap / 2.0
        for (k0, k1, hw) in ((0.0, 0.40, 0.50), (0.40, 0.70, 0.33), (0.70, 1.0, 0.165)):
            it.append((m - w_ * hw, m + w_ * hw, d0, d0 + t, z + h * k0, z + h * k1))
            if edge is not None:
                e = 0.075
                ed += [(m - w_ * hw - 0.01, m + w_ * hw + 0.01, d0 - 0.025, d0 + t * 0.6, z + h * k1 - e, z + h * k1 + 0.012),
                       (m - w_ * hw - 0.012, m - w_ * hw + e, d0 - 0.025, d0 + 0.05, z + h * k0, z + h * k1), (m + w_ * hw - e, m + w_ * hw + 0.012, d0 - 0.025, d0 + 0.05, z + h * k0, z + h * k1)]
    T.boxes(B, f, it, bid, kind, col)
    if ed:
        T.boxes(B, f, ed, bid, kind, edge)


# ---------------------------------------------------------------------------------------------------------------------
# glazed walls
def panel(H, f, ln, z0, z1, rows=(), look=1, bid=0.0, size=1.25, foot=1.3, sink=0.0, ops=(), frame=True, clear=None, seed=0, step=None, fine=0.028):
    """a wall of glazed brick (its face at d = 0 of f, from a = 0 to ln): a dark foot, a frame of yellow and white with rosettes above and below, rows of
    animals between (rows: their kinds from the lowest up; look: 1 to the right, -1 to the left). ops: openings, as for town_kit.facade. clear: (a0, a1, z)
    leaves out the animals below z between a0 and a1 (an arch)"""
    B = H.B
    if ops:
        T.facade(B, f, ln, z0 - sink, z1, list(ops), bid, GLZ, LAPIS, 0.8, GOLDEN, 1)
    else:
        B.add([f.p(0, 0, z0 - sink), f.p(ln, 0, z0 - sink), f.p(ln, 0, z1), f.p(0, 0, z1)], [[0, 1, 2, 3]], [[(0, z0 - sink), (ln, z0 - sink), (ln, z1), (0, z1)]], bid, kind=GLZ, col=LAPIS, top=0.0)
    cut = [(o['u0'] - 0.75, o['u1'] + 0.75) for o in ops if o['v0'] <= z0 + 0.2]

    def spans(a0, a1, z):
        """the stretches of a band that no opening cuts"""
        out, a = [], a0
        for (u0, u1), o in zip(cut, [o for o in ops if o['v0'] <= z0 + 0.2]):
            if z < o['v1'] + 0.6:
                if u0 - a > 0.8:
                    out.append((a, u0))
                a = max(a, u1)
        if a1 - a > 0.8:
            out.append((a, a1))
        return out
    for a0, a1 in spans(0.0, ln, z0 + 0.1):
        T.boxes(B, f, [(a0, a1, -0.10, 0.02, z0 - sink, z0 + foot)], bid, GLZ, DEEPB)
        T.boxes(B, f, [(a0, a1, -0.14, 0.02, z0 + foot, z0 + foot + 0.10)], bid, GLZ, IVORY)
    zb, zt = z0 + foot + 0.75, z1 - 0.72
    r = 0.62
    if frame:
        for a0, a1 in spans(0.16, ln - 0.16, zb):
            rose_band(B, f, a0, a1, zb, r, bid)
        rose_band(B, f, 0.16, ln - 0.16, zt, r, bid)
        T.boxes(B, f, [(a, a + 0.10, -0.03, 0.02, z0 + foot + 0.1, z1) for a in (0.04, ln - 0.14)], bid, GLZ, GOLDEN)
        T.boxes(B, f, [(a, a + 0.08, -0.03, 0.02, z0 + foot + 0.1, z1) for a in (0.20, ln - 0.28)], bid, GLZ, IVORY)
    lo, hi = zb + 0.72, zt - 0.72
    n = len(rows)
    if not n:
        return
    rh = (hi - lo) / n
    rs = random.Random(int(seed) + 5)
    for i, kd in enumerate(rows):
        L_, h_ = dict(lion=(2.55, 1.42), bull=(2.10, 1.76), dragon=(2.15, 1.98))[kd]
        k = min(size, rh * 0.90 / h_)
        st = step or L_ * k * 1.22
        a0, a1 = 0.45, ln - 0.45
        m = max(1, int((a1 - a0) / st))
        b = (a1 - a0) / m
        zz = lo + rh * i + (rh - h_ * k) * 0.42
        for j in range(m):
            a = a0 + (j + 0.5) * b
            if clear and clear[0] < a < clear[1] and zz < clear[2]:
                continue
            tone = rs.uniform(0.90, 1.08)
            CK.stamp(B, beast(kd + ('' if look > 0 else '-'), fine), f.sub(a, -0.01, zz), k, bid, (tone,) * 3)
        if i:
            T.boxes(B, f, [(0.4, ln - 0.4, -0.02, 0.02, lo + rh * i - 0.03, lo + rh * i + 0.03)], bid, GLZ, AQUA)


def crown(B, f, ln, z, bid=0.0, kind=GLZ, col=LAPIS, edge=IVORY, out=0.22, h=1.55, w=1.5, band=GOLDEN, side=False):
    """what a wall ends in: a band that steps out, then the merlons (side: a tower's side, between the crowns of its front and its back)"""
    if side:
        out -= 0.02
        T.boxes(B, f, [(0.35, ln - 0.35, -out, 0.6, z, z + 0.335), (0.35, ln - 0.35, -out - 0.03, 0.6, z + 0.335, z + 0.455)], bid, kind, col)
        T.boxes(B, f, [(0.35, ln - 0.35, -out - 0.035, 0.1, z + 0.337, z + 0.452)], bid, kind, band)
        merlons(B, f.sub(0.62, -out), ln - 1.24, z + 0.455, w, h, 0.55, bid, kind, col, edge)
        return
    T.boxes(B, f, [(-out, ln + out, -out, 0.6, z, z + 0.34)], bid, kind, col)
    T.boxes(B, f, [(-out - 0.03, ln + out + 0.03, -out - 0.03, 0.6, z + 0.34, z + 0.46)], bid, kind, band)
    merlons(B, f.sub(-out, -out), ln + 2 * out, z + 0.46, w, h, 0.55, bid, kind, col, edge)


def gate_tower(H, at, w, d, h, rows=('bull', 'dragon', 'bull', 'dragon'), look=1, bid=0.31, size=1.25, sink=4.0, fine=0.028, lit=0.7, foot=1.3, side_rows=None):
    """a square tower of glazed brick (at: the middle of its front's foot), h high to its walk; its sides glazed as well where the eye sees them"""
    B = H.B
    panel(H, at.sub(-w / 2, 0.0), w, 0.0, h, rows, look, bid, size, foot, sink, seed=at.x * 7 + 3, fine=fine)
    crown(B, at.sub(-w / 2, 0.0), w, h, bid)
    for sg in (-1, 1):
        g = at.sub(sg * w / 2, 0.0 if sg > 0 else d, 0.0, sg * math.pi / 2)
        if g.faces_eye(0.0):
            panel(H, g, d, 0.0, h, side_rows or rows, sg, bid, size, foot, sink, seed=at.x * 5 + sg, fine=fine)
        else:
            B.add([g.p(0, 0, -sink), g.p(d, 0, -sink), g.p(d, 0, h), g.p(0, 0, h)], [[0, 1, 2, 3]], None, bid, kind=GLZ, col=LAPIS, top=0.0)
        crown(B, g, d, h, bid, side=True)
    g = at.sub(w / 2, d, 0.0, math.pi)
    B.add([g.p(0, 0, -sink), g.p(w, 0, -sink), g.p(w, 0, h), g.p(0, 0, h)], [[0, 1, 2, 3]], None, bid, kind=GLZ, col=LAPIS, top=0.0)
    crown(B, g, w, h, bid)
    E.slab(B, at, -w / 2, w / 2, 0.0, d, h - 0.2, h + 0.1, bid, PAVE, BAKED)


# ---------------------------------------------------------------------------------------------------------------------
# baked brick
def buttressed(H, f, ln, h, bid=0.0, col=BAKED, sink=4.0, bay=5.6, proud=0.55, top=1.1, slit=True, kind=BRICK, glazed=True, mer=True, mcol=None, medge=None, lit=0.0, zlit=None):
    """a wall of brick, its face in broad buttresses and niches with thin grooves, a band of blue glaze under its merlons"""
    B, r = H.B, H.rnd
    n = max(1, int(round(ln / bay)))
    b = ln / n
    zt = h - top
    ops = []
    if lit > 0:
        for i in range(n):
            if r.random() < 0.8:
                q, lc = H.glow(lit)
                m = (i + 0.5) * b
                z_ = (zlit or h * 0.62)
                ops.append(T.op(m - 0.42, m + 0.42, z_, z_ + 1.5, 0.0, q, lc, (1, 1), 0.0, False))
    T.facade(B, f, ln, -sink, h, ops, bid, kind, col, 0.5, col, 0)
    it, dk = [], []
    for i in range(n + 1):
        a = i * b
        it.append((max(a - b * 0.24, 0.0), min(a + b * 0.24, ln), -proud, 0.0, -sink, zt))
        if slit and 0 < i < n:                                    # two grooves on each buttress's face
            for s_ in (-0.09, 0.09):
                dk.append((a + b * s_ - 0.07, a + b * s_ + 0.07, -proud - 0.004, -proud + 0.01, 1.2, zt - 0.8))
    T.boxes(B, f, it, bid, kind, tuple(c * 1.03 for c in col))
    if dk:
        T.boxes(B, f, dk, bid, kind, tuple(c * 0.52 for c in col))
    if slit:                                                      # a doubled frame round each niche
        fr = []
        for i in range(n):
            a0, a1 = (i + 0.24) * b, (i + 0.76) * b
            fr += [(a0, a0 + 0.22, -proud * 0.45, 0.0, -sink, zt - 0.5), (a1 - 0.22, a1, -proud * 0.45, 0.0, -sink, zt - 0.5), (a0, a1, -proud * 0.45, 0.0, zt - 0.5, zt)]
        T.boxes(B, f, fr, bid, kind, col)
    T.boxes(B, f, [(-0.05, ln + 0.05, -proud - 0.08, 0.5, zt, zt + 0.24)], bid, kind, tuple(c * 1.06 for c in col))
    if glazed:
        T.boxes(B, f, [(0.0, ln, -proud - 0.02, 0.4, zt + 0.24, h)], bid, GLZ, LAPIS)
        T.boxes(B, f, [(0.0, ln, -proud - 0.05, 0.4, h - 0.10, h)], bid, GLZ, IVORY)
    if mer:
        merlons(B, f, ln, h, 1.55, 1.5, 0.6, bid, kind, mcol or tuple(c * 1.04 for c in col), medge, d0=-proud - 0.02)


def brick_tower(H, at, w, d, h, bid=0.0, col=BAKED, sink=5.0, glazed=True, bay=None, kind=BRICK, lit=0.0, mcol=None, medge=None):
    """a tower of a city wall (at: the middle of its front's foot)"""
    B = H.B
    buttressed(H, at.sub(-w / 2, 0.0), w, h, bid, col, sink, bay or w / 2.0, 0.35, glazed=glazed, kind=kind, lit=lit, mcol=mcol, medge=medge)
    for sg in (-1, 1):
        g = at.sub(sg * w / 2, 0.0 if sg > 0 else d, 0.0, sg * math.pi / 2)
        if g.faces_eye(0.0):
            buttressed(H, g, d, h, bid, col, sink, bay or d / 2.0, 0.35, glazed=glazed, kind=kind, mcol=mcol, medge=medge)
        else:
            B.add([g.p(0, 0, -sink), g.p(d, 0, -sink), g.p(d, 0, h), g.p(0, 0, h)], [[0, 1, 2, 3]], None, bid, kind=kind, col=col, top=h)
            merlons(B, g, d, h, 1.55, 1.5, 0.6, bid, kind, mcol or col, medge)
    g = at.sub(w / 2, d, 0.0, math.pi)
    B.add([g.p(0, 0, -sink), g.p(w, 0, -sink), g.p(w, 0, h), g.p(0, 0, h)], [[0, 1, 2, 3]], None, bid, kind=kind, col=col, top=h)
    merlons(B, g, w, h, 1.55, 1.5, 0.6, bid, kind, mcol or col, medge)
    E.slab(B, at, -w / 2, w / 2, 0.0, d, h - 0.2, h + 0.05, bid, PAVE, BAKED)


def city_wall(H, P, h, z_of, thick=6.0, every=22.0, tower=(9.0, 8.0, 1.30), bid=0.2, col=BAKED, sink=6.0, first=True, last=True, skip=()):
    """a city wall along a line of plan points (left to right as the eye sees them), with its towers"""
    k = 0
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        yaw = math.atan2(q[1] - p[1], q[0] - p[0])
        n = max(1, int(round(ln / every)))
        for j in range(n):
            a0, a1 = ln * j / n, ln * (j + 1) / n
            x0, y0 = p[0] + (q[0] - p[0]) * a0 / ln, p[1] + (q[1] - p[1]) * a0 / ln
            z = min(z_of(x0, y0), z_of(p[0] + (q[0] - p[0]) * a1 / ln, p[1] + (q[1] - p[1]) * a1 / ln))
            f = At(x0, y0, z, yaw)
            buttressed(H, f, a1 - a0, h, bid, col, sink)
            E.slab(H.B, f, 0.0, a1 - a0, 0.3, thick, -sink, h, bid, BRICK, col)
            if (j or i or first) and k not in skip:
                brick_tower(H, f.sub(0.0, -tower[1] * 0.45), tower[0], tower[1], h * tower[2], bid, col, sink)
            k += 1
    if last:
        p, q = P[-2], P[-1]
        f = At(q[0], q[1], z_of(*q), math.atan2(q[1] - p[1], q[0] - p[0]))
        brick_tower(H, f.sub(0.0, -tower[1] * 0.45), tower[0], tower[1], h * tower[2], bid, col, sink)


# ---------------------------------------------------------------------------------------------------------------------
# the stepped tower
def flights(B, f, a0, a1, d0, d1, z0, z1, n, bid, kind, col, down=6.0):
    """a stair hugging a wall: from a0 at z0 to a1 at z1, solid to the ground"""
    it = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        x0, x1 = a0 + (a1 - a0) * t0, a0 + (a1 - a0) * t1
        it.append((min(x0, x1), max(x0, x1), d0, d1, -down, z0 + (z1 - z0) * t1))
    T.boxes(B, f, it, bid, kind, col)
    # its parapet, in longer steps
    pr = []
    m = max(4, n // 7)
    for i in range(m):
        t0, t1 = i / m, (i + 1) / m
        x0, x1 = a0 + (a1 - a0) * t0, a0 + (a1 - a0) * t1
        pr.append((min(x0, x1), max(x0, x1), d0 - 0.5, d0 + 0.3, -down, z0 + (z1 - z0) * t1 + 1.3))
    T.boxes(B, f, pr, bid, kind, tuple(c * 1.05 for c in col))


def ramp(B, at, w, h, run, n, bid, col, kind=BRICK):
    """a great straight stair up to d = 0, its two parapets in long steps"""
    T.boxes(B, at, [(-w / 2, w / 2, -run * (1 - i / n), 0.2, -3.0, h * (i + 1) / n) for i in range(n)], bid, kind, col)
    m = 15
    T.boxes(B, at, [(sg * w / 2 - (0.0 if sg > 0 else 1.5), sg * w / 2 + (1.5 if sg > 0 else 0.0), -run * (1 - i / m) - 0.3, 0.2, -3.0, h * (i + 1) / m + 1.1) for i in range(m) for sg in (-1, 1)], bid, kind, tuple(c * 1.05 for c in col))


def ziggurat(H, at, k=1.0, bid=0.62):
    """a stepped tower of seven stages (at: the middle of its front's foot), about 80 k high: buttressed brick, each stage a little its own tone, three
    stairs to its first terrace, a temple of blue glaze on its top"""
    B = H.B
    st = [(90.0, 29.0, S(0.700, 0.545, 0.385)), (76.0, 15.0, S(0.765, 0.615, 0.450)), (60.0, 6.5, S(0.660, 0.500, 0.355)), (50.0, 6.5, S(0.785, 0.650, 0.490)), (41.0, 6.5, S(0.690, 0.530, 0.375)), (32.0, 6.0, S(0.770, 0.625, 0.460))]
    z = 0.0
    d = 0.0
    for i, (w, h, c) in enumerate(st):
        w, h = w * k, h * k
        if i:
            d += (st[i - 1][0] * k - w) / 2.0
        q = at.sub(0.0, d, z)
        g0 = 2.0 if i == 0 else 0.4
        for (ax, dx, turn) in ((-w / 2, 0.0, 0.0), (w / 2, 0.0, math.pi / 2), (-w / 2, w, -math.pi / 2)):
            f = q.sub(ax, dx, 0.0, turn)
            if f.faces_eye(0.0):
                buttressed(H, f, w, h, bid + i * 0.013, c, g0, 7.2 if i < 2 else 5.0, 0.9 if i < 2 else 0.6, 1.3, slit=i < 3, glazed=i in (1, 3, 5), mer=True)
            else:
                B.add([f.p(0, 0, -g0), f.p(w, 0, -g0), f.p(w, 0, h), f.p(0, 0, h)], [[0, 1, 2, 3]], None, bid, kind=BRICK, col=c, top=h)
        E.slab(B, q, -w / 2, w / 2, 0.0, w, h - 0.3, h + 0.02, bid, PAVE, tuple(v * 0.95 for v in c))
        z += h
    # the temple on its top
    w = 24.0 * k
    h = 14.0 * k
    d += (32.0 * k - w) / 2.0
    q = at.sub(0.0, d, z)
    for (ax, dx, turn, fr) in ((-w / 2, 0.0, 0.0, 1), (w / 2, 0.0, math.pi / 2, 0), (-w / 2, w, -math.pi / 2, 0)):
        f = q.sub(ax, dx, 0.0, turn)
        g_, lc = 1.4, E.GOLD
        panel(H, f, w, 0.0, h, (), 1, bid, 1.0, 1.0, 0.3, ops=[T.op(w / 2 - 2.0 * k, w / 2 + 2.0 * k, 0.0, 7.6 * k, 2.0 * k, g_, lc, (2, 3), 0.5, False, door=True)])
        T.boxes(B, f, [(w * a - 0.9 * k, w * a + 0.9 * k, -0.5, 0.0, 0.0, h - 1.6) for a in (0.07, 0.24, 0.76, 0.93)], bid, GLZ, AQUA)
        crown(B, f, w, h, bid, w=1.7, h=1.9)
        for a in (0.31, 0.69):
            p = f.p(w * a, -2.6, 1.8)
            H.lamp(p[0], p[1], p[2], 'wash', E.GOLD)
    E.slab(B, q, -w / 2, w / 2, 0.0, w, h - 0.2, h + 0.2, bid, PAVE, BAKED)
    for sg in (-1, 1):                                             # gilded horns at its corners
        for t in (0.0, 1.0):
            a = q.sub(sg * (w / 2 - 1.2), 1.2 if t == 0.0 else w - 1.2, h + 2.0)
            P = [a.p(sg * (0.3 + 1.5 * math.sin(u * 1.5)) * k, 0.0, 3.4 * u * k) for u in np.linspace(0, 1, 6)]
            for i in range(5):
                E.bars(B, [(P[i], P[i + 1])], 0.42 * (1 - i / 6.5) * k, bid, LR.GILT, CK.GOLD_P)
    # the three stairs: one straight out, two along the front
    w0, h0 = 90.0 * k, 29.0 * k
    c = S(0.745, 0.590, 0.425)
    n = 96
    ramp(B, at, 9.0 * k, h0, 46.0 * k, n, bid, c)
    for sg in (-1, 1):
        flights(B, at, sg * (w0 / 2 - 1.0), sg * 7.0 * k, -8.6 * k, 0.0, 0.0, h0, 84, bid, BRICK, c, 3.0)
    return z + h


# ---------------------------------------------------------------------------------------------------------------------
# the gardens
def gardens(H, stage, at, w, levels, hk, depth, bid=0.44, col=S(0.770, 0.625, 0.455), seed=3, plant=None, bays=None):
    """terraces on arches, each set back behind the one below, planted (at: the middle of the lowest front's foot; hk: a level's height; depth: how far each
    is set back). plant(what, x, y, z, h) sets a plant"""
    B, r = H.B, random.Random(seed)
    for i in range(levels):
        q = at.sub(0.0, i * depth, i * hk)
        wi = w - 2 * i * depth * 0.62
        n = bays - i if bays else max(3, int(round(wi / 6.4)))
        b = wi / n
        l_ = (levels - i) * depth + 12.0
        for (ax, dx, turn, ln, nn) in ((-wi / 2, 0.0, 0.0, wi, n), (wi / 2, 0.0, math.pi / 2, l_, max(1, int(l_ / b))), (-wi / 2, l_, -math.pi / 2, l_, max(1, int(l_ / b)))):
            f = q.sub(ax, dx, 0.0, turn)
            if not f.faces_eye(-0.02):
                B.add([f.p(0, 0, -5.0 if i == 0 else 0.0), f.p(ln, 0, -5.0 if i == 0 else 0.0), f.p(ln, 0, hk), f.p(0, 0, hk)], [[0, 1, 2, 3]], None, bid, kind=BRICK, col=col, top=0.0)
                continue
            bb = ln / nn
            ops = [T.op((j + 0.5) * bb - bb * 0.31, (j + 0.5) * bb + bb * 0.31, 0.02, hk * 0.76, bb * 0.31, open_=True, frame=0.30, sill=False) for j in range(nn)]
            T.facade(B, f, ln, -5.0 if i == 0 else 0.0, hk, ops, bid, BRICK, tuple(c * r.uniform(0.95, 1.05) for c in col), 0.9, S(0.80, 0.66, 0.49), 1)
            B.add([f.p(0.2, 5.0, 0.0), f.p(ln - 0.2, 5.0, 0.0), f.p(ln - 0.2, 5.0, hk), f.p(0.2, 5.0, hk)], [[0, 1, 2, 3]], None, bid, kind=BRICK, col=tuple(c * 0.72 for c in col), top=0.0)
            E.slab(B, f, 0.0, ln, 0.0, 5.0, -0.1, 0.03, bid, PAVE, BAKED)
            T.boxes(B, f, [(j * bb - 0.7, j * bb + 0.7, -0.45, 0.0, -5.0 if i == 0 else 0.0, hk * 0.86) for j in range(nn + 1)], bid, BRICK, tuple(c * 1.03 for c in col))      # piers
            T.boxes(B, f, [(-0.5, ln + 0.5, -0.62, 0.4, hk * 0.86, hk * 0.86 + 0.30)], bid, BRICK, tuple(c * 1.07 for c in col))
            T.boxes(B, f, [(-0.4, ln + 0.4, -0.50, 0.4, hk * 0.86 + 0.30, hk)], bid, GLZ, LAPIS)
            T.boxes(B, f, [(-0.5, ln + 0.5, -0.60, 0.5, hk, hk + 0.95)], bid, BRICK, tuple(c * 1.04 for c in col))
            T.boxes(B, f, [(-0.55, ln + 0.55, -0.66, 0.56, hk + 0.95, hk + 1.08)], bid, LR.STONE, LIME)
            for j in range(nn):
                if r.random() < 0.80:
                    p = f.p((j + 0.5) * bb, 2.4, hk * 0.55)
                    H.lamp(p[0], p[1], p[2], 'arcade', E.HONEY)
                if turn == 0.0 and j % 2 == i % 2:                 # lanterns on the parapet, among the leaves
                    p = f.p((j + 0.5) * bb, 1.1, hk + 1.5)
                    H.lamp(p[0], p[1], p[2], 'lantern', E.GOLD)
            if plant:                                              # what hangs over the parapet, and stands behind it
                fall = [0.35 + 0.65 * max(0.0, math.sin(0.55 * j + 2.1 * i + 1.3 * math.sin(0.23 * j))) for j in range(int(ln / 0.85) + 1)]      # thick here, open there
                for j in range(int(ln / 0.85)):
                    a = (j + r.uniform(0.1, 0.9)) * 0.85
                    p = f.p(a, -0.30 + r.uniform(-0.30, 0.35), 0.0)
                    if r.random() < 0.92:
                        plant('bush', p[0], p[1], f.z + hk + 0.30 - r.uniform(0.0, 0.7), r.uniform(1.5, 2.9) * (0.8 + 0.35 * fall[j]), r)
                    if r.random() < 1.15 * fall[j]:                # a trail down the wall
                        z = hk + 0.4
                        for t in range(r.randint(2, 3 + int(4 * fall[j]))):
                            z -= r.uniform(0.60, 0.90)
                            p2 = f.p(a + r.uniform(-0.35, 0.35), -0.55, 0.0)
                            plant('trail', p2[0], p2[1], f.z + z, r.uniform(1.0, 1.7) * (1 - 0.09 * t), r)
        E.slab(B, q, -wi / 2, wi / 2, 0.0, l_, hk - 0.4, hk + 0.05, bid, LR.PLASTER, S(0.36, 0.28, 0.18))
        if plant:                                                  # the terrace's trees
            top = i == levels - 1
            for j in range(int(wi / (2.2 if top else 2.0)) * (4 if top else 1)):
                a = r.uniform(-wi / 2 + 1.5, wi / 2 - 1.5)
                dd = r.uniform(2.0, depth - 2.0 if not top else l_ - 4.0)
                p = q.p(a, dd, hk)
                k_ = r.choices(('palm', 'cypress', 'broad', 'small', 'bush', 'olive'), (1.3, 1.5, 4.2, 2.4, 2.2, 1.0))[0]
                plant(k_, p[0], p[1], q.z + hk, dict(palm=r.uniform(7.0, 11.0), cypress=r.uniform(6.5, 10.0), broad=r.uniform(5.5, 9.0), small=r.uniform(5.0, 7.0), bush=r.uniform(1.8, 3.2), olive=r.uniform(4.0, 6.0))[k_] * (1.12 if top else 0.90), r)


# ---------------------------------------------------------------------------------------------------------------------
# houses
WALLS = [(LR.PLASTER, S(0.800, 0.675, 0.500), 6), (LR.PLASTER, S(0.745, 0.600, 0.430), 5), (LR.PLASTER, S(0.850, 0.760, 0.610), 4), (LR.PLASTER, S(0.690, 0.540, 0.385), 3), (BRICK, S(0.760, 0.610, 0.440), 3), (LR.PLASTER, S(0.880, 0.820, 0.710), 2.0), (LR.PLASTER, S(0.700, 0.480, 0.350), 0.8)]
SHADES = [S(0.80, 0.68, 0.46), S(0.70, 0.36, 0.24), S(0.84, 0.77, 0.62), S(0.34, 0.46, 0.52), S(0.74, 0.56, 0.28)]


def house(H, at, w, l, floors, sink=8.0, detail=1, shops=False):
    """a house of mud brick: few small windows, a flat roof with its parapet, where the family sleeps in summer: a hut over the stairs, a cloth on poles,
    jars; sometimes an upper room on half of it"""
    B, r = H.B, H.rnd
    bid = r.random()
    k, c, _ = r.choices(WALLS, [q[2] for q in WALLS])[0]
    g = r.uniform(0.90, 1.08)
    c = tuple(v * g for v in c)
    h = CK.block(H, at, w, l, floors, shops=shops, sink=sink, roof='flat', bid=bid, col=(k, c), balcony=0.0, detail=detail, awning=0.35 if shops else 0.0, win=(0.50, 0.80), fh=3.2) - 0.8
    wood = (0.12, 0.08, 0.05)
    if detail:                                                    # the ends of its beams, under the roof
        T.boxes(B, at.sub(-w / 2, 0.0), [(a - 0.09, a + 0.09, -0.28, 0.0, h - 0.62, h - 0.44) for a in np.arange(0.6, w - 0.3, 0.95)], bid, LR.WOOD, wood)
    if r.random() < 0.42 and l > 7.0:                              # an upper room at its back
        hh = r.uniform(2.5, 3.0)
        ww = w * r.uniform(0.45, 0.75)
        a0 = -w / 2 if r.random() < 0.5 else w / 2 - ww
        q = at.sub(a0, l * 0.45, h)
        gl, lc = H.glow(0.7)
        T.facade(B, q, ww, 0.0, hh, [T.op(ww * 0.5 - 0.5, ww * 0.5 + 0.5, 0.02, 2.0, 0.0, gl, lc, (1, 1), 0.0, False, door=True)], bid, k, tuple(v * 1.04 for v in c), 0.3, c, 0)
        E.slab(B, q, 0.0, ww, 0.05, l * 0.55 - 0.1, 0.0, hh, bid, k, tuple(v * 1.02 for v in c))
        T.boxes(B, q, [(0.0, ww, 0.0, 0.25, hh, hh + 0.5), (0.0, 0.25, 0.25, l * 0.55 - 0.1, hh, hh + 0.5), (ww - 0.25, ww, 0.25, l * 0.55 - 0.1, hh, hh + 0.5)], bid, k, c)
    elif r.random() < 0.5:                                         # the stairs' hut
        a0 = r.uniform(-w / 2 + 0.4, w / 2 - 2.8)
        E.slab(B, at, a0, a0 + 2.3, l - 3.2, l - 0.4, h, h + 2.2, bid, k, tuple(v * 0.98 for v in c))
    if r.random() < 0.38:                                          # a cloth on poles
        a0 = r.uniform(-w / 2 + 0.6, max(w / 2 - 4.4, -w / 2 + 0.7))
        ww, dd = min(3.8, w - 1.4), min(3.0, l * 0.42)
        P = [at.p(a0, 0.7, h + 2.05), at.p(a0 + ww, 0.7, h + 2.15), at.p(a0 + ww, 0.7 + dd, h + 2.45), at.p(a0, 0.7 + dd, h + 2.4)]
        m_ = at.p(a0 + ww / 2, 0.7 + dd / 2, h + 2.02)
        B.add(P + [m_], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], None, bid, kind=LR.CLOTH, col=r.choice(SHADES), top=0.0)
        E.bars(B, [((p[0], p[1], at.z + h), p) for p in P], 0.09, bid, LR.WOOD, wood)
        if r.random() < 0.5:
            H.lamp(m_[0], m_[1], m_[2] - 0.4, 'window', E.HONEY)
    return h


def standard(H, at, h, what='sun', bid=0.0):
    """a god's gilded sign on a tall pole: the sun's disc, the moon's crescent, the spade, the star"""
    B = H.B
    E.bars(B, [(at.p(0, 0, 0), at.p(0, 0, h))], 0.16, bid, LR.WOOD, (0.14, 0.09, 0.05))
    E.bars(B, [(at.p(0, 0, h - 1.7), at.p(0, 0, h - 1.5))], 0.34, bid, LR.GILT, CK.GOLD_P)
    V, F = [], []
    n = 20
    r = 0.85
    if what == 'sun':
        for d in (-0.09, 0.09):
            V += [at.p(r * math.cos(2 * math.pi * i / n), d, h + 0.55 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        F = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        B.add(V, F, None, bid, kind=GLZ, col=DEEPB, top=0.0)
        V, F = [], []                                             # on the disc a rim, a star of eight points and its boss
        for i in range(n):
            a = 2 * math.pi * i / n
            V += [at.p(q * math.cos(a), -d_, h + 0.55 + q * math.sin(a)) for q, d_ in ((r * 1.03, 0.10), (r * 1.03, 0.17), (r * 0.86, 0.17), (r * 0.86, 0.10))]
        F = [[4 * i + j, 4 * ((i + 1) % n) + j, 4 * ((i + 1) % n) + j + 1, 4 * i + j + 1] for i in range(n) for j in range(3)]
        o = len(V)
        V.append(at.p(0.0, -0.24, h + 0.55))
        V += [at.p(q * math.sin(math.pi * i / 8), -0.12, h + 0.55 + q * math.cos(math.pi * i / 8)) for i, q in enumerate([r * 0.82, r * 0.20, r * 0.58, r * 0.20] * 4)]
        F += [[o, o + 1 + (i + 1) % 16, o + 1 + i] for i in range(16)]
    elif what == 'moon':
        pts = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.pi * 0.95, math.pi * 2.05, 14)] + [(0.70 * r * math.cos(a), 0.70 * r * math.sin(a) + 0.24) for a in np.linspace(math.pi * 2.05, math.pi * 0.95, 14)]
        m = len(pts)
        for d in (-0.09, 0.09):
            V += [at.p(a, d, h + 0.75 + z) for a, z in pts]
        F = [[i, m - 1 - i, m - 2 - i, i + 1] for i in range(13)] + [[m + i + 1, 2 * m - 2 - i, 2 * m - 1 - i, m + i] for i in range(13)] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)]
    else:
        pts = [(-0.34, 0.0), (0.34, 0.0), (0.30, 0.55), (0.0, 1.45), (-0.30, 0.55)] if what == 'spade' else [(r * (1.0 if i % 2 == 0 else 0.42) * math.sin(math.pi * i / 8), 0.6 + r * (1.0 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 8)) for i in range(16)][::-1]
        m = len(pts)
        for d in (-0.08, 0.08):
            V += [at.p(a, d, h + z) for a, z in pts]
        F = [list(range(m)), list(range(m, 2 * m))[::-1]] + [[(i + 1) % m, i, m + i, m + (i + 1) % m] for i in range(m)]
    B.add(V, F, None, bid, kind=LR.GILT, col=CK.GOLD_P, top=0.0)


def guardian(H, at, kind='bull', k=1.35, ped=(3.4, 1.4, 1.7), bid=0.5):
    """an animal of bronze on a pedestal, seen from its side: two reliefs back to back, thick"""
    B = H.B
    w, d, h = ped
    E.slab(B, at, -w / 2, w / 2, -d / 2, d / 2, -0.5, h, bid, LR.STONE, LIME)
    T.boxes(B, at, [(-w / 2 - 0.12, w / 2 + 0.12, -d / 2 - 0.12, d / 2 + 0.12, h, h + 0.18), (-w / 2 - 0.1, w / 2 + 0.1, -d / 2 - 0.1, d / 2 + 0.1, -0.5, 0.25)], bid, LR.STONE, LIME)
    tint = (0.22, 0.165, 0.11)
    for fl in (0, 1):
        q = at.sub(0.0, 0.0, h + 0.18, math.pi * fl)
        nm = kind if not fl else (kind[:-1] if kind.endswith('-') else kind + '-')
        CK.stamp(B, beast(nm, 0.028, 2.4), q, k, bid, tint, kind=BRONZE)


def coracle(H, x, y, r=1.6, bid=0.0, load=True):
    """a quffa: the round boat of the two rivers, of basketwork made tight with bitumen"""
    B, rs = H.B, H.rnd
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur['kind'], B.cur['col'] = LR.WOOD, S(0.27, 0.20, 0.14)
    K.lathe(B, x, y, [(r * 0.70, -0.2), (r * 0.96, 0.20), (r, 0.55), (r * 0.94, 0.74), (r * 0.86, 0.72), (r * 0.88, 0.45), (r * 0.66, 0.12), (0.0, 0.10)], seg=22, bid=bid)
    B.cur['kind'], B.cur['col'] = k0, c0
    if load:
        for i in range(rs.randint(2, 4)):
            a, q = rs.uniform(0, 6.28), rs.uniform(0.2, 0.55) * r
            E.slab(B, At(x + q * math.cos(a), y + q * math.sin(a), 0.1, a), -0.3, 0.3, -0.25, 0.25, 0.0, rs.uniform(0.4, 0.75), bid, LR.CLOTH, rs.choice(SHADES))
    CK.person(H, At(x + r * 0.35, y, 0.15, rs.uniform(-3, 3)))
