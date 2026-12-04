"""Ancient cities at night, for the Quiet Screen's other landscapes: skylines of the ancient world (not modern or
European towns), several to choose from.

Each scene is an original 3D model, imagined from the broad historical picture of the place (not a survey, and not from
any painting or film). Measures and places are simplified, and some are moved or enlarged for the view (mountains drawn
nearer, hills where the ground is flatter): these are imagined night views, not reconstructions. Each is seen from the
water at night, as the Quiet Screen's lantern sees it, lit by the moon and by fire: torches, braziers, fires on the
temples, lamps in a few windows.

  alexandria    Alexandria's Great Harbour: the lighthouse on its island with its fire, the city rising behind the harbour
                on its grid of streets to the great temple on its hill, the garden hill with its winding path of torches,
                the royal quarter, ships
  thebes        Thebes on the Nile: palms by the river, temples with pylons at the desert's edge, two seated colossi, a
                terraced temple in a bay of the great pale cliffs (ledges, gullies, scree), the peak above them
  babylon       Babylon on the Euphrates: the river wall with its towers, the city on its mound, the great ziggurat, the
                temple court, the palace, the gardens rising in terraces, the blue gate
  tenochtitlan  Tenochtitlan on its lake: the island city, the twin temple on its pyramid with fires, causeways of torches,
                canoes, and the two snowy volcanoes beyond the lake
  angkor        Angkor across the moat: the gate on the wall, the temple's galleries and five towers like closed lotus
                buds, the forest, a temple on a hill beyond the rice fields
  minoan        A Minoan palace on its hill above the sea (after Phaistos and Knossos): wings round a court, red columns,
                the town with its lanes of torches, olive groves and cypresses, and the high mountain behind, snow on it

How the views are made to read (the lessons of the first drafts): the eye is 0.42 m over the water, so anything beyond a
kilometre or so lies within a degree or two of the horizon; each scene's landmarks are placed by the height they make in
the view (check prints them). Buildings are turned to the moon, so each shows a face in its light and a face in shadow.
A scene's meta carries how far its air hides the land (haze_km): more for the scenes with far snowy mountains.

usage: python land_ancient.py SCENE OUT_DIR [check|draft|test|final|export]
(check builds the scene, prints where its landmarks stand in the view, and stops before rendering; export builds it with
recorders in place of the Blender objects and writes OUT_DIR/explore_SCENE.json, the city for the explorer to walk
through: see land_explore.py)
"""
import sys, os, math, random, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L
import land_kit as K
import land_real as R

R.install()
SCENE = sys.argv[1] if len(sys.argv) > 1 else 'alexandria'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'out_' + SCENE
MODE = sys.argv[3] if len(sys.argv) > 3 else 'final'
SPP = dict(check=None, draft=dict(moon=16, glow=24, emit=8, depth=2), test=dict(moon=40, glow=64, emit=16, depth=4),
           final=dict(moon=96, glow=128, emit=32, depth=8), export=None)[MODE]
SEED = sum(map(ord, SCENE))
rnd = random.Random(SEED * 7919)
nz = L.Noise(SEED)
nz2 = L.Noise(SEED + 101)
sc = L.reset()
L.setup_camera(sc)
LA = L.Lamps()
EARTH_R = 6371000.0
VIEW = 0.86          # the bearing (radians) beyond which nothing is built: the panorama ends at 45 degrees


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


def stair(B, cx, cy, z0, w, length, height, yaw, rise=0.6):
    """a flight of steps, rising from its front (towards the eye) to its back, as K.wedge places a ramp: each step a
    block, its riser `rise` high or a little less, so the flight shows its treads in the moonlight and the shadow under
    each (a smooth ramp in their place read as one flat slab)"""
    a = frame(cx, cy, yaw)
    n = max(3, int(round(height / rise)))
    r = height / n
    for i in range(n):
        y0 = -length / 2 + i * length / n
        ln = length / 2 - y0
        K.frustum(B, *a(0.0, y0 + ln / 2), z0 + i * r, w, ln, w, ln, r, yaw, 0.0)


def seg_dist(X, Y, a, b):
    """distance from each point to the segment from a to b"""
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / (vx * vx + vy * vy), 0.0, 1.0)
    return np.hypot(X - (a[0] + t * vx), Y - (a[1] + t * vy))


def report(name, x, y, ztop):
    """where a landmark stands in the view: its bearing, and the elevation of its top (the Quiet Screen shows up to about
    14.7 degrees over the horizon; on a wide screen about 31 degrees each side, on a phone about 9)"""
    d = math.hypot(x, y)
    el = math.degrees(math.atan2(ztop - L.CAM_H - curve(d), d))
    print('  %-16s bearing %6.1f deg  %6.0f m off  top %5.0f m  elevation %5.2f deg' % (name, math.degrees(math.atan2(x, y)), d, ztop, el),
          flush=True)


def massif(X, Y, bearing, dist, height, half_w, depth, rough=0.55, sharp=1.2, scale=None):
    """a mountain whose top is at (bearing, dist), height metres over the plain, about half_w metres across each way and
    depth metres from front to back; cut into ridges and valleys (rough: how deeply)"""
    th, r = L.bearing_dist(X, Y)
    a = (th - bearing) * r / half_w
    b = (r - dist) / depth
    env = (1.0 - L.smooth(0.0, 1.0, np.sqrt(a * a + b * b))) ** sharp
    s_ = scale or half_w * 0.45
    rg = np.minimum(nz2.ridged(X / s_ + 5.3, Y / s_ + 7.1, 7) / 0.6, 1.25)
    return height * env * ((1.0 - rough) + rough * rg)


def far_range(X, Y, r0, r1, height, scale, seed_off=0.0):
    """low mountains far off: ridged noise from r0; the earth's curve lowers what is far"""
    th, r = L.bearing_dist(X, Y)
    rg = nz.ridged(X / scale + 3.1 + seed_off, Y / scale + 1.7, 7)
    return height * rg * L.smooth(r0, r0 + (r1 - r0) * 0.3, r) - curve(r) - 20.0


def terrain(land_h, mat, far=None, far_mat=None, r0=250.0, r1=7000.0, nth=1500, nr=860, far_r=(5000.0, 90000.0), attrs=None):
    L.polar_terrain('land', -0.90, 0.90, nth, r0, r1, nr, land_h, mat, rpow=1.8, attrs=attrs)
    if far is not None:
        L.polar_terrain('far', -0.92, 0.92, 1000, far_r[0], far_r[1], 240, far, far_mat or mat, rpow=1.6)


def line_terrain(name, nth, line_r, s, height, mat, attrs=None):
    """land on a fan of points that follows a line (a cliff's foot): its rows lie s metres before (s < 0) or behind the
    line at each bearing, so the rows can be close together where the ground is steep (a cliff gets ledges and gullies,
    not a smooth slope between two rows)"""
    th = np.linspace(-0.90, 0.90, nth)
    TH, S = np.meshgrid(th, np.asarray(s, dtype=np.float64))
    R = line_r(TH) + S
    X, Y = R * np.sin(TH), R * np.cos(TH)
    Z = height(X, Y)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    pa = {k: ('FLOAT', f(X, Y).reshape(-1)) for k, f in (attrs or {}).items()}
    return L.mesh_object(name, v, L.grid_faces(len(s), nth), mat, smooth_shade=True, point_attrs=pa)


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


def grid_frame(orient, box):
    """the corners' range in a grid turned by orient: (u0, u1, v0, v1); u runs along the turned x, v along the turned y"""
    c, s = math.cos(orient), math.sin(orient)
    x0, x1, y0, y1 = box
    cu = [x * c + y * s for x in (x0, x1) for y in (y0, y1)]
    cv = [-x * s + y * c for x in (x0, x1) for y in (y0, y1)]
    return min(cu), max(cu), min(cv), max(cv)


def town(B, land_h, dens_fn, box, step, floors=(1, 3), size=(6.0, 11.0), reserve=None, kiosk=0.25, slope_max=0.8,
         seed=1, yaw_jit=0.25, storey=3.2, parapet=0.8, upper=0.2, orient=None, streets=None, keep=None, paint=None):
    """flat-roofed houses wherever dens_fn(X, Y, Z) says (0..1). Without orient: on a jittered grid, each turned to face
    the water. With orient (radians): in rows on a grid of streets turned by orient, each house square to its street, so
    each shows the eye two faces, one in the moon's light; streets=(every_u, every_v, width) keeps the streets clear.
    keep: a list to which each house's (x, y, top) is added. Returns how many"""
    x0, x1, y0, y1 = box
    rs = np.random.RandomState(seed)
    if orient is None:
        GX, GY = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
        GX = GX + (rs.rand(*GX.shape) - 0.5) * step * 0.8
        GY = GY + (rs.rand(*GY.shape) - 0.5) * step * 0.8
        free = np.ones(GX.shape, dtype=bool)
    else:
        c, s = math.cos(orient), math.sin(orient)
        u0, u1, v0, v1 = grid_frame(orient, box)
        U, V = np.meshgrid(np.arange(u0, u1, step), np.arange(v0, v1, step))
        U = U + (rs.rand(*U.shape) - 0.5) * step * 0.2
        V = V + (rs.rand(*V.shape) - 0.5) * step * 0.2
        GX, GY = U * c - V * s, U * s + V * c
        free = (GX >= x0) & (GX <= x1) & (GY >= y0) & (GY <= y1)
        if streets is not None:
            su, sv, sw = streets
            mu, mv = np.mod(U, su), np.mod(V, sv)
            hs = step * 0.45
            free &= (mu > sw + hs) & (mu < su - hs) & (mv > sw + hs) & (mv < sv - hs)
    Z = land_h(GX, GY)
    e = 1.5
    sl = np.hypot((land_h(GX + e, GY) - land_h(GX - e, GY)) / (2 * e), (land_h(GX, GY + e) - land_h(GX, GY - e)) / (2 * e))
    D = dens_fn(GX, GY, Z)
    ok = free & (sl < slope_max) & (Z > 1.0) & (rs.rand(*GX.shape) < np.clip(D, 0.0, 0.97)) & (np.abs(np.arctan2(GX, GY)) < VIEW)
    if reserve is not None:
        ok &= reserve.free(GX, GY)
    n = 0
    for x, y, z in zip(GX[ok], GY[ok], Z[ok]):
        if orient is None:
            w = rnd.uniform(*size)
            d = rnd.uniform(*size)
            yaw = -math.atan2(x, y) + rnd.uniform(-yaw_jit, yaw_jit)
        else:
            w = rnd.uniform(step * 0.72, step * 1.02)
            d = rnd.uniform(step * 0.72, step * 1.02)
            yaw = orient + rnd.uniform(-0.03, 0.03)
        fl = rnd.randint(floors[0], floors[1])
        hh = fl * storey + 0.4
        if paint is not None:
            paint(B, x, y, z)
        K.flat_house(B, rnd, x, y, z, w, d, hh, yaw, rnd.random(), parapet=parapet, kiosk=kiosk)
        top = z + hh
        if rnd.random() < upper:
            L.house(B, x, y, z + hh, w * 0.55, d * 0.55, storey, yaw, rnd.random(), roof='flat', sink=0.0)
            top += storey
        if keep is not None:
            keep.append((x, y, top))
        n += 1
    return n


def street_lights(orient, every, width, land_h, ok_fn, box, step=40.0, which=3, axis='u', kind='torch', lift=2.6, phase=0):
    """torches along every `which`-th street of a grid turned by orient: axis 'u', the streets of one u (they run along
    v), or 'v'; only where ok_fn(X, Y, Z) says; returns how many"""
    c, s = math.cos(orient), math.sin(orient)
    x0, x1, y0, y1 = box
    u0, u1, v0, v1 = grid_frame(orient, box)
    a0, a1, b0, b1 = (u0, u1, v0, v1) if axis == 'u' else (v0, v1, u0, u1)
    n = 0
    for k in range(int(math.floor(a0 / every)), int(math.ceil(a1 / every)) + 1):
        if (k + phase) % which:
            continue
        a = k * every + width / 2
        b = np.arange(b0, b1, step) + rnd.uniform(0, step)
        U, V = (np.full_like(b, a), b) if axis == 'u' else (b, np.full_like(b, a))
        X, Y = U * c - V * s, U * s + V * c
        Z = land_h(X, Y)
        ok = ok_fn(X, Y, Z) & (np.abs(np.arctan2(X, Y)) < VIEW) & (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1) & (Z > 1.0)
        for x, y, z in zip(X[ok], Y[ok], Z[ok]):
            if rnd.random() < 0.85:
                K.fire(LA, x, y, z + lift, kind)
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


def scatter(land_h, dens_fn, box, n, seed, reserve=None):
    """random places (x, y, z) on the land where dens_fn(X, Y, Z) says (0..1), within the view"""
    x0, x1, y0, y1 = box
    rs = np.random.RandomState(seed)
    X = rs.uniform(x0, x1, n)
    Y = rs.uniform(y0, y1, n)
    Z = land_h(X, Y)
    keep = (rs.rand(n) < np.clip(dens_fn(X, Y, Z), 0.0, 1.0)) & (Z > 1.0) & (np.abs(np.arctan2(X, Y)) < VIEW)
    if reserve is not None:
        keep &= reserve.free(X, Y)
    return list(zip(X[keep], Y[keep], Z[keep]))


def band(land_h, shore_r, u0, u1, th0, th1, n, seed):
    """random places (x, y, z) on the land between u0 and u1 metres back from the shore"""
    rs = np.random.RandomState(seed)
    th = rs.uniform(th0, th1, n)
    r = shore_r(th) + rs.uniform(u0, u1, n)
    X, Y = r * np.sin(th), r * np.cos(th)
    Z = land_h(X, Y)
    keep = Z > 1.0
    return list(zip(X[keep], Y[keep], Z[keep]))


def clumpy(X, Y, scale, lo=0.52, hi=0.70, noise=None):
    """0 or 1 in patches about `scale` metres across (for groves and clumps)"""
    return L.smooth(lo, hi, (noise or nz2).fbm(X / scale + 11.0, Y / scale + 3.0, 3))


def forest(C, places, near=1300.0, hrange=(18.0, 30.0), wide=(0.22, 0.32)):
    """round-crowned trees at the places given: near the eye with two or three lumps, far off with one. With a land_real
    Plants for C: trees from photo scans, each turned, sized and leaning a little"""
    if isinstance(C, R.Plants):
        for (x, y, z) in places:
            C.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z - 0.3, rnd.uniform(*hrange), rnd.uniform(0, 2 * math.pi),
                    rnd.uniform(0.0, 0.05), squash=rnd.uniform(0.9, 1.25))
        return
    for (x, y, z) in places:
        h = rnd.uniform(*hrange)
        d = math.hypot(x, y)
        if d < near:
            C.tree(rnd, x, y, z - 0.3, h, h * rnd.uniform(*wide), lumps=rnd.randint(2, 3), seg=7)
        else:
            C.tree(rnd, x, y, z - 0.3, h, h * rnd.uniform(*wide), lumps=1, seg=6, trunk=False)


def roof_lamps(houses, share, seed, kind='glim', colour=K.LAMPLIGHT):
    """a lamp or a small fire on some roofs (a share of the houses), as on warm nights"""
    rs = np.random.RandomState(seed)
    n = 0
    for (x, y, top) in houses:
        if rs.rand() < share:
            K.fire(LA, x + rs.uniform(-1.5, 1.5), y + rs.uniform(-1.5, 1.5), top + 1.0, kind, colour)
            n += 1
    return n


# =====================================================================================================================
def alexandria():
    """The Great Harbour at night. Left of centre: the island and its lighthouse, three stages of pale stone and a fire in
    an open lantern at the top, a mole of torches from the island to the shore. Ahead: the white city on its grid of
    streets, climbing from the quays to a low ridge, lines of torches up its long streets, and on a hill in the middle the
    great temple with colonnades round its court. Right: a garden hill with a winding path of torches and a small round
    shrine on top; the royal quarter on its cape, palaces with colonnades on the water, temples, palms. Ships at anchor
    with lanterns."""
    TH_I, R_I, RAD_I = -0.30, 620.0, 125.0          # the island of the lighthouse
    ix, iy = polar(TH_I, R_I)
    # the lighthouse on the island, far enough left that the Quiet Screen's words never stand over its lantern (at the
    # island's east end, 10 degrees left of the middle, the words covered it)
    PH = polar(-0.31, 605.0)
    M0, M1 = polar(-0.45, 630.0), polar(-0.70, 600.0)    # the mole
    SER = polar(0.02, 1500.0)                        # the great temple, on its hill
    PAN = polar(0.30, 950.0)                         # the garden hill
    ORIENT = 0.50                                    # the city's grid of streets
    BOX = (-3000.0, 3000.0, 380.0, 3600.0)

    def shore_r(th):
        return 620.0 + 60.0 * np.sin(th * 2.2 + 0.3) + 25.0 * np.sin(th * 6.3 + 1.1) - 200.0 * g(th, 0.50, 0.11) + 250.0 * g(th, -0.35, 0.18)

    def land_h(X, Y):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        h = 3.2 + 40.0 * L.smooth(0.0, 1400.0, u) - 15.0 * L.smooth(2000.0, 3500.0, u) + 3.0 * (nz.fbm(X / 300.0, Y / 300.0, 3) - 0.5)
        h = h + 40.0 * np.exp(-((X - SER[0]) ** 2 + (Y - SER[1]) ** 2) / (2 * 160.0 ** 2))
        h = h + 45.0 * np.clip(1.0 - np.hypot(X - PAN[0], Y - PAN[1]) / 110.0, 0.0, 1.0) ** 1.2
        main = np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 6.0, u))
        di = np.hypot(X - ix, Y - iy) - RAD_I * (1.0 + 0.18 * (nz2.fbm(X / 90.0, Y / 90.0, 3) - 0.5))
        isle = -4.0 + (10.5 + 4.0 * nz2.fbm(X / 40.0, Y / 40.0, 3) + 2.2 * (nz.fbm(X / 9.0, Y / 9.0, 4) - 0.5)) * L.smooth(0.0, 18.0, -di)
        mole = -4.0 + 7.2 * L.smooth(16.0, 10.0, seg_dist(X, Y, M0, M1))
        return np.maximum(np.maximum(main, isle), mole)

    def far(X, Y):
        return far_range(X, Y, 9000.0, 40000.0, 60.0, 4000.0)

    terrain(land_h, R.ground('land', (0.19, 0.17, 0.135), soil=('dry_ground_01',), sand=('coast_sand_01',), sand_col=(0.26, 0.23, 0.18),
                             sand_to=3.0, grass=('aerial_grass_rock',), grass_col=(0.08, 0.085, 0.05), grass_share=0.25, rock=('rock_face',),
                             rock_col=(0.30, 0.27, 0.22), rock_scale=24.0, rock_var=(28.0, 0.35, 0.30), relief=(4.0, 0.30)),
            far, R.ground('dunes', (0.36, 0.32, 0.25), soil=('coast_sand_01',), rock=None, relief=(40.0, 0.25)))
    gz = gzf(land_h)
    MATS = R.materials('alex_', macro=0.14)
    HOUSE = R.style()
    GRAND = R.style(win=(1.0, 1.4), ratio=(1.5, 2.0), space=(3.6, 4.6), p_ground=0.55, p_upper=0.9, lit=0.42, storey=4.5, door=(9.0, 16.0))
    HOUSE.update(lit=0.34, door_lit=0.42, door_torch=0.13)
    H = R.Builder(seed=SEED + 1, kind=R.PLASTER, open_style=HOUSE, lamps=LA)
    H.cur.update(roof=R.ROOF, rcol=(0.40, 0.36, 0.30))
    M = R.Builder(seed=SEED + 2, kind=R.STONE, col=(0.64, 0.60, 0.53))
    M.cur.update(pitch=R.TILES, pcol=(0.46, 0.22, 0.13))
    Gb = R.Builder(seed=SEED + 3, kind=R.STONE, col=(0.62, 0.58, 0.51), open_style=GRAND, lamps=LA)
    Gb.cur.update(roof=R.ROOF, rcol=(0.45, 0.41, 0.35))
    S = R.Builder(seed=SEED + 4, kind=R.WOOD, col=(0.20, 0.14, 0.09))
    # the lighthouse: great blocks of limestone, their courses showing
    Ph = R.Builder(seed=SEED + 6, kind=R.STONE, col=(0.60, 0.56, 0.49))
    MATS_P = R.materials('alexp_', stone=('large_sandstone_blocks_01', 'white_sandstone_blocks_02'), stone_detail=1.0, stone_patch=0.16, macro=0.14)
    # the houses (imagined): most of painted plaster, in lime and the warm earths (cream, ochre, straw, peach, terracotta,
    # rose), a few in blue or green; some of bare dressed stone, a few of mud brick (weathered: no wall is new)
    PAINT = dict(lime=4, cream=4, ivory=2, ochre=3, straw=2, peach=2, apricot=2, salmon=2, terracotta=2, sienna=1, rose=2, coral=1,
                 sky=1.0, sage=0.8, teal=0.5)

    def paint(B, x, y, z):
        k = rnd.random()
        if k < 0.10:
            B.cur['kind'], c = R.STONE, R.paint(rnd, dict(sand=2, ivory=1, lime=1), fade=0.3)
        elif k < 0.16:
            B.cur['kind'], c = R.MUD, R.paint(rnd, dict(sand=1, ochre=1, sienna=1), fade=0.4)
        else:
            B.cur['kind'], c = R.PLASTER, R.paint(rnd, PAINT)
        j = rnd.uniform(0.86, 1.08)
        B.cur['col'] = c
        B.cur['rcol'] = (0.42 * j, 0.36 * j, 0.27 * j)
    res = Reserve()
    # the lighthouse turned a corner to the eye, its fire, and torches round its foot
    z = gz(*PH)
    zf = K.pharos(Ph, PH[0], PH[1], z - 1.0, scale=0.85, yaw=0.17 + math.pi / 4)
    # rows of small windows up its first stage (on the faces the eye sees), a few lit
    kp, yp = 0.85, 0.17 + math.pi / 4
    cp, spp = math.cos(yp), math.sin(yp)
    zb0, zt0 = z - 1.0 - 4.0, z - 1.0 + 60.0 * kp

    def pc(sx, sy, zz):
        hw_ = (30.0 * kp + (26.0 * kp - 30.0 * kp) * (zz - zb0) / (zt0 - zb0)) / 2
        X, Y = L.rot(sx * hw_, sy * hw_, cp, spp)
        return (PH[0] + X, PH[1] + Y, zz)
    cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for q in range(4):
        a, b = cs[q], cs[(q + 1) % 4]
        R.tower_windows(Ph, pc(a[0], a[1], z + 8.0), pc(b[0], b[1], z + 8.0), pc(b[0], b[1], zt0 - 6.0), pc(a[0], a[1], zt0 - 6.0), rows=6, cols=3,
                        size=(0.55, 1.25), lit=0.22, margin=0.22)
    K.fire(LA, PH[0], PH[1], zf, 'beacon')
    report('lighthouse', PH[0], PH[1], z - 1.0 + 113.5 * 0.85)
    for a in range(8):
        x, y = PH[0] + 22.0 * math.cos(a * math.pi / 4 + 0.39), PH[1] + 22.0 * math.sin(a * math.pi / 4 + 0.39)
        K.fire(LA, x, y, max(gz(x, y), 0.8) + 2.6, 'torch')
    res.add(PH[0], PH[1], 40.0)
    # a temple at the island's west end, and the island's houses
    tth = TH_I - 0.08
    tx, ty = polar(tth, R_I + 20.0)
    K.greek_temple(M, tx, ty, gz(tx, ty), 16.0, 30.0, -tth + 0.5, nf=6, ns=11)
    K.fire(LA, *polar(tth, R_I - 4.0), gz(tx, ty) + 2.6, 'brazier')
    res.add(tx, ty, 26.0)
    n_i = town(H, land_h, lambda X, Y, Z: 0.5 * (np.hypot(X - ix, Y - iy) < RAD_I * 0.8), (ix - 140, ix + 140, iy - 140, iy + 140), 10.0,
               floors=(1, 2), reserve=res, seed=11, orient=ORIENT, paint=paint)
    torches_along([M0, M1], lambda x, y: 3.2, 26.0, lift=2.8)
    # rocks along the island's shore and down both sides of the mole (photo-scanned boulders), at the waterline
    TR = R.Plants(sc)
    rs = np.random.RandomState(17)
    BX = np.concatenate([rs.uniform(ix - 200.0, ix + 200.0, 40000),
                         rs.uniform(min(M0[0], M1[0]) - 30.0, max(M0[0], M1[0]) + 30.0, 16000)])
    BY = np.concatenate([rs.uniform(iy - 200.0, iy + 200.0, 40000),
                         rs.uniform(min(M0[1], M1[1]) - 30.0, max(M0[1], M1[1]) + 30.0, 16000)])
    BZ = land_h(BX, BY)
    shore_ok = (BZ > -1.4) & (BZ < 1.8) & ((np.hypot(BX - ix, BY - iy) < RAD_I * 1.5) | (seg_dist(BX, BY, M0, M1) < 22.0)) & res.free(BX, BY)
    pick = np.where(shore_ok)[0]
    pick = pick[rs.rand(len(pick)) < min(1.0, 1100.0 / max(len(pick), 1))]
    for i in pick:
        h = rs.uniform(0.7, 2.8)
        TR.place('boulder', float(BX[i]), float(BY[i]), float(BZ[i]) - 0.35 * h, h, rs.uniform(0, 2 * math.pi), rs.uniform(0.0, 0.25),
                 squash=rs.uniform(1.0, 1.6))
    print('  shore boulders', len(pick), flush=True)
    # the royal quarter on its cape: palaces with colonnades towards the water, braziers before them
    for k in range(6):
        th = 0.40 + 0.045 * k + rnd.uniform(-0.006, 0.006)
        r = float(shore_r(np.array(th))) + rnd.uniform(40.0, 160.0)
        x, y = polar(th, r)
        w, d = rnd.uniform(36.0, 58.0), rnd.uniform(26.0, 40.0)
        z = gz(x, y)
        yaw = -th + 0.45 + rnd.uniform(-0.1, 0.1)
        hh = rnd.uniform(11.0, 16.0)
        L.house(Gb, x, y, z, w, d, hh, yaw, rnd.random(), roof='flat')
        K.colonnade(M, x, y, z, w * 0.9, int(w / 4.0), 0.55, 8.5, yaw, depth=d / 2 + 3.0)
        res.add(x, y, max(w, d) * 0.7)
        at = frame(x, y, yaw)
        for sg in (-1, 1):
            K.fire(LA, *at(sg * w * 0.4, -d / 2 - 7.0), z + 2.6, 'brazier')
        if k == 2:
            report('palace', x, y, z + hh)
    for (th, rr, w, d) in ((0.47, 260.0, 22.0, 40.0), (0.56, 230.0, 20.0, 36.0)):
        r = float(shore_r(np.array(th))) + rr
        x, y = polar(th, r)
        K.greek_temple(M, x, y, gz(x, y), w, d, -th + 0.5, nf=6, ns=11)
        K.fire(LA, *polar(th, r - d / 2 - 8.0), gz(x, y) + 2.8, 'brazier')
        res.add(x, y, d * 0.75)
    # stoas along the waterfront, two obelisks, torches on the quays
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
    for sg in (-1, 1):
        th = 0.10 + sg * 0.012
        x, y = polar(th, float(shore_r(np.array(th))) + 70.0)
        K.obelisk(M, x, y, gz(x, y), 21.0, yaw=-th + 0.6)
        res.add(x, y, 8.0)
    torches_along(shore_line(shore_r, -0.70, 0.64, 560, off=7.0), gz, 30.0, lift=2.8)
    # the quay: a wall of dressed stone along the water, its top at the street
    Q = R.Builder(seed=SEED + 5, kind=R.STONE, col=(0.40, 0.37, 0.32))
    K.wall_line(Q, shore_line(shore_r, -0.70, 0.64, 300, off=3.0), lambda x, y: -1.2, 4.6, 7.0, tower_every=1e9, crenel=False, piece=16.0)
    # the great temple on its hill: a platform, the temple, colonnades either side of its court, braziers on the platform;
    # all turned a little, to show a side in the moon's light
    YS = -0.02 + 0.40
    z = gz(*SER)
    at = frame(SER[0], SER[1], YS)
    K.stepped(M, SER[0], SER[1], z - 3.0, [(120.0, 96.0, 6.0)], YS)
    K.greek_temple(M, SER[0], SER[1], z + 3.0, 28.0, 52.0, YS, nf=8, ns=15)
    for sg in (-1, 1):
        K.colonnade(M, *at(sg * 52.0, 0.0), z + 3.0, 86.0, 17, 0.5, 7.0, YS + math.pi / 2)
    for a in range(6):
        K.fire(LA, *at(-40.0 + 16.0 * a, -45.0), z + 4.2, 'brazier')
    res.add(SER[0], SER[1], 80.0)
    report('great temple', SER[0], SER[1], z + 22.5)
    # the garden hill: a winding path of torches to a small round shrine on its top
    pz = gz(*PAN)
    for j in range(8):
        a = 2 * math.pi * j / 8
        K.column(M, PAN[0] + 4.2 * math.cos(a), PAN[1] + 4.2 * math.sin(a), pz, 0.35, 5.0, seg=6)
    L.dome(M, PAN[0], PAN[1], pz + 5.0, 4.8, 0.0, seg=12, rings=5)
    K.fire(LA, PAN[0], PAN[1] - 6.0, pz + 1.4, 'brazier')
    pts = []
    for t in np.linspace(0.0, 1.0, 160):
        rr = 108.0 * (1.0 - t) + 9.0 * t
        a = -0.6 + 2 * math.pi * 2.6 * t
        pts.append((PAN[0] + rr * math.sin(a), PAN[1] - rr * math.cos(a)))
    torches_along(pts, gz, 24.0, lift=2.2, jitter=0.1)
    res.add(PAN[0], PAN[1], 115.0)
    report('garden hill', PAN[0], PAN[1], pz + 10.0)
    # the city: white, flat-roofed, in blocks on its grid, close near the harbour, thinner up the ridge
    def u_of(X, Y):
        th, r = L.bearing_dist(X, Y)
        return r - shore_r(th)

    def dens(X, Y, Z):
        u = u_of(X, Y)
        return (u > 40.0) * (0.86 * np.exp(-np.maximum(u - 60.0, 0.0) / 1800.0)) * np.clip(0.55 + 0.9 * (nz.fbm(X / 220.0, Y / 220.0, 3) - 0.3), 0.15, 1.0)
    houses = []
    n_h = town(H, land_h, dens, BOX, 10.0, floors=(1, 3), reserve=res, seed=12, orient=ORIENT, streets=(72.0, 44.0, 7.0), keep=houses, upper=0.25,
               paint=paint)
    # lines of torches up the long streets, and along a few of the cross streets
    city = lambda X, Y, Z: (u_of(X, Y) > 30.0) & (u_of(X, Y) < 1900.0) & res.free(X, Y)
    n_s = street_lights(ORIENT, 72.0, 7.0, land_h, city, BOX, step=48.0, which=2, axis='u')
    n_s += street_lights(ORIENT, 44.0, 7.0, land_h, city, BOX, step=64.0, which=4, axis='v', phase=1)
    n_r = roof_lamps(houses, 0.035, 13)
    # palms in the gardens of the royal quarter, round the hills and along the shore, in clumps
    P = R.Palms(sc, seed=SEED)
    pl = scatter(land_h, lambda X, Y, Z: (0.05 + 0.6 * g(np.arctan2(X, Y), 0.48, 0.12) + 0.6 * g(np.hypot(X - PAN[0], Y - PAN[1]), 120.0, 60.0))
                 * clumpy(X, Y, 120.0), BOX, 40000, seed=3, reserve=res)
    for (x, y, z) in pl:
        P.palm(rnd, x, y, z - 0.3, rnd.uniform(10.0, 17.0), fronds=12)
    # trees and shrubs from photo scans in the gardens of the royal quarter and round the garden hill
    garden = lambda X, Y, Z: (0.5 * g(np.arctan2(X, Y), 0.50, 0.09) + 0.7 * g(np.hypot(X - PAN[0], Y - PAN[1]), 125.0, 45.0)) * clumpy(X, Y, 90.0, 0.45, 0.62)
    for (x, y, z) in scatter(land_h, garden, BOX, 9000, seed=31, reserve=res):
        TR.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z - 0.2, rnd.uniform(6.0, 11.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 0.06))
    for (x, y, z) in scatter(land_h, garden, BOX, 9000, seed=32, reserve=res):
        TR.place(rnd.choice(('bush1', 'bush2', 'bush3', 'shrub1', 'shrub2')), x, y, z - 0.1, rnd.uniform(1.4, 3.2), rnd.uniform(0, 2 * math.pi))
    # ships at anchor in the harbour, each with a lantern
    for k in range(14):
        th = rnd.uniform(-0.14, 0.45)
        r = float(shore_r(np.array(th))) * rnd.uniform(0.45, 0.85)
        x, y = polar(th, r)
        lx, ly, lz = K.ship(S, x, y, rnd.uniform(18.0, 34.0), rnd.uniform(0, math.pi))
        K.fire(LA, lx, ly, lz, 'torch', K.LAMPLIGHT)
    H.obj('houses', MATS)
    Gb.obj('palaces', MATS)
    M.obj('monuments', MATS)
    S.obj('ships', MATS)
    Q.obj('quay', MATS)
    Ph.obj('pharos', MATS_P)
    print('  door torches', H.counts.get('torches', 0))
    print('  island houses', n_i, 'houses', n_h, 'street torches', n_s, 'roof lamps', n_r, 'palms', P.n, 'scanned plants', TR.n, flush=True)
    return dict(moon=(110.0, 18.0), world=(0.010, 0.013, 0.030), world_strength=0.6, haze=4.0, real=True)


# =====================================================================================================================
def thebes():
    """The west bank of Thebes on the Nile at night: palms in clumps along the bank and in the fields; two seated colossi
    in a clearing; temples with pylons, courts and halls of columns at the edge of the desert; the great pale cliffs, with
    ledges, gullies and slopes of scree at their foot, and in a bay of them a temple of three terraces with porticoes lit
    by torches, a road of torches to it from the river; a peak like a pyramid over the cliffs. Boats with lanterns."""
    TH_T = 0.08                                       # the terraced temple, in its bay in the cliffs
    CORR = ((-0.02, 0.035), (-0.22, 0.06), (0.30, 0.05), (0.075, 0.03))   # clear views: the colossi, the temples, the road
    Z_FOOT, TALUS_W, TALUS_H, FACE_W = 30.0, 120.0, 80.0, 48.0
    TIERS = ((0.58, 0.0), (0.24, 17.0), (0.18, 31.0))    # the face's rises: each one's share of its height, how far back it stands
    GULLIES = ((-0.62, 0.016), (-0.41, 0.012), (-0.27, 0.018), (-0.12, 0.010), (0.21, 0.016), (0.36, 0.012), (0.55, 0.018), (0.72, 0.014))

    def shore_r(th):
        return 450.0 + 30.0 * np.sin(th * 3.0 + 0.6) + 15.0 * np.sin(th * 8.0)

    def gully(th, widen=1.0):
        """the valleys cut back into the cliff, a few, each a notch wider at the top than at its foot (0..1)"""
        out = np.zeros_like(np.asarray(th, dtype=np.float64))
        for (c, w) in GULLIES:
            out = np.maximum(out, g(th, c, w * widen))
        return out

    def cliff_r(th):
        """the cliff's foot (where the scree meets the rock): bays, buttresses, the valleys"""
        return (2600.0 + 220.0 * np.sin(th * 2.4 + 0.2) + 120.0 * (nz2.fbm(th * 12.0, 0.3, 3) - 0.5) + 300.0 * g(th, TH_T, 0.05)
                + 40.0 * (nz2.fbm(th * 90.0, 2.0, 3) - 0.5) + 160.0 * gully(th))

    def top_h(th):
        """the rim's height: rising and falling along the cliff, lower over each valley"""
        return 250.0 + 90.0 * (nz.fbm(th * 4.0, 1.4, 3) - 0.5) + 25.0 * (nz.fbm(th * 25.0, 4.1, 2) - 0.5) - 70.0 * gully(th, 2.2)

    def rises(th, s):
        """how far up the face (0 to about 1) at s metres behind its foot: three sheer rises, each with a narrow ledge on
        it, the foot of each ribbed and fluted along the cliff (buttresses and chutes) and the whole cleft here and there
        by chimneys, so that no part of it is one plane (five even steps read as stacked blocks)"""
        cleft = 12.0 * L.smooth(0.62, 0.90, nz2.ridged(th * 47.0 + 9.1, 2.0, 3))
        out = np.zeros(np.broadcast(th, s).shape)
        for k, (share, back) in enumerate(TIERS):
            rib = 8.0 * (nz.ridged(th * 75.0 + 4.7 * k, 0.37 * k + 0.2, 4) - 0.3) + 3.0 * (nz2.fbm(th * 260.0 + 1.9 * k, 1.3, 3) - 0.5)
            hk = share * (0.82 + 0.36 * nz2.fbm(th * 31.0 + 2.3 * k, 0.8, 2))
            e = back + rib + cleft
            out = out + hk * L.smooth(e - 1.4, e + 1.4, s)
        return out

    PK = polar(-0.07, float(cliff_r(np.array(-0.07))) + 600.0)    # the peak

    def cult(X, Y):
        """how far the fields reach from the river (m)"""
        return 1100.0 + 200.0 * (nz.fbm(X / 900.0, Y / 900.0, 3) - 0.5)

    def u_of(X, Y):
        th, r = L.bearing_dist(X, Y)
        return r - shore_r(th)

    def sand(X, Y):
        return L.smooth(-120.0, 120.0, u_of(X, Y) - cult(X, Y))

    def land_h(X, Y):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        s = r - cliff_r(th)
        plain = 4.0 + 2.0 * L.smooth(0.0, 1000.0, u) + 1.2 * (nz.fbm(X / 200.0, Y / 200.0, 3) - 0.5)
        desert = (Z_FOOT - 6.0) * L.smooth(-1300.0, -TALUS_W, s) * (0.8 + 0.4 * nz.fbm(X / 500.0, Y / 500.0, 3))
        # the scree: steepest at its top, in fans
        talus = TALUS_H * L.smooth(-TALUS_W, 0.0, s) ** 1.5 * (0.8 + 0.4 * nz2.fbm(X / 90.0, Y / 90.0, 3))
        # the rock face: sheer rises and narrow ledges, ribbed, fluted and cleft along the cliff
        H = np.maximum(top_h(th) - Z_FOOT - TALUS_H, 30.0)
        face = H * rises(th, s)
        # the peak, a pyramid of rock over the plateau, and low hills on the plateau behind the rim
        dq = np.abs(X - PK[0]) + np.abs(Y - PK[1])
        peak = 230.0 * np.clip(1.0 - dq / 380.0, 0.0, 1.0) ** 1.0 * (0.92 + 0.08 * nz.ridged(X / 120.0, Y / 120.0, 4))
        plateau = 0.04 * np.maximum(s - FACE_W, 0.0) + 70.0 * L.smooth(FACE_W + 200.0, 1500.0, s) * nz.ridged(X / 700.0, Y / 700.0, 5) + peak
        h = plain + desert + talus + face + plateau * (s > FACE_W * 0.5)
        return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 8.0, u))

    S_LINE = -1400.0

    def near_h(X, Y):
        """the plain, sinking far out of sight where the cliff's own finer land begins (its coarse rows would cut across
        the cliff's corners and show through)"""
        th, r = L.bearing_dist(X, Y)
        return land_h(X, Y) - 80.0 * L.smooth(S_LINE + 10.0, S_LINE + 40.0, r - cliff_r(th))

    def far(X, Y):
        return far_range(X, Y, 9000.0, 40000.0, 260.0, 5000.0)

    # the fields green by the river, the desert's sand beyond them (the point attribute sand), the pale cliffs in layers
    m_land = R.ground('land', (0.040, 0.044, 0.030), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.034, 0.048, 0.026),
                      grass_share=0.7, rock=('rock_face',), rock_col=(0.30, 0.265, 0.205), rock_scale=24.0, rock_var=(28.0, 0.40, 0.35), strata=(6.5, 0.20),
                      blend=('sand', (0.33, 0.29, 0.22), ('coast_sand_01',)), relief=(5.0, 0.30))
    terrain(near_h, m_land, far, R.ground('farhills', (0.20, 0.18, 0.15), soil=('coast_sand_01',), rock=('rock_face',), rock_col=(0.24, 0.21, 0.17),
                                          rock_scale=40.0, rock_var=(260.0, 0.35, 0.25), relief=(40.0, 0.30)), r1=3200.0, nr=420, attrs={'sand': sand})
    s_rows = np.concatenate([np.arange(S_LINE, -130.0, 10.0), np.arange(-130.0, 60.0, 0.5), np.arange(60.0, 1700.0, 8.0)])
    line_terrain('cliffs', 2600, cliff_r, s_rows, land_h, m_land, attrs={'sand': sand})
    gz = gzf(land_h)
    MATS = R.materials('thb_', stone=('large_sandstone_blocks_01', 'white_sandstone_blocks_02'), mud=('clay_block_wall', 'clay_plaster'), macro=0.16)
    HOUSE = R.style(win=(0.45, 0.75), ratio=(1.0, 1.3), p_ground=0.15, p_upper=0.55, lit=0.24, door_lit=0.36, door_torch=0.08)
    M = R.Builder(seed=SEED + 11, kind=R.STONE, col=(0.52, 0.45, 0.34))
    H = R.Builder(seed=SEED + 12, kind=R.MUD, col=(0.26, 0.21, 0.16), open_style=HOUSE, lamps=LA)
    H.cur.update(roof=R.ROOF, rcol=(0.24, 0.20, 0.15), awning=0.18, jars=0.22)
    S = R.Builder(seed=SEED + 13, kind=R.WOOD, col=(0.20, 0.14, 0.09))
    # the houses (imagined): mud brick, warm brown and tan; more than half plastered over, whitewashed or painted in the
    # earths, a few with a band of blue or green
    PAINT = dict(lime=4, cream=3, ivory=2, sand=3, ochre=3, straw=2, apricot=1, terracotta=2, sienna=1, turquoise=0.8, sky=0.6, sage=0.6)

    def paint(B, x, y, z):
        j = rnd.uniform(0.85, 1.10)
        if rnd.random() < 0.40:
            B.cur['kind'], c = R.MUD, R.paint(rnd, dict(sand=2, ochre=1, sienna=1, terracotta=1), fade=0.15, jitter=0.12)
            c = tuple(x * 0.62 for x in c)
        else:
            B.cur['kind'], c = R.PLASTER, R.paint(rnd, PAINT)
        B.cur['col'] = c
        B.cur['rcol'] = (0.30 * j, 0.24 * j, 0.17 * j)
    res = Reserve()
    # two temples at the desert's edge: a pylon, a court with colonnades and obelisks, a second pylon, a hall of columns,
    # the sanctuary; each turned a little to the moon
    for (th, r, sz) in ((-0.22, 720.0, 1.35), (0.30, 1350.0, 1.15)):
        x, y = polar(th, r)
        z = gz(x, y)
        yaw = -th - 0.35 * np.sign(th)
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
            K.fire(LA, *at(sg * 30 * sz, -66 * sz), z + 24 * sz + 1.5, 'torch')
        K.fire(LA, *at(0, 20 * sz - 8.0), z + 2.0, 'brazier')
        report('temple', *at(0, -60 * sz), z + 24 * sz)
        if th < 0.0:
            # the temple by the river: an avenue of torches from its quay to its gate
            fx, fy = at(0, -60 * sz - 14.0)
            qx, qy = polar(th, float(shore_r(np.array(th))) + 10.0)
            for sd in (-1, 1):
                ox, oy = L.rot(sd * 9.0, 0.0, math.cos(yaw), math.sin(yaw))
                torches_along([(qx + ox, qy + oy), (fx + ox, fy + oy)], gz, 22.0, lift=2.2, jitter=0.05)
            res.add((qx + fx) / 2, (qy + fy) / 2, math.hypot(fx - qx, fy - qy) / 2 + 10.0)
    # the two colossi, seated, facing the river, and a brazier between them
    for sg in (-1, 1):
        x, y = polar(-0.02 + sg * 0.011, 950.0)
        z = gz(x, y)
        L.house(M, x, y, z, 7.0, 10.0, 2.5, 0.04, 0.0, roof='flat', blank=True)
        L.house(M, x, y + 1.5, z + 2.5, 6.0, 7.0, 7.5, 0.04, 0.0, roof='flat', blank=True)
        L.house(M, x, y + 2.5, z + 10.0, 5.0, 4.0, 6.5, 0.04, 0.0, roof='flat', blank=True)
        K.lathe(M, x, y + 2.5, [(1.6, z + 16.5), (1.7, z + 18.0), (1.3, z + 19.4), (0.0, z + 19.8)], seg=8)
        res.add(x, y, 14.0)
    bx, by = polar(-0.02, 935.0)
    K.fire(LA, bx, by, gz(bx, by) + 2.5, 'brazier')
    report('colossi', bx, by, gz(bx, by) + 19.8)
    # the terraced temple in its bay under the cliffs: three terraces, porticoes along each, ramps up the middle, torches
    cr = float(cliff_r(np.array(TH_T)))
    tx, ty = polar(TH_T, cr - TALUS_W - 150.0)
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
    report('terraced temple', tx, ty, zz)
    report('cliff top', *polar(TH_T + 0.12, float(cliff_r(np.array(TH_T + 0.12))) + FACE_W), float(top_h(np.array(TH_T + 0.12))))
    report('peak', PK[0], PK[1], gz(*PK))
    # the road of torches from the river to it
    pts = [polar(TH_T - 0.012, float(shore_r(np.array(TH_T - 0.012))) + 20.0), polar(TH_T - 0.006, 1300.0), polar(TH_T, cr - TALUS_W - 240.0)]
    torches_along(pts, gz, 40.0, lift=2.6)
    # villages of mud brick among the palms by the river, and one at the desert's edge
    def dens(X, Y, Z):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        v1 = 0.55 * np.exp(-np.maximum(u - 100.0, 0.0) / 300.0) * L.smooth(0.30, 0.70, nz.fbm(X / 350.0, Y / 350.0, 3))
        v2 = 0.6 * g(th, -0.44, 0.05) * g(r, 1700.0, 200.0)
        corr = np.ones_like(th)
        for (c, w) in CORR:
            corr *= 1.0 - g(th, c, w)
        return (u > 50.0) * np.maximum(v1 * corr, v2)
    houses = []
    n_h = town(H, land_h, dens, (-2500.0, 2500.0, 350.0, 2400.0), 10.0, floors=(1, 2), reserve=res, seed=21, yaw_jit=0.6, keep=houses,
               paint=paint)
    n_r = roof_lamps(houses, 0.02, 22)
    # palms in clumps by the river and in the fields, none across the clear views
    P = R.Palms(sc, seed=SEED + 14)

    def palm_dens(X, Y, Z):
        u = u_of(X, Y)
        th = np.arctan2(X, Y)
        corr = np.ones_like(th)
        for (c, w) in CORR:
            corr *= 1.0 - g(th, c, w)
        return (0.9 * np.exp(-np.maximum(u - 20.0, 0.0) / 350.0) + 0.25) * (u > 10.0) * (u < cult(X, Y) - 60.0) * clumpy(X, Y, 90.0) * corr
    pl = scatter(land_h, palm_dens, (-2500.0, 2500.0, 350.0, 2200.0), 90000, seed=3, reserve=res)
    for (x, y, z) in pl:
        P.palm(rnd, x, y, z - 0.3, rnd.uniform(9.0, 16.0), fronds=12)
    # boats on the river, with lanterns, and a few torches on the bank
    for k in range(9):
        th = rnd.uniform(-0.45, 0.50)
        r = float(shore_r(np.array(th))) * rnd.uniform(0.45, 0.9)
        x, y = polar(th, r)
        lx, ly, lz = K.ship(S, x, y, rnd.uniform(10.0, 18.0), rnd.uniform(-0.3, 0.3) + math.pi / 2)
        K.fire(LA, lx, ly, lz, 'torch', K.LAMPLIGHT)
    torches_along(shore_line(shore_r, -0.6, 0.6, 300, off=8.0), gz, 110.0, lift=2.4, jitter=0.6)
    M.obj('monuments', MATS)
    H.obj('houses', MATS)
    S.obj('boats', MATS)
    print('  door torches', H.counts.get('torches', 0))
    print('  houses', n_h, 'roof lamps', n_r, 'palms', len(pl), flush=True)
    return dict(moon=(-112.0, 32.0), world=(0.010, 0.013, 0.028), world_strength=0.6, haze=6.0, real=True)


# =====================================================================================================================
def babylon():
    """Babylon across the Euphrates: the river wall with its towers and torches; the city of brick on its mound rising
    behind it, on its grid of streets; in the middle the great ziggurat of stages with its blue temple and a fire on top,
    inside its walled court; the temple court to the right; on the left the palace, the gardens rising in terraces with
    palms and trees on each, and the gate of blue glazed brick; palms by the river; far off on the right, another
    ziggurat with its fire."""
    ZG = polar(0.05, 850.0)           # the ziggurat
    ES = polar(0.27, 700.0)           # the temple court
    PAL = polar(-0.14, 660.0)         # the palace
    GAR = polar(-0.31, 580.0)         # the gardens
    GATE = polar(-0.50, 660.0)        # the blue gate
    BOR = polar(0.40, 6500.0)         # the other ziggurat, far off
    ORIENT = 0.62
    BOX = (-2700.0, 2700.0, 300.0, 3400.0)

    def shore_r(th):
        return 380.0 + 20.0 * np.sin(th * 2.0 + 0.4) + 8.0 * np.sin(th * 7.0)

    def u_of(X, Y):
        th, r = L.bearing_dist(X, Y)
        return r - shore_r(th)

    def land_h(X, Y):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        h = 6.0 + 22.0 * L.smooth(10.0, 260.0, u) + 6.0 * L.smooth(260.0, 2000.0, u) + 1.2 * (nz.fbm(X / 250.0, Y / 250.0, 3) - 0.5)
        h = h + 12.0 * np.exp(-((X - BOR[0]) ** 2 + (Y - BOR[1]) ** 2) / (2 * 200.0 ** 2))
        return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 4.0, u))

    def far(X, Y):
        return far_range(X, Y, 15000.0, 60000.0, 30.0, 6000.0)

    terrain(land_h, R.ground('land', (0.12, 0.10, 0.075), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.05, 0.06, 0.035),
                             grass_share=0.2, rock=None, relief=(5.0, 0.30)),
            far, R.ground('farland', (0.16, 0.14, 0.11), soil=('coast_sand_01',), rock=None, relief=(40.0, 0.25)), r0=250.0, r1=8000.0)
    gz = gzf(land_h)
    # baked brick (the monuments, the walls), glazed blue brick (the gate, the temple on the ziggurat), houses of mud brick
    MATS = R.materials('bab_', mud=('clay_block_wall', 'seaworn_sandstone_brick'), stone=('seaworn_sandstone_brick', 'clay_block_wall'), macro=0.16)
    HOUSE = R.style(p_ground=0.15, p_upper=0.6, lit=0.26, door_lit=0.36, door_torch=0.08)
    M = R.Builder(seed=SEED + 21, kind=R.MUD, col=(0.43, 0.34, 0.25))
    # the blue glaze a little deeper than the night sky (a blue as light as the sky read as a hole in it, a box of sky)
    Bl = R.Builder(seed=SEED + 22, kind=R.GLAZE, col=(0.045, 0.11, 0.30))
    # on the blue: rows of beasts in relief in yellow and brown glaze, and borders of white rosettes (Gd); a gateway's
    # dark passage (Dk)
    Gd = R.Builder(seed=SEED + 25, kind=R.GLAZE, col=(0.46, 0.33, 0.10))
    Dk = R.Builder(seed=SEED + 26, kind=R.MUD, col=(0.012, 0.010, 0.009))
    H = R.Builder(seed=SEED + 23, kind=R.MUD, col=(0.42, 0.34, 0.25), open_style=HOUSE, lamps=LA)
    H.cur.update(roof=R.ROOF, rcol=(0.32, 0.26, 0.19), awning=0.12, jars=0.15)
    # the houses (imagined): mud brick, warm tan and honey; half plastered over, in lime, cream and the earths, a few
    # with the city's blue
    PAINT = dict(lime=3, cream=3, sand=3, ivory=1, ochre=3, straw=2, apricot=2, peach=1, terracotta=2, sienna=1, cobalt=0.5, turquoise=0.6)

    def paint(B, x, y, z):
        j = rnd.uniform(0.85, 1.08)
        if rnd.random() < 0.50:
            B.cur['kind'], c = R.MUD, R.paint(rnd, dict(sand=2, ochre=2, straw=1, sienna=1), fade=0.15, jitter=0.12)
            c = tuple(x * 0.72 for x in c)
        else:
            B.cur['kind'], c = R.PLASTER, R.paint(rnd, PAINT)
        B.cur['col'] = c
        B.cur['rcol'] = (0.36 * j, 0.29 * j, 0.20 * j)
    TR = R.Plants(sc)
    P = R.Palms(sc, seed=SEED + 24)
    res = Reserve()

    def court(cx, cy, w, d, h, yaw, every):
        a2 = frame(cx, cy, yaw)
        K.wall_line(M, [a2(-w / 2, -d / 2), a2(w / 2, -d / 2), a2(w / 2, d / 2), a2(-w / 2, d / 2), a2(-w / 2, -d / 2)], gz, h, 5.0,
                    tower_every=every, tower=(8.0, 8.0, 1.3), level=gz(cx, cy) - 0.5)

    def on_faces(B, cx, cy, z0, w, d, yaw, faces, every, width, height, depth, phase=0.5):
        """raised panels along a block's faces (0: the front, 1: the right, 3: the left): one every `every` metres, each
        width x height, standing `depth` out of the face; phase 0.5 puts them between the ends"""
        a = frame(cx, cy, yaw)
        for side in faces:
            ln = w if side == 0 else d
            n = max(1, int(ln / every))
            for i in range(n):
                q = -ln / 2 + (i + phase) * ln / n
                if side == 0:
                    pos, sz = (q, -d / 2 - depth / 2), (width, depth)
                elif side == 1:
                    pos, sz = (w / 2 + depth / 2, q), (depth, width)
                else:
                    pos, sz = (-w / 2 - depth / 2, q), (depth, width)
                K.frustum(B, *a(*pos), z0, sz[0], sz[1], sz[0], sz[1], height, yaw, 0.0)

    def glazed(cx, cy, z0, w, d, h, yaw, rows, faces=(0, 1, 3), door=None):
        """a block of blue glazed brick: on its faces, rows of beasts in yellow and brown (each a short raised panel), a
        border of white rosettes over the foot and under the top, and a gateway (door: its width and height)"""
        L.house(Bl, cx, cy, z0, w, d, h, yaw, 0.0, roof='flat', blank=True)
        Gd.cur['col'] = (0.50, 0.47, 0.40)
        for zb in (z0 + 1.6, z0 + h - 2.2):
            for side in faces:
                ln = w if side == 0 else d
                on_faces(Gd, cx, cy, zb, w, d, yaw, (side,), ln, ln + 0.3, 0.55, 0.22)
        for k in range(rows):
            Gd.cur['col'] = (0.50, 0.36, 0.11) if k % 2 == 0 else (0.38, 0.24, 0.08)
            zr = z0 + 3.6 + k * (h - 7.0) / max(rows, 1)
            on_faces(Gd, cx, cy, zr, w, d, yaw, faces, 3.6, 2.2, 1.5, 0.28, phase=0.5 if k % 2 == 0 else 0.25)
        if door:
            dw, dh = door
            a = frame(cx, cy, yaw)
            # the passage, its top stepped in to an arch
            for (ww, z1, hh) in ((dw, z0, dh), (dw * 0.82, z0 + dh, dh * 0.07), (dw * 0.58, z0 + dh * 1.07, dh * 0.06), (dw * 0.30, z0 + dh * 1.13, dh * 0.04)):
                K.frustum(Dk, *a(0.0, -d / 2 - 0.08), z1, ww, 0.16, ww, 0.16, hh, yaw, 0.0)
    # the ziggurat, turned to the moon: stages on stages, a temple of blue glaze on top, three great stairs, fires; its
    # walled court
    zx, zy = ZG
    z = gz(zx, zy)
    yz = 0.50
    at = frame(zx, zy, yz)
    STAGES = [(91.0, 91.0, 33.0), (78.0, 78.0, 18.0), (66.0, 66.0, 8.0), (56.0, 56.0, 8.0), (47.0, 47.0, 8.0), (38.0, 38.0, 8.0)]
    top = K.stepped(M, zx, zy, z, STAGES, yz, batter=0.96)
    # the walls of each stage in buttresses and recesses, as the brick towers of the land were built (a plain face reads
    # as a smooth model): a pier every 4.5 m, leaning in with the wall
    zk = z
    for (w, d, h) in STAGES:
        for (side, ln) in ((0, w), (1, d), (2, w), (3, d)):
            n = int(ln / 4.5)
            for i in range(n):
                q = -ln / 2 + (i + 0.5) * ln / n
                lean = 0.02 * ln
                if side == 0:
                    pos, sh = (q, -d / 2 - 0.35), (0.0, lean)
                elif side == 2:
                    pos, sh = (q, d / 2 + 0.35), (0.0, -lean)
                elif side == 1:
                    pos, sh = (w / 2 + 0.35, q), (-lean, 0.0)
                else:
                    pos, sh = (-w / 2 - 0.35, q), (lean, 0.0)
                pw, pd = (1.7, 0.9) if side in (0, 2) else (0.9, 1.7)
                K.frustum(M, *at(*pos), zk, pw, pd, pw, pd, h - 0.4, yz, 0.0, sink=1.0 if zk == z else 0.0, ox=sh[0], oy=sh[1])
        zk += h
    # the temple on top, of blue glaze, its door to the great stair, battlements along its top
    glazed(zx, zy, top, 26.0, 22.0, 11.0, yz, 2, door=(4.0, 6.0))
    on_faces(Bl, zx, zy, top + 11.0, 26.0, 22.0, yz, (0, 1, 3), 2.6, 1.4, 1.3, 0.9, phase=0.5)
    for sg in (-1, 1):
        stair(M, *at(sg * 30.0, -70.0), z, 9.0, 52.0, 33.0, yz)
    stair(M, *at(0.0, -90.0), z, 9.0, 90.0, 51.0, yz)
    # the fires on top at the stage's front corners, clear of the blue temple (a fire at its foot washed its face white)
    for sg in (-1, 1):
        K.fire(LA, *at(sg * 15.5, -16.5), top + 1.2, 'brazier')
        K.fire(LA, *at(sg * 40.0, -41.0), z + 34.2, 'brazier')
        K.fire(LA, *at(sg * 34.0, -36.0), z + 51.6, 'torch')
    court(zx, zy, 330.0, 330.0, 10.0, yz, 28.0)
    res.add(zx, zy, 240.0)
    report('ziggurat', zx, zy, top + 12.3)
    # the temple court: walls, a great hall (its walls in buttresses and recesses), braziers at its gate
    ex, ey = ES
    ye = -0.27 + 0.45
    court(ex, ey, 130.0, 150.0, 14.0, ye, 26.0)
    ae = frame(ex, ey, ye)
    L.house(M, *ae(0.0, 25.0), gz(ex, ey), 70.0, 50.0, 20.0, ye, 0.0, roof='flat', blank=True)
    on_faces(M, *ae(0.0, 25.0), gz(ex, ey) - 0.5, 70.0, 50.0, ye, (0, 1, 3), 4.2, 1.6, 20.0, 0.7)
    K.frustum(Dk, *ae(0.0, 25.0 - 25.0 - 0.8), gz(ex, ey), 5.0, 0.16, 5.0, 0.16, 9.0, ye, 0.0)
    for a in range(4):
        K.fire(LA, *ae(-45.0 + a * 30.0, -79.0), gz(ex, ey) + 2.6, 'brazier')
    res.add(ex, ey, 105.0)
    report('temple court', ex, ey, gz(ex, ey) + 20.0)
    # the river wall: lower than the city behind it, towers, battlements, torches on the towers
    K.wall_line(M, shore_line(shore_r, -0.75, 0.75, 90, off=12.0), gz, 6.0, 5.0, tower_every=48.0, tower=(9.0, 9.0, 1.6), level=5.5)
    torches_along(shore_line(shore_r, -0.75, 0.75, 200, off=8.0), lambda x, y: 11.5, 48.0, lift=1.4)
    # the palace: blocks round courts, behind a battlemented wall, braziers at its gate
    px, py = PAL
    z = gz(px, py)
    yp = 0.14 + 0.40
    ap = frame(px, py, yp)
    for (dx, dy, w, d, h) in ((0.0, 0.0, 130.0, 80.0, 16.0), (0.0, 10.0, 46.0, 36.0, 27.0), (-48.0, 26.0, 36.0, 44.0, 21.0), (50.0, 22.0, 32.0, 40.0, 19.0)):
        L.house(H, *ap(dx, dy), z, w, d, h, yp, rnd.random(), roof='flat')
    K.wall_line(M, [ap(-72.0, -50.0), ap(72.0, -50.0)], gz, 11.0, 4.0, tower_every=18.0, tower=(7.0, 7.0, 1.3), level=z - 0.5)
    for sg in (-1, 1):
        K.fire(LA, *ap(sg * 7.0, -55.0), z + 3.0, 'brazier')
    res.add(px, py, 95.0)
    report('palace', px, py, z + 27.0)
    # the gardens: terraces rising one on another, palms and trees along each, torches on each front
    gx, gy = GAR
    z = gz(gx, gy)
    yg = 0.31 + 0.35
    ag = frame(gx, gy, yg)
    zz = z
    for k, (w, d, h) in enumerate(((110.0, 100.0, 9.0), (88.0, 80.0, 8.0), (66.0, 60.0, 8.0), (44.0, 40.0, 8.0))):
        oy = k * 6.0
        L.house(M, *ag(0.0, oy), zz, w, d, h, yg, 0.0, roof='flat', sink=2.0 if k == 0 else 0.0, blank=True)
        z_base = zz
        zz += h
        n = int(w / 5.0)
        for j in range(n):
            for side in (-1, 1):
                if rnd.random() < 0.85:
                    x, y = ag(-w / 2 + 2.5 + j * (w - 5.0) / max(n - 1, 1) + rnd.uniform(-1.0, 1.0), oy + side * (d / 2 - 3.0) + rnd.uniform(-1.5, 1.5))
                    if rnd.random() < 0.45:
                        P.palm(rnd, x, y, zz, rnd.uniform(7.0, 11.0), fronds=11)
                    else:
                        TR.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, zz - 0.2, rnd.uniform(5.0, 9.0), rnd.uniform(0, 2 * math.pi),
                                 rnd.uniform(0.0, 0.05))
        for j in range(5):
            K.fire(LA, *ag(-w / 2 + 6.0 + j * (w - 12.0) / 4, oy - d / 2 - 1.5), z_base + 1.6, 'torch')
    res.add(gx, gy, 80.0)
    report('gardens', gx, gy, zz + 9.0)
    # the blue gate: two towers with battlements and the gateway between them, walls either side, braziers
    bx, by = GATE
    z = gz(bx, by)
    yb = 0.50
    ab = frame(bx, by, yb)
    for sg in (-1, 1):
        glazed(*ab(sg * 16.0, 0.0), z, 16.0, 22.0, 24.0, yb, 4)
        on_faces(Bl, *ab(sg * 16.0, 0.0), z + 24.0, 16.0, 22.0, yb, (0, 1, 3), 3.0, 1.6, 1.6, 0.8)
        K.fire(LA, *ab(sg * 9.0, -13.0), z + 3.0, 'brazier')
        K.wall_line(M, [ab(sg * 24.0, 0.0), ab(sg * 160.0, 0.0)][::sg], gz, 14.0, 6.0, tower_every=30.0, tower=(9.0, 9.0, 1.3), level=z - 0.5)
    glazed(bx, by, z, 14.0, 22.0, 15.0, yb, 2, faces=(0,), door=(6.0, 8.5))
    res.add(bx, by, 40.0)
    report('blue gate', bx, by, z + 25.6)
    # the other ziggurat, far off on the right, with its fire
    z = gz(*BOR)
    top2 = K.stepped(M, BOR[0], BOR[1], z, [(70.0, 70.0, 22.0), (58.0, 58.0, 12.0), (46.0, 46.0, 10.0), (34.0, 34.0, 10.0)], 0.2, batter=0.95)
    K.fire(LA, BOR[0], BOR[1] - 10.0, top2 + 1.5, 'bonfire')
    res.add(BOR[0], BOR[1], 70.0)
    report('far ziggurat', BOR[0], BOR[1], top2)
    # houses: brick, flat roofs, close together on the mound, in blocks between the streets
    def dens(X, Y, Z):
        u = u_of(X, Y)
        return (u > 30.0) * 0.84 * np.exp(-np.maximum(u - 300.0, 0.0) / 2200.0) * np.clip(0.6 + 0.9 * (nz.fbm(X / 200.0, Y / 200.0, 3) - 0.3), 0.2, 1.0)
    houses = []
    n_h = town(H, land_h, dens, BOX, 10.0, floors=(1, 3), reserve=res, seed=31, orient=ORIENT, streets=(56.0, 56.0, 6.0), keep=houses,
               paint=paint)
    city = lambda X, Y, Z: (u_of(X, Y) > 30.0) & (u_of(X, Y) < 1800.0) & res.free(X, Y)
    n_s = street_lights(ORIENT, 56.0, 6.0, land_h, city, BOX, step=56.0, which=4, axis='u')
    n_s += street_lights(ORIENT, 56.0, 6.0, land_h, city, BOX, step=70.0, which=6, axis='v', phase=1)
    n_r = roof_lamps(houses, 0.012, 32)
    # palms by the river, behind the wall, in clumps, and a few in the city
    pl = band(land_h, shore_r, 16.0, 90.0, -0.86, 0.86, 9000, 33)
    pl = [p for p in pl if clumpy(np.array(p[0]), np.array(p[1]), 70.0) > 0.5 and res.free(np.array(p[0]), np.array(p[1]))]
    pl += scatter(land_h, lambda X, Y, Z: 0.012 * clumpy(X, Y, 80.0), BOX, 40000, seed=3, reserve=res)
    for (x, y, z) in pl:
        P.palm(rnd, x, y, z - 0.3, rnd.uniform(12.0, 19.0), fronds=12)
    M.obj('monuments', MATS)
    Bl.obj('glazed', MATS)
    Gd.obj('reliefs', MATS)
    Dk.obj('gateways', MATS)
    H.obj('houses', MATS)
    print('  door torches', H.counts.get('torches', 0))
    print('  houses', n_h, 'street torches', n_s, 'roof lamps', n_r, 'palms', len(pl), 'garden trees', TR.n, flush=True)
    return dict(moon=(122.0, 34.0), world=(0.010, 0.012, 0.028), world_strength=0.6, haze=5.0, real=True)


# =====================================================================================================================
def tenochtitlan():
    """Tenochtitlan on its lake at night: the island city of white walls and flat roofs on its grid of streets and canals,
    lamps on some roofs; in its walled sacred precinct the great pyramid with its twin shrines and fires before them,
    smaller temples round it, a round temple; causeways of torches across the lake; tall slim trees along the water;
    canoes with torches; and beyond the lake the two snowy volcanoes (drawn nearer than they are), the long one of several
    summits on the left, the cone on the right."""
    CX, CY = 0.0, 1250.0
    CAUSE = (polar(-0.86, 1500.0), polar(0.86, 1400.0))
    PY = (0.0, 720.0)                 # the great pyramid
    ORIENT = 0.10
    BOX = (CX - 1100.0, CX + 1100.0, CY - 1100.0, CY + 1100.0)

    def island(X, Y):
        th = np.arctan2(X - CX, Y - CY)
        rad = 900.0 + 100.0 * np.sin(th * 3.0 + 1.0) + 50.0 * np.sin(th * 7.0 + 0.4) + 50.0 * (nz2.fbm(X / 300.0, Y / 300.0, 3) - 0.5)
        return rad - np.hypot(X - CX, Y - CY)

    def land_h(X, Y):
        di = island(X, Y)
        h = 2.6 + 0.8 * (nz.fbm(X / 200.0, Y / 200.0, 3) - 0.5)
        for (ang, off) in ((ORIENT, -300.0), (ORIENT, 260.0), (ORIENT + math.pi / 2, 330.0)):      # canals
            d = np.abs((X - CX) * math.cos(ang) - (Y - CY) * math.sin(ang) - off)
            h = np.where(d < 6.0, -3.0, h)
        out = np.where(di < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 5.0, di))
        for e in CAUSE:
            out = np.maximum(out, -4.0 + 5.6 * L.smooth(9.0, 5.0, seg_dist(X, Y, (CX, CY), e)))
        return out

    def far(X, Y):
        th, r = L.bearing_dist(X, Y)
        ring = 420.0 * nz.ridged(X / 4000.0 + 1.0, Y / 4000.0, 6) * L.smooth(12000.0, 20000.0, r)
        izta = 0.0
        for (b, hh) in ((-0.225, 2600.0), (-0.18, 2950.0), (-0.135, 2780.0), (-0.095, 2450.0)):      # the long volcano's summits
            izta = np.maximum(izta, massif(X, Y, b, 30000.0, hh, 3400.0, 6500.0, rough=0.35, sharp=1.1))
        dp = np.hypot((th - 0.13) * r, r - 34000.0)
        popo = np.minimum(3250.0 * np.clip(1.0 - dp / 11000.0, 0.0, 1.0) ** 1.35, 3130.0) * (0.93 + 0.07 * nz2.ridged(th * 160.0, r / 1200.0, 4))
        return np.maximum(ring, np.maximum(izta, popo)) - curve(r) - 20.0

    terrain(land_h, R.ground('land', (0.08, 0.075, 0.065), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.04, 0.05, 0.03),
                             grass_share=0.3, rock=None, relief=(5.0, 0.30)), far,
            R.ground('volcano', (0.05, 0.05, 0.055), soil=('dry_ground_01',), rock=('rock_face', 'cliff_side'), rock_col=(0.09, 0.09, 0.095),
                     rock_scale=40.0, rock_var=(300.0, 0.35, 0.25), snow_from=2200.0, macro=0.35, relief=(120.0, 0.35)),
            r1=4500.0, far_r=(9000.0, 60000.0))
    gz = gzf(land_h)
    report('long volcano', *polar(-0.18, 30000.0), 2950.0 - curve(30000.0) - 20.0)
    report('cone volcano', *polar(0.13, 34000.0), 3130.0 - curve(34000.0) - 20.0)
    # white plaster over stone, the shrines painted red and blue, the houses whitewashed
    MATS = R.materials('ten_', plaster=('white_stucco', 'plastered_wall_02', 'clay_plaster'), macro=0.15)
    HOUSE = R.style(p_ground=0.12, p_upper=0.5, lit=0.24, door_lit=0.36, door_torch=0.08)
    M = R.Builder(seed=SEED + 31, kind=R.PLASTER, col=(0.54, 0.52, 0.47))
    Rd = R.Builder(seed=SEED + 32, kind=R.PLASTER, col=(0.42, 0.09, 0.06))
    Bw = R.Builder(seed=SEED + 33, kind=R.PLASTER, col=(0.07, 0.19, 0.50))
    # the stairs a little darker than the plastered stages, between their pale balustrades (one shade for all of it
    # read as a single slab)
    St = R.Builder(seed=SEED + 37, kind=R.PLASTER, col=(0.36, 0.34, 0.30))
    Dk = R.Builder(seed=SEED + 36, kind=R.PLASTER, col=(0.012, 0.010, 0.009))     # the shrines' dark doorways
    H = R.Builder(seed=SEED + 34, kind=R.PLASTER, col=(0.62, 0.60, 0.54), open_style=HOUSE, lamps=LA)
    H.cur.update(roof=R.ROOF, rcol=(0.48, 0.44, 0.38), awning=0.10, jars=0.12)
    S = R.Builder(seed=SEED + 35, kind=R.WOOD, col=(0.20, 0.14, 0.09))
    # the houses (imagined): lime plaster, many white or cream, the rest painted red, ochre, yellow, turquoise and blue
    PAINT = dict(lime=5, cream=3, ivory=2, oxblood=2, terracotta=2, rust=1, ochre=2, saffron=1.5, straw=1, turquoise=1.5, sky=1, cobalt=0.8)

    def paint(B, x, y, z):
        j = rnd.uniform(0.82, 1.06)
        B.cur['col'] = R.paint(rnd, PAINT, fade=0.18)
        B.cur['rcol'] = (0.50 * j, 0.44 * j, 0.35 * j)
    TR = R.Plants(sc)
    res = Reserve()
    # the great pyramid, turned a little to the moon: four stages, a double stair on its face, two shrines on top, fires
    # before them (turned further, the stairs showed their long flank, a pale slab, more than their flights)
    px, py = PY
    z = gz(px, py)
    yp = 0.22
    ap = frame(px, py, yp)
    zk = z
    for (w, d, h) in [(100.0, 92.0, 13.0), (86.0, 78.0, 12.0), (72.0, 64.0, 12.0), (58.0, 50.0, 11.0)]:
        K.frustum(M, px, py, zk, w, d, w * 0.93, d * 0.93, h * 0.72, yp, 0.0, sink=2.0 if zk == z else 0.0)
        K.frustum(M, px, py, zk + h * 0.72, w * 0.95, d * 0.95, w * 0.95, d * 0.95, h * 0.28, yp, 0.0)
        zk += h
    top = zk
    for sg in (-1, 1):
        stair(St, *ap(sg * 10.0, -60.0), z, 17.0, 44.0, top - z, yp)
        # the stair's balustrades, a ridge each side of it
        for e in (-1, 1):
            K.wedge(M, *ap(sg * 10.0 + e * 9.2, -60.5), z, 1.6, 45.0, top - z + 1.4, yp)
    L.house(Rd, *ap(-13.0, 4.0), top, 17.0, 17.0, 10.0, yp, 0.0, roof='hip', roof_h=6.0, blank=True)
    L.house(Bw, *ap(13.0, 4.0), top, 17.0, 17.0, 10.0, yp, 0.0, roof='hip', roof_h=6.0, blank=True)
    for sg in (-1, 1):
        K.frustum(Dk, *ap(sg * 13.0, -4.58), top, 5.0, 0.16, 5.0, 0.16, 6.5, yp, 0.0)
    for sg in (-1, 1):
        K.fire(LA, *ap(sg * 13.0, -14.0), top + 1.2, 'brazier')
        K.fire(LA, *ap(sg * 46.0, -52.0), z + 2.0, 'brazier')
        K.fire(LA, *ap(sg * 21.0, -82.0), z + 2.0, 'brazier')
    res.add(px, py, 80.0)
    report('great pyramid', px, py, top + 16.0)
    # smaller temples round it, each with a fire
    for (x, y, w, h) in ((-140.0, 690.0, 34.0, 22.0), (135.0, 700.0, 30.0, 19.0), (-130.0, 900.0, 38.0, 24.0), (120.0, 910.0, 32.0, 18.0)):
        zz = gz(x, y)
        yt = yp + rnd.uniform(-0.1, 0.1)
        t2 = K.stepped(M, x, y, zz, [(w, w * 0.9, h * 0.4), (w * 0.8, w * 0.72, h * 0.35), (w * 0.6, w * 0.54, h * 0.25)], yt)
        L.house(M, x, y, t2, w * 0.35, w * 0.35, 5.0, yt, 0.0, roof='hip', roof_h=3.0, blank=True)
        # its stair up the front, steep, to the shrine's dark door
        stair(M, *frame(x, y, yt)(0.0, -0.27 * w - 0.35 * h), zz, w * 0.24, 0.7 * h, t2 - zz, yt)
        K.frustum(Dk, *frame(x, y, yt)(0.0, -w * 0.175 - 0.08), t2, 2.4, 0.16, 2.4, 0.16, 3.4, yt, 0.0)
        K.fire(LA, *frame(x, y, yt)(0.0, -w * 0.3), t2 + 1.0, 'brazier')
        res.add(x, y, w * 0.8)
    # the round temple, to one side before the pyramid
    rx, ry = -62.0, 640.0
    zr = gz(rx, ry)
    K.lathe(M, rx, ry, [(14.0, zr), (13.0, zr + 9.0), (9.0, zr + 9.0), (8.6, zr + 16.0), (9.6, zr + 16.0), (0.0, zr + 25.0)], seg=16)
    K.fire(LA, rx, ry - 15.0, zr + 2.0, 'brazier')
    res.add(rx, ry, 24.0)
    # the precinct's wall, torches along it
    sq = [(-210.0, 600.0), (210.0, 600.0), (210.0, 1010.0), (-210.0, 1010.0), (-210.0, 600.0)]
    K.wall_line(M, sq, gz, 4.0, 3.0, tower_every=1e9, crenel=False, level=2.2)
    res.add(0.0, 805.0, 290.0)
    torches_along(sq, lambda x, y: 6.2, 24.0, lift=0.8)
    # palaces beside the precinct: wide, flat, round courts, torches before them
    for (x, y) in ((-340.0, 760.0), (350.0, 790.0)):
        yw = ORIENT
        L.house(H, x, y, gz(x, y), 110.0, 80.0, 9.0, yw, rnd.random(), roof='flat')
        aw = frame(x, y, yw)
        for j in range(5):
            K.fire(LA, *aw(-44.0 + 22.0 * j, -46.0), gz(x, y) + 2.5, 'torch')
        res.add(x, y, 75.0)
    # the houses of the island, on the grid of its streets, lamps on some roofs, torches along some streets
    def dens(X, Y, Z):
        return (island(X, Y) > 20.0) * 0.78 * (Z > 1.0) * np.clip(0.6 + 0.9 * (nz.fbm(X / 180.0, Y / 180.0, 3) - 0.3), 0.25, 1.0)
    houses = []
    n_h = town(H, land_h, dens, BOX, 10.0, floors=(1, 2), reserve=res, seed=41, kiosk=0.15, orient=ORIENT, streets=(48.0, 48.0, 5.0),
               keep=houses, paint=paint)
    city = lambda X, Y, Z: (island(X, Y) > 15.0) & res.free(X, Y)
    n_s = street_lights(ORIENT, 48.0, 5.0, land_h, city, BOX, step=36.0, which=3, axis='u')
    n_s += street_lights(ORIENT, 48.0, 5.0, land_h, city, BOX, step=36.0, which=3, axis='v', phase=1)
    n_r = roof_lamps(houses, 0.03, 42)
    # tall slim trees in rows along the island's edge, here and there
    rs = np.random.RandomState(5)
    TX = rs.uniform(CX - 1100, CX + 1100, 70000)
    TY = rs.uniform(CY - 1100, CY + 1100, 70000)
    di = island(TX, TY)
    keep = (di > 3.0) & (di < 22.0) & (rs.rand(70000) < 0.55) & res.free(TX, TY) & (np.abs(np.arctan2(TX, TY)) < VIEW) \
        & (clumpy(TX, TY, 90.0) > 0.5)
    for x, y in zip(TX[keep], TY[keep]):
        # tall slim willows: a scanned tree drawn in
        TR.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, 2.3, rnd.uniform(10.0, 16.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.04),
                 squash=rnd.uniform(0.30, 0.42))
    # the causeways' torches
    for e in CAUSE:
        torches_along([e, (CX, CY)], lambda x, y: 1.6, 30.0, lift=2.6)
    # canoes with torches on the lake
    for k in range(26):
        th = rnd.uniform(-0.7, 0.7)
        x, y = polar(th, rnd.uniform(200.0, 600.0))
        if island(np.array(x), np.array(y)) > -30.0:
            continue
        lx, ly, lz = K.ship(S, x, y, rnd.uniform(6.0, 9.0), rnd.uniform(0, math.pi), mast=False)
        K.fire(LA, lx, ly, 1.9, 'torch')
    M.obj('monuments', MATS)
    Rd.obj('shrine_red', MATS)
    Bw.obj('shrine_blue', MATS)
    St.obj('stairs', MATS)
    Dk.obj('doorways', MATS)
    H.obj('houses', MATS)
    S.obj('canoes', MATS)
    print('  door torches', H.counts.get('torches', 0))
    print('  houses', n_h, 'street torches', n_s, 'roof lamps', n_r, 'trees', int(keep.sum()), flush=True)
    return dict(moon=(104.0, 36.0), world=(0.010, 0.013, 0.030), world_strength=0.6, haze=30.0, real=True)


# =====================================================================================================================
def angkor():
    """Angkor across its moat at night. The temple's axis is turned a little, so its gate on the far bank stands to the
    left and the temple itself straight ahead: three galleries rising in terraces and five towers like closed lotus buds,
    the middle one highest; lamps in the galleries, torches on the terraces and along the causeway. The gate: a pavilion
    of tiered roofs under its tower, galleries of columns either side, a tower at each end. Forest all round; rice fields
    to the right, and beyond them a temple of stages on a hill with its fires. Sugar palms by the moat; a long flat
    mountain far off on the left."""
    PHI = -0.22
    TY = 760.0
    at = frame(0.0, TY, PHI)
    c, s = math.cos(PHI), math.sin(PHI)
    BANK, WALL = -490.0, -470.0       # the moat's far bank and the outer wall, in the temple's frame (m back from its middle)
    EX, EY1 = 330.0, 330.0            # the enclosure: half its width, and its back
    BK = polar(0.40, 1500.0)          # the temple on the hill

    def local(X, Y):
        dY = Y - TY
        return X * c + dY * s, -X * s + dY * c

    def land_h(X, Y):
        lx, ly = local(X, Y)
        h = 3.0 + 0.6 * (nz.fbm(X / 150.0, Y / 150.0, 3) - 0.5)
        h = h + 105.0 * np.exp(-((X - BK[0]) ** 2 + (Y - BK[1]) ** 2) / (2 * 230.0 ** 2)) ** 0.8
        u = ly - BANK
        return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 5.0, u))

    def far(X, Y):
        th, r = L.bearing_dist(X, Y)
        kulen = 460.0 * L.smooth(-0.80, -0.62, th) * (1.0 - L.smooth(-0.30, -0.16, th)) * np.exp(-((r - 30000.0) / 5000.0) ** 2) \
            * (0.85 + 0.15 * nz.ridged(X / 3000.0, Y / 3000.0, 5))
        return np.maximum(far_range(X, Y, 25000.0, 60000.0, 60.0, 5000.0), kulen - curve(r) - 20.0)

    terrain(land_h, R.ground('land', (0.05, 0.05, 0.04), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.035, 0.05, 0.028),
                             grass_share=0.8, rock=None, relief=(5.0, 0.30)),
            far, R.ground('farland', (0.05, 0.055, 0.045), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.035, 0.045, 0.03),
                          grass_share=0.6, rock=('rock_face',), rock_col=(0.10, 0.10, 0.09), rock_scale=40.0, rock_var=(300.0, 0.35, 0.25), relief=(120.0, 0.30)),
            r0=200.0, r1=6000.0)
    gz = gzf(land_h)
    # grey sandstone (the temple), red-brown laterite (the outer wall)
    MATS = R.materials('ang_', stone=('large_sandstone_blocks_01', 'white_sandstone_blocks_02'), mud=('clay_block_wall',), macro=0.18)
    M = R.Builder(seed=SEED + 41, kind=R.STONE, col=(0.44, 0.40, 0.33))
    W = R.Builder(seed=SEED + 42, kind=R.MUD, col=(0.30, 0.20, 0.14))
    C = R.Plants(sc)
    # the outer wall
    K.wall_line(W, [at(-EX, EY1), at(-EX, WALL), at(EX, WALL), at(EX, EY1)], gz, 4.5, 3.0, tower_every=1e9, crenel=False, level=3.0)
    # the gate: a pavilion of tiered roofs under its tower; galleries of columns either side under long roofs; a pavilion
    # and a smaller tower at each end; torches before it
    z0 = 3.0
    L.house(M, *at(0.0, WALL), z0, 26.0, 14.0, 8.0, PHI, 0.0, roof='flat', sink=2.0, blank=True)
    L.house(M, *at(0.0, WALL), z0 + 8.0, 28.0, 16.0, 1.2, PHI, 0.0, roof='gable', roof_h=3.2, sink=0.0, blank=True)
    L.house(M, *at(0.0, WALL), z0 + 9.2, 18.0, 10.0, 3.0, PHI, 0.0, roof='gable', roof_h=2.6, sink=0.0, blank=True)
    L.house(M, *at(0.0, WALL), z0 + 12.2, 10.0, 8.0, 2.4, PHI, 0.0, roof='flat', sink=0.0, blank=True)
    K.prang(M, *at(0.0, WALL), z0 + 14.6, 4.0, 11.0)
    for sg in (-1, 1):
        cx = sg * 37.0
        K.colonnade(M, *at(cx, WALL - 3.2), z0, 48.0, 12, 0.45, 5.0, PHI)
        L.house(M, *at(cx, WALL + 1.5), z0, 48.0, 2.0, 5.0, PHI, 0.0, roof='flat', sink=2.0, blank=True)
        L.house(M, *at(cx, WALL - 0.8), z0 + 5.4, 50.0, 8.4, 0.8, PHI, 0.0, roof='gable', roof_h=2.2, sink=0.0, blank=True)
        ex = sg * 66.0
        L.house(M, *at(ex, WALL), z0, 12.0, 12.0, 7.0, PHI, 0.0, roof='flat', sink=2.0, blank=True)
        L.house(M, *at(ex, WALL), z0 + 7.0, 13.0, 13.0, 1.0, PHI, 0.0, roof='gable', roof_h=2.6, sink=0.0, blank=True)
        K.prang(M, *at(ex, WALL), z0 + 8.0, 3.2, 9.0)
    report('gate', *at(0.0, WALL), z0 + 25.6)
    for dx in (-56.0, -20.0, -7.0, 7.0, 20.0, 56.0):
        K.fire(LA, *at(dx, WALL - 9.0), 4.6, 'torch')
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
    for (dx, dy, rr, hh, bh) in ((0.0, 0.0, 7.5, 44.0, 6.0), (-24.0, -24.0, 5.2, 28.0, 4.0), (24.0, -24.0, 5.2, 28.0, 4.0),
                                 (-24.0, 24.0, 5.2, 28.0, 4.0), (24.0, 24.0, 5.2, 28.0, 4.0)):
        x, y = at(dx, dy)
        L.house(M, x, y, z, rr * 2.7, rr * 2.7, bh, PHI, 0.0, roof='flat', sink=0.0, blank=True)
        K.prang(M, x, y, z + bh, rr, hh)
    report('temple', *at(0.0, 0.0), z + 50.0)
    zz = 3.0
    for (d, h, k) in ((187.0, 3.5, 2.2), (100.0, 7.0, 1.4), (60.0, 13.0, 0.7)):
        ln = h * k
        stair(M, *at(0.0, -d / 2 - ln / 2), zz, 8.0, ln, h, PHI, rise=0.45)
        zz += h
    # the causeway from the gate to the temple, torches along both sides
    for sx in (-4.5, 4.5):
        torches_along([at(sx, WALL + 10.0), at(sx, -187.0 / 2 - 20.0)], lambda x, y: 3.0, 22.0, lift=2.2)
    # the temple on the hill: five stages, five towers, fires on top and up its stair
    bz = gz(*BK)
    yb = -0.40 + 0.5
    ab = frame(BK[0], BK[1], yb)
    top = K.stepped(M, BK[0], BK[1], bz - 2.0, [(76.0, 76.0, 3.0), (66.0, 66.0, 2.8), (56.0, 56.0, 2.8), (46.0, 46.0, 2.8), (36.0, 36.0, 2.8)], yb)
    for (dx, dy, rr, hh) in ((0.0, 0.0, 4.4, 16.0), (-11.0, -11.0, 3.0, 10.0), (11.0, -11.0, 3.0, 10.0), (-11.0, 11.0, 3.0, 10.0), (11.0, 11.0, 3.0, 10.0)):
        K.prang(M, *ab(dx, dy), top, rr, hh)
    stair(M, *ab(0.0, -46.0), bz - 2.0, 6.0, 16.0, top - bz + 2.0, yb)
    for sg in (-1, 1):
        K.fire(LA, *ab(sg * 17.0, -17.0), top + 1.5, 'brazier')
    for k in range(5):
        x, y = ab(-4.0 + 8.0 * (k % 2), -60.0 + 5.0 * k)
        K.fire(LA, x, y, gz(x, y) + 2.0 + k * 2.5, 'torch')
    report('hill temple', BK[0], BK[1], top + 16.0)
    # the forest: round crowns, tall all round, few and lower inside the enclosure and on the hill, none on the causeway,
    # the temple's ground, the wall, the hill's top, or the rice fields to the right
    rs = np.random.RandomState(7)
    n = 110000
    TX = rs.uniform(-3200.0, 3200.0, n)
    TYv = rs.uniform(200.0, 4600.0, n)
    lx, ly = local(TX, TYv)
    TZ = land_h(TX, TYv)
    th, r = L.bearing_dist(TX, TYv)
    inside = (np.abs(lx) < EX - 6.0) & (ly > WALL + 8.0) & (ly < EY1 - 6.0)
    temple = (np.abs(lx) < 135.0) & (np.abs(ly) < 125.0)
    road = (np.abs(lx) < 24.0) & (ly < 0.0)
    wall = (np.abs(lx) < EX + 10.0) & (ly < WALL + 8.0)
    fields = (th > 0.22) & (r > 450.0) & (r < 1150.0) & ~inside
    dh = np.hypot(TX - BK[0], TYv - BK[1])
    hilltop = dh < 115.0
    onhill = dh < 330.0
    ok = (ly > BANK + 4.0) & ~temple & ~road & ~wall & ~hilltop & (np.abs(th) < VIEW)
    # between the gate and the temple, and round the temple, the ground is open (lawns either side of the causeway), so
    # the temple stands clear from the far bank; elsewhere inside the wall, old trees in groves
    front = (np.abs(lx) < 265.0) & (ly < 150.0)
    p = np.where(inside, np.where(front, 0.0, 0.42 * clumpy(TX, TYv, 60.0, 0.45, 0.62)), np.where(fields, 0.004, np.where(onhill, 0.35, 0.55)))
    keep = ok & (rs.rand(n) < p)
    old = inside & ~front
    pin = [(x, y, z_) for x, y, z_, i, o, q in zip(TX[keep], TYv[keep], TZ[keep], inside[keep], onhill[keep], old[keep]) if (i or o) and not q]
    pold = [(x, y, z_) for x, y, z_, q in zip(TX[keep], TYv[keep], TZ[keep], old[keep]) if q]
    pout = [(x, y, z_) for x, y, z_, i, o in zip(TX[keep], TYv[keep], TZ[keep], inside[keep], onhill[keep]) if not (i or o)]
    forest(C, pin, hrange=(11.0, 18.0))
    forest(C, pold, hrange=(16.0, 30.0))
    forest(C, pout, hrange=(20.0, 32.0))
    # sugar palms by the moat, in clumps
    P = R.Palms(sc, seed=SEED + 43)
    for k in range(34):
        cxp = rnd.uniform(-EX - 250.0, EX + 500.0)
        if abs(cxp) < 80.0:
            continue
        for j in range(rnd.randint(1, 4)):
            x, y = at(cxp + rnd.uniform(-9.0, 9.0), rnd.uniform(BANK + 4.0, WALL - 8.0))
            if abs(math.atan2(x, y)) < VIEW:
                P.palm(rnd, x, y, gz(x, y) - 0.3, rnd.uniform(12.0, 18.0), fronds=14)
    # little lamps set afloat on the moat, drifting in loose strings, and boats with lanterns (imagined: a night of
    # offerings); placed by bearing and distance, so they are in view, on the water between the eye and the far bank
    S = R.Builder(seed=SEED + 44, kind=R.WOOD, col=(0.18, 0.12, 0.08))

    def on_moat(x, y):
        return local(np.array(x), np.array(y))[1] < BANK - 8.0 and math.hypot(x, y) > 120.0

    n_f = 0
    for k in range(9):
        th0, r0 = rnd.uniform(-0.62, 0.62), rnd.uniform(150.0, 255.0)
        for j in range(rnd.randint(6, 12)):
            x, y = polar(th0 + rnd.gauss(0.0, 0.05), r0 + rnd.gauss(0.0, 12.0))
            if on_moat(x, y):
                K.fire(LA, x, y, 0.35, 'glim', K.LAMPLIGHT)
                n_f += 1
    for k in range(7):
        x, y = polar(rnd.uniform(-0.6, 0.6), rnd.uniform(160.0, 250.0))
        if on_moat(x, y):
            lx, ly, lz = K.ship(S, x, y, rnd.uniform(7.0, 10.0), PHI + rnd.uniform(-0.4, 0.4), mast=False)
            K.fire(LA, lx, ly, 1.9, 'torch', K.LAMPLIGHT)
    # a village of wooden houses on stilts along the far bank, either side of the enclosure (imagined): steep roofs of
    # thatch, lamplight in some of their windows and doors, under palms
    HV = R.Builder(seed=SEED + 45, kind=R.WOOD, col=(0.25, 0.18, 0.12), lamps=LA,
                   open_style=R.style(storey=2.8, p_ground=0.7, g_sill=0.9, g_k=1.0, lit=0.42, door_lit=0.55, door=(5.0, 8.0), door_torch=0.15))
    HV.cur.update(pitch=R.REED, pcol=(0.21, 0.17, 0.11))
    n_v = 0
    for side, (a0, a1) in ((1, (EX + 35.0, EX + 560.0)), (-1, (-EX - 470.0, -EX - 35.0))):
        for lxv in np.arange(a0, a1, 13.0):
            for lyv in np.arange(BANK + 12.0, BANK + 150.0, 12.0):
                qx, qy = lxv + rnd.uniform(-4.0, 4.0), lyv + rnd.uniform(-5.0, 5.0)
                x, y = at(qx, qy)
                if abs(math.atan2(x, y)) > VIEW or rnd.random() > 0.62 * float(clumpy(np.array(x), np.array(y), 70.0, 0.42, 0.58)):
                    continue
                zg = gz(x, y)
                w, d = rnd.uniform(7.0, 10.5), rnd.uniform(5.0, 7.0)
                yw = PHI + rnd.uniform(-0.12, 0.12)
                HV.cur['col'] = tuple(cc * rnd.uniform(0.8, 1.15) for cc in (0.25, 0.18, 0.12))
                R.house(HV, x, y, zg + 2.2, w, d, 2.8, yw, rnd.random(), roof='gable', roof_h=d * 0.62, sink=0.0, floor=True)
                af = frame(x, y, yw)
                for (px_, py_) in ((-w / 2 + 0.4, -d / 2 + 0.4), (w / 2 - 0.4, -d / 2 + 0.4), (-w / 2 + 0.4, d / 2 - 0.4), (w / 2 - 0.4, d / 2 - 0.4)):
                    L.house(HV, *af(px_, py_), zg, 0.28, 0.28, 2.2, yw, 0.0, roof='flat', sink=0.6, blank=True)
                n_v += 1
                if rnd.random() < 0.35:
                    px2, py2 = af(rnd.uniform(-w, w), rnd.uniform(d * 0.8, d * 1.6))
                    P.palm(rnd, px2, py2, gz(px2, py2) - 0.3, rnd.uniform(11.0, 17.0), fronds=14)
    M.obj('temple', MATS)
    W.obj('wall', MATS)
    S.obj('boats', MATS)
    HV.obj('village', MATS)
    print('  trees', int(keep.sum()), 'floating lamps', n_f, 'village houses', n_v, flush=True)
    return dict(moon=(112.0, 30.0), world=(0.009, 0.013, 0.026), world_strength=0.6, haze=12.0, real=True)


# =====================================================================================================================
def minoan():
    """A Minoan palace on its hill above the sea at night (after Phaistos and Knossos): wings of pale stone on several
    levels round a great court, horns on the roofs, porticoes of red columns that narrow downwards, a broad stair; a fire
    in the court and torches at the gates; the town on the hill's lower slopes with lanes of torches, among olive groves
    and cypresses; dark hills behind, and above them the high mountain, snow on its top."""
    HX, HY = polar(0.02, 950.0)

    def shore_r(th):
        return 450.0 + 50.0 * np.sin(th * 2.6 + 0.8) + 20.0 * np.sin(th * 7.0)

    def land_h(X, Y):
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        hill = np.minimum(72.0 * np.exp(-((X - HX) ** 2 + (Y - HY) ** 2) / (2 * 210.0 ** 2)) ** 0.6, 68.0)
        hills = 230.0 * L.smooth(1500.0, 4500.0, r) * (0.45 + 0.55 * np.minimum(nz.ridged(X / 1500.0, Y / 1500.0, 6) / 0.6, 1.2))
        h = 3.0 + 10.0 * L.smooth(0.0, 900.0, u) + hill + hills + 8.0 * (nz.fbm(X / 300.0, Y / 300.0, 4) - 0.5) * L.smooth(0.0, 400.0, u)
        return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * L.smooth(0.0, 10.0, u))

    def far(X, Y):
        ida = massif(X, Y, -0.20, 19000.0, 2456.0, 9000.0, 9000.0, rough=0.45, sharp=1.25)
        ida2 = massif(X, Y, -0.38, 17000.0, 1800.0, 6000.0, 6000.0, rough=0.5, sharp=1.2)
        east = massif(X, Y, 0.34, 21000.0, 1500.0, 9000.0, 7000.0, rough=0.5, sharp=1.2)
        rng_ = far_range(X, Y, 8000.0, 40000.0, 600.0, 4000.0) + curve(np.hypot(X, Y)) + 20.0
        th, r = L.bearing_dist(X, Y)
        return np.maximum(np.maximum(ida, ida2), np.maximum(east, rng_)) - curve(r) - 20.0

    terrain(land_h, R.ground('land', (0.045, 0.048, 0.038), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.04, 0.05, 0.03),
                             grass_share=0.5, rock=('rock_face',), rock_col=(0.16, 0.15, 0.13), rock_scale=24.0, rock_var=(28.0, 0.35, 0.30), relief=(5.0, 0.30)), far,
            R.ground('ida', (0.05, 0.05, 0.055), soil=('dry_ground_01',), rock=('rock_face', 'cliff_side'), rock_col=(0.10, 0.10, 0.105),
                     rock_scale=40.0, rock_var=(300.0, 0.35, 0.25), snow_from=1650.0, macro=0.35, relief=(120.0, 0.35)), r1=6500.0,
            far_r=(6000.0, 60000.0))
    gz = gzf(land_h)
    report('mountain', *polar(-0.20, 19000.0), 2456.0 - curve(19000.0) - 20.0)
    # gypsum and limestone (the palace), red columns, the town's houses plastered
    MATS = R.materials('min_', stone=('white_sandstone_blocks_02', 'large_sandstone_blocks_01'), macro=0.14)
    WING = R.style(storey=3.6, win=(0.9, 1.2), ratio=(1.3, 1.6), space=(3.0, 3.8), p_ground=0.5, p_upper=0.85, lit=0.40, door=(9.0, 15.0),
                   door_lit=0.5)
    HOUSE = R.style(p_ground=0.15, p_upper=0.6, lit=0.26, door_lit=0.36, door_torch=0.08)
    Wg = R.Builder(seed=SEED + 51, kind=R.STONE, col=(0.64, 0.60, 0.52), open_style=WING, lamps=LA)
    Rc = R.Builder(seed=SEED + 52, kind=R.PLASTER, col=(0.46, 0.10, 0.06))
    G = R.Builder(seed=SEED + 53, kind=R.STONE, col=(0.64, 0.60, 0.52))
    H = R.Builder(seed=SEED + 54, kind=R.PLASTER, col=(0.56, 0.52, 0.45), open_style=HOUSE, lamps=LA)
    H.cur.update(roof=R.ROOF, rcol=(0.44, 0.40, 0.34), awning=0.10, jars=0.18)
    S = R.Builder(seed=SEED + 55, kind=R.WOOD, col=(0.20, 0.14, 0.09))
    # the houses (imagined): plaster painted in red ochre, yellow ochre, lime and cream, some blue; a few of bare stone
    PAINT = dict(lime=3, cream=3, ivory=1, oxblood=2.5, terracotta=2, rust=1, ochre=3, saffron=1.5, straw=1.5, peach=1, sky=1.2,
                 cobalt=0.8, turquoise=0.6)

    def paint(B, x, y, z):
        j = rnd.uniform(0.84, 1.06)
        if rnd.random() < 0.15:
            B.cur['kind'], c = R.STONE, R.paint(rnd, dict(sand=2, ivory=1, lime=1), fade=0.3)
        else:
            B.cur['kind'], c = R.PLASTER, R.paint(rnd, PAINT)
        B.cur['col'] = c
        B.cur['rcol'] = (0.46 * j, 0.40 * j, 0.32 * j)
    TR = R.Plants(sc)
    res = Reserve()
    yaw = -0.02 + 0.42
    at = frame(HX, HY, yaw)
    c, s = math.cos(yaw), math.sin(yaw)
    # wings round the court (open in the middle), stepping down the hill; horns along the roofs' edges
    tops = []
    for (dx, dy, w, d, fl) in ((-62.0, 0.0, 30.0, 110.0, 3), (62.0, 10.0, 34.0, 96.0, 3), (0.0, 62.0, 96.0, 28.0, 4), (-20.0, -58.0, 60.0, 22.0, 2),
                               (36.0, -60.0, 34.0, 20.0, 2), (-96.0, -30.0, 30.0, 40.0, 2), (92.0, -40.0, 26.0, 36.0, 2), (0.0, 104.0, 60.0, 30.0, 3)):
        x, y = at(dx, dy)
        zz = gz(x, y)
        L.house(Wg, x, y, zz, w, d, fl * 3.6 + 0.6, yaw, rnd.random(), roof='flat', sink=6.0)
        tops.append(zz + fl * 3.6 + 0.6)
        for k in range(int(w / 5.0)):
            if rnd.random() < 0.7:
                X_, Y_ = L.rot(-w / 2 + 2.5 + k * 5.0, -d / 2 + 0.6, c, s)
                L.house(G, x + X_, y + Y_, zz + fl * 3.6 + 0.6, 1.4, 0.6, 1.0, yaw, 0.0, roof='flat', sink=0.0, blank=True)
        res.add(x, y, max(w, d) * 0.6)
    report('palace', HX, HY, max(tops))
    # porticoes of red columns along the court and the west front, and a broad stair
    for (dx, dy, ln, n, ang) in ((-44.0, 0.0, 90.0, 12, math.pi / 2), (44.0, 6.0, 80.0, 10, math.pi / 2), (0.0, -78.0, 70.0, 9, 0.0)):
        x, y = at(dx, dy)
        K.colonnade(Rc, x, y, gz(x, y), ln, n, 0.55, 5.0, yaw + ang, inverse=True)
    sx, sy = at(-10.0, -96.0)
    K.wedge(G, sx, sy, gz(sx, sy) - 3.0, 22.0, 26.0, 8.0, yaw)
    # the fire in the court; torches at the gates and on the stair
    cx_, cy_ = at(0.0, 4.0)
    K.fire(LA, cx_, cy_, gz(cx_, cy_) + 1.2, 'bonfire')
    for (dx, dy) in ((-30.0, -40.0), (30.0, -40.0), (-40.0, 40.0), (40.0, 40.0), (-12.0, -82.0), (-8.0, -110.0), (14.0, -84.0), (-62.0, -60.0),
                     (62.0, -64.0), (-100.0, -54.0), (96.0, -62.0)):
        x, y = at(dx, dy)
        K.fire(LA, x, y, gz(x, y) + 3.0, 'torch')
    res.add(HX, HY, 30.0)
    # the town on the lower slopes, houses among gardens
    def dens(X, Y, Z):
        dh = np.hypot(X - HX, Y - HY)
        th, r = L.bearing_dist(X, Y)
        u = r - shore_r(th)
        return (u > 30.0) * (dh > 210.0) * 0.34 * np.exp(-np.maximum(dh - 220.0, 0.0) / 380.0) \
            * np.clip(0.6 + 0.9 * (nz.fbm(X / 160.0, Y / 160.0, 3) - 0.3), 0.2, 1.0)
    houses = []
    n_h = town(H, land_h, dens, (HX - 1200.0, HX + 1200.0, 380.0, HY + 1000.0), 11.0, floors=(1, 2), reserve=res, seed=51, upper=0.3, yaw_jit=0.7,
               keep=houses, paint=paint)
    n_r = roof_lamps(houses, 0.02, 52)
    # lanes of torches down the hill, on the side towards the sea
    for a in (-1.2, -0.6, 0.0, 0.6, 1.2):
        pts = []
        for t in np.linspace(0.0, 1.0, 40):
            rr = 200.0 + 450.0 * t
            aa = a + 0.25 * math.sin(t * 5.0)
            pts.append((HX + rr * math.sin(aa), HY - rr * math.cos(aa)))
        torches_along(pts, gz, 30.0, lift=2.6, jitter=0.4)
    # a small harbour: boats with lanterns
    for k in range(7):
        th = rnd.uniform(-0.4, 0.4)
        x, y = polar(th, float(shore_r(np.array(th))) * rnd.uniform(0.6, 0.9))
        lx, ly, lz = K.ship(S, x, y, rnd.uniform(10.0, 16.0), rnd.uniform(0, math.pi))
        K.fire(LA, lx, ly, lz, 'torch', K.LAMPLIGHT)
    # olive groves and cypresses
    def olive_d(X, Y, Z):
        th, r = L.bearing_dist(X, Y)
        return (r - shore_r(th) > 20.0) * (np.hypot(X - HX, Y - HY) > 170.0) * 0.38 * clumpy(X, Y, 260.0, 0.45, 0.62)
    ol = scatter(land_h, olive_d, (-3000.0, 3000.0, 380.0, 4200.0), 90000, seed=9, reserve=res)
    for (x, y, z) in ol:
        # olives: low, wide, grey-green (scanned shrubs and small trees, drawn out wide)
        TR.place(rnd.choice(('bush1', 'bush2', 'bush3', 'tree1', 'tree3')), x, y, z - 0.3, rnd.uniform(4.0, 7.0), rnd.uniform(0, 2 * math.pi),
                 rnd.uniform(0.0, 0.08), squash=rnd.uniform(1.1, 1.4))
    cy = scatter(land_h, lambda X, Y, Z: (np.hypot(X, Y) - shore_r(np.arctan2(X, Y)) > 20.0) * (np.hypot(X - HX, Y - HY) > 170.0) * 0.03,
                 (-3000.0, 3000.0, 380.0, 4200.0), 90000, seed=10, reserve=res)
    for (x, y, z) in cy:
        # cypresses: a scanned fir drawn in to a column
        TR.place('fir', x, y, z - 0.3, rnd.uniform(10.0, 17.0), rnd.uniform(0, 2 * math.pi), 0.0, squash=rnd.uniform(0.26, 0.34))
    Wg.obj('palace', MATS)
    Rc.obj('columns', MATS)
    G.obj('stone', MATS)
    H.obj('houses', MATS)
    S.obj('boats', MATS)
    print('  door torches', H.counts.get('torches', 0))
    print('  houses', n_h, 'roof lamps', n_r, 'olives', len(ol), 'cypresses', len(cy), flush=True)
    return dict(moon=(106.0, 30.0), world=(0.010, 0.013, 0.030), world_strength=0.6, haze=25.0, real=True)


# =====================================================================================================================
SCENES = dict(alexandria=alexandria, thebes=thebes, babylon=babylon, tenochtitlan=tenochtitlan, angkor=angkor, minoan=minoan)
TITLES = dict(alexandria='Alexandria', thebes='Thebes', babylon='Babylon', tenochtitlan='Tenochtitlan', angkor='Angkor',
              minoan='A Minoan town')
print(SCENE, flush=True)
if MODE == 'export':
    import land_explore as X
    X.install(L, K, R, globals())
info = SCENES[SCENE]()
if MODE == 'export':
    X.write(OUT, SCENE, info, LA.items, title=TITLES[SCENE])
    sys.exit(0)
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
ch = (R.render_all if info.get('real') else L.render_all)(sc, OUT, moon, bg, info.get('world_strength', 1.0), LA, SPP)
json.dump(dict(scene=SCENE, haze_km=info.get('haze', 9.0), moon_colour=(0.76, 0.82, 1.0)), open(os.path.join(OUT, 'info.json'), 'w'))
if not L.CROP:
    lights = L.halos(ch)
    prefix = os.path.join(OUT, 'land_' + SCENE)
    n = L.save_channels(ch, lights, prefix)
    # how far the air hides this scene's land, for the Quiet Screen (and the preview) to use
    meta_path = prefix + '_meta.json'
    if os.path.exists(meta_path):
        meta = json.load(open(meta_path))
        meta['haze_km'] = info.get('haze', 9.0)
        json.dump(meta, open(meta_path, 'w'))
    print('wrote', prefix + '_*', n, flush=True)
for k in ('S', 'Gr', 'Er', 'D'):
    a = ch[k][ch['A'] > 0.5]
    if a.size:
        print(k, 'p50 %.4f p99 %.4f p999 %.4f max %.3f' % (np.percentile(a, 50), np.percentile(a, 99), np.percentile(a, 99.9), a.max()))
