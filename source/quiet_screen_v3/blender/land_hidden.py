"""The hidden valley of the elves (25 December 2026), for the Quiet Screen of every app: a city on the ledges of a deep gorge, over the
water, seen from a small boat's height on the lake.

The owner's words: of the first draft of a hidden valley (20 December 2026), "I kind of liked this look, granted it does need a lot of
refinements but it had this whimsy ethereal outerworld look that I want"; with eleven pictures (21 December 2026), "Please use these
pictures as inspiration for the Elven valley and its open explorable, interactive and navigable open world city". Qualities are taken
from the pictures (halls with steep swept roofs on ledges of rock, galleries over falling water, veils of water down sheer walls, a
long thin bridge, slim towers, open round pavilions, autumn gold among dark firs, low gold light and blue shade). The valley, its
plan, its halls and everything in it are this file's own design; it copies no film, drawing or book and takes no name from them.

What it shows. On the left, a wide ledge some 25 m over the lake: a curved gallery of tall arches from under which water falls into
the lake, a great hall with a branching window in its gable, a long hall with a cross gable, a slim tower with an open lantern room,
an open lace-domed pavilion on a pillar of rock; more halls on two ledges above, among gold and amber trees. Across the gorge's mouth,
one long thin bridge on a single tall arch; up the gorge, a broad fall in the haze. On the right, a lower ledge: a pavilion with a
copper dome, a hall, a long hall, a tower, water falling between them. Behind, the gorge's walls of grey rock, wooded on their
ledges, with long veils of water; far off, one snowy peak.

The rocks are photo scans (Poly Haven, CC0): sea cliffs of grey limestone and a mountainside, set as the gorge's walls. The trees are
photo scans too (firs, a jacaranda whose leaves are turned to autumn, small island trees). The halls are elven_kit's shapes.

usage: python land_hidden.py OUT_DIR [look|draft|test|final|check|water]      (Blender 5.3 as a Python module: pip install bpy)
  look: one picture for the eye (OUT_DIR/look_day.png or look_night.png), quickly
  water: only where the falling water is, put into channels already there
LAND_ASSETS: the scans (tools/fetch_assets.sh, and tools/fetch_hidden.py for the ones only this scene uses); LAND_DAY=1: by day
writes OUT_DIR/channels.npz, falls.json and info.json, for land_export.py
"""
import sys, os, math, random, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import land_lib as L
import land_kit as K
import land_real as LR
import elven_kit as E
from elven_kit import At

LR.TEX.update(roof_slates_02=3.0, mossy_rock=3.0, forest_ground_04=3.2)
LR.install()
# by day: a low gold sun from the right and a little behind the eye, raking over the ledges
LR.SUN_EL, LR.SUN_COL, LR.SUN_AZ = 15.0, (1.0, 0.75, 0.47), 139.0
LR.CLEAR = 56            # sheets of mist before sheets of water: too few, and the picture goes black in blocks behind them

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_elven'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'final'
DAY = os.environ.get('LAND_DAY') == '1'
SPP = dict(draft=dict(moon=24, glow=48, emit=8, depth=2), test=dict(moon=48, glow=96, emit=16, depth=4),
           final=dict(moon=128, glow=224, emit=32, depth=8)).get(MODE, dict(moon=16, glow=32, emit=8, depth=2))
os.makedirs(OUT, exist_ok=True)
rnd = random.Random(2512)
nz, nz2 = L.Noise(41), L.Noise(977)
S = L.smooth


# ---------- the land ----------
# the ledges' front edges, over the water: (x, y), left and right of the gorge's mouth; past |x| 140, the two rock portals
EDGE_L = np.array([(-420.0, 60.0), (-300.0, 118.0), (-232.0, 164.0), (-186.0, 202.0), (-162.0, 225.0), (-148.0, 240.0), (-139.0, 251.0), (-128.0, 257.0), (-118.0, 260.5), (-104.0, 266.5),
                   (-78.0, 279.0), (-60.0, 291.0), (-46.0, 302.0), (-36.0, 322.0)])
EDGE_R = np.array([(33.0, 326.0), (42.0, 309.0), (56.0, 300.0), (76.0, 294.0), (102.0, 284.0), (118.0, 275.0), (134.0, 266.0), (145.0, 258.0), (154.0, 246.0), (188.0, 206.0),
                   (234.0, 164.0), (300.0, 118.0), (420.0, 60.0)])
# how high the ledges stand along them
HB_L = np.array([(-420.0, 34.0), (-230.0, 36.0), (-149.0, 35.0), (-143.0, 27.0), (-139.0, 13.0), (-135.0, 19.0), (-130.0, 27.0), (-118.0, 29.5), (-70.0, 29.6), (-62.0, 27.0),
                 (-54.0, 24.5), (-44.0, 23.5), (-36.0, 21.0)])
HB_R = np.array([(30.0, 15.0), (38.0, 18.5), (50.0, 19.5), (58.0, 24.0), (90.0, 24.6), (95.0, 21.0), (100.0, 15.0), (105.0, 20.0), (113.0, 26.0), (131.0, 27.0), (140.0, 23.0),
                 (145.0, 12.0), (151.0, 27.0), (158.0, 32.0), (232.0, 34.0), (420.0, 32.0)])
# how high the gorge's walls behind the city stand against the sky: (bearing, degrees up); low in the middle, where the words are
TOP = np.array([(-46.0, 14.7), (-38.0, 14.5), (-31.0, 14.4), (-26.0, 13.4), (-22.0, 14.1), (-18.5, 12.8), (-16.0, 13.0), (-13.8, 11.0), (-11.6, 8.8), (-9.4, 7.7), (-7.6, 5.6), (-6.2, 2.6),
                (6.6, 2.6), (7.8, 5.4), (9.6, 7.3), (11.8, 8.7), (13.8, 10.6), (16.2, 12.5), (19.0, 13.2), (22.5, 14.2), (26.0, 13.1), (30.0, 14.2), (38.0, 14.6), (46.0, 14.7)])
RAV = ((-20.6, 1.25), (-12.9, 0.95), (-25.6, 0.9), (13.6, 0.95), (19.4, 1.2), (25.2, 0.9))          # ravines in the slopes: (bearing, half width in degrees)
WALL_R = 438.0
PADS = []            # (x, y, radius, height): the ground made level under each building


def edge(x):
    x = np.asarray(x, float)
    y = np.where(x < 0.0, np.interp(x, EDGE_L[:, 0], EDGE_L[:, 1]), np.interp(x, EDGE_R[:, 0], EDGE_R[:, 1]))
    # never a straight line, except where the galleries stand
    k = np.maximum(S(-118.0, -124.0, x), np.maximum(S(-70.0, -64.0, x) * (x < 0), np.maximum(S(90.0, 95.0, x), S(58.0, 53.0, x) * (x > 0))))
    return y + k * (9.0 * (nz.fbm(x / 21.0, x * 0.0 + 7.7, 3) - 0.5) + 5.0 * (nz2.fbm(x / 7.0, x * 0.0 + 2.2, 2) - 0.5))


def gorge_half(y):
    """half the gorge's width, up its length"""
    return 34.0 + 26.0 * S(330.0, 620.0, y) + 0.10 * np.maximum(y - 620.0, 0.0)


def wall_z(az):
    """how high (m) the walls' tops stand, WALL_R away"""
    return L.CAM_H + WALL_R * np.tan(np.radians(np.interp(az, TOP[:, 0], TOP[:, 1])))


def ravine(X, Y, q):
    a = np.degrees(np.arctan2(X, Y))
    m = np.zeros_like(a)
    for (a0, w) in RAV:
        m = np.maximum(m, np.exp(-((a - a0 - 0.5 * np.sin(Y / 17.0 + a0)) / w) ** 2))
    return m * S(34.0, 60.0, q)


def land_h(X, Y, pads=True):
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    q = Y - edge(X)
    r = np.hypot(X, Y)
    az = np.degrees(np.arctan2(X, Y))
    ax = np.abs(X - 4.0)
    n1 = nz.fbm(X / 34.0 + 3.0, Y / 34.0, 4) - 0.5
    n2 = nz.fbm(X / 18.0, Y / 18.0, 4) - 0.5
    n3 = nz2.ridged(X / 60.0, Y / 60.0, 5) - 0.45
    base = np.where(X < 0.0, np.interp(X, HB_L[:, 0], HB_L[:, 1]), np.interp(X, HB_R[:, 0], HB_R[:, 1])) + 2.4 * n2
    side = np.where(X < 0.0, S(-33.0, -41.0, X), S(30.0, 38.0, X))
    # the slopes the city climbs, in terraces
    ter = 0.46 * np.clip(q + 26.0 * n1 - 34.0, 0.0, 130.0)
    f = ter / 8.5
    ter = 8.5 * (np.floor(f) + S(0.42, 0.95, f - np.floor(f)))
    ter = ter * (1.0 - 0.80 * ravine(X, Y, q)) * (0.30 + 0.70 * S(6.5, 13.5, np.abs(az)))
    P = np.where(X < 0.0, S(-139.0, -147.0, X), S(145.0, 153.0, X))
    port = (39.0 + 5.0 * n3) * S(27.0, 34.0, q + 7.0 * n1) + 6.0 * S(46.0, 96.0, q)
    h = (base + ter * (1.0 - P) + port * P) * S(0.0, 3.0, q) * side
    # behind the city, the ground the walls hold up
    wz = np.maximum(wall_z(az) - 7.0 + 5.0 * n2, 0.0) * S(WALL_R - 6.0, WALL_R + 8.0, r) * S(0.0, 14.0, ax - gorge_half(Y))
    h = np.maximum(h, wz)
    # up the gorge: its floor, its sides
    fl = -3.0 + 5.0 * S(640.0, 730.0, Y) + 40.0 * S(730.0, 1500.0, Y)
    gs = S(0.0, 46.0, ax - gorge_half(Y))
    rise = 34.0 * S(30.0, 230.0, ax - gorge_half(Y)) + 60.0 * S(200.0, 620.0, ax - gorge_half(Y))
    h = np.maximum(h, fl + (gs * 26.0 + rise) * S(470.0, 640.0, Y))
    h = h + 6.0 * n3 * S(44.0, 80.0, h) * S(2.0, 16.0, np.maximum(q, np.where(Y > 470.0, 20.0, 0.0)))
    # beyond, wooded hills
    th = np.radians(az)
    far = 175.0 * S(1100.0, 3600.0, r) * (0.55 + 0.75 * nz.fbm(X / 620.0 + 4.0, Y / 620.0, 5)) * (0.45 + 0.55 * S(0.03, 0.30, np.abs(th)))
    h = np.maximum(h, far)
    if pads:
        for (px, py, pr, pz) in PADS:
            k = 1.0 - S(pr, pr + 7.0, np.hypot(X - px, Y - py))
            h = h * (1.0 - k) + (pz - 0.25) * k
    return np.where((q < 0.0) & (np.abs(X) > 33.0) & (Y < 470.0), -3.0, np.where((np.abs(X) <= 38.0) & (Y < 420.0) & (side < 0.5), -3.0, h))


class Heights:
    """the land's heights on a fine net, read quickly"""
    def __init__(self, step=2.0):
        self.x = np.arange(-330.0, 330.1, step)
        self.y = np.arange(80.0, 640.0, step)
        X, Y = np.meshgrid(self.x, self.y)
        self.z = land_h(X, Y)
        self.s = step

    def __call__(self, x, y):
        fx, fy = np.clip((np.asarray(x, float) - self.x[0]) / self.s, 0, len(self.x) - 1.001), np.clip((np.asarray(y, float) - self.y[0]) / self.s, 0, len(self.y) - 1.001)
        i, j = np.floor(fx).astype(int), np.floor(fy).astype(int)
        u, v = fx - i, fy - j
        z = self.z
        return (z[j, i] * (1 - u) + z[j, i + 1] * u) * (1 - v) + (z[j + 1, i] * (1 - u) + z[j + 1, i + 1] * u) * v

    def slope(self, x, y, e=2.0):
        return np.hypot(self(x + e, y) - self(x - e, y), self(x, y + e) - self(x, y - e)) / (2 * e)


def gz(x, y):
    return float(land_h(np.array(float(x)), np.array(float(y))))


# the snowy peak at the gorge's far end: its bearing, its distance and its height (m)
PEAK = (-0.012, 11200.0, 1640.0)


MK = 0.36             # (how much nearer and smaller than PEAK says they are built)


def mount_h(X, Y):
    X, Y = X / MK, Y / MK
    th, r = L.bearing_dist(X, Y)
    rg = nz.ridged(X / 2300.0 + 2.1, Y / 2300.0 + 0.4, 7)
    side = 0.35 + 0.65 * S(0.08, 0.50, np.abs(th))
    cx, cy = PEAK[1] * math.sin(PEAK[0]), PEAK[1] * math.cos(PEAK[0])
    dx, dy = X - cx, Y - cy
    dx = dx + 520.0 * (nz.fbm(X / 1500.0 + 3.0, Y / 1500.0, 4) - 0.5) + 170.0 * (nz2.fbm(X / 380.0 + 1.0, Y / 380.0, 3) - 0.5)
    dy = dy + 520.0 * (nz.fbm(X / 1500.0 + 11.0, Y / 1500.0 + 5.0, 4) - 0.5)
    u, v = np.abs(dx * 0.84 + dy * 0.54) / np.where(dx < 0.0, 1350.0, 2050.0), np.abs(-dx * 0.54 + dy * 0.84) / 1900.0
    d = 0.74 * np.maximum(u, v) + 0.44 * np.minimum(u, v)
    crease = nz2.ridged(X / 560.0 + 1.3, Y / 560.0 + 8.1, 6) - 0.42
    horn = PEAK[2] * np.maximum(1.0 - d, 0.0) ** 1.34 * (1.0 + 0.44 * crease * S(0.03, 0.30, d))
    for (sx_, sy_, sr, sh) in ((1250.0, 250.0, 1500.0, 1010.0), (-1150.0, 500.0, 1300.0, 860.0), (2300.0, 900.0, 1500.0, 760.0), (-2200.0, 900.0, 1500.0, 640.0)):
        ds = np.hypot(dx - sx_, dy + sy_) / sr
        horn = np.maximum(horn, sh * np.maximum(1.0 - ds, 0.0) ** 1.15 * (1.0 + 0.55 * crease))
    return MK * (np.maximum((150.0 + 900.0 * rg * side) * S(4300.0, 7600.0, r), horn + 80.0 * rg) - 40.0)


sc = L.reset()
L.setup_camera(sc)

# ---------- the surfaces ----------
MATS = LR.materials(stone=('white_sandstone_blocks_02', 'large_sandstone_blocks_01'), tiles=('roof_slates_02',), stone_detail=0.55, stone_patch=0.12, macro=0.16)


def pane_mat(name='glass', E0=1.0):
    """window glass: dark, a little of the sky shining in it; lit from within, a warm room, brightest low (as land_real's openings, without
    their shutters)"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    fs = N.value(0.0, 'SPILL')
    LR.SPILL.append(fs)
    sep = N.n('ShaderNodeSeparateXYZ', N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector'])
    u, v = sep.outputs['X'], sep.outputs['Y']
    lit, col = LR.attr(N, 'lit'), LR.attr(N, 'col', 'Color')
    geo = N.n('ShaderNodeNewGeometry')
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.018, 0.017, 0.016, 1.0)
    b.inputs['Roughness'].default_value = 0.34 if DAY else 0.14
    # old glass is never flat: each pane throws the sky a little its own way
    wob = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 1.6, 3.0, 0.5).outputs['Factor']
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.25
    bn.inputs['Distance'].default_value = 0.10
    N.link(wob, bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    prof = N.math('MULTIPLY', N.math('ADD', 0.50, N.math('MULTIPLY', N.math('SUBTRACT', 1.0, v), 0.60)),
                  N.math('SUBTRACT', 1.0, N.math('MULTIPLY', N.math('ABSOLUTE', N.math('SUBTRACT', u, 0.5)), 0.6)))
    nn = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 1.1, 2.0, 0.5).outputs['Factor']
    s = N.math('MULTIPLY', N.math('MULTIPLY', N.math('MAXIMUM', lit, 0.0), prof), N.math('MULTIPLY', N.math('ADD', 0.55, nn), E0))
    cam = N.n('ShaderNodeLightPath').outputs['Is Camera Ray']
    sw = LR.fmix(N, cam, fs.outputs[0], fw)
    e = N.n('ShaderNodeEmission')
    N.link(col, e.inputs['Color'])
    N.link(N.math('MULTIPLY', s, sw), e.inputs['Strength'])
    N.link(N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0]).outputs[0], N.out.inputs['Surface'])
    return m


MATS[LR.OPENING] = pane_mat(E0=0.62)

M_LAND = LR.ground('valley', (0.12, 0.10, 0.065), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.150, 0.142, 0.128), grass=('aerial_grass_rock',),
                   grass_col=(0.085, 0.105, 0.040), grass_share=0.75, slope=(0.55, 0.80), rock_scale=9.0, macro=0.30, relief=(5.0, 0.5),
                   rock_var=(30.0, 0.30, 0.45))
M_HILL = LR.ground('hills', (0.060, 0.070, 0.035), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.20, 0.19, 0.17), grass=('aerial_grass_rock',),
                   grass_col=(0.055, 0.075, 0.030), grass_share=0.8, slope=(0.45, 0.70), rock_scale=16.0, macro=0.30, relief=(12.0, 0.6))


def peak_mat():
    """a far mountain: rock in broad and fine tones, darker runs down its faces, snow where it can lie. No photo scan: on a far face a
    scan's repeat shows as a net"""
    m = L.new_mat('peak')
    N = L.Nodes(m)
    geo = N.n('ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    z = N.n('ShaderNodeSeparateXYZ', pos).outputs['Z']
    up = N.n('ShaderNodeSeparateXYZ', geo.outputs['Normal']).outputs['Z']
    n1 = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 85.0, 9.0, 0.66).outputs['Factor']
    sv = N.vmath('MULTIPLY', pos, (1.0 / 13.0, 1.0 / 13.0, 1.0 / 130.0))
    n2 = N.n('ShaderNodeTexNoise', sv, None, 1.0, 6.0, 0.62).outputs['Factor']
    rock = LR.cmix(N, LR.smoothstep(N, n1, 0.34, 0.68), (0.070, 0.068, 0.072), (0.235, 0.222, 0.214))
    rock = LR.cscale(N, rock, N.math('ADD', 0.55, N.math('MULTIPLY', n2, 0.95)))
    n3 = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 42.0, 8.0, 0.64).outputs['Factor']
    lie = LR.smoothstep(N, N.math('ADD', up, N.math('MULTIPLY', N.math('SUBTRACT', n3, 0.5), 0.62)), 0.50, 0.66)
    high = LR.smoothstep(N, N.math('ADD', z, N.math('MULTIPLY', N.math('SUBTRACT', n1, 0.5), 260.0)), 95.0, 250.0)
    col = LR.cmix(N, N.math('MULTIPLY', lie, high), rock, (0.86, 0.88, 0.93))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 1.0
    bn.inputs['Distance'].default_value = 9.0
    N.link(N.math('ADD', n3, N.math('MULTIPLY', n2, 0.35)), bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


M_PEAK = peak_mat()


class Rocks:
    """scanned cliffs and boulders, placed many times; their colours brought together (grey, a little warm), moss and grass on what
    faces up"""
    LIB = dict(sea=('coastal_cliff_02', '2k', 'coastal_cliff_02_LOD2'), sea4=('coastal_cliff_04', '2k', 'coastal_cliff_04_LOD3'),
               mount=('mountainside', '2k', 'mountainside_LOD1'), face1=('rock_face_01', '2k', 'rock_face_01'), face2=('rock_face_02', '2k', 'rock_face_02'),
               round1=('namaqualand_cliff_01', '1k', 'namaqualand_cliff_01_LOD1'), round2=('namaqualand_cliff_02', '2k', 'namaqualand_cliff_02_LOD2'),
               boulder=('boulder_01', '1k', 'boulder_01_LOD2'))
    TINT = dict(sea=((0.62, 0.62, 0.61), 0.40), sea4=((1.10, 1.08, 1.06), 0.55), mount=((1.05, 1.06, 1.10), 0.50), face1=((1.0, 1.0, 1.0), 0.55),
                face2=((1.05, 1.02, 1.0), 0.65), round1=((0.92, 0.96, 1.0), 0.45), round2=((0.90, 0.95, 1.0), 0.45), boulder=((0.95, 0.98, 1.0), 0.45))

    def __init__(self):
        self.mesh, self.box = {}, {}

    def load(self, key):
        asset, res, obj = self.LIB[key]
        path = os.path.join(LR.ASSETS, 'models', asset, '%s_%s.blend' % (asset, res))
        before = set(bpy.data.images.keys())
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == obj]
        for name in set(bpy.data.images.keys()) - before:
            im = bpy.data.images[name]
            if im.filepath.startswith('//'):
                im.filepath = os.path.join(os.path.dirname(path), im.filepath[2:])
        me = dst.objects[0].data
        c = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', c)
        c = c.reshape(-1, 3)
        self.box[key] = (c.min(0), c.max(0))
        for m in me.materials:
            self.dress(m, *self.TINT[key])
        self.mesh[key] = me
        bpy.data.objects.remove(dst.objects[0])

    def dress(self, m, tint, sat):
        nt = m.node_tree
        N = L.Nodes.__new__(L.Nodes)
        N.nt = nt
        b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
        inp = b.inputs['Base Color']
        src = inp.links[0].from_socket
        nt.links.remove(inp.links[0])
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = sat
        nt.links.new(src, hs.inputs['Color'])
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        pos = geo.outputs['Position']
        up = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Normal'], up.inputs[0])
        col = LR.cmul(N, hs.outputs['Color'], tuple(tint))
        # broad patches paler and darker, dark runs where water has gone down the face
        big = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 26.0, 4.0, 0.6).outputs['Factor']
        col = LR.cscale(N, col, N.math('ADD', 0.62, N.math('MULTIPLY', big, 0.80)))
        sv = N.vmath('MULTIPLY', pos, (1.0 / 3.2, 1.0 / 3.2, 1.0 / 60.0))
        run = N.n('ShaderNodeTexNoise', sv, None, 1.0, 4.0, 0.55).outputs['Factor']
        col = LR.cscale(N, col, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', LR.smoothstep(N, run, 0.54, 0.70), 0.55)))
        mn = N.n('ShaderNodeTexNoise', pos, None, 0.35, 5.0, 0.6).outputs['Factor']
        mk = N.math('MULTIPLY', LR.smoothstep(N, up.outputs['Z'], 0.30, 0.72), LR.smoothstep(N, mn, 0.34, 0.58))
        gr = LR.cmix(N, LR.smoothstep(N, mn, 0.45, 0.65), (0.075, 0.085, 0.030), (0.12, 0.11, 0.045))
        col = LR.cmix(N, mk, col, gr)
        N.link(col, inp)

    def place(self, key, x, y, z, sx, sy, sz, turn=0.0, lean=0.0, flip=False):
        """its foot at z, its front to the eye (turned by turn), sx, sy, sz times its size"""
        if key not in self.mesh:
            self.load(key)
        lo, hi = self.box[key]
        ob = bpy.data.objects.new('rock_' + key, self.mesh[key])
        yaw = -math.atan2(x, y) + turn
        ob.scale = (-sx if flip else sx, sy, sz)
        ob.rotation_euler = (lean, 0.0, yaw)
        ob.location = (x, y, z - lo[2] * sz)
        sc.collection.objects.link(ob)
        return ob


print('buildings', flush=True)
B = LR.Builder(3, LR.STONE, E.STONES[0])
B2 = LR.Builder(5, LR.STONE, E.STONES[0])        # the bridges
LA = L.Lamps()
# each lamp's light in watts, its bulb's radius (m) and brightness to the eye
LAMP = dict(porch=(130.0, 0.10, 14.0), small=(40.0, 0.12, 30.0), belfry=(300.0, 0.26, 30.0), rotunda=(320.0, 0.24, 30.0), lantern=(70.0, 0.15, 38.0),
            path=(60.0, 0.14, 34.0), tree=(24.0, 0.13, 40.0), room=(500.0, 0.0, 0.0), under=(330.0, 0.0, 0.0), string=(16.0, 0.09, 34.0))


def lamp(x, y, z, kind, colour):
    w, br, be = LAMP[kind]
    LA.add(x, y, z, w * rnd.uniform(0.85, 1.15), colour, bulb_r=br, bulb_e=be, soft=0.15)


H = E.Hands(B, lamp, 11, 0.68)
HB = E.Hands(B2, lamp, 12, 0.68)
KEEP = []            # (x, y, radius): no tree or bush here


def toward(x, y, turn=0.0):
    """the turn of a building whose front looks at the eye, and turn degrees to the left of it"""
    return -math.atan2(x, y) + math.radians(turn)


def put(x, y, r, z=None, lift=0.0):
    """level ground for a building's middle at (x, y): its floor's height"""
    h = gz(x, y) if z is None else z
    PADS.append((x, y, r, h))
    KEEP.append((x, y, r + 1.0))
    return h + lift


def place_hall(x, y, w, l, h, rh, turn=0.0, z=None, **kw):
    """(x, y): the middle of the hall's front"""
    yaw = toward(x, y, turn)
    q = At(x, y, 0.0, yaw)
    m = q.p(0.0, l / 2.0)
    zz = put(m[0], m[1], 0.5 * math.hypot(w, l) * 0.86, z)
    KEEP.append((x, y, w * 0.55))
    return E.hall(H, At(x, y, zz, yaw), w, l, h, rh, **kw), zz


def place_long(x, y, w, l, h, rh, turn=0.0, z=None, **kw):
    yaw = toward(x, y, turn)
    q = At(x, y, 0.0, yaw)
    m = q.p(0.0, l / 2.0)
    zz = put(m[0], m[1], l * 0.75, z)
    for k in (-0.38, -0.19, 0.19, 0.38):
        p = q.p(k * w, l / 2.0)
        PADS.append((p[0], p[1], l * 0.70, zz))
        KEEP.append((p[0], p[1], l * 0.75))
    return E.long_hall(H, At(x, y, zz, yaw), w, l, h, rh, **kw), zz


TOPS = {}


def top(name, x, y, z):
    TOPS[name] = round(math.degrees(math.atan2(z - L.CAM_H, math.hypot(x, y))), 1), round(math.degrees(math.atan2(x, y)), 1)


# --- the left ledge
G1 = [(-118.0, 257.5), (-113.5, 260.0), (-109.0, 262.2), (-104.5, 264.2), (-100.0, 266.0), (-95.5, 267.6), (-91.0, 269.2), (-86.5, 271.0), (-82.0, 273.0),
      (-77.6, 275.4), (-73.4, 278.4), (-69.6, 282.0)]
ZG = 25.6
E.gallery(H, G1, ZG, lambda x, y: 7.0, h=4.9, depth=5.0, r=0.21, low_h=0.74)
for (gx, gy) in G1[::2]:
    PADS.append((gx + 3.0, gy + 11.0, 7.5, ZG + 5.2))
    KEEP.append((gx, gy + 4.0, 8.0))
a, z = place_hall(-91.0, 285.0, 13.5, 27.0, 10.5, 13.5, turn=-7.0, z=ZG + 5.2, fleche=True)
top('great hall', -91.0, 285.0, z + a)
a, z = place_long(-124.0, 271.0, 27.0, 12.0, 9.6, 10.0, turn=5.0, z=ZG + 4.0, n_dorm=4, cross=(0.40, 9.0))
top('long hall', -124.0, 271.0, z + a)
zz = put(-108.5, 306.0, 5.0)
a = E.tower(H, At(-108.5, 306.0, zz, 0.0), 3.1, 30.0, 15.0)
top('tower', -108.5, 306.0, zz + a)
# the open pavilion on its pillar of rock at the gorge's mouth, a slim tower and a small hall behind it
zz = put(-49.0, 305.0, 5.5, 23.5)
a = E.rotunda(H, At(-49.0, 305.0, zz, 0.1), 4.3, 6.4, dome='open')
top('pavilion', -49.0, 305.0, zz + a)
zz = put(-64.5, 322.0, 4.0, 27.0)
a = E.tower(H, At(-64.5, 322.0, zz, 0.0), 1.9, 13.5, 8.0, belfry=3.6)
top('little tower', -64.5, 322.0, zz + a)
a, z = place_hall(-55.0, 336.0, 8.0, 13.0, 6.6, 7.4, turn=-14.0, z=27.5, low=3.4, front='plain')
top('gorge hall', -55.0, 336.0, z + a)
UNDER = [(gx + 1.0, gy + 2.6, 9.0) for (gx, gy) in G1[1:-1:2]]        # soft light behind the falling water, under the arches (set below, once the rocks stand)
for _ in UNDER:
    rnd.random()
# higher up the slope: a second gallery on a curve, halls beside it
G3 = [(-101.0 + 0.0, 340.0), (-96.6, 337.6), (-92.0, 335.8), (-87.2, 334.8), (-82.4, 334.6), (-77.6, 335.2), (-73.0, 336.6)]
Z3 = 43.0
E.gallery(H, G3, Z3, lambda x, y: 32.0, h=4.4, depth=4.4, r=0.19, low_h=0.66)
for (gx, gy) in G3[::2]:
    PADS.append((gx + 1.0, gy + 10.5, 7.0, Z3 + 4.7))
    KEEP.append((gx, gy + 3.0, 7.0))
a, z = place_long(-88.0, 351.0, 24.0, 11.0, 8.6, 9.0, turn=-3.0, z=Z3 + 4.7, n_dorm=3, cross=(-0.42, 8.0))
top('upper long hall', -88.0, 351.0, z + a)
a, z = place_hall(-139.0, 318.0, 11.0, 19.0, 9.0, 11.0, turn=8.0)
top('upper hall', -139.0, 318.0, z + a)
zz = put(-158.0, 344.0, 5.0)
a = E.rotunda(H, At(-158.0, 344.0, zz, 0.0), 4.4, 6.6, dome='shell')
top('high pavilion', -158.0, 344.0, zz + a)
a, z = place_hall(-116.0, 366.0, 10.0, 17.0, 8.4, 9.8, turn=2.0)
top('highest hall', -116.0, 366.0, z + a)
zz = put(-131.0, 374.0, 4.0)
a = E.tower(H, At(-131.0, 374.0, zz, 0.0), 2.2, 19.0, 11.0, belfry=4.2)
top('highest tower', -131.0, 374.0, zz + a)

# --- the right ledge
G2 = [(58.0, 297.0), (62.4, 295.2), (66.8, 293.8), (71.3, 292.6), (75.8, 291.4), (80.3, 289.8), (84.6, 287.8), (88.8, 285.4)]
ZR = 20.0
E.gallery(H, G2, ZR, lambda x, y: 5.0, h=4.7, depth=4.6, r=0.20, low_h=0.72)
for (gx, gy) in G2[::2]:
    PADS.append((gx + 1.0, gy + 10.5, 7.0, ZR + 5.0))
    KEEP.append((gx, gy + 4.0, 7.5))
UNDER += [(gx + 0.6, gy + 2.6, 7.0) for (gx, gy) in G2[1:-1:2]]
for _ in G2[1:-1:2]:
    rnd.random()
zz = put(48.0, 309.0, 5.5, 19.5)
a = E.rotunda(H, At(48.0, 309.0, zz, 0.2), 4.0, 6.0, dome='shell')
top('copper pavilion', 48.0, 309.0, zz + a)
a, z = place_hall(82.0, 300.0, 11.5, 22.0, 9.0, 11.5, turn=9.0, z=ZR + 5.0, fleche=False)
top('east hall', 82.0, 300.0, z + a)
a, z = place_long(126.0, 283.0, 26.0, 11.5, 9.2, 9.6, turn=-7.0, z=27.0, n_dorm=3, cross=(-0.45, 8.6))
top('east long hall', 126.0, 283.0, z + a)
zz = put(107.0, 307.0, 5.0)
a = E.tower(H, At(107.0, 307.0, zz, 0.0), 2.9, 28.0, 15.0)
top('east tower', 107.0, 307.0, zz + a)
a, z = place_hall(64.0, 341.0, 9.0, 15.0, 7.4, 8.6, turn=12.0, z=31.0)
top('upper gorge hall', 64.0, 341.0, z + a)
a, z = place_long(97.0, 347.0, 24.0, 10.5, 8.6, 9.0, turn=5.0, n_dorm=3)
top('upper east hall', 97.0, 347.0, z + a)
a, z = place_hall(148.0, 318.0, 10.0, 17.0, 8.6, 10.4, turn=-9.0)
top('high east hall', 148.0, 318.0, z + a)
zz = put(128.0, 352.0, 5.0)
a = E.rotunda(H, At(128.0, 352.0, zz, 0.0), 4.0, 6.2, dome='open')
top('garden pavilion', 128.0, 352.0, zz + a)
zz = put(139.0, 344.0, 4.0)
a = E.tower(H, At(139.0, 344.0, zz, 0.0), 2.2, 13.0, 10.0)
top('far tower', 139.0, 344.0, zz + a)

# --- on the portals' shelves, high over the water
a, z = place_hall(-172.0, 224.0, 9.0, 15.0, 7.6, 9.0, turn=14.0, z=36.0)
top('west shelf hall', -172.0, 224.0, z + a)
zz = put(-154.0, 239.5, 4.6, 35.5)
a = E.rotunda(H, At(-154.0, 239.5, zz, 0.0), 3.4, 5.4, dome='open')
top('west shelf pavilion', -154.0, 239.5, zz + a)
a, z = place_hall(177.0, 226.0, 8.6, 14.0, 7.4, 8.8, turn=-14.0, z=33.0)
top('east shelf hall', 177.0, 226.0, z + a)
zz = put(160.0, 247.0, 3.8, 32.0)
a = E.tower(H, At(160.0, 247.0, zz, 0.0), 1.9, 15.0, 9.0, belfry=3.8)
top('east shelf tower', 160.0, 247.0, zz + a)

# --- the long bridge over the gorge's mouth, light as a leaf, on one tall arch, and a smaller one far up the gorge
E.bridge(HB, (-45.0, 311.0, 23.6), (44.0, 314.0, 19.7), width=4.0, camber=6.4, bow=-5.0, arches=((0.04, 0.96, 6.0),), foot=lambda x, y: -2.0, th=1.5, lamps=6, n=360, bays=4.05, ring=0.95, post=0.62)
E.bridge(HB, (-41.0, 520.0, 24.0), (47.0, 524.0, 23.0), width=3.4, camber=6.0, arches=((0.03, 0.97, 5.0),), foot=lambda x, y: 0.0, th=1.4, lamps=3, n=300, bays=5.2, ring=1.0, post=0.8)

for k in range(1, 23):                                   # small lights along the long bridge, both sides
    t = k / 23.0
    for s_ in (-1.0, 1.0):
        lamp(-45.0 + 89.0 * t, 311.0 + 3.0 * t - 20.0 * t * (1 - t) + s_ * 2.05, 23.6 - 3.9 * t + 25.6 * t * (1 - t) + 1.02, 'string', E.CANDLE)

# --- the town: small halls, towers and pavilions, close together up the slopes, looking down to the water
RAWZ = Heights(2.0)
n_small = dict(hall=0, long=0, tower=0, pavilion=0)
hr = random.Random(77)
N_TOWN = 92
for k in range(6000):
    if sum(n_small.values()) >= N_TOWN:
        break
    sg = hr.choice((-1, 1))
    t = math.radians(sg * hr.uniform(8.6, 26.8))
    rr = hr.uniform(304.0, 426.0)
    x, y = rr * math.sin(t), rr * math.cos(t)
    q = y - float(edge(x))
    if q < 13.0 or float(ravine(np.array(x), np.array(y), np.array(q))) > 0.35:
        continue
    kind = hr.choices(('hall', 'long', 'tower', 'pavilion'), (0.76, 0.12, 0.06, 0.06))[0]
    if n_small[kind] >= dict(hall=99, long=9, tower=8, pavilion=6)[kind]:
        kind = 'hall'
    size = dict(hall=5.4, long=8.6, tower=3.0, pavilion=4.0)[kind]
    if any(math.hypot(x - a, y - b) < c + size + 0.2 for a, b, c in KEEP):
        continue
    z = float(RAWZ(x, y))
    el = math.degrees(math.atan2(z + 14.0, rr))
    if z < 14.0 or float(RAWZ.slope(x, y, 4.0)) > 1.2 or (abs(math.degrees(t)) < 13.0 and el > 8.6):
        continue
    if kind == 'hall':
        w, l = hr.uniform(5.4, 7.8), hr.uniform(7.6, 11.5)
        a, z = place_hall(x, y, w, l, hr.uniform(5.6, 8.4), w * hr.uniform(0.95, 1.12), turn=hr.uniform(-38.0, 38.0), low=3.0, front='plain', bays=3)
    elif kind == 'long':
        a, z = place_long(x, y, hr.uniform(14.0, 18.0), hr.uniform(8.0, 9.6), hr.uniform(6.4, 8.0), hr.uniform(7.0, 8.4), turn=hr.uniform(-16.0, 16.0), n_dorm=2)
    elif kind == 'tower':
        zz = put(x, y, 3.0)
        a = E.tower(H, At(x, y, zz, hr.uniform(0, 1.0)), hr.uniform(1.6, 2.1), hr.uniform(10.0, 16.0), hr.uniform(7.0, 10.0), belfry=3.6)
    else:
        zz = put(x, y, 4.4)
        a = E.rotunda(H, At(x, y, zz, hr.uniform(0, 1.0)), hr.uniform(2.8, 3.6), hr.uniform(4.6, 5.8), dome=hr.choice(('open', 'shell')))
    n_small[kind] += 1
print('  the town', n_small, flush=True)
# stairs between the terraces, a lantern at every turn
sr = random.Random(5)
n_st = 0
for k in range(160):
    if n_st >= 14:
        break
    t = math.radians(sr.choice((-1, 1)) * sr.uniform(9.5, 27.0))
    r0 = sr.uniform(300.0, 392.0)
    p, q = (r0 * math.sin(t), r0 * math.cos(t)), ((r0 + 24.0) * math.sin(t + 0.012), (r0 + 24.0) * math.cos(t + 0.012))
    mid = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
    if any(math.hypot(m[0] - a, m[1] - b) < c + 1.2 for m in (p, mid, q) for a, b, c in KEEP):
        continue
    z0, z1 = gz(*p), gz(*q)
    if not 6.0 < z1 - z0 < 17.0:
        continue
    E.stairs(H, (p[0], p[1], z0), (q[0], q[1], z1 + 0.3), 2.4, solid=5.0)
    for u in (0.0, 0.33, 0.66, 1.0):
        lamp(p[0] + (q[0] - p[0]) * u + 1.8, p[1] + (q[1] - p[1]) * u, z0 + (z1 - z0) * u + 2.6, 'path', E.CANDLE)
    KEEP += [(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, 2.6) for u in (0.0, 0.33, 0.66, 1.0)]
    n_st += 1
print('  stairs', n_st, flush=True)
print('  tops (degrees up, bearing)', TOPS, flush=True)

# ---------- the land's meshes ----------
print('land', flush=True)
xs = np.arange(-330.0, 330.1, 1.5 if L.RES < 0.8 else 1.1)
ys = np.concatenate([np.arange(96.0, 440.0, 1.5 if L.RES < 0.8 else 1.1), np.arange(440.0, 640.0, 2.2)])
GX, GY = np.meshgrid(xs, ys)
GZ = land_h(GX, GY)
V = np.stack([GX, GY, GZ], -1).reshape(-1, 3)
F = L.grid_faces(len(ys), len(xs))
# only what stands over the water, or behind it
keep = (GZ > -2.5).reshape(-1)
F = F[keep[F].any(1)]
L.mesh_object('ledges', V, F, M_LAND, smooth_shade=True)
GG = Heights(1.5)
rs = np.concatenate([np.linspace(520.0, 1200.0, 170), np.linspace(1212.0, 4200.0, 190)])
ths = np.linspace(-math.radians(50.0), math.radians(50.0), 900)
L.polar_terrain('hills', 0, 0, 0, 0, 0, 0, lambda X, Y: np.where((np.abs(X) < 325.0) & (Y < 632.0), -30.0, land_h(X, Y, False)) - 0.4, M_HILL, ths=ths, rs=rs)
rm = MK * np.concatenate([np.geomspace(4200.0, 9000.0, 130), np.linspace(9030.0, 12800.0, 300), np.geomspace(12900.0, 19000.0, 50)])
L.polar_terrain('peaks', 0, 0, 0, 0, 0, 0, lambda X, Y: mount_h(X, Y) - np.hypot(X, Y) ** 2 / (2 * 6371000.0), M_PEAK,
                ths=np.concatenate([np.linspace(-math.radians(50.0), -0.20, 380), np.linspace(-0.1995, 0.20, 800), np.linspace(0.2005, math.radians(50.0), 340)]), rs=rm)

# ---------- the rocks ----------
print('rocks', flush=True)
RK = Rocks()
rr_ = random.Random(31)


def along(E_, x):
    """the edge's place and its slope at x"""
    y = float(edge(x))
    d = (float(np.interp(x + 6.0, E_[:, 0], E_[:, 1])) - float(np.interp(x - 6.0, E_[:, 0], E_[:, 1]))) / 12.0
    return y, math.atan(d)


TALL = dict(mount=10.4, face1=4.9, face2=4.7, round2=7.0, round1=4.8, sea=9.0, sea4=10.0)
WIDE = dict(mount=10.2, face1=7.2, face2=4.9, round2=20.2, round1=8.3, sea=40.9, sea4=86.7)
FACE = dict(mount=-0.18, face1=2.24, face2=1.48, round2=0.30, round1=0.25, sea=-1.07, sea4=-3.0)       # how deep in its box each scan's face lies, on the whole (measured)


def crag(x, y, yaw, key, z0, z1, wide=1.0, deep=0.85, lean=0.0):
    """a scanned rock from z0 to z1, kept near its own proportions"""
    s_ = (z1 - z0) / TALL[key]
    x, y = x + math.sin(yaw) * FACE[key] * s_ * deep, y - math.cos(yaw) * FACE[key] * s_ * deep          # (its face, not its box, at x, y)
    ob = RK.place(key, x, y, z0, s_ * wide, s_ * deep, s_, flip=rr_.random() < 0.5)
    ob.rotation_euler = (lean, 0.0, yaw)
    return ob


def base_h(x):
    return float(np.interp(x, HB_L[:, 0], HB_L[:, 1]) if x < 0 else np.interp(x, HB_R[:, 0], HB_R[:, 1]))


# the ledges' faces over the water: crag beside crag, no two alike, some of them rising over the ledge
nr_ = 0
for (E_, x0, x1) in ((EDGE_L, -40.0, -262.0), (EDGE_R, 37.0, 262.0)):
    sg = -1.0 if x1 < 0 else 1.0
    x = x0
    while abs(x) < abs(x1):
        y, an = along(E_, x)
        gal = (-121.0 < x < -66.0) or (56.0 < x < 92.0)
        hb = base_h(x)
        key = rr_.choices(('mount', 'face2', 'face1', 'round2', 'sea'), (0.46, 0.22, 0.16, 0.11, 0.05))[0]
        if gal and key not in ('mount', 'round2'):          # (nothing that reaches out through a gallery's arches)
            key = 'mount'
        up = rr_.uniform(-3.0, 0.5) if gal else rr_.uniform(-3.5, 3.0)
        hz = max(hb + up, 9.0)
        off = 4.5 if gal else rr_.uniform(0.0, 2.6)
        crag(x, y + off, an + rr_.uniform(-0.30, 0.30), key, -3.0, hz, rr_.uniform(0.85, 1.2) if key not in ('sea', 'round2') else rr_.uniform(0.45, 0.75), rr_.uniform(0.7, 0.95))
        nr_ += 1
        # a smaller rock before it, at its foot
        if rr_.random() < 0.55 and not gal:
            crag(x + rr_.uniform(-5, 5), y - rr_.uniform(1.0, 4.0), an + rr_.uniform(-0.6, 0.6), rr_.choice(('face1', 'face2', 'round1')), -3.0, rr_.uniform(5.0, 0.62 * hz), rr_.uniform(0.9, 1.3), 0.8)
            nr_ += 1
        x += sg * rr_.uniform(8.5, 13.5)
# the pillar under each pavilion at the gorge's mouth
for (x, y, hz) in ((-49.0, 301.5, 22.6), (48.0, 305.5, 18.6)):
    for k in range(3):
        crag(x + (k - 1) * 4.2, y + abs(k - 1) * 2.5, math.radians((k - 1) * 38.0), ('mount', 'face2', 'mount')[k], -3.0, hz - 1.6 * abs(k - 1), 0.62, 0.7)
# boulders in the water along the cliffs' feet
for k in range(230):
    x = rr_.choice((-1, 1)) * rr_.uniform(35.0, 262.0)
    y, an = along(EDGE_L if x < 0 else EDGE_R, x)
    q = rr_.uniform(0.7, 2.6) if k % 6 else rr_.uniform(3.0, 5.0)
    RK.place('boulder', x + rr_.uniform(-3, 3), y - rr_.uniform(2.0, 10.0), -0.38 * q, q * rr_.uniform(0.9, 1.5), q * rr_.uniform(0.9, 1.4), q * rr_.uniform(0.7, 1.1), turn=rr_.uniform(0, 6.28), lean=rr_.uniform(-0.3, 0.3))
# the portals' upper cliffs, set back from their shelves
for (E_, sg) in ((EDGE_L, -1.0), (EDGE_R, 1.0)):
    x = 144.0 if sg < 0 else 150.0
    while x < 330.0:
        y, an = along(E_, sg * x)
        r_ = math.hypot(x, y + 24.0)
        zt = L.CAM_H + r_ * math.tan(math.radians(rr_.uniform(13.4, 15.0)))
        crag(sg * x, y + 24.0 + rr_.uniform(-2.5, 3.5), an + rr_.uniform(-0.28, 0.28), rr_.choice(('mount', 'mount', 'mount', 'face2')), 27.0, zt, rr_.uniform(0.62, 0.85), 0.6)
        nr_ += 1
        x += rr_.uniform(9.0, 14.0)
# the gorge's walls behind the city, in two tiers
for tier in (0, 1):
    az = -45.0
    while az < 45.0:
        if -7.2 < az < 7.6:
            az = 7.8
        tz = float(np.interp(az, TOP[:, 0], TOP[:, 1])) + (rr_.uniform(-0.9, 0.35) if tier else 0.0)
        r_ = WALL_R + (12.0 if tier else -4.0) + rr_.uniform(-7.0, 7.0)
        zt = L.CAM_H + r_ * math.tan(math.radians(tz))
        z0 = 30.0 if tier == 0 else max(30.0, zt - 50.0)
        z1 = min(zt - 3.0, z0 + rr_.uniform(38.0, 48.0)) if tier == 0 else zt
        if z1 - z0 > 8.0:
            t = math.radians(az)
            crag(r_ * math.sin(t), r_ * math.cos(t), -t + rr_.uniform(-0.35, 0.35), rr_.choice(('mount', 'mount', 'mount', 'face2')) if z1 - z0 < 40 else 'mount', z0, z1, rr_.uniform(0.80, 1.15), 0.75)
            nr_ += 1
        az += rr_.uniform(2.0, 3.6)
# the gorge's own sides, turned toward each other
for sg in (-1.0, 1.0):
    y = 334.0
    while y < 700.0:
        hf = float(gorge_half(np.array(y)))
        x = 4.0 + sg * (hf + 5.0)
        r_ = math.hypot(x, y)
        el = 6.2 if y < 420 else 4.6
        zt = min(L.CAM_H + r_ * math.tan(math.radians(el + rr_.uniform(-0.9, 0.4))), 26.0 + 0.10 * (y - 330.0) + 12.0 * S(330.0, 430.0, y))
        crag(x, y, -sg * math.radians(rr_.uniform(40.0, 66.0)), 'mount', -3.0, float(zt), rr_.uniform(0.9, 1.2), 0.7)
        nr_ += 1
        y += rr_.uniform(20.0, 32.0)
# and along the foot of those sides, where the ledges drop to the river: crag after crag, going back into the haze
for sg in (-1.0, 1.0):
    y = 338.0
    while y < 690.0:
        x = (32.5 if sg > 0 else -37.0) + sg * rr_.uniform(-1.0, 2.5)
        zt = (16.0 if sg > 0 else 21.0) + rr_.uniform(-6.0, 4.5) + 0.012 * (y - 338.0)
        crag(x, y, -sg * math.radians(rr_.uniform(28.0, 70.0)), rr_.choice(('mount', 'mount', 'face2', 'face1')), -3.0, zt, rr_.uniform(0.9, 1.5), 0.75)
        nr_ += 1
        y += rr_.uniform(10.0, 17.0) * (1.0 + 0.9 * S(420.0, 640.0, y))
for (az, r, sx, sz, z0) in ((-4.9, 716.0, 6.0, 6.4, 4.0), (5.6, 722.0, 6.0, 6.8, 4.0), (0.5, 742.0, 5.4, 5.6, 6.0), (-2.6, 736.0, 4.6, 5.3, 6.0), (3.2, 738.0, 4.6, 5.1, 6.0)):
    t = math.radians(az)
    RK.place('mount', r * math.sin(t), r * math.cos(t), z0, sx, 5.0, sz, turn=rr_.uniform(-0.14, 0.14), flip=rr_.random() < 0.5)
# two small islands of rock and firs in the lake, before the city
ISLES = ((-26.3, 124.0, 1.0), (24.6, 108.0, 0.8))
for (az, r, k_) in ISLES:
    t = math.radians(az)
    for j in range(9):
        a_, d_ = rr_.uniform(0, 6.28), rr_.uniform(0.0, 5.5) * k_
        q = rr_.uniform(1.6, 4.4) * k_ * (1.0 if j else 1.5)
        RK.place('boulder', r * math.sin(t) + d_ * math.cos(a_), r * math.cos(t) + 0.6 * d_ * math.sin(a_), -0.36 * q, q * 1.5, q * 1.3, q * 0.85, turn=rr_.uniform(0, 6.28))
# a third tier before the walls where they stood bare: rougher, smaller rocks, each at its own turn
for (a0, a1, e0, e1) in ((-24.5, -13.0, 5.5, 10.0), (13.0, 25.5, 5.5, 10.5)):
    az = a0
    while az < a1:
        t, r_ = math.radians(az), WALL_R - rr_.uniform(13.0, 22.0)
        z0 = L.CAM_H + r_ * math.tan(math.radians(rr_.uniform(e0 - 1.5, e0 + 1.0)))
        zt = L.CAM_H + r_ * math.tan(math.radians(min(rr_.uniform(e0 + 2.4, e1), float(np.interp(az, TOP[:, 0], TOP[:, 1])) - 0.8)))
        if zt - z0 > 9.0:
            crag(r_ * math.sin(t), r_ * math.cos(t), -t + rr_.uniform(-0.6, 0.6), rr_.choice(('mount', 'mount', 'face2', 'face1')), z0, zt, rr_.uniform(0.8, 1.3), 0.7)
            nr_ += 1
        az += rr_.uniform(1.1, 2.1)
# wherever the eye still meets a bare steep face of the land itself, a scanned rock is set into it, turned as the face is; three rounds
for rd in range(3):
    bpy.context.view_layer.update()
    dg_ = bpy.context.evaluated_depsgraph_get()
    spots = []
    for el in np.arange(0.4, 14.6, 0.5):
        for az in np.arange(-41.0, 41.1, 0.5):
            a_, e_ = math.radians(az + rr_.uniform(-0.2, 0.2)), math.radians(el + rr_.uniform(-0.2, 0.2))
            ok, p, nr, _, ob, _ = sc.ray_cast(dg_, (0.0, 0.0, L.CAM_H), (math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)))
            if ok and ob.name == 'ledges' and nr[2] < 0.55 and math.hypot(p[0], p[1]) < 480.0:
                spots.append((math.degrees(a_), math.degrees(e_), tuple(p), tuple(nr)))
    rr_.shuffle(spots)
    new = []
    for (az, el, p, nr) in spots:
        r_ = math.hypot(p[0], p[1])
        hz = rr_.uniform(8.0, 17.0) * (1.0 - 0.22 * rd) * min(r_ / 300.0, 1.35)
        g = math.degrees(hz / r_)
        if any(abs(az - a) < 0.50 * (g + q) and abs(el - e) < 0.46 * (g + q) for (a, e, q) in new):
            continue
        z0, z1 = p[2] - 0.52 * hz, p[2] + 0.48 * hz
        # under a building it stops below the floor; it never stands before one
        for (a, b, c, d) in PADS:
            if math.hypot(p[0] - a, p[1] - b) < c + 0.55 * hz:
                z1 = min(z1, d - 0.8)
        gal = p[1] - float(edge(p[0])) < 12.0 and (-124.0 < p[0] < -63.0 or 53.0 < p[0] < 95.0)
        if gal:                                             # (behind a gallery's arches: low, flat, and well back)
            z1 = min(z1, 15.5 if p[0] < 0 else 11.5)
        if z1 - z0 < 3.5:
            continue
        ln = math.hypot(nr[0], nr[1])
        if ln < 0.2 or nr[1] > 0.25:
            continue
        ux, uy = nr[0] / ln, nr[1] / ln
        key = 'mount' if gal else rr_.choices(('mount', 'face2', 'face1', 'round1'), (0.34, 0.26, 0.26, 0.14))[0]
        out_ = -0.02 * hz if gal else 0.06 * hz             # (a little before the face it covers)
        crag(p[0] + ux * out_, p[1] + uy * out_, math.atan2(ux, -uy) + rr_.uniform(-0.45, 0.45), key, z0, z1, rr_.uniform(0.9, 1.45), 0.62, lean=-0.7 * math.asin(max(-1.0, min(1.0, nr[2]))))
        new.append((az, el, g))
        nr_ += 1
    print('  bare faces', len(spots), 'rocks set', len(new), flush=True)
print('  rocks', nr_, flush=True)

# ---------- the water that falls ----------
print('falls', flush=True)


def fall_mat():
    """falling water, as the eye keeps it: white threads, thick and thin, running together and parting, the rock showing between them.
    'fu': across in metres; 'fv': how far it has fallen in metres; 'fe': 0 in the middle to 1 at its edges; 'fk': its own number"""
    m = L.new_mat('falls')
    N = L.Nodes(m)
    u, v, e, k, d = (LR.attr(N, q) for q in ('fu', 'fv', 'fe', 'fk', 'fd'))
    ks = N.math('MULTIPLY', k, 17.3)

    def threads(w, l, o, det=3.0):
        vec = N.n('ShaderNodeCombineXYZ', N.math('DIVIDE', u, w), N.math('DIVIDE', v, l), N.math('ADD', ks, o)).outputs[0]
        return N.n('ShaderNodeTexNoise', vec, None, 1.0, det, 0.55).outputs['Factor']
    t1, t2, t3 = threads(0.34, 9.0, 0.0), threads(0.11, 4.0, 5.0), threads(1.3, 16.0, 9.0, 2.0)
    s = N.math('ADD', N.math('ADD', N.math('MULTIPLY', t1, 0.50), N.math('MULTIPLY', t2, 0.28)), N.math('MULTIPLY', t3, 0.42))
    thin = N.math('MULTIPLY', N.math('POWER', e, 2.0), 0.30)
    a = LR.smoothstep(N, N.math('SUBTRACT', s, thin), 0.47, 0.78)
    a = N.math('MULTIPLY', a, N.math('SUBTRACT', 1.0, N.math('POWER', e, 5.0)))
    a = N.math('MULTIPLY', a, d)
    dif = N.n('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (0.86, 0.90, 0.94, 1.0)
    tr = N.n('ShaderNodeBsdfTranslucent')
    tr.inputs['Color'].default_value = (0.86, 0.91, 0.96, 1.0)
    # threads turned a little each way, so the light catches some and not others
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.8
    bn.inputs['Distance'].default_value = 0.35
    N.link(s, bn.inputs['Height'])
    N.link(bn.outputs['Normal'], dif.inputs['Normal'])
    w = N.n('ShaderNodeMixShader', 0.45, dif.outputs[0], tr.outputs[0])
    em = N.n('ShaderNodeEmission')                                       # (only for the pass that marks where the water is)
    on = N.value(0.0, 'WATER')
    N.link(on.outputs[0], em.inputs['Strength'])
    LR.WATER.append(on)
    try:
        m.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    w = N.n('ShaderNodeAddShader', w.outputs[0], em.outputs[0])
    mx = N.n('ShaderNodeMixShader')
    N.link(a, mx.inputs[0])
    N.link(N.n('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1])
    N.link(w.outputs[0], mx.inputs[2])
    N.link(mx.outputs[0], N.out.inputs['Surface'])
    return m


M_FALL = fall_mat()
FW = dict(v=[], f=[], fu=[], fv=[], fe=[], fk=[], fd=[])
FALLS = []
MIST = []
fr = random.Random(9)


def sheet(path, w0, w1, layers=4, dens=1.0):
    """one drop of a fall along path [(x, y, z), ...], from w0 wide to w1, several sheets one before the other"""
    P = np.asarray(path, float)
    n = len(P)
    seg = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    r = np.hypot(P[:, 0], P[:, 1])
    ax = np.stack([P[:, 1] / r, -P[:, 0] / r, np.zeros(n)], -1)          # to the right, seen from the eye
    to = np.stack([-P[:, 0] / r, -P[:, 1] / r, np.zeros(n)], -1)         # toward the eye
    for ly in range(layers):
        k = fr.random()
        ph = fr.uniform(0, 6.28)
        nu = 9
        o = len(FW['v'])
        for i in range(n):
            t = seg[i] / max(seg[-1], 1e-6)
            lip_ = min(1.0, seg[i] / (0.9 * w0 + 1.2))
            w = (w0 + (w1 - w0) * t ** 0.75) * (1.0 + 0.10 * math.sin(seg[i] * 0.31 + ph)) * (0.72 + 0.16 * ly) * (0.58 + 0.42 * lip_ ** 0.6)
            sway = 0.10 * w * math.sin(seg[i] * 0.17 + ph * 1.7) * t
            for j in range(nu):
                q = 2.0 * j / (nu - 1) - 1.0
                bulge = (1.0 - q * q) * 0.35 + 0.28 * ly
                p = P[i] + ax[i] * (q * w / 2.0 + sway) + to[i] * bulge
                FW['v'].append(tuple(p))
                FW['fu'].append(q * w / 2.0)
                FW['fv'].append(seg[i])
                FW['fe'].append(abs(q))
                FW['fk'].append(k)
                late = 0.5 * w0 * (0.5 + 0.5 * math.sin(j * 1.9 + ph * 3.0 + ly)) * 0.45          # (some threads leave the lip lower than others)
                FW['fd'].append(dens * (0.95 - 0.12 * ly) * min(1.0, max(0.0, (seg[i] - late) / (0.6 + 0.25 * w0))) * (1.0 - 0.35 * t))
        for i in range(n - 1):
            for j in range(nu - 1):
                a = o + i * nu + j
                FW['f'].append((a, a + 1, a + nu + 1, a + nu))


bpy.context.view_layer.update()
DG = bpy.context.evaluated_depsgraph_get()


def seen(az, el):
    """what the eye sees of the land and the rocks at (az, el) (degrees): how far (over the ground), how high, how it faces up; or None"""
    a_, e_ = math.radians(az), math.radians(el)
    ok, p, nr, _, ob, _ = sc.ray_cast(DG, (0.0, 0.0, L.CAM_H), (math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)))
    return (math.hypot(p[0], p[1]), p[2], nr[2]) if ok else None


def open_spot(x, y, z):
    """near (x, y, z), the place farthest from any rock and from the falling water (up to three metres and a half): a lamp set against either
    burns a white spot on it"""
    best = (-1.0, x, y, z)
    fw = np.array(FW['v'], dtype=float).reshape(-1, 3)
    fw = fw[(abs(fw[:, 0] - x) < 9.0) & (abs(fw[:, 1] - y) < 9.0)]
    dirs = [(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)) for b in (-1.2, -0.5, 0.0, 0.5, 1.2) for a in np.arange(0.0, 6.28, 0.785)]
    for dy in (0.0, -0.8, -1.6, -2.4, 0.8, 1.8, 2.8, 3.8):
        for dx in (0.0, 0.9, -0.9, 1.7, -1.7):
            for dz in (0.0, 1.8, -1.8, 3.4):
                near = 3.5
                if len(fw):
                    near = min(near, float(np.sqrt(((fw - (x + dx, y + dy, z + dz)) ** 2).sum(1).min())))
                    if near < best[0]:
                        continue
                for d in dirs:
                    ok, p, *_ = sc.ray_cast(DG, (x + dx, y + dy, z + dz), d, distance=near)
                    if ok:
                        near = min(near, math.dist(p, (x + dx, y + dy, z + dz)))
                        if near < best[0]:
                            break
                if near > best[0] + 0.15:
                    best = (near, x + dx, y + dy, z + dz)
    return best


if os.environ.get('PROBE'):
    # what the eye meets at PROBE="az,el;az,el;...": how far, how high, which object
    for q in os.environ['PROBE'].split(';'):
        a_, e_ = (math.radians(float(v)) for v in q.split(','))
        ok, p, nr, _, ob, _ = sc.ray_cast(DG, (0.0, 0.0, L.CAM_H), (math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)))
        print('PROBE', q, ob.name if ok else None, [round(v, 1) for v in p], 'r %.0f' % math.hypot(p[0], p[1]), 'up %.2f' % nr[2], flush=True)
    sys.exit(0)


def lip(az, near=0.0, top_el=16.0, far=1e9):
    """the skyline of the rock at this bearing, for rock farther than near and nearer than far: its height (degrees)"""
    el = top_el
    while el > 0.5:
        h_ = seen(az, el)
        if h_ is not None and near < h_[0] < far:
            return el
        el -= 0.06
    return None


def water(az, el0, el1, w, name=None, dens=1.0, start=None, wander=0.10, grow=0.9, mist=0.9, layers=4, near=120.0, seed=0.0):
    """water going down the rock from el0 to el1 (degrees up) at bearing az: it keeps to the face the eye sees, falls free where the rock draws
    back, never goes back in under it, and strays a little from ledge to ledge. start: how far off it leaves, if not from the face itself"""
    pts = []
    rp = start
    step = 0.055
    k = int((el0 - el1) / step)
    free = 0.0
    for i in range(k + 1):
        el = el0 - i * step
        az_ = az + wander * (math.sin(el * 1.9 + seed) + 0.6 * math.sin(el * 4.7 + 2.0 * seed)) * min(1.0, i / 12.0)
        h_ = seen(az_, el)
        if h_ is not None and h_[0] > near:
            rf = h_[0] - 0.55
            if rp is None:
                rp = rf
            elif rf > rp - 26.0:               # (nearer than that: something stands before it, and the water goes on behind)
                rp = min(rp + 0.02, rf)
        if rp is None:
            continue
        z = L.CAM_H + rp * math.tan(math.radians(el))
        if z < 0.1:
            break
        pts.append((rp * math.sin(math.radians(az_)), rp * math.cos(math.radians(az_)), z))
    if len(pts) < 6:
        return
    ln = pts[0][2] - pts[-1][2]
    w1 = w * (1.0 + grow * min(1.0, ln / 60.0) + 0.25)
    sheet(pts, w, w1, layers, dens)
    x, y, z = pts[-1]
    if mist > 0:
        MIST.append((x, y, z, w1, ln, mist))
    if name:
        r0, r1 = math.hypot(*pts[0][:2]), math.hypot(x, y)
        FALLS.append(dict(az=round(az, 3), top=round(math.degrees(math.atan2(pts[0][2] - L.CAM_H, r0)), 3), foot=round(math.degrees(math.atan2(z - L.CAM_H, r1)), 3),
                          w=[round(math.degrees(w / r0), 3), round(math.degrees(w1 / r1), 3)]))


# from under the galleries' arches, into the lake
for G, zt, ks in ((G1, 17.5, ((1, 2.4), (3, 3.2), (4, 2.2), (6, 3.4), (8, 2.6), (9, 1.6))), (G2, 13.5, ((1, 2.2), (2, 2.8), (4, 3.0), (6, 2.2)))):
    for (i, w) in ks:
        p, q = G[i], G[i + 1]
        x, y = (p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0
        r = math.hypot(x, y) + 0.5
        z = zt + 1.6 * math.sin(i * 2.1)
        water(math.degrees(math.atan2(x, y)), math.degrees(math.atan2(z, r)), -0.05, w, 'g', 1.05, start=r, wander=0.05, grow=1.6, mist=1.25, layers=5, seed=i)
# from under the upper gallery
for (i, w) in ((1, 1.8), (3, 2.4), (4, 1.6)):
    p, q = G3[i], G3[i + 1]
    x, y = (p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0
    r = math.hypot(x, y) + 0.5
    water(math.degrees(math.atan2(x, y)), math.degrees(math.atan2(37.5, r)), math.degrees(math.atan2(28.0, r)), w, None, 0.95, start=r, wander=0.04, grow=1.0, mist=0.6, layers=4, seed=i)
# down the portals' inner sides, from the sky to the lake; and over the ledges' edges, between the halls
for (az, d, w) in ((-29.6, 0.35, 5.2), (29.6, 0.35, 5.6), (-30.9, 0.9, 1.8), (31.0, 0.8, 2.0), (-36.5, 0.6, 3.4), (36.8, 0.6, 3.6)):
    el = lip(az, 200.0)
    if el:
        water(az, el - d, -0.05, w, 'p', 1.05, near=150.0, wander=0.06, grow=1.2, mist=1.5, layers=6, seed=az)
for (az, w, e0) in ((-13.2, 2.4, 5.6), (19.3, 3.4, 4.6), (12.0, 1.8, 4.4), (-10.6, 1.4, 4.8)):
    el = lip(az, 120.0, e0)
    if el:
        water(az, el - 0.05, -0.05, w, 'e', 1.0, wander=0.10, grow=1.2, mist=1.2, layers=5, seed=az)
# the veils on the gorge's walls, down into the ravines
for (az, d, el1, w, dn) in ((-12.9, 0.25, 5.4, 2.4, 0.95), (-17.0, 0.6, 6.6, 1.8, 0.85), (-20.5, 0.35, 6.0, 4.6, 1.0), (-21.6, 0.9, 6.6, 1.6, 0.85), (-25.6, 0.35, 6.4, 3.4, 1.0), (-27.6, 0.8, 7.2, 1.7, 0.85),
                            (13.6, 0.25, 5.2, 2.4, 0.95), (16.6, 0.7, 6.4, 1.6, 0.85), (19.4, 0.35, 5.8, 4.2, 1.0), (22.7, 0.6, 7.0, 2.2, 0.9), (25.2, 0.35, 6.2, 4.0, 1.0), (26.5, 0.9, 7.0, 1.6, 0.85)):
    el = lip(az, 400.0)
    if el:
        water(az, el - d, el1, w, 'v', dn, near=300.0, wander=0.045, seed=az * 1.7)
# up the gorge, the river's own fall: broad, in three parts
for (az, w, dn) in ((-0.9, 13.0, 1.15), (-2.2, 5.0, 1.0), (0.5, 6.0, 1.0), (1.5, 3.0, 0.95)):
    el = lip(az, 640.0, 8.0, 900.0)
    if el:
        water(az, el - 0.12, 0.30, w, 'r', dn, near=560.0, wander=0.05, grow=0.5, mist=1.3, layers=6, seed=az)
print('  falls', len(FALLS), flush=True)
for (x, y, z) in UNDER:
    n_, x, y, z = open_spot(x, y, z)
    LA.add(x, y, z, LAMP['under'][0], (1.0, 0.76, 0.48), bulb_r=0.0, bulb_e=0.0, soft=1.1)
    print('  a lamp under the arches at (%.1f, %.1f, %.1f), %.1f m from any rock and any water' % (x, y, z, n_), flush=True)
fv = np.array(FW['v'])
L.mesh_object('falls', fv, np.array(FW['f']), M_FALL, point_attrs={k: ('FLOAT', np.array(FW[k])) for k in ('fu', 'fv', 'fe', 'fk', 'fd')}, smooth_shade=True)
json.dump(dict(falls=FALLS), open(os.path.join(OUT, 'falls.json'), 'w'))


# ---------- mist ----------
def puff_mat():
    """a breath of mist on a sheet that faces the eye: soft at its edges, uneven, thin. 'pu', 'pv': -1..1 across and up; 'pk': its own number;
    'pd': how thick"""
    m = L.new_mat('puff')
    N = L.Nodes(m)
    u, v, k, d = (LR.attr(N, q) for q in ('pu', 'pv', 'pk', 'pd'))
    r2 = N.math('ADD', N.math('MULTIPLY', u, u), N.math('MULTIPLY', v, v))
    vec = N.n('ShaderNodeCombineXYZ', N.math('MULTIPLY', u, 1.7), N.math('MULTIPLY', v, 1.3), N.math('MULTIPLY', k, 23.0)).outputs[0]
    n1 = N.n('ShaderNodeTexNoise', vec, None, 1.3, 6.0, 0.58).outputs['Factor']
    soft = LR.smoothstep(N, N.math('ADD', r2, N.math('MULTIPLY', N.math('SUBTRACT', n1, 0.5), 0.9)), 0.95, 0.0)
    a = N.math('MULTIPLY', N.math('MULTIPLY', N.math('POWER', soft, 1.5), LR.smoothstep(N, n1, 0.22, 0.72)), d)
    # white in any light that reaches it: half of it from before, half from behind
    di = N.n('ShaderNodeBsdfDiffuse')
    di.inputs['Color'].default_value = (0.90, 0.92, 0.95, 1.0)
    tr = N.n('ShaderNodeBsdfTranslucent')
    tr.inputs['Color'].default_value = (0.90, 0.92, 0.95, 1.0)
    mx = N.n('ShaderNodeMixShader')
    N.link(a, mx.inputs[0])
    N.link(N.n('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1])
    N.link(N.n('ShaderNodeMixShader', 0.5, di.outputs[0], tr.outputs[0]).outputs[0], mx.inputs[2])
    N.link(mx.outputs[0], N.out.inputs['Surface'])
    return m


PF = dict(v=[], f=[], pu=[], pv=[], pk=[], pd=[])
mr = random.Random(4)


def puff(x, y, z, rx, rz, dens):
    r = math.hypot(x, y)
    ax = (y / r, -x / r)
    o = len(PF['v'])
    k = mr.random()
    for (u, v) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        PF['v'].append((x + ax[0] * u * rx, y + ax[1] * u * rx, z + v * rz))
        PF['pu'].append(u)
        PF['pv'].append(v)
        PF['pk'].append(k)
        PF['pd'].append(dens)
    PF['f'].append((o, o + 1, o + 2, o + 3))


for (x, y, z, w, h, much) in MIST:
    r = math.hypot(x, y)
    for k in range(int(3 + 3 * much)):
        q = mr.uniform(0.6, 1.5)
        f = mr.uniform(0.5, 4.5)
        s = mr.uniform(-0.8, 0.8) * w
        puff(x + y / r * s - x / r * f, y - x / r * s - y / r * f, z + mr.uniform(0.2, 0.24) * h * mr.random() + 0.4 * w * q * 0.5, w * q, (0.45 * w + 0.05 * h) * q, 0.27 * min(much, 1.0) * mr.uniform(0.6, 1.0))
# banks lying in the gorge and along the walls' feet
for (az, r, z, rx, rz, d, n) in ((0.0, 640.0, 14.0, 60.0, 13.0, 0.30, 9), (0.0, 780.0, 30.0, 90.0, 20.0, 0.28, 8), (-3.0, 1150.0, 40.0, 150.0, 26.0, 0.30, 8), (3.5, 1500.0, 60.0, 200.0, 30.0, 0.30, 8),
                                 (-20.5, 424.0, 62.0, 44.0, 8.0, 0.13, 4), (-15.0, 420.0, 50.0, 30.0, 6.0, 0.13, 4), (-26.0, 416.0, 74.0, 36.0, 6.5, 0.12, 3),
                                 (20.5, 424.0, 60.0, 44.0, 8.0, 0.13, 4), (15.0, 420.0, 48.0, 30.0, 6.0, 0.13, 4), (26.0, 416.0, 72.0, 36.0, 6.5, 0.12, 3),
                                 (-34.0, 246.0, 44.0, 30.0, 5.0, 0.12, 3), (34.0, 246.0, 42.0, 30.0, 5.0, 0.12, 3), (-10.5, 440.0, 30.0, 22.0, 6.0, 0.16, 4), (10.5, 440.0, 28.0, 22.0, 6.0, 0.16, 4),
                                 (0.5, 380.0, 6.0, 26.0, 4.0, 0.20, 5)):
    for k in range(n):
        t = math.radians(az + mr.uniform(-1.0, 1.0) * math.degrees(rx / r) * 0.9)
        q = mr.uniform(0.55, 1.1)
        rr = r + mr.uniform(-18.0, 18.0)
        zz, dn_ = z + mr.uniform(-0.5, 0.6) * rz, d * mr.uniform(0.6, 1.0)
        if abs(az) > 8.0:                                   # (against the rock only: a bank on the sky reads as a smear)
            e_top, half = math.degrees(math.atan2(zz + 0.8 * rz * q, rr)), math.degrees(0.8 * rx * q / rr)
            if any(e_top > float(np.interp(math.degrees(t) + o_, TOP[:, 0], TOP[:, 1])) - 0.9 for o_ in (-half, 0.0, half)):
                continue
        puff(rr * math.sin(t), rr * math.cos(t), zz, rx * q, rz * q, dn_)
M_PUFF = puff_mat()
po = L.mesh_object('mist', np.array(PF['v']), np.array(PF['f']), M_PUFF, point_attrs={k: ('FLOAT', np.array(PF[k])) for k in ('pu', 'pv', 'pk', 'pd')})
try:
    po.visible_shadow = False
except Exception:
    pass

# ---------- the trees ----------
print('trees', flush=True)


SKIP = tuple(os.environ.get('SKIP', '-').split(','))          # (for measuring: kinds of plants left out)


class Trees(LR.Plants):
    """each kind of tree once in memory, whatever its colours: its leaves take their turn of hue (0.5: none), their strength and their
    lightness from each tree's own colour"""
    LIB = dict(LR.Plants.LIB, jac=('jacaranda_tree', 'jacaranda_tree_LOD1'))

    def load(self, key):
        if key in self.mesh:
            return
        LR.Plants.load(self, key)
        for m in self.mesh[key].materials:
            if m is not None and m.node_tree is not None and any(w in m.name for w in ('leaves', 'leaf', 'twig')):
                self.dress(m.node_tree)
        if key.startswith('bush'):
            self.plain_leaves(key)

    def plain_leaves(self, key):
        """a bush for far away: its leaves small whole shapes instead of pictures with cut-out edges (which cost a ray dozens of looks)"""
        me = self.mesh[key]
        leaf = [i for i, m in enumerate(me.materials) if m is not None and 'leaves' in m.name]
        nf, nv, nl = len(me.polygons), len(me.vertices), len(me.loops)
        mi, ls, lt, lv = np.empty(nf, np.int32), np.empty(nf, np.int32), np.empty(nf, np.int32), np.empty(nl, np.int32)
        me.polygons.foreach_get('material_index', mi)
        me.polygons.foreach_get('loop_start', ls)
        me.polygons.foreach_get('loop_total', lt)
        me.loops.foreach_get('vertex_index', lv)
        fl = np.repeat(np.arange(nf), lt)                            # each corner's face
        on = np.isin(mi, leaf)[fl]
        fc, vc = fl[on], lv[on]
        lab = np.arange(nv)
        for it in range(24):                                         # leaves whose faces share corners are one leaf
            fm = np.full(nf, nv)
            np.minimum.at(fm, fc, lab[vc])
            new = lab.copy()
            np.minimum.at(new, vc, fm[fc])
            if np.array_equal(new, lab):
                break
            lab = new
        co = np.empty(nv * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        vs = np.unique(vc)
        cen, cnt = np.zeros((nv, 3)), np.zeros(nv)
        np.add.at(cen, lab[vs], co[vs])
        np.add.at(cnt, lab[vs], 1.0)
        c = cen[lab[vs]] / np.maximum(cnt[lab[vs]], 1.0)[:, None]
        co[vs] = c + (co[vs] - c) * 0.74
        me.vertices.foreach_set('co', co.reshape(-1))
        me.update()
        for i in leaf:
            nt = me.materials[i].node_tree
            for q in nt.nodes:
                for inp in q.inputs:
                    if inp.name in ('Alpha', 'Opacity') and inp.is_linked:
                        nt.links.remove(inp.links[0])
                        inp.default_value = 1.0

    @staticmethod
    def dress(nt):
        for q in nt.nodes:
            for inp in q.inputs:
                if inp.name in ('Diffuse', 'Base Color') and inp.is_linked:
                    lk = inp.links[0]
                    src = lk.from_socket
                    nt.links.remove(lk)
                    hs, oi, sp = nt.nodes.new('ShaderNodeHueSaturation'), nt.nodes.new('ShaderNodeObjectInfo'), nt.nodes.new('ShaderNodeSeparateColor')
                    nt.links.new(oi.outputs['Color'], sp.inputs[0])
                    for i, w in enumerate(('Hue', 'Saturation', 'Value')):
                        nt.links.new(sp.outputs[i], hs.inputs[w])
                    nt.links.new(src, hs.inputs['Color'])
                    nt.links.new(hs.outputs['Color'], inp)
                    return

    def place(self, key, x, y, z, height, yaw=0.0, lean=0.0, squash=1.0, tint=(0.5, 1.0, 1.0)):
        if isinstance(key, tuple):
            key, tint = key
        if key.startswith(SKIP):
            return None
        self.load(key)
        ob = LR.Plants.place(self, key, x, y, z, height, yaw, lean, squash)
        ob.color = (tint[0], tint[1], tint[2], 1.0)
        return ob


TP = Trees(sc)
tr = random.Random(808)
HUNG = []            # (x, y, z, height) of the trees near the houses


def clear(x, y, more=0.0):
    return all(math.hypot(x - a, y - b) > c + more for a, b, c in KEEP)


def broad(gold=0.62):
    """a broad tree and its colours: gold, amber, or green"""
    q = tr.random()
    if q < gold * 0.62:
        k = tr.choice(('jac', 'jac', 'tree1', 'tree3'))
        return k, (tr.uniform(0.395, 0.435), 1.25, 1.75 if k == 'jac' else 1.5)
    if q < gold:
        k = tr.choice(('jac', 'jac', 'tree2'))
        return k, (tr.uniform(0.335, 0.390), 1.35, 1.7 if k == 'jac' else 1.5)
    k = tr.choice(('jac', 'tree1', 'tree2', 'tree3'))
    return k, (tr.uniform(0.49, 0.55), 1.05, 1.25)


FALL_AT = [(m[0], m[1]) for m in MIST]
n = dict(fir=0, broad=0, bush=0, far=0)


def fir(dark=0.35):
    return 'fir', (tr.uniform(0.47, 0.50), 1.05, 1.35 if tr.random() < dark else tr.uniform(1.8, 2.2))


def room_at(x, y, z, hi=14.7, lo=8.7):
    """how tall a tree may stand here: under the picture's top, and out of the words' part of the sky"""
    az = abs(math.degrees(math.atan2(x, y)))
    return math.hypot(x, y) * math.tan(math.radians(lo + (hi - lo) * float(S(12.4, 15.2, az)))) - z


# where the eye meets bare rock, for the plants that hang there; how high the walls' tops are; the islands' ground: looked up before the first
# tree stands
HITS = []
for k in range(2600):
    az = tr.choice((-1, 1)) * tr.uniform(7.0, 40.0)
    el = tr.uniform(0.4, 14.0) if k % 2 else tr.uniform(0.4, 5.6)
    h_ = seen(az, el)
    if h_ is not None and h_[0] < 480.0 and h_[2] > 0.12:
        HITS.append((az, h_))
w_ = np.random.RandomState(2)
tth = w_.uniform(-math.radians(47.0), math.radians(47.0), 9000)
trr = np.concatenate([w_.uniform(WALL_R + 8.0, 500.0, 4000), w_.uniform(500.0, 1500.0, 5000)])


def ground_at(x, y, top_=200.0):
    ok, p_, _, _, _, _ = sc.ray_cast(DG, (x, y, top_), (0.0, 0.0, -1.0))
    return p_[2] if ok else None


TOPZ = [ground_at(r * math.sin(t), r * math.cos(t)) if r < 500.0 else None for t, r in zip(tth, trr)]
ISLEZ = []
for (az, r, k_) in ISLES:
    x0, y0 = r * math.sin(math.radians(az)), r * math.cos(math.radians(az))
    ISLEZ.append([(dx, dy, ground_at(x0 + dx * k_, y0 + dy * k_, 60.0)) for dx in np.arange(-6.0, 6.1, 0.8) for dy in np.arange(-3.6, 2.5, 0.6)])
# through the town and round the halls: gold and amber trees, a few green; bushes along the edges; firs behind
c_ = np.random.RandomState(8)
cx = np.where(c_.rand(15000) < 0.5, -1.0, 1.0) * c_.uniform(38.0, 262.0, 15000)
cq = c_.uniform(1.5, 150.0, 15000)
cy = edge(cx) + cq
cz, cs = GG(cx, cy), GG.slope(cx, cy, 1.5)
cv = ravine(cx, cy, cq)
HIDDEN = set()          # the places the eye cannot see (rock stands before them): no lantern is hung there
for x, y, z in zip(cx, cy, cz):
    v = np.array((x, y, z + 4.0 - L.CAM_H))
    ln = float(np.linalg.norm(v))
    if sc.ray_cast(DG, (0.0, 0.0, L.CAM_H), tuple(v / ln), distance=ln - 3.0)[0]:
        HIDDEN.add((x, y))
for x, q, y, z, sl, rv in zip(cx, cq, cy, cz, cs, cv):
    if y < 100.0 or z < 4.0 or sl > 1.6 or math.hypot(x, y) > WALL_R - 4.0:
        continue
    if any(math.hypot(x - a, y - b) < 6.0 for a, b in FALL_AT):
        continue
    if q < 8.0 or sl > 1.0:
        if tr.random() < 0.5 and clear(x, y, 0.3):
            TP.place(tr.choice(('bush1', 'bush2', 'bush3')), x, y, z - 0.2, tr.uniform(1.2, 3.2), tr.uniform(0, 6.28), 0.0, squash=tr.uniform(1.0, 1.5))
            n['bush'] += 1
        continue
    if rv > 0.5:
        if tr.random() < 0.3:
            TP.place(tr.choice(('bush1', 'bush2', 'bush3')), x, y, z - 0.2, tr.uniform(1.0, 2.2), tr.uniform(0, 6.28), 0.0, squash=1.2)
        continue
    room = room_at(x, y, z)
    if room < 5.0:
        continue
    portal = abs(x) > 141.0
    fs = 0.14 + 0.30 * float(S(60.0, 130.0, q)) + (0.35 if portal else 0.0)
    if tr.random() < fs:
        if clear(x, y, 1.0) and tr.random() < 0.6:
            TP.place(fir(), x, y, z - 0.4, min(tr.uniform(9.0, 17.0), room), tr.uniform(0, 6.28), tr.uniform(0.0, 0.03), squash=tr.uniform(0.75, 1.05))
            n['fir'] += 1
            KEEP.append((x, y, 0.8))
    elif clear(x, y, 1.6):
        h_t = min(tr.uniform(6.0, 12.0), room)
        TP.place(broad(0.78), x, y, z - 0.3, h_t, tr.uniform(0, 6.28), tr.uniform(0.0, 0.05))
        HUNG.append((x, y, z, h_t))
        n['broad'] += 1
        KEEP.append((x, y, 1.9))
    elif clear(x, y, 0.5) and tr.random() < 0.5:
        TP.place(tr.choice(('bush1', 'bush2', 'bush3')), x, y, z - 0.2, tr.uniform(1.0, 2.4), tr.uniform(0, 6.28), 0.0, squash=tr.uniform(1.0, 1.4))
        n['bush'] += 1
# plants hanging on the cliffs' faces and at the terraces' edges, where the eye sees them
for (az, h_) in HITS:
    t = math.radians(az)
    x, y = (h_[0] - 0.3) * math.sin(t), (h_[0] - 0.3) * math.cos(t)
    if any(abs(x - a) < 3.6 and abs(y - b) < 12.0 for a, b in FALL_AT) or any(math.hypot(x - a, y - b) < c - 1.5 for a, b, c in KEEP[:120]):
        continue
    if h_[2] > 0.72 and tr.random() < 0.45 and room_at(x, y, h_[1]) > 6.0:
        TP.place(fir() if tr.random() < 0.62 else broad(0.8), x, y, h_[1] - 0.4, min(tr.uniform(5.0, 11.0), room_at(x, y, h_[1])), tr.uniform(0, 6.28), 0.0)
        n['far'] += 1
    else:
        TP.place(tr.choice(('bush1', 'bush2', 'bush3')), x, y, h_[1] - 0.3, tr.uniform(0.9, 2.4), tr.uniform(0, 6.28), tr.uniform(0.0, 0.3), squash=tr.uniform(1.0, 1.6))
        n['bush'] += 1
# along the tops of the gorge's walls, up the gorge, on the hills beyond
TX, TY = trr * np.sin(tth), trr * np.cos(tth)
TZ = land_h(TX, TY, False)
e = 2.0
TS = np.hypot(land_h(TX + e, TY, False) - land_h(TX - e, TY, False), land_h(TX, TY + e, False) - land_h(TX, TY - e, False)) / (2 * e)
for x, y, z, sl, t, r, zt_ in zip(TX, TY, TZ, TS, tth, trr, TOPZ):
    if z < 6.0 or sl > 1.5 or (abs(x - 4.0) < gorge_half(y) + 3.0):
        continue
    if r < 500.0:                                   # they stand on the rocks' tops, as high as the rock there
        z = z if zt_ is None else zt_
    room = room_at(x, y, z, 15.0, 8.4)
    if room < 5.0:
        continue
    if tr.random() < 0.80 - 0.50 * float(S(0.46, 0.62, nz.fbm(x / 70.0 + 9.0, y / 70.0, 3))):          # gold in drifts among the firs
        TP.place(fir(), x, y, z - 0.4, min(tr.uniform(8.0, 16.0), room), tr.uniform(0, 6.28), tr.uniform(0.0, 0.03), squash=tr.uniform(0.7, 1.0))
    else:
        TP.place(broad(0.85), x, y, z - 0.3, min(tr.uniform(7.0, 13.0), room), tr.uniform(0, 6.28), tr.uniform(0.0, 0.05))
    n['far'] += 1
frs = np.random.RandomState(12)
hr_, ht_ = frs.uniform(1500.0, 4000.0, 9000), frs.uniform(-math.radians(9.0), math.radians(9.0), 9000)
HX, HY = hr_ * np.sin(ht_), hr_ * np.cos(ht_)
HZ = land_h(HX, HY, False)
for x, y, z in zip(HX, HY, HZ):
    if z > 8.0:
        TP.place(fir(0.0), x, y, z - 1.0, tr.uniform(16.0, 30.0), tr.uniform(0, 6.28), 0.0, squash=tr.uniform(0.9, 1.4))
        n['far'] += 1
# the islands' firs
for (az, r, k_), G in zip(ISLES, ISLEZ):
    x0, y0 = r * math.sin(math.radians(az)), r * math.cos(math.radians(az))

    def isle_z(dx, dy):
        q = min(G, key=lambda g: (g[0] - dx) ** 2 + (g[1] - dy) ** 2)
        return q[2]
    for (dx, dy, h_) in ((-1.6, 0.6, 13.5), (1.9, 1.2, 10.5), (4.4, -0.2, 7.0), (-4.2, 0.4, 6.0)):
        TP.place(fir(1.0), x0 + dx * k_, y0 + dy * k_, (isle_z(dx, dy) or 1.0) - 0.4, h_ * k_, tr.uniform(0, 6.28), tr.uniform(0.0, 0.05), squash=0.85)
    for (dx, dy, z) in tr.sample([g for g in G if g[2] is not None and g[2] > 0.5], 12):
        TP.place(tr.choice(('bush1', 'bush2', 'bush3')), x0 + dx * k_, y0 + dy * k_, z - 0.15, tr.uniform(0.6, 1.5), tr.uniform(0, 6.28), 0.0, squash=1.3)
    E.lantern(H, x0 + 0.5 * k_, y0 - 2.6 * k_, (isle_z(0.5, -2.6) or 1.0) - 0.2, 2.2)
# lanterns hung in the trees of the town, on their side toward the lake
k_l = 0
for (x, y, z, h_t) in HUNG:
    r = math.hypot(x, y)
    if tr.random() > 0.50 or (x, y) in HIDDEN:
        continue
    for j in range(tr.choice((1, 1, 1, 2, 2))):
        a_, d_ = tr.uniform(-0.9, 0.9), tr.uniform(0.34, 0.46) * h_t
        ux, uy = -x / r, -y / r
        lamp(x + d_ * (ux * math.cos(a_) - uy * math.sin(a_)), y + d_ * (uy * math.cos(a_) + ux * math.sin(a_)), z + h_t * tr.uniform(0.30, 0.70), 'tree', tr.choice((E.GOLD, E.CANDLE, E.CANDLE, E.HONEY)))
        k_l += 1
print('  lanterns in the trees', k_l, flush=True)
print('  trees', n, 'placed', TP.n, flush=True)

B.obj('halls', MATS)
B2.obj('bridges', MATS)
LA.build(sc)

# ---------- the light ----------
moon = L.sun(sc, 148.0, 33.0, 0.0, colour=(0.74, 0.82, 1.0, 1.0), angle_deg=0.55)
moon['on'] = 1.35
bg = L.setup_world(sc, (0.012, 0.017, 0.034, 1.0), 1.0)
nfc = sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH' and o.data.users == 1)
print('  own meshes: %d faces; lamps %d' % (nfc, len(LA.items)), flush=True)
json.dump(dict(scene='vale', haze_km=6.0, moon_colour=(0.74, 0.82, 1.0)), open(os.path.join(OUT, 'info.json'), 'w'))
if MODE == 'check':
    sys.exit(0)
print('render', flush=True)
if MODE == 'look':
    from mathutils import Vector
    L.render_settings(sc)
    c = sc.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 4, 2, 1, 14
    az_, el_ = (LR.SUN_AZ, LR.SUN_EL) if DAY else (148.0, 33.0)
    ob = [o for o in bpy.data.objects if o.data == moon][0]
    ob.rotation_euler = Vector((math.sin(math.radians(az_)) * math.cos(math.radians(el_)), math.cos(math.radians(az_)) * math.cos(math.radians(el_)), math.sin(math.radians(el_)))).to_track_quat('Z', 'Y').to_euler()
    moon.energy = 4.2 if DAY else 0.16
    moon.color = LR.SUN_COL if DAY else (0.70, 0.80, 1.0)
    bg.inputs['Color'].default_value = (0.42, 0.56, 0.86, 1.0) if DAY else (0.020, 0.030, 0.062, 1.0)
    bg.inputs['Strength'].default_value = 0.62 if DAY else 0.75
    L.set_switches(0.0 if DAY else 1.0, 0.0 if DAY else 1.0)
    LR.set_spill(not DAY)
    LA.set(not DAY)
    if not DAY:
        for ld in LA.data.values():
            ld.energy = ld['on'] * 0.30
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '8'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    if os.environ.get('PROF'):
        # what costs what: the same small picture without each kind of thing
        import time
        kinds = dict(first=())
        sc.render.resolution_percentage = 50
        sc.cycles.samples = 6
        for w, pre in kinds.items():
            for o in sc.objects:
                want = bool(pre) and o.name.startswith(pre)
                if o.hide_render != want:
                    o.hide_render = want
            t0 = time.time()
            bpy.ops.render.render(write_still=False)
            print('PROF without %-12s %5.1f s' % (os.environ.get('SKIP', 'nothing'), time.time() - t0), flush=True)
        sys.exit(0)
    L.render_to(sc, os.path.join(OUT, 'look_%s.png' % ('day' if DAY else 'night')), int(os.environ.get('LOOK_SPP', '14')), True)
    sys.exit(0)
if MODE == 'water':
    # only where the falling water is, put into the channels already there (after a change to nothing but the marking of it)
    L.render_settings(sc)
    moon.energy = 0.0
    bg.inputs['Strength'].default_value = 0.0
    LA.set(False)
    LR.set_spill(False)
    L.set_switches(0.0, 0.0)
    for q in LR.WATER:
        q.outputs[0].default_value = 1.0
    sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = LR.CLEAR
    L.render_to(sc, os.path.join(OUT, 'water.exr'), 16, False)
    d = dict(np.load(os.path.join(OUT, 'channels.npz')))
    d['W'] = np.clip(L.read_exr(os.path.join(OUT, 'water.exr'))[..., 0], 0.0, 1.0).astype(np.float16)
    np.savez_compressed(os.path.join(OUT, 'channels.npz'), **d)
    sys.exit(0)
LR.render_all(sc, OUT, moon, bg, 0.9, LA, SPP)
