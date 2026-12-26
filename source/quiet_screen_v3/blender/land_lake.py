"""The lake (25 December 2026), for the four simple scenes of the Quiet Screen, in every app: Moonlit lake, Moon in mist, Dusk and Lantern.

One quiet lake serves all four: still water between low wooded hills, seen from a small boat. No town, no lamp, nothing that asks for
anything. On the left a wooded point comes down to the water, close by; a small island of granite with a few firs stands right of the
middle; behind it a headland from the right; far down the lake the hills part, and the moon stands over that gap (the screen draws the
moon, the mist, the last light and the lantern; this file makes only the land, by Day and by Night).

The trees are photo scans (a fir, a broad tree whose leaves take the greens and a little of the gold of early autumn), some sixty
thousand of them on the hills; the rocks are scans too (Poly Haven, CC0). The lake is this file's own: no place is copied.

usage: python land_lake.py OUT_DIR [look|draft|test|final|check]      (Blender 5.3 as a Python module: pip install bpy)
  look: one picture for the eye (OUT_DIR/look_day.png or look_night.png), quickly
LAND_ASSETS: the scans (tools/fetch_assets.sh, tools/fetch_hidden.py); LAND_DAY=1: by day
writes OUT_DIR/channels.npz and info.json, for land_export.py
"""
import sys, os, math, random, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import land_lib as L
import land_real as LR
import land_wild as W

LR.TEX.update(mossy_rock=3.0, forest_ground_04=3.2)
LR.install()
# by day: the sun of a late afternoon, behind the eye and to the right, low enough for each tree to stand out from the next
LR.SUN_EL, LR.SUN_COL, LR.SUN_AZ = 27.0, (1.0, 0.86, 0.67), 146.0
LR.CLEAR = 40

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_lake'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'final'
DAY = os.environ.get('LAND_DAY') == '1'
SPP = dict(draft=dict(moon=28, depth=2), test=dict(moon=56, depth=4), final=dict(moon=128, depth=8)).get(MODE, dict(moon=16, depth=2))
os.makedirs(OUT, exist_ok=True)
rnd, rng = random.Random(77), np.random.default_rng(77)
nz, nz2 = L.Noise(19), L.Noise(503)
S = L.smooth
MOON = (3.5, 17.0)          # where the night's light comes from: over the gap, beyond the trees, so that their edges catch it
DEG = 180.0 / math.pi

# ---------- the lake's shores: bearing (degrees), the near edge and the far edge of each piece of land (metres from the eye) ----------
POINT = np.array([(-62.0, 118.0, 960.0, 26.0), (-44.0, 140.0, 780.0, 23.0), (-36.0, 162.0, 640.0, 20.0), (-28.0, 198.0, 505.0, 15.0), (-22.0, 238.0, 408.0, 9.5),
                  (-18.0, 272.0, 356.0, 5.5), (-15.4, 300.0, 330.0, 2.6), (-14.2, 315.0, 315.0, 1.2)])
POINT[:, 1:3] *= 1.22       # a little farther off than first drawn: lower hills, a wider and calmer lake (26 December 2026)
HEAD = np.array([(13.4, 668.0, 668.0, 1.5), (14.6, 640.0, 700.0, 4.0), (17.0, 596.0, 800.0, 11.0), (21.0, 536.0, 930.0, 24.0), (27.0, 466.0, 1130.0, 44.0), (34.0, 398.0, 1280.0, 62.0),
                 (44.0, 330.0, 1430.0, 78.0), (62.0, 280.0, 1500.0, 84.0)])
FAR = np.array([(-62.0, 1420.0, 300.0), (-40.0, 1500.0, 300.0), (-28.0, 1590.0, 262.0), (-18.0, 1720.0, 205.0), (-10.0, 1900.0, 150.0), (-4.0, 2180.0, 92.0), (0.0, 2520.0, 52.0),
                (3.5, 2760.0, 30.0), (7.0, 2600.0, 48.0), (12.0, 2200.0, 104.0), (18.0, 1900.0, 176.0), (27.0, 1680.0, 248.0), (40.0, 1540.0, 300.0), (62.0, 1450.0, 310.0)])
ISLE = (9.6, 226.0, 9.5)    # the island: bearing, distance, half its length


def polar(X, Y):
    return np.degrees(np.arctan2(X, Y)), np.hypot(X, Y)


def piece(T, R, tab, wob, seed):
    """how far inland of a piece of land's water's edge a point is (metres; below 0: in the lake), and its height there"""
    w = wob * (nz.fbm(T * 0.55 + seed, T * 0.0 + 3.1, 5) - 0.5) * 2.0
    # past the bearings of its table there is only the lake (the last row, taken on, drew a bar of ground right across the water)
    out = np.maximum(tab[0, 0] - T, T - tab[-1, 0])
    if tab.shape[1] == 4:
        n, f, h = (np.interp(T, tab[:, 0], tab[:, k]) for k in (1, 2, 3))
        s = np.minimum(R - n - w, f + w - R)
    else:
        n, h = np.interp(T, tab[:, 0], tab[:, 1]), np.interp(T, tab[:, 0], tab[:, 2])
        s = R - n - w
    return np.where(out > 0.0, -99.0, s), h


def land_h(X, Y):
    """the ground's height over the water (the lake's bed is below 0)"""
    T, R = polar(X, Y)
    out = np.full(np.broadcast(X, Y).shape, -3.0)
    n1 = nz.fbm(X / 74.0 + 5.0, Y / 74.0 + 1.0, 5)
    n2 = nz2.fbm(X / 420.0 + 2.0, Y / 420.0 + 7.0, 5)
    fine = nz2.fbm(X / 9.0, Y / 9.0, 4) - 0.5
    for tab, wob, seed, w_, broad in ((POINT, 9.0, 1.3, 120.0, n1), (HEAD, 16.0, 6.1, 420.0, n2)):
        s, h = piece(T, R, tab, wob, seed)
        q = -2.2 * S(0.0, -14.0, s) + 0.9 * S(-1.5, 5.0, s) + h * S(-6.0, w_, s) * (0.52 + 0.96 * broad) + 0.9 * fine * S(0.0, 6.0, s)
        out = np.maximum(out, np.where(s > -14.0, q, -3.0))
    s, h = piece(T, R, FAR, 46.0, 11.7)
    rid = nz2.fbm(X / 760.0 + 3.7, Y / 760.0 + 0.4, 6)
    q = -1.5 * S(0.0, -40.0, s) + 1.4 * S(-3.0, 18.0, s) + h * S(-20.0, 1500.0, s) ** 0.80 * (0.34 + 1.32 * rid) + 5.0 * (n1 - 0.5) * S(0.0, 160.0, s)
    out = np.maximum(out, np.where(s > -40.0, q, -3.0))
    return out


def range_h(X, Y):
    """the ranges beyond, one behind another, bluer with each; lower over the gap"""
    T, R = polar(X, Y)
    r1 = nz.ridged(X / 2600.0 + 1.1, Y / 2600.0 + 4.2, 6)
    r2 = nz2.ridged(X / 3900.0 + 6.3, Y / 3900.0 + 2.2, 6)
    dip = 1.0 - 0.52 * np.exp(-((T - 3.0) / 6.5) ** 2)
    side = 0.80 + 0.35 * S(4.0, 26.0, np.abs(T - 3.0))
    a = 300.0 * S(4300.0, 6200.0, R) * S(9000.0, 6600.0, R) * (0.42 + 0.95 * r1)
    b = 620.0 * S(8200.0, 11500.0, R) * (0.40 + 0.92 * r2)
    return (a * dip + b * (0.55 + 0.45 * dip)) * side - 24.0


sc = L.reset()
L.setup_camera(sc)

# ---------- the ground ----------
print('land', flush=True)
M_NEAR = LR.ground('shore', (0.085, 0.066, 0.040), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.20, 0.19, 0.175), grass=('aerial_grass_rock',),
                   grass_col=(0.080, 0.092, 0.034), grass_share=0.70, slope=(0.60, 0.84), rock_scale=6.0, macro=0.30, relief=(3.0, 0.4))
M_HILL = LR.ground('hills', (0.030, 0.036, 0.016), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.18, 0.17, 0.155), grass=('aerial_grass_rock',),
                   grass_col=(0.034, 0.044, 0.018), grass_share=0.8, slope=(0.45, 0.70), rock_scale=16.0, macro=0.30, relief=(12.0, 0.6))


def range_mat():
    """far wooded ranges: the dark of a forest seen from miles away, its crowns a fine unevenness, paler clearings and a few bare faces"""
    m = L.new_mat('range')
    N = L.Nodes(m)
    geo = N.n('ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    n1 = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 420.0, 7.0, 0.60).outputs['Factor']
    n2 = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 26.0, 4.0, 0.62).outputs['Factor']
    col = LR.cmix(N, LR.smoothstep(N, n1, 0.36, 0.66), (0.022, 0.032, 0.016), (0.052, 0.060, 0.026))
    col = LR.cscale(N, col, N.math('ADD', 0.45, N.math('MULTIPLY', n2, 1.10)))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 1.0
    bn.inputs['Distance'].default_value = 16.0
    N.link(n2, bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


M_RANGE = range_mat()
W0 = math.radians(47.0)


def fan(name, ths, rs, mat):
    """the land between two distances, without the lake's bed"""
    TH, R = np.meshgrid(ths, rs)
    X, Y = R * np.sin(TH), R * np.cos(TH)
    Z = land_h(X, Y)
    F = L.grid_faces(len(rs), len(ths))
    F = F[(Z > -1.2).reshape(-1)[F].any(1)]
    L.mesh_object(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat, smooth_shade=True)


fan('near', np.linspace(-W0, W0, 1500), np.concatenate([np.arange(112.0, 420.0, 1.6), np.arange(420.0, 1010.0, 3.4)]), M_NEAR)
fan('hills', np.linspace(-W0, W0, 1300), np.concatenate([np.arange(1006.6, 3000.0, 8.0), np.geomspace(3008.0, 4700.0, 110)]), M_HILL)
L.polar_terrain('ranges', 0, 0, 0, 0, 0, 0, lambda X, Y: range_h(X, Y) - np.hypot(X, Y) ** 2 / (2 * 6371000.0), M_RANGE, ths=np.linspace(-W0, W0, 1700),
                rs=np.geomspace(4300.0, 17000.0, 420))


def water():
    """the lake's own surface, as a cut: what lies under it (the bed, the feet of the rocks and the reeds) is left out of the picture, and the
    screen's living water shows there. Without it the bed stood dry and pale along every bank"""
    m = L.new_mat('water')
    N = L.Nodes(m)
    N.link(N.n('ShaderNodeHoldout').outputs[0], N.out.inputs['Surface'])
    q = 26000.0
    L.mesh_object('water', np.array([(-q, -q, -0.02), (q, -q, -0.02), (q, q, -0.02), (-q, q, -0.02)]), np.array([(0, 1, 2, 3)]), m)


water()


def ISLE_h(X, Y):
    """the island: a low back of granite, longer than it is wide"""
    a = math.radians(ISLE[0])
    cx, cy = ISLE[1] * math.sin(a), ISLE[1] * math.cos(a)
    dx, dy = X - cx, Y - cy
    u, v = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    d = np.hypot(u / ISLE[2], v / (ISLE[2] * 0.62)) + 0.34 * (nz.fbm(X / 4.2 + 9.0, Y / 4.2, 4) - 0.5)
    return -1.6 + 3.0 * S(1.12, 0.18, d) + 0.5 * (nz2.fbm(X / 2.1, Y / 2.1, 4) - 0.5) * S(1.2, 0.6, d)


ia = math.radians(ISLE[0])
gx = np.arange(-15.0, 15.01, 0.24)
IX, IY = np.meshgrid(ISLE[1] * math.sin(ia) + gx, ISLE[1] * math.cos(ia) + gx)
M_ISLE = LR.ground('isle', (0.075, 0.062, 0.040), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.255, 0.245, 0.225), grass=('aerial_grass_rock',),
                   grass_col=(0.085, 0.095, 0.036), grass_share=0.42, slope=(0.72, 0.94), rock_scale=2.6, macro=0.30, relief=(1.2, 0.4))
L.mesh_object('isle', np.stack([IX, IY, ISLE_h(IX, IY)], -1).reshape(-1, 3), L.grid_faces(len(gx), len(gx)), M_ISLE, smooth_shade=True)

# ---------- the rocks along the water ----------
print('rocks', flush=True)
RK = W.Rocks(sc)
SZ = dict(boulder=1.0, round1=8.3, round2=20.2)                   # (how wide each scan is, metres)


def shore_r(tab, wob, seed, az):
    """the distance of a piece of land's near water's edge at a bearing"""
    t = np.array([az])
    return float(np.interp(az, tab[:, 0], tab[:, 1]) + wob * (nz.fbm(t * 0.55 + seed, t * 0.0 + 3.1, 5)[0] - 0.5) * 2.0)


for k in range(150):
    az = rnd.uniform(-44.0, -14.8)
    r = shore_r(POINT, 9.0, 1.3, az) + rnd.uniform(-2.6, 2.2)
    key, big = ('boulder', rnd.uniform(0.7, 2.2)) if rnd.random() < 0.72 else ('round1', rnd.uniform(0.16, 0.42))
    a = math.radians(az)
    RK.place(key, r * math.sin(a), r * math.cos(a), -0.45 * big if key == 'boulder' else -0.6, big * rnd.uniform(0.8, 1.3), big, big * rnd.uniform(0.6, 1.0), rnd.uniform(-3.1, 3.1))
for k in range(70):
    az = rnd.uniform(14.0, 43.0)
    r = shore_r(HEAD, 16.0, 6.1, az) + rnd.uniform(-3.0, 3.0)
    big = rnd.uniform(1.2, 3.4)
    a = math.radians(az)
    RK.place('boulder', r * math.sin(a), r * math.cos(a), -0.45 * big, big * rnd.uniform(0.8, 1.4), big, big * rnd.uniform(0.6, 1.0), rnd.uniform(-3.1, 3.1))
for (du, dv, key, sx, sz) in ((-6.8, -4.2, 'round1', 0.62, 0.50), (3.6, -5.0, 'round1', 0.80, 0.42), (8.4, -1.0, 'boulder', 1.9, 1.3), (-9.0, 0.6, 'boulder', 1.5, 1.0), (0.4, -5.6, 'boulder', 1.3, 0.9),
                            (10.6, 1.4, 'boulder', 0.9, 0.6), (-11.4, -1.6, 'boulder', 0.8, 0.5)):
    x = ISLE[1] * math.sin(ia) + du * math.cos(ia) + dv * math.sin(ia)
    y = ISLE[1] * math.cos(ia) - du * math.sin(ia) + dv * math.cos(ia)
    RK.place(key, x, y, -0.55 if key == 'boulder' else -0.8, sx, sx, sz, rnd.uniform(-0.6, 0.6))

# ---------- the woods ----------
print('trees', flush=True)
TP = W.Trees(sc)
for k in ('fir', 'jac', 'tree3'):
    TP.load(k)
FIRS = ((0.500, 0.90, 1.15), (0.510, 0.80, 1.45), (0.490, 0.94, 1.80))                 # (turn of hue, strength, lightness) of each stand's leaves
LEAF = ((0.500, 0.84, 1.10), (0.476, 0.92, 1.50), (0.522, 0.78, 1.30))                 # greens
GOLD = ((0.418, 1.00, 1.75), (0.388, 1.04, 1.55))                                       # the first of the autumn
COUNT = {}


def child(kind, tint):
    ob = bpy.data.objects.new('%s_%s' % (kind, abs(hash(tint)) % 99999), TP.mesh[kind])
    ob.color = (tint[0], tint[1], tint[2], 1.0)
    return ob


def wood(name, X, Y, Z, hf, hb, fir_share, gold):
    """a wood: at each point a fir or a broad tree, in stands (the noise), each its own height and turn"""
    n = len(X)
    if n == 0:
        return
    stand = nz.fbm(X / 130.0 + 7.7, Y / 130.0 + 2.9, 4)
    q = np.argsort(np.argsort(stand + rng.normal(0.0, 0.06, n))) / max(n - 1, 1)
    is_fir = q < fir_share
    au = rng.random(n) < gold * (0.35 + 1.3 * nz2.fbm(X / 90.0, Y / 90.0 + 4.0, 3))
    pick = rng.integers(0, 1000, n)
    yaw = rng.uniform(0.0, 2 * math.pi, n)
    tall = np.where(is_fir, hf * rng.normal(1.0, 0.17, n).clip(0.55, 1.42), hb * rng.normal(1.0, 0.16, n).clip(0.6, 1.4))
    for kind, sel, tints in (('fir', is_fir, FIRS), ('jac', ~is_fir & ~au, LEAF), ('jac', ~is_fir & au, GOLD)):
        for i, t in enumerate(tints):
            m = sel & (pick % len(tints) == i)
            if not m.any():
                continue
            W.scatter(sc, '%s_%s%d_%s' % (name, kind, i, 'g' if tints is GOLD else 'n'), child(kind, t), np.stack([X[m], Y[m], Z[m] - 0.25], -1), tall[m] / TP.h[kind], yaw[m])
            COUNT[kind] = COUNT.get(kind, 0) + int(m.sum())


def sow(t0, t1, r0, r1, step, tab, wob, seed, depth):
    """points a step apart, on a grid turned out of true, over a piece of land; no farther inland than depth"""
    x0, x1 = -r1 * math.sin(math.radians(max(abs(t0), abs(t1)))), r1 * math.sin(math.radians(max(abs(t0), abs(t1))))
    gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(r0 * 0.6, r1, step))
    X, Y = gx.reshape(-1) + rng.uniform(-0.46, 0.46, gx.size) * step, gy.reshape(-1) + rng.uniform(-0.46, 0.46, gx.size) * step
    T, R = polar(X, Y)
    ok = (T > t0) & (T < t1) & (R > r0) & (R < r1)
    X, Y, T, R = X[ok], Y[ok], T[ok], R[ok]
    s, h = piece(T, R, tab, wob, seed)
    ok = (s > 1.6) & (s < depth)
    X, Y, s = X[ok], Y[ok], s[ok]
    Z = land_h(X, Y)
    ok = Z > 0.42
    return X[ok], Y[ok], Z[ok], s[ok]


X, Y, Z, s = sow(-46.0, -13.0, 115.0, 960.0, 5.4, POINT, 9.0, 1.3, 260.0)
wood('point', X, Y, Z, 20.5, 14.5, 0.58, 0.16)
# young trees and bushes at the wood's edge, so that no bare stems stand along the water
X, Y, Z, s = sow(-46.0, -13.0, 115.0, 960.0, 3.1, POINT, 9.0, 1.3, 13.0)
wood('edge', X, Y, Z, 7.0, 5.4, 0.36, 0.20)
X, Y, Z, s = sow(13.0, 46.0, 280.0, 1500.0, 6.2, HEAD, 16.0, 6.1, 620.0)
wood('head', X, Y, Z, 20.0, 15.5, 0.55, 0.14)
X, Y, Z, s = sow(13.0, 46.0, 280.0, 1500.0, 4.6, HEAD, 16.0, 6.1, 16.0)
wood('head_edge', X, Y, Z, 8.0, 6.5, 0.40, 0.18)
X, Y, Z, s = sow(-46.0, 46.0, 1400.0, 3900.0, 11.0, FAR, 46.0, 11.7, 1500.0)
wood('far', X, Y, Z, 22.0, 17.5, 0.55, 0.12)
X, Y, Z, s = sow(-46.0, 46.0, 1400.0, 3000.0, 6.5, FAR, 46.0, 11.7, 34.0)
wood('far_edge', X, Y, Z, 13.0, 11.0, 0.45, 0.16)
# the island's firs: a few old ones close together, leaning a little from the wind, and young ones beside them
for (du, dv, h, kind, lean) in ((-3.4, 0.4, 13.5, 'fir', 0.05), (-0.9, 1.0, 17.0, 'fir', 0.02), (1.5, -0.4, 11.5, 'fir', 0.06), (3.9, 0.6, 14.6, 'fir', 0.04), (5.6, -0.8, 7.8, 'fir', 0.07),
                               (-5.4, -0.7, 8.8, 'fir', 0.03), (0.4, 2.2, 14.0, 'fir', 0.03), (-2.2, -1.6, 6.4, 'fir', 0.04), (2.9, -1.8, 5.6, 'fir', 0.05), (-4.4, 1.6, 10.6, 'fir', 0.05),
                               (-6.9, 0.3, 3.8, 'jac', 0.0), (0.4, -2.4, 3.6, 'jac', 0.0), (6.9, 0.4, 3.2, 'jac', 0.0), (4.6, -2.2, 2.8, 'jac', 0.0), (-3.6, -2.6, 2.6, 'jac', 0.0)):
    x = ISLE[1] * math.sin(ia) + du * math.cos(ia) + dv * math.sin(ia)
    y = ISLE[1] * math.cos(ia) - du * math.sin(ia) + dv * math.cos(ia)
    TP.place(kind, x, y, float(ISLE_h(np.array(x), np.array(y))) - 0.15, h, rnd.uniform(0, 6.28), lean, rnd.uniform(0.85, 1.1), FIRS[rnd.randrange(3)] if kind == 'fir' else GOLD[0])
print('  trees', COUNT, flush=True)

# ---------- reeds in the shallows ----------
print('reeds', flush=True)


def reed_mat():
    m = L.new_mat('reed')
    N = L.Nodes(m)
    v = LR.attr(N, 'v')
    oi = N.n('ShaderNodeObjectInfo').outputs['Random']
    col = LR.cmix(N, v, (0.075, 0.082, 0.026), (0.240, 0.178, 0.078))
    col = LR.cscale(N, col, N.math('ADD', 0.72, N.math('MULTIPLY', oi, 0.55)))
    d, t = N.n('ShaderNodeBsdfDiffuse'), N.n('ShaderNodeBsdfTranslucent')
    N.link(col, d.inputs['Color'])
    N.link(col, t.inputs['Color'])
    mx = N.n('ShaderNodeMixShader', 0.35, d.outputs[0], t.outputs[0])
    N.link(mx.outputs[0], N.out.inputs['Surface'])
    return m


def clump(seed, n=34):
    """a clump of reeds: blades two metres tall, bent over a little at their ends, some with a dark head"""
    r = np.random.default_rng(seed)
    V, F, A = [], [], []
    for i in range(n):
        x, y = r.normal(0.0, 0.62, 2)
        h, yaw, bend = 2.1 * r.beta(3.2, 1.9), r.uniform(0, 6.283), r.uniform(0.05, 0.60)
        w = r.uniform(0.008, 0.016)
        cx, sx = math.cos(yaw), math.sin(yaw)
        b = len(V)
        for j in range(5):
            f = j / 4.0
            ww = w * (1.0 - 0.8 * f)
            px, py, pz = x + cx * bend * f * f, y + sx * bend * f * f, h * (f - 0.12 * bend * f * f)
            V += [(px - sx * ww, py + cx * ww, pz), (px + sx * ww, py - cx * ww, pz)]
            A += [f, f]
        F += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(4)]
    ob = L.mesh_object('reeds%d' % seed, np.array(V), np.array(F), M_REED, point_attrs=dict(v=('FLOAT', np.array(A))))
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    return ob


M_REED = reed_mat()
for i, (tab, wob, seed, t0, t1, n) in enumerate(((POINT, 9.0, 1.3, -45.0, -15.2, 5200), (HEAD, 16.0, 6.1, 14.6, 45.0, 2600))):
    T = rng.uniform(t0, t1, n)
    inw = -5.5 + 6.1 * rng.beta(1.6, 1.2, n)
    r = np.interp(T, tab[:, 0], tab[:, 1]) + wob * (nz.fbm(T * 0.55 + seed, T * 0.0 + 3.1, 5) - 0.5) * 2.0 + inw
    bed = S(0.535 + 0.045 * i, 0.640 + 0.045 * i, nz2.fbm(T * 0.95 + 3.0 * i, T * 0.0 + 1.0, 4))      # a few beds with open shore between them, fewer on the headland
    rag = nz.value(T * 9.0, T * 0.0 + 5.5)                                           # and never one even hedge
    on = rng.random(n) < bed * (0.25 + 0.75 * rag)
    a = np.radians(T[on])
    P = np.stack([r[on] * np.sin(a), r[on] * np.cos(a), np.full(on.sum(), -0.32)], -1)
    tall = (0.42 + 0.60 * bed[on]) * (0.70 + 0.50 * rag[on]) * rng.uniform(0.8, 1.2, on.sum())
    for k in range(3):
        m = np.arange(len(P)) % 3 == k
        W.scatter(sc, 'reedbed%d%d' % (i, k), clump(10 * i + k + 1), P[m], tall[m], rng.uniform(0, 6.283, m.sum()))

# ---------- the light ----------
moon = L.sun(sc, MOON[0], MOON[1], 0.0, colour=(0.76, 0.83, 1.0, 1.0), angle_deg=1.2)
moon['on'] = 1.35
# the whole night sky under a full moon gives about a sixth of the moon's own light (an estimate): with the moon beyond the hills, that is what
# shows the woods this side of them
SKY = (0.050, 0.069, 0.128, 1.0)
bg = L.setup_world(sc, SKY, 1.0)
LA = L.Lamps()              # none: a quiet lake
json.dump(dict(scene='lake', haze_km=6.0, moon_colour=(0.76, 0.83, 1.0)), open(os.path.join(OUT, 'info.json'), 'w'))
if MODE == 'check':
    sys.exit(0)
print('render', flush=True)
if MODE == 'look':
    W.look(sc, moon, bg, LA, OUT, DAY, *((LR.SUN_AZ, LR.SUN_EL) if DAY else MOON), moon_e=1.35, sky_night=(SKY[0] * 1.2, SKY[1] * 1.2, SKY[2] * 1.2, 1.0), stops=1.6)
    sys.exit(0)
LR.render_all(sc, OUT, moon, bg, 0.9, LA, SPP)
