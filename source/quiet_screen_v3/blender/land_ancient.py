"""Ancient cities at night, for the Quiet Screen's other landscapes. Her words (4 December 2026): "Outside of the city of
Velaris, I want other beautiful landscapes and skylines but I want to stick to the ancient cities landscape themes instead
of the generic European cities and other modern landscapes options. Please also provide me with different options to
choose from as well."

Each scene is an original 3D model, imagined from the broad historical picture of the place (not a survey, and not from
any painting or film); measures and places are simplified and moved for the view. Each is seen from the water at night,
as the Quiet Screen's lantern sees it, lit by the moon and by fire: torches, braziers, fires on the temples, lamps in a
few windows.

  alexandria    Alexandria's Great Harbour: the lighthouse on its island with its fire, the royal quarter, ships
  thebes        Thebes on the Nile: temples with pylons and colossi among palms, a terraced temple under the cliffs
  babylon       Babylon on the Euphrates: the great ziggurat, the river walls, palace gardens on terraces, the blue gate
  tenochtitlan  Tenochtitlan on its lake: the twin temple on its pyramid, causeways of torches, the volcanoes far off
  angkor        Angkor across the moat: five towers like closed lotus buds over the forest, a gate on the wall
  minoan        A Minoan palace on its hill above the sea (after Phaistos and Knossos), Mount Ida behind, snow on it

usage: python land_ancient.py SCENE OUT_DIR [check|draft|test|final]
(check builds the scene and stops before rendering)
"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L
import land_kit as K

SCENE = sys.argv[1] if len(sys.argv) > 1 else 'alexandria'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'out_' + SCENE
MODE = sys.argv[3] if len(sys.argv) > 3 else 'final'
SPP = dict(check=None, draft=dict(moon=16, glow=24, emit=8, depth=2), test=dict(moon=40, glow=64, emit=16, depth=4),
           final=dict(moon=96, glow=128, emit=32, depth=8))[MODE]
SEED = sum(map(ord, SCENE))
rnd = random.Random(SEED * 7919)
nz = L.Noise(SEED)
nz2 = L.Noise(SEED + 101)
sc = L.reset()
L.setup_camera(sc)
LA = L.Lamps()
EARTH_R = 6371000.0


def g(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def polar(th, r):
    return r * math.sin(th), r * math.cos(th)


def curve(r):
    """how far the earth's curve lowers what is r metres off"""
    return r * r / (2.0 * EARTH_R)


def frame(cx, cy, yaw):
    """places in a building's own frame: at(dx, dy), dx along its face, dy back from its face"""
    c, s = math.cos(yaw), math.sin(yaw)

    def at(dx, dy):
        X, Y = L.rot(dx, dy, c, s)
        return cx + X, cy + Y
    return at


def seg_dist(X, Y, a, b):
    """distance from each point to the segment from a to b"""
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / (vx * vx + vy * vy), 0.0, 1.0)
    return np.hypot(X - (a[0] + t * vx), Y - (a[1] + t * vy))


def far_range(X, Y, r0, r1, height, scale, peaks=(), seed_off=0.0):
    """mountains far off: ridged noise from r0, and peaks [(bearing, distance, height, width_rad, width_m)]; the earth's
    curve lowers what is far"""
    th, r = L.bearing_dist(X, Y)
    rg = nz.ridged(X / scale + 3.1 + seed_off, Y / scale + 1.7, 7)
    h = height * rg * L.smooth(r0, r0 + (r1 - r0) * 0.3, r)
    for (pt, pr, ph, pw, pd) in peaks:
        h = np.maximum(h, ph * g(th, pt, pw) ** 0.8 * np.exp(-((r - pr) / pd) ** 2) * (0.90 + 0.10 * rg))
    return h - curve(r) - 20.0


# ---------- materials shared by the scenes ----------
M_TREE = K.plain_mat('tree', (0.020, 0.030, 0.022, 1.0), rough=0.9, bump=0.5, bscale=0.9)
M_PALM = K.plain_mat('palm', (0.030, 0.034, 0.020, 1.0), rough=0.9, bump=0.0)
M_OLIVE = K.plain_mat('olive', (0.045, 0.050, 0.040, 1.0), rough=0.9, bump=0.5, bscale=1.2)
M_WOOD = K.plain_mat('wood', (0.10, 0.07, 0.05, 1.0))


def mix(N, fac, a, b):
    """a colour from a to b by fac (a socket); a and b each a colour (r, g, b, 1) or a socket"""
    m = N.nt.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    N.link(fac, m.inputs[0])
    ins = [s for s in m.inputs if s.type == 'RGBA']
    for s, v in zip(ins, (a, b)):
        if isinstance(v, tuple):
            s.default_value = v
        else:
            N.link(v, s)
    return [s for s in m.outputs if s.type == 'RGBA'][0]


def ground_mat(name, base, rock=None, snow_from=None, snowy=(0.62, 0.65, 0.72, 1.0), bump=0.3, bscale=0.08, blend=None):
    """bare ground: base colour; blend=(attribute, colour) to change it where the land's attribute says (sand beyond the
    fields); rock on the steep faces; snow above snow_from (m) where it can lie"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.94
    geo = N.n('ShaderNodeNewGeometry')
    nsep = N.n('ShaderNodeSeparateXYZ', geo.outputs['Normal'])
    sep = N.n('ShaderNodeSeparateXYZ', geo.outputs['Position'])
    col = base
    if blend is not None:
        at = N.n('ShaderNodeAttribute', attribute_name=blend[0])
        col = mix(N, at.outputs['Factor'], col, blend[1])
    if rock is not None:
        st = N.n('ShaderNodeMapRange', nsep.outputs['Z'], 0.60, 0.84, 1.0, 0.0)
        col = mix(N, st.outputs['Result'], col, rock)
    if snow_from is not None:
        tex = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.002, 6.0, 0.6)
        hgt = N.math('ADD', sep.outputs['Z'], N.math('MULTIPLY', N.math('SUBTRACT', tex.outputs['Factor'], 0.5), 500.0))
        hi = N.n('ShaderNodeMapRange', hgt, snow_from, snow_from + 200.0, 0.0, 1.0)
        flat = N.n('ShaderNodeMapRange', nsep.outputs['Z'], 0.40, 0.72, 0.0, 1.0)
        col = mix(N, N.math('MULTIPLY', hi.outputs['Result'], flat.outputs['Result']), col, snowy)
    if isinstance(col, tuple):
        b.inputs['Base Color'].default_value = col
    else:
        N.link(col, b.inputs['Base Color'])
    if bump > 0:
        bt = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, bscale, 8.0, 0.62)
        bn = N.n('ShaderNodeBump')
        bn.inputs['Strength'].default_value = bump
        N.link(bt.outputs['Factor'], bn.inputs['Height'])
        N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def terrain(land_h, mat, far=None, far_mat=None, r0=380.0, r1=7000.0, nth=1500, nr=480, far_r=(5000.0, 90000.0), attrs=None):
    L.polar_terrain('land', -0.90, 0.90, nth, r0, r1, nr, land_h, mat, rpow=1.7, attrs=attrs)
    if far is not None:
        L.polar_terrain('far', -0.92, 0.92, 900, far_r[0], far_r[1], 220, far, far_mat or mat, rpow=1.6)


class Reserve:
    """places kept free of houses (monuments, squares, roads): circles of (x, y, radius)"""
    def __init__(self):
        self.c = []

    def add(self, x, y, rad):
        self.c.append((x, y, rad))

    def free(self, X, Y):
        ok = np.ones(np.shape(X), dtype=bool)
        for (x, y, rad) in self.c:
            ok &= (X - x) ** 2 + (Y - y) ** 2 > rad * rad
        return ok


def town(B, land_h, dens_fn, box, step, floors=(1, 3), size=(6.0, 11.0), reserve=None, kiosk=0.25, slope_max=0.8,
         seed=1, yaw_jit=0.25, storey=3.2, parapet=0.8):
    """flat-roofed houses wherever dens_fn(X, Y, Z) says (0..1), on a jittered grid, each turned to face the water; returns
    how many"""
    x0, x1, y0, y1 = box
    GX, GY = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
    rs = np.random.RandomState(seed)
    GX = GX + (rs.rand(*GX.shape) - 0.5) * step * 0.8
    GY = GY + (rs.rand(*GY.shape) - 0.5) * step * 0.8
    Z = land_h(GX, GY)
    e = 1.5
    sl = np.hypot((land_h(GX + e, GY) - land_h(GX - e, GY)) / (2 * e), (land_h(GX, GY + e) - land_h(GX, GY - e)) / (2 * e))
    D = dens_fn(GX, GY, Z)
    ok = (sl < slope_max) & (Z > 1.0) & (rs.rand(*GX.shape) < np.clip(D, 0.0, 0.97))
    if reserve is not None:
        ok &= reserve.free(GX, GY)
    n = 0
    for x, y, z in zip(GX[ok], GY[ok], Z[ok]):
        w = rnd.uniform(*size)
        d = rnd.uniform(*size)
        fl = rnd.randint(floors[0], floors[1])
        th = math.atan2(x, y)
        K.flat_house(B, rnd, x, y, z, w, d, fl * storey + 0.4, -th + rnd.uniform(-yaw_jit, yaw_jit), rnd.random(), parapet=parapet, kiosk=kiosk)
        n += 1
    return n


def torches_along(pts, z_of, every, kind='torch', lift=3.0, jitter=0.25, colour=K.FIRE):
    """fires every `every` metres along a line of (x, y) points (a few left out), lift metres over z_of(x, y)"""
    acc = every * rnd.random()
    n = 0
    for k in range(1, len(pts)):
        (xa, ya), (xb, yb) = pts[k - 1], pts[k]
        seg = math.hypot(xb - xa, yb - ya)
        t = 0.0
        while seg > 0 and acc + (seg - t) >= every:
            t += every - acc
            acc = 0.0
            if rnd.random() < 1.0 - jitter * 0.5:
                x = xa + (xb - xa) * t / seg
                y = ya + (yb - ya) * t / seg
                K.fire(LA, x, y, z_of(x, y) + lift, kind, colour)
                n += 1
        acc += seg - t
    return n


def shore_line(shore_r, th0, th1, n=600, off=0.0):
    return [polar(t, float(shore_r(np.array(t))) + off) for t in np.linspace(th0, th1, n)]


def gzf(land_h):
    return lambda x, y: float(land_h(np.array(x), np.array(y)))


def palms_grove(P, land_h, dens_fn, box, n, hrange=(12.0, 20.0), seed=3, reserve=None, fronds=12):
    x0, x1, y0, y1 = box
    rs = np.random.RandomState(seed)
    X = rs.uniform(x0, x1, n)
    Y = rs.uniform(y0, y1, n)
    Z = land_h(X, Y)
    keep = (rs.rand(n) < np.clip(dens_fn(X, Y, Z), 0.0, 1.0)) & (Z > 1.0) & (np.abs(np.arctan2(X, Y)) < 0.86)
    if reserve is not None:
        keep &= reserve.free(X, Y)
    for x, y, z in zip(X[keep], Y[keep], Z[keep]):
        P.palm(rnd, x, y, z - 0.3, rnd.uniform(*hrange), fronds=fronds)
    return int(keep.sum())


# =====================================================================================================================
def alexandria():
    """The Great Harbour at night. Left of centre: the island and its lighthouse, three stages of pale stone and a fire in
    an open lantern at the top; a mole runs from the island to the mainland on the left. Ahead: the white city of flat
    roofs round the harbour, and on a rise in the middle a great temple with colonnades round its court. Right: the royal
    quarter on its cape, palaces with colonnades on the water, temples, gardens. Ships at anchor with lanterns."""
    TH_I, R_I, RAD_I = -0.31, 900.0, 150.0          # the island of the lighthouse
    ix, iy = polar(TH_I, R_I)
    PH = polar(-0.20, 860.0)                         # the lighthouse, at the island's east end
    M0, M1 = polar(-0.45, 905.0), polar(-0.72, 1185.0)    # the mole
    SER = polar(0.02, 2650.0)                        # the great temple, on its rise
    PAN = polar(0.24, 2300.0)                        # a hill of gardens

    def shore_r(th):
        return 1250.0 + 150.0 * np.sin(th * 2.2 + 0.3) + 45.0 * np.sin(th * 6.3 + 1.1) - 380.0 * g(th, 0.47, 0.10)

    def land_h(X, Y):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        h = 3.2 + 4.0 * L.smooth(40.0, 900.0, u) + 3.0 * (nz.fbm(X / 300.0, Y / 300.0, 3) - 0.5)
        h = h + 26.0 * np.exp(-((X - SER[0]) ** 2 + (Y - SER[1]) ** 2) / (2 * 170.0 ** 2))
        h = h + 34.0 * np.exp(-((X - PAN[0]) ** 2 + (Y - PAN[1]) ** 2) / (2 * 90.0 ** 2))
        main = np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 6.0, u))
        di = np.hypot(X - ix, Y - iy) - RAD_I * (1.0 + 0.18 * (nz2.fbm(X / 90.0, Y / 90.0, 3) - 0.5))
        isle = -4.0 + (10.5 + 4.0 * nz2.fbm(X / 40.0, Y / 40.0, 3)) * L.smooth(0.0, 18.0, -di)
        mole = -4.0 + 7.2 * L.smooth(16.0, 10.0, seg_dist(X, Y, M0, M1))
        return np.maximum(np.maximum(main, isle), mole)

    def far(X, Y):
        return far_range(X, Y, 9000.0, 40000.0, 60.0, 4000.0)

    terrain(land_h, ground_mat('land', (0.10, 0.095, 0.085, 1.0), bump=0.25, bscale=0.1), far, ground_mat('dunes', (0.12, 0.11, 0.10, 1.0)))
    gz = gzf(land_h)
    M_HOUSE = K.ancient_facade('houses', [(0.66, 0.64, 0.58), (0.60, 0.57, 0.50), (0.70, 0.68, 0.63), (0.56, 0.50, 0.42)],
                               [(0.50, 0.48, 0.44), (0.44, 0.42, 0.38)], share_hi=0.14)
    M_MARBLE = K.plain_mat('marble', (0.70, 0.68, 0.63, 1.0), rough=0.6, bump=0.08, bscale=2.0)
    M_GRAND = K.ancient_facade('grand', [(0.68, 0.65, 0.58)], [(0.30, 0.20, 0.16)], E0=1.4, share_lo=0.15, share_hi=0.45, cw=4.0, ch=5.0,
                               wx=(0.36, 0.64), wy=(0.30, 0.80))
    H, M, Gb, S = L.Builder(), L.Builder(), L.Builder(), L.Builder()
    res = Reserve()
    # the lighthouse, its fire, and torches round its foot
    z = gz(*PH)
    zf = K.pharos(M, PH[0], PH[1], z - 1.0)
    K.fire(LA, PH[0], PH[1], zf, 'beacon')
    for a in range(8):
        x, y = PH[0] + 25.0 * math.cos(a * math.pi / 4 + 0.39), PH[1] + 25.0 * math.sin(a * math.pi / 4 + 0.39)
        K.fire(LA, x, y, max(gz(x, y), 0.8) + 2.6, 'torch')
    res.add(PH[0], PH[1], 45.0)
    # a temple at the island's west end, and the island's houses
    tth = TH_I - 0.07
    tx, ty = polar(tth, R_I + 30.0)
    K.greek_temple(M, tx, ty, gz(tx, ty), 16.0, 30.0, -tth + 0.5, nf=6, ns=11)
    K.fire(LA, *polar(tth, R_I + 6.0), gz(tx, ty) + 2.6, 'brazier')
    res.add(tx, ty, 26.0)
    n_i = town(H, land_h, lambda X, Y, Z: 0.5 * (np.hypot(X - ix, Y - iy) < RAD_I * 0.8), (ix - 170, ix + 170, iy - 170, iy + 170), 10.0,
               floors=(1, 2), reserve=res, seed=11)
    # torches along the mole
    torches_along([M0, M1], lambda x, y: 3.2, 34.0, lift=2.8)
    # the royal quarter on its cape: palaces with colonnades towards the water, braziers before them
    for k in range(6):
        th = 0.30 + 0.055 * k + rnd.uniform(-0.008, 0.008)
        r = float(shore_r(np.array(th))) + rnd.uniform(70.0, 240.0)
        x, y = polar(th, r)
        w, d = rnd.uniform(40.0, 66.0), rnd.uniform(30.0, 46.0)
        z = gz(x, y)
        yaw = -th + rnd.uniform(-0.1, 0.1)
        L.house(Gb, x, y, z, w, d, rnd.uniform(11.0, 16.0), yaw, rnd.random(), roof='flat')
        K.colonnade(M, x, y, z, w * 0.9, int(w / 4.0), 0.55, 8.5, yaw, depth=d / 2 + 3.0)
        res.add(x, y, max(w, d) * 0.7)
        at = frame(x, y, yaw)
        for sg in (-1, 1):
            K.fire(LA, *at(sg * w * 0.4, -d / 2 - 7.0), z + 2.6, 'brazier')
    for (th, rr, w, d) in ((0.44, 330.0, 22.0, 40.0), (0.33, 420.0, 26.0, 50.0), (0.56, 300.0, 20.0, 36.0)):
        r = float(shore_r(np.array(th))) + rr
        x, y = polar(th, r)
        K.greek_temple(M, x, y, gz(x, y), w, d, -th, nf=6 if w < 24 else 8, ns=11 if d < 45 else 15)
        K.fire(LA, *polar(th, r - d / 2 - 8.0), gz(x, y) + 2.8, 'brazier')
        res.add(x, y, d * 0.75)
    # stoas along the waterfront, torches on the quays
    q = shore_line(shore_r, -0.70, 0.64, 560, off=16.0)
    for k in range(0, len(q) - 11, 11):
        if rnd.random() < 0.5:
            (xa, ya), (xb, yb) = q[k], q[k + 9]
            cx, cy = (xa + xb) / 2, (ya + yb) / 2
            if not res.free(np.array(cx), np.array(cy)):
                continue
            ln = math.hypot(xb - xa, yb - ya)
            K.colonnade(M, cx, cy, gz(cx, cy), ln, max(4, int(ln / 4.5)), 0.45, 7.0, math.atan2(yb - ya, xb - xa))
            res.add(cx, cy, ln * 0.6)
    torches_along(shore_line(shore_r, -0.70, 0.64, 560, off=7.0), gz, 42.0, lift=2.8)
    # the great temple on its rise: a platform, the temple, colonnades either side of its court, braziers on the platform
    z = gz(*SER)
    at = frame(SER[0], SER[1], -0.02)
    K.stepped(M, SER[0], SER[1], z - 3.0, [(120.0, 96.0, 6.0)], -0.02)
    K.greek_temple(M, SER[0], SER[1], z + 3.0, 28.0, 52.0, -0.02, nf=8, ns=15)
    for sg in (-1, 1):
        K.colonnade(M, *at(sg * 52.0, 0.0), z + 3.0, 86.0, 17, 0.5, 7.0, -0.02 + math.pi / 2)
    for a in range(6):
        K.fire(LA, *at(-40.0 + 16.0 * a, -45.0), z + 4.2, 'brazier')
    res.add(SER[0], SER[1], 80.0)
    # the city: white, flat-roofed, close near the harbour, thinner far off
    def dens(X, Y, Z):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        return (u > 40.0) * (0.85 * np.exp(-np.maximum(u - 60.0, 0.0) / 1500.0)) * (1 - L.smooth(0.64, 0.78, th)) \
            * np.clip(0.55 + 0.9 * (nz.fbm(X / 220.0, Y / 220.0, 3) - 0.3), 0.15, 1.0)
    n_h = town(H, land_h, dens, (-3300.0, 3300.0, 700.0, 4400.0), 11.0, floors=(1, 3), reserve=res, seed=12)
    # palms in the gardens and along the shore
    P = K.Palms()
    n_p = palms_grove(P, land_h, lambda X, Y, Z: 0.08 + 0.5 * g(np.arctan2(X, Y), 0.40, 0.12) + 0.5 * g(np.hypot(X - PAN[0], Y - PAN[1]), 0.0, 160.0),
                      (-3300.0, 3300.0, 700.0, 4400.0), 30000, hrange=(10.0, 17.0), reserve=res)
    # ships at anchor in the harbour, each with a lantern
    for k in range(16):
        th = rnd.uniform(-0.40, 0.55)
        r = float(shore_r(np.array(th))) * rnd.uniform(0.35, 0.85)
        if abs(th - TH_I) < 0.16 and r > R_I - RAD_I - 60:
            continue
        x, y = polar(th, r)
        lx, ly, lz = K.ship(S, x, y, rnd.uniform(16.0, 34.0), rnd.uniform(0, math.pi))
        K.fire(LA, lx, ly, lz, 'torch', K.LAMPLIGHT)
    H.obj('houses', M_HOUSE)
    Gb.obj('palaces', M_GRAND)
    M.obj('monuments', M_MARBLE)
    S.obj('ships', M_WOOD)
    P.obj('palms', M_PALM)
    print('  island houses', n_i, 'houses', n_h, 'palms', n_p, flush=True)
    return dict(moon=(118.0, 30.0), world=(0.010, 0.013, 0.030))


# =====================================================================================================================
def thebes():
    """The west bank of Thebes on the Nile at night: palms thick along the bank and in the fields; temples with pylons,
    courts and halls of columns at the edge of the desert; two seated colossi in the fields; under the pale cliffs, in a
    bay of the cliffs, a temple of three terraces with porticoes, lit by torches, and a road of torches to it from the
    river; a peak like a pyramid over the cliffs. Boats with lanterns on the river."""
    TH_T = 0.08                                       # the terraced temple, in its bay in the cliffs

    def shore_r(th):
        return 640.0 + 40.0 * np.sin(th * 3.0 + 0.6) + 20.0 * np.sin(th * 8.0)

    def cliff_r(th):
        return 3500.0 + 380.0 * np.sin(th * 2.4 + 0.2) + 160.0 * (nz2.fbm(th * 12.0, 0.3, 3) - 0.5) + 380.0 * g(th, TH_T, 0.045)

    QX, QY = polar(-0.06, 5100.0)                     # the peak

    def cult(X, Y):
        """how far the fields reach from the river (m)"""
        return 2500.0 + 350.0 * (nz.fbm(X / 900.0, Y / 900.0, 3) - 0.5)

    def u_of(X, Y):
        th, r = L.bearing_dist(X, Y)
        return r - shore_r(th)

    def sand(X, Y):
        return L.smooth(-150.0, 150.0, u_of(X, Y) - cult(X, Y))

    def land_h(X, Y):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        plain = 4.0 + 3.0 * L.smooth(0.0, 2500.0, u) + 1.5 * (nz.fbm(X / 200.0, Y / 200.0, 3) - 0.5)
        cr = cliff_r(th)
        desert = 22.0 * L.smooth(cr - 1700.0, cr - 150.0, r) * (0.7 + 0.6 * nz.fbm(X / 500.0, Y / 500.0, 3))
        face = 260.0 * L.smooth(cr - 35.0, cr + 35.0, r) * (0.85 + 0.3 * nz2.fbm(th * 8.0, 1.0, 3))
        top = 90.0 * L.smooth(cr + 40.0, cr + 1600.0, r) * nz.ridged(X / 1400.0, Y / 1400.0, 5)
        crag = 60.0 * nz2.ridged(th * 30.0, r / 300.0, 4) * L.smooth(cr - 20.0, cr + 300.0, r)
        dq = np.abs(X - QX) + np.abs(Y - QY)
        peak = 470.0 * np.clip(1.0 - dq / 1500.0, 0.0, 1.0) ** 1.15 * (0.9 + 0.1 * nz.ridged(X / 300.0, Y / 300.0, 4))
        h = plain + desert + np.maximum(face + top + crag, peak)
        return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 8.0, u))

    def far(X, Y):
        return far_range(X, Y, 9000.0, 40000.0, 260.0, 5000.0)

    terrain(land_h, ground_mat('land', (0.035, 0.040, 0.028, 1.0), rock=(0.30, 0.26, 0.20, 1.0), bump=0.35, bscale=0.03,
                               blend=('sand', (0.36, 0.31, 0.24, 1.0))), far,
            ground_mat('farhills', (0.20, 0.18, 0.15, 1.0), bump=0.4, bscale=0.004), r1=7000.0, attrs={'sand': sand})
    gz = gzf(land_h)
    M_STONE = K.plain_mat('sandstone', (0.58, 0.50, 0.38, 1.0), rough=0.85, bump=0.15, bscale=1.5)
    M_HOUSE = K.ancient_facade('houses', [(0.42, 0.34, 0.25), (0.50, 0.42, 0.32), (0.46, 0.38, 0.28)], [(0.30, 0.25, 0.18)], share_hi=0.12)
    M, H, S = L.Builder(), L.Builder(), L.Builder()
    res = Reserve()
    # two temples at the desert's edge: a pylon, a court with colonnades and obelisks, a second pylon, a hall of columns,
    # the sanctuary
    for (th, r, sz) in ((-0.24, 2300.0, 1.0), (0.30, 2600.0, 0.82)):
        x, y = polar(th, r)
        z = gz(x, y)
        yaw = -th
        at = frame(x, y, yaw)
        K.pylon(M, *at(0, -60 * sz), z, 70 * sz, 12 * sz, 24 * sz, yaw)
        K.pylon(M, *at(0, 20 * sz), z, 56 * sz, 10 * sz, 18 * sz, yaw)
        for sg in (-1, 1):
            K.colonnade(M, *at(sg * 26 * sz, -20 * sz), z, 66 * sz, 10, 1.2 * sz, 9 * sz, yaw + math.pi / 2)
            K.obelisk(M, *at(sg * 14 * sz, -74 * sz), z, 26 * sz, yaw=yaw)
        for i in range(6):
            for j in range(4):
                K.column(M, *at(-15 * sz + i * 6 * sz, 32 * sz + j * 6 * sz), z, 1.4 * sz, 13 * sz, seg=8)
        L.house(M, *at(0, 44 * sz), z + 13 * sz, 40 * sz, 26 * sz, 1.5 * sz, yaw, 0.0, roof='flat', sink=0.0, blank=True)
        L.house(M, *at(0, 66 * sz), z, 24 * sz, 18 * sz, 9 * sz, yaw, 0.0, roof='flat', blank=True)
        res.add(x, y, 120 * sz)
        for sg in (-1, 1):
            K.fire(LA, *at(sg * 8 * sz, -70 * sz), z + 3.0, 'brazier')
            K.fire(LA, *at(sg * 22 * sz, -20 * sz), z + 3.5, 'torch')
        K.fire(LA, *at(0, 20 * sz - 8.0), z + 2.0, 'brazier')
    # the two colossi, seated, facing the river, and a brazier between them
    for sg in (-1, 1):
        x, y = polar(-0.04 + sg * 0.012, 1500.0)
        z = gz(x, y)
        L.house(M, x, y, z, 7.0, 10.0, 2.5, 0.04, 0.0, roof='flat', blank=True)
        L.house(M, x, y + 1.5, z + 2.5, 6.0, 7.0, 7.5, 0.04, 0.0, roof='flat', blank=True)
        L.house(M, x, y + 2.5, z + 10.0, 5.0, 4.0, 6.5, 0.04, 0.0, roof='flat', blank=True)
        K.lathe(M, x, y + 2.5, [(1.6, z + 16.5), (1.7, z + 18.0), (1.3, z + 19.4), (0.0, z + 19.8)], seg=8)
        res.add(x, y, 14.0)
    bx, by = polar(-0.04, 1480.0)
    K.fire(LA, bx, by, gz(bx, by) + 2.5, 'brazier')
    # the terraced temple in its bay under the cliffs: three terraces, porticoes along each, ramps up the middle, torches
    cr = float(cliff_r(np.array(TH_T)))
    tx, ty = polar(TH_T, cr - 190.0)
    z = gz(tx, ty)
    yaw = -TH_T
    at = frame(tx, ty, yaw)
    zz = z
    for (w, d, h, dy) in ((150.0, 80.0, 10.0, 0.0), (130.0, 70.0, 10.0, 60.0), (100.0, 50.0, 9.0, 110.0)):
        L.house(M, *at(0, dy), zz - 3.0, w, d, h + 3.0, yaw, 0.0, roof='flat', sink=0.0, blank=True)
        for sg in (-1, 1):
            K.colonnade(M, *at(sg * (w / 4 + 6), dy - d / 2 - 2.0), zz, w / 2 - 14, 11, 0.9, h - 1.0, yaw)
        K.wedge(M, *at(0, dy - d / 2 - 22.0), zz, 14.0, 44.0, h, yaw)
        for i in range(10):
            K.fire(LA, *at(-w / 2 + 6 + i * (w - 12) / 9, dy - d / 2 + 1.5), zz + h + 1.6, 'torch')
        for i in range(5):
            K.fire(LA, *at(-w / 2 + 12 + i * (w - 24) / 4, dy - d / 2 - 1.2), zz + 3.0, 'torch', K.LAMPLIGHT)
        zz += h
    res.add(tx, ty, 160.0)
    # the road of torches from the river to it
    pts = [polar(TH_T - 0.02, float(shore_r(np.array(TH_T - 0.02))) + 20.0), polar(TH_T - 0.01, 2200.0), polar(TH_T, cr - 300.0)]
    torches_along(pts, gz, 46.0, lift=2.6)
    # villages of mud brick among the palms by the river, and one at the desert's edge
    def dens(X, Y, Z):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        v1 = 0.55 * np.exp(-np.maximum(u - 120.0, 0.0) / 400.0) * L.smooth(0.30, 0.70, nz.fbm(X / 350.0, Y / 350.0, 3))
        v2 = 0.6 * g(th, -0.42, 0.05) * g(r, 2900.0, 260.0)
        return (u > 60.0) * np.maximum(v1, v2) * L.smooth(-0.75, -0.6, th) * (1 - L.smooth(0.6, 0.75, th))
    n_h = town(H, land_h, dens, (-3200.0, 3200.0, 500.0, 4200.0), 10.0, floors=(1, 2), reserve=res, seed=21)
    P = K.Palms()

    def palm_dens(X, Y, Z):
        u = u_of(X, Y)
        return (0.75 * np.exp(-np.maximum(u - 30.0, 0.0) / 500.0) + 0.10) * (u > 12.0) * (u < cult(X, Y) - 60.0)
    n_p = palms_grove(P, land_h, palm_dens, (-3200.0, 3200.0, 500.0, 3600.0), 60000, hrange=(12.0, 20.0), reserve=res)
    # boats on the river, with lanterns, and a few torches on the bank
    for k in range(10):
        th = rnd.uniform(-0.45, 0.50)
        r = float(shore_r(np.array(th))) * rnd.uniform(0.45, 0.92)
        x, y = polar(th, r)
        lx, ly, lz = K.ship(S, x, y, rnd.uniform(10.0, 18.0), rnd.uniform(-0.3, 0.3) + math.pi / 2)
        K.fire(LA, lx, ly, lz, 'torch', K.LAMPLIGHT)
    torches_along(shore_line(shore_r, -0.5, 0.55, 300, off=8.0), gz, 160.0, lift=2.4, jitter=0.6)
    M.obj('monuments', M_STONE)
    H.obj('houses', M_HOUSE)
    S.obj('boats', M_WOOD)
    P.obj('palms', M_PALM)
    print('  houses', n_h, 'palms', n_p, flush=True)
    return dict(moon=(-112.0, 32.0), world=(0.010, 0.013, 0.028))


# =====================================================================================================================
def babylon():
    """Babylon across the Euphrates: walls with towers along the river; the great ziggurat of stages with its blue temple
    and a fire on top, inside its walled court; the temple court in front of it; on the left the palace, and the gardens
    rising in terraces with trees on each; further left the gate of blue glazed brick; flat roofs of brick all round;
    palms by the river."""
    ZG = polar(0.06, 1250.0)          # the ziggurat
    ES = polar(0.26, 900.0)           # the temple court
    PAL = polar(-0.15, 950.0)         # the palace
    GAR = polar(-0.32, 800.0)         # the gardens
    GATE = polar(-0.45, 1150.0)       # the blue gate

    def shore_r(th):
        return 520.0 + 30.0 * np.sin(th * 2.0 + 0.4) + 12.0 * np.sin(th * 7.0)

    def land_h(X, Y):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        h = 6.0 + 2.0 * L.smooth(0.0, 1500.0, u) + 1.2 * (nz.fbm(X / 250.0, Y / 250.0, 3) - 0.5)
        return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 4.0, u))

    def far(X, Y):
        return far_range(X, Y, 15000.0, 60000.0, 30.0, 6000.0)

    terrain(land_h, ground_mat('land', (0.10, 0.085, 0.065, 1.0), bump=0.2, bscale=0.1), far, None, r0=300.0)
    gz = gzf(land_h)
    M_BRICK = K.plain_mat('brick', (0.50, 0.40, 0.29, 1.0), rough=0.9, bump=0.2, bscale=1.2)
    M_BLUE = K.plain_mat('glaze', (0.06, 0.15, 0.40, 1.0), rough=0.35, bump=0.05, bscale=3.0)
    M_HOUSE = K.ancient_facade('houses', [(0.46, 0.37, 0.27), (0.52, 0.43, 0.31), (0.42, 0.34, 0.25)], [(0.34, 0.27, 0.20)], share_hi=0.13)
    M, Bl, H = L.Builder(), L.Builder(), L.Builder()
    T = L.Trees()
    res = Reserve()
    # the ziggurat: stages on stages, a temple of blue glaze on top, three great stairs, fires
    zx, zy = ZG
    z = gz(zx, zy)
    yz = -0.06
    at = frame(zx, zy, yz)
    top = K.stepped(M, zx, zy, z, [(91.0, 91.0, 33.0), (78.0, 78.0, 18.0), (60.0, 60.0, 7.0), (51.0, 51.0, 7.0), (42.0, 42.0, 7.0),
                                   (33.0, 33.0, 7.0)], yz, batter=0.96)
    L.house(Bl, zx, zy, top, 24.0, 21.0, 14.0, yz, 0.0, roof='flat', blank=True)
    for sg in (-1, 1):
        K.wedge(M, *at(sg * 30.0, -70.0), z, 9.0, 52.0, 33.0, yz)
    K.wedge(M, *at(0.0, -90.0), z, 9.0, 90.0, 51.0, yz)
    K.fire(LA, *at(0.0, -14.0), top + 1.5, 'bonfire')
    for sg in (-1, 1):
        K.fire(LA, *at(sg * 10.0, -13.0), top + 2.0, 'brazier')
        K.fire(LA, *at(sg * 40.0, -41.0), z + 34.2, 'brazier')

    def court(cx, cy, w, d, h, yaw, every):
        a2 = frame(cx, cy, yaw)
        K.wall_line(M, [a2(-w / 2, -d / 2), a2(w / 2, -d / 2), a2(w / 2, d / 2), a2(-w / 2, d / 2), a2(-w / 2, -d / 2)], gz, h, 5.0,
                    tower_every=every, tower=(8.0, 8.0, 1.3))
    # its walled court, with towers
    court(zx, zy, 400.0, 400.0, 10.0, yz, 28.0)
    res.add(zx, zy, 205.0)
    # the temple court before it: walls, a great hall, braziers at its gate
    ex, ey = ES
    court(ex, ey, 130.0, 160.0, 14.0, -0.26, 26.0)
    ae = frame(ex, ey, -0.26)
    L.house(M, *ae(0.0, 30.0), gz(ex, ey), 70.0, 50.0, 18.0, -0.26, 0.0, roof='flat', blank=True)
    for a in range(4):
        K.fire(LA, *ae(-45.0 + a * 30.0, -84.0), gz(ex, ey) + 2.6, 'brazier')
    res.add(ex, ey, 110.0)
    # walls along the river, towers, torches on the walls
    K.wall_line(M, shore_line(shore_r, -0.70, 0.70, 70, off=10.0), gz, 12.0, 6.0, tower_every=34.0, tower=(9.0, 9.0, 1.35))
    torches_along(shore_line(shore_r, -0.70, 0.70, 200, off=5.0), lambda x, y: gz(x, y) + 12.0, 34.0, lift=1.4)
    # the palace: blocks round courts, behind a battlemented wall, braziers at its gate
    px, py = PAL
    z = gz(px, py)
    ap = frame(px, py, 0.15)
    for (dx, dy, w, d, h) in ((0.0, 0.0, 150.0, 90.0, 16.0), (0.0, 10.0, 52.0, 40.0, 25.0), (-55.0, 30.0, 40.0, 50.0, 20.0), (58.0, 24.0, 36.0, 46.0, 19.0)):
        L.house(H, *ap(dx, dy), z, w, d, h, 0.15, rnd.random(), roof='flat')
    K.wall_line(M, [ap(-82.0, -55.0), ap(82.0, -55.0)], gz, 11.0, 4.0, tower_every=20.0, tower=(7.0, 7.0, 1.3))
    for sg in (-1, 1):
        K.fire(LA, *ap(sg * 7.0, -60.0), z + 3.0, 'brazier')
    res.add(px, py, 110.0)
    # the gardens: terraces rising one on another, trees along each, torches on each front
    gx, gy = GAR
    z = gz(gx, gy)
    ag = frame(gx, gy, 0.32)
    zz = z
    for k, (w, d, h) in enumerate(((120.0, 110.0, 8.0), (96.0, 88.0, 7.0), (72.0, 66.0, 7.0), (48.0, 44.0, 7.0))):
        oy = k * 6.0
        L.house(M, *ag(0.0, oy), zz, w, d, h, 0.32, 0.0, roof='flat', sink=2.0 if k == 0 else 0.0, blank=True)
        z_base = zz
        zz += h
        n = int(w / 4.5)
        for j in range(n):
            for side in (-1, 1):
                if rnd.random() < 0.8:
                    T.broad(*ag(-w / 2 + 2.0 + j * (w - 4.0) / max(n - 1, 1), oy + side * (d / 2 - 3.0)), zz, rnd.uniform(6.0, 10.0),
                            rnd.uniform(2.2, 3.4), seg=7)
        for j in range(5):
            K.fire(LA, *ag(-w / 2 + 6.0 + j * (w - 12.0) / 4, oy - d / 2 - 1.5), z_base + 1.6, 'torch')
    res.add(gx, gy, 90.0)
    # the blue gate: two towers with battlements and the gateway between them, walls either side, braziers
    bx, by = GATE
    z = gz(bx, by)
    ab = frame(bx, by, 0.45)
    for sg in (-1, 1):
        L.house(Bl, *ab(sg * 16.0, 0.0), z, 16.0, 22.0, 24.0, 0.45, 0.0, roof='flat', blank=True)
        for i in range(5):
            L.house(Bl, *ab(sg * 16.0 - 6.0 + i * 3.0, -10.6), z + 24.0, 1.6, 0.8, 1.6, 0.45, 0.0, roof='flat', sink=0.0, blank=True)
        K.fire(LA, *ab(sg * 9.0, -13.0), z + 3.0, 'brazier')
        K.wall_line(M, [ab(sg * 24.0, 0.0), ab(sg * 200.0, 0.0)][::sg], gz, 14.0, 6.0, tower_every=30.0, tower=(9.0, 9.0, 1.3))
    L.house(Bl, bx, by, z, 14.0, 22.0, 15.0, 0.45, 0.0, roof='flat', blank=True)
    res.add(bx, by, 40.0)
    # houses: brick, flat roofs, close together
    def dens(X, Y, Z):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        return (u > 30.0) * 0.82 * np.exp(-np.maximum(u - 200.0, 0.0) / 2600.0) * L.smooth(-0.80, -0.62, th) * (1 - L.smooth(0.62, 0.80, th)) \
            * np.clip(0.6 + 0.9 * (nz.fbm(X / 200.0, Y / 200.0, 3) - 0.3), 0.2, 1.0)
    n_h = town(H, land_h, dens, (-2700.0, 2700.0, 450.0, 3800.0), 10.0, floors=(1, 3), reserve=res, seed=31)
    P = K.Palms()

    def palm_dens(X, Y, Z):
        th, r = L.bearing_dist(X, Y)
        return 0.05 + 0.25 * np.exp(-np.maximum(r - shore_r(th) - 15.0, 0.0) / 60.0)
    n_p = palms_grove(P, land_h, palm_dens, (-2700.0, 2700.0, 450.0, 3800.0), 40000, hrange=(12.0, 19.0), reserve=res)
    M.obj('monuments', M_BRICK)
    Bl.obj('glazed', M_BLUE)
    H.obj('houses', M_HOUSE)
    T.obj('gardens', M_TREE)
    P.obj('palms', M_PALM)
    print('  houses', n_h, 'palms', n_p, flush=True)
    return dict(moon=(122.0, 34.0), world=(0.010, 0.012, 0.028))


# =====================================================================================================================
def tenochtitlan():
    """Tenochtitlan on its lake at night: the island city of white walls and flat roofs; in its walled sacred precinct the
    great pyramid with its twin shrines and fires before them, smaller temples round it, a round temple; causeways of
    torches across the lake; tall slim trees at the water's edge; canoes with torches; and far off beyond the lake the two
    snowy volcanoes, the long one on the left and the cone on the right, under the moon."""
    CX, CY = 0.0, 2300.0
    CAUSE = (polar(-0.86, 2700.0), polar(0.86, 2300.0))
    PY = polar(0.01, 2050.0)          # the great pyramid

    def island(X, Y):
        th = np.arctan2(X - CX, Y - CY)
        rad = 1250.0 + 140.0 * np.sin(th * 3.0 + 1.0) + 80.0 * np.sin(th * 7.0 + 0.4) + 60.0 * (nz2.fbm(X / 300.0, Y / 300.0, 3) - 0.5)
        return rad - np.hypot(X - CX, Y - CY)

    def land_h(X, Y):
        di = island(X, Y)
        h = 2.6 + 0.8 * (nz.fbm(X / 200.0, Y / 200.0, 3) - 0.5)
        for (ang, off) in ((0.10, -470.0), (0.10, 260.0), (1.55, -150.0), (1.62, 520.0)):      # canals
            d = np.abs((X - CX) * math.cos(ang) - (Y - CY) * math.sin(ang) - off)
            h = np.where(d < 7.0, -3.0, h)
        out = np.where(di < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 5.0, di))
        for e in CAUSE:
            out = np.maximum(out, -4.0 + 5.6 * L.smooth(9.0, 5.0, seg_dist(X, Y, (CX, CY), e)))
        return out

    def far(X, Y):
        th, r = L.bearing_dist(X, Y)
        ring = 520.0 * nz.ridged(X / 5000.0 + 1.0, Y / 5000.0, 6) * L.smooth(18000.0, 30000.0, r)
        # the long volcano: a ridge of several summits, across the view
        along = L.smooth(-0.215, -0.175, th) * (1.0 - L.smooth(-0.075, -0.035, th))
        bumps = 0.86 + 0.08 * g(th, -0.165, 0.012) + 0.14 * g(th, -0.125, 0.016) + 0.06 * g(th, -0.085, 0.012)
        izta = 2950.0 * along * bumps * np.exp(-((r - 44000.0) / 4200.0) ** 2) * (0.92 + 0.08 * nz2.ridged(th * 90.0, r / 2000.0, 4))
        # the cone, with a flat crater on top
        dp = np.hypot((th - 0.11) * r, r - 50000.0)
        popo = np.minimum(3250.0 * np.clip(1.0 - dp / 12500.0, 0.0, 1.0) ** 1.3, 3130.0) * (0.95 + 0.05 * nz2.ridged(th * 120.0, r / 1500.0, 4))
        return np.maximum(ring, np.maximum(izta, popo)) - curve(r) - 20.0

    terrain(land_h, ground_mat('land', (0.08, 0.075, 0.065, 1.0), bump=0.2, bscale=0.1), far,
            ground_mat('volcano', (0.05, 0.05, 0.055, 1.0), rock=(0.08, 0.08, 0.085, 1.0), snow_from=2150.0, bump=0.45, bscale=0.0012),
            r1=6000.0, far_r=(12000.0, 95000.0))
    gz = gzf(land_h)
    M_PLASTER = K.plain_mat('plaster', (0.70, 0.68, 0.62, 1.0), rough=0.85, bump=0.1, bscale=1.5)
    M_RED = K.plain_mat('red', (0.42, 0.09, 0.06, 1.0), rough=0.8, bump=0.0)
    M_BLUEW = K.plain_mat('bluewhite', (0.30, 0.42, 0.55, 1.0), rough=0.8, bump=0.0)
    M_HOUSE = K.ancient_facade('houses', [(0.68, 0.66, 0.60), (0.62, 0.58, 0.50), (0.72, 0.70, 0.66)], [(0.52, 0.48, 0.42)], share_hi=0.12)
    M, R, Bw, H, S = L.Builder(), L.Builder(), L.Builder(), L.Builder(), L.Builder()
    T = L.Trees()
    res = Reserve()
    # the great pyramid: four stages, a double stair on its face, two shrines on top, fires before them
    px, py = PY
    z = gz(px, py)
    ap = frame(px, py, -0.01)
    top = K.stepped(M, px, py, z, [(84.0, 76.0, 12.0), (72.0, 64.0, 11.0), (60.0, 52.0, 11.0), (48.0, 40.0, 10.0)], -0.01, batter=0.94)
    for sg in (-1, 1):
        K.wedge(M, *ap(sg * 9.0, -50.0), z, 15.0, 36.0, top - z, -0.01)
    L.house(R, *ap(-11.0, 4.0), top, 15.0, 15.0, 9.0, -0.01, 0.0, roof='hip', roof_h=5.0, blank=True)
    L.house(Bw, *ap(11.0, 4.0), top, 15.0, 15.0, 9.0, -0.01, 0.0, roof='hip', roof_h=5.0, blank=True)
    for sg in (-1, 1):
        K.fire(LA, *ap(sg * 11.0, -8.0), top + 1.2, 'bonfire')
        K.fire(LA, *ap(sg * 38.0, -44.0), z + 2.0, 'brazier')
    res.add(px, py, 70.0)
    # smaller temples round it, each with a fire
    for (dth, dr, w, h) in ((-0.06, -60.0, 32.0, 20.0), (0.07, -40.0, 28.0, 18.0), (-0.10, 160.0, 36.0, 22.0), (0.11, 140.0, 30.0, 16.0)):
        x, y = polar(0.01 + dth, 2050.0 + dr)
        zz = gz(x, y)
        t2 = K.stepped(M, x, y, zz, [(w, w * 0.9, h * 0.4), (w * 0.8, w * 0.72, h * 0.35), (w * 0.6, w * 0.54, h * 0.25)], -dth)
        L.house(M, x, y, t2, w * 0.35, w * 0.35, 5.0, -dth, 0.0, roof='hip', roof_h=3.0, blank=True)
        K.fire(LA, *frame(x, y, -dth)(0.0, -w * 0.3), t2 + 1.0, 'brazier')
        res.add(x, y, w * 0.8)
    # the round temple, to one side before the pyramid
    rx, ry = polar(-0.045, 1930.0)
    zr = gz(rx, ry)
    K.lathe(M, rx, ry, [(14.0, zr), (13.0, zr + 9.0), (9.0, zr + 9.0), (8.6, zr + 16.0), (9.6, zr + 16.0), (0.0, zr + 25.0)], seg=16)
    K.fire(LA, rx, ry - 15.0, zr + 2.0, 'brazier')
    res.add(rx, ry, 24.0)
    # the precinct's wall, torches along it
    sq = [polar(-0.09, 1860.0), polar(0.11, 1860.0), polar(0.11, 2320.0), polar(-0.09, 2320.0), polar(-0.09, 1860.0)]
    K.wall_line(M, sq, gz, 4.0, 3.0, tower_every=1e9, crenel=False)
    res.add(*polar(0.01, 2090.0), 230.0)
    torches_along(sq, gz, 30.0, lift=4.6)
    # palaces beside the precinct: wide, flat, round courts, torches before them
    for (th, r) in ((-0.17, 2000.0), (0.18, 2100.0)):
        x, y = polar(th, r)
        L.house(H, x, y, gz(x, y), 120.0, 90.0, 9.0, -th, rnd.random(), roof='flat')
        for j in range(4):
            K.fire(LA, *polar(th + (j - 1.5) * 0.012, r - 50.0), gz(x, y) + 2.5, 'torch')
        res.add(x, y, 80.0)
    # the houses of the island
    def dens(X, Y, Z):
        return (island(X, Y) > 25.0) * 0.80 * (Z > 1.0) * np.clip(0.6 + 0.9 * (nz.fbm(X / 180.0, Y / 180.0, 3) - 0.3), 0.25, 1.0)
    n_h = town(H, land_h, dens, (CX - 1500.0, CX + 1500.0, CY - 1500.0, CY + 1500.0), 10.0, floors=(1, 2), reserve=res, seed=41, kiosk=0.15)
    # tall slim trees at the island's edges
    rs = np.random.RandomState(5)
    TX = rs.uniform(CX - 1500, CX + 1500, 60000)
    TY = rs.uniform(CY - 1500, CY + 1500, 60000)
    di = island(TX, TY)
    keep = (di > 4.0) & (di < 70.0) & (rs.rand(60000) < 0.16) & res.free(TX, TY)
    for x, y in zip(TX[keep], TY[keep]):
        T.fir(x, y, 2.3, rnd.uniform(12.0, 20.0), rnd.uniform(1.2, 1.9), tiers=1, seg=6, trunk=0.12)
    # the causeways' torches
    for e in CAUSE:
        torches_along([e, (CX, CY)], lambda x, y: 1.6, 40.0, lift=2.6)
    # canoes with torches on the lake
    for k in range(22):
        th = rnd.uniform(-0.6, 0.6)
        x, y = polar(th, rnd.uniform(300.0, 1000.0))
        if island(np.array(x), np.array(y)) > -30.0:
            continue
        lx, ly, lz = K.ship(S, x, y, rnd.uniform(6.0, 9.0), rnd.uniform(0, math.pi), mast=False)
        K.fire(LA, lx, ly, 1.9, 'torch')
    M.obj('monuments', M_PLASTER)
    R.obj('shrine_red', M_RED)
    Bw.obj('shrine_blue', M_BLUEW)
    H.obj('houses', M_HOUSE)
    T.obj('trees', M_TREE)
    S.obj('canoes', M_WOOD)
    print('  houses', n_h, 'trees', int(keep.sum()), flush=True)
    return dict(moon=(104.0, 36.0), world=(0.010, 0.013, 0.030))


# =====================================================================================================================
def angkor():
    """Angkor across its moat at night. The temple's axis is turned a little, so its gate on the far bank stands to the
    left and the temple itself straight ahead: three galleries rising in terraces and five towers like closed lotus buds,
    the middle one highest; lamps in the galleries, torches on the terraces and along the causeway. Forest all round,
    tall; rice fields to the right, and beyond them a temple of stages on a hill with its fires. Sugar palms by the moat;
    a long flat mountain far off on the left."""
    PHI = -0.20
    TY = 1250.0
    at = frame(0.0, TY, PHI)
    c, s = math.cos(PHI), math.sin(PHI)
    BANK, WALL = -830.0, -800.0       # the moat's far bank and the outer wall, in the temple's frame (m back from its middle)
    EX, EY1 = 420.0, 450.0            # the enclosure: half its width, and its back
    BK = polar(0.42, 2600.0)          # the temple on the hill

    def local(X, Y):
        dY = Y - TY
        return X * c + dY * s, -X * s + dY * c

    def land_h(X, Y):
        lx, ly = local(X, Y)
        h = 3.0 + 0.6 * (nz.fbm(X / 150.0, Y / 150.0, 3) - 0.5)
        h = h + 110.0 * np.exp(-((X - BK[0]) ** 2 + (Y - BK[1]) ** 2) / (2 * 300.0 ** 2)) ** 0.8
        u = ly - BANK
        return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 5.0, u))

    def far(X, Y):
        th, r = L.bearing_dist(X, Y)
        kulen = 460.0 * L.smooth(-0.80, -0.62, th) * (1.0 - L.smooth(-0.30, -0.16, th)) * np.exp(-((r - 34000.0) / 5000.0) ** 2) \
            * (0.85 + 0.15 * nz.ridged(X / 3000.0, Y / 3000.0, 5))
        return np.maximum(far_range(X, Y, 25000.0, 60000.0, 60.0, 5000.0), kulen - curve(r) - 20.0)

    terrain(land_h, ground_mat('land', (0.05, 0.05, 0.04, 1.0), bump=0.2, bscale=0.1), far, None, r0=250.0, r1=6000.0)
    gz = gzf(land_h)
    M_SAND = K.plain_mat('sandstone', (0.44, 0.40, 0.33, 1.0), rough=0.88, bump=0.25, bscale=1.2)
    M_LAT = K.plain_mat('laterite', (0.30, 0.20, 0.14, 1.0), rough=0.9, bump=0.3, bscale=1.5)
    M, W = L.Builder(), L.Builder()
    T = L.Trees()
    # the outer wall, and its gate: a long gallery and three towers; torches before it
    K.wall_line(W, [at(-EX, EY1), at(-EX, WALL), at(EX, WALL), at(EX, EY1)], gz, 4.5, 3.0, tower_every=1e9, crenel=False)
    L.house(M, *at(0.0, WALL), 3.0, 130.0, 14.0, 7.0, PHI, 0.0, roof='gable', roof_h=3.0, sink=2.0, blank=True)
    for (dx, rr, hh) in ((0.0, 4.6, 18.0), (-34.0, 3.8, 13.0), (34.0, 3.8, 13.0)):
        x, y = at(dx, WALL)
        L.house(M, x, y, 3.0, rr * 2.6, rr * 2.6, 7.0, PHI, 0.0, roof='flat', sink=2.0, blank=True)
        K.prang(M, x, y, 10.0, rr, hh)
    for dx in (-60.0, -20.0, -8.0, 8.0, 20.0, 60.0):
        K.fire(LA, *at(dx, WALL - 10.0), 4.6, 'torch')
    # the temple: three terraces, a roofed gallery round each, lamps in the galleries, torches before each terrace
    z = 3.0
    for (w, d, h) in ((215.0, 187.0, 3.5), (115.0, 100.0, 7.0), (60.0, 60.0, 13.0)):
        L.house(M, *at(0.0, 0.0), z, w, d, h, PHI, 0.0, roof='flat', sink=1.0, blank=True)
        for (ox, oy, ln, yw) in ((0.0, -d / 2 + 2.0, w, PHI), (0.0, d / 2 - 2.0, w, PHI), (-w / 2 + 2.0, 0.0, d, PHI + math.pi / 2),
                                 (w / 2 - 2.0, 0.0, d, PHI + math.pi / 2)):
            L.house(M, *at(ox, oy), z + h, ln, 4.0, 3.2, yw, 0.0, roof='gable', roof_h=2.0, sink=0.0, blank=True)
        n = int(w / 6.0)
        for i in range(n):
            if rnd.random() < 0.45:
                K.fire(LA, *at(-w / 2 + 3 + i * (w - 6) / max(n - 1, 1), -d / 2 - 0.3), z + h + 1.4, 'glim', K.LAMPLIGHT)
        n = int(d / 6.0)
        for i in range(n):
            if rnd.random() < 0.35:
                K.fire(LA, *at(w / 2 + 0.3, -d / 2 + 3 + i * (d - 6) / max(n - 1, 1)), z + h + 1.4, 'glim', K.LAMPLIGHT)
        for i in range(5):
            K.fire(LA, *at(-w / 2 + 8 + i * (w - 16) / 4, -d / 2 - 3.0), z + 1.8, 'torch')
        z += h
    for (dx, dy, rr, hh, bh) in ((0.0, 0.0, 7.0, 34.0, 6.0), (-24.0, -24.0, 5.0, 24.0, 4.0), (24.0, -24.0, 5.0, 24.0, 4.0),
                                 (-24.0, 24.0, 5.0, 24.0, 4.0), (24.0, 24.0, 5.0, 24.0, 4.0)):
        x, y = at(dx, dy)
        L.house(M, x, y, z, rr * 2.7, rr * 2.7, bh, PHI, 0.0, roof='flat', sink=0.0, blank=True)
        K.prang(M, x, y, z + bh, rr, hh)
    zz = 3.0
    for (d, h, k) in ((187.0, 3.5, 2.2), (100.0, 7.0, 1.4), (60.0, 13.0, 0.7)):
        ln = h * k
        K.wedge(M, *at(0.0, -d / 2 - ln / 2), zz, 8.0, ln, h, PHI)
        zz += h
    # the causeway from the gate to the temple, torches along both sides
    for sx in (-4.5, 4.5):
        torches_along([at(sx, WALL + 10.0), at(sx, -187.0 / 2 - 20.0)], lambda x, y: 3.0, 26.0, lift=2.2)
    # the temple on the hill: five stages, five towers, fires on top and up its stair
    bz = gz(*BK)
    yb = -0.42
    ab = frame(BK[0], BK[1], yb)
    top = K.stepped(M, BK[0], BK[1], bz - 2.0, [(76.0, 76.0, 3.0), (66.0, 66.0, 2.8), (56.0, 56.0, 2.8), (46.0, 46.0, 2.8), (36.0, 36.0, 2.8)], yb)
    for (dx, dy, rr, hh) in ((0.0, 0.0, 4.2, 15.0), (-11.0, -11.0, 3.0, 10.0), (11.0, -11.0, 3.0, 10.0), (-11.0, 11.0, 3.0, 10.0), (11.0, 11.0, 3.0, 10.0)):
        K.prang(M, *ab(dx, dy), top, rr, hh)
    K.wedge(M, *ab(0.0, -46.0), bz - 2.0, 6.0, 16.0, top - bz + 2.0, yb)
    for sg in (-1, 1):
        K.fire(LA, *ab(sg * 17.0, -17.0), top + 1.5, 'brazier')
    for k in range(4):
        K.fire(LA, *ab(-4.0 + 8.0 * (k % 2), -52.0 + 4.0 * k), bz + 1.0 + k * 3.0, 'torch')
    # the forest: tall all round, few and lower inside the enclosure, none on the causeway, the temple's ground, the wall,
    # or the rice fields to the right
    rs = np.random.RandomState(7)
    n = 120000
    TX = rs.uniform(-3200.0, 3200.0, n)
    TYv = rs.uniform(300.0, 4600.0, n)
    lx, ly = local(TX, TYv)
    TZ = land_h(TX, TYv)
    th, r = L.bearing_dist(TX, TYv)
    inside = (np.abs(lx) < EX - 6.0) & (ly > WALL + 8.0) & (ly < EY1 - 6.0)
    temple = (np.abs(lx) < 135.0) & (np.abs(ly) < 125.0)
    road = (np.abs(lx) < 24.0) & (ly < 0.0)
    wall = (np.abs(lx) < EX + 10.0) & (ly < WALL + 8.0)
    fields = (th > 0.25) & (r > 700.0) & (r < 1900.0) & ~inside
    hill = np.hypot(TX - BK[0], TYv - BK[1]) < 60.0
    ok = (ly > BANK + 4.0) & ~temple & ~road & ~wall & ~hill & (np.abs(th) < 0.86)
    p = np.where(inside, 0.05, np.where(fields, 0.004, 0.62))
    keep = ok & (rs.rand(n) < p)
    for x, y, zt, isin in zip(TX[keep], TYv[keep], TZ[keep], inside[keep]):
        h = rnd.uniform(12.0, 22.0) if isin else rnd.uniform(20.0, 34.0)
        T.broad(x, y, zt - 0.3, h, h * rnd.uniform(0.22, 0.32), seg=7)
    # sugar palms by the moat, in clumps
    P = K.Palms()
    for k in range(18):
        cxp = rnd.uniform(-EX - 300.0, EX + 600.0)
        if abs(cxp) < 90.0:
            continue
        for j in range(rnd.randint(1, 4)):
            x, y = at(cxp + rnd.uniform(-9.0, 9.0), rnd.uniform(BANK + 4.0, WALL - 8.0))
            if abs(math.atan2(x, y)) < 0.86:
                P.palm(rnd, x, y, gz(x, y) - 0.3, rnd.uniform(12.0, 18.0), fronds=14)
    M.obj('temple', M_SAND)
    W.obj('wall', M_LAT)
    T.obj('forest', M_TREE)
    P.obj('palms', M_PALM)
    print('  trees', int(keep.sum()), flush=True)
    return dict(moon=(112.0, 30.0), world=(0.009, 0.013, 0.026))


# =====================================================================================================================
def minoan():
    """A Minoan palace on its hill above the sea at night (after Phaistos and Knossos): wings of pale stone on several
    levels round a great court, horns on the roofs, porticoes of red columns that narrow downwards, a broad stair; a fire
    in the court and torches at the gates; the town on the hill's slopes with lanes of torches; olive groves and cypresses;
    dark hills behind, and above them the high mountain, snow on its top."""
    HX, HY = polar(0.04, 1450.0)

    def shore_r(th):
        return 760.0 + 70.0 * np.sin(th * 2.6 + 0.8) + 30.0 * np.sin(th * 7.0)

    def land_h(X, Y):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        hill = np.minimum(58.0 * np.exp(-((X - HX) ** 2 + (Y - HY) ** 2) / (2 * 230.0 ** 2)) ** 0.6, 56.0)
        ridge = 380.0 * L.smooth(3500.0, 7000.0, r) * (0.55 + 0.45 * nz.ridged(X / 1800.0, Y / 1800.0, 5))
        h = 3.0 + 14.0 * L.smooth(0.0, 1500.0, u) + hill + ridge + 10.0 * (nz.fbm(X / 300.0, Y / 300.0, 4) - 0.5) * L.smooth(0.0, 400.0, u)
        return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 10.0, u))

    def far(X, Y):
        return far_range(X, Y, 9000.0, 60000.0, 500.0, 5000.0, peaks=((-0.12, 24000.0, 2456.0, 0.22, 7000.0), (-0.32, 22000.0, 1900.0, 0.12, 5000.0)))

    terrain(land_h, ground_mat('land', (0.045, 0.048, 0.038, 1.0), rock=(0.16, 0.15, 0.13, 1.0), bump=0.3, bscale=0.06), far,
            ground_mat('ida', (0.05, 0.05, 0.055, 1.0), rock=(0.09, 0.09, 0.095, 1.0), snow_from=1650.0, bump=0.45, bscale=0.002), r1=9000.0,
            far_r=(8000.0, 70000.0))
    gz = gzf(land_h)
    M_GYP = K.plain_mat('gypsum', (0.64, 0.60, 0.52, 1.0), rough=0.8, bump=0.1, bscale=1.6)
    M_RED = K.plain_mat('red', (0.46, 0.10, 0.06, 1.0), rough=0.7, bump=0.0)
    M_WING = K.ancient_facade('wings', [(0.64, 0.60, 0.52), (0.60, 0.55, 0.46)], [(0.50, 0.46, 0.40)], E0=1.4, share_lo=0.10, share_hi=0.35,
                              cw=3.6, ch=3.6, wx=(0.34, 0.66), wy=(0.36, 0.78))
    M_HOUSE = K.ancient_facade('houses', [(0.62, 0.58, 0.50), (0.56, 0.50, 0.42), (0.66, 0.63, 0.57)], [(0.48, 0.44, 0.38)], share_hi=0.14)
    Wg, Rc, G, H = L.Builder(), L.Builder(), L.Builder(), L.Builder()
    T, O = L.Trees(), L.Trees()
    res = Reserve()
    yaw = -0.04
    at = frame(HX, HY, yaw)
    c, s = math.cos(yaw), math.sin(yaw)
    # wings round the court (open in the middle), stepping down the hill; horns along the roofs' edges
    for (dx, dy, w, d, fl) in ((-62.0, 0.0, 30.0, 110.0, 3), (62.0, 10.0, 34.0, 96.0, 2), (0.0, 62.0, 96.0, 28.0, 3), (-20.0, -58.0, 60.0, 22.0, 2),
                               (36.0, -60.0, 34.0, 20.0, 1), (-96.0, -30.0, 30.0, 40.0, 2), (92.0, -40.0, 26.0, 36.0, 1), (0.0, 104.0, 60.0, 30.0, 2)):
        x, y = at(dx, dy)
        zz = gz(x, y)
        L.house(Wg, x, y, zz, w, d, fl * 3.6 + 0.6, yaw, rnd.random(), roof='flat', sink=6.0)
        for k in range(int(w / 5.0)):
            if rnd.random() < 0.7:
                X_, Y_ = L.rot(-w / 2 + 2.5 + k * 5.0, -d / 2 + 0.6, c, s)
                L.house(G, x + X_, y + Y_, zz + fl * 3.6 + 0.6, 1.4, 0.6, 1.0, yaw, 0.0, roof='flat', sink=0.0, blank=True)
        res.add(x, y, max(w, d) * 0.6)
    # porticoes of red columns along the court and the west front, and a broad stair
    for (dx, dy, ln, n, ang) in ((-44.0, 0.0, 90.0, 12, math.pi / 2), (44.0, 6.0, 80.0, 10, math.pi / 2), (0.0, -78.0, 70.0, 9, 0.0)):
        x, y = at(dx, dy)
        K.colonnade(Rc, x, y, gz(x, y), ln, n, 0.55, 5.0, yaw + ang, inverse=True)
    sx, sy = at(-10.0, -96.0)
    K.wedge(G, sx, sy, gz(sx, sy) - 3.0, 22.0, 26.0, 8.0, yaw)
    # the fire in the court; torches at the gates and on the stair
    cx_, cy_ = at(0.0, 4.0)
    K.fire(LA, cx_, cy_, gz(cx_, cy_) + 1.2, 'bonfire')
    for (dx, dy) in ((-30.0, -40.0), (30.0, -40.0), (-40.0, 40.0), (40.0, 40.0), (-12.0, -82.0), (-8.0, -110.0), (14.0, -84.0), (-62.0, -60.0)):
        x, y = at(dx, dy)
        K.fire(LA, x, y, gz(x, y) + 3.0, 'torch')
    res.add(HX, HY, 30.0)
    # the town on the slopes
    def dens(X, Y, Z):
        dh = np.hypot(X - HX, Y - HY)
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        return (u > 30.0) * (dh > 150.0) * 0.78 * np.exp(-np.maximum(dh - 160.0, 0.0) / 420.0) \
            * np.clip(0.6 + 0.9 * (nz.fbm(X / 160.0, Y / 160.0, 3) - 0.3), 0.2, 1.0)
    n_h = town(H, land_h, dens, (HX - 1300.0, HX + 1300.0, 800.0, HY + 1300.0), 10.0, floors=(1, 2), reserve=res, seed=51)
    # lanes of torches down the hill, on the side towards the sea
    for a in (-1.2, -0.6, 0.0, 0.6, 1.2):
        pts = []
        for t in np.linspace(0.0, 1.0, 40):
            rr = 160.0 + 600.0 * t
            aa = a + 0.25 * math.sin(t * 5.0)
            pts.append((HX + rr * math.sin(aa), HY - rr * math.cos(aa)))
        torches_along(pts, gz, 38.0, lift=2.6, jitter=0.4)
    # olive groves and cypresses
    rs = np.random.RandomState(9)
    TX = rs.uniform(-3000.0, 3000.0, 80000)
    TYv = rs.uniform(700.0, 4200.0, 80000)
    TZ = land_h(TX, TYv)
    tth, trr = L.bearing_dist(TX, TYv)
    tu = trr - shore_r(tth)
    free = res.free(TX, TYv) & (np.hypot(TX - HX, TYv - HY) > 170.0) & (np.abs(tth) < 0.86)
    olive = free & (tu > 20.0) & (rs.rand(80000) < 0.30 * L.smooth(0.3, 0.6, nz2.fbm(TX / 300.0, TYv / 300.0, 3)))
    cyp = free & (tu > 20.0) & (rs.rand(80000) < 0.025)
    for x, y, z in zip(TX[olive], TYv[olive], TZ[olive]):
        O.broad(x, y, z - 0.3, rnd.uniform(4.0, 7.0), rnd.uniform(2.2, 3.4), seg=7)
    for x, y, z in zip(TX[cyp], TYv[cyp], TZ[cyp]):
        T.fir(x, y, z - 0.3, rnd.uniform(10.0, 17.0), rnd.uniform(1.0, 1.6), tiers=1, seg=6, trunk=0.05)
    Wg.obj('palace', M_WING)
    Rc.obj('columns', M_RED)
    G.obj('stone', M_GYP)
    H.obj('houses', M_HOUSE)
    T.obj('cypresses', M_TREE)
    O.obj('olives', M_OLIVE)
    print('  houses', n_h, 'olives', int(olive.sum()), 'cypresses', int(cyp.sum()), flush=True)
    return dict(moon=(106.0, 30.0), world=(0.010, 0.013, 0.030))


# =====================================================================================================================
SCENES = dict(alexandria=alexandria, thebes=thebes, babylon=babylon, tenochtitlan=tenochtitlan, angkor=angkor, minoan=minoan)
print(SCENE, flush=True)
info = SCENES[SCENE]()
LA.build(sc)
moon = L.sun(sc, info['moon'][0], info['moon'][1], 0.0, colour=(0.76, 0.82, 1.0, 1.0), angle_deg=0.55)
moon['on'] = 1.0
bg = L.setup_world(sc, info['world'] + (1.0,), 1.0)
nv = sum(len(o.data.vertices) for o in sc.objects if o.type == 'MESH')
nf = sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH')
print('  meshes: %d points, %d faces' % (nv, nf), flush=True)
if MODE == 'check':
    sys.exit(0)
print('render', flush=True)
ch = L.render_all(sc, OUT, moon, bg, 1.0, LA, SPP)
if not L.CROP:
    lights = L.halos(ch)
    n = L.save_channels(ch, lights, os.path.join(OUT, 'land_' + SCENE))
    print('wrote', os.path.join(OUT, 'land_' + SCENE + '_*'), n, flush=True)
for k in ('S', 'Gr', 'Er', 'D'):
    a = ch[k][ch['A'] > 0.5]
    if a.size:
        print(k, 'p50 %.4f p99 %.4f p999 %.4f max %.3f' % (np.percentile(a, 50), np.percentile(a, 99), np.percentile(a, 99.9), a.max()))
