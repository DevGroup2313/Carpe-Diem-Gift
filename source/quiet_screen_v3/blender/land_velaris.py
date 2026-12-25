"""Velaris made anew (in preparation): the city of starlight, from the books' broad picture and the mood of the pictures its owner sent
(21 December 2026: "I want you to use these pictures as inspiration for Velaris/ The Starlit City"). An original design: no building,
mountain or view of any picture is copied. land_city.py, today's city, is left as it is.

What is new over land_city.py: the river winds, and its valley climbs with it, both banks lit, back to the foot of one sharp peak of
rock and snow; falls come down the cliffs; over the river, in the middle of the view, a palace of spires and teal domes, and teal domes on the
palace of the cliff too, with lilac gardens on its terraces; arcades lit from within along the quays; more bridges; and the light
itself: a city of warm gold, with few silver lamps and no colours but its people's painted houses.

usage: python land_velaris.py OUT_DIR [draft|test|final|check|export]      (Blender 5.3 as a Python module: pip install bpy)
(export: the city for the explorer to walk through, OUT_DIR/explore_city.json: see land_explore.py)
the scans: tools/fetch_assets.sh, into LAND_ASSETS (by default ./assets beside this file)
writes OUT_DIR/land_velaris_light.jpg, OUT_DIR/land_velaris_grey.jpg and OUT_DIR/land_velaris_meta.json, and the renders (.exr)
"""
import sys, os, math, random, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L
import land_kit as K
import land_real as LR
from scipy.spatial import cKDTree

LR.install()

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_city'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'final'
SPP = dict(draft=dict(moon=16, glow=32, emit=8, depth=2), test=dict(moon=40, glow=64, emit=16, depth=4),
           final=dict(moon=96, glow=160, emit=32, depth=8)).get(MODE, dict(moon=16, glow=32, emit=8, depth=2))
if MODE == 'export':
    # the city for the explorer to walk through (land_explore.py): built with recorders in place of the Blender objects
    import land_explore as X
    X.install(L, K, LR, globals())
rnd = random.Random(1789)
nz = L.Noise(77)
nz2 = L.Noise(1312)

sc = L.reset()
L.setup_camera(sc)

TH_R = 0.045         # the river's mouth, a little right of straight ahead (radians)
PEAK = (0.305, 9800.0, 1610.0)   # the peak at the valley's head: its bearing, its distance and its height (m)
CLIFF = (-0.300, -0.185)   # the cliff of the palace, by bearing
CLIFF_R = 2000.0           # and its distance (m)
QUAY = 3.4                 # the quays and the river walks, over the water (m)

SP_TH, SP_R = -0.070, 1480.0   # the palace of spires, on a spur over the river's left bank, in the middle of the view
SP_X, SP_Y = SP_R * math.sin(SP_TH), SP_R * math.cos(SP_TH)
ARC_L, ARC_R = (-0.150, -0.022), (0.112, 0.240)   # the arcades along the quays, by bearing

WARM = (1.0, 0.60, 0.30)       # old lamps, candles
WARM2 = (1.0, 0.72, 0.46)      # warm white
SILVER = (0.76, 0.85, 1.0)     # the silver lights


def g(th, c, w):
    return np.exp(-((th - c) / w) ** 2)


def shore_r(th):
    return 950.0 + 90.0 * np.sin(th * 3.1 + 0.5) + 40.0 * np.sin(th * 7.3 + 1.9)


def river_x(Y):
    """the river's middle line: it winds more widely the farther up the valley"""
    bend = TH_R + (PEAK[0] - TH_R) * L.smooth(900.0, 4600.0, Y)          # from the mouth, round to the right, to the foot of the peak
    return Y * np.tan(bend) + (60.0 + 0.058 * np.maximum(Y - 950.0, 0.0)) * np.sin((Y - 950.0) / 470.0) * L.smooth(950.0, 1600.0, Y)


def river_w(Y):
    return 52.0 - 8.0 * L.smooth(950.0, 1700.0, Y) + 26.0 * L.smooth(1900.0, 3300.0, Y)


def climb(r):
    """how far the valley's floor has risen, at each distance: the river comes down it to the bay"""
    return 330.0 * L.smooth(1450.0, 6400.0, r) ** 1.05


def water(r):
    """the river's level, at each distance: the bay's own near its mouth; up the valley, brim-full between its walls"""
    return climb(r) + (QUAY - 0.8) * L.smooth(1550.0, 2100.0, r)


def cliff_mask(th):
    return L.smooth(CLIFF[0] - 0.035, CLIFF[0], th) * (1.0 - L.smooth(CLIFF[1], CLIFF[1] + 0.035, th))


# the cliff's sheer part rises in tiers: (its height, how far back its foot is from the cliff's line), in metres
CLIFF_TIERS = ((52.0, -16.0), (40.0, -9.0), (50.0, -2.0), (44.0, 5.0), (34.0, 12.0))
TH_P = 0.5 * (CLIFF[0] + CLIFF[1])     # the palace's bearing, in the middle of the cliff


def cliff_line(th):
    """the cliff's line, the distance of its foot at each bearing: in bays and buttresses tens of metres deep, but straight
    where the palace stands against it"""
    calm = 1.0 - np.exp(-((th - TH_P) / 0.045) ** 2)
    return CLIFF_R + 52.0 * calm * (nz2.fbm(th * 15.0 + 7.0, 0.3, 3) - 0.5) + 16.0 * (nz2.fbm(th * 40.0 + 3.0, 0.5, 3) - 0.5)


def cliff_face(th, r, fr):
    """the cliff's sheer part (its height over the shelf at its foot): tier over tier, each a sheer rise and then a narrow
    ledge, the foot of each ribbed and fissured along the face (buttresses, gullies), and chimneys cleft through them all,
    so that no part of it is one plane"""
    shp = np.shape(r)
    th, r, fr = (np.broadcast_to(np.asarray(a, np.float64), shp).ravel() for a in (th, r, fr))
    out = np.zeros(r.shape)
    sel = np.nonzero(cliff_mask(th) > 0.0)[0]
    if len(sel):
        t, rr, f = th[sel], r[sel], fr[sel]
        cleft = 18.0 * L.smooth(0.62, 0.90, nz2.ridged(t * 33.0 + 9.1, 2.0, 3))
        face = np.zeros(len(sel))
        for k, (hk, ok) in enumerate(CLIFF_TIERS):
            rib = 12.0 * (nz.ridged(t * 52.0 + 4.7 * k, 0.37 * k + 0.2, 4) - 0.3) + 4.0 * (nz2.fbm(t * 190.0 + 1.9 * k, 1.3, 3) - 0.5)
            hj = hk * (0.80 + 0.40 * nz2.fbm(t * 23.0 + 2.3 * k, 0.8, 2))
            e = f + ok + rib + cleft
            face += hj * L.smooth(e - 1.6, e + 1.6, rr)
        out[sel] = face
    return out.reshape(shp)


def land_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    u = r - shore_r(th)
    plain = QUAY + 8.6 * L.smooth(30.0, 450.0, u)
    # the slopes the city climbs, either side of the river
    skirts = (100.0 * g(th, -0.24, 0.15) * L.smooth(1050.0, 1850.0, r) + 34.0 * g(th, -0.075, 0.05) * L.smooth(1100.0, 1420.0, r)
              + 95.0 * g(th, 0.62, 0.11) * L.smooth(1050.0, 1950.0, r))
    # the mountains that ring the city: the high one on the left, with its cliff; a long ridge on the right
    left = (480.0 * g(th, -0.36, 0.12) ** 0.6 + 235.0 * g(th, -0.22, 0.10) + 205.0 * g(th, -0.50, 0.10)) * L.smooth(1350.0, 2900.0, r) ** 0.9
    cm = cliff_mask(th)
    # the cliff: its foot a shelf, then a sheer face in tiers (its line not quite straight), and over its top the
    # mountain again
    fr = cliff_line(th)
    cliff = 140.0 * L.smooth(1450.0, fr - 50.0, r) + cliff_face(th, r, fr)
    above = L.smooth(fr + 10.0, fr + 140.0, r)
    cliff = cliff * (1.0 - above) + np.maximum(cliff, left + 120.0 * L.smooth(fr, fr + 900.0, r)) * above
    left = left * (1.0 - cm) + cliff * cm
    right = 500.0 * g(th, 0.68, 0.15) ** 0.7 * L.smooth(1500.0, 3300.0, r) ** 1.3
    back = 60.0 * L.smooth(1600.0, 5200.0, r) * (0.6 + 0.4 * nz.fbm(X / 900.0, Y / 900.0, 3))
    h = plain + skirts + left + right + back
    # spurs and ravines down the mountains (over the cliff's top too), and the ground's small roughness
    steep = L.smooth(60.0, 220.0, h)
    rav = nz2.ridged(th * 26.0, r / 520.0, 5) - 0.45
    rw = 1.0 - cm * (1.0 - L.smooth(fr + 40.0, fr + 320.0, r))
    h = h + (95.0 * rav * steep * rw + 26.0 * (nz.fbm(X / 260.0, Y / 260.0, 4) - 0.5)) * L.smooth(0.0, 300.0, u)
    # the river: a broad low valley, and in it the river's channel between its walls
    dx = X - river_x(Y)
    rx = dx / (river_w(Y) + 0.155 * np.maximum(Y - 900.0, 0.0))
    valley = np.exp(-rx * rx)
    fl = QUAY + climb(r)
    # crags on the right, where the falls come down: a step in the mountain's side
    crag = L.smooth(0.47, 0.51, th) * (1.0 - L.smooth(0.72, 0.78, th))
    line = 2280.0 + 90.0 * (nz2.fbm(th * 17.0 + 2.0, 0.7, 3) - 0.5)
    h = h + 135.0 * crag * L.smooth(line - 7.0, line + 7.0, r)
    h = h * (1.0 - 0.93 * valley) + fl * valley
    h = np.maximum(h, QUAY + climb(r) * L.smooth(0.0, 1.0, np.exp(-rx * rx * 0.25)))
    h = np.where(np.abs(dx) < river_w(Y), water(r) - 4.0, h)
    ramp = L.smooth(0.0, 9.0, u)
    return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * ramp)


def mount_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    side = 0.40 + 0.60 * L.smooth(0.05, 0.56, np.abs(th - 0.02))
    rg = nz.ridged(X / 2600.0 + 3.1, Y / 2600.0 + 1.7, 7)
    gul = nz2.ridged(X / 650.0 + 9.0, Y / 650.0 + 4.0, 4)
    # the high peaks: massifs of ridges and gullies, not domes
    peaks = (1100.0 * g(th, -0.55, 0.08) * np.exp(-((r - 11500.0) / 2200.0) ** 2)
             + 1200.0 * g(th, 0.60, 0.08) * np.exp(-((r - 12500.0) / 2400.0) ** 2)
             + 800.0 * g(th, 0.10, 0.05) * np.exp(-((r - 15500.0) / 2500.0) ** 2))
    peaks = peaks * (0.50 + 1.0 * nz2.ridged(X / 1700.0 + 7.7, Y / 1700.0 + 2.2, 6))
    h = (240.0 + 1450.0 * rg * side + 150.0 * gul * side + peaks) * L.smooth(4200.0, 8000.0, r)
    # the peak at the valley's head: a horn of four ridges, its faces hollow and steep to the top, a shoulder on its left
    cx, cy = PEAK[1] * math.sin(PEAK[0]), PEAK[1] * math.cos(PEAK[0])
    dx, dy = X - cx, Y - cy
    wob = 150.0 * (nz.fbm(X / 900.0 + 3.0, Y / 900.0, 4) - 0.5)
    u, v = np.abs(dx * 0.80 + dy * 0.60 + wob) / np.where(dx < 0.0, 2150.0, 1650.0), np.abs(-dx * 0.60 + dy * 0.80 - wob) / 2050.0
    d = 0.74 * np.maximum(u, v) + 0.44 * np.minimum(u, v)
    crease = nz2.ridged(X / 620.0 + 1.3, Y / 620.0 + 8.1, 5) - 0.42
    horn = PEAK[2] * np.maximum(1.0 - d, 0.0) ** 1.38 * (1.0 + 0.34 * crease * L.smooth(0.03, 0.30, d))
    ds = np.hypot(dx + 1650.0, dy + 200.0) / 1900.0
    horn = np.maximum(horn, 760.0 * np.maximum(1.0 - ds, 0.0) ** 1.2 * (1.0 + 0.42 * crease))
    return np.maximum(h, horn + 90.0 * rg) - 30.0


def city_field(X, Y):
    """how thickly the city is built at each place (0..1), and what is known of the place on the way"""
    TH, RR = L.bearing_dist(X, Y)
    U = RR - shore_r(TH)
    Z = land_h(X, Y)
    dxr = np.abs(X - river_x(Y)) - river_w(Y)
    TJ = TH + 0.07 * (nz.fbm(X / 300.0 + 5.0, Y / 300.0, 3) - 0.5)
    mask = L.smooth(-0.62, -0.48, TJ) * (1.0 - L.smooth(0.54, 0.66, TJ))
    near_river = np.exp(-np.maximum(dxr, 0.0) / (380.0 + 0.11 * np.maximum(Y - 1500.0, 0.0)))
    near_bay = np.exp(-np.maximum(U - 30.0, 0.0) / 420.0)
    Zr = Z - climb(RR)
    dens = np.clip(0.25 + 0.75 * np.maximum(near_river, 0.62 * near_bay), 0.0, 1.0) * np.exp(-np.maximum(Zr - 25.0, 0.0) / 150.0) * mask
    dens *= 1.0 - 0.55 * L.smooth(2300.0, 3600.0, RR)
    dens *= np.clip(0.50 + 1.1 * (nz2.fbm(X / 260.0, Y / 260.0, 3) - 0.2), 0.0, 1.0)
    dens *= 1.0 - cliff_mask(TH) * L.smooth(1700.0, 1950.0, RR)
    dens *= (Zr < 270.0) & (U > 6.0) & (dxr > 3.0) & (RR < 4300.0)
    # the ground of the palace of spires, and of the arcades on the quays: their own
    dens *= np.hypot(X - SP_X, Y - SP_Y) > 78.0
    dens *= ~((U < 40.0) & (((TH > ARC_L[0]) & (TH < ARC_L[1])) | ((TH > ARC_R[0]) & (TH < ARC_R[1]))))
    return dens, TH, RR, U, Z, dxr, near_river, near_bay


def urban(X, Y):
    d = city_field(X, Y)[0]
    return np.clip(d * 2.2, 0.0, 1.0)


# ---------- materials: surfaces from photo scans (land_real) ----------
RAINBOW = [(1.0, 0.42, 0.55), (0.72, 0.46, 1.0), (0.34, 0.84, 0.86), (1.0, 0.80, 0.34), (1.0, 0.54, 0.34), (0.46, 0.64, 1.0),
           (0.96, 0.50, 0.86), (0.56, 0.92, 0.56)]
# the houses' walls: painted plaster in the warm colours of an old southern town (lime, cream, the ochres and earths,
# peach and rose), now and then a blue or a green; in the Rainbow, the brightest paints; roofs of clay tile, some slate
TOWN = dict(cream=4, ivory=3, sand=3, lime=3, ochre=3, straw=2, peach=3, apricot=2, salmon=2, rose=2, terracotta=2, sienna=1,
            coral=1, sky=1.0, sage=1.0, teal=0.6, lilac=0.5)
BRIGHT = dict(pink=2, raspberry=1.5, rose=1, lilac=1.5, violet=1, turquoise=1.5, teal=1.5, sky=1, cobalt=1, saffron=1.5, straw=1,
              coral=1.5, apricot=1, sage=1, mustard=1)
ROOFS = [LR.srgb(0.62, 0.36, 0.26), LR.srgb(0.58, 0.40, 0.30), LR.srgb(0.52, 0.30, 0.22), LR.srgb(0.66, 0.42, 0.30),
         LR.srgb(0.56, 0.34, 0.25), LR.srgb(0.34, 0.33, 0.35)]


def loggia_mat(name, colour, E=1.3, share=0.62):
    """the inner walls of the palace's arcades: lit warm from within, bay by bay (most bays lit)"""
    m = L.new_mat(name)
    try:
        m.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    bid = N.n('ShaderNodeAttribute', attribute_name='bid').outputs['Factor']
    lit = N.math('LESS_THAN', bid, share)
    e = N.n('ShaderNodeEmission')
    e.inputs['Color'].default_value = (1.0, 0.64, 0.34, 1.0)
    N.link(L.eye_only(N, N.math('MULTIPLY', N.math('MULTIPLY', lit, N.math('ADD', 0.5, N.math('MULTIPLY', bid, 0.8))), N.math('MULTIPLY', fw, E))), e.inputs['Strength'])
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = colour
    b.inputs['Roughness'].default_value = 0.85
    a = N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0])
    N.link(a.outputs[0], N.out.inputs['Surface'])
    return m


# the ground: soil and grass in the valley, paving where the city is (the point attribute urb), rock on the steep
# faces, snow up high; the mountains the same, their rock larger, with ribs and gullies too small for their mesh
M_LAND = LR.ground('land', (0.060, 0.058, 0.050), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.036, 0.046, 0.030),
                   grass_share=0.65, rock=('rock_face',), rock_col=(0.21, 0.20, 0.19), rock_scale=24.0, rock_var=(24.0, 0.55, 0.45),
                   snow_from=400.0, blend=('urb', (0.19, 0.18, 0.16), ('large_sandstone_blocks_01',)), relief=(5.0, 0.30))
M_MOUNT = LR.ground('mount', (0.052, 0.053, 0.058), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.032, 0.040, 0.030),
                    grass_share=0.45, rock=('rock_face', 'cliff_side'), rock_col=(0.12, 0.12, 0.125), rock_scale=30.0,
                    rock_var=(300.0, 0.35, 0.25), snow_from=250.0, snow_slope=(1.25, 2.05), snow_col=(0.86, 0.89, 0.95),
                    macro=0.35, relief=(60.0, 0.45))
M_LOGGIA = loggia_mat('loggia', (0.50, 0.47, 0.42, 1.0))
MATS = LR.materials('vel_', stone=('white_sandstone_blocks_02', 'large_sandstone_blocks_01', 'seaworn_sandstone_brick'))
LEAD = (0.085, 0.095, 0.10)     # domes and spires: old lead and copper, dark

# the windows: mostly dark; a lamp within some (warm, a few silver); shops and taverns open on the quays; in the
# Rainbow the windows glow in many colours; the palace's tall windows, many lit
GLOWS = (WARM,) * 5 + (WARM2,) * 4 + ((1.0, 0.52, 0.22),) * 3
HOUSE = LR.style(storey=3.0, win=(0.75, 1.05), ratio=(1.55, 1.95), space=(2.5, 3.4), p_ground=0.45, p_upper=0.85, door=(8.0, 14.0),
                 lit=0.27, shut=0.26, E=1.4, g_sill=0.95, g_k=0.95, door_lit=0.10, shutter=(0.15, 0.13, 0.11), lamps=GLOWS)
SHOP = dict(HOUSE, shopfront=True, shop_lit=0.85)
RAIN = dict(HOUSE, lit=0.32)
PALACE = LR.style(storey=7.6, win=(1.5, 1.9), ratio=(2.3, 2.8), space=(4.0, 4.8), p_ground=0.95, p_upper=0.95, door=(1e9, 1e9),
                  lit=0.55, shut=0.0, E=1.6, g_sill=0.6, g_k=1.0, depth=0.6, lamps=(WARM, WARM2, WARM2))


def lead(B, fn):
    """build a dome or a spire in lead (then back to the builder's own surface)"""
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur['kind'], B.cur['col'] = LR.TILES, LEAD
    fn()
    B.cur['kind'], B.cur['col'] = k0, c0


TEAL = (0.045, 0.200, 0.215)    # the palaces' domes and spires: copper gone teal


def teal(B, fn):
    """build a dome in teal copper (then back to the builder's own surface)"""
    k0, c0 = B.cur['kind'], B.cur['col']
    B.cur['kind'], B.cur['col'] = LR.TILES, TEAL
    fn()
    B.cur['kind'], B.cur['col'] = k0, c0


def gz(x, y):
    return float(land_h(np.array(x), np.array(y)))


def faces_downhill(x, y, th):
    """the bearing a house turns to (yaw): its face down the slope; on the flat, towards the water"""
    e = 2.0
    gx = (gz(x + e, y) - gz(x - e, y)) / (2 * e)
    gy = (gz(x, y + e) - gz(x, y - e)) / (2 * e)
    gl = math.hypot(gx, gy)
    base = -th
    if gl < 0.05:
        return base
    down = math.atan2(-gx / gl, gy / gl)
    t = min(1.0, (gl - 0.05) / 0.25)
    # never turned more than 70 degrees from the eye
    d = (down - base + math.pi) % (2 * math.pi) - math.pi
    d = max(-1.2, min(1.2, d))
    return base + d * t


# the palace: on a great stone platform against the foot of the cliff, its floor some 50 m over the ground, its
# arcades and its hall set into the rock face
th_p = 0.5 * (CLIFF[0] + CLIFF[1])
H0 = float(land_h(np.array((CLIFF_R - 60.0) * math.sin(th_p)), np.array((CLIFF_R - 60.0) * math.cos(th_p))))
Z1 = float(round(H0 + 52.0))


def face_r(th, z):
    """how far the cliff's face is, at bearing th and height z"""
    rs = np.arange(1700.0, 2400.0, 0.5)
    hs = land_h(rs * math.sin(th), rs * math.cos(th))
    return float(rs[int(np.argmax(hs >= z))])


R_BACK = face_r(th_p, Z1 + 14.0)
print('palace floor', Z1, 'ground before the cliff', round(H0), 'face at', R_BACK, flush=True)

# ---------- the land ----------
print('land', flush=True)
# the land's points: closer together near the eye; much closer at the cliff (every half metre through its tiers, and
# along it every 0.8 m), so that its rises are sheer and its ledges narrow
TH_D, R_D = (CLIFF[0] - 0.045, CLIFF[1] + 0.045), (CLIFF_R - 60.0, CLIFF_R + 80.0)
ths = np.linspace(-0.90, 0.90, 1500)
ths = np.unique(np.concatenate([ths[(ths < TH_D[0]) | (ths > TH_D[1])], np.arange(TH_D[0], TH_D[1], 0.0004)]))
rs = 650.0 + (6000.0 - 650.0) * np.linspace(0.0, 1.0, 520) ** 1.6
rs = np.unique(np.concatenate([rs[(rs < R_D[0]) | (rs > R_D[1])], np.arange(R_D[0], R_D[1], 0.5)]))
print('  land points %d x %d' % (len(ths), len(rs)), flush=True)
L.polar_terrain('land', 0, 0, 0, 0, 0, 0, land_h, M_LAND, attrs={'urb': urban}, ths=ths, rs=rs)
L.polar_terrain('mountains', -0.92, 0.92, 2200, 4300.0, 24000.0, 520, mount_h, M_MOUNT, rpow=1.25)

LA = L.Lamps()


def lamp(x, y, z, kind, colour=None):
    """the lamps of the city, by kind: (power, bulb size, bulb brightness)"""
    p, br, be = dict(street=(70.0, 0.20, 55.0), stair=(45.0, 0.18, 50.0), quay=(95.0, 0.26, 60.0), walk=(80.0, 0.24, 60.0),
                     bridge=(55.0, 0.22, 60.0), arch=(160.0, 0.0, 0.0), lantern=(30.0, 0.20, 50.0), up=(420.0, 0.0, 0.0),
                     inner=(90.0, 0.0, 0.0), boat=(0.0, 0.30, 30.0))[kind]
    if colour is None:
        r = rnd.random()
        colour = WARM if r < 0.58 else (WARM2 if r < 0.96 else SILVER)
    if br > 0:
        LA.add(x, y, z, p, colour, bulb_r=br, bulb_e=be)
    else:
        LA.add(x, y, z, p, colour, bulb_r=0.0, bulb_e=0.0)


# ---------- the lanes: one along each terrace, a lamp every 25 to 35 m where the houses are; stairs between ----------
print('lanes', flush=True)
th_g = np.linspace(-0.66, 0.70, 2900)
r_g = np.linspace(960.0, 3300.0, 1000)
TG, RG = np.meshgrid(th_g, r_g)
XG, YG = RG * np.sin(TG), RG * np.cos(TG)
HG = land_h(XG, YG)
DG = city_field(XG, YG)[0]
cols = np.arange(len(th_g))
n_lane = 0
for k in range(1, 23):
    z = 12.0 * k + 0.95
    above = HG >= z
    i = np.argmax(above, axis=0)
    ok = above.any(axis=0) & (i > 0)
    i0 = np.maximum(i - 1, 0)
    h0 = HG[i0, cols]
    h1 = HG[i, cols]
    t = np.clip((z - h0) / np.maximum(h1 - h0, 1e-3), 0.0, 1.0)
    rr = r_g[i0] + (r_g[i] - r_g[i0]) * t
    xx, yy = rr * np.sin(th_g), rr * np.cos(th_g)
    dd = DG[i, cols]
    acc, nxt, prev = 0.0, rnd.uniform(5.0, 30.0), None
    for j in range(len(th_g)):
        if not ok[j]:
            prev = None
            continue
        if prev is not None:
            seg = math.hypot(xx[j] - prev[0], yy[j] - prev[1])
            acc = 0.0 if seg > 15.0 else acc + seg
        prev = (xx[j], yy[j])
        if acc >= nxt:
            acc, nxt = 0.0, rnd.uniform(25.0, 35.0)
            if dd[j] > 0.14 and rnd.random() < 0.88:
                lamp(xx[j], yy[j], z + 4.2, 'street')
                n_lane += 1
n_stair = 0
ths = -0.60
while ths < 0.64:
    ths += rnd.uniform(0.035, 0.06)
    rr = float(shore_r(np.array(ths))) + 12.0
    zl = -99.0
    k = 0
    while rr < 3200.0:
        x, y = rr * math.sin(ths), rr * math.cos(ths)
        f = city_field(np.array(x), np.array(y))
        z = float(f[4])
        if float(f[0]) < 0.10 or z > 268.0:
            if k > 0:
                break
            rr += 6.0
            continue
        if z - zl > 7.0:
            off = 3.5 * math.sin(k * 1.3)
            lamp(x + off * math.cos(ths), y - off * math.sin(ths), z + 3.8, 'stair')
            zl = z
            k += 1
            n_stair += 1
        rr += 3.0
print('  lane lamps', n_lane, 'stair lamps', n_stair, flush=True)

# ---------- the quays and the river walks: lamps, and trees between them ----------
quay_trees = []
th = -0.60
while th < 0.66:
    t2 = th + rnd.uniform(-0.003, 0.003)
    r = float(shore_r(np.array(t2))) + 5.0
    x, y = r * math.sin(t2), r * math.cos(t2)
    if abs(x - float(river_x(np.array(y)))) > float(river_w(np.array(y))) + 4.0 and rnd.random() < 0.88:
        lamp(x, y, QUAY + 4.6, 'quay')
        rt = r + 6.0
        tt = t2 + 0.006
        quay_trees.append((rt * math.sin(tt), rt * math.cos(tt)))
    th += 0.0125 * rnd.uniform(0.85, 1.15)
for side in (-1, 1):
    yy = 975.0
    while yy < 5400.0:
        x = float(river_x(np.array(yy))) + side * (float(river_w(np.array(yy))) + 4.0)
        zc = float(climb(np.hypot(x, yy)))
        if rnd.random() < 0.90:
            lamp(x, yy, QUAY + zc + 4.4, 'walk')
            if yy < 2600.0:
                quay_trees.append((x + side * 6.0, yy + 9.0))
        yy += (22.0 + 0.008 * max(yy - 2000.0, 0.0)) * rnd.uniform(0.85, 1.15)

# ---------- the walls of the quays and of the river ----------
QW = LR.Builder(seed=44, kind=LR.STONE, col=(0.40, 0.33, 0.25))
ths = np.linspace(-0.62, 0.68, 900)
pts = []
for t2 in ths:
    r = float(shore_r(np.array(t2)))
    x, y = r * math.sin(t2), r * math.cos(t2)
    pts.append((x, y, abs(x - float(river_x(np.array(y)))) < float(river_w(np.array(y))) - 1.0))


def wall_strip(B, line, z0, z1):
    """a wall along a line of (x, y) points, from z0 up to z1, with its top"""
    v = []
    f = []
    for k, (x, y) in enumerate(line):
        v += [(x, y, z0), (x, y, z1)]
        if k:
            a = 2 * (k - 1)
            f.append([a, a + 2, a + 3, a + 1])
    if f:
        B.add(v, f, None, 0.0)


run = []
for (x, y, inr) in pts:
    if inr:
        if len(run) > 1:
            wall_strip(QW, run, -3.0, QUAY + 0.35)
        run = []
    else:
        run.append((x, y))
if len(run) > 1:
    wall_strip(QW, run, -3.0, QUAY + 0.35)
for side in (-1, 1):
    line = []
    for yy in np.arange(930.0, 5400.0, 6.0):
        line.append((float(river_x(np.array(yy))) + side * float(river_w(np.array(yy))), yy))
    v, f = [], []
    for k, (x, y) in enumerate(line):
        zc = float(climb(math.hypot(x, y)))
        v += [(x, y, zc - 3.0), (x, y, zc + QUAY + 0.35)]
        if k:
            a = 2 * (k - 1)
            f.append([a, a + 2, a + 3, a + 1])
    QW.add(v, f, None, 0.0)
QW.obj('quays', MATS)

# ---------- the river's own water, where it comes down the valley above the bay's level: dark, still enough to mirror the lamps ----------
M_RIVER = L.new_mat('river')
_N = L.Nodes(M_RIVER)
_b = _N.n('ShaderNodeBsdfPrincipled')
_b.inputs['Base Color'].default_value = (0.010, 0.016, 0.026, 1.0)
_b.inputs['Roughness'].default_value = 0.10
_fw, _fc = L.switches(_N)
_geo = _N.n('ShaderNodeNewGeometry')
_u = _N.n('ShaderNodeAttribute', attribute_name='across').outputs['Factor']
_w = _N.n('ShaderNodeTexNoise', _N.vmath('MULTIPLY', _geo.outputs['Position'], (1.0 / 30.0, 1.0 / 95.0, 1.0)), None, 1.0, 4.0, 0.6).outputs['Factor']
_mid = _N.math('SUBTRACT', 1.0, _N.math('POWER', _N.math('ABSOLUTE', _u), 2.5))
_g = _N.math('MULTIPLY', _N.math('ADD', 0.35, _N.math('MULTIPLY', _mid, 0.65)), _N.math('ADD', 0.45, _N.math('MULTIPLY', _w, 1.1)))
_st = _N.n('ShaderNodeTexNoise', _N.vmath('MULTIPLY', _geo.outputs['Position'], (1.0 / 3.4, 1.0 / 11.0, 1.0)), None, 1.0, 1.0, 0.5).outputs['Factor']
_stars = _N.math('MULTIPLY', LR.smoothstep(_N, _st, 0.74, 0.80), 6.0)
_e = _N.n('ShaderNodeEmission')
_e.inputs['Color'].default_value = (0.20, 0.46, 1.0, 1.0)
_N.link(L.eye_only(_N, _N.math('MULTIPLY', _N.math('MULTIPLY', _N.math('ADD', _g, _stars), 0.105), _fc)), _e.inputs['Strength'])
_N.link(_N.n('ShaderNodeAddShader', _b.outputs[0], _e.outputs[0]).outputs[0], _N.out.inputs['Surface'])
RV, RF, RU = [], [], []
for yy in np.arange(1460.0, 5400.0, 6.0):
    xc, w_ = float(river_x(np.array(yy))), float(river_w(np.array(yy)))
    zc = float(water(np.array(math.hypot(xc, yy)))) + 0.05
    RV += [(xc + w_ * k, yy, zc) for k in (-1.0, -0.5, 0.0, 0.5, 1.0)]
    RU += [-1.0, -0.5, 0.0, 0.5, 1.0]
    if len(RV) > 5:
        a = len(RV) - 10
        RF += [(a + j, a + j + 1, a + j + 6, a + j + 5) for j in range(4)]
L.mesh_object('river', np.array(RV), np.array(RF), M_RIVER, point_attrs={'across': ('FLOAT', np.array(RU))})

# ---------- the bridges: arches of stone, lamps along them and lights under the arches ----------
print('bridges', flush=True)
S = LR.Builder(seed=43, kind=LR.STONE, col=(0.46, 0.38, 0.29))


def bridge(yc, deck, n, width=16.0, extra=34.0):
    x0 = float(river_x(np.array(yc))) - float(river_w(np.array(yc))) - extra
    x1 = float(river_x(np.array(yc))) + float(river_w(np.array(yc))) + extra
    span = (x1 - x0) / n
    pier = span * 0.15
    yf, yb = yc - width / 2, yc + width / 2
    L.house(S, (x0 + x1) / 2, yc, deck - 2.4, x1 - x0, width, 2.4, 0.0, 0.0, roof='flat', sink=0.0)
    for yy in (yf + 0.35, yb - 0.35):
        L.house(S, (x0 + x1) / 2, yy, deck, x1 - x0, 0.5, 1.1, 0.0, 0.0, roof='flat', sink=0.0)
    for i in range(n):
        a = x0 + i * span + pier / 2
        b = x0 + (i + 1) * span - pier / 2
        xm = (a + b) / 2
        R = (b - a) / 2
        spring = deck - 2.4 - R - 1.0
        L.house(S, x0 + i * span, yc, -3.0, pier, width + 2.0, spring + 3.0, 0.0, 0.0, roof='flat', sink=0.0)
        if i == n - 1:
            L.house(S, x1, yc, -3.0, pier, width + 2.0, spring + 3.0, 0.0, 0.0, roof='flat', sink=0.0)
        K = 16
        verts = []
        faces = []
        for y in (yf, yb):
            for k in range(K + 1):
                ph = math.pi * k / K
                verts.append((xm - R * math.cos(ph), y, spring + R * math.sin(ph)))
                verts.append((xm - R * math.cos(ph), y, deck - 2.4))
        for k in range(K):
            for o in (0, 1):
                base = o * (K + 1) * 2
                faces.append([base + 2 * k, base + 2 * k + 2, base + 2 * k + 3, base + 2 * k + 1])
            faces.append([2 * k, (K + 1) * 2 + 2 * k, (K + 1) * 2 + 2 * k + 2, 2 * k + 2])
        S.add(verts, faces, None, 0.0)
        # a light under each arch, low, on the side towards the eye: it lights the arch's curve from below
        lamp(xm, yf - 1.5, max(spring * 0.5, 1.0), 'arch', WARM2)
    x = x0 + 5.0
    k = 0
    while x < x1 - 3.0:
        for yy in (yf + 0.35, yb - 0.35):
            lamp(x, yy, deck + 3.6, 'bridge', WARM if k % 3 else WARM2)
        k += 1
        x += 12.0


bridge(1040.0, 17.0, 7)
bridge(1420.0, 15.0, 6, width=13.0, extra=28.0)
bridge(1840.0, 14.0, 5, width=12.0, extra=24.0)
bridge(2420.0, 13.5 + float(climb(np.array(2420.0))), 5, width=11.0, extra=22.0)
bridge(3150.0, 13.0 + float(climb(np.array(3150.0))), 4, width=10.0, extra=20.0)

# ---------- the palace cut into the cliff ----------
print('palace', flush=True)
r_f = R_BACK - 3.0        # the arcade's inner walls (9 m behind) are in the rock; its pillars stand out in front
px, py = r_f * math.sin(th_p), r_f * math.cos(th_p)
yaw_p = -th_p
c_, s_ = math.cos(yaw_p), math.sin(yaw_p)
P = LR.Builder(seed=41, kind=LR.STONE, col=(0.66, 0.57, 0.45), open_style=PALACE)    # its stone (pale), with tall windows
P.cur.update(pitch=LR.TILES, pcol=(0.12, 0.12, 0.15))
PL = L.Builder()         # the lit inner walls of its arcades
PS = LR.Builder(seed=42, kind=LR.STONE, col=(0.64, 0.55, 0.44))                       # its plain stone: pillars, slabs, balustrades


def at(dx, dy):
    X, Y = L.rot(dx, dy, c_, s_)
    return px + X, py + Y


def box(B, dx, dy, z0, w, d, h, bid=0.0, roof='flat', roof_h=None, floor=True, sink=0.0):
    x, y = at(dx, dy)
    L.house(B, x, y, z0, w, d, h, yaw_p, bid, roof=roof, roof_h=roof_h, sink=sink, floor=floor)


# the platform: battered stone walls from the ground up to the palace's floor, its back against the cliff
x, y = at(0.0, -13.75)
K.frustum(PS, x, y, H0 - 4.0, 156.0, 31.5, 150.0, 31.5, Z1 - 1.4 - (H0 - 4.0), yaw_p, 0.0, ox=0.0, oy=0.0)
for i in range(7):
    x, y = at(-72.0 + i * 24.0, -31.0)
    K.frustum(PS, x, y, H0 - 4.0, 6.0, 4.0, 4.4, 2.0, Z1 - 3.0 - (H0 - 4.0), yaw_p, 0.0)   # buttresses
# the lower gallery: an arcade of 17 bays along the cliff, lit within
box(PS, 0.0, 0.5, Z1 - 1.4, 126.0, 19.0, 1.4)                       # its floor
for i in range(18):
    box(PS, -63.0 + i * 7.4, -7.0, Z1, 1.5, 1.5, 12.6)              # pillars
box(PS, 0.0, -7.0, Z1 + 12.6, 128.0, 2.4, 1.6)                      # the beam over them
box(PS, 0.0, 1.5, Z1 + 14.2, 128.0, 19.0, 1.2)                      # its roof: the terrace above
for i in range(17):
    box(PL, -59.3 + i * 7.4, 9.0, Z1, 7.4, 1.0, 14.2, bid=rnd.random())   # the inner walls, bay by bay
box(PS, 0.0, -9.3, Z1 + 15.4, 128.0, 0.5, 1.1)                      # the balustrade of the terrace
# the hall of tall windows, set back, with a portico; a dome and two pavilions over it
Z2 = Z1 + 15.4
box(P, 0.0, 6.0, Z2, 84.0, 18.0, 23.0, bid=0.37)
box(P, 0.0, -2.0, Z2, 26.0, 4.0, 19.5, bid=0.53, roof='gable', roof_h=5.0)
for i in range(6):
    box(PS, -11.0 + i * 4.4, -4.6, Z2, 1.2, 1.2, 19.5)
box(PS, 0.0, 6.0, Z2 + 23.0, 86.0, 20.0, 1.3)
x, y = at(0.0, 7.0)
teal(P, lambda: L.dome(P, x, y, Z2 + 24.3, 11.0, 0.21, seg=28, rings=10, stretch=1.18, spike=7.0))
for sgn in (-1, 1):                 # two lesser domes on drums at the hall's ends
    x, y = at(sgn * 44.0, 4.0)
    K.lathe(P, x, y, [(7.0, Z1 + 14.2), (7.0, Z2 + 9.0), (7.5, Z2 + 9.0), (7.5, Z2 + 10.0)], seg=20, bid=0.4)
    teal(P, lambda: L.dome(P, x, y, Z2 + 10.0, 7.0, 0.3, seg=24, rings=8, stretch=1.15, spike=4.5))
for sgn in (-1, 1):
    box(P, sgn * 30.0, 9.0, Z2 + 24.3, 18.0, 13.0, 10.0, bid=0.61 + 0.1 * sgn, roof='hip', roof_h=5.0)
box(P, 0.0, 12.0, Z2 + 24.3, 22.0, 10.0, 7.0, bid=0.77)
# two slender towers at the ends, rising from the rock
box(P, -70.0, 3.0, Z1 - 14.0, 11.0, 11.0, 62.0, bid=0.13, roof='spire', roof_h=7.0, sink=6.0)
box(P, 69.0, 3.0, Z1 - 8.0, 9.0, 9.0, 50.0, bid=0.83, roof='spire', roof_h=6.0, sink=6.0)
# the lights of the palace: within the arcade, lanterns on the terraces, a warm wash up the rock from below
for i in range(9):
    x, y = at(-56.0 + i * 14.0, 4.5)
    lamp(x, y, Z1 + 5.0, 'inner', WARM)
for i in range(16):
    x, y = at(-60.0 + i * 8.0, -9.0)
    lamp(x, y, Z1 + 17.2, 'lantern', WARM if i % 4 else SILVER)
for i in range(13):
    x, y = at(-60.0 + i * 10.0, -8.0)
    lamp(x, y, Z1 + 0.9, 'lantern', WARM2)
for dx in (-48.0, -14.0, 20.0, 52.0):
    x, y = at(dx, -22.0)
    lamp(x, y, Z1 + 0.6, 'up', WARM)
# the terrace's edge over the drop: a parapet, lanterns along it; below, a warm light up the platform's walls
box(PS, 0.0, -27.5, Z1 - 1.4, 150.0, 0.6, 1.4, floor=False)
for i in range(11):
    x, y = at(-62.0 + i * 12.4, -27.0)
    lamp(x, y, Z1 + 1.6, 'lantern', WARM if i % 3 else WARM2)
for i in range(6):
    x, y = at(-60.0 + i * 24.0, -38.0)
    lamp(x, y, gz(x, y) + 1.2, 'up', WARM)
# a stair up the platform's left side, in turns
for i in range(12):
    t = i / 11.0
    x, y = at(-80.5, -28.0 + 24.0 * (t * 4 % 1.0 if int(t * 4) % 2 == 0 else 1.0 - t * 4 % 1.0))
    lamp(x, y, H0 + (Z1 - H0) * t + 2.0, 'stair', WARM2)
for sgn in (-1, 1):
    x, y = at(sgn * 70.0, -9.0)
    lamp(x, y, Z1 + 6.0, 'lantern', SILVER)
# the long stair from the palace's left end, winding down the mountainside to the city
x0, y0 = at(-84.0, -8.0)
th0, r0 = math.atan2(x0, y0), math.hypot(x0, y0)
rr, thx, last, k = r0, th0, None, 0
while rr > 1250.0:
    x, y = rr * math.sin(thx), rr * math.cos(thx)
    z = gz(x, y)
    if last is None or math.dist((x, y, z), last) > 13.0:
        lamp(x, y, z + 3.4, 'lantern' if k % 4 == 0 else 'stair', WARM2)
        last = (x, y, z)
        k += 1
    rr -= 3.0
    thx = th0 - 0.022 + 0.016 * math.sin((r0 - rr) / 52.0)

# ---------- an arcade: pointed arches on piers, a wall lit from within behind them, a terrace over it ----------
def arcade(x, y, z, length, n, yaw, h=8.6, depth=5.5, lights=True):
    c, s = math.cos(yaw), math.sin(yaw)
    bay, half = length / n, 0.5

    def put(tx, ty):
        X, Y = L.rot(tx, ty, c, s)
        return x + X, y + Y
    a_w = bay - 2 * half
    spring = z + h - 1.0 - a_w * 0.866
    for i in range(n + 1):
        px_, py_ = put(-length / 2 + bay * i, 0.0)
        L.house(PS, px_, py_, z, 2 * half, 1.1, spring - z, yaw, 0.0, roof='flat', sink=2.0, blank=True)
    for i in range(n):
        a = -length / 2 + bay * i + half
        verts, faces = [], []
        m = 12
        for yy in (-0.5, 0.5):
            for k in range(m + 1):
                xx = a + a_w * k / m
                far = a + a_w if xx <= a + a_w / 2 else a       # each half of the arch is struck from the other's foot
                zz = spring + math.sqrt(max(a_w * a_w - (xx - far) ** 2, 0.0))
                X, Y = put(xx, yy)
                verts += [(X, Y, zz), (X, Y, z + h)]
        for k in range(m):
            for o in (0, 1):
                b = o * (m + 1) * 2
                faces.append([b + 2 * k, b + 2 * k + 2, b + 2 * k + 3, b + 2 * k + 1])
            faces.append([2 * k, (m + 1) * 2 + 2 * k, (m + 1) * 2 + 2 * k + 2, 2 * k + 2])
        PS.add(verts, faces, None, 0.0)
        X, Y = put(a + a_w / 2, depth)
        L.house(PL, X, Y, z, bay, 0.8, h, yaw, rnd.random() * 0.75, roof='flat', sink=0.0)
        if lights and i % 2 == 0:
            X, Y = put(a + a_w / 2, depth * 0.45)
            lamp(X, Y, z + h * 0.52, 'inner', WARM2)
    X, Y = put(0.0, depth * 0.5)
    L.house(PS, X, Y, z + h, length + 1.4, depth + 2.0, 0.9, yaw, 0.0, roof='flat', sink=0.0, blank=True)
    X, Y = put(0.0, -0.6)
    L.house(PS, X, Y, z + h + 0.9, length + 1.4, 0.35, 1.0, yaw, 0.0, roof='flat', sink=0.0, blank=True)


# along the quays, on both sides of the river's mouth
n_arc = 0
for (a_, b_) in (ARC_L, ARC_R):
    t_ = a_
    while t_ < b_ - 0.02:
        r_ = float(shore_r(np.array(t_))) + 13.0
        dt = 38.4 / r_
        tc = t_ + dt / 2
        r_ = float(shore_r(np.array(tc))) + 13.0
        arcade(r_ * math.sin(tc), r_ * math.cos(tc), QUAY, 38.4, 8, -tc)
        t_ += dt
        n_arc += 1
print('  arcades on the quays', n_arc, flush=True)

# ---------- the palace of spires, over the river's left bank ----------
print('palace of spires', flush=True)
yaw_s = -SP_TH
c2_, s2_ = math.cos(yaw_s), math.sin(yaw_s)


def at2(dx, dy):
    X, Y = L.rot(dx, dy, c2_, s2_)
    return SP_X + X, SP_Y + Y


def box2(B, dx, dy, z0, w, d, h, bid=0.0, roof='flat', roof_h=None, turn=0.0, sink=0.0):
    x, y = at2(dx, dy)
    L.house(B, x, y, z0, w, d, h, yaw_s + turn, bid, roof=roof, roof_h=roof_h, sink=sink, floor=True)


GSS = [gz(*at2(dx, dy)) for dx in (-60.0, 0.0, 60.0) for dy in (-72.0, -30.0, 10.0, 38.0)]
G_S, Z_S = min(GSS), max(GSS) + 9.0
x, y = at2(0.0, 0.0)
K.frustum(PS, x, y, G_S - 6.0, 142.0, 84.0, 134.0, 78.0, Z_S - (G_S - 6.0), yaw_s, 0.0)          # the upper terrace
Z_L = Z_S - 13.0
x, y = at2(-4.0, -52.0)
K.frustum(PS, x, y, G_S - 8.0, 118.0, 30.0, 113.0, 28.0, Z_L - (G_S - 8.0), yaw_s, 0.0)            # the garden terrace before it
x, y = at2(-4.0, -40.6)
arcade(x, y, Z_L, 96.0, 20, yaw_s, h=11.0, depth=4.0)                                              # its arcade, under the upper terrace's edge
TOW = LR.style(storey=6.2, win=(0.9, 1.15), ratio=(2.6, 3.2), space=(2.3, 2.9), p_ground=0.85, p_upper=0.92, door=(1e9, 1e9),
               lit=0.62, shut=0.0, E=1.6, g_sill=0.6, g_k=1.0, depth=0.4, lamps=(WARM, WARM2, WARM2))
keep_ = dict(P.cur)
P.cur.update(col=(0.70, 0.62, 0.51), pcol=(0.055, 0.170, 0.190))
box2(P, 0.0, 12.0, Z_S, 62.0, 22.0, 28.0, bid=0.41, roof='gable', roof_h=17.0)                     # the great hall
box2(P, 0.0, 0.0, Z_S, 30.0, 19.0, 31.0, bid=0.47, roof='gable', roof_h=19.0, turn=math.pi / 2)    # its front, the gable to the river
for sgn in (-1, 1):
    box2(P, sgn * 43.0, 6.0, Z_S, 26.0, 18.0, 19.0, bid=0.5 + 0.1 * sgn, roof='gable', roof_h=12.0)
P.cur['open'] = TOW
for k, (dx, dy, side, h_, rh_) in enumerate(((0.0, 18.0, 13.0, 74.0, 10.0), (-24.0, 16.0, 8.5, 55.0, 7.6), (25.0, 17.0, 8.5, 59.0, 7.6),
                                             (-11.5, -9.0, 5.4, 44.0, 5.6), (11.5, -9.0, 5.4, 46.0, 5.6), (-44.0, 14.0, 7.6, 43.0, 6.6),
                                             (46.0, 15.0, 7.6, 47.0, 6.6), (-60.0, -6.0, 7.0, 30.0, 6.0), (61.0, -4.0, 7.0, 33.0, 6.0),
                                             (-33.0, 26.0, 6.4, 62.0, 6.2), (35.0, 27.0, 6.4, 66.0, 6.2), (-52.0, 28.0, 5.8, 38.0, 5.4),
                                             (56.0, 28.0, 5.8, 41.0, 5.4))):
    box2(P, dx, dy, Z_S, side, side, h_, bid=(0.137 * k + 0.09) % 1.0, roof='spire', roof_h=rh_, sink=6.0)
P.cur.clear()
P.cur.update(keep_)
for sgn in (-1, 1):                       # two domed rotundas at the upper terrace's corners, their drums ringed with columns
    x, y = at2(sgn * 50.0, -26.0)
    K.lathe(PS, x, y, [(7.0, Z_S), (7.0, Z_S + 15.0), (9.6, Z_S + 15.0), (9.6, Z_S + 16.4)], seg=28)
    for j in range(14):
        a = 2 * math.pi * j / 14
        K.column(PS, x + 8.8 * math.cos(a), y + 8.8 * math.sin(a), Z_S, 0.55, 15.0, seg=8)
    teal(P, lambda: L.dome(P, x, y, Z_S + 16.4, 9.2, 0.35, seg=28, rings=10, stretch=1.16, spike=6.0))
    for a in (-0.9, 0.0, 0.9):
        lamp(x + 7.9 * math.sin(a), y - 7.9 * math.cos(a), Z_S + 1.0, 'inner', WARM2)
for i in range(15):                       # lanterns along both terraces, and warm lights up the walls and the towers
    x, y = at2(-63.0 + i * 9.0, -38.0)
    lamp(x, y, Z_S + 2.4, 'lantern', WARM2 if i % 5 else SILVER)
for i in range(13):
    x, y = at2(-58.0 + i * 9.0, -65.0)
    lamp(x, y, Z_L + 2.2, 'lantern', WARM if i % 3 else WARM2)
for dx, dy in ((-46.0, -12.0), (-20.0, -13.0), (20.0, -13.0), (46.0, -11.0), (0.0, -15.0), (-28.0, 4.0), (28.0, 4.0)):
    x, y = at2(dx, dy)
    lamp(x, y, Z_S + 0.8, 'up', WARM)
for i in range(6):
    x, y = at2(-52.0 + i * 20.0, -72.0)
    lamp(x, y, gz(x, y) + 1.2, 'up', WARM)

# ---------- the falls: threads of water down the cliffs, a little mist where each lands ----------
print('falls', flush=True)
def falls_mat():
    """the falls: a sheet of pale water at the lip, breaking into streaks as it falls (the rock showing between them) and,
    towards the foot, into spray: softer, in clumps, more see-through. It catches the moon (by day the sun), with a
    faint silver sheen of its own at night (seen in the lamps' own render). 'drop': 0 at the lip, 1 at the foot and on
    the cascades below; 'edge': 1 at the sheet's edges"""
    m = L.new_mat('falls')
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    geo = N.n('ShaderNodeNewGeometry')
    mp = N.n('ShaderNodeMapping', geo.outputs['Position'])
    mp.inputs['Scale'].default_value = (0.62, 0.62, 0.016)
    streak = N.n('ShaderNodeTexNoise', mp.outputs[0], None, 1.6, 6.0, 0.62)
    fine = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.9, 4.0, 0.55)
    puff = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.16, 5.0, 0.62)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.86, 0.89, 0.93, 1.0)
    b.inputs['Roughness'].default_value = 0.42
    e = N.n('ShaderNodeEmission')
    e.inputs['Color'].default_value = (0.80, 0.88, 1.0, 1.0)
    N.link(L.eye_only(N, N.math('MULTIPLY', N.math('MULTIPLY', fine.outputs['Factor'], 0.115), fc)), e.inputs['Strength'])
    a = N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0])
    ed = N.n('ShaderNodeAttribute', attribute_name='edge').outputs['Factor']
    dr = N.n('ShaderNodeAttribute', attribute_name='drop').outputs['Factor']
    # the sheet: a whole white core, ragged in streaks at its edges, more broken lower down
    core = N.math('SUBTRACT', 1.0, ed)
    w = N.math('MULTIPLY', N.math('SUBTRACT', streak.outputs['Factor'], 0.52), 6.0)
    w = N.math('ADD', w, N.math('SUBTRACT', N.math('MULTIPLY', core, 0.62), N.math('MULTIPLY', LR.smoothstep(N, dr, 0.0, 0.5), 0.22)))
    sheet = N.math('MINIMUM', N.math('MAXIMUM', w, 0.0), 1.0)
    # the spray: soft clumps, half seen through
    sp = N.math('MULTIPLY', N.math('MINIMUM', N.math('MAXIMUM', N.math('MULTIPLY', N.math('SUBTRACT', puff.outputs['Factor'], 0.40), 3.0), 0.0), 1.0),
                N.math('SUBTRACT', 0.62, N.math('MULTIPLY', ed, 0.40)))
    alpha = LR.fmix(N, LR.smoothstep(N, dr, 0.55, 1.0), sheet, sp)
    vl = N.n('ShaderNodeAttribute', attribute_name='veil').outputs['Factor']
    alpha = LR.fmix(N, vl, alpha, N.math('MULTIPLY', sp, N.math('MULTIPLY', LR.smoothstep(N, dr, 0.0, 0.6), 0.45)))
    tr = N.n('ShaderNodeBsdfTransparent')
    mix = N.n('ShaderNodeMixShader', alpha, tr.outputs[0], a.outputs[0])
    N.link(mix.outputs[0], N.out.inputs['Surface'])
    return m


def mist_mat():
    """the mist where a fall lands: thickest in the middle of its cloud, thinning to nothing at its edge, in soft clumps;
    white, lit by the moon (by day the sun) and by the city's lamps"""
    m = L.new_mat('mist')
    N = L.Nodes(m)
    tc = N.n('ShaderNodeTexCoord')
    gr = N.n('ShaderNodeTexGradient', tc.outputs['Object'], gradient_type='SPHERICAL')
    nzn = N.n('ShaderNodeTexNoise', tc.outputs['Object'], None, 2.2, 4.0, 0.6)
    den = N.math('MULTIPLY', N.math('POWER', gr.outputs['Factor'], 1.6), N.math('MULTIPLY', LR.smoothstep(N, nzn.outputs['Factor'], 0.30, 0.70), 0.12))
    v = N.n('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = (0.90, 0.93, 0.97, 1.0)
    v.inputs['Anisotropy'].default_value = 0.15
    N.link(den, v.inputs['Density'])
    N.link(v.outputs[0], N.out.inputs['Volume'])
    return m


def ellipsoid(name, cx, cy, cz, rx, ry, rz, yaw, mat):
    """a cloud's shape: a sphere (in its own space, radius 1), stretched, turned and set in place"""
    la, lo = np.linspace(-math.pi / 2, math.pi / 2, 13)[1:-1], np.linspace(0.0, 2 * math.pi, 25)[:-1]
    V = [(0.0, 0.0, -1.0)] + [(math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)) for a in la for o in lo] + [(0.0, 0.0, 1.0)]
    nl, no = len(la), len(lo)
    F = [[0, 1 + (j + 1) % no, 1 + j] for j in range(no)]
    for i in range(nl - 1):
        for j in range(no):
            a0, a1 = 1 + i * no + j, 1 + i * no + (j + 1) % no
            F.append([a0, a1, a1 + no, a0 + no])
    top = len(V) - 1
    F += [[1 + (nl - 1) * no + j, 1 + (nl - 1) * no + (j + 1) % no, top] for j in range(no)]
    ob = L.mesh_object(name, np.array(V), F, mat, smooth_shade=True)
    ob.location = (cx, cy, cz)
    ob.scale = (rx, ry, rz)
    ob.rotation_euler = (0.0, 0.0, -yaw)
    return ob


M_FALLS, M_MIST = falls_mat(), mist_mat()
FV, FF, FE, FD, FALL_INFO = [], [], [], [], []


def fall_ribbon(th0, r_hi, r_lo, w0, w1):
    """a thread of water that follows the rock down, from r_hi (its lip) to r_lo (its foot)"""
    rr = np.arange(r_hi, r_lo, -0.4)
    tt = th0 + 0.0011 * np.sin(rr / 21.0) + 0.0006 * np.sin(rr / 7.0 + 1.0)
    zz = np.minimum.accumulate(land_h(rr * np.sin(tt), rr * np.cos(tt)))
    run = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(rr), np.diff(zz)))])
    q = np.arange(0.0, run[-1], 2.2)
    rq, tq, zq = np.interp(q, run, rr), np.interp(q, run, tt), np.interp(q, run, zz)
    steep = np.clip(-np.gradient(zq, q), 0.0, 1.0)              # 1 where the water falls sheer, 0 where it runs
    first = int(np.argmax(steep > 0.55))
    rq, tq, zq, steep = rq[first:], tq[first:], zq[first:], steep[first:]
    n, m = len(rq), 7
    drop = (zq[0] - zq) / max(zq[0] - zq[-1], 1.0)
    base = len(FV)
    for i in range(n):
        w = (w0 + (w1 - w0) * drop[i]) * (0.75 + 0.35 * steep[i])
        ro = rq[i] - 1.1 * steep[i]
        cx_, cy_ = ro * math.sin(tq[i]), ro * math.cos(tq[i])
        for j in range(m):
            u = 2.0 * j / (m - 1) - 1.0
            FV.append((cx_ + u * w / 2 * math.cos(tq[i]), cy_ - u * w / 2 * math.sin(tq[i]), zq[i] + 0.7 * (1.0 - steep[i]) + 0.25))
            FE.append(abs(u) ** 1.6)
            FD.append(min(0.95 * drop[i], 0.80))
    for i in range(n - 1):
        for j in range(m - 1):
            a = base + i * m + j
            FF.append((a, a + 1, a + m + 1, a + m))
    k = int(np.argmin(np.abs(np.gradient(zq) / 2.2 + 0.4))) if n > 4 else n - 1
    FALL_INFO.append((th0, float(zq[0]), float(zq[-1]), w0, w1, float(rq[0]), float(rq[-1])))
    # the mist at the foot of its last sheer drop
    sheer = np.nonzero(steep > 0.7)[0]
    e = int(sheer[-1]) if len(sheer) else n - 1
    x_, y_ = rq[e] * math.sin(tq[e]), rq[e] * math.cos(tq[e])
    ellipsoid('fall_mist%d' % len(FALL_INFO), x_, y_ - 8.0, zq[e] + 5.0, w1 * 1.5, w1 * 1.1, 13.0, 0.0, M_MIST)
    lamp(x_, y_ - 26.0, zq[e] + 2.0, 'up', SILVER)


for (t0, r1_, r0_, w0_, w1_) in ((-0.1895, CLIFF_R + 95.0, CLIFF_R - 330.0, 8.0, 17.0), (-0.2965, CLIFF_R + 95.0, CLIFF_R - 300.0, 11.0, 22.0),
                                 (0.532, 2430.0, 2010.0, 8.0, 17.0), (0.588, 2450.0, 1990.0, 12.0, 25.0), (0.648, 2440.0, 2030.0, 7.0, 15.0)):
    fall_ribbon(t0, r1_, r0_, w0_, w1_)
L.mesh_object('falls', np.array(FV), np.array(FF), M_FALLS, point_attrs={'edge': ('FLOAT', np.array(FE)), 'drop': ('FLOAT', np.array(FD))})
os.makedirs(OUT, exist_ok=True)
json.dump(dict(falls=[dict(az=round(math.degrees(t0), 3), top=round(math.degrees(math.atan2(zt_ - 1.0 - L.CAM_H, rt)), 3),
                           foot=round(math.degrees(math.atan2(zf_ + 3.0 - L.CAM_H, rf)), 3),
                           w=[round(math.degrees(w0_ / rt), 3), round(math.degrees(w1_ / rf), 3)])
                      for (t0, zt_, zf_, w0_, w1_, rt, rf) in FALL_INFO]), open(os.path.join(OUT, 'falls.json'), 'w'))
print('  falls', [(round(f[0], 3), round(f[1]), round(f[2])) for f in FALL_INFO], flush=True)

# ---------- towers by the river, domed halls ----------
for k in range(8):
    side = -1 if k % 2 == 0 else 1
    yy = rnd.uniform(1060.0, 1900.0)
    xx = float(river_x(np.array(yy))) + side * (float(river_w(np.array(yy))) + 34.0 + rnd.uniform(0.0, 120.0))
    z0 = gz(xx, yy)
    L.house(P, xx, yy, z0, 9.0, 9.0, rnd.uniform(28.0, 44.0), -math.atan2(xx, yy), rnd.random(), roof='spire', roof_h=6.0)
    lamp(xx - 3.0 * math.cos(math.atan2(xx, yy)), yy - 9.0, z0 + 1.0, 'up', WARM2)
for (xx, yy, rr) in ((-170.0, 1230.0, 12.0), (300.0, 1380.0, 10.0), (-90.0, 1640.0, 9.0)):
    z0 = gz(xx, yy)
    L.house(P, xx, yy, z0, rr * 2.3, rr * 2.3, 15.0, -math.atan2(xx, yy), 0.55, roof='flat')
    teal(P, lambda: L.dome(P, xx, yy, z0 + 15.0, rr, 0.5, seg=24, rings=8, stretch=1.15, spike=4.0))
    for a in (-0.6, 0.6):
        lamp(xx + rr * 1.9 * math.sin(a), yy - rr * 1.9 * math.cos(a), z0 + 1.0, 'up', WARM2)

# ---------- boats in the bay, each with a lantern; villages far up the valley ----------
BW = LR.Builder(seed=47, kind=LR.PLASTER, col=(0.10, 0.060, 0.036))


def boat(x, y, ln, yaw):
    """a river boat: a narrow hull drawn up at both ends, a mast, a sail furled on its yard"""
    c, s = math.cos(yaw), math.sin(yaw)
    secs = ((-0.50, 0.06, 1.9), (-0.40, 0.45, 1.15), (-0.20, 0.85, 0.85), (0.0, 1.0, 0.80), (0.20, 0.88, 0.85), (0.40, 0.45, 1.15), (0.50, 0.06, 1.9))
    v, f = [], []
    for (t, w, z) in secs:
        for (u, zz) in ((-1.0, z), (-0.62, 0.05), (0.0, -0.35), (0.62, 0.05), (1.0, z)):
            X, Y = L.rot(t * ln, u * w * ln * 0.115, c, s)
            v.append((x + X, y + Y, zz))
    for i in range(len(secs) - 1):
        for j in range(4):
            a = i * 5 + j
            f.append([a, a + 5, a + 6, a + 1])
        a = i * 5
        f.append([a, a + 4, a + 9, a + 5])
    BW.add(v, f, None, 0.3)
    L.house(BW, x, y, 0.3, 0.16, 0.16, ln * 0.72, yaw, 0.0, roof='flat', sink=0.0, blank=True)
    L.house(BW, x, y, ln * 0.60, ln * 0.50, 0.30, 0.42, yaw, 0.0, roof='flat', sink=0.0, blank=True)



for k in range(34):
    t2 = rnd.uniform(-0.55, 0.60)
    if abs(t2 - TH_R) < 0.05:
        continue
    r = float(shore_r(np.array(t2))) - rnd.uniform(14.0, 90.0)
    lamp(r * math.sin(t2), r * math.cos(t2), rnd.uniform(1.4, 2.6), 'boat', WARM if rnd.random() < 0.92 else SILVER)
    if k % 2 == 0:
        boat(r * math.sin(t2), r * math.cos(t2), rnd.uniform(8.0, 15.0), rnd.uniform(-0.5, 0.5) - t2)
for k in range(26):
    t2 = rnd.uniform(-0.35, 0.40)
    r = rnd.uniform(3200.0, 8000.0)
    cxv, cyv = r * math.sin(t2), r * math.cos(t2)
    for j in range(rnd.randint(3, 11)):
        x = cxv + rnd.gauss(0.0, 50.0)
        y = cyv + rnd.gauss(0.0, 50.0)
        z = max(gz(x, y), float(mount_h(np.array(x), np.array(y))))
        if z < 4.0:
            continue
        LA.add(x, y, z + 4.0, 0.0, WARM if rnd.random() < 0.75 else WARM2, bulb_r=0.5 + r / 6000.0, bulb_e=26.0)

# ---------- the houses ----------
print('houses', flush=True)
lamp_xy = cKDTree(np.array([(it[0], it[1]) for it in LA.items]))
B = LR.Builder(seed=31, kind=LR.STONE, open_style=HOUSE)
B.cur.update(pitch=LR.TILES, awning=0.03, jars=0.0)


def paint(B, rainbow, shop):
    """a house's walls: painted plaster (most), in the town's colours, or warm dressed stone; in the Rainbow, the brightest
    paints; its roof of clay tile (or slate)"""
    if rainbow:
        col = LR.paint(rnd, BRIGHT, fade=0.12)
        B.cur.update(kind=LR.PLASTER, open=RAIN)
    elif rnd.random() < 0.15:
        col = LR.paint(rnd, dict(sand=2, ivory=1, cream=1), fade=0.3)
        B.cur.update(kind=LR.STONE, open=SHOP if shop else HOUSE)
    else:
        col = LR.paint(rnd, TOWN)
        B.cur.update(kind=LR.PLASTER, open=SHOP if shop else HOUSE)
    B.cur['col'] = col
    rc = ROOFS[rnd.randrange(len(ROOFS))]
    j = rnd.uniform(0.85, 1.10)
    B.cur['pcol'] = (rc[0] * j, rc[1] * j, rc[2] * j)
step = 8.5
xs = np.arange(-2100.0, 2000.0, step)
ys = np.arange(760.0, 4200.0, step)
GX, GY = np.meshgrid(xs, ys)
GX = GX + (np.random.RandomState(4).rand(*GX.shape) - 0.5) * step * 0.8
GY = GY + (np.random.RandomState(5).rand(*GY.shape) - 0.5) * step * 0.8
dens, TH, RR, U, Z, dxr, near_river, near_bay = city_field(GX, GY)
gx = 1.6
slope = np.hypot((land_h(GX + gx, GY) - land_h(GX - gx, GY)) / (2 * gx), (land_h(GX, GY + gx) - land_h(GX, GY - gx)) / (2 * gx))
band = np.mod(Z, 12.0) / 12.0
ok = (U > 14.0) & (dxr > 9.0) & (slope < 0.95) & (Z > 2.0) & (Z - climb(RR) < 262.0) & ((band > 0.17) | (Z < 14.0))
pick = ok & (np.random.RandomState(6).rand(*GX.shape) < np.clip(dens, 0.0, 0.95))
rain = (TH > 0.13) & (TH < 0.31) & (U > 60.0) & (U < 700.0)
n_b = n_skip = n_shop = 0
house_xy = []
# lit ground floors (taverns, shops): along the quays and the river walks only
front = np.maximum(np.exp(-np.maximum(U - 20.0, 0.0) / 30.0), np.exp(-np.maximum(dxr - 12.0, 0.0) / 30.0) * (Z < 30.0))
for cx, cy, z0, th, nr, nb, rbw, fr in zip(GX[pick], GY[pick], Z[pick], TH[pick], near_river[pick], near_bay[pick], rain[pick], front[pick]):
    w = rnd.uniform(6.0, 10.0) + 5.0 * nr * rnd.random()
    d = rnd.uniform(7.0, 11.0)
    if lamp_xy.query_ball_point((cx, cy), 0.5 * math.hypot(w, d) + 1.0):
        n_skip += 1
        continue
    floors = 2 + int(rnd.random() * (2.0 + 4.0 * max(nr, nb)))
    h = floors * 3.0 + 0.8
    yaw = faces_downhill(cx, cy, th) + rnd.uniform(-0.12, 0.12)
    # an old city of stone, not a northern town: flat roofs with parapets, low tiled roofs, a few domes
    roof = rnd.choices(['flat', 'hip', 'gable'], [0.48, 0.40, 0.12])[0]
    shop = rnd.random() < 0.40 * fr
    n_shop += shop
    paint(B, rbw, shop)
    bid = rnd.random()
    if roof == 'flat':
        K.flat_house(B, rnd, cx, cy, z0, w, d, h, yaw, bid, parapet=0.9, kiosk=0.18)
    else:
        L.house(B, cx, cy, z0, w, d, h, yaw, bid, roof=roof, roof_h=min(w, d) * (0.24 if roof == 'hip' else 0.34))
        if floors >= 4 and nr > 0.5 and rnd.random() < 0.10:
            lead(B, lambda: L.dome(B, cx, cy, z0 + h, min(w, d) * 0.36, bid, seg=12, rings=5, stretch=1.1))
    n_b += 1
    house_xy.append((cx, cy))
print('  houses', n_b, 'skipped for lanes', n_skip, 'lit ground floors', n_shop, 'rainbow', int((pick & rain).sum()), flush=True)

# ---------- trees: woods on the mountains' lower slopes, cypresses and gardens in the city, trees along the quays ----------
print('trees', flush=True)
TP = LR.Plants(sc)
NT = 110000
tx = np.random.RandomState(8).uniform(-2600.0, 2600.0, NT)
ty = np.random.RandomState(9).uniform(800.0, 4200.0, NT)
tth, trr = L.bearing_dist(tx, ty)
tu = trr - shore_r(tth)
tz = land_h(tx, ty)
tin = np.abs(tx - river_x(ty)) < river_w(ty) + 14.0
wood = L.smooth(0.28, 0.60, nz.fbm(tx / 420.0, ty / 420.0, 4)) * L.smooth(90.0, 200.0, tz) * (1.0 - L.smooth(380.0, 470.0, tz))
wood = wood * L.smooth(60.0, 160.0, tu) * (1.0 - cliff_mask(tth) * L.smooth(1850.0, 2000.0, trr))
keep = (np.random.RandomState(10).rand(NT) < wood * 0.9) & (~tin) & (np.abs(tth) < 0.85)
for x, y, z in zip(tx[keep], ty[keep], tz[keep]):
    h = rnd.uniform(9.0, 17.0)
    TP.place('fir', x, y, z - 0.5, h, rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.04), squash=rnd.uniform(0.85, 1.15))
cyp = (np.random.RandomState(11).rand(NT) < 0.035) & (tu > 20.0) & (~tin) & (np.abs(tth) < 0.6) & (tz > 3.0) & (tz < 160.0)
cyp &= np.array([not lamp_xy.query_ball_point((x, y), 3.0) for x, y in zip(tx, ty)]) if cyp.any() else cyp
for x, y, z in zip(tx[cyp], ty[cyp], tz[cyp]):
    if rnd.random() < 0.6:
        # a cypress: a fir drawn in to a column
        h = rnd.uniform(9.0, 15.0)
        TP.place('fir', x, y, z - 0.5, h, rnd.uniform(0, 2 * math.pi), 0.0, squash=rnd.uniform(0.26, 0.34))
    else:
        h = rnd.uniform(7.0, 12.0)
        TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z - 0.3, h, rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.05))
for (x, y) in quay_trees:
    h = rnd.uniform(8.0, 12.0)
    if abs(float(shore_r(np.array(math.atan2(x, y)))) - math.hypot(x, y)) < 20.0 and \
            (ARC_L[0] < math.atan2(x, y) < ARC_L[1] or ARC_R[0] < math.atan2(x, y) < ARC_R[1]):
        continue                    # the arcades stand open to the water
    TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, gz(x, y) - 0.3, h, rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.04))
# gardens up the slopes between the houses (thickest where the houses thin out) and on the shelf under the cliff: broad
# trees, cypresses, a few pines; never in a house, a lane or a stair, nor against the palace's platform
hk = cKDTree(np.array(house_xy))
tdens = city_field(tx, ty)[0]
fr_t = cliff_line(tth)
shelf = (cliff_mask(tth) > 0.3) & (trr < fr_t - 22.0) & (tz > 60.0) & ((np.abs(tth - th_p) > 0.050) | (trr < R_BACK - 90.0))
slope_city = (tdens > 0.004) | ((np.abs(tth + 0.2) < 0.2) & (tz > 25.0) & (tz < 300.0) & (trr < 2000.0))
pg = np.where(shelf, 0.55, np.where(slope_city, 0.30 * (1.0 - np.clip(tdens * 1.6, 0.0, 0.85)), 0.0))
gard = (np.random.RandomState(12).rand(NT) < pg) & (~tin) & (tu > 30.0) & (tz > 14.0) & (np.abs(tth) < 0.68) & (~keep) & (~cyp)
n_g = 0
for x, y, z in zip(tx[gard], ty[gard], tz[gard]):
    if hk.query_ball_point((x, y), 8.0) or lamp_xy.query_ball_point((x, y), 3.5):
        continue
    k = rnd.random()
    if k < 0.50:
        TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z - 0.3, rnd.uniform(6.0, 11.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.05))
    elif k < 0.85:
        TP.place('fir', x, y, z - 0.5, rnd.uniform(9.0, 16.0), rnd.uniform(0, 2 * math.pi), 0.0, squash=rnd.uniform(0.26, 0.34))
    else:
        TP.place('fir', x, y, z - 0.5, rnd.uniform(10.0, 16.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.04), squash=rnd.uniform(0.85, 1.15))
    n_g += 1
# shrubs and small pines on the cliff's ledges, in lines along them (as on any great cliff); none on the palace
NS = 60000
sth = np.random.RandomState(13).uniform(CLIFF[0] - 0.02, CLIFF[1] + 0.02, NS)
srr = cliff_line(sth) + np.random.RandomState(14).uniform(-25.0, 45.0, NS)
sx, sy = srr * np.sin(sth), srr * np.cos(sth)
sz = land_h(sx, sy)
e = 0.35
sl = np.hypot(land_h(sx + e, sy) - land_h(sx - e, sy), land_h(sx, sy + e) - land_h(sx, sy - e)) / (2 * e)
ledge = (sl < 0.55) & (sz > H0 + 25.0) & (cliff_mask(sth) > 0.5) & ((np.abs(sth - th_p) > 0.042) | (sz > Z1 + 70.0))
idx = np.nonzero(ledge)[0]
idx = idx[np.random.RandomState(15).permutation(len(idx))[:700]]
for x, y, z in zip(sx[idx], sy[idx], sz[idx]):
    if rnd.random() < 0.6:
        TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z - 0.3, rnd.uniform(2.5, 5.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.08))
    else:
        TP.place('fir', x, y, z - 0.4, rnd.uniform(4.0, 8.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.08), squash=rnd.uniform(0.7, 1.0))
print('  trees', int(keep.sum()), 'in the city', int(cyp.sum()), 'by the water', len(quay_trees), 'in gardens', n_g,
      'on the cliff', len(idx), flush=True)

# lilac in flower on the palaces' terraces, hanging over their edges (in leaf-green by the same scans, turned to lilac)
LILAC = [TP.variant(k, 'lilac', 0.93, spread=0.04, sat=0.72, val=1.7) for k in ('tree1', 'tree2', 'tree3')]
n_l = 0
for i in range(44):
    x, y = at(-61.0 + i * 2.85 + rnd.uniform(-0.8, 0.8), -25.6 + rnd.uniform(-0.7, 0.7))
    TP.place(rnd.choice(LILAC), x, y, Z1 - 0.5, rnd.uniform(2.4, 4.4), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.12))
    if i % 2 == 0:
        x, y = at(-60.0 + i * 2.8, -8.3)
        TP.place(rnd.choice(LILAC), x, y, Z1 + 15.2, rnd.uniform(2.0, 3.4), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.12))
    x, y = at2(-58.0 + i * 2.6 + rnd.uniform(-0.8, 0.8), -62.5 + rnd.uniform(-2.5, 1.5))
    TP.place(rnd.choice(LILAC if i % 4 else ['tree1', 'tree2', 'tree3']), x, y, Z_L - 0.3, rnd.uniform(2.6, 5.4), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.1))
    n_l += 2
print('  lilac', n_l, flush=True)

B.obj('houses', MATS)
BW.obj('boats', MATS)
P.obj('palace', MATS)
ob = PL.obj('arcades', M_LOGGIA)
PS.obj('palace_stone', MATS)
S.obj('bridges', MATS)
if MODE == 'export':
    X.write(OUT, 'city', dict(moon=(112.0, 28.0), world=(0.010, 0.013, 0.030), haze=9.0), LA.items, title='The starlit city')
    sys.exit(0)
LA.build(sc)

# ---------- the light: a moon behind the right shoulder (not in the picture), and the sky ----------
moon = L.sun(sc, 112.0, 28.0, 0.0, colour=(0.74, 0.81, 1.0, 1.0), angle_deg=0.55)
moon['on'] = 1.0
bg = L.setup_world(sc, (0.010, 0.013, 0.030, 1.0), 1.0)
nf = sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH' and o.data.users == 1)
print('  meshes: %d faces (each scanned plant counted once); scanned plants placed %d' % (nf, TP.n), flush=True)
if MODE == 'check':
    sys.exit(0)
print('render', flush=True)
ch = LR.render_all(sc, OUT, moon, bg, 0.8, LA, SPP)
json.dump(dict(scene='velaris', haze_km=24.0, moon_colour=(0.74, 0.81, 1.0)), open(os.path.join(OUT, 'info.json'), 'w'))
if not L.CROP:
    lights = L.halos(ch)
    n = L.save_channels(ch, lights, os.path.join(OUT, 'land_city'))
    print('wrote', os.path.join(OUT, 'land_velaris_*'), n, flush=True)
for k in ('S', 'Gr', 'Er', 'D'):
    a = ch[k][ch['A'] > 0.5]
    print(k, 'p50 %.4f p99 %.4f p999 %.4f max %.3f' % (np.percentile(a, 50), np.percentile(a, 99), np.percentile(a, 99.9), a.max()))
