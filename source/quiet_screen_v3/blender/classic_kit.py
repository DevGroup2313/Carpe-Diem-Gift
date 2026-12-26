"""classic_kit.py: the parts of Greek and Roman buildings (26 December 2026), for the Forum (land_rome.py), Athens (land_athens.py) and the great
harbour (land_pharos.py).

Columns of the four orders with real flutes, bases and carved capitals; mouldings drawn along a line and mitred at its corners; dentils, brackets,
triglyphs; pediments with figures; roofs of ribbed tiles; temples on their steps or podiums; arcades in storeys; triumphal arches; draped statues;
town blocks with shops; quays with stairs. Every shape is made here from measures; no model of a building is copied. The only scans are surfaces,
a horse and a marble head (Poly Haven, CC0).

Everything goes into land_real.Builder meshes, in metres, with elven_kit's At: a to the right along a front, d behind it, z up from its floor.
The eleven kinds of surface get other materials here: MARBLE, BRICK, PAVE and BRONZE take the places of glazed brick, mud brick, earth roofs and
reed (materials())."""
import math, os, random
import numpy as np
import bpy
import land_lib as L
import land_kit as K
import land_real as LR
import elven_kit as E
import town_kit as T
import land_crag as C
from elven_kit import At

S = LR.srgb
LR.TEX.update(medieval_red_brick=2.0, stone_pavers=2.0, marble_01=1.5)
MARBLE, BRICK, PAVE, BRONZE = LR.GLAZE, LR.MUD, LR.ROOF, LR.REED
PALE = S(0.90, 0.87, 0.80)                    # new marble in the sun
HONEY_M = S(0.88, 0.80, 0.66)                 # old marble
TRAV = S(0.80, 0.73, 0.61)                    # travertine
TUFA = S(0.62, 0.52, 0.39)                    # the brown stone of the Capitol
TERRA = [S(0.66, 0.46, 0.35), S(0.61, 0.43, 0.33), S(0.70, 0.52, 0.40), S(0.57, 0.43, 0.35), S(0.65, 0.50, 0.41), S(0.68, 0.45, 0.32)]
RED, BLUE, GOLD_P = S(0.52, 0.26, 0.20), S(0.28, 0.38, 0.46), S(0.80, 0.62, 0.30)      # the painters' colours
DARKB = (0.09, 0.065, 0.040)                  # bronze


# ---------------------------------------------------------------------------------------------------------------------
# surfaces
def marble_mat(name='marble', joint=(1.7, 0.62), rough=0.55, dirt=1.0):
    """marble that has stood in the sun and the rain: each block a little its own tone, soft veins, a honey-coloured skin in patches, grey runs
    where the water goes down, darker where dust lies, all over the face's own colour"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    col, bid = LR.attr(N, 'col', 'Color'), LR.attr(N, 'bid')
    geo = N.n('ShaderNodeNewGeometry')
    P = geo.outputs['Position']
    up = N.n('ShaderNodeSeparateXYZ', geo.outputs['Normal']).outputs['Z']
    uv = N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector']
    noise = lambda v, sc, dt=4.0, ro=0.55: N.n('ShaderNodeTexNoise', v, None, sc, dt, ro).outputs['Factor']
    # blocks: a brick pattern in the face's own metres, each with its own tone, the joints fine
    bt = N.n('ShaderNodeTexBrick')
    N.link(uv, bt.inputs['Vector'])
    bt.offset = 0.5
    for k, v in (('Scale', 1.0), ('Mortar Size', 0.006), ('Mortar Smooth', 0.4), ('Bias', 0.0), ('Brick Width', joint[0]), ('Row Height', joint[1])):
        bt.inputs[k].default_value = v
    bt.inputs['Color1'].default_value, bt.inputs['Color2'].default_value, bt.inputs['Mortar'].default_value = (0.86,) * 3 + (1.0,), (1.06,) * 3 + (1.0,), (0.52,) * 3 + (1.0,)
    alb = LR.cmul(N, col, bt.outputs['Color'])
    big = noise(P, 1.0 / 8.0, 5.0, 0.6)
    alb = LR.cscale(N, alb, N.math('ADD', 0.80, N.math('MULTIPLY', big, 0.40)))
    skin = LR.smoothstep(N, noise(N.vmath('ADD', P, (31.0, 7.0, 3.0)), 1.0 / 3.6, 5.0, 0.62), 0.46, 0.68)
    alb = LR.cmix(N, N.math('MULTIPLY', skin, 0.42 * dirt), alb, LR.cmul(N, alb, (0.93, 0.76, 0.54)))
    ve = noise(N.vmath('ADD', P, (3.0, 17.0, 9.0)), 1.0 / 1.4, 7.0, 0.66)
    vein = LR.smoothstep(N, N.math('ABSOLUTE', N.math('SUBTRACT', ve, 0.5)), 0.035, 0.0)
    alb = LR.cscale(N, alb, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', vein, 0.16)))
    run = LR.smoothstep(N, noise(N.vmath('MULTIPLY', P, (1.0 / 0.55, 1.0 / 0.55, 1.0 / 7.0)), 1.0, 4.0, 0.6), 0.52, 0.74)
    alb = LR.cscale(N, alb, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', run, 0.24 * dirt)))
    dust = LR.smoothstep(N, up, 0.35, 0.85)
    alb = LR.cmix(N, N.math('MULTIPLY', dust, 0.55), alb, LR.cmul(N, alb, (0.80, 0.76, 0.68)))
    fine = noise(P, 9.0, 4.0, 0.7)
    alb = LR.cscale(N, alb, N.math('ADD', 0.90, N.math('MULTIPLY', fine, 0.20)))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(alb, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.22
    bn.inputs['Distance'].default_value = 0.02
    N.link(N.math('ADD', fine, N.math('MULTIPLY', bt.outputs['Fac'], -1.2)), bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def bronze_mat(name='bronze'):
    """bronze out of doors: brown where hands and rain keep it clean, green in its hollows"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    col = LR.attr(N, 'col', 'Color')
    P = N.n('ShaderNodeNewGeometry').outputs['Position']
    n1 = N.n('ShaderNodeTexNoise', P, None, 1.3, 5.0, 0.62).outputs['Factor']
    g = LR.smoothstep(N, n1, 0.42, 0.70)
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(LR.cmix(N, N.math('MULTIPLY', g, 0.75), LR.cscale(N, col, 2.6), (0.10, 0.17, 0.13)), b.inputs['Base Color'])
    N.link(N.math('SUBTRACT', 0.9, N.math('MULTIPLY', g, 0.75)), b.inputs['Metallic'])
    N.link(N.math('ADD', 0.34, N.math('MULTIPLY', g, 0.40)), b.inputs['Roughness'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def materials(E0=0.62, tiles_detail=1.0, stone=('large_sandstone_blocks_01', 'white_sandstone_blocks_02')):
    """the eleven surfaces of a classical city"""
    M = LR.materials(stone=stone, stone_detail=0.62, stone_patch=0.12, macro=0.16)
    M[MARBLE] = marble_mat()
    M[BRICK] = LR.surface('brick', ('medieval_red_brick',), detail=0.85, rough=1.0, bump=0.35, grime=0.8, patch=0.14, macro=0.18)
    M[PAVE] = LR.surface('paving', ('stone_pavers',), detail=0.75, rough=0.85, bump=0.35, grime=0.0, patch=0.16, scale=2.2, macro=0.22)
    M[BRONZE] = bronze_mat()
    M[LR.TILES] = LR.surface('tiles', ('clay_roof_tiles_02',), detail=tiles_detail, rough=0.95, bump=0.55, grime=0.0, patch=0.20, macro=0.24)
    M[LR.OPENING] = C.pane_mat(E0=E0)
    return M


# ---------------------------------------------------------------------------------------------------------------------
# a shape made once and set down many times
def rec(kind=MARBLE, col=(1.0, 1.0, 1.0)):
    return LR.Builder(seed=1, kind=kind, col=col)


def stamp(B, R, at, k=1.0, bid=0.0, col=(1.0, 1.0, 1.0), kd=None, kz=None, kind=None):
    """the shape R at a place, k times as large (kd: its depth; kz: its height), its colours multiplied by col"""
    if not hasattr(R, 'V_'):
        R.V_ = np.concatenate(R.v)
        R.C_ = np.array([c[:3] for c in R.col], float)
    V = R.V_
    x, y, z = V[:, 0] * k, V[:, 1] * (k if kd is None else kd), V[:, 2] * (k if kz is None else kz)
    W = np.stack([at.x + x * at.c - y * at.s, at.y + x * at.s + y * at.c, at.z + z], -1)
    o, n = B.nv, len(R.f)
    B.v.append(W.astype(np.float32))
    B.f.extend([[i + o for i in f] for f in R.f])
    B.uv.extend(R.uv)
    B.kind.extend(R.kind if kind is None else [kind] * n)
    B.col.extend(map(tuple, (R.C_ * np.asarray(col, float)).tolist()))
    B.bid.extend([float(bid)] * n)
    B.lit.extend(R.lit)
    B.top.extend([0.0] * n)
    B.nv += len(V)


def unit(x, y):
    q = math.hypot(x, y)
    return (x / q, y / q) if q > 1e-9 else (1.0, 0.0)


def mould(B, P, prof, closed=False, z=0.0, bid=0.0, kind=None, col=None, ends=True):
    """a profile [(out, up), ...] drawn along a line of plan points, mitred at its corners; out is to the right of the line's way (so outward,
    round a loop that goes left about). P: (x, y) or (x, y, z)"""
    P = [tuple(p) + ((0.0,) if len(p) == 2 else ()) for p in P]
    n, m = len(P), len(prof)
    seg = n if closed else n - 1
    nr = []
    for i in range(seg):
        p, q = P[i], P[(i + 1) % n]
        dx, dy = unit(q[0] - p[0], q[1] - p[1])
        nr.append((dy, -dx))
    V, F, U = [], [], []
    s = 0.0
    run = []
    for i in range(n + (1 if closed else 0)):
        j = i % n
        a = nr[(i - 1) % seg] if (closed or i > 0) else nr[0]
        b = nr[i % seg] if (closed or i < seg) else nr[-1]
        mx, my = unit(a[0] + b[0], a[1] + b[1])
        k = 1.0 / max(mx * b[0] + my * b[1], 0.35)
        if i > 0:
            p, q = P[(i - 1) % n], P[j]
            s += math.hypot(q[0] - p[0], q[1] - p[1])
        run.append(s)
        for (o, u) in prof:
            V.append((P[j][0] + mx * k * o, P[j][1] + my * k * o, P[j][2] + z + u))
    w = [0.0]
    for (p, q) in zip(prof[:-1], prof[1:]):
        w.append(w[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    for i in range(seg):
        for j in range(m - 1):
            a = i * m + j
            F.append([a, a + m, a + m + 1, a + 1])
            U.append([(run[i], w[j]), (run[i + 1], w[j]), (run[i + 1], w[j + 1]), (run[i], w[j + 1])])
    if ends and not closed and m > 2:
        F += [list(range(m)), [seg * m + j for j in range(m)][::-1]]
        U += [None, None]
    B.add(V, F, U, bid, kind=kind, col=col, top=0.0)


def along(B, P, step, w, o0, o1, z0, z1, closed=False, bid=0.0, kind=None, col=None, first=0.0, ends=True, skip=None):
    """blocks along a line (dentils, brackets, triglyphs): about `step` apart, w wide, from o0 to o1 out, z0 to z1 high"""
    n = len(P)
    for i in range(n if closed else n - 1):
        p, q = P[i], P[(i + 1) % n]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        f = At(p[0], p[1], 0.0, math.atan2(q[1] - p[1], q[0] - p[0]))
        k = max(1, int(round((ln - 2 * first) / step)))
        it = []
        for j in range(k + 1):
            t = first + (ln - 2 * first) * j / k
            if (not ends and j in (0, k)) or (skip and skip(j)):
                continue
            it.append((t - w / 2, t + w / 2, -o1, -o0, z0, z1))
        T.boxes(B, f, it, bid, kind, col)


# ---------------------------------------------------------------------------------------------------------------------
# columns: radius 1 at the foot; made once for each order, height and fineness
_COLS = {}


def _shaft(R, z0, z1, rt, flutes, ion, fine, tone):
    if not flutes:
        prof = [(1.0 - (1.0 - rt) * (t ** 1.7), z0 + (z1 - z0) * t) for t in (0.0, 0.34, 0.62, 0.84, 1.0)]
        R.cur['col'] = tone
        K.lathe(R, 0, 0, prof, seg=22 if fine else 14, cap=False)
        return
    if ion:
        ring = [(0.0, 0.0), (0.20, 0.0), (0.44, 0.075), (0.76, 0.075)] if fine else [(0.0, 0.0), (0.2, 0.0), (0.6, 0.07)]
    else:
        ring = [(0.0, 0.0), (0.30, 0.066), (0.70, 0.066)] if fine else [(0.0, 0.0), (0.5, 0.06)]
    A = [(2 * math.pi * (i + a) / flutes, d) for i in range(flutes) for (a, d) in ring]
    V, F = [], []
    ts = (0.0, 0.012, 0.35, 0.65, 0.86, 0.988, 1.0)
    for t in ts:
        r = 1.0 - (1.0 - rt) * (t ** 1.7)
        g = 0.0 if t in (0.0, 1.0) else 1.0
        for (a, d) in A:
            q = r * (1.0 - d * g)
            V.append((q * math.cos(a), q * math.sin(a), z0 + (z1 - z0) * t))
    n = len(A)
    for i in range(len(ts) - 1):
        for j in range(n):
            F.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
    R.add(V, F, None, 0.0, col=tone, top=0.0)


def _attic(R, tone, fine):
    E.slab(R, At(0, 0, 0), -1.38, 1.38, -1.38, 1.38, 0.0, 0.30, 0.0, col=tone)
    R.cur['col'] = tone
    K.lathe(R, 0, 0, [(1.30, 0.30), (1.38, 0.36), (1.38, 0.46), (1.28, 0.53), (1.16, 0.56), (1.10, 0.64), (1.15, 0.72), (1.25, 0.74), (1.27, 0.82), (1.20, 0.90), (1.08, 0.92), (1.06, 0.97), (1.0, 1.0)], seg=24 if fine else 12, cap=False)


def _leaf(R, a, z0, h, w, curl, r0, tone, fine):
    """an acanthus leaf up the bell: broad, ribbed, its edge cut in lobes, its tip turned over"""
    n = 8 if fine else 5
    c, s = math.cos(a), math.sin(a)
    V, F = [], []
    for i in range(n + 1):
        t = i / n
        lobe = 1.0 - (0.20 if (i % 2 and fine) else 0.0)
        hw = w * (0.70 + 0.34 * math.sin(math.pi * min(t * 1.1, 1.0))) * (1.0 - 0.62 * t ** 4) * lobe
        out = r0 + 0.05 + 0.05 * t + curl * max(t - 0.52, 0.0) ** 1.6 * 2.6
        z = z0 + h * (t if t < 0.82 else 0.82 + 0.18 * math.sin((t - 0.82) / 0.18 * math.pi) * 0.9 - (t - 0.82) * 0.55)
        for (q, d) in ((-hw, -0.05), (-hw * 0.45, 0.035), (0.0, 0.075), (hw * 0.45, 0.035), (hw, -0.05)):
            o = out + d
            V.append((o * c - q * s, o * s + q * c, z))
    for i in range(n):
        for j in range(4):
            k = i * 5 + j
            F.append([k, k + 1, k + 6, k + 5])
    R.add(V, F, None, 0.0, col=tone, top=0.0)


def _curl(R, p, q, up, r, w, tone, turns=1.3, n=11):
    """a scroll at the end of a stalk: a band wound into a spiral in the plane of (q, up) about p"""
    p, q, up = (np.asarray(v, float) for v in (p, q, up))
    side = np.cross(q, up)
    V, F = [], []
    for i in range(n + 1):
        t = i / n
        a = math.pi * 0.5 - t * turns * 2 * math.pi
        rr = r * (1.0 - 0.78 * t)
        c = p + q * (rr * math.cos(a)) + up * (rr * math.sin(a))
        V += [tuple(c + side * w / 2), tuple(c - side * w / 2)]
    for i in range(n):
        F.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2])
    # its faces: a disc on each side, so the scroll reads as solid
    for sg in (1, -1):
        o = len(V)
        for j in range(9):
            a = 2 * math.pi * j / 9
            V.append(tuple(p + q * (0.82 * r * math.cos(a)) + up * (0.82 * r * math.sin(a)) + side * sg * w * 0.36))
        F.append([o + j for j in range(9)])
    R.add(V, F, None, 0.0, col=tone, top=0.0)


def _corinthian(R, z, h, rt, tone, fine):
    k = h / 2.25
    ab = 0.30 * k
    zt = z + h - ab
    R.cur['col'] = tuple(c * 0.92 for c in tone)
    K.lathe(R, 0, 0, [(rt, z), (rt * 1.07, z + 0.03 * k), (rt * 1.07, z + 0.10 * k), (rt * 0.98, z + 0.13 * k), (rt * 1.02, z + 1.10 * k), (rt * 1.16, z + 1.62 * k), (rt * 1.40, zt - 0.02), (rt * 1.40, zt)], seg=20 if fine else 12, cap=False)
    for i in range(8):
        _leaf(R, 2 * math.pi * i / 8, z + 0.10 * k, 0.84 * k, 0.33, 0.62, rt, tone, fine)
    for i in range(8):
        _leaf(R, 2 * math.pi * (i + 0.5) / 8, z + 0.12 * k, 1.42 * k, 0.33, 0.66, rt, tone, fine)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        # the stalks to the abacus's corners
        pts = [(rt * 1.05, 1.20), (rt * 1.16, 1.45), (rt * 1.42, 1.70), (1.52, 1.86), (1.66, 1.90)]
        V = [(r * c - q * s, r * s + q * c, z + zz * k) for (r, zz) in pts for q in (-0.13, 0.13)]
        R.add(V, [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(len(pts) - 1)], None, 0.0, col=tone, top=0.0)
        _curl(R, (1.60 * c, 1.60 * s, z + 1.70 * k), (c, s, 0.0), (0.0, 0.0, 1.0), 0.21, 0.26, tone, n=11 if fine else 6)
        if fine:                                                  # the little scrolls that meet at the middle of each side
            b = i * math.pi / 2
            cb, sb = math.cos(b), math.sin(b)
            for sg in (-1, 1):
                _curl(R, (rt * 1.30 * cb - sg * 0.17 * sb, rt * 1.30 * sb + sg * 0.17 * cb, z + 1.72 * k), (-sg * sb, sg * cb, 0.0), (0.0, 0.0, 1.0), 0.15, 0.12, tone, n=7)
            R.cur['col'] = tone
            f = At(0, 0, z + h - ab * 0.55, b + math.pi / 2)
            E.slab(R, f, -0.15, 0.15, -1.24, -1.02, -0.16, 0.16, 0.0, col=tone)
    # the abacus: four hollow sides, its corners cut
    pts = []
    for i in range(4):
        a = -math.pi / 4 + i * math.pi / 2
        n = 6 if fine else 4
        for j in range(n + 1):
            t = j / n * 2 - 1
            q = 1.30 * t
            o = 1.42 - 0.34 * (1.0 - t * t)
            b = a + math.pi / 4
            pts.append((o * math.cos(b) - q * math.sin(b), o * math.sin(b) + q * math.cos(b)))
    mould(R, pts, [(-0.5, 0.0), (-0.07, 0.0), (-0.07, ab * 0.55), (0.0, ab * 0.62), (0.0, ab)], closed=True, z=zt, col=tone)
    R.add([(x, y, zt + ab) for x, y in pts], [list(range(len(pts)))], None, 0.0, col=tone, top=0.0)


def _ionic(R, z, h, rt, tone, fine):
    f = At(0, 0, z)
    R.cur['col'] = tone
    K.lathe(R, 0, 0, [(rt, z), (rt * 1.06, z + 0.03), (rt * 1.06, z + 0.09), (rt, z + 0.11), (rt * 1.24, z + 0.36), (rt * 1.24, z + 0.44)], seg=22 if fine else 12, cap=False)
    E.slab(R, f, -1.02, 1.02, -0.92, 0.92, 0.42 * h, 0.84 * h, 0.0, col=tone)
    for sg in (-1, 1):
        n = 18 if fine else 10
        rings = [(-0.99, 0.47), (-0.90, 0.47), (-0.45, 0.36), (0.0, 0.33), (0.45, 0.36), (0.90, 0.47), (0.99, 0.47)]
        V, F = [], []
        for (d, r) in rings:
            for j in range(n):
                a = 2 * math.pi * j / n
                V.append((sg * 1.10 + r * math.cos(a), d, z + 0.40 * h + r * math.sin(a)))
        for i in range(len(rings) - 1):
            for j in range(n):
                F.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
        F += [list(range(n)), [(len(rings) - 1) * n + j for j in range(n)]]
        R.add(V, F, None, 0.0, col=tuple(c * 0.86 for c in tone), top=0.0)
        for d in ((-1.03, -0.99), (0.99, 1.03)):                  # the scroll on its face
            m = 26 if fine else 13
            V, F = [], []
            for j in range(m + 1):
                t = j / m
                a = math.pi / 2 + sg * t * 2.4 * 2 * math.pi
                r = 0.47 * (1.0 - t) ** 0.9 + 0.05
                for rr in (r, max(r - 0.09 * (1.0 - 0.5 * t), 0.01)):
                    V.append((sg * 1.10 - rr * math.cos(a) * 1.0, d[0] if d[0] < 0 else d[1], z + 0.40 * h + rr * math.sin(a)))
            for j in range(m):
                F.append([2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2])
            R.add(V, F, None, 0.0, col=tone, top=0.0)
    E.slab(R, f, -1.12, 1.12, -1.02, 1.02, 0.84 * h, h, 0.0, col=tone)


def _doric(R, z, h, rt, tone, fine, roman=False):
    R.cur['col'] = tone
    w = 1.10
    zc = z + h * 0.58
    prof = [(rt, z), (rt * 1.03, z + 0.02), (rt * 1.03, z + 0.06), (rt * 1.00, z + 0.07), (rt * 1.05, z + 0.11), (rt * 1.03, z + 0.14)]
    if roman:
        prof = [(rt, z), (rt * 1.10, z + 0.05), (rt * 1.10, z + 0.12), (rt, z + 0.16), (rt, z + 0.36 * h), (rt * 1.08, z + 0.38 * h), (rt * 1.25, z + 0.55 * h)]
        w = 1.14
    else:
        prof += [(rt * 1.16, z + 0.24), (w * 0.90, z + h * 0.44), (w * 0.955, z + h * 0.53)]
    K.lathe(R, 0, 0, prof + [(w * 0.93, zc)], seg=24 if fine else 14, cap=False)
    E.slab(R, At(0, 0, 0), -w, w, -w, w, zc, z + h, 0.0, col=tone)


def column_shape(order, ratio, flutes=None, fine=True, shaft=(1.0, 1.0, 1.0), cap=(1.0, 1.0, 1.0)):
    key = (order, round(ratio, 2), flutes, fine, shaft, cap)
    if key in _COLS:
        return _COLS[key]
    R = rec()
    one = (1.0, 1.0, 1.0)
    if order == 'doric':
        fl = 20 if flutes is None else flutes
        _shaft(R, 0.0, ratio - 0.90, 0.78, fl, False, fine, shaft)
        _doric(R, ratio - 0.90, 0.90, 0.78, cap, fine)
    elif order == 'tuscan':
        E.slab(R, At(0, 0, 0), -1.30, 1.30, -1.30, 1.30, 0.0, 0.30, 0.0, col=one)
        K.lathe(R, 0, 0, [(1.24, 0.30), (1.30, 0.40), (1.24, 0.52), (1.08, 0.56), (1.0, 0.66)], seg=20 if fine else 12, cap=False)
        _shaft(R, 0.66, ratio - 1.0, 0.82, 0 if flutes is None else flutes, False, fine, shaft)
        _doric(R, ratio - 1.0, 1.0, 0.82, cap, fine, True)
    elif order == 'ionic':
        _attic(R, one, fine)
        _shaft(R, 1.0, ratio - 1.0, 0.84, 24 if flutes is None else flutes, True, fine, shaft)
        _ionic(R, ratio - 1.0, 1.0, 0.84, cap, fine)
    else:
        _attic(R, one, fine)
        _shaft(R, 1.0, ratio - 2.25, 0.86, 24 if flutes is None else flutes, True, fine, shaft)
        _corinthian(R, ratio - 2.25, 2.25, 0.86, cap, fine)
    _COLS[key] = R
    return R


def column(B, at, r, h, order, col=PALE, flutes=None, fine=True, bid=0.0, shaft=(1.0, 1.0, 1.0), cap=(1.0, 1.0, 1.0), kd=None, turn=0.0):
    """a column r in radius at its foot and h high, at's a and d its axes"""
    stamp(B, column_shape(order, h / r, flutes, fine, shaft, cap), at if not turn else at.sub(0, 0, 0, turn), r, bid, col, kd=None if kd is None else kd * r)


def pilaster(B, at, w, h, order, proud=0.18, col=PALE, fine=True, bid=0.0):
    """a flat column against a wall (at: the wall's face at its foot)"""
    r = w / 2.0
    E.slab(B, at, -r * 1.24, r * 1.24, -proud - 0.22 * r, 0.05, 0.0, 0.34 * r, bid, col=col)
    E.slab(B, at, -r * 1.12, r * 1.12, -proud - 0.12 * r, 0.05, 0.34 * r, 0.80 * r, bid, col=col)
    hc = {'corinthian': 2.1 * r, 'ionic': 0.9 * r}.get(order, 0.8 * r)
    n = 5 if fine else 1
    zt = h - hc
    if n > 1:                                                     # its flutes, as ribs
        E.slab(B, at, -r, r, -proud * 0.72, 0.05, 0.80 * r, zt, bid, col=col)
        bw = 2 * r / (2 * n + 1) * 0.72
        T.boxes(B, at, [(-r + 2 * r * k / n - bw / 2 + (bw / 2 if k == 0 else -bw / 2 if k == n else 0), -r + 2 * r * k / n + bw / 2 + (bw / 2 if k == 0 else -bw / 2 if k == n else 0), -proud, -proud * 0.70, 0.92 * r, zt - 0.10 * r) for k in range(n + 1)], bid, None, col)
    else:
        E.slab(B, at, -r, r, -proud, 0.05, 0.80 * r, zt, bid, col=col)
    if order == 'corinthian':
        R = column_shape('corinthian', 20.0, None, fine)
        if not hasattr(R, 'cap_'):                                 # the capital alone, from the column's own
            Q = rec()
            _corinthian(Q, 0.0, 2.25, 0.95, (1.0, 1.0, 1.0), fine)
            R.cap_ = Q
        stamp(B, R.cap_, at.sub(0, 0.02, zt), r, bid, col, kd=proud * 0.95, kz=hc / 2.25)
    else:
        E.slab(B, at, -r * 1.10, r * 1.10, -proud - 0.10 * r, 0.05, zt, zt + hc * 0.5, bid, col=col)
        E.slab(B, at, -r * 1.28, r * 1.28, -proud - 0.26 * r, 0.05, zt + hc * 0.5, h, bid, col=col)


# ---------------------------------------------------------------------------------------------------------------------
# what lies on the columns
def entablature(B, P, z, h, order='corinthian', closed=True, bid=0.0, col=PALE, thick=0.9, paint=0.5, rich=2, kind=None, ends=True):
    """architrave, frieze and cornice along the line P (the plan of the architrave's face); returns how far the cornice stands out.
    paint: how strong the old paint is on the frieze (0: none); rich 2: every small block, 1: the brackets alone"""
    kind = MARBLE if kind is None else kind
    lo = tuple(c * 0.97 for c in col)
    mix = lambda a, b, t: tuple(x * (1 - t) + y * t for x, y in zip(a, b))
    if order == 'doric':
        prof = [(-thick, h * 0.98), (-thick, 0.0), (0.0, 0.0), (0.0, 0.33), (0.045, 0.335), (0.045, 0.375)]
        mould(B, P, [(o * h if i > 2 else o, u * h if 0 < i else u) for i, (o, u) in enumerate(prof)], closed, z, bid, kind, lo, ends)
        mould(B, P, [(0.0, 0.375 * h), (0.0, 0.755 * h)], closed, z, bid, kind, mix(lo, RED, 0.35 * paint), False)
        mould(B, P, [(0.0, 0.755 * h), (0.05 * h, 0.76 * h), (0.05 * h, 0.80 * h), (0.36 * h, 0.80 * h), (0.36 * h, 0.90 * h), (0.40 * h, 0.91 * h), (0.42 * h, 1.0 * h), (-thick, 1.0 * h)], closed, z, bid, kind, col, ends)
        w = 0.26 * h
        for (a0, a1) in ((-0.5, -0.24), (-0.13, 0.13), (0.24, 0.5)):            # each triglyph: three upright bands
            tri(B, P, 0.65 * h, w, a0, a1, 0.0, 0.055 * h, z + 0.375 * h, z + 0.735 * h, closed, bid, kind, mix(lo, BLUE, 0.70 * paint))
        tri(B, P, 0.65 * h, w * 1.02, -0.5, 0.5, 0.0, 0.065 * h, z + 0.725 * h, z + 0.757 * h, closed, bid, kind, mix(lo, BLUE, 0.70 * paint))
        if rich > 1:
            tri(B, P, 0.65 * h, w, -0.48, 0.48, 0.0, 0.05 * h, z + 0.285 * h, z + 0.325 * h, closed, bid, kind, lo)
            tri(B, P, 0.325 * h, w, -0.5, 0.5, 0.06 * h, 0.35 * h, z + 0.765 * h, z + 0.80 * h, closed, bid, kind, mix(lo, BLUE, 0.4 * paint))
        return 0.42 * h
    prof = [(-thick, 0.99), (-thick, 0.0), (0.0, 0.0), (0.0, 0.09), (0.018, 0.093), (0.018, 0.195), (0.036, 0.198), (0.036, 0.305), (0.06, 0.312), (0.085, 0.345), (0.085, 0.365), (0.0, 0.368)]
    mould(B, P, [(o * h if i > 1 else o, u * h) for i, (o, u) in enumerate(prof)], closed, z, bid, kind, lo, ends)
    mould(B, P, [(0.0, 0.368 * h), (0.0, 0.615 * h)], closed, z, bid, kind, mix(lo, RED if order == 'ionic' else BLUE, 0.18 * paint), False)
    mould(B, P, [(u * h, v * h) for u, v in ((0.0, 0.615), (0.03, 0.625), (0.05, 0.655), (0.06, 0.66), (0.06, 0.735), (0.12, 0.74), (0.16, 0.775), (0.17, 0.78), (0.17, 0.855), (0.50, 0.86), (0.50, 0.925), (0.53, 0.935), (0.60, 0.985), (0.60, 1.0))] + [(-thick, 1.0 * h)], closed, z, bid, kind, col, ends)
    if rich > 1:
        along(B, P, 0.105 * h, 0.066 * h, 0.05 * h, 0.125 * h, z + 0.665 * h, z + 0.735 * h, closed, bid, kind, lo, first=0.08 * h)
    if rich > 0 and order == 'corinthian':
        along(B, P, 0.30 * h, 0.125 * h, 0.16 * h, 0.46 * h, z + 0.785 * h, z + 0.862 * h, closed, bid, kind, lo, first=-0.14 * h)
    return 0.60 * h


def tri(B, P, step, w, u0, u1, o0, o1, z0, z1, closed, bid, kind, col):
    """parts of a block that repeats along a line: from u0 to u1 of its width w"""
    n = len(P)
    for i in range(n if closed else n - 1):
        p, q = P[i], P[(i + 1) % n]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        f = At(p[0], p[1], 0.0, math.atan2(q[1] - p[1], q[0] - p[0]))
        first = w / 2.0
        k = max(1, int(round((ln - 2 * first) / step)))
        T.boxes(B, f, [(first + (ln - 2 * first) * j / k + u0 * w, first + (ln - 2 * first) * j / k + u1 * w, -o1, -o0, z0, z1) for j in range(k + 1)], bid, kind, col)


def tiles(B, P, th=0.16, bid=0.0, col=TERRA[0], step=0.62, rib=(0.20, 0.10), kind=LR.TILES, ante=0.0, ante_col=None, under=None):
    """a slope of a roof: its pans, and a rib of cover tiles down every joint. P: eave left, eave right, ridge right, ridge left (seen from outside,
    over its top). ante: the height of the little leaves of baked clay that stand along its eave"""
    P = [np.asarray(p, float) for p in P]
    n = np.cross(P[1] - P[0], P[3] - P[0])
    if np.linalg.norm(n) < 1e-9:
        n = np.cross(P[1] - P[0], P[2] - P[0])
    n /= max(np.linalg.norm(n), 1e-9)
    if n[2] < 0:
        n = -n
    w0 = float(np.linalg.norm(P[1] - P[0]))
    e = (P[1] - P[0]) / max(w0, 1e-9)
    up = np.cross(n, e)
    if up[2] < 0:
        up = -up
    q3, q2 = P[3] - P[0], P[2] - P[0]
    S_ = float(q3 @ up)
    ol, or_ = float(q3 @ e), w0 - float(q2 @ e)
    Q = [p - n * th for p in P]
    V = [tuple(p) for p in P + Q]
    B.add(V, [[0, 1, 2, 3]], [[(0, 0), (w0, 0), (w0 - or_, S_), (ol, S_)]], bid, kind=kind, col=tuple(c * 0.92 for c in col), top=0.0)
    B.add(V, [[4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3], [7, 6, 5, 4]], None, bid, kind=LR.WOOD if under is None else under[0], col=(0.20, 0.14, 0.09) if under is None else under[1], top=0.0)
    k = max(1, int(round(w0 / step)))
    V, F, U, C_ = [], [], [], []
    w, h = rib
    for i in range(k + 1):
        s = min(max(w0 * i / k, w * 0.5), w0 - w * 0.5)
        t = min(1.0, s / ol if ol > 1e-6 else 1.0, (w0 - s) / or_ if or_ > 1e-6 else 1.0)
        if t * S_ < 0.3:
            continue
        a = P[0] + e * s - up * 0.06
        b = P[0] + e * s + up * (t * S_)
        o = len(V)
        for p in (a, b):
            V += [tuple(p - e * w / 2), tuple(p - e * w * 0.26 + n * h), tuple(p + e * w * 0.26 + n * h), tuple(p + e * w / 2)]
        F += [[o, o + 1, o + 5, o + 4], [o + 1, o + 2, o + 6, o + 5], [o + 2, o + 3, o + 7, o + 6], [o, o + 3, o + 2, o + 1]]
        ln = t * S_
        U += [[(s, 0), (s + 0.1, 0), (s + 0.1, ln), (s, ln)], [(s + 0.1, 0), (s + 0.2, 0), (s + 0.2, ln), (s + 0.1, ln)], [(s + 0.2, 0), (s + 0.3, 0), (s + 0.3, ln), (s + 0.2, ln)], None]
        g = B.rs.uniform(0.84, 1.14)
        C_ += [tuple(c * g for c in col)] * 4
        if ante > 0:
            o = len(V)
            z = np.array((0.0, 0.0, 1.0))
            V += [tuple(a - e * w * 0.55), tuple(a + e * w * 0.55), tuple(a + e * w * 0.62 + z * ante * 0.6), tuple(a + z * ante), tuple(a - e * w * 0.62 + z * ante * 0.6)]
            F.append([o, o + 1, o + 2, o + 3, o + 4])
            U.append(None)
            C_.append(ante_col or col)
    if F:
        B.add(V, F, U, bid, kind=kind, col=C_, top=0.0)


def ridge(B, p, q, bid, col, r=0.17, kind=LR.TILES):
    E.bars(B, [(p, q)], 2 * r, bid, kind, tuple(c * 0.9 for c in col))


def rake(B, at, w2, hp, prof, bid, kind, col, over=0.0, ends=0.0):
    """a profile [(out, up), ...] along both slopes of a gable: its foot at z 0 and half width w2, its point hp higher; out is toward the front"""
    ca = w2 / math.hypot(w2, hp)
    for sg in (-1, 1):
        V, F, U = [], [], []
        for (o, q) in prof:
            zl = -over * hp / w2 + q / ca
            V += [at.p(sg * (w2 + over), -o, zl), at.p(0.0, -o, hp + q / ca)]
        ln = math.hypot(w2, hp)
        v = 0.0
        for i in range(len(prof) - 1):
            dv = math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1])
            F.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2])
            U.append([(0, v), (ln, v), (ln, v + dv), (0, v + dv)])
            v += dv
        F.append([2 * i for i in range(len(prof))])
        U.append(None)
        B.add(V, F, U, bid, kind=kind, col=col, top=0.0)


def pediment(H, at, w, hp, h, bid=0.0, col=PALE, field=None, figures=0, order='corinthian', depth=0.5, fig_col=PALE, akro=None, akro_k=1.0, back=False, rich=2, kind=None):
    """a gable: the triangular field set back, the cornice up its two slopes, figures in the field, ornaments on its three corners. at: the middle of
    the cornice's line, on the horizontal cornice's top; w: between the architrave's ends; h: the entablature's height below (its cornice gives the
    rake's size)"""
    kind = MARBLE if kind is None else kind
    w2 = w / 2.0
    c = 0.40 * h
    out = (0.42 if order == 'doric' else 0.60) * h
    pr = [(-depth, 0.0), (0.05 * h, 0.0), (0.06 * h, 0.10 * c), (0.17 * h, 0.30 * c), (0.17 * h, 0.42 * c), (out * 0.83, 0.44 * c), (out * 0.83, 0.66 * c), (out * 0.90, 0.70 * c), (out, 0.96 * c), (out, 1.0 * c), (-depth, 1.0 * c)]
    rake(B=H.B, at=at, w2=w2 + out, hp=hp, prof=pr, bid=bid, kind=kind, col=col)
    f = field if field is not None else tuple(x * 0.88 for x in col)
    hf = hp * w2 / (w2 + out)
    H.B.add([at.p(-w2 - out, 0.28 * h, 0.0), at.p(w2 + out, 0.28 * h, 0.0), at.p(0.0, 0.28 * h, hp)], [[0, 1, 2]], None, bid, kind=kind, col=f, top=0.0)
    if back:
        return
    if rich > 1:
        ca = w2 / math.hypot(w2, hf)
        st = 0.115 * h if order != 'doric' else 0.33 * h
        n = int((w2 + out) / st)
        sl = hp / (w2 + out)
        segs = []
        for sg in (-1, 1):
            for k in range(1, n):
                a = sg * (w2 + out) * (1.0 - k / n)
                z = hp - abs(a) * sl + 0.20 * c / ca
                segs.append((at.p(a, -0.06 * h, z), at.p(a, -(0.14 if order != 'doric' else 0.30) * h, z)))
        E.bars(H.B, segs, 0.068 * h if order != 'doric' else 0.10 * h, bid, kind, tuple(x * 0.97 for x in col))
        if order == 'corinthian':
            n = int((w2 + out) / (0.30 * h))
            segs = []
            for sg in (-1, 1):
                for k in range(1, n):
                    a = sg * (w2 + out) * (1.0 - k / n)
                    segs.append((at.p(a, -0.16 * h, hp - abs(a) * sl + 0.38 * c / ca), at.p(a, -0.46 * h, hp - abs(a) * sl + 0.38 * c / ca)))
            E.bars(H.B, segs, 0.10 * h, bid, kind, tuple(x * 0.97 for x in col))
    if figures:
        r = H.rnd
        for k in range(-figures, figures + 1):
            a = k * (w2 * 0.86) / (figures + 0.5) if figures else 0.0
            room = (hf * (1.0 - abs(a) / w2)) * 0.90
            if room < 0.5:
                continue
            tall = min(room, hf * 0.86)
            stamp(carver(H), figure(r.randrange(8)), at.sub(a, 0.05 * h, 0.02, r.uniform(-0.5, 0.5)), tall, bid, fig_col, kd=min(tall, 0.62 * hf), kind=kind)
            if k:                                                 # a lower figure beside it, kneeling or seated
                a2 = a + 0.42 * (w2 * 0.86) / (figures + 0.5)
                room = (hf * (1.0 - abs(a2) / w2)) * 0.62
                if room > 0.5:
                    stamp(carver(H), figure(r.randrange(8)), at.sub(a2, 0.02 * h, 0.0, r.uniform(-0.9, 0.9)), room * 1.15, bid, fig_col, kd=room * 1.3, kz=room, kind=kind)
    if akro:
        for (a, z, s) in ((0.0, hp + c * 1.05, 1.25), (-(w2 + out * 0.8), c * 1.1, 0.85), (w2 + out * 0.8, c * 1.1, 0.85)):
            q = at.sub(a, 0.0, z)
            E.slab(H.B, q, -0.42 * akro_k * s, 0.42 * akro_k * s, -0.42 * akro_k * s, 0.42 * akro_k * s, -c * 0.6, 0.16, bid, kind, col)
            if akro == 'palm':
                palmette(H.B, q.sub(0, 0, 0.14), 1.55 * akro_k * s, bid)
            else:
                stamp(carver(H), figure(H.rnd.randrange(8)), q.sub(0, 0, 0.14), 2.5 * akro_k * s, bid, LR.srgb(1, 1, 1), kind=akro)


def palmette(B, at, h, bid=0.0, kind=LR.GILT, col=GOLD_P):
    """a fan of leaves, as stood on the corners of a temple's roof"""
    V, F = [], []
    for k in range(-4, 5):
        a = k * 0.33
        ln = h * (1.0 - 0.085 * abs(k))
        ux, uz = math.sin(a), math.cos(a)
        w = h * 0.075
        o = len(V)
        for (t, q) in ((0.10, 0.4), (0.55, 1.0), (0.86, 1.2), (1.0, 0.15)):
            b = -0.10 * h * math.sin(t * 2.6) + 0.10 * h * t * t
            V += [at.p(ux * ln * t - uz * w * q, b + 0.035 * h, uz * ln * t + ux * w * q + 0.05 * h), at.p(ux * ln * t, b - 0.035 * h, uz * ln * t + 0.05 * h), at.p(ux * ln * t + uz * w * q, b + 0.035 * h, uz * ln * t - ux * w * q + 0.05 * h)]
        F += [[o + 3 * i + j, o + 3 * i + j + 1, o + 3 * i + j + 4, o + 3 * i + j + 3] for i in range(3) for j in range(2)]
    B.add(V, F, None, bid, kind=kind, col=col, top=0.0)
    E.slab(B, at, -h * 0.30, h * 0.30, -h * 0.07, h * 0.07, 0.0, h * 0.14, bid, kind, col)


# ---------------------------------------------------------------------------------------------------------------------
# figures
_FIG = {}


def _tube(R, pts, rad, seg=7, col=(1.0, 1.0, 1.0)):
    V, F = [], []
    P = [np.asarray(p, float) for p in pts]
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        t /= max(np.linalg.norm(t), 1e-9)
        h = np.array((1.0, 0.0, 0.0)) if abs(t[2]) > 0.8 else np.array((0.0, 0.0, 1.0))
        a = np.cross(t, h)
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        for k in range(seg):
            q = 2 * math.pi * k / seg
            V.append(tuple(p + rad[i] * (math.cos(q) * a + math.sin(q) * b)))
    for i in range(len(P) - 1):
        for k in range(seg):
            F.append([i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k])
    F += [list(range(seg)), [(len(P) - 1) * seg + k for k in range(seg)]]
    R.add(V, F, None, 0.0, col=col, top=0.0)


def figure(k, fine=True):
    """a standing figure, one unit tall, in long folds of cloth, looking to -d; k: which one (its stance, its arms, what it holds)"""
    key = (k % 8, fine)
    if key in _FIG:
        return _FIG[key]
    rs = random.Random(311 + 17 * (k % 8))
    R = rec()
    sway = 1 if k % 2 else -1
    seg = 26 if fine else 10
    woman = k % 8 in (4, 6)
    zz = [0.0, 0.05, 0.14, 0.26, 0.38, 0.48, 0.56, 0.62, 0.69, 0.755, 0.795, 0.815] if fine else [0.0, 0.14, 0.38, 0.52, 0.62, 0.755, 0.815]
    prof = lambda z: (np.interp(z, (0.0, 0.05, 0.26, 0.48, 0.60, 0.72, 0.775, 0.80, 0.815), (0.118, 0.112, 0.104, 0.120, 0.096, 0.124, 0.128, 0.100, 0.040)),
                      np.interp(z, (0.0, 0.05, 0.26, 0.48, 0.60, 0.72, 0.775, 0.80, 0.815), (0.098, 0.090, 0.082, 0.090, 0.074, 0.086, 0.078, 0.062, 0.036)))
    nf = rs.choice((8, 9, 11))
    ph = rs.uniform(0, 6)
    V, F = [], []
    for z in zz:
        a, b = prof(z)
        if woman:
            a *= 0.93
        cx = sway * 0.022 * math.sin(math.pi * min(z / 0.62, 1.0)) - sway * 0.010 * max(z - 0.62, 0) / 0.2
        cy = -0.018 * math.sin(math.pi * min(z / 0.5, 1.0)) * (1.0 if z < 0.5 else 0.3)
        A = 0.115 * max(1.0 - z / 0.66, 0.0) + 0.035
        for j in range(seg):
            q = 2 * math.pi * j / seg
            fold = 1.0 + A * math.cos(nf * q + ph + 2.6 * z + 0.7 * math.sin(3 * q))
            knee = 1.0 + 0.13 * math.exp(-((z - 0.27) / 0.09) ** 2) * max(math.cos(q + math.pi / 2 - sway * 0.45), 0.0) ** 3      # the bent leg under the cloth
            V.append((cx + a * fold * knee * math.cos(q), cy + b * fold * knee * math.sin(q), z))
    for i in range(len(zz) - 1):
        for j in range(seg):
            F.append([i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j])
    R.add(V, F, None, 0.0, col=(1.0, 1.0, 1.0), top=0.0)
    E.slab(R, At(0, 0, 0), -0.14, 0.14, -0.12, 0.12, -0.02, 0.012, 0.0)
    # neck, head, hair
    s7 = 9 if fine else 6
    hx, hy = -sway * 0.006, -0.006
    prof_h = [(0.034, 0.800), (0.030, 0.835), (0.032, 0.852), (0.043, 0.862), (0.052, 0.885), (0.057, 0.920), (0.056, 0.950), (0.044, 0.980), (0.024, 0.995), (0.003, 1.0)]
    V, F = [], []
    for (r, z) in prof_h:
        for j in range(s7):
            q = 2 * math.pi * j / s7
            V.append((hx + r * 0.84 * math.cos(q), hy + r * 1.08 * math.sin(q) - ((0.010 if 0.90 < z < 0.93 else 0.004) if 0.86 < z < 0.95 and math.sin(q) < -0.8 else 0.0), z))
    for i in range(len(prof_h) - 1):
        for j in range(s7):
            F.append([i * s7 + j, i * s7 + (j + 1) % s7, (i + 1) * s7 + (j + 1) % s7, (i + 1) * s7 + j])
    R.add(V, F, None, 0.0, col=(0.98, 0.98, 0.98), top=0.0)
    if woman:
        _tube(R, [(hx, hy + 0.050, 0.955), (hx, hy + 0.075, 0.930), (hx, hy + 0.055, 0.905)], [0.018, 0.026, 0.016], 6)
    # the cloak: from the right hip, across the breast, over the left shoulder and down
    n = 9 if fine else 5
    C_ = []
    for i in range(n + 1):
        t = i / n
        q = math.radians(-20 - 205 * t) if sway > 0 else math.radians(200 + 205 * t)
        z = 0.50 + 0.27 * t
        a, b = prof(z)
        C_.append(((a * 1.10) * math.cos(q), (b * 1.18) * math.sin(q), z + 0.012 * math.sin(t * 9)))
    _tube(R, C_, [0.022 + 0.012 * math.sin(math.pi * i / n) for i in range(n + 1)], 6)
    sh = -sway * 0.112                                              # the shoulder it falls from
    _tube(R, [(sh, -0.045, 0.785), (sh * 1.08, -0.070, 0.66), (sh * 1.02, -0.085, 0.48), (sh * 0.94, -0.080, 0.30)], [0.026, 0.030, 0.032, 0.018], 6)
    # the arms
    arm = lambda sg, el, hd: _tube(R, [(sg * 0.108, 0.0, 0.775), (sg * 0.128, 0.004, 0.735), el, tuple((np.asarray(el) * 0.35 + np.asarray(hd) * 0.65)), hd], [0.030, 0.031, 0.025, 0.020, 0.013], 7 if fine else 5)
    pose = k % 8
    if pose == 0:                                                   # a scroll in one hand
        arm(1, (0.155, -0.02, 0.61), (0.105, -0.145, 0.58))
        arm(-1, (-0.150, 0.01, 0.60), (-0.130, -0.03, 0.46))
        _tube(R, [(0.06, -0.150, 0.585), (0.15, -0.150, 0.585)], [0.014, 0.014], 6)
    elif pose == 1:                                                 # an arm raised on a long staff
        arm(1, (0.215, -0.02, 0.72), (0.255, -0.06, 0.86))
        arm(-1, (-0.155, 0.0, 0.60), (-0.085, -0.115, 0.55))
        _tube(R, [(0.257, -0.062, 0.0), (0.257, -0.062, 1.16), (0.257, -0.062, 1.22)], [0.0085, 0.0085, 0.016], 5)
    elif pose == 2:                                                 # an orator's open hand
        arm(1, (0.200, -0.055, 0.665), (0.290, -0.170, 0.740))
        arm(-1, (-0.150, 0.0, 0.60), (-0.075, -0.115, 0.56))
    elif pose == 3:                                                 # both hands low
        arm(1, (0.150, 0.0, 0.60), (0.140, -0.050, 0.45))
        arm(-1, (-0.158, -0.015, 0.62), (-0.110, -0.135, 0.60))
    elif pose == 4:                                                 # a wreath held out
        arm(1, (0.180, -0.05, 0.665), (0.215, -0.185, 0.730))
        arm(-1, (-0.140, 0.0, 0.60), (-0.120, -0.045, 0.47))
        _tube(R, [(0.215 + 0.045 * math.cos(q), -0.185, 0.775 + 0.045 * math.sin(q)) for q in np.linspace(0, 6.28, 9)], [0.009] * 9, 5)
    elif pose == 5:                                                 # a horn of plenty
        arm(1, (0.150, 0.0, 0.60), (0.130, -0.06, 0.47))
        arm(-1, (-0.160, -0.02, 0.62), (-0.110, -0.120, 0.63))
        _tube(R, [(-0.105, -0.115, 0.56), (-0.115, -0.120, 0.68), (-0.135, -0.100, 0.80), (-0.150, -0.080, 0.87)], [0.008, 0.022, 0.036, 0.050], 7)
    elif pose == 6:                                                 # a jar on her hip
        arm(1, (0.165, 0.02, 0.63), (0.135, -0.065, 0.56))
        arm(-1, (-0.170, 0.0, 0.68), (-0.095, -0.080, 0.80))
    else:                                                           # a shield at rest and a spear
        arm(1, (0.180, 0.0, 0.64), (0.225, -0.075, 0.66))
        arm(-1, (-0.155, 0.0, 0.60), (-0.170, -0.045, 0.42))
        _tube(R, [(0.228, -0.080, 0.0), (0.228, -0.080, 1.10), (0.228, -0.080, 1.17)], [0.0085, 0.0085, 0.017], 5)
        V = [(-0.185 + 0.012 * 0, -0.055 + 0.115 * math.cos(q), 0.20 + 0.19 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 15)[:-1]] + [(-0.215, -0.055, 0.20)]
        R.add(V, [[i, (i + 1) % 14, 14] for i in range(14)], None, 0.0, top=0.0)
    _FIG[key] = R
    return R


def carver(H):
    """where figures go: a mesh of their own, smoothly shaded, if the hands have one (H.F)"""
    return getattr(H, 'F', None) or H.B


def smooth(ob):
    if ob is not None:
        ob.data.polygons.foreach_set('use_smooth', np.ones(len(ob.data.polygons), dtype=bool))
    return ob


CLOTHS = [(S(0.86, 0.82, 0.73), 6), (S(0.80, 0.74, 0.62), 4), (S(0.70, 0.52, 0.30), 2), (S(0.62, 0.30, 0.20), 2), (S(0.36, 0.42, 0.40), 1.5), (S(0.74, 0.62, 0.42), 2), (S(0.42, 0.30, 0.22), 1.5), (S(0.40, 0.45, 0.47), 0.8)]
SKINS = [S(0.72, 0.53, 0.40), S(0.60, 0.42, 0.30), S(0.46, 0.31, 0.22), S(0.78, 0.60, 0.47)]
_PERS = {}


def _walker(k):
    """a man of the town in a short belted tunic, one unit tall, in mid-stride: (tunic, cloak, skin, hair) as four shapes"""
    rs = random.Random(77 + k)
    cl, ck, sk, hr = rec(LR.CLOTH), rec(LR.CLOTH), rec(LR.PLASTER), rec(LR.PLASTER)
    st = rs.uniform(0.02, 0.12) * (1 if k % 2 else -1)                # the length of the stride
    for sg in (-1, 1):
        y = sg * st
        _tube(sk, [(sg * 0.042, 0.4 * y, 0.40), (sg * 0.044, 0.55 * y - 0.012, 0.27), (sg * 0.044, y, 0.045)], [0.038, 0.030, 0.019], 6)
        _tube(ck, [(sg * 0.044, y + 0.022, 0.022), (sg * 0.046, y - 0.065, 0.012)], [0.020, 0.016], 5, (0.18, 0.11, 0.07))
    seg = 12
    zz = (0.30, 0.38, 0.50, 0.575, 0.66, 0.755, 0.800, 0.818)
    A = (0.098, 0.096, 0.094, 0.078, 0.100, 0.112, 0.080, 0.036)
    D = (0.082, 0.078, 0.070, 0.060, 0.070, 0.066, 0.050, 0.034)
    V = [(a * (1 + (0.09 * math.cos(6 * q + k) if z < 0.55 else 0.0)) * math.cos(q), d * (1 + (0.09 * math.cos(6 * q + k) if z < 0.55 else 0.0)) * math.sin(q), z) for z, a, d in zip(zz, A, D) for q in [2 * math.pi * j / seg for j in range(seg)]]
    cl.add(V, [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(len(zz) - 1) for j in range(seg)], None, 0.0, col=(1.0, 1.0, 1.0))
    pose = k % 4
    arms = (((1, (0.150, -0.02, 0.62), (0.125, -0.10, 0.52)), (-1, (-0.145, 0.03, 0.62), (-0.135, 0.02, 0.48))), ((1, (0.165, -0.03, 0.66), (0.215, -0.13, 0.72)), (-1, (-0.145, 0.0, 0.61), (-0.120, -0.06, 0.50))),
            ((1, (0.150, 0.02, 0.62), (0.100, -0.10, 0.63)), (-1, (-0.150, 0.0, 0.62), (-0.095, -0.11, 0.60))), ((1, (0.170, 0.02, 0.66), (0.130, -0.03, 0.80)), (-1, (-0.145, 0.03, 0.62), (-0.140, 0.05, 0.48))))[pose]
    for (sg, el, hd) in arms:
        _tube(cl, [(sg * 0.090, 0.0, 0.782), (sg * 0.128, 0.0, 0.71)], [0.034, 0.036], 6)
        _tube(sk, [(sg * 0.122, 0.0, 0.725), el, hd], [0.024, 0.021, 0.014], 5)
    if pose == 3:                                                 # a jar on the shoulder
        _tube(ck, [(0.095, 0.01, 0.82), (0.095, 0.01, 0.87), (0.095, 0.01, 0.95), (0.095, 0.01, 0.99)], [0.020, 0.052, 0.050, 0.026], 7, (0.45, 0.24, 0.14))
    elif k % 3 == 0:                                              # a cloak down the back
        _tube(ck, [(-0.05, 0.035, 0.80), (-0.04, 0.075, 0.66), (-0.03, 0.090, 0.45), (-0.03, 0.095, 0.26)], [0.050, 0.075, 0.085, 0.080], 7)
    V, F = [], []
    pr = [(0.030, 0.805), (0.029, 0.850), (0.045, 0.868), (0.053, 0.900), (0.054, 0.930), (0.050, 0.958), (0.034, 0.984), (0.004, 0.995)]
    for (r, z) in pr:
        for j in range(8):
            q = 2 * math.pi * j / 8
            V.append((r * 0.86 * math.cos(q), r * 1.04 * math.sin(q) - 0.004, z))
    for i in range(len(pr) - 1):
        for j in range(8):
            f = [i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j]
            m = np.mean([V[x] for x in f], 0)
            (hr if m[2] > 0.962 or (m[1] > 0.008 and m[2] > 0.875) else sk).add([V[x] for x in f], [[0, 1, 2, 3]], None, 0.0)
    return [cl, ck, sk, hr]


def person(H, at, h=1.7, k=None, bid=None):
    """one of the people of the town: in a toga or a long dress, or in a short tunic, walking"""
    r = H.rnd
    k = (r.choice((0, 2, 3, 4, 6)) if r.random() < 0.42 else 10 + r.randrange(12)) if k is None else k
    if k >= 10 and k not in _PERS:
        _PERS[k] = _walker(k - 10)
    if k not in _PERS:                                            # the figure's parts by colour: its cloth, its cloak, its skin, its hair
        R = figure(k, False)
        V = np.concatenate(R.v)
        parts = [rec(LR.CLOTH), rec(LR.CLOTH), rec(LR.PLASTER), rec(LR.PLASTER)]
        z = np.array([V[f].mean(0) for f in R.f])
        for f, m in zip(R.f, z):
            q = 0
            if m[2] > 0.835:
                q = 3 if (m[2] > 0.972 or (m[1] > 0.010 and m[2] > 0.88)) else 2
            elif math.hypot(m[0], m[1]) > 0.135 and m[2] > 0.42:
                q = 2
            elif 0.48 < m[2] < 0.79 and math.hypot(m[0] / 0.135, m[1] / 0.10) > 1.0:
                q = 1
            parts[q].add([tuple(V[i]) for i in f], [list(range(len(f)))], None, 0.0)
        _PERS[k] = parts
    c = r.choices([q[0] for q in CLOTHS], [q[1] for q in CLOTHS])[0]
    c2 = r.choices([q[0] for q in CLOTHS], [q[1] for q in CLOTHS])[0] if r.random() < 0.55 else tuple(v * 0.9 for v in c)
    hair = r.choice(((0.030, 0.020, 0.014), (0.05, 0.034, 0.022), (0.30, 0.28, 0.26), (0.10, 0.06, 0.03)))
    h *= r.uniform(0.94, 1.05)
    for R, col in zip(_PERS[k], (c, c2, r.choice(SKINS), hair)):
        if R.v:
            stamp(carver(H), R, at, h, r.random() if bid is None else bid, col)


def crowd(H, spots, z_of):
    """people in twos and threes and alone: spots [(x, y, spread, how many), ...]"""
    r = H.rnd
    for (x, y, sp, n) in spots:
        i = 0
        while i < n:
            m = min(r.choice((1, 1, 2, 2, 3, 4)), n - i)
            cx, cy = x + r.uniform(-sp, sp), y + r.uniform(-sp, sp) * 0.7
            for j in range(m):
                a = 2 * math.pi * j / m + r.uniform(-0.4, 0.4)
                rr = 0.0 if m == 1 else r.uniform(0.55, 0.95)
                px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
                # those who stand together face each other; one alone walks along
                person(H, At(px, py, z_of(px, py), a - math.pi / 2 + r.uniform(-0.3, 0.3) if m > 1 else r.uniform(0, 6.28)))
            i += m


def pedestal(B, at, w, h, bid=0.0, kind=None, col=PALE, d=None):
    """a statue's block: base, die and cap (at: the middle of its front's foot... its own middle)"""
    d2, w2 = (d or w) / 2.0, w / 2.0
    kind = MARBLE if kind is None else kind
    P = [at.p(-w2, -d2)[:2], at.p(w2, -d2)[:2], at.p(w2, d2)[:2], at.p(-w2, d2)[:2]]
    u = min(w * 0.09, h * 0.10)
    pr = [(2.2 * u, 0.0), (2.2 * u, 1.6 * u), (1.5 * u, 1.9 * u), (0.5 * u, 2.7 * u), (0.0, 2.9 * u), (0.0, h - 2.2 * u), (0.6 * u, h - 1.9 * u), (1.6 * u, h - 1.3 * u), (1.6 * u, h - 0.5 * u), (1.2 * u, h)]
    mould(B, P, [(0.0, -1.5)] + pr, True, at.z, bid, kind, col)
    E.slab(B, at, -w2 - 1.2 * u, w2 + 1.2 * u, -d2 - 1.2 * u, d2 + 1.2 * u, h - 0.02, h, bid, kind, col)


def statue(H, at, h, ped=(1.2, 1.6), k=None, kind=BRONZE, col=DARKB, pcol=PALE, fine=True, bid=None):
    """a statue on its block; at.yaw turns it"""
    r = H.rnd
    bid = r.random() if bid is None else bid
    if ped:
        pedestal(H.B, at, ped[0], ped[1], bid, None, pcol)
    stamp(carver(H), figure(r.randrange(8) if k is None else k, fine), at.sub(0, 0, ped[1] if ped else 0.0), h, bid, (1.0, 1.0, 1.0) if kind == LR.GILT else col, kind=kind)


# ---------------------------------------------------------------------------------------------------------------------
# letters
_FONT = [None]


def letters(B, at, lines, w, h, kind=LR.GILT, col=GOLD_P, bid=0.0, proud=0.05, gap=0.42):
    """lines of Roman capitals within w by h (at: the lower left of the panel's face), each line centred. LAND_FONT: the letter's file"""
    path = os.environ.get('LAND_FONT', '')
    if not path or not os.path.exists(path):
        return
    if _FONT[0] is None:
        _FONT[0] = bpy.data.fonts.load(path)
    n = len(lines)
    lh = h / (n + (n - 1) * gap)
    for i, tx in enumerate(lines):
        cu = bpy.data.curves.new('t', 'FONT')
        cu.body, cu.font, cu.size, cu.resolution_u = tx, _FONT[0], 1.0, 2
        ob = bpy.data.objects.new('t', cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        F = [list(p.vertices) for p in me.polygons]
        if len(co):
            x0, x1, y0, y1 = co[:, 0].min(), co[:, 0].max(), 0.0, 0.70
            k = min(lh / (y1 - y0), w / max(x1 - x0, 1e-6))
            kx = min(k * 1.10, w / max(x1 - x0, 1e-6))
            a0 = (w - (x1 - x0) * kx) / 2.0
            z0 = h - (i + 1) * lh - i * gap * lh + (lh - k * 0.70) / 2.0
            B.add([at.p(a0 + (p[0] - x0) * kx, -proud, z0 + p[1] * k) for p in co], F, None, bid, kind=kind, col=col, top=0.0)
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)


# ---------------------------------------------------------------------------------------------------------------------
# stairs and temples
def stairs(B, at, w, z1, n, tread=0.34, bid=0.0, kind=None, col=TRAV, cheeks=0.0, cheek_h=None, sink=1.0):
    """a flight up to d = 0 at height z1, n steps, w wide, its foot at d = -n * tread; cheeks: the width of the walls on its two sides"""
    kind = MARBLE if kind is None else kind
    rs = z1 / n
    T.boxes(B, at, [(-w / 2, w / 2, -(n - k) * tread, 0.4, k * rs - (sink if k == 0 else 0.02), (k + 1) * rs) for k in range(n)], bid, kind, col)
    if cheeks:
        for sg in (-1, 1):
            a0, a1 = sorted((sg * w / 2, sg * (w / 2 + cheeks)))
            E.slab(B, at, a0, a1, -n * tread - 0.3, 0.4, -sink, (cheek_h or z1) - 0.12, bid, kind, col)
            E.slab(B, at, a0 - 0.10, a1 + 0.10, -n * tread - 0.42, 0.4, (cheek_h or z1) - 0.22, cheek_h or z1, bid, kind, tuple(c * 1.05 for c in col))


def temple(H, at, nf, ia, order, hc, ratio, sides=None, porch=2, cella=None, podium=3.5, steps=None, stair=None, col=PALE, shaft=None, flutes=None, base_col=None, roof=None, pitch=0.42,
           he=None, field=None, figures=3, fig_col=PALE, akro='palm', akro_k=1.0, akro_kind=None, door=None, fine=True, paint=0.4, rich=2, lamps=True, wall_col=None, ribs=0.85, frieze=None, hall=0.0, roof_kind=LR.TILES,
           gilt_caps=False, sink=6.0, back=False, wide=None, bid=None):
    """a temple. at: the middle of its front columns' line, on its floor; nf columns across its front, ia apart (wide: the middle gap); hc: the columns'
    height, ratio: height over foot radius. sides: how many columns down each side, the corner ones counted (None: a porch only, `porch` rows deep). cella:
    (width, depth, set back from the front line). podium: the floor's height over the ground: a moulded podium with a front stair (steps None), or `steps` low steps
    all round. Returns the height of its ridge over its floor"""
    B, r = H.B, H.rnd
    bid = r.random() if bid is None else bid
    kind0, col0 = B.cur['kind'], B.cur['col']
    B.cur.update(kind=MARBLE, col=col, open=None)
    rad = hc / ratio
    wide = wide or ia
    xs = [0.0]
    for i in range(1, nf):
        xs.append(xs[-1] + (wide if (nf % 2 == 0 and i == nf // 2) else ia))
    xs = [x - xs[-1] / 2.0 for x in xs]
    W2 = xs[-1]
    ds = [i * ia for i in range(sides if sides else porch)]
    cw, cd, c0 = cella if cella else (2 * W2 - 2 * ia, ds[-1] - 3 * ia, 2 * ia)
    if sides:
        body = ds[-1]
        hw = W2
    else:
        body = c0 + cd
        hw = max(W2, cw / 2.0)
    base_col = base_col or col
    shaft = shaft or (1.0, 1.0, 1.0)
    cap = (1.0, 1.0, 1.0)
    # the ground it stands on
    m = rad * 1.9
    if steps:
        k, sh = steps, podium / steps
        tr = sh * 1.25
        T.boxes(B, at, [(-hw - m - (k - 1 - i) * tr, hw + m + (k - 1 - i) * tr, -m - (k - 1 - i) * tr, body + m + (k - 1 - i) * tr, -podium + i * sh - (sink if i == 0 else 0.02), -podium + (i + 1) * sh) for i in range(k)], bid, MARBLE, base_col)
    else:
        P = [at.p(a, d)[:2] for a, d in ((-hw - m, -m), (hw + m, -m), (hw + m, body + m), (-hw - m, body + m))]
        u = min(podium * 0.13, 0.62)
        pr = [(1.0 * u, -podium - sink), (1.0 * u, -podium + 0.9 * u), (0.75 * u, -podium + 1.15 * u), (0.45 * u, -podium + 1.7 * u), (0.1 * u, -podium + 1.95 * u), (0.0, -podium + 2.0 * u), (0.0, -1.5 * u), (0.12 * u, -1.4 * u), (0.55 * u, -0.85 * u),
              (0.55 * u, -0.25 * u), (0.42 * u, 0.0)]
        mould(B, P, pr, True, at.z, bid, MARBLE, base_col)
        E.slab(B, at, -hw - m, hw + m, -m, body + m, -0.05, 0.0, bid, MARBLE, base_col)
        n = max(5, int(podium / 0.215))
        sw, ch = stair if stair else (2 * W2 - ia * 0.6, 1.7)
        stairs(B, at.sub(0, -m, -podium), sw, podium, n, 0.33, bid, MARBLE, base_col, ch, podium - 0.02)
    # the columns
    pts = [(x, 0.0) for x in xs]
    if sides:
        pts += [(sg * W2, d) for d in ds[1:-1] for sg in (-1, 1)] + ([(x, ds[-1]) for x in xs])
    else:
        pts += [(sg * W2, d) for d in ds[1:] for sg in (-1, 1)]
        if nf >= 6 and porch >= 3:
            pts += [(x, ds[-1]) for x in xs[2:-2]]
    for (a, d) in pts:
        column(B, at.sub(a, d), rad, hc, order, col, flutes, fine, bid + 0.37 * r.random(), shaft, (1.35, 1.10, 0.62) if gilt_caps else cap, turn=0.0 if d in (0.0,) or not sides or order != 'ionic' else math.pi / 2)
    # its hall
    wc = wall_col or col
    rt = rad * (0.78 if order == 'doric' else 0.86)
    w2 = cw / 2.0
    f = at.sub(-w2, c0)
    dw, dh = door or (min(cw * 0.26, ia * 1.25), hc * 0.66)
    ops = [T.op(w2 - dw / 2, w2 + dw / 2, 0.015, dh, 0.0, 0.0, open_=True, frame=0.0, sill=False)]
    lit = H.lit > 0
    T.facade(B, f, cw, -0.02, hc, ops, bid, MARBLE, wc, 1.2, col, 1)
    # the door's marble frame, its two bronze leaves ajar, what shines within
    fw = dw * 0.11
    T.boxes(B, f, [(w2 - dw / 2 - fw, w2 - dw / 2, -0.10, 0.04, 0, dh), (w2 + dw / 2, w2 + dw / 2 + fw, -0.10, 0.04, 0, dh), (w2 - dw / 2 - fw, w2 + dw / 2 + fw, -0.10, 0.04, dh, dh + fw),
                   (w2 - dw / 2 - fw * 1.6, w2 + dw / 2 + fw * 1.6, -0.34, 0.04, dh + fw * 1.5, dh + fw * 2.1)], bid, MARBLE, tuple(c * 1.03 for c in col))
    for sg in (-1, 1):
        q = At(*f.p(w2 + sg * dw / 2, 0.9), f.yaw + (0.0 if sg < 0 else math.pi) + (0.95 if sg < 0 else -0.95))
        E.slab(B, q, 0.0, dw / 2, -0.06, 0.06, 0.0, dh - 0.05, bid, BRONZE, DARKB)
        T.boxes(B, q, [(dw * 0.06, dw * 0.44, -0.11, 0.11, dh * p0, dh * p1) for p0, p1 in ((0.05, 0.30), (0.35, 0.60), (0.65, 0.93))], bid, BRONZE, tuple(c * 1.3 for c in DARKB))
    if cd > 2.0:
        E.slab(B, at, -w2, -w2 + 0.9, c0 + 0.02, c0 + cd, -0.02, hc, bid, MARBLE, wc, top=[hc] * 6)
        E.slab(B, at, w2 - 0.9, w2, c0 + 0.02, c0 + cd, -0.02, hc, bid, MARBLE, wc, top=[hc] * 6)
        E.slab(B, at, -w2, w2, c0 + cd - 0.9, c0 + cd, -0.02, hc, bid, MARBLE, wc)
        # the walls' corner pillars, and more along the sides where no columns stand before them
        if order != 'doric':
            for a in (-w2 + rad, w2 - rad):
                pilaster(B, at.sub(a, c0), 2 * rad * 0.92, hc, order, 0.16, col, fine, bid)
            if not sides:
                n = max(2, int(round(cd / ia)))
                for sg in (-1, 1):
                    g = at.sub(sg * w2, c0 + (0.0 if sg > 0 else cd), 0.0, sg * math.pi / 2)
                    if not g.faces_eye(0.0):
                        continue
                    for i in range(n + 1):
                        t = rad + (cd - 2 * rad) * i / n
                        pilaster(B, g.sub(t, 0.0), 2 * rad * 0.92, hc, order, 0.16, col, fine, bid)
        # within: a figure on its base, before a dark wall
        E.slab(B, at, -w2 + 0.9, w2 - 0.9, c0 + cd - 1.3, c0 + cd - 0.9, 0, hc, bid, LR.PLASTER, tuple(0.45 * c for c in RED))
        g = at.sub(0.0, c0 + cd - 3.2)
        pedestal(B, g, dw * 0.8, dh * 0.22, bid, None, col)
        stamp(carver(H), figure(5, fine), g.sub(0, 0, dh * 0.22), dh * 0.66, bid, (1.0, 1.0, 1.0), kind=LR.GILT)
    # what the columns carry
    he = he or hc * 0.24
    lp = [at.p(a, d)[:2] for a, d in ((-hw - rt, -rt), (hw + rt, -rt), (hw + rt, body + rt), (-hw - rt, body + rt))]
    if not sides and hw > W2 + 0.5:                              # a hall wider than its porch (the Concord): the porch's own beams, and the hall's
        lp = [at.p(a, d)[:2] for a, d in ((-W2 - rt, -rt), (W2 + rt, -rt), (W2 + rt, c0), (w2, c0), (w2, c0 + cd), (-w2, c0 + cd), (-w2, c0), (-W2 - rt, c0))]
    out = entablature(B, lp, at.z + hc, he, order, True, bid, col, max(1.0, 2 * rt), paint, rich)
    if frieze:
        letters(B, at.sub(-W2 * 0.94, -rt - 0.02, hc + he * 0.40), [frieze], 1.88 * W2, he * 0.185, LR.GILT, GOLD_P, bid, 0.03)
    E.slab(B, at, -hw, hw, 0.0, body, hc - 0.35, hc + he * 0.3, bid, LR.WOOD, (0.13, 0.09, 0.055))
    # the roof
    rc = roof or r.choice(TERRA)
    zt = hc + he
    pw = (W2 + rt)
    hp = (pw + out) * pitch
    if not sides and hw > W2 + 0.5:
        # the hall's own roof, its ridge across, and the porch's gable running into it
        hh = (cd / 2 + out) * pitch
        e = out
        q = lambda a, d, z: at.p(a, d, z)
        tiles(B, [q(-w2 - e, c0 - e, zt), q(w2 + e, c0 - e, zt), q(w2 + e, c0 + cd / 2, zt + hh), q(-w2 - e, c0 + cd / 2, zt + hh)], 0.2, bid, rc, ribs, (ribs * 0.30, ribs * 0.15), roof_kind)
        tiles(B, [q(w2 + e, c0 + cd + e, zt), q(-w2 - e, c0 + cd + e, zt), q(-w2 - e, c0 + cd / 2, zt + hh), q(w2 + e, c0 + cd / 2, zt + hh)], 0.2, bid, rc, ribs, (ribs * 0.30, ribs * 0.15), roof_kind)
        ridge(B, q(-w2 - e, c0 + cd / 2, zt + hh), q(w2 + e, c0 + cd / 2, zt + hh), bid, rc)
        for sg in (-1, 1):
            g = at.sub(sg * w2, c0 + cd / 2, zt, sg * math.pi / 2)
            B.add([g.p(-cd / 2 - e, 0.0, 0.0), g.p(cd / 2 + e, 0.0, 0.0), g.p(0.0, 0.0, hh)], [[0, 1, 2]], None, bid, kind=MARBLE, col=col, top=0.0)
            rake(B, g, cd / 2 + e, hh, [(0.0, 0.0), (e, 0.0), (e, 0.16 * he), (0.0, 0.20 * he)], bid, MARBLE, col)
        dback = c0 + cd / 2 * min(hp / hh, 1.0)
    else:
        dback = body
    q = lambda a, d, z: at.p(a, d, z)
    ex = pw + out
    zr = 0.20 * he if not back else 0.0
    zr = 0.40 * he                                                # the roof lies on the raking cornice's back
    za = zt + 0.02
    tiles(B, [q(-ex, dback + (out if sides or hw <= W2 + 0.5 else 0.0), za), q(-ex, -out * 0.55, za), q(0.0, -out * 0.55, za + hp + 0.36 * he), q(0.0, dback + (out if sides or hw <= W2 + 0.5 else 0.0), za + hp + 0.36 * he)], 0.16, bid, rc, ribs,
          (ribs * 0.30, ribs * 0.15), roof_kind, 0.42 if fine else 0.0, tuple(c * 1.1 for c in col))
    tiles(B, [q(ex, -out * 0.55, za), q(ex, dback + (out if sides or hw <= W2 + 0.5 else 0.0), za), q(0.0, dback + (out if sides or hw <= W2 + 0.5 else 0.0), za + hp + 0.36 * he), q(0.0, -out * 0.55, za + hp + 0.36 * he)], 0.16, bid, rc, ribs,
          (ribs * 0.30, ribs * 0.15), roof_kind, 0.42 if fine else 0.0, tuple(c * 1.1 for c in col))
    ridge(B, q(0.0, -out * 0.5, za + hp + 0.36 * he), q(0.0, dback, za + hp + 0.36 * he), bid, rc)
    pediment(H, at.sub(0.0, -rt, zt), 2 * pw, hp, he, bid, col, field, figures, order, 0.6, fig_col, akro_kind or akro, akro_k, rich=rich)
    if sides or hw <= W2 + 0.5:
        pediment(H, at.sub(0.0, body + rt, zt, math.pi), 2 * pw, hp, he, bid, col, field, 0, order, 0.6, fig_col, None, 1.0, True, 0)
    # lamplight: from within the door, and low between the columns
    if lamps:
        p = at.p(0.0, c0 + 3.0, dh * 0.55)
        H.lamp(p[0], p[1], p[2], 'cella', E.HONEY)
        for i in range(nf - 1):
            a = (xs[i] + xs[i + 1]) / 2.0
            if abs(a) < ia * 0.4 and nf > 4:
                continue
            p = at.p(a, max(0.9, c0 * 0.42), hc * 0.30)
            H.lamp(p[0], p[1], p[2], 'porch', E.GOLD if r.random() < 0.6 else E.HONEY)
        if sides:
            for sg in (-1, 1):
                g = at.sub(sg * W2, 0.0, 0.0, sg * math.pi / 2)
                if g.faces_eye(0.0):
                    for i in range(1, sides - 1, 2):
                        p = at.p(sg * (W2 - (W2 - w2) * 0.55), ds[i] + ia * 0.5, hc * 0.26)
                        H.lamp(p[0], p[1], p[2], 'aisle', E.GOLD if r.random() < 0.6 else E.HONEY)
    B.cur.update(kind=kind0, col=col0)
    return zt + hp + 0.4 * he


# ---------------------------------------------------------------------------------------------------------------------
# arcades, arches, blocks of the town
def arcade(H, at, n, bay, storeys, depth=7.0, kind=MARBLE, col=PALE, trim=None, back_col=None, roof=True, lamps=True, ends=(True, True), lit=0.4, statues=0.0, r=0.42, bid=None, fine=True, parapet=1.2, paint=0.2, steps=0):
    """a building's front in arched storeys, half columns between the arches (at: the left end of its front, on its floor). storeys: [(height, order), ...].
    Behind each arch a vaulted walk `depth` deep, and the hall's wall with its doors. ends: whether the walk's two ends show, open by an arch. Returns its height"""
    B, rd = H.B, H.rnd
    bid = rd.random() if bid is None else bid
    trim = trim or tuple(c * 1.03 for c in col)
    back_col = back_col or tuple(c * 0.86 for c in col)
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur.update(kind=kind, col=col, open=None)
    ln = n * bay
    z = 0.0
    if steps:
        T.boxes(B, at, [(-0.6 - (steps - 1 - i) * 0.36, ln + 0.6 + (steps - 1 - i) * 0.36, -1.1 - (steps - 1 - i) * 0.36, depth, -(steps - i) * 0.20 - (2.0 if i == 0 else 0.0), -(steps - 1 - i) * 0.20) for i in range(steps)], bid, MARBLE, TRAV)
    for s_, (h, order) in enumerate(storeys):
        he = h * 0.17
        hs = h - he
        w = bay * 0.62
        ha = hs * 0.86
        ops = [T.op((i + 0.5) * bay - w / 2, (i + 0.5) * bay + w / 2, 0.02 if s_ == 0 else 0.9, ha, w / 2, open_=True, frame=0.30, sill=False) for i in range(n)]
        f = at.sub(0.0, 0.0, z)
        T.facade(B, f, ln, 0.0, hs, ops, bid, kind, col, 1.15, trim, 1)
        for i in range(n + 1):
            a = min(max(i * bay, r * 0.6), ln - r * 0.6)
            column(B, f.sub(a, -0.10), r, hs, order, trim, None, fine, bid + 0.21 * rd.random())
        P = [at.p(-0.12, depth if ends[0] else 0.6)[:2], at.p(-0.12, -r * 0.9 - 0.10)[:2], at.p(ln + 0.12, -r * 0.9 - 0.10)[:2], at.p(ln + 0.12, depth if ends[1] else 0.6)[:2]]
        entablature(B, P, at.z + z + hs, he, 'doric' if order in ('tuscan', 'doric') else order, False, bid, trim, r * 0.9 + 0.3, paint, 1 if not fine else 2)
        if s_ > 0:                                                # a low rail in the upper arches
            it = [((i + 0.5) * bay - w / 2, (i + 0.5) * bay + w / 2, 0.25, 0.45, 0.82, 0.98) for i in range(n)]
            T.boxes(B, f, it, bid, kind, trim)
        # the walk behind: its floor, its ceiling, the hall's wall
        E.slab(B, f, 0.0, ln, 0.4, depth, -0.25, 0.0, bid, PAVE, TRAV)
        E.slab(B, f, 0.0, ln, 1.1, depth, hs - 0.35, hs, bid, LR.WOOD, (0.16, 0.11, 0.07))
        dr = []
        for i in range(n):
            if s_ == 0 and rd.random() < 0.62:
                q = rd.random() < lit
                dr.append(T.op((i + 0.5) * bay - 1.1, (i + 0.5) * bay + 1.1, 0.0, min(3.5, hs * 0.6), 0.0, rd.uniform(0.6, 1.2) if q else 0.0, rd.choice((E.GOLD, E.HONEY)), (1, 1), 0.2, sill=False, door=True))
        T.facade(B, f.sub(0.0, depth), ln, 0.0, hs, dr, bid, LR.PLASTER, tuple(c * 0.8 + 0.2 * q for c, q in zip(back_col, RED)), 0.3, trim, 1)
        for (on, a, yaw) in ((ends[0], 0.0, -math.pi / 2), (ends[1], ln, math.pi / 2)):
            if on:                                                # the end wall, with its own arch
                g = at.sub(a, depth if a == 0.0 else 0.0, z, yaw)
                wd = min(depth * 0.55, w)
                T.facade(B, g, depth, 0.0, hs, [T.op(depth / 2 - wd / 2, depth / 2 + wd / 2, 0.02, ha, wd / 2, open_=True, frame=0.30, sill=False)], bid, kind, col, 0.9, trim, 1)
        if lamps:
            for i in range(n):
                if s_ == 0 or rd.random() < 0.7:
                    p = at.p((i + 0.5) * bay, depth * 0.52, z + hs * 0.56)
                    H.lamp(p[0], p[1], p[2], 'arcade', E.GOLD if rd.random() < 0.6 else E.HONEY)
        z += h
    if parapet:
        E.slab(B, at, -0.1, ln + 0.1, -r * 0.6, 0.35, z, z + parapet, bid, kind, col)
        E.slab(B, at, -0.2, ln + 0.2, -r * 0.6 - 0.12, 0.47, z + parapet - 0.02, z + parapet + 0.22, bid, kind, trim)
        T.boxes(B, at, [(min(max(i * bay, 0.55), ln - 0.55) - 0.55, min(max(i * bay, 0.55), ln - 0.55) + 0.55, -r * 0.6 - 0.16, 0.45, z, z + parapet + 0.34) for i in range(n + 1)], bid, kind, trim)
        if statues:
            for i in range(n + 1):
                if rd.random() < statues:
                    q = at.sub(min(max(i * bay, 0.55), ln - 0.55), -0.05, z + parapet + 0.34)
                    kd_, cl = rd.choice(((MARBLE, PALE), (BRONZE, DARKB), (LR.GILT, (1.0, 1.0, 1.0))))
                    stamp(carver(H), figure(rd.randrange(8), fine), q, 2.7, bid, cl, kind=kd_)
        for (on, a) in ((ends[0], 0.0), (ends[1], ln)):
            if on:
                E.slab(B, at, a - 0.1 if a == 0 else a - 0.45, a + 0.45 if a == 0 else a + 0.1, 0.2, depth, z, z + parapet, bid, kind, col)
                E.slab(B, at, a - 0.2 if a == 0 else a - 0.55, a + 0.55 if a == 0 else a + 0.2, 0.2, depth, z + parapet - 0.02, z + parapet + 0.22, bid, kind, trim)
        z += parapet
    if roof:
        E.slab(B, at, 0.2, ln - 0.2, 0.3, depth + 0.3, z - 0.9, z - 0.5, bid, PAVE, TRAV)
    B.cur.update(kind=k0, col=c0)
    return z


def clerestory(H, at, w, l, h, pitch=0.40, kind=LR.STONE, col=TRAV, roof=None, n=None, bid=None, ribs=0.9, sink=1.0, lit=0.5):
    """a great hall's upper wall, a row of round-headed windows in it, under a long gabled roof whose ridge runs along l (at: the middle of its front, d along l)"""
    B, r = H.B, H.rnd
    bid = r.random() if bid is None else bid
    n = n or max(3, int(l / 5.4))
    rc = roof or r.choice(TERRA)
    for (f, ln, k) in ((at.sub(-w / 2, 0.0), w, max(3, int(w / 5.4))), (at.sub(w / 2, 0.0, 0.0, math.pi / 2), l, n), (at.sub(-w / 2, l, 0.0, -math.pi / 2), l, n)):
        b = ln / k
        ops = [T.op((i + 0.5) * b - b * 0.24, (i + 0.5) * b + b * 0.24, h * 0.24, h * 0.80, b * 0.24, r.uniform(0.5, 1.1) if r.random() < lit else 0.0, r.choice((E.GOLD, E.HONEY)), (3, 3), 0.22) for i in range(k)]
        T.facade(B, f, ln, -sink, h, ops, bid, kind, col, 0.5, None, 2)
        T.boxes(B, f, [(-0.2, ln + 0.2, -0.45, 0.1, h - 0.55, h)], bid, MARBLE, PALE)
    hp = (w / 2 + 0.8) * pitch
    q = at.p
    e = w / 2 + 0.8
    tiles(B, [q(-e, l + 0.8, h), q(-e, -0.8, h), q(0.0, -0.8, h + hp), q(0.0, l + 0.8, h + hp)], 0.2, bid, rc, ribs, (ribs * 0.30, ribs * 0.15))
    tiles(B, [q(e, -0.8, h), q(e, l + 0.8, h), q(0.0, l + 0.8, h + hp), q(0.0, -0.8, h + hp)], 0.2, bid, rc, ribs, (ribs * 0.30, ribs * 0.15))
    ridge(B, q(0, -0.8, h + hp), q(0, l + 0.8, h + hp), bid, rc, 0.2)
    B.add([q(-e, 0.0, h), q(e, 0.0, h), q(0.0, 0.0, h + hp)], [[0, 1, 2]], None, bid, kind=kind, col=col, top=0.0)
    rake(B, at.sub(0, 0, h), e, hp, [(0.0, 0.0), (0.55, 0.0), (0.62, 0.35), (0.0, 0.40)], bid, MARBLE, PALE)
    return h + hp


INS = [(LR.PLASTER, S(0.79, 0.68, 0.52), 5), (LR.PLASTER, S(0.76, 0.61, 0.46), 4), (LR.PLASTER, S(0.82, 0.75, 0.62), 5), (LR.PLASTER, S(0.70, 0.55, 0.44), 3), (LR.PLASTER, S(0.84, 0.79, 0.69), 4), (BRICK, S(0.74, 0.60, 0.50), 4),
       (BRICK, S(0.67, 0.54, 0.45), 3), (LR.PLASTER, S(0.62, 0.41, 0.33), 1.0), (LR.STONE, S(0.74, 0.67, 0.55), 2), (LR.PLASTER, S(0.72, 0.65, 0.53), 3)]
SHUTS = [S(0.36, 0.24, 0.16), S(0.30, 0.22, 0.17), S(0.28, 0.34, 0.33), S(0.42, 0.20, 0.15), S(0.44, 0.36, 0.26)]


def lit_share(H):
    return 0.6 * H.lit


def block(H, at, w, l, floors=3, shops=True, sink=6.0, roof='hip', pitch=0.40, bid=None, col=None, roof_col=None, balcony=0.3, detail=1, sides=(1, -1), lit=None, awning=0.35, walls=None, win=(0.85, 1.35), fh=3.1, ribs=0.55):
    """a house of the town, of one to five floors: shops below, rows of small deep windows with shutters above, wooden balconies here and there, a low
    roof of ribbed tiles (at: the middle of its front's foot). Returns its height"""
    B, r = H.B, H.rnd
    bid = r.random() if bid is None else bid
    k, c, _ = r.choices(walls or INS, [q[2] for q in (walls or INS)])[0]
    if col is not None:
        k, c = col
    g = r.uniform(0.88, 1.08)
    c = tuple(v * g for v in c)
    rc = roof_col or r.choice(TERRA)
    g = r.uniform(0.82, 1.14)
    rc = tuple(v * g for v in rc)
    sh = r.choice(SHUTS)
    h0 = fh * r.uniform(1.15, 1.30) if shops else fh
    h = h0 + fh * (floors - 1) + 0.35
    trim = tuple(min(v * 1.18 + 0.03, 0.95) for v in c)
    j_ = (0.10, 0.07, 0.045)
    loggia = floors > 1 and r.random() < 0.26                     # its top floor open, in a row of arches or posts

    def openings(ln, front):
        n = max(1, int(round(ln / r.uniform(2.5, 3.3))))
        b = ln / n
        ops = []
        for f_ in range(floors):
            z = 0.0 if f_ == 0 else h0 + (f_ - 1) * fh
            if loggia and front and f_ == floors - 1:
                k_ = max(2, int(round(ln / 1.9)))
                b_ = ln / k_
                for i in range(k_):
                    m = (i + 0.5) * b_
                    ops.append(T.op(m - b_ * 0.38, m + b_ * 0.38, z + 1.0, z + fh * 0.88, b_ * 0.30, open_=True, frame=0.0, sill=False))
                continue
            for i in range(n):
                m = (i + 0.5) * b
                if f_ == 0 and shops and front:
                    if r.random() < 0.72:
                        q, lc = H.glow(0.8)
                        a_ = r.random() < 0.35
                        w_ = min(b * 0.66, 2.5)
                        ops.append(T.op(m - w_ / 2, m + w_ / 2, 0.02, h0 * 0.74, w_ * 0.30 if a_ else 0.0, q * 1.1, lc, (1, 1), 0.12, sill=False, door=True, joinery=j_))
                    continue
                if r.random() < 0.16:
                    continue
                q, lc = H.glow(0.62)
                w_ = r.uniform(*win) * (0.8 if not front else 1.0)
                w_ = min(w_, b * 0.6)
                z0 = z + fh * 0.30
                ops.append(T.op(m - w_ / 2, m + w_ / 2, z0, z0 + min(w_ * r.uniform(1.25, 1.5), fh * 0.58), 0.0, q, lc, (2, 1), 0.0 if detail < 2 else 0.09, detail > 1, sh if r.random() < 0.55 else None, joinery=j_))
        return ops, n, b
    fr = at.sub(-w / 2, 0.0)
    ops, n, b = openings(w, True)
    T.facade(B, fr, w, -sink, h, ops, bid, k, c, 0.34, trim, detail)
    if loggia:                                                    # the room behind the open arches
        z_ = h0 + (floors - 2) * fh
        B.add([fr.p(0.1, 2.2, z_), fr.p(w - 0.1, 2.2, z_), fr.p(w - 0.1, 2.2, h), fr.p(0.1, 2.2, h)], [[0, 1, 2, 3]], None, bid, kind=LR.PLASTER, col=tuple(v * 0.55 for v in c), top=0.0)
        E.slab(B, fr, 0.1, w - 0.1, 0.3, 2.2, z_ + 0.05, z_ + 0.15, bid, LR.WOOD, j_)
        if r.random() < lit_share(H):
            p = fr.p(w * r.uniform(0.3, 0.7), 1.3, z_ + 2.0)
            H.lamp(p[0], p[1], p[2], 'window', E.HONEY)
    if shops:
        T.boxes(B, fr, [(-0.03, w + 0.03, -0.14, 0.02, h0 - 0.16, h0 + 0.06)], bid, k, trim)
        for i in range(n):
            if r.random() < awning:                                # a cloth over the shop
                m = (i + 0.5) * b
                w_, z_ = b * 0.42, h0 * 0.80
                cl = r.choice((S(0.78, 0.66, 0.46), S(0.72, 0.36, 0.24), S(0.84, 0.76, 0.60), S(0.70, 0.52, 0.26)))
                pts = [fr.p(m - w_, -0.02, z_), fr.p(m + w_, -0.02, z_), fr.p(m + w_, -1.7, z_ - 0.75), fr.p(m - w_, -1.7, z_ - 0.75)]
                B.add(pts + [fr.p(m + w_, -1.7, z_ - 1.0), fr.p(m - w_, -1.7, z_ - 1.0)], [[0, 1, 2, 3], [3, 2, 4, 5]], None, bid, kind=LR.CLOTH, col=cl, top=0.0)
                E.bars(B, [(fr.p(m + sg * w_, -1.7, z_ - 0.75), fr.p(m + sg * w_, -1.7, 0.0)) for sg in (-1, 1)], 0.07, bid, LR.WOOD, j_)
    for sg in sides:                                              # its two sides, where the eye sees them
        g_ = at.sub(sg * w / 2, 0.0 if sg > 0 else l, 0.0, sg * math.pi / 2)
        if g_.faces_eye(-0.02):
            o2, _, _ = openings(l, False)
            T.facade(B, g_, l, -sink, h, o2, bid, k, c, 0.34, trim, min(detail, 1))
        else:
            B.add([g_.p(0, 0, -sink), g_.p(l, 0, -sink), g_.p(l, 0, h), g_.p(0, 0, h)], [[0, 1, 2, 3]], None, bid, kind=k, col=c, top=h)
    g_ = at.sub(w / 2, l, 0.0, math.pi)
    B.add([g_.p(0, 0, -sink), g_.p(w, 0, -sink), g_.p(w, 0, h), g_.p(0, 0, h)], [[0, 1, 2, 3]], None, bid, kind=k, col=c, top=h)
    if floors > 2 and r.random() < balcony:                        # a wooden walk along an upper floor
        z = h0 + fh * r.randrange(0, floors - 2) + 0.02
        a0, a1 = (0.2, w - 0.2) if r.random() < 0.5 else (0.2, w * 0.55)
        E.slab(B, fr, a0, a1, -1.15, 0.0, z, z + 0.14, bid, LR.WOOD, j_)
        m = max(3, int((a1 - a0) / 0.55))
        E.bars(B, [(fr.p(a0 + (a1 - a0) * i / m, -1.08, z), fr.p(a0 + (a1 - a0) * i / m, -1.08, z + 1.0)) for i in range(m + 1)] + [(fr.p(a0, -1.08, z + 1.0), fr.p(a1, -1.08, z + 1.0))], 0.07, bid, LR.WOOD, j_)
        E.bars(B, [(fr.p(a0 + (a1 - a0) * i / 3, -1.0, z), fr.p(a0 + (a1 - a0) * i / 3, 0.0, z - 0.7)) for i in range(4)], 0.10, bid, LR.WOOD, j_)
    # the roof
    e = 0.55
    q = at.p
    w2 = w / 2 + e
    rib = (ribs * 0.36, ribs * 0.18)
    if roof == 'flat':
        T.boxes(B, at, [(-w / 2, w / 2, 0.0, 0.3, h, h + 0.8), (-w / 2, w / 2, l - 0.3, l, h, h + 0.8), (-w / 2, -w / 2 + 0.3, 0.3, l - 0.3, h, h + 0.79), (w / 2 - 0.3, w / 2, 0.3, l - 0.3, h, h + 0.79)], bid, k, c)
        E.slab(B, at, -w / 2, w / 2, 0.0, l, h - 0.1, h + 0.05, bid, PAVE, TRAV)
        return h + 0.8
    if roof == 'shed':
        hp = (l + 2 * e) * pitch * 0.7
        tiles(B, [q(-w2, -e, h - 0.05), q(w2, -e, h - 0.05), q(w2, l + e, h + hp), q(-w2, l + e, h + hp)], 0.16, bid, rc, ribs, rib)
        for sg in (-1, 1):
            B.add([q(sg * w / 2, 0, h), q(sg * w / 2, l, h), q(sg * w / 2, l, h + hp)], [[0, 1, 2]], None, bid, kind=k, col=c, top=0.0)
        return h + hp
    if w >= l:                                                    # the ridge along the front
        hp = (l / 2 + e) * pitch
        o = (l / 2 + e) if roof == 'hip' else 0.0
        o = min(o, w2 * 0.98)
        A, C2 = q(-w2 + o, l / 2, h + hp), q(w2 - o, l / 2, h + hp)
        tiles(B, [q(-w2, -e, h), q(w2, -e, h), C2, A], 0.16, bid, rc, ribs, rib)
        tiles(B, [q(w2, l + e, h), q(-w2, l + e, h), A, C2], 0.16, bid, rc, ribs, rib)
        ends = [([q(w2, -e, h), q(w2, l + e, h), C2, C2], 1), ([q(-w2, l + e, h), q(-w2, -e, h), A, A], -1)]
    else:                                                         # the ridge away from the eye
        hp = w2 * pitch
        o = w2 if roof == 'hip' else 0.0
        A, C2 = q(0.0, -e + o, h + hp), q(0.0, l + e - o, h + hp)
        tiles(B, [q(-w2, l + e, h), q(-w2, -e, h), A, C2], 0.16, bid, rc, ribs, rib)
        tiles(B, [q(w2, -e, h), q(w2, l + e, h), C2, A], 0.16, bid, rc, ribs, rib)
        ends = [([q(-w2, -e, h), q(w2, -e, h), A, A], 0), ([q(w2, l + e, h), q(-w2, l + e, h), C2, C2], 0)]
    ridge(B, A, C2, bid, rc, 0.16)
    for (P, sg) in ends:
        if roof == 'hip':
            tiles(B, P, 0.16, bid, rc, ribs, rib)
            E.bars(B, [(P[0], P[2]), (P[1], P[2])], 0.26, bid, LR.TILES, rc)
        else:
            if w >= l:
                a = sg * w / 2
                B.add([q(a, 0.0, h), q(a, l, h), q(a, l / 2, h + (l / 2) * pitch)], [[0, 1, 2]], None, bid, kind=k, col=c, top=0.0)
            else:
                d = 0.0 if P[0][1] == q(-w2, -e, h)[1] and P[0][0] == q(-w2, -e, h)[0] else l
                B.add([q(-w / 2, d, h), q(w / 2, d, h), q(0.0, d, h + w / 2 * pitch)], [[0, 1, 2]], None, bid, kind=k, col=c, top=0.0)
    return h + hp


def stoa(H, at, n, ia, hc, order='doric', ratio=12.0, depth=6.0, storeys=1, steps=3, col=PALE, wall=(LR.PLASTER, S(0.84, 0.74, 0.58)), roof=None, bid=None, fine=True, lamps=True, kd_=None, double=False, pitch=0.36, doors=0.5, ribs=0.7, paint=0.4, flutes=None, sink=4.0):
    """a long colonnade before a wall, one storey or two, under a tiled roof (at: the left end of its front columns' line, on its floor). Returns its height"""
    B, r = H.B, H.rnd
    bid = r.random() if bid is None else bid
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur.update(kind=MARBLE, col=col, open=None)
    ln = (n - 1) * ia
    z = 0.0
    rad = hc / ratio
    sh = 0.27
    T.boxes(B, at, [(-rad * 1.6 - (steps - 1 - i) * 0.34, ln + rad * 1.6 + (steps - 1 - i) * 0.34, -rad * 1.6 - (steps - 1 - i) * 0.34, depth + 0.5, -(steps - i) * sh - (sink if i == 0 else 0.0), -(steps - 1 - i) * sh) for i in range(steps)], bid, MARBLE, col)
    for s_ in range(storeys):
        h = hc if s_ == 0 else hc * 0.78
        o_ = order if s_ == 0 else 'ionic'
        q_ = ratio if s_ == 0 else max(ratio, 15.0)
        rd = h / q_
        he = h * 0.21
        for i in range(n):
            column(B, at.sub(i * ia, 0.0, z), rd, h, o_, col, flutes, fine, bid + 0.3 * r.random())
        if double and s_ == 0:
            for i in range(1, n - 1, 2):
                column(B, at.sub(i * ia, depth * 0.5, z), rd * 1.05, h, 'ionic', col, 0, False, bid)
        P = [at.p(-rd, depth)[:2], at.p(-rd, -rd * 0.8)[:2], at.p(ln + rd, -rd * 0.8)[:2], at.p(ln + rd, depth)[:2]]
        entablature(B, P, at.z + z + h, he, o_, False, bid, col, 2 * rd * 0.8, paint, 2 if fine else 1)
        dr, m = [], max(1, int(ln / 5.0))
        for i in range(m):
            if r.random() < doors:
                q, lc = H.glow(0.9)
                c_ = ln * (i + 0.5) / m
                dr.append(T.op(c_ - 0.95, c_ + 0.95, 0.0, min(3.0, h * 0.62), 0.0, q, lc, (1, 1), 0.18, sill=False, door=True))
        T.facade(B, at.sub(0.0, depth, z), ln, 0.0, h + he, dr, bid, wall[0], wall[1], 0.35, col, 1)
        for (a, yaw) in ((0.0, -math.pi / 2), (ln, math.pi / 2)):
            g = at.sub(a, depth if a == 0 else 0.0, z, yaw)
            B.add([g.p(0, 0, 0), g.p(depth, 0, 0), g.p(depth, 0, h), g.p(0, 0, h)], [[0, 1, 2, 3]], None, bid, kind=wall[0], col=wall[1], top=h) if (kd_ and s_ == 0) else None
        E.slab(B, at, 0.0, ln, 0.0, depth, z + h - 0.12, z + h + 0.05, bid, LR.WOOD, (0.15, 0.10, 0.065))
        if s_ + 1 < storeys:
            E.bars(B, [(at.p(i * ia, -rd * 0.4, z + h + he + 1.0), at.p((i + 1) * ia, -rd * 0.4, z + h + he + 1.0)) for i in range(n - 1)] + [(at.p((i + j / 5.0) * ia, -rd * 0.4, z + h + he), at.p((i + j / 5.0) * ia, -rd * 0.4, z + h + he + 1.0)) for i in range(n - 1) for j in range(1, 5)], 0.09, bid, MARBLE, col)
        if lamps:
            for i in range(0, n - 1, 1 if ia > 3.4 else 2):
                p = at.p((i + 0.5) * ia, depth * 0.45, z + h * 0.62)
                H.lamp(p[0], p[1], p[2], 'stoa', E.GOLD if r.random() < 0.6 else E.HONEY)
        z += h + he
    rc = roof or r.choice(TERRA)
    e = 0.6
    hp = (depth / 2 + e) * pitch
    q = at.p
    tiles(B, [q(-e, -e - rad, z), q(ln + e, -e - rad, z), q(ln + e, depth / 2, z + hp), q(-e, depth / 2, z + hp)], 0.16, bid, rc, ribs, (ribs * 0.3, ribs * 0.15), ante=0.30 if fine else 0.0)
    tiles(B, [q(ln + e, depth + e, z), q(-e, depth + e, z), q(-e, depth / 2, z + hp), q(ln + e, depth / 2, z + hp)], 0.16, bid, rc, ribs, (ribs * 0.3, ribs * 0.15))
    ridge(B, q(-e, depth / 2, z + hp), q(ln + e, depth / 2, z + hp), bid, rc)
    for a in (0.0, ln):
        B.add([q(a, -rad, z), q(a, depth, z), q(a, depth / 2, z + hp)], [[0, 1, 2]], None, bid, kind=MARBLE, col=col, top=0.0)
    B.cur.update(kind=k0, col=c0)
    return z + hp


def relief(H, at, w, h, rows, k_=None, bid=0.0, col=PALE, field=None, kind=MARBLE):
    """a panel of carved figures in rows, one over another (at: the lower left of the panel's face)"""
    B, r = H.B, H.rnd
    E.slab(B, at, 0.0, w, -0.02, 0.05, 0.0, h, bid, kind, field or tuple(c * 0.80 for c in col))
    rh = h / rows
    for i in range(rows):
        n = max(2, int(w / (rh * 0.30)))
        for j in range(n):
            t = rh * r.uniform(0.72, 0.92)
            stamp(B, figure(r.randrange(8), False), at.sub(w * (j + 0.5 + r.uniform(-0.2, 0.2)) / n, 0.0, i * rh + 0.02, r.uniform(-0.8, 0.8)), t, bid, col, kd=t * 0.55, kind=kind)
        E.slab(B, at, 0.0, w, -0.10, 0.0, i * rh - 0.03, i * rh + 0.03, bid, kind, col)
    T.boxes(B, at, [(-0.12, 0.06, -0.12, 0.02, -0.1, h + 0.1), (w - 0.06, w + 0.12, -0.12, 0.02, -0.1, h + 0.1), (-0.12, w + 0.12, -0.14, 0.02, h, h + 0.14)], bid, kind, col)


def triumphal(H, at, lines=None, w=23.3, depth=11.2, bid=0.31, col=PALE, horses=None):
    """a triumphal arch of three ways (at: the middle of its front's foot): four columns standing free on their blocks before each front, the entablature
    breaking forward over them, carved panels over the small ways, a high attic with its letters, a chariot on the top. Returns its height"""
    B, r = H.B, H.rnd
    B.cur.update(kind=MARBLE, col=col, open=None)
    h1, hp_, cw, sw = 14.2, 2.7, 6.8, 3.0                          # the wall to the entablature; the blocks; the great way and the small ones
    f = at.sub(-w / 2, 0.0)
    mid = w / 2
    sc = mid - 7.35
    ops = [T.op(sc - sw / 2, sc + sw / 2, -0.6, 7.4, sw / 2, open_=True, frame=0.32, sill=False), T.op(mid - cw / 2, mid + cw / 2, -0.6, 12.0, cw / 2, open_=True, frame=0.55, sill=False),
           T.op(w - sc - sw / 2, w - sc + sw / 2, -0.6, 7.4, sw / 2, open_=True, frame=0.32, sill=False)]
    T.facade(B, f, w, -1.4, h1, ops, bid, MARBLE, col, depth, None, 1)
    g = at.sub(w / 2, depth, 0.0, math.pi)
    T.facade(B, g, w, -1.4, h1, ops, bid, MARBLE, col, 0.5, None, 1)
    for sg in (-1, 1):
        E.slab(B, at, sg * w / 2 - 0.02, sg * w / 2 + 0.02, 0.0, depth, -1.0, h1, bid, MARBLE, col)
    cols = [-(cw / 2 + 0.95), -(w / 2 - 1.05), cw / 2 + 0.95, w / 2 - 1.05]
    he = 2.3
    pts = []
    for (front, fr) in ((True, at), (False, at.sub(0.0, depth, 0.0, math.pi))):
        P = []
        for a in sorted(cols):
            q = fr.sub(a, -1.05)
            pedestal(B, q, 1.75, hp_, bid, None, col)
            column(B, q.sub(0, 0, hp_), 0.53, h1 - hp_, 'corinthian', col, None, True, bid + 0.1 * r.random())
            pilaster(B, fr.sub(a, 0.0, hp_), 1.0, h1 - hp_, 'corinthian', 0.16, col, True, bid)
            P += [(a - 0.62, -0.15), (a - 0.62, -1.62), (a + 0.62, -1.62), (a + 0.62, -0.15)]
        pts += [fr.p(a, d)[:2] for a, d in P]
    entablature(B, pts, at.z + h1, he, 'corinthian', True, bid, col, 0.6, 0.0, 2)
    zc = h1 + he
    ha = 5.6
    base = [at.p(a, d)[:2] for a, d in ((-w / 2, 0.0), (w / 2, 0.0), (w / 2, depth), (-w / 2, depth))]
    mould(B, base, [(0.25, 0.0), (0.25, 0.55), (0.10, 0.75), (0.0, 0.8), (0.0, ha - 0.75), (0.10, ha - 0.68), (0.45, ha - 0.42), (0.50, ha - 0.10), (0.42, ha), (-1.0, ha)], True, at.z + zc, bid, MARBLE, col)
    E.slab(B, at, -w / 2 - 0.2, w / 2 + 0.2, -0.2, depth + 0.2, zc + ha - 0.1, zc + ha, bid, MARBLE, col)
    if lines:
        E.slab(B, at, -w / 2 + 1.0, w / 2 - 1.0, -0.05, 0.02, zc + 1.0, zc + ha - 1.0, bid, MARBLE, tuple(c * 0.93 for c in col))
        letters(B, at.sub(-w / 2 + 1.5, -0.05, zc + 1.15), lines, w - 3.0, ha - 2.3, LR.GILT, GOLD_P, bid, 0.05, 0.40)
    for sg in (-1, 1):                                            # the panels over the small ways, and the winged figures beside the great one
        relief(H, at.sub(sg * 7.35 - 1.75, -0.04, 8.6), 3.5, 4.6, 4, None, bid, col)
        q = at.sub(sg * 3.4, -0.10, 9.7, 0.0)
        stamp(B, figure(4, True), q, 3.4, bid, col, kd=1.3)
    zt = zc + ha
    if horses is not None:                                        # the chariot and its team, and the riders at the corners
        S_ = horses.shape()
        for i in range(6):
            a = (i - 2.5) * 1.55
            stamp(carver(H), S_, at.sub(a, 1.6, zt + 0.1, -math.pi / 2 + r.uniform(-0.04, 0.04)), 3.0, bid, (1.0, 1.0, 1.0), kind=LR.GILT)
        E.slab(B, at, -1.3, 1.3, 3.6, 5.4, zt + 0.7, zt + 1.7, bid, LR.GILT, GOLD_P)
        for sg in (-1, 1):
            K_ = at.sub(sg * 1.45, 4.5, zt + 0.75, math.pi / 2)
            B.add([K_.p(0.78 * math.cos(q), 0.0, 0.78 * math.sin(q)) for q in np.linspace(0, 6.28, 17)[:-1]], [list(range(16))], None, bid, kind=LR.GILT, col=GOLD_P, top=0.0)
        for (a, d, k) in ((0.0, 4.3, 2), (-0.75, 4.8, 1), (0.75, 4.8, 3)):
            stamp(carver(H), figure(k), at.sub(a, d, zt + 1.1), 2.9, bid, (1.0, 1.0, 1.0), kind=LR.GILT)
        for sg in (-1, 1):
            stamp(carver(H), figure(1 if sg > 0 else 7), at.sub(sg * (w / 2 - 1.2), 1.0, zt), 3.0, bid, (1.0, 1.0, 1.0), kind=LR.GILT)
    return zt


# ---------------------------------------------------------------------------------------------------------------------
# horses, from the scan
class Horses:
    """the scanned horse (Poly Haven's horse_statue_01), as a mesh of any kind of metal or stone, placed many times"""
    def __init__(self, sc):
        self.sc, self.me = sc, None

    def load(self):
        path = os.path.join(LR.ASSETS, 'models', 'horse_statue_01', 'horse_statue_01_1k.blend')
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == 'horse_statue_01']
        ob = dst.objects[0]
        a = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get('co', a)
        mi = np.empty(len(ob.data.polygons), np.int32)
        ob.data.polygons.foreach_get('material_index', mi)
        names = [m.name for m in ob.data.materials]
        F = [list(p.vertices) for p, m in zip(ob.data.polygons, mi) if 'base' not in names[m]]
        a = a.reshape(-1, 3)
        used = np.unique(np.concatenate([np.asarray(f) for f in F]))
        a[:, 2] -= a[used, 2].min()
        a[:, :2] -= (a[used, :2].max(0) + a[used, :2].min(0)) / 2.0
        self.h = float(a[used, 2].max())
        self.co, self.f = a, F
        bpy.data.objects.remove(ob)

    def shape(self, col=(1.0, 1.0, 1.0)):
        if self.me is None:
            self.load()
            used = np.unique(np.concatenate([np.asarray(f) for f in self.f]))
            ix = np.full(len(self.co), -1)
            ix[used] = np.arange(len(used))
            R = rec()
            R.add(self.co[used] / self.h, [[int(ix[i]) for i in f] for f in self.f], None, 0.0, col=col, top=0.0)
            self.me = R
        return self.me


# ---------------------------------------------------------------------------------------------------------------------
# the water's edge
def quay(H, P, z1, z0=0.0, bid=0.2, col=TRAV, stone=0.62, rail=False, rings=True, lamps=0.0):
    """a quay's wall along a line of points (left to right as the eye sees them): single stones, darker where the water reaches, a coping that rolls over,
    here and there a mooring ring of bronze"""
    B, r = H.B, H.rnd
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        f = At(p[0], p[1], 0.0, math.atan2(q[1] - p[1], q[0] - p[0]))
        E.slab(B, f, 0.0, ln, 0.0, 1.2, z0 - 3.0, z1 - 0.1, bid, LR.STONE, tuple(c * 0.5 for c in col))
        T.courses(B, f, 0.0, ln, z0 - 0.5, z1 - 0.28, stone, r, bid, col, -0.03, z0 + 0.5)
        T.boxes(B, f, [(0.0, ln, -0.24, 1.4, z1 - 0.30, z1)], bid, MARBLE, tuple(c * 1.10 for c in col))
        k = int(ln / 9.0)
        for j in range(k):
            a = ln * (j + 0.5) / k
            if rings:
                _ring(B, f.sub(a, -0.10, z1 - 0.62), 0.20, bid)
            if r.random() < lamps:
                pp = f.p(a, 0.5, z1)
                brazier(H, At(pp[0], pp[1], z1, f.yaw), 1.5)


def _ring(B, at, r, bid):
    V, F = [], []
    n = 10
    for j in range(n):
        a = 2 * math.pi * j / n
        for (rr, d) in ((r - 0.035, -0.02), (r + 0.035, -0.02), (r + 0.035, -0.09), (r - 0.035, -0.09)):
            V.append(at.p(rr * math.cos(a), d, rr * math.sin(a)))
    for j in range(n):
        k = (j + 1) % n
        for s_ in range(4):
            F.append([4 * j + s_, 4 * k + s_, 4 * k + (s_ + 1) % 4, 4 * j + (s_ + 1) % 4])
    B.add(V, F, None, bid, kind=BRONZE, col=DARKB, top=0.0)


def brazier(H, at, h=1.6, big=1.0, kind='fire'):
    """a bronze bowl of fire on three legs"""
    B = H.B
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur['kind'], B.cur['col'] = BRONZE, DARKB
    w = 0.42 * big
    E.bars(B, [(at.p(0.8 * w * math.cos(a), 0.8 * w * math.sin(a), 0.0), at.p(0.62 * w * math.cos(a), 0.62 * w * math.sin(a), h - 0.2)) for a in (0.5, 2.6, 4.7)], 0.06 * big, 0.0, BRONZE, DARKB)
    K.lathe(B, at.x, at.y, [(0.30 * w, at.z + h - 0.28 * big), (0.85 * w, at.z + h - 0.16 * big), (1.05 * w, at.z + h), (0.92 * w, at.z + h), (0.6 * w, at.z + h - 0.10 * big)], seg=10, bid=0.0)
    B.cur['kind'], B.cur['col'] = k0, c0
    p = at.p(0, 0, h + 0.16 * big)
    H.lamp(p[0], p[1], p[2], kind, K.FIRE)


def lampstand(H, at, h=2.6, n=1, kind='stand'):
    """a tall bronze lampstand with its oil lamp"""
    B = H.B
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur['kind'], B.cur['col'] = BRONZE, DARKB
    K.lathe(B, at.x, at.y, [(0.30, at.z), (0.28, at.z + 0.08), (0.08, at.z + 0.22), (0.045, at.z + 0.5), (0.055, at.z + h * 0.5), (0.04, at.z + h - 0.25), (0.16, at.z + h - 0.10), (0.16, at.z + h - 0.05)], seg=8, bid=0.0)
    B.cur['kind'], B.cur['col'] = k0, c0
    p = at.p(0, 0, h + 0.04)
    H.lamp(p[0], p[1], p[2], kind, E.CANDLE if H.rnd.random() < 0.5 else E.GOLD)


# ---------------------------------------------------------------------------------------------------------------------
# ships
def hull(B, at, L_, beam, h0, bow, stern, col, band=None, bid=0.0, n=30, full=2.5, low=0.70, deck=0.75, rake_=0.14, power=0.80):
    """a ship's hull of planks (at: its middle, on the water; a: toward the bow): fuller above than below, its rail rising to both ends; wales; a deck.
    Returns the rail's points: f(t, side) for t from -1 (stern) to 1 (bow)"""
    lev = (-0.9, 0.0, 0.30, 0.62, 1.0)
    wid = (low * 0.72, low, low + (1 - low) * 0.52, low + (1 - low) * 0.86, 1.0)
    ts = [math.sin(math.pi * (i / n - 0.5)) for i in range(n + 1)]

    def pt(t, s, sg):
        w = beam / 2.0 * max(1.0 - abs(t) ** full, 0.0) ** power + 0.05
        zr = h0 + (bow * max(t, 0.0) ** 2.6 + stern * max(-t, 0.0) ** 2.3)
        z = s * h0 if s <= 0 else zr * s
        k = 1.0 - rake_ + rake_ * max(s, 0.0) - (0.10 if s < 0 else 0.0)
        m = wid[0] + (wid[1] - wid[0]) * (s - lev[0]) / (lev[1] - lev[0]) if s <= 0 else float(np.interp(s, lev[1:], wid[1:]))
        return at.p(t * L_ / 2.0 * k, sg * w * m, z)
    band = band or tuple(c * 0.75 for c in col)
    for sg in (-1, 1):
        for j in range(len(lev) - 1):
            P = [pt(t, lev[j], sg) for t in ts]
            Q = [pt(t, lev[j + 1], sg) for t in ts]
            c = tuple(v * 0.55 for v in col) if j == 0 else (band if j == 3 else col)
            E.strip(B, P if sg < 0 else Q, Q if sg < 0 else P, bid, LR.WOOD, c)
        for (s, w, c) in ((1.0, 0.16, tuple(v * 0.8 for v in col)), (0.62, 0.13, tuple(v * 0.6 for v in col)), (0.30, 0.13, tuple(v * 0.6 for v in col))):
            P = [pt(t, s, sg) for t in ts]
            E.bars(B, list(zip(P[:-1], P[1:])), w, bid, LR.WOOD, c)
    D = [pt(t, 1.0, -1) for t in ts] + [pt(t, 1.0, 1) for t in ts][::-1]
    lo = at.z + h0 * deck
    F = []
    m = len(ts)
    V = [(p[0], p[1], max(lo, p[2] - 0.75)) for p in D]
    for i in range(m - 1):
        F.append([i, i + 1, 2 * m - 2 - i, 2 * m - 1 - i])
    B.add(V, F, None, bid, kind=LR.WOOD, col=(0.34, 0.25, 0.16), top=0.0)
    return lambda t, sg=1, s=1.0: pt(t, s, sg)


def _square_sail(B, at, z0, h, w, belly, brace, col, bid, stripes=None, nu=16, nv=12):
    """a square sail with the wind in it (at: the mast's foot; brace: how the yard is turned), its cloths sewn side by side"""
    q = at.sub(0.0, 0.0, 0.0, brace)
    V, F, C_ = [], [], []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            wv = w * (1.0 + 0.08 * (1 - v) - 0.10 * math.sin(math.pi * v) * abs(2 * u - 1) ** 3)
            b = belly * math.sin(math.pi * min(v * 0.92 + 0.06, 1.0)) ** 0.8 * (1.0 - abs(2 * u - 1) ** 2.6 * 0.75)
            foot = 0.45 * math.sin(math.pi * u) * (1 - v) ** 3 * h * 0.12
            V.append(q.p(b + 0.25, (u - 0.5) * wv, z0 + foot + v * (h - foot)))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            F.append([a, a + 1, a + nu + 2, a + nu + 1])
            c = stripes[(i * len(stripes)) // nu % len(stripes)] if stripes else tuple(v * (0.94 if i % 2 else 1.0) for v in col)
            C_.append(c)
    B.add(V, F, None, bid, kind=LR.CLOTH, col=C_, top=0.0)
    E.bars(B, [(q.p(0.15, -w * 0.54, z0 + h + 0.1), q.p(0.15, w * 0.54, z0 + h + 0.1))], 0.24, bid, LR.WOOD, (0.22, 0.15, 0.09))
    return q


def _furled(B, at, z, w, brace, col, bid, r):
    """the sail rolled up on its yard and tied"""
    q = at.sub(0.0, 0.0, 0.0, brace)
    E.bars(B, [(q.p(0.0, -w * 0.54, z + 0.22), q.p(0.0, w * 0.54, z + 0.22))], 0.22, bid, LR.WOOD, (0.22, 0.15, 0.09))
    n = 9
    for i in range(n):
        a0, a1 = -w * 0.48 + w * 0.96 * i / n, -w * 0.48 + w * 0.96 * (i + 1) / n
        E.bars(B, [(q.p(0.02, a0, z - 0.10), q.p(0.02, (a0 + a1) / 2, z - 0.24)), (q.p(0.02, (a0 + a1) / 2, z - 0.24), q.p(0.02, a1, z - 0.10))], 0.40 * r.uniform(0.85, 1.1), bid, LR.CLOTH, col)


def _rig(B, at, zt, L_, rail, bid, pairs=3, x=0.0):
    col = (0.20, 0.16, 0.11)
    top = at.p(x, 0.0, zt)
    E.bars(B, [(top, rail(0.96)), (top, rail(-0.90))] + [(top, rail((x / (L_ / 2)) - 0.10 - 0.09 * k, sg)) for k in range(pairs) for sg in (-1, 1)], 0.055, bid, LR.WOOD, col)


def merchantman(H, x, y, yaw, L_=26.0, sail='furled', col=None, brace=0.0, lamp=True, cloth=S(0.86, 0.80, 0.68), stripes=None):
    """a Roman trading ship: a round hull, a swan's neck at its stern, a cabin, the great square sail, the small one leaning over its bow, two steering oars"""
    B, r = H.B, H.rnd
    bid = r.random()
    col = col or r.choice((S(0.42, 0.29, 0.19), S(0.36, 0.25, 0.18), S(0.30, 0.28, 0.27)))
    at = At(x, y, 0.0, yaw)
    k = L_ / 26.0
    k0, c0 = B.cur['kind'], B.cur['col']
    band = r.choice((S(0.50, 0.24, 0.18), S(0.24, 0.34, 0.40), S(0.62, 0.50, 0.30)))
    rail = hull(B, at, L_, 7.6 * k, 2.5 * k, 1.5 * k, 2.6 * k, col, band, bid, full=2.7)
    B.cur.update(kind=LR.WOOD, col=col)
    kn = np.array(((0.30, 4.55, 0.34), (-0.25, 5.35, 0.31), (-0.62, 6.25, 0.25), (-0.60, 7.10, 0.20), (-0.20, 7.70, 0.17), (0.30, 7.86, 0.17), (0.66, 7.55, 0.21), (0.80, 7.22, 0.17), (1.02, 6.86, 0.05)))      # the neck of a swan, looking back over the deck
    tt = np.linspace(0, len(kn) - 1, 25)
    neck = np.stack([np.interp(tt, np.arange(len(kn)), kn[:, i]) for i in range(3)], 1)
    for _ in range(2):
        neck[1:-1] = (neck[:-2] + 2 * neck[1:-1] + neck[2:]) / 4.0
    k1, c1 = B.cur['kind'], B.cur['col']
    B.cur.update(kind=LR.GILT)
    _tube(B, [at.p(-L_ / 2 * 0.985 + a * k, 0.0, z * k) for a, z, _ in neck], [w * k for _, _, w in neck], 9, GOLD_P)
    B.cur.update(kind=k1, col=c1)
    # the cabin, its roof a deck
    E.slab(B, at, -L_ * 0.40, -L_ * 0.20, -2.0 * k, 2.0 * k, 1.6 * k, 4.0 * k, bid, LR.WOOD, tuple(c * 1.2 for c in col))
    E.slab(B, at, -L_ * 0.415, -L_ * 0.185, -2.2 * k, 2.2 * k, 4.0 * k, 4.14 * k, bid, LR.WOOD, tuple(c * 0.8 for c in col))
    for (a, d) in ((-L_ * 0.35, -2.02 * k), (-L_ * 0.28, -2.02 * k)):
        q, lc = H.glow(1.0)
        E.pane(B, at.sub(0, d), a, 2.5 * k, 0.7 * k, 0.8 * k, 0.0, q, lc, bid)
    # the mast, the sails, the ropes
    zt = 15.5 * k
    E.stem(B, at.x, at.y, 0.5, zt - 0.5, 0.24 * k, bid, 8, LR.WOOD, (0.26, 0.18, 0.11))
    if sail == 'set':
        _square_sail(B, at.sub(0.3, 0), 4.4 * k, 9.6 * k, 13.0 * k, 2.3 * k, brace, cloth, bid, stripes)
    else:
        _furled(B, at.sub(0.3, 0), 13.2 * k, 13.0 * k, brace, cloth, bid, r)
    _rig(B, at, zt, L_, rail, bid)
    f0, f1 = at.p(L_ * 0.40, 0.0, 3.2 * k), at.p(L_ * 0.58, 0.0, 7.6 * k)
    E.bars(B, [(f0, f1)], 0.24 * k, bid, LR.WOOD, (0.26, 0.18, 0.11))
    _furled(B, At(f1[0], f1[1], 0.0, yaw), 7.0 * k, 4.4 * k, brace, cloth, bid, r)
    for sg in (-1, 1):                                            # the steering oars
        a, b = at.p(-L_ * 0.36, sg * 3.1 * k, 4.2 * k), at.p(-L_ * 0.45, sg * 4.0 * k, -0.4)
        E.bars(B, [(a, b)], 0.18 * k, bid, LR.WOOD, (0.24, 0.17, 0.10))
        c = [a[i] * 0.32 + b[i] * 0.68 for i in range(3)]
        E.bars(B, [(c, b)], 0.62 * k, bid, LR.WOOD, (0.24, 0.17, 0.10), 0.10)
    for _ in range(3):                                            # jars and bales on the deck
        a, d = r.uniform(-0.12, 0.28) * L_, r.uniform(-1.6, 1.6) * k
        E.slab(B, at, a - 0.7, a + 0.7, d - 0.6, d + 0.6, 1.8 * k, 2.9 * k, bid, LR.CLOTH, r.choice(CLOTHS)[0])
    for i in range(2):
        person(H, at.sub(r.uniform(-0.1, 0.3) * L_, r.uniform(-1.5, 1.5) * k, 1.9 * k, r.uniform(-3, 3)))
    if lamp:
        p = at.p(-L_ * 0.45, 0.0, 5.6 * k)
        H.lamp(p[0], p[1], p[2], 'boat', E.HONEY)
        p = at.p(L_ * 0.18, 0.0, 4.4 * k)
        H.lamp(p[0], p[1], p[2], 'boat', E.HONEY)
    B.cur.update(kind=k0, col=c0)


def galley(H, x, y, yaw, L_=35.0, oars=True, col=S(0.34, 0.22, 0.16), band=S(0.52, 0.22, 0.16), sail=None, brace=0.0, stripes=None, lamp=True):
    """a warship of three banks of oars: long and low, a bronze ram, an eye at each side of its bow, the stern curling over like a fan"""
    B, r = H.B, H.rnd
    bid = r.random()
    at = At(x, y, 0.0, yaw)
    k = L_ / 35.0
    k0, c0 = B.cur['kind'], B.cur['col']
    rail = hull(B, at, L_, 4.4 * k, 1.75 * k, 0.9 * k, 1.9 * k, col, band, bid, full=5.0, low=0.62, rake_=0.05, power=0.72)
    B.cur.update(kind=LR.WOOD, col=col)
    # the outrigger, and the light deck over the rowers
    for sg in (-1, 1):
        E.slab(B, at, -L_ * 0.36, L_ * 0.33, min(sg * 2.15 * k, sg * 2.95 * k), max(sg * 2.15 * k, sg * 2.95 * k), 1.45 * k, 1.85 * k, bid, LR.WOOD, band)
        for i in range(26):
            a = -L_ * 0.34 + L_ * 0.66 * i / 25
            E.bars(B, [(at.p(a, sg * 2.5 * k, 1.8 * k), at.p(a, sg * 2.3 * k, 2.72 * k))], 0.09 * k, bid, LR.WOOD, col)
    E.slab(B, at, -L_ * 0.37, L_ * 0.34, -2.45 * k, 2.45 * k, 2.70 * k, 2.84 * k, bid, LR.WOOD, (0.42, 0.31, 0.20))
    # the ram, the stem, the eyes
    for (z, w, ln) in ((0.10, 0.34, 2.7), (0.42, 0.22, 2.2), (-0.15, 0.22, 2.2)):
        E.bars(B, [(at.p(L_ * 0.44, 0.0, (z + 0.12) * k), at.p(L_ * 0.44 + ln * k, 0.0, z * k))], w * k, bid, BRONZE, tuple(c * 1.6 for c in DARKB))
    st = [at.p(L_ * 0.485 + 0.9 * k * math.sin(t * 2.3) - 0.8 * k * t, 0.0, (2.2 + 2.6 * t) * k) for t in np.linspace(0, 1, 7)]
    E.bars(B, list(zip(st[:-1], st[1:])), 0.26 * k, bid, LR.WOOD, band)
    for sg in (-1, 1):
        q = rail(0.80, sg, 0.72)
        for (rr, c, o) in ((0.42, (0.85, 0.82, 0.74), 0.05), (0.20, (0.03, 0.03, 0.04), 0.09)):
            V = [at.sub(0, 0).p(0, 0, 0)]
            n = 14
            cx = L_ * 0.40
            wv = abs((q[0] - at.x) * -at.s + (q[1] - at.y) * at.c)
            ring = [at.p(cx + rr * k * 1.25 * math.cos(2 * math.pi * i / n), sg * (wv + o + 0.02), 1.55 * k + rr * k * 0.72 * math.sin(2 * math.pi * i / n)) for i in range(n)]
            B.add(ring, [list(range(n)) if sg < 0 else list(range(n))[::-1]], None, bid, kind=LR.PLASTER, col=c, top=0.0)
    # the stern's fan
    for j in range(5):
        w = 1.0 - 0.13 * j
        f = [at.p(-L_ * 0.485 - (0.9 * math.sin(t * 1.6) - 3.0 * max(t - 0.45, 0.0) ** 1.35 * w) * k, (j - 2) * 0.10 * k * t, (3.0 + 3.6 * w * math.sin(min(t * 1.25, 1.0) * math.pi / 2)) * k) for t in np.linspace(0, 1, 10)]
        E.bars(B, list(zip(f[:-1], f[1:])), 0.15 * k, bid, LR.GILT, GOLD_P)
    if oars:
        for sg in (-1, 1):
            for bank, (o, z, reach) in enumerate(((2.90, 1.62, 3.4), (2.35, 1.15, 3.1), (1.95, 0.72, 2.8))):
                S_ = []
                for i in range(26):
                    a = -L_ * 0.335 + L_ * 0.65 * (i + 0.33 * bank) / 25
                    S_.append((at.p(a, sg * o * k, z * k), at.p(a - 0.9 * k, sg * (o + reach) * k, -0.15)))
                E.bars(B, S_, 0.085 * k, bid, LR.WOOD, (0.52, 0.42, 0.28))
    zt = 11.0 * k
    E.stem(B, at.x, at.y, 2.7 * k, zt - 2.7 * k, 0.17 * k, bid, 8, LR.WOOD, (0.28, 0.20, 0.12))
    cl = S(0.86, 0.80, 0.68)
    if sail:
        _square_sail(B, at.sub(0.2, 0), 4.2 * k, 6.0 * k, 9.5 * k, 1.7 * k, brace, cl, bid, stripes)
    else:
        _furled(B, at.sub(0.2, 0), 9.6 * k, 9.0 * k, brace, cl, bid, r)
    _rig(B, at, zt, L_, rail, bid, 2)
    for sg in (-1, 1):
        a, b = at.p(-L_ * 0.40, sg * 2.2 * k, 3.1 * k), at.p(-L_ * 0.47, sg * 3.0 * k, -0.4)
        E.bars(B, [(a, b)], 0.14 * k, bid, LR.WOOD, (0.30, 0.21, 0.13))
    for i in range(5):
        person(H, at.sub(r.uniform(-0.34, 0.30) * L_, r.uniform(-1.6, 1.6) * k, 2.84 * k, r.uniform(-3, 3)))
    if lamp:
        p = at.p(-L_ * 0.43, 0.0, 4.4 * k)
        H.lamp(p[0], p[1], p[2], 'boat', E.HONEY)
    B.cur.update(kind=k0, col=c0)


def cavea(H, at, r0, r1, rows, rise, a0, a1, wedges=11, bid=0.0, col=PALE, na=None):
    """a theatre's seats: rows of white stone round the half circle (at: the middle of its orchestra; angles in degrees from the a axis), the stairs between
    the wedges, a walk half way up"""
    B = H.B
    na = na or 6 * wedges
    A = np.radians(np.linspace(a0, a1, na + 1))
    step = (r1 - r0) / rows
    V, F = [], []
    ca, sa = np.cos(A), np.sin(A)
    z = 0.0
    prof = []
    for i in range(rows):
        r = r0 + i * step
        up = rise * (2.2 if i == rows // 2 else 1.0)
        prof += [(r, z), (r, z + up)]
        z += up
    prof += [(r1, z), (r1 + 1.6, z), (r1 + 1.6, z + 1.5), (r1 + 2.4, z + 1.5), (r1 + 2.4, z - 8.0)]
    m = len(prof)
    for c, s_ in zip(ca, sa):
        for (r, zz) in prof:
            V.append(at.p(r * c, r * s_, zz))
    for i in range(na):
        for j in range(m - 1):
            F.append([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j])
    B.add(V, F, None, bid, kind=MARBLE, col=col, top=0.0)
    for w in range(wedges + 1):                                   # the stairs
        a = math.radians(a0 + (a1 - a0) * w / wedges)
        zz = 0.0
        it = []
        for i in range(rows * 2):
            r = r0 + i * step / 2
            zz = np.interp(r + step / 2, [p[0] for p in prof[1:2 * rows:2]], [p[1] for p in prof[1:2 * rows:2]])
            it.append((r, r + step / 2 + 0.02, -0.45, 0.45, zz - rise, zz + 0.03))
        T.boxes(B, at.sub(0, 0, 0, a), it, bid, MARBLE, tuple(c_ * 0.86 for c_ in col))
    return z


# ---------------------------------------------------------------------------------------------------------------------
# things of Egypt's Greek city
def obelisk(B, at, h=20.5, w=2.35, col=S(0.75, 0.58, 0.50), bid=0.4, cap=True, seed=3):
    """an obelisk of red granite on its base, bronze under its corners, its point gilded, its signs in columns down each side"""
    r = random.Random(seed)
    T.boxes(B, at, [(-w * 0.95, w * 0.95, -w * 0.95, w * 0.95, -1.5, 0.5), (-w * 0.80, w * 0.80, -w * 0.80, w * 0.80, 0.5, 0.95), (-w * 0.66, w * 0.66, -w * 0.66, w * 0.66, 0.95, 2.7)], bid, MARBLE, tuple(c * 0.92 for c in PALE))
    for sx in (-1, 1):
        for sy in (-1, 1):
            E.slab(B, at, sx * w * 0.42 - 0.22, sx * w * 0.42 + 0.22, sy * w * 0.42 - 0.22, sy * w * 0.42 + 0.22, 2.7, 3.0, bid, BRONZE, DARKB)
    z0, z1, z2 = 3.0, 3.0 + h * 0.925, 3.0 + h
    a, b = w / 2.0, w * 0.335
    V = [at.p(sx * a, sy * a, z0) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [at.p(sx * b, sy * b, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [at.p(0, 0, z2)]
    B.add(V, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0]], None, bid, kind=LR.PLASTER, col=col, top=0.0)
    B.add(V, [[4, 5, 8], [5, 6, 8], [6, 7, 8], [7, 4, 8]], None, bid, kind=LR.GILT if cap else LR.PLASTER, col=GOLD_P if cap else col, top=0.0)
    dk = tuple(c * 0.50 for c in col)
    for k in range(4):
        f = at.sub(0, 0, 0, k * math.pi / 2)
        if not f.faces_eye(0.0):
            continue
        it = []
        z = z0 + 0.6
        while z < z1 - 0.8:
            half = a + (b - a) * (z - z0) / (z1 - z0)
            for u in (-0.55, 0.0, 0.55):
                g = r.random()
                hh = r.uniform(0.30, 0.62)
                c_ = u * half
                q = half * 0.40
                if g < 0.35:
                    it.append((c_ - q / 2, c_ + q / 2, -half - 0.012, -half + 0.03, z, z + 0.12))
                    it.append((c_ - q / 2, c_ - q / 4, -half - 0.012, -half + 0.03, z + 0.16, z + hh))
                elif g < 0.7:
                    it.append((c_ - q / 5, c_ + q / 5, -half - 0.012, -half + 0.03, z, z + hh))
                else:
                    it += [(c_ - q / 2, c_ + q / 2, -half - 0.012, -half + 0.03, z + j * 0.17, z + j * 0.17 + 0.08) for j in range(3)]
            z += 0.72
        T.boxes(B, f, it, bid, LR.PLASTER, dk)


def _taper(R, h, k):
    """a shape drawn in toward its axis as it goes up: 1 at the foot, k at height h"""
    for i, V in enumerate(R.v):
        q = 1.0 + (k - 1.0) * np.clip(V[:, 2] / h, 0.0, 1.2)
        W = V.copy()
        W[:, 0] *= q
        W[:, 1] *= q
        R.v[i] = W


def lighthouse(H, at, col=S(0.90, 0.86, 0.77), bid=0.33):
    """the great lighthouse of Alexandria in its three stages (at: the middle of its foot): a square tower of about 55 m drawing in as it goes up, its rows
    of windows, sea gods of bronze at its corners; an eight-sided one; a round lantern of columns with the fire; a god on the top. About 105 m"""
    B, r = H.B, H.rnd
    R = rec(MARBLE, col)
    R.cur.update(open=None)
    h1, w1 = 55.0, 30.0
    n = 4
    for k in range(4):
        f = At(0, 0, 0, k * math.pi / 2).sub(-w1 / 2, -w1 / 2)
        ops = []
        for j in range(9):
            for i in range(n):
                a = w1 * (i + 0.5) / n + (0.0 if j % 2 else 0.0)
                ops.append(T.op(a - 0.62, a + 0.62, 5.0 + 5.4 * j, 7.6 + 5.4 * j, 0.62, r.choice((0.0, 0.6, 0.8, 1.0)), r.choice((E.GOLD, E.HONEY)), (1, 1), 0.28))
        if k == 0:
            ops = [o for o in ops if o['v0'] > 9.0] + [T.op(w1 / 2 - 2.0, w1 / 2 + 2.0, 2.2, 9.0, 2.0, 0.9, E.GOLD, (1, 1), 0.5, sill=False, door=True)]
        T.facade(R, f, w1, -8.0, h1, ops, bid, MARBLE, col, 0.9, tuple(c * 1.04 for c in col), 2)
        for z in (3.4, 9.7 + 5.4 * 2 - 0.2, 9.7 + 5.4 * 5 - 0.2):
            T.boxes(R, f, [(-0.25, w1 + 0.25, -0.30, 0.3, z, z + 0.5)], bid, MARBLE, tuple(c * 1.05 for c in col))
        for i in range(n + 1):                                    # flat piers up its corners and between the windows
            a = min(max(w1 * i / n, 0.8), w1 - 0.8)
            T.boxes(R, f, [(a - 0.8, a + 0.8, -0.22, 0.2, 3.4, h1)], bid, MARBLE, col)
    _taper(R, h1, 0.86)
    stamp(B, R, at, 1.0, bid)
    w2 = w1 * 0.86
    sq = [at.p(x, y)[:2] for x, y in ((-w2 / 2, -w2 / 2), (w2 / 2, -w2 / 2), (w2 / 2, w2 / 2), (-w2 / 2, w2 / 2))]
    entablature(B, sq, at.z + h1, 3.0, 'doric', True, bid, col, 1.4, 0.0, 1)
    zt = h1 + 3.0
    E.slab(B, at, -w2 / 2 - 0.6, w2 / 2 + 0.6, -w2 / 2 - 0.6, w2 / 2 + 0.6, zt - 0.4, zt, bid, MARBLE, col)
    P = [at.p(x, y, zt) for x, y in ((-w2 / 2, -w2 / 2), (w2 / 2, -w2 / 2), (w2 / 2, w2 / 2), (-w2 / 2, w2 / 2))]
    for p, q in zip(P, P[1:] + P[:1]):
        E.balustrade(B, [p, q], 1.4, 0.9, 6.0, bid, MARBLE, col)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):           # the four sea gods with their horns
        q = at.sub(sx * w2 * 0.47, sy * w2 * 0.47, zt, math.atan2(sx, -sy))
        pedestal(B, q, 1.7, 1.7, bid, None, col)
        stamp(carver(H), figure(2 if sx * sy > 0 else 5), q.sub(0, 0, 1.7), 4.6, bid, DARKB, kind=BRONZE)
    # the eight-sided stage
    r2, h2 = 8.9, 25.0
    R = rec(MARBLE, col)
    side = 2 * r2 * math.tan(math.pi / 8)
    for k in range(8):
        f = At(0, 0, 0, k * math.pi / 4).sub(-side / 2, -r2)
        ops = [T.op(side / 2 - 0.65, side / 2 + 0.65, 3.0 + 5.6 * j, 6.2 + 5.6 * j, 0.65, r.choice((0.0, 0.8, 1.0)), E.GOLD, (1, 1), 0.28) for j in range(4)]
        T.facade(R, f, side, -0.5, h2, ops, bid, MARBLE, col, 0.7, col, 2)
        T.boxes(R, f, [(-0.35, 0.35, -0.2, 0.3, 0.0, h2), (side - 0.35, side + 0.35, -0.2, 0.3, 0.0, h2), (-0.1, side + 0.1, -0.25, 0.3, 13.6, 14.1)], bid, MARBLE, tuple(c * 1.04 for c in col))
    _taper(R, h2, 0.90)
    stamp(B, R, at.sub(0, 0, zt), 1.0, bid)
    oc = [at.p(r2 * 0.94 / math.cos(math.pi / 8) * math.cos(math.pi / 8 + math.pi / 4 * k), r2 * 0.94 / math.cos(math.pi / 8) * math.sin(math.pi / 8 + math.pi / 4 * k))[:2] for k in range(8)]
    entablature(B, oc, at.z + zt + h2, 2.0, 'ionic', True, bid, col, 1.0, 0.0, 1)
    zt += h2 + 2.0
    x, y, z = at.x, at.y, at.z + zt
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur.update(kind=MARBLE, col=col, open=None)
    K.lathe(B, x, y, [(r2 * 0.95, z - 0.3), (r2 * 0.95, z), (5.4, z), (5.4, z + 1.6)], seg=32, bid=bid)
    # the lantern: a ring of columns round the fire, a roof of bronze, the god
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.2
        column(B, At(x + 4.6 * math.cos(a), y + 4.6 * math.sin(a), z + 1.6, a), 0.44, 7.6, 'corinthian', col, 0, True, bid)
    ring = [(x + 4.9 * math.cos(2 * math.pi * i / 30), y + 4.9 * math.sin(2 * math.pi * i / 30)) for i in range(30)]
    entablature(B, ring, z + 9.2, 1.5, 'corinthian', True, bid, col, 1.2, 0.2, 1)
    B.cur.update(kind=BRONZE, col=tuple(c * 1.6 for c in DARKB))
    K.lathe(B, x, y, [(5.3, z + 10.7), (4.9, z + 11.6), (3.9, z + 12.9), (2.4, z + 14.0), (0.9, z + 14.5), (0.9, z + 15.2)], seg=30, bid=bid)
    stamp(carver(H), figure(3), At(x, y, z + 15.2, at.yaw), 6.2, bid, (1.0, 1.0, 1.0), kind=LR.GILT)
    K.lathe(B, x, y, [(0.7, z + 1.6), (0.9, z + 2.8), (1.9, z + 3.6), (2.0, z + 4.0), (1.4, z + 3.9)], seg=18, bid=bid)
    B.cur.update(kind=k0, col=c0)
    H.lamp(x, y, z + 4.9, 'beacon', K.FIRE)
    for i in range(4):                                            # lamps along the terraces
        a = math.pi / 4 + math.pi / 2 * i
        q = at.p(11.0 * math.cos(a), 11.0 * math.sin(a), h1 + 5.0)
        H.lamp(q[0], q[1], q[2], 'stand', E.HONEY)
    return zt + 21.4


def monopteros(H, at, n=8, r=3.4, hc=5.2, order='corinthian', col=PALE, roof=None, bid=0.4, fig=None, steps=3):
    """a small round temple: a ring of columns under a cone of tiles"""
    B = H.B
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur.update(kind=MARBLE, col=col, open=None)
    x, y, z = at.x, at.y, at.z
    pr = [(r + 1.6 + 0.4 * steps, z - 5.0)]
    for i in range(steps):
        rr = r + 1.6 + 0.4 * (steps - 1 - i)
        pr += [(rr, z - 0.28 * (steps - i)), (rr, z - 0.28 * (steps - 1 - i))]
    K.lathe(B, x, y, pr, seg=36, bid=bid)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        column(B, At(x + r * math.cos(a), y + r * math.sin(a), z, a + math.pi / 2), hc / 19.0, hc, order, col, None, True, bid)
    ring = [(x + (r + hc / 19.0) * math.cos(2 * math.pi * i / 30), y + (r + hc / 19.0) * math.sin(2 * math.pi * i / 30)) for i in range(30)]
    entablature(B, ring, z + hc, hc * 0.22, order, True, bid, col, hc / 9.0, 0.3, 1)
    rc = roof or TERRA[0]
    R_ = r + hc * 0.17
    for i in range(20):
        a0, a1 = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
        P = [(x + R_ * math.cos(q), y + R_ * math.sin(q), z + hc * 1.22) for q in (a0, a1)] + [(x + 0.35 * math.cos(q), y + 0.35 * math.sin(q), z + hc * 1.22 + R_ * 0.55) for q in (a1, a0)]
        tiles(B, P, 0.12, bid, rc, 0.62, (0.2, 0.1))
    if fig is not None:
        pedestal(B, at, 1.3, 1.2, bid, None, col)
        stamp(carver(H), figure(fig), at.sub(0, 0, 1.2), hc * 0.55, bid, (1, 1, 1), kind=LR.GILT)
    B.cur.update(kind=k0, col=c0)
    H.lamp(x, y - 0.5 * r, z + hc * 0.6, 'stoa', E.GOLD)


def causeway(H, P, wide, z1, spans, col=TRAV, bid=0.3):
    """a mole across the water: a road on a wall, with arched bridges in it. P: its line (left to right as the eye sees it); spans: [(from, to, arches)] in shares of
    its length"""
    B, r = H.B, H.rnd
    L_ = [0.0]
    for p, q in zip(P[:-1], P[1:]):
        L_.append(L_[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    tot = L_[-1]

    def at_(s):
        i = min(max(int(np.searchsorted(L_, s, side='right')) - 1, 0), len(P) - 2)
        t = (s - L_[i]) / (L_[i + 1] - L_[i])
        return P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t
    marks = sorted({0.0, tot} | {s * tot for q in spans for s in q[:2]} | set(L_))
    for s0, s1 in zip(marks[:-1], marks[1:]):
        if s1 - s0 < 0.5:
            continue
        (x0, y0), (x1, y1) = at_(s0 + 1e-6), at_(s1 - 1e-6)
        ln = math.hypot(x1 - x0, y1 - y0)
        f = At(x0, y0, 0.0, math.atan2(y1 - y0, x1 - x0))
        sp = [q for q in spans if q[0] * tot <= (s0 + s1) / 2 <= q[1] * tot]
        ops = []
        if sp:
            n = sp[0][2]
            b = ln / n
            ops = [T.op((i + 0.5) * b - b * 0.36, (i + 0.5) * b + b * 0.36, -1.5, z1 - 1.0, min(b * 0.36, z1 + 0.2), open_=True, frame=0.45, sill=False) for i in range(n)]
        T.facade(B, f, ln, -3.0, z1, ops, bid, LR.STONE, col, wide, tuple(c * 1.08 for c in col), 1)
        T.facade(B, f.sub(ln, wide, 0.0, math.pi), ln, -3.0, z1, [dict(o) for o in ops[::-1]], bid, LR.STONE, col, 0.6, col, 1) if sp else None
        E.slab(B, f, -0.1, ln + 0.1, -0.35, wide + 0.35, z1, z1 + 0.35, bid, MARBLE, tuple(c * 1.08 for c in col))
        E.slab(B, f, -0.1, ln + 0.1, -0.25, 0.25, z1 + 0.35, z1 + 1.25, bid, MARBLE, tuple(c * 1.08 for c in col))
        for i in range(int(ln / 22.0)):
            if r.random() < 0.8:
                lampstand(H, f.sub(ln * (i + 0.5) / int(ln / 22.0), 0.8, z1 + 0.35), 3.6)
