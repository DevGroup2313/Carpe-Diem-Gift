"""The starlit night's landscape (Ingenium and Clavis): a city of lights across the water, on two hills either side of
a river's mouth, joined by two bridges of arches; a palace on the left hill; old towers and domes by the river; lamplit
streets climbing the hills; the quays lit along the water; dark woods above the houses; and behind it all a range of
mountains with snow on the peaks, higher at the sides and low in the middle, where the river's valley goes far back.
An original city, made for the Quiet Screen.

usage: python land_city.py OUT_DIR [samples]      (Blender 5.3 as a Python module: pip install bpy)
writes OUT_DIR/land_city.jpg (the five channels) and the four renders (moon, warm, cool, depth .exr)
"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_city'
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 64
rnd = random.Random(1789)
nz = L.Noise(77)
nz2 = L.Noise(1312)

sc = L.reset()
L.setup_camera(sc)

TH_R = 0.05          # the river's mouth, a little right of straight ahead (radians)


def g(th, c, w):
    return np.exp(-((th - c) / w) ** 2)


def shore_r(th):
    return 960.0 + 110.0 * np.sin(th * 3.1 + 0.5) + 50.0 * np.sin(th * 7.3 + 1.9)


def river_x(Y):
    return Y * math.tan(TH_R) + 55.0 * np.sin((Y - 950.0) / 650.0) * L.smooth(950.0, 1600.0, Y)


def river_w(Y):
    return 62.0 - 18.0 * L.smooth(950.0, 2600.0, Y)


def crest_h(th):
    h = (30.0 + 178.0 * g(th, -0.30, 0.15) + 150.0 * g(th, 0.36, 0.19) + 80.0 * g(th, -0.64, 0.12) + 70.0 * g(th, 0.68, 0.12)
         + 40.0 * (nz.fbm(th * 7.0 + 3.3, 0.5, 4) - 0.5))
    return h * (1.0 - 0.82 * g(th, TH_R, 0.075))


def crest_r(th):
    return shore_r(th) + 640.0 + 260.0 * (nz2.fbm(th * 5.0 + 1.1, 2.5, 3) - 0.5)


def slope_t(X, Y):
    th, r = L.bearing_dist(X, Y)
    rs = shore_r(th)
    return th, r, (r - rs) / (crest_r(th) - rs), r - rs


def land_h(X, Y):
    th, r, t, u = slope_t(X, Y)
    up = L.smooth(0.0, 1.0, np.clip(t, 0.0, 1.0)) ** 0.85
    beyond = 1.0 - 0.30 * L.smooth(1.0, 2.6, t)
    h = crest_h(th) * np.where(t < 1.0, up, beyond)
    h = h + 95.0 * L.smooth(1700.0, 4200.0, r) * (0.55 + 0.45 * nz.fbm(X / 900.0, Y / 900.0, 3))
    # spurs and ravines running down the slopes, and the ground's small roughness
    rav = nz2.ridged(th * 42.0, r / 380.0, 4) - 0.45
    h = h + (22.0 * rav * L.smooth(0.05, 0.5, t) + 14.0 * (nz.fbm(X / 220.0, Y / 220.0, 4) - 0.5)) * L.smooth(0.0, 0.25, t)
    h = h + 7.0
    rx = (X - river_x(Y)) / (river_w(Y) + 0.10 * np.maximum(Y - 900.0, 0.0))
    valley = np.exp(-rx * rx)
    h = h * (1.0 - 0.93 * valley) + 1.5 * valley
    ramp = L.smooth(-15.0, 70.0, u)
    return np.where(u < -15.0, -6.0, -6.0 + (h + 6.0) * ramp)


def mount_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    side = 0.38 + 0.62 * L.smooth(0.05, 0.56, np.abs(th - 0.02))
    rg = nz.ridged(X / 2600.0 + 3.1, Y / 2600.0 + 1.7, 7)
    gul = nz2.ridged(X / 650.0 + 9.0, Y / 650.0 + 4.0, 4)
    peaks = (1250.0 * g(th, -0.52, 0.07) * np.exp(-((r - 11500.0) / 2200.0) ** 2)
             + 1400.0 * g(th, 0.58, 0.08) * np.exp(-((r - 12500.0) / 2400.0) ** 2)
             + 700.0 * g(th, 0.13, 0.05) * np.exp(-((r - 15500.0) / 2500.0) ** 2))
    h = (260.0 + 1650.0 * rg * side + 160.0 * gul * side + peaks) * L.smooth(4200.0, 8000.0, r)
    return h - 30.0


# ---------- materials ----------
def ground_mat(name, base, snow_from=None, snowy=(0.80, 0.83, 0.90, 1.0)):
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
        tex = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.0012, 6.0, 0.6)
        # snow where it is high and not too steep, its edge ragged
        hgt = N.math('ADD', sep.outputs['Z'], N.math('MULTIPLY', N.math('SUBTRACT', tex.outputs['Factor'], 0.5), 700.0))
        hi = N.n('ShaderNodeMapRange', hgt, snow_from, snow_from + 260.0, 0.0, 1.0)
        flat = N.n('ShaderNodeMapRange', nsep.outputs['Z'], 0.50, 0.78, 0.0, 1.0)
        f = N.math('MULTIPLY', hi.outputs['Result'], flat.outputs['Result'])
        N.link(L.mix_rgb(N, f, base, snowy), b.inputs['Base Color'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def city_mat(name, stone, roof, E0=4.2, lit_lo=0.08, lit_hi=0.50, cool_share=0.14, cw=2.4, ch=3.0, wx=(0.30, 0.70), wy=(0.30, 0.72)):
    """stone walls with windows: each window lit or not, warm or (a few) silver, by chance; roofs (fac -1) have none"""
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
    cu = N.math('FLOOR', N.math('DIVIDE', U, cw))
    cv = N.math('FLOOR', N.math('DIVIDE', V, ch))
    fu = N.math('FRACT', N.math('DIVIDE', U, cw))
    fv = N.math('FRACT', N.math('DIVIDE', V, ch))
    win = N.math('MULTIPLY', N.math('GREATER_THAN', fu, wx[0]), N.math('LESS_THAN', fu, wx[1]))
    win = N.math('MULTIPLY', win, N.math('MULTIPLY', N.math('GREATER_THAN', fv, wy[0]), N.math('LESS_THAN', fv, wy[1])))
    win = N.math('MULTIPLY', win, N.math('GREATER_THAN', V, 0.9))
    seed = N.n('ShaderNodeCombineXYZ', cu, cv, N.math('MULTIPLY', bid.outputs['Factor'], 977.0))
    wn = N.n('ShaderNodeTexWhiteNoise', seed.outputs[0], noise_dimensions='3D')
    rgb = N.n('ShaderNodeSeparateXYZ', wn.outputs['Color'])
    prob = N.math('ADD', lit_lo, N.math('MULTIPLY', N.math('FRACT', N.math('MULTIPLY', bid.outputs['Factor'], 13.7)), lit_hi - lit_lo))
    lit = N.math('MULTIPLY', win, N.math('LESS_THAN', wn.outputs['Value'], prob))
    cool = N.math('LESS_THAN', rgb.outputs['X'], cool_share)
    warm = N.math('SUBTRACT', 1.0, cool)
    s = N.math('MULTIPLY', lit, N.math('ADD', 0.22, N.math('MULTIPLY', N.math('POWER', rgb.outputs['Y'], 2.0), 0.78)))
    s = N.math('MULTIPLY', s, E0)
    ew = N.n('ShaderNodeEmission')
    ew.inputs['Color'].default_value = (1.0, 0.64, 0.30, 1.0)
    N.link(N.math('MULTIPLY', N.math('MULTIPLY', s, warm), fw), ew.inputs['Strength'])
    ec = N.n('ShaderNodeEmission')
    ec.inputs['Color'].default_value = (0.70, 0.80, 1.0, 1.0)
    N.link(N.math('MULTIPLY', N.math('MULTIPLY', s, cool), fc), ec.inputs['Strength'])
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.85
    isroof = N.math('LESS_THAN', V, -0.5)
    N.link(L.mix_rgb(N, isroof, stone, roof), b.inputs['Base Color'])
    a1 = N.n('ShaderNodeAddShader', b.outputs[0], ew.outputs[0])
    a2 = N.n('ShaderNodeAddShader', a1.outputs[0], ec.outputs[0])
    N.link(a2.outputs[0], N.out.inputs['Surface'])
    return m


M_LAND = ground_mat('land', (0.045, 0.050, 0.046, 1.0))
M_MOUNT = ground_mat('mount', (0.055, 0.056, 0.064, 1.0), snow_from=1150.0)
M_CITY = city_mat('city', (0.46, 0.43, 0.39, 1.0), (0.17, 0.12, 0.11, 1.0))
M_GRAND = city_mat('grand', (0.60, 0.57, 0.52, 1.0), (0.30, 0.33, 0.38, 1.0), E0=4.6, lit_lo=0.55, lit_hi=0.85, cool_share=0.22, cw=3.2, ch=4.4, wx=(0.33, 0.67), wy=(0.22, 0.84))
M_STONE = ground_mat('stone', (0.42, 0.40, 0.37, 1.0))
M_TREE = ground_mat('tree', (0.020, 0.035, 0.026, 1.0))
M_LW = L.lamp_material('lamp_warm', (1.0, 0.70, 0.36, 1.0), 55.0, True)
M_LC = L.lamp_material('lamp_cool', (0.74, 0.84, 1.0, 1.0), 60.0, False)

# ---------- the land ----------
print('land', flush=True)
L.polar_terrain('land', -0.90, 0.90, 1100, 650.0, 5200.0, 300, land_h, M_LAND, rpow=1.7)
L.polar_terrain('mountains', -0.92, 0.92, 760, 4300.0, 24000.0, 150, mount_h, M_MOUNT, rpow=1.25)

# ---------- the city ----------
print('city', flush=True)
B = L.Builder()
G = L.Builder()
n_b = 0
step = 9.5
xs = np.arange(-2000.0, 1900.0, step)
ys = np.arange(760.0, 3000.0, step)
GX, GY = np.meshgrid(xs, ys)
GX = GX + (np.random.RandomState(4).rand(*GX.shape) - 0.5) * step * 0.8
GY = GY + (np.random.RandomState(5).rand(*GY.shape) - 0.5) * step * 0.8
TH, RR, TT, U = slope_t(GX, GY)
Z = land_h(GX, GY)
gx = 1.6
dzdx = (land_h(GX + gx, GY) - land_h(GX - gx, GY)) / (2 * gx)
dzdy = (land_h(GX, GY + gx) - land_h(GX, GY - gx)) / (2 * gx)
slope = np.hypot(dzdx, dzdy)
inriver = np.abs(GX - river_x(GY)) < (river_w(GY) + 0.10 * np.maximum(GY - 900.0, 0.0)) * 1.05 + 14.0
centre = np.exp(-((TH - TH_R) / 0.24) ** 2)
mask = L.smooth(-0.66, -0.52, TH) * (1.0 - L.smooth(0.52, 0.64, TH))
band = np.mod(Z, 13.0) / 13.0          # the terraces: a street every 13 m of height
dens = (1.0 - 0.72 * np.clip(TT, 0.0, 1.0)) * (0.55 + 0.45 * centre) * mask
dens *= np.clip(0.25 + 1.2 * (nz2.fbm(GX / 260.0, GY / 260.0, 3) - 0.2), 0.0, 1.0)
ok = (U > 26.0) & (~inriver) & (slope < 0.62) & (Z > 2.0) & (TT < 1.02) & (band > 0.17)
pick = ok & (np.random.RandomState(6).rand(*GX.shape) < np.clip(dens, 0.0, 0.95))
for cx, cy, z0, th, cen, t in zip(GX[pick], GY[pick], Z[pick], TH[pick], centre[pick], TT[pick]):
    w = rnd.uniform(6.0, 10.0) + 4.0 * cen * rnd.random()
    d = rnd.uniform(7.0, 11.0)
    floors = 2 + int(rnd.random() * (2.0 + 3.5 * cen * (1.0 - min(t, 1.0))))
    h = floors * 3.0 + 0.8
    yaw = -th + rnd.uniform(-0.16, 0.16)
    roof = rnd.choices(['gable', 'hip', 'flat'], [0.64, 0.21, 0.15])[0]
    L.house(B, cx, cy, z0, w, d, h, yaw, rnd.random(), roof=roof)
    n_b += 1
print('  houses', n_b, flush=True)
# the terrace streets' lamps
SX, SY = GX[::2, ::2], GY[::2, ::2]
SZ, SB, ST, SU, STH = Z[::2, ::2], band[::2, ::2], TT[::2, ::2], U[::2, ::2], TH[::2, ::2]
sm = mask[::2, ::2]
street = (SB < 0.10) & (SU > 30.0) & (ST < 1.0) & (~inriver[::2, ::2]) & (np.random.RandomState(12).rand(*SX.shape) < 0.42 * sm)
street_lamps = list(zip(SX[street], SY[street], SZ[street]))
print('  street lamps', len(street_lamps), flush=True)

# the old town by the river: bell towers, domes
for k in range(9):
    side = -1 if k % 2 == 0 else 1
    yy = rnd.uniform(1000.0, 1700.0)
    xx = float(river_x(yy)) + side * (float(river_w(yy)) + 25.0 + rnd.uniform(0.0, 90.0))
    z0 = float(land_h(np.array(xx), np.array(yy)))
    L.house(B, xx, yy, z0, 9.0, 9.0, rnd.uniform(30.0, 48.0), -math.atan2(xx, yy), rnd.random(), roof='spire', roof_h=6.0)
for (xx, yy, rr) in ((-150.0, 1180.0, 13.0), (260.0, 1320.0, 10.0), (-330.0, 1420.0, 9.0)):
    z0 = float(land_h(np.array(xx), np.array(yy)))
    L.house(G, xx, yy, z0, rr * 2.3, rr * 2.3, 16.0, -math.atan2(xx, yy), 0.55, roof='flat')
    L.dome(G, xx, yy, z0 + 16.0, rr, 0.5, stretch=1.15, spike=4.0)

# the palace on the left hill's crest: a long front on stepped terraces, a dome and two smaller ones, two tall towers
th_p = -0.30
r_p = float(crest_r(np.array(th_p))) - 30.0
px, py = r_p * math.sin(th_p), r_p * math.cos(th_p)
pz = float(land_h(np.array(px), np.array(py)))
yaw_p = -th_p
c, s_ = math.cos(yaw_p), math.sin(yaw_p)


def at(dx, dy):
    X, Y = L.rot(dx, dy, c, s_)
    return px + X, py + Y


def gz(x, y):
    return float(land_h(np.array(x), np.array(y)))


for (dx, dy, w, d, h, roof, zz) in ((0, 0, 132, 30, 26, 'hip', 0.0), (0, 2, 54, 22, 14, 'flat', 26.0),
                                    (-62, 4, 26, 26, 34, 'hip', 0.0), (62, 4, 26, 26, 34, 'hip', 0.0),
                                    (0, -34, 150, 14, 11, 'flat', -9.0), (0, -56, 168, 12, 9, 'flat', -20.0),
                                    (0, -76, 120, 10, 7, 'flat', -30.0)):
    x, y = at(dx, dy)
    L.house(G, x, y, pz + zz, w, d, h, yaw_p, 0.37 + 0.1 * rnd.random(), roof=roof, sink=16.0 if zz <= 0 else 0.5)
for dx in (-48.0, 48.0):
    x, y = at(dx, 16.0)
    L.house(G, x, y, pz, 11.0, 11.0, 60.0, yaw_p, 0.9, roof='spire', roof_h=7.0)
x, y = at(0.0, 2.0)
L.dome(G, x, y, pz + 40.0, 14.0, 0.4, stretch=1.25, spike=7.0)
for dx in (-22.0, 22.0):
    x, y = at(dx, 2.0)
    L.dome(G, x, y, pz + 40.0, 5.5, 0.4, stretch=1.2, spike=3.0)

# ---------- the bridges ----------
print('bridges', flush=True)
S = L.Builder()
lampsW = []
lampsC = []


def bridge(yc, deck, n, width=16.0, extra=40.0):
    x0 = float(river_x(np.array(yc))) - float(river_w(np.array(yc))) - extra
    x1 = float(river_x(np.array(yc))) + float(river_w(np.array(yc))) + extra
    span = (x1 - x0) / n
    pier = span * 0.16
    yf, yb = yc - width / 2, yc + width / 2
    # the deck and its parapets
    L.house(S, (x0 + x1) / 2, yc, deck - 2.6, x1 - x0, width, 2.6, 0.0, 0.0, roof='flat', sink=0.0)
    for yy in (yf + 0.4, yb - 0.4):
        L.house(S, (x0 + x1) / 2, yy, deck, x1 - x0, 0.6, 1.1, 0.0, 0.0, roof='flat', sink=0.0)
    for i in range(n):
        a = x0 + i * span + pier / 2
        b = x0 + (i + 1) * span - pier / 2
        xm = (a + b) / 2
        R = (b - a) / 2
        spring = deck - 2.6 - R - 1.2
        # the piers
        L.house(S, x0 + i * span, yc, -3.0, pier, width + 2.0, spring + 3.0, 0.0, 0.0, roof='flat', sink=0.0)
        if i == n - 1:
            L.house(S, x1, yc, -3.0, pier, width + 2.0, spring + 3.0, 0.0, 0.0, roof='flat', sink=0.0)
        # the spandrels (front and back) and the arch's underside
        K = 14
        verts = []
        faces = []
        for (y, o) in ((yf, 0), (yb, 1)):
            for k in range(K + 1):
                ph = math.pi * k / K
                verts.append((xm - R * math.cos(ph), y, spring + R * math.sin(ph)))
                verts.append((xm - R * math.cos(ph), y, deck - 2.6))
        for k in range(K):
            for o in (0, 1):
                base = o * (K + 1) * 2
                faces.append([base + 2 * k, base + 2 * k + 2, base + 2 * k + 3, base + 2 * k + 1])
            f0 = 2 * k
            b0 = (K + 1) * 2 + 2 * k
            faces.append([f0, b0, b0 + 2, f0 + 2])
        # the arch's sides down to the water
        for (y,) in ((yf,), (yb,)):
            pass
        S.add(verts, faces, None, 0.0)
    # lamps on the parapets, warm and silver by turns
    k = 0
    x = x0 + 4.0
    while x < x1 - 2.0:
        for yy in (yf + 0.4, yb - 0.4):
            (lampsW if k % 3 != 1 else lampsC).append((x, yy, deck + 3.4, 0.55))
        k += 1
        x += 10.0


bridge(1030.0, 18.0, 7)
bridge(1420.0, 15.0, 6, width=13.0, extra=30.0)

# ---------- lamps: the quays, the river banks, the streets up the hills ----------
print('lamps', flush=True)
th = -0.60
while th < 0.60:
    if rnd.random() < 0.68:
        t2 = th + rnd.uniform(-0.004, 0.004)
        r = float(shore_r(np.array(t2))) + rnd.uniform(16.0, 30.0)
        x, y = r * math.sin(t2), r * math.cos(t2)
        if abs(x - float(river_x(np.array(y)))) > float(river_w(np.array(y))) + 6.0:
            z = gz(x, y)
            (lampsC if rnd.random() < 0.45 else lampsW).append((x, y, max(z, 0.0) + rnd.uniform(3.5, 5.0), rnd.uniform(0.40, 0.58)))
    th += 0.0125
for side in (-1, 1):
    yy = 1000.0
    while yy < 2200.0:
        x = float(river_x(np.array(yy))) + side * (float(river_w(np.array(yy))) + 8.0)
        z = gz(x, yy)
        if rnd.random() < 0.8:
            (lampsW if rnd.random() < 0.6 else lampsC).append((x, yy, max(z, 0.0) + 4.0, 0.45))
        yy += 24.0
# boats moored off the quays, each with a lantern
for k in range(34):
    t2 = rnd.uniform(-0.55, 0.55)
    if abs(t2 - TH_R) < 0.05:
        continue
    r = float(shore_r(np.array(t2))) - rnd.uniform(14.0, 70.0)
    lampsW.append((r * math.sin(t2), r * math.cos(t2), rnd.uniform(1.3, 2.4), 0.32))
for (x, y, z) in street_lamps:
    (lampsW if rnd.random() < 0.82 else lampsC).append((x, y, z + 4.0, 0.42))
# the palace's terraces: a lamp on each balustrade
for dx in np.arange(-70.0, 71.0, 7.0):
    for (dy, zz) in ((-27.0, 2.0), (-50.0, -9.0 + 0.0), (-71.0, -20.0)):
        x, y = at(dx, dy)
        lampsW.append((x, y, pz + zz + 1.6, 0.5))
# villages far up the valley and on the far slopes: small lights, fewer and fainter the further they are
for k in range(26):
    t2 = rnd.uniform(-0.50, 0.55)
    r = rnd.uniform(2600.0, 7200.0)
    cxv, cyv = r * math.sin(t2), r * math.cos(t2)
    for j in range(rnd.randint(3, 11)):
        x = cxv + rnd.gauss(0.0, 45.0)
        y = cyv + rnd.gauss(0.0, 45.0)
        z = max(gz(x, y), float(mount_h(np.array(x), np.array(y))))
        if z < 3.0:
            continue
        (lampsW if rnd.random() < 0.75 else lampsC).append((x, y, z + 4.0, 1.1 + r / 5000.0))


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

# ---------- trees: woods above the houses, cypresses among them ----------
print('trees', flush=True)
T = L.Trees()
tx = np.random.RandomState(8).uniform(-2300.0, 2300.0, 90000)
ty = np.random.RandomState(9).uniform(800.0, 3800.0, 90000)
tth, trr, ttt, tu = slope_t(tx, ty)
tz = land_h(tx, ty)
tin = np.abs(tx - river_x(ty)) < river_w(ty) + 20.0
wood = np.clip(L.smooth(0.30, 0.62, nz.fbm(tx / 420.0, ty / 420.0, 4)) * L.smooth(0.55, 0.95, ttt) + 0.5 * L.smooth(0.9, 1.3, ttt), 0.0, 1.0)
wood = wood * L.smooth(60.0, 160.0, tu) * (tz > 20.0)
keep = (np.random.RandomState(10).rand(90000) < wood * 0.85) & (~tin) & (np.abs(tth) < 0.85)
for x, y, z in zip(tx[keep], ty[keep], tz[keep]):
    h = rnd.uniform(9.0, 17.0)
    T.fir(x, y, z - 0.5, h, h * rnd.uniform(0.20, 0.30), tiers=2, seg=5)
# cypresses here and there among the houses
cyp = (np.random.RandomState(11).rand(90000) < 0.05 * (1.0 - np.clip(ttt, 0, 1))) & (tu > 40.0) & (~tin) & (np.abs(tth) < 0.6) & (tz > 3.0)
for x, y, z in zip(tx[cyp], ty[cyp], tz[cyp]):
    h = rnd.uniform(9.0, 15.0)
    T.fir(x, y, z - 0.5, h, rnd.uniform(1.1, 1.8), tiers=1, seg=5, trunk=0.05)
print('  trees', int(keep.sum()), 'cypresses', int(cyp.sum()), flush=True)
T.obj('trees', M_TREE)

B.obj('houses', M_CITY)
G.obj('grand', M_GRAND)
S.obj('bridges', M_STONE)

# ---------- the light: a moon low on the right, behind the eye's shoulder (it is not in the picture), and the sky ----------
moon = L.sun(sc, 112.0, 24.0, 0.0, colour=(0.72, 0.80, 1.0, 1.0))
moon['on'] = 0.9
bg = L.setup_world(sc, (0.020, 0.026, 0.060, 1.0), 1.0)
print('render', flush=True)
ch = L.render_all(sc, OUT, SAMPLES, moon, bg, 1.0)
n = L.save_channels(ch, os.path.join(OUT, 'land_city.jpg'))
print('wrote', os.path.join(OUT, 'land_city.jpg'), n, 'bytes', flush=True)
for k in ('S', 'Gw', 'Gc', 'D'):
    a = ch[k][ch['A'] > 0.5]
    print(k, 'p50 %.4f p99 %.4f max %.3f' % (np.percentile(a, 50), np.percentile(a, 99), a.max()))
