"""The elven night's landscape (Carpe Diem, the Forge and Phaistos): a quiet valley across a lake under the moon, in the
spirit of the elven havens of The Lord of the Rings (her words: "the soothing Elven night from lord of the rings or
fellowship of the rings"), made as an original place for the Quiet Screen, not from any film or drawing.

On the left, a high wooded cliff; on a terrace in it, among tall silver-barked trees, an elven hall of slender towers and
tall lit windows, lanterns hung in the trees round it, a path of small lights down to the water; beside it a waterfall
falls from the cliff into the lake, pale in the moonlight. In the middle the valley opens: a river comes down to the
lake, and ridge after wooded ridge goes back into the mist, to snowy mountains far off. On the right, wooded hills, and
among them a small house with a light or two. The moon (drawn live in the sky) is in front, a little to the left, so the
land is lit from behind: silver on the ridges and the snow, the faces towards the eye in shadow.

usage: python land_elven.py OUT_DIR [samples]      (Blender 5.3 as a Python module: pip install bpy)
writes OUT_DIR/land_elven_light.jpg, OUT_DIR/land_elven_grey.jpg and OUT_DIR/land_elven_meta.json, and the four renders
(.exr)
"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_elven'
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 64
rnd = random.Random(2911)
nz = L.Noise(31)
nz2 = L.Noise(4409)

sc = L.reset()
L.setup_camera(sc)

TH_R = 0.03               # the river's mouth
TH_H, R_H, Z_H = -0.235, 1120.0, 96.0    # the elven hall: bearing, distance, terrace height
TH_F = -0.105             # the waterfall


def g(th, c, w):
    return np.exp(-((th - c) / w) ** 2)


def shore_r(th):
    return 820.0 + 80.0 * np.sin(th * 3.4 + 0.9) + 35.0 * np.sin(th * 8.1 + 0.3)


def river_x(Y):
    return Y * math.tan(TH_R) + 45.0 * np.sin((Y - 850.0) / 500.0) * L.smooth(850.0, 1500.0, Y)


def land_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    u = r - shore_r(th)
    # the cliff on the left, high and steep, with the hall's terrace cut into it
    cliff = (290.0 * g(th, -0.36, 0.16) ** 0.6 + 120.0 * g(th, -0.17, 0.07)) * L.smooth(0.0, 260.0, u) ** 0.7
    terr = g(th, TH_H, 0.045) * np.exp(-((r - R_H) / 70.0) ** 2)
    cliff = cliff * (1.0 - terr) + Z_H * terr
    # wooded hills on the right
    hills = 210.0 * g(th, 0.42, 0.22) ** 0.7 * L.smooth(0.0, 900.0, u) ** 0.8
    # ridge after ridge up the valley, each a little higher
    ridges = 0.0
    for (rr, hh, ww) in ((1700.0, 70.0, 260.0), (2600.0, 130.0, 380.0), (3800.0, 190.0, 520.0), (5400.0, 260.0, 700.0)):
        ridges = ridges + hh * np.exp(-((r - rr) / ww) ** 2) * (0.55 + 0.45 * nz.fbm(X / 700.0 + rr, Y / 700.0, 3) * 2.0 - 0.45)
    h = 4.0 + np.maximum(np.maximum(cliff, hills), ridges)
    rav = nz2.ridged(th * 34.0, r / 400.0, 5) - 0.45
    h = h + (40.0 * rav * L.smooth(40.0, 160.0, h) * (1.0 - terr) + 14.0 * (nz.fbm(X / 180.0, Y / 180.0, 4) - 0.5)) * L.smooth(0.0, 150.0, u)
    rx = (X - river_x(Y)) / (45.0 + 0.10 * np.maximum(Y - 800.0, 0.0))
    valley = np.exp(-rx * rx)
    h = h * (1.0 - 0.9 * valley) + 1.0 * valley
    ramp = L.smooth(-12.0, 40.0, u)
    return np.where(u < -12.0, -6.0, -6.0 + (h + 6.0) * ramp)


def mount_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    rg = nz.ridged(X / 2400.0 + 7.1, Y / 2400.0 + 2.7, 7)
    gul = nz2.ridged(X / 600.0 + 1.0, Y / 600.0 + 8.0, 4)
    side = 0.55 + 0.45 * L.smooth(0.0, 0.5, np.abs(th - 0.05))
    peaks = (1500.0 * g(th, 0.22, 0.06) * np.exp(-((r - 13500.0) / 2400.0) ** 2)
             + 1000.0 * g(th, -0.04, 0.05) * np.exp(-((r - 16000.0) / 2600.0) ** 2)
             + 1100.0 * g(th, 0.42, 0.07) * np.exp(-((r - 12000.0) / 2200.0) ** 2))
    h = (200.0 + 1300.0 * rg * side + 140.0 * gul + peaks) * L.smooth(6500.0, 10000.0, r)
    return h - 30.0


def ground_mat(name, base, snow_from=None, snowy=(0.70, 0.74, 0.82, 1.0)):
    m = L.new_mat(name)
    N = L.Nodes(m)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.92
    if snow_from is None:
        b.inputs['Base Color'].default_value = base
    else:
        geo = N.n('ShaderNodeNewGeometry')
        sep = N.n('ShaderNodeSeparateXYZ', geo.outputs['Position'])
        nsep = N.n('ShaderNodeSeparateXYZ', geo.outputs['Normal'])
        tex = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.0025, 6.0, 0.6)
        hgt = N.math('ADD', sep.outputs['Z'], N.math('MULTIPLY', N.math('SUBTRACT', tex.outputs['Factor'], 0.5), 420.0))
        hi = N.n('ShaderNodeMapRange', hgt, snow_from, snow_from + 180.0, 0.0, 1.0)
        flat = N.n('ShaderNodeMapRange', nsep.outputs['Z'], 0.42, 0.72, 0.0, 1.0)
        f = N.math('MULTIPLY', hi.outputs['Result'], flat.outputs['Result'])
        N.link(L.mix_rgb(N, f, base, snowy), b.inputs['Base Color'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def hall_mat(name, stone, roof, E0=3.6):
    """pale stone with tall windows, most of them lit warm, a few silver; roofs (fac -1) dark"""
    m = L.new_mat(name)
    try:
        m.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    fac = N.n('ShaderNodeAttribute', attribute_name='fac')
    bid = N.n('ShaderNodeAttribute', attribute_name='bid')
    sep = N.n('ShaderNodeSeparateXYZ', fac.outputs['Vector'])
    U, V = sep.outputs['X'], sep.outputs['Y']
    cw, ch = 3.0, 5.6
    cu = N.math('FLOOR', N.math('DIVIDE', U, cw))
    cv = N.math('FLOOR', N.math('DIVIDE', V, ch))
    fu = N.math('FRACT', N.math('DIVIDE', U, cw))
    fv = N.math('FRACT', N.math('DIVIDE', V, ch))
    win = N.math('MULTIPLY', N.math('GREATER_THAN', fu, 0.36), N.math('LESS_THAN', fu, 0.64))
    win = N.math('MULTIPLY', win, N.math('MULTIPLY', N.math('GREATER_THAN', fv, 0.16), N.math('LESS_THAN', fv, 0.88)))
    win = N.math('MULTIPLY', win, N.math('GREATER_THAN', V, 0.9))
    seed = N.n('ShaderNodeCombineXYZ', cu, cv, N.math('MULTIPLY', bid.outputs['Factor'], 977.0))
    wn = N.n('ShaderNodeTexWhiteNoise', seed.outputs[0], noise_dimensions='3D')
    rgb = N.n('ShaderNodeSeparateXYZ', wn.outputs['Color'])
    lit = N.math('MULTIPLY', win, N.math('LESS_THAN', wn.outputs['Value'], 0.62))
    cool = N.math('LESS_THAN', rgb.outputs['X'], 0.18)
    warm = N.math('SUBTRACT', 1.0, cool)
    s = N.math('MULTIPLY', N.math('MULTIPLY', lit, N.math('ADD', 0.35, N.math('MULTIPLY', rgb.outputs['Y'], 0.65))), E0)
    ew = N.n('ShaderNodeEmission')
    ew.inputs['Color'].default_value = (1.0, 0.70, 0.38, 1.0)
    N.link(N.math('MULTIPLY', N.math('MULTIPLY', s, warm), fw), ew.inputs['Strength'])
    ec = N.n('ShaderNodeEmission')
    ec.inputs['Color'].default_value = (0.74, 0.84, 1.0, 1.0)
    N.link(N.math('MULTIPLY', N.math('MULTIPLY', s, cool), fc), ec.inputs['Strength'])
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.8
    N.link(L.mix_rgb(N, N.math('LESS_THAN', V, -0.5), stone, roof), b.inputs['Base Color'])
    a1 = N.n('ShaderNodeAddShader', b.outputs[0], ew.outputs[0])
    a2 = N.n('ShaderNodeAddShader', a1.outputs[0], ec.outputs[0])
    N.link(a2.outputs[0], N.out.inputs['Surface'])
    return m


def falls_mat():
    """the waterfall: pale water, catching the moon, with a faint silver light of its own"""
    m = L.new_mat('falls')
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    geo = N.n('ShaderNodeNewGeometry')
    tex = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.25, 4.0, 0.6)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.80, 0.84, 0.90, 1.0)
    b.inputs['Roughness'].default_value = 0.6
    e = N.n('ShaderNodeEmission')
    e.inputs['Color'].default_value = (0.78, 0.86, 1.0, 1.0)
    N.link(N.math('MULTIPLY', N.math('MULTIPLY', tex.outputs['Factor'], 0.9), fc), e.inputs['Strength'])
    a1 = N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0])
    N.link(a1.outputs[0], N.out.inputs['Surface'])
    return m


M_LAND = ground_mat('land', (0.022, 0.030, 0.028, 1.0))
M_MOUNT = ground_mat('mount', (0.040, 0.044, 0.052, 1.0), snow_from=900.0)
M_HALL = hall_mat('hall', (0.52, 0.52, 0.50, 1.0), (0.10, 0.12, 0.15, 1.0))
M_FIR = ground_mat('fir', (0.014, 0.024, 0.020, 1.0))
M_SILVER = ground_mat('silver', (0.20, 0.22, 0.22, 1.0))
M_FALLS = falls_mat()
M_LW = L.lamp_material('lamp_warm', (1.0, 0.72, 0.40, 1.0), 45.0, True)
M_LC = L.lamp_material('lamp_cool', (0.76, 0.86, 1.0, 1.0), 45.0, False)


def gz(x, y):
    return float(land_h(np.array(x), np.array(y)))


print('land', flush=True)
L.polar_terrain('land', -0.90, 0.90, 1200, 600.0, 7500.0, 400, land_h, M_LAND, rpow=1.7)
L.polar_terrain('mountains', -0.92, 0.92, 760, 6000.0, 26000.0, 150, mount_h, M_MOUNT, rpow=1.2)

# ---------- the elven hall ----------
print('hall', flush=True)
Hb = L.Builder()
hx, hy = R_H * math.sin(TH_H), R_H * math.cos(TH_H)
yaw = -TH_H
c_, s_ = math.cos(yaw), math.sin(yaw)


def at(dx, dy):
    X, Y = L.rot(dx, dy, c_, s_)
    return hx + X, hy + Y


for (dx, dy, w, d, h, roof, rh) in ((0.0, 0.0, 46.0, 18.0, 17.0, 'gable', 9.0), (-30.0, 8.0, 18.0, 14.0, 24.0, 'gable', 8.0),
                                    (31.0, 6.0, 20.0, 14.0, 13.0, 'gable', 7.0), (-14.0, -14.0, 26.0, 10.0, 8.0, 'gable', 5.0),
                                    (-44.0, 2.0, 7.0, 7.0, 40.0, 'spire', 9.0), (20.0, 12.0, 6.0, 6.0, 34.0, 'spire', 8.0),
                                    (46.0, -4.0, 5.0, 5.0, 26.0, 'spire', 7.0), (8.0, 22.0, 30.0, 14.0, 20.0, 'gable', 9.0)):
    x, y = at(dx, dy)
    L.house(Hb, x, y, Z_H, w, d, h, yaw, rnd.random(), roof=roof, roof_h=rh, sink=10.0)
# a small house among the hills on the right
for (th, rr, w, h) in ((0.33, 1350.0, 12.0, 7.0), (0.36, 1420.0, 8.0, 9.0)):
    x, y = rr * math.sin(th), rr * math.cos(th)
    L.house(Hb, x, y, gz(x, y), w, 9.0, h, -th, rnd.random(), roof='gable', roof_h=5.0)
Hb.obj('hall', M_HALL)

# ---------- the waterfall ----------
fv = []
ff = []
zt = gz(1000.0 * math.sin(TH_F), 1000.0 * math.cos(TH_F) + 40.0)
rf = float(shore_r(np.array(TH_F))) + 30.0
NZ = 30
for j in range(NZ):
    z = max(zt, 60.0) * (1.0 - j / (NZ - 1))
    wv = 7.0 + 6.0 * (j / (NZ - 1)) ** 1.5
    for k in (-1, 1):
        th = TH_F + k * wv / rf
        fv.append((rf * math.sin(th), rf * math.cos(th) - 6.0 * (j / (NZ - 1)), z))
for j in range(NZ - 1):
    a = j * 2
    ff.append([a, a + 1, a + 3, a + 2])
L.mesh_object('falls', np.array(fv), np.array(ff), M_FALLS)

# ---------- lamps ----------
lampsW = []
lampsC = []
# lanterns in the trees round the hall, and on its terraces
for k in range(46):
    dx = rnd.uniform(-70.0, 70.0)
    dy = rnd.uniform(-30.0, 40.0)
    x, y = at(dx, dy)
    lampsW.append((x, y, Z_H + rnd.uniform(4.0, 22.0), 0.45))
for k in range(12):
    x, y = at(rnd.uniform(-60.0, 60.0), rnd.uniform(-25.0, 30.0))
    lampsC.append((x, y, Z_H + rnd.uniform(6.0, 26.0), 0.40))
# the path down to the water, winding
zz = Z_H
k = 0
xside = -10.0
while zz > 8.0:
    x, y = at(xside, -28.0 - k * 0.6)
    lampsW.append((x, y, zz + 1.5, 0.38))
    zz -= 3.2
    xside += 6.0 if (k // 6) % 2 == 0 else -6.0
    k += 1
# by the water below the hall: a landing with lamps; the small house's lights; a few silver lights along the shore
for k in range(9):
    th = TH_H + 0.012 * (k - 4)
    r = float(shore_r(np.array(th))) + 12.0
    lampsW.append((r * math.sin(th), r * math.cos(th), 3.2, 0.42))
for (th, rr) in ((0.33, 1340.0), (0.36, 1410.0)):
    x, y = rr * math.sin(th), rr * math.cos(th)
    lampsW.append((x, y - 8.0, gz(x, y) + 3.0, 0.45))
for k in range(16):
    th = rnd.uniform(-0.05, 0.55)
    r = float(shore_r(np.array(th))) + rnd.uniform(10.0, 40.0)
    x, y = r * math.sin(th), r * math.cos(th)
    lampsC.append((x, y, gz(x, y) + rnd.uniform(2.0, 5.0), 0.38))


def lamp_obj(name, lamps, mat):
    v = []
    f = []
    for (x, y, z, r) in lamps:
        o = len(v)
        for (dx, dy, dz) in ((r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)):
            v.append((x + dx, y + dy, z + dz))
        for (a, b, cc) in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
            f.append([o + a, o + b, o + cc])
    return L.mesh_object(name, v, np.array(f), mat)


lamp_obj('lamps_warm', lampsW, M_LW)
lamp_obj('lamps_cool', lampsC, M_LC)
print('  lamps', len(lampsW), len(lampsC), flush=True)

# ---------- the woods: firs everywhere on the land, tall silver trees round the hall ----------
print('trees', flush=True)
T = L.Trees()
NT = 150000
tx = np.random.RandomState(8).uniform(-3500.0, 3500.0, NT)
ty = np.random.RandomState(9).uniform(700.0, 6500.0, NT)
tth, trr = L.bearing_dist(tx, ty)
tu = trr - shore_r(tth)
tz = land_h(tx, ty)
far = L.smooth(1500.0, 6000.0, trr)
keepp = (0.55 + 0.45 * L.smooth(0.25, 0.55, nz.fbm(tx / 300.0, ty / 300.0, 4))) * (1.0 - 0.75 * far)
hallz = g(tth, TH_H, 0.05) * np.exp(-((trr - R_H) / 60.0) ** 2)
keep = (np.random.RandomState(10).rand(NT) < keepp) & (tu > 14.0) & (tz > 3.0) & (np.abs(tth) < 0.88) & (hallz < 0.4)
keep &= np.abs(tx - river_x(ty)) > 30.0
for x, y, z, rr_ in zip(tx[keep], ty[keep], tz[keep], trr[keep]):
    sc_ = 1.0 + 0.6 * (rr_ > 2500.0)
    h = rnd.uniform(12.0, 24.0) * sc_
    T.fir(x, y, z - 0.5, h, h * rnd.uniform(0.18, 0.26), tiers=3 if h > 18 else 2, seg=5)
print('  firs', int(keep.sum()), flush=True)
T.obj('firs', M_FIR)
T2 = L.Trees()
for k in range(26):
    x, y = at(rnd.uniform(-80.0, 80.0), rnd.uniform(-20.0, 45.0))
    h = rnd.uniform(34.0, 52.0)
    T2.broad(x, y, gz(x, y) if abs(gz(x, y) - Z_H) > 30.0 else Z_H - 1.0, h, h * rnd.uniform(0.20, 0.28))
T2.obj('silver_trees', M_SILVER)

# ---------- the light: the moon in front, a little to the left (as in the live sky), and the sky ----------
# (this valley's lanterns are still glowing shapes, not yet real lights as in land_city.py: they show in the emit
# render and light nothing, so its glow render is empty)
LA = L.Lamps()
LA.build(sc)
moon = L.sun(sc, -17.9, 11.5, 0.0, colour=(0.78, 0.84, 1.0, 1.0), angle_deg=0.55)
moon['on'] = 0.85
bg = L.setup_world(sc, (0.014, 0.020, 0.034, 1.0), 1.0)
print('render', flush=True)
ch = L.render_all(sc, OUT, moon, bg, 1.0, LA, dict(moon=SAMPLES, glow=8, emit=24, depth=6))
n = L.save_channels(ch, L.halos(ch), os.path.join(OUT, 'land_elven'))
print('wrote', os.path.join(OUT, 'land_elven_*'), n, flush=True)
