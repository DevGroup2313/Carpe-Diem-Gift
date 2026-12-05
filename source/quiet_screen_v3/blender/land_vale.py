"""The elven valley (every app): an original city of the elves round the head of a lake, where a river comes down out of a
valley between high cliffs, seen across the lake at night. It is made in the spirit of the elven havens of the old tales,
but it copies no film, drawing or book, and it takes no name from them.

What it shows. The lake in front, where the Quiet Screen's lantern floats. Across it, quays of pale stone with lanterns
and long galleries lit from within, and behind them the city climbs gentle slopes on both sides, among gardens and trees:
halls and houses of pale stone with tall windows (about a third lit, warm gold and a little silver) under swept roofs of
slate and verdigris, slender towers with swept spires, lanterns along the terraced paths and the stairs, and lanterns hung
in the trees. In the middle the river comes out of its valley into the lake between two great terraces of stone, joined by
a bridge of four arches: on the left terrace the high hall and the tallest tower, on the right a smaller hall and a
tower. Behind the city on both sides stand high cliffs in tiers, and six waterfalls pour from them, three on each side,
silver in the moonlight. Up the valley, footbridges and the lights of halls among the trees; far behind, snowy mountains.
The moon, out of the picture behind the eye, silvers the stone, the falls and the snow.

It is drawn with the realism kit (land_real), as the other cities are: walls of dressed stone from photo scans, tall
windows as real openings, roofs of real tiles, the ground of soil, grass, rock and snow from scans, broad trees and firs
from photo scans. All the measures are invented.

usage: python land_vale.py OUT_DIR [draft|test|final|check|skyline|export]      (Blender 5.3 as a Python module)
  skyline: the land's highest elevation at each bearing (degrees), printed, before anything is built
the scans: tools/fetch_assets.sh, into LAND_ASSETS (by default ./assets beside this file)
writes OUT_DIR/land_vale_* (the channels), OUT_DIR/info.json and the renders (.exr)
"""
import sys, os, math, random, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L
import land_kit as K
import land_real as LR
from scipy.spatial import cKDTree

LR.install()

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_vale'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'final'
SPP = dict(draft=dict(moon=16, glow=32, emit=8, depth=2), test=dict(moon=40, glow=64, emit=16, depth=4),
           final=dict(moon=96, glow=160, emit=32, depth=8)).get(MODE, dict(moon=16, glow=32, emit=8, depth=2))
if MODE == 'export':
    # the city for the explorer to walk through (land_explore.py): built with recorders in place of the Blender objects
    import land_explore as X
    X.install(L, K, LR, globals())
rnd = random.Random(3019)
nz = L.Noise(83)
nz2 = L.Noise(2207)

TH_R = 0.020         # the river's mouth, a little right of straight ahead (radians)
QUAY = 3.0           # the quays and the valley's floor, over the water (m)

WARM = (1.0, 0.60, 0.30)       # lamps and candles
WARM2 = (1.0, 0.72, 0.46)      # warm white
GOLD = (1.0, 0.80, 0.52)       # the elves' pale gold
SILVER = (0.76, 0.85, 1.0)     # the silver lights


def g(th, c, w):
    return np.exp(-((th - c) / w) ** 2)


def polar(th, r):
    return r * math.sin(th), r * math.cos(th)


def shore_r(th):
    return 880.0 + 70.0 * np.sin(th * 2.7 + 1.1) + 30.0 * np.sin(th * 6.9 + 0.3)


def axis_x(Y):
    """the river's middle line, at each distance"""
    return Y * math.tan(TH_R) + 40.0 * np.sin((Y - 900.0) / 520.0) * L.smooth(900.0, 1600.0, Y)


def river_w(Y):
    return 20.0 - 7.0 * L.smooth(900.0, 2600.0, Y)


# ---------- the cliffs behind the city, on both sides of the valley ----------
# the falls: (bearing, width at the top, width at the foot (m)); the rock stands sheer at each
FALLS = ((-0.56, 22.0, 46.0), (-0.44, 14.0, 30.0), (-0.31, 11.0, 22.0), (0.29, 11.0, 22.0), (0.41, 15.0, 32.0), (0.54, 20.0, 42.0))
CLIFF_L = (-0.86, -0.17)       # by bearing (out past the band's edges)
CLIFF_R = (0.15, 0.86)
# each cliff rises in tiers: (its share of the face's height, how far its foot is from the cliff's line (m))
CLIFF_TIERS = ((0.30, -14.0), (0.22, -7.0), (0.26, 0.0), (0.22, 7.0))


def cliff_mask(th):
    left = L.smooth(CLIFF_L[0] - 0.03, CLIFF_L[0], th) * (1.0 - L.smooth(CLIFF_L[1], CLIFF_L[1] + 0.03, th))
    right = L.smooth(CLIFF_R[0] - 0.03, CLIFF_R[0], th) * (1.0 - L.smooth(CLIFF_R[1], CLIFF_R[1] + 0.03, th))
    return left + right


def cliff_line(th):
    """the distance of the cliffs' foot at each bearing, in bays and buttresses tens of metres deep"""
    base = np.where(th < 0.0, 2000.0 + 120.0 * L.smooth(-0.25, -0.60, th), 2080.0 + 100.0 * L.smooth(0.25, 0.60, th))
    return base + 60.0 * (nz2.fbm(th * 14.0 + 7.0, 0.3, 3) - 0.5) + 18.0 * (nz2.fbm(th * 40.0 + 3.0, 0.5, 3) - 0.5)


def cliff_top(th):
    """how high the cliffs stand (m), by bearing: lower towards the middle, where the words are; rising and falling along
    their length"""
    a = np.abs(th)
    return (120.0 + 230.0 * L.smooth(0.17, 0.46, a) + 130.0 * L.smooth(0.45, 0.62, a)) * (0.78 + 0.44 * nz.fbm(th * 6.0 + 2.3, 0.9, 3))


def bluff(th):
    """where the cliffs stand sheer (1) and where a steep wooded ravine breaks them (0): sheer at each fall, and in
    stretches between"""
    b = L.smooth(0.44, 0.60, nz2.fbm(th * 9.0 + 4.1, 1.7, 3))
    for (tf, w0, w1) in FALLS:
        b = np.maximum(b, np.exp(-((th - tf) / 0.040) ** 2))
    return b


def cliff_face(th, r, fr, top):
    """the cliffs' sheer part: tier over tier, each a sheer rise and then a narrow ledge, the foot of each ribbed along
    the face (buttresses, gullies), and chimneys cleft through them all, so that no part of it is one plane"""
    shp = np.shape(r)
    th, r, fr, top = (np.broadcast_to(np.asarray(a, np.float64), shp).ravel() for a in (th, r, fr, top))
    out = np.zeros(r.shape)
    sel = np.nonzero(cliff_mask(th) > 0.0)[0]
    if len(sel):
        t, rr, f, tp = th[sel], r[sel], fr[sel], top[sel]
        cleft = 16.0 * L.smooth(0.62, 0.90, nz2.ridged(t * 33.0 + 9.1, 2.0, 3))
        face = np.zeros(len(sel))
        for k, (sk, ok) in enumerate(CLIFF_TIERS):
            rib = 12.0 * (nz.ridged(t * 52.0 + 4.7 * k, 0.37 * k + 0.2, 4) - 0.3) + 4.0 * (nz2.fbm(t * 190.0 + 1.9 * k, 1.3, 3) - 0.5)
            hj = sk * tp * (0.45 + 1.10 * nz2.fbm(t * 11.0 + 2.3 * k, 0.8, 3))
            e = f + ok + rib + cleft + 9.0 * k * (nz.fbm(t * 17.0 + k, 0.2, 2) - 0.5)
            face += hj * L.smooth(e - 1.6, e + 1.6, rr)
        face = face / np.maximum(sum(sk for sk, ok in CLIFF_TIERS) * (0.45 + 1.10 * 0.5), 1e-6)
        b = bluff(t)
        ramp = tp * L.smooth(f - 140.0, f + 120.0, rr) ** 1.2
        out[sel] = b * face + (1.0 - b) * ramp
    return out.reshape(shp)


def land_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    u = r - shore_r(th)
    plain = QUAY + 7.0 * L.smooth(25.0, 380.0, u)
    # the slopes the city climbs on either side of the valley, up to the cliffs' foot
    skirts = (165.0 * g(th, -0.38, 0.23) + 150.0 * g(th, 0.38, 0.23)) * L.smooth(920.0, 1850.0, r) ** 1.10
    # the cliffs, and over their tops the land rising on towards the mountains
    cm = cliff_mask(th)
    fr = cliff_line(th)
    top = cliff_top(th)
    above = (0.25 * top + 260.0 * L.smooth(0.30, 0.62, np.abs(th))) * L.smooth(fr + 20.0, fr + 1100.0, r)
    h = plain + skirts + cm * (cliff_face(th, r, fr, top) + above)
    # in the middle, the valley's sides: lower, wooded, closing in towards its head; and the land far behind
    ax = np.abs(X - axis_x(Y))
    h = h + (1.0 - cm) * (90.0 + 70.0 * nz.fbm(X / 600.0, Y / 600.0, 3)) * L.smooth(1500.0, 3200.0, r) * L.smooth(60.0, 300.0, ax)
    h = h + 150.0 * L.smooth(2600.0, 5200.0, r) * (0.6 + 0.4 * nz.fbm(X / 900.0, Y / 900.0, 3))
    # spurs and gullies down the slopes and the mountains (not on the cliffs' faces), and the ground's small roughness
    face_zone = cm * L.smooth(fr - 60.0, fr - 30.0, r) * (1.0 - L.smooth(fr + 30.0, fr + 80.0, r))
    steep = L.smooth(40.0, 160.0, h) * (1.0 - face_zone)
    rav = nz2.ridged(th * 26.0, r / 520.0, 5) - 0.45
    h = h + (60.0 * rav * steep + 14.0 * (nz.fbm(X / 220.0, Y / 220.0, 4) - 0.5)) * L.smooth(0.0, 300.0, u)
    # the river: a broad low valley, and in it the river's channel
    dx = X - axis_x(Y)
    rx = dx / (river_w(Y) + 0.06 * np.maximum(Y - 900.0, 0.0) + 12.0)
    valley = np.exp(-rx * rx)
    h = h * (1.0 - 0.93 * valley) + QUAY * valley
    h = np.maximum(h, QUAY)
    h = np.where(np.abs(dx) < river_w(Y), -4.0, h)
    ramp = L.smooth(0.0, 9.0, u)
    return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * ramp)


def mount_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    side = 0.40 + 0.60 * L.smooth(0.05, 0.56, np.abs(th))
    rg = nz.ridged(X / 2600.0 + 5.1, Y / 2600.0 + 0.7, 7)
    gul = nz2.ridged(X / 650.0 + 2.0, Y / 650.0 + 8.0, 4)
    # the high peaks: one far in the valley's line, seen through it, sharp; massifs on either side
    peaks = (1150.0 * g(th, -0.50, 0.09) * np.exp(-((r - 11000.0) / 2200.0) ** 2)
             + 1200.0 * g(th, 0.52, 0.09) * np.exp(-((r - 12500.0) / 2400.0) ** 2)
             + 1250.0 * g(th, 0.015, 0.035) * np.exp(-((r - 15500.0) / 2000.0) ** 2))
    peaks = peaks * (0.30 + 1.10 * nz2.ridged(X / 1300.0 + 1.7, Y / 1300.0 + 6.2, 6) ** 1.4)
    h = (240.0 + 1350.0 * rg * side + 150.0 * gul * side + peaks) * L.smooth(4200.0, 8000.0, r)
    return h - 30.0


def gz(x, y):
    return float(land_h(np.array(x), np.array(y)))


if MODE == 'skyline':
    # the highest elevation of the land at each bearing (degrees), the mountains too
    for t in np.arange(-0.78, 0.79, 0.04):
        rs = np.linspace(660.0, 6000.0, 1800)
        e1 = np.degrees(np.arctan2(land_h(rs * np.sin(t), rs * np.cos(t)) - L.CAM_H, rs)).max()
        rm = np.linspace(4300.0, 24000.0, 500)
        hm = mount_h(rm * np.sin(t), rm * np.cos(t)) - rm * rm / (2 * 6371000.0)
        e2 = np.degrees(np.arctan2(hm, rm)).max()
        print('bearing %6.2f (%6.1f deg): land %5.2f  mountains %5.2f' % (t, math.degrees(t), e1, e2))
    sys.exit(0)

sc = L.reset()
L.setup_camera(sc)


# ---------- materials ----------
def falls_mat():
    """the falls: pale water in streaks down the sheet (the dark rock showing between them), catching the moon, with a
    faint silver sheen of their own (seen in the lamps' own render)"""
    m = L.new_mat('falls')
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    geo = N.n('ShaderNodeNewGeometry')
    mp = N.n('ShaderNodeMapping', geo.outputs['Position'])
    mp.inputs['Scale'].default_value = (1.4, 1.4, 0.10)
    streak = N.n('ShaderNodeTexNoise', mp.outputs[0], None, 1.6, 6.0, 0.62)
    fine = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.9, 4.0, 0.55)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.80, 0.84, 0.90, 1.0)
    b.inputs['Roughness'].default_value = 0.45
    e = N.n('ShaderNodeEmission')
    e.inputs['Color'].default_value = (0.80, 0.88, 1.0, 1.0)
    N.link(L.eye_only(N, N.math('MULTIPLY', N.math('MULTIPLY', fine.outputs['Factor'], 0.30), fc)), e.inputs['Strength'])
    a = N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0])
    # the sheet breaks into streaks, more so at its edges (the attribute 'edge': 0 in the middle, 1 at the edges): the
    # water where the streak is over the cut, a thin veil between
    ed = N.n('ShaderNodeAttribute', attribute_name='edge').outputs['Factor']
    cut = N.math('ADD', 0.47, N.math('MULTIPLY', ed, 0.10))
    w = N.math('MULTIPLY', N.math('SUBTRACT', streak.outputs['Factor'], cut), 7.0)
    w = N.math('MINIMUM', N.math('MAXIMUM', w, 0.0), 1.0)
    alpha = N.math('ADD', N.math('MULTIPLY', w, 0.92), N.math('MULTIPLY', N.math('SUBTRACT', 1.0, ed), 0.10))
    tr = N.n('ShaderNodeBsdfTransparent')
    mix = N.n('ShaderNodeMixShader', alpha, tr.outputs[0], a.outputs[0])
    N.link(mix.outputs[0], N.out.inputs['Surface'])
    return m


def river_mat():
    """the river: dark, still enough to mirror the lamps"""
    m = L.new_mat('river')
    N = L.Nodes(m)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.010, 0.013, 0.016, 1.0)
    b.inputs['Roughness'].default_value = 0.10
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def loggia_mat(name, colour, E=1.2, share=0.70):
    """the inner walls of the galleries: lit warm from within, bay by bay (most bays lit)"""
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
    e.inputs['Color'].default_value = (1.0, 0.70, 0.42, 1.0)
    N.link(L.eye_only(N, N.math('MULTIPLY', N.math('MULTIPLY', lit, N.math('ADD', 0.5, N.math('MULTIPLY', bid, 0.7))), N.math('MULTIPLY', fw, E))), e.inputs['Strength'])
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = colour
    b.inputs['Roughness'].default_value = 0.85
    a = N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0])
    N.link(a.outputs[0], N.out.inputs['Surface'])
    return m


def city_field(X, Y):
    """how thickly the city is built at each place (0..1), and what is known of the place on the way: round the head of
    the lake and up the slopes on both sides, in clusters among gardens, thinning upwards; never in the river, on the
    cliffs or above the slopes"""
    TH, RR = L.bearing_dist(X, Y)
    U = RR - shore_r(TH)
    Z = land_h(X, Y)
    dxr = np.abs(X - axis_x(Y)) - river_w(Y)
    TJ = TH + 0.07 * (nz.fbm(X / 300.0 + 5.0, Y / 300.0, 3) - 0.5)
    mask = L.smooth(-0.66, -0.52, TJ) * (1.0 - L.smooth(0.52, 0.64, TJ))
    near_river = np.exp(-np.maximum(dxr, 0.0) / 350.0)
    near_bay = np.exp(-np.maximum(U - 30.0, 0.0) / 450.0)
    dens = np.clip(0.30 + 0.70 * np.maximum(near_river, 0.70 * near_bay), 0.0, 1.0) * np.exp(-np.maximum(Z - 30.0, 0.0) / 120.0) * mask
    dens *= np.clip(0.45 + 1.1 * (nz2.fbm(X / 220.0, Y / 220.0, 3) - 0.2), 0.0, 1.0)
    dens *= RR < cliff_line(TH) - 45.0
    dens *= (Z < 205.0) & (U > 6.0) & (dxr > 4.0)
    return dens, TH, RR, U, Z, dxr, near_river, near_bay


def urban(X, Y):
    """where the ground is paved: the quays, and the lanes and courts where the city is thickest"""
    th, r = L.bearing_dist(X, Y)
    u = r - shore_r(th)
    quay = (1.0 - L.smooth(10.0, 18.0, u)) * (1.0 - L.smooth(0.58, 0.66, np.abs(th)))
    return np.maximum(quay, np.clip(city_field(X, Y)[0] * 1.4 - 0.25, 0.0, 1.0))


# the ground: soil and grass, rock on the steep faces and the cliffs, paving on the quays and in the city, snow up high
M_LAND = LR.ground('land', (0.056, 0.055, 0.048), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.032, 0.044, 0.028),
                   grass_share=0.72, rock=('rock_face',), rock_col=(0.22, 0.215, 0.20), rock_scale=24.0, rock_var=(24.0, 0.55, 0.45),
                   snow_from=640.0, blend=('urb', (0.24, 0.23, 0.21), ('large_sandstone_blocks_01',)), relief=(5.0, 0.30))
M_MOUNT = LR.ground('mount', (0.052, 0.053, 0.058), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.030, 0.040, 0.030),
                    grass_share=0.45, rock=('rock_face', 'cliff_side'), rock_col=(0.12, 0.12, 0.125), rock_scale=30.0,
                    rock_var=(300.0, 0.35, 0.25), snow_from=1050.0, macro=0.35, relief=(60.0, 0.35))
M_FALLS = falls_mat()
M_RIVER = river_mat()
M_LOGGIA = loggia_mat('elf_loggia', (0.52, 0.50, 0.46, 1.0))
MATS = LR.materials('elf_', stone=('white_sandstone_blocks_02', 'large_sandstone_blocks_01', 'white_sandstone_blocks_02'))

# the windows: tall and close set, as the elves build; about a third lit, warm gold, a few silver; no shutters, no doors
GLOWS = (WARM,) * 3 + (WARM2,) * 4 + (GOLD,) * 3 + (SILVER,) * 2
ELF = LR.style(storey=4.4, win=(0.80, 1.05), ratio=(2.4, 3.0), space=(2.1, 2.7), p_ground=0.80, p_upper=0.90, door=(1e9, 1e9),
               lit=0.36, shut=0.0, E=1.4, g_sill=0.8, g_k=1.0, depth=0.45, lamps=GLOWS)
HALL = dict(ELF, storey=5.2, win=(0.95, 1.25), ratio=(2.6, 3.2), space=(2.4, 3.0), lit=0.42)
TOWER = dict(ELF, storey=5.6, space=(2.4, 3.2), lit=0.42)
# the stone: pale, a little warm or a little cool; the roofs: slate, verdigris, dark slate, a few of old copper and shingle
STONES = [(0.70, 0.68, 0.62), (0.66, 0.65, 0.62), (0.72, 0.69, 0.60), (0.62, 0.62, 0.60), (0.74, 0.71, 0.64)]
ROOFS = [(0.10, 0.13, 0.14), (0.12, 0.17, 0.16), (0.09, 0.11, 0.13), (0.14, 0.24, 0.21), (0.20, 0.15, 0.11), (0.11, 0.12, 0.16)]
ROOF_W = [4, 3, 3, 2, 1, 2]

# ---------- the land ----------
print('land', flush=True)
# the land's points: closer together near the eye and where the city stands; much closer through the cliffs (every
# 1.2 m in distance, every 2 m along them), so that their rises are sheer and their ledges narrow
ths = np.linspace(-0.90, 0.90, 1500)
ths = np.unique(np.concatenate([ths, np.arange(CLIFF_L[0] - 0.04, CLIFF_L[1] + 0.04, 0.001),
                                np.arange(CLIFF_R[0] - 0.04, CLIFF_R[1] + 0.04, 0.001)]))
rs = 650.0 + (6000.0 - 650.0) * np.linspace(0.0, 1.0, 520) ** 1.6
rs = np.unique(np.round(np.concatenate([rs, np.arange(1935.0, 2255.0, 1.2), np.arange(860.0, 1935.0, 4.0)]), 2))
print('  land points %d x %d' % (len(ths), len(rs)), flush=True)
L.polar_terrain('land', 0, 0, 0, 0, 0, 0, land_h, M_LAND, attrs={'urb': urban}, ths=ths, rs=rs)
L.polar_terrain('mountains', -0.92, 0.92, 1600, 4300.0, 24000.0, 360, mount_h, M_MOUNT, rpow=1.25)

LA = L.Lamps()


def lamp(x, y, z, kind, colour=None):
    """the lamps of the valley, by kind: (power, bulb size, bulb brightness)"""
    p, br, be = dict(street=(60.0, 0.20, 52.0), stair=(40.0, 0.18, 50.0), quay=(85.0, 0.26, 58.0), walk=(60.0, 0.22, 55.0),
                     bridge=(50.0, 0.22, 60.0), arch=(140.0, 0.0, 0.0), lantern=(26.0, 0.20, 50.0), tree=(14.0, 0.16, 46.0),
                     inner=(80.0, 0.0, 0.0), boat=(0.0, 0.30, 30.0))[kind]
    if colour is None:
        r = rnd.random()
        colour = GOLD if r < 0.42 else (WARM2 if r < 0.74 else (WARM if r < 0.88 else SILVER))
    if br > 0:
        LA.add(x, y, z, p, colour, bulb_r=br, bulb_e=be)
    else:
        LA.add(x, y, z, p, colour, bulb_r=0.0, bulb_e=0.0)


# ---------- the builders ----------
EH = LR.Builder(seed=61, kind=LR.STONE, col=STONES[0], open_style=ELF)     # the halls, houses and towers, with their windows
EH.cur.update(pitch=LR.TILES, pcol=ROOFS[0])
PS = LR.Builder(seed=62, kind=LR.STONE, col=(0.62, 0.60, 0.55))            # plain stone: columns, terraces, balustrades
SB = LR.Builder(seed=63, kind=LR.STONE, col=(0.60, 0.58, 0.53))            # the bridges
QW = LR.Builder(seed=64, kind=LR.STONE, col=(0.46, 0.44, 0.40))            # the walls of the quays and of the river
PL = L.Builder()                                                           # the lit inner walls of the galleries


def swept_roof(B, cx, cy, zt, w, d, yaw, rh, over=1.2, sweep=1.8, bid=0.0, rings=6):
    """an elven roof: hipped, its slopes swept (shallow at the eaves, steep to the ridge), its eaves well out. A square
    plan makes a swept spire"""
    c, s = math.cos(yaw), math.sin(yaw)
    hw, hd = w / 2.0 + over, d / 2.0 + over
    m = min(hw, hd)
    verts, faces = [], []
    for k in range(rings + 1):
        t = k / rings
        ins = m * t
        ax, ay = max(hw - ins, 0.0), max(hd - ins, 0.0)
        z = zt - 0.25 + rh * t ** sweep
        for (x, y) in ((-ax, -ay), (ax, -ay), (ax, ay), (-ax, ay)):
            X, Y = L.rot(x, y, c, s)
            verts.append((cx + X, cy + Y, z))
    for k in range(rings):
        a, b = 4 * k, 4 * (k + 1)
        for j in range(4):
            faces.append([a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j])
    pk, pc = B.cur['pitch'], B.cur['pcol']
    B.add(verts, faces, None, bid, kind=pk, col=pc, lit=0.0, top=0.0)
    # the eaves' underside, so that the roof has its thickness seen from below
    B.add([(p[0], p[1], p[2] - 0.35) for p in verts[:4]][::-1], [[0, 1, 2, 3]], None, bid, kind=pk, col=pc, lit=0.0, top=0.0)


def pick_roof():
    return ROOFS[rnd.choices(range(len(ROOFS)), ROOF_W)[0]]


def hall(x, y, z, w, d, storeys, yaw, roof=None, rh=None, bid=None, sty=HALL):
    """a hall or a house: walls of pale stone with tall windows, a swept roof"""
    st = STONES[rnd.randrange(len(STONES))]
    EH.cur.update(col=tuple(c * rnd.uniform(0.95, 1.04) for c in st), open=sty)
    EH.cur['pcol'] = roof or pick_roof()
    b = rnd.random() if bid is None else bid
    h = storeys * sty['storey'] + 0.6
    L.house(EH, x, y, z, w, d, h, yaw, b, roof='flat', sink=6.0)
    swept_roof(EH, x, y, z + h, w, d, yaw, rh if rh is not None else min(w, d) * 0.60, bid=b)
    return z + h


def tower(x, y, z, side, h, yaw, rh=None, roof=None, bid=None):
    """a slender tower: square, its windows in tall rows, a swept spire"""
    st = STONES[rnd.randrange(len(STONES))]
    EH.cur.update(col=tuple(c * rnd.uniform(0.96, 1.04) for c in st), open=TOWER)
    EH.cur['pcol'] = roof or ROOFS[rnd.choice((0, 1, 3))]
    b = rnd.random() if bid is None else bid
    L.house(EH, x, y, z, side, side, h, yaw, b, roof='flat', sink=6.0)
    sp = rh if rh is not None else side * 2.6
    swept_roof(EH, x, y, z + h, side, side, yaw, sp, over=0.9, sweep=1.6, bid=b)
    return z + h + sp


def gallery(x, y, z, length, n, yaw, h=7.0):
    """a gallery: slender columns before a wall lit from within, a flat roof with a balustrade"""
    K.colonnade(PS, x, y, z, length, n, 0.40, h, yaw, rnd.random(), depth=0.0, seg=10)
    c, s = math.cos(yaw), math.sin(yaw)
    bay = length / n
    for i in range(n):
        t = -length / 2 + bay * (i + 0.5)
        X, Y = L.rot(t, 4.5, c, s)
        L.house(PL, x + X, y + Y, z, bay, 0.8, h, yaw, rnd.random(), roof='flat', sink=0.0)
    X, Y = L.rot(0.0, 2.2, c, s)
    L.house(PS, x + X, y + Y, z + h + 0.65, length + 1.2, 5.6, 0.8, yaw, 0.0, roof='flat', sink=0.0, blank=True)
    X, Y = L.rot(0.0, -0.3, c, s)
    L.house(PS, x + X, y + Y, z + h + 1.45, length + 1.2, 0.35, 1.0, yaw, 0.0, roof='flat', sink=0.0, blank=True)
    for i in range(0, n, 2):
        t = -length / 2 + bay * (i + 0.5)
        X, Y = L.rot(t, 2.4, c, s)
        lamp(x + X, y + Y, z + h * 0.55, 'inner', WARM2 if i % 4 else GOLD)


def pavilion(x, y, z, size, yaw, cols=6, h=6.0):
    """an open pavilion: slender columns in a ring, a swept roof, a lantern within"""
    for i in range(cols):
        a = 2 * math.pi * (i + 0.5) / cols + yaw
        K.column(PS, x + size * 0.5 * math.cos(a), y + size * 0.5 * math.sin(a), z, 0.30, h, seg=8)
    L.house(PS, x, y, z + h, size + 0.8, size + 0.8, 0.6, yaw, 0.0, roof='flat', sink=0.0, blank=True)
    EH.cur['pcol'] = ROOFS[rnd.choice((0, 1, 3))]
    swept_roof(EH, x, y, z + h + 0.6, size, size, yaw, size * 1.15, over=1.0, sweep=1.7)
    lamp(x, y, z + h * 0.62, 'lantern', GOLD)


def terrace(cx, cy, w, d, top):
    """a great terrace of dressed stone, its front in the lake: a balustrade round it, lanterns along its front and lights
    under its edge"""
    L.house(PS, cx, cy, -3.0, w, d, top + 3.0, 0.0, 0.0, roof='flat', sink=0.0, blank=True)
    for (ox, oy, ln, ya) in ((0.0, -d / 2 + 0.3, w, 0.0), (0.0, d / 2 - 0.3, w, 0.0),
                             (-w / 2 + 0.3, 0.0, d, math.pi / 2), (w / 2 - 0.3, 0.0, d, math.pi / 2)):
        L.house(PS, cx + ox, cy + oy, top, ln, 0.4, 1.0, ya, 0.0, roof='flat', sink=0.0, blank=True)
    n = int(w // 8)
    for k in range(n + 1):
        x = cx - w / 2 + 1.5 + k * (w - 3.0) / n
        lamp(x, cy - d / 2 - 0.4, top + 2.2, 'lantern', GOLD if k % 3 else SILVER)
        if k % 2 == 0:
            lamp(x, cy - d / 2 - 0.6, top - 3.5, 'arch', WARM2)


def faces_downhill(x, y, th):
    """the bearing a building turns to (yaw): its face down the slope; on the flat, towards the water"""
    e = 2.0
    gx = (gz(x + e, y) - gz(x - e, y)) / (2 * e)
    gy = (gz(x, y + e) - gz(x, y - e)) / (2 * e)
    gl = math.hypot(gx, gy)
    base = -th
    if gl < 0.05:
        return base
    down = math.atan2(-gx / gl, gy / gl)
    t = min(1.0, (gl - 0.05) / 0.25)
    d = (down - base + math.pi) % (2 * math.pi) - math.pi
    d = max(-1.1, min(1.1, d))
    return base + d * t


# ---------- the great pieces: the two terraces at the river's mouth and the bridge between them ----------
print('halls', flush=True)
TOPS = {}
KEEP = []          # places the houses keep out of: (x, y, radius)
y_mouth = float(shore_r(np.array(TH_R))) * math.cos(TH_R)
ax_m = float(axis_x(np.array(y_mouth + 30.0)))
w_m = float(river_w(np.array(y_mouth)))


def front_y(x):
    """the shore's distance straight ahead at x, near the river's mouth"""
    t = math.atan2(x, y_mouth)
    return float(shore_r(np.array(t))) * math.cos(t)


# the left terrace, the high hall's: 66 m along the shore, 52 deep, its floor 12 m over the water, its front in the lake
TL_W, TL_D, TL_Z = 66.0, 52.0, 12.0
TL_X = ax_m - w_m - 16.0 - TL_W / 2
TL_Y = front_y(TL_X) - 2.0 + TL_D / 2
terrace(TL_X, TL_Y, TL_W, TL_D, TL_Z)
TOPS['high hall'] = hall(TL_X - 6.0, TL_Y + 12.0, TL_Z, 40.0, 20.0, 3, 0.0, rh=14.0, roof=ROOFS[3])
TOPS['high tower'] = tower(TL_X + 22.0, TL_Y + 14.0, TL_Z, 9.5, 50.0, 0.0, rh=22.0, roof=ROOFS[1])
gallery(TL_X - 4.0, TL_Y - 16.0, TL_Z, 44.0, 12, 0.0)
pavilion(TL_X - 27.0, TL_Y - 15.0, TL_Z, 7.5, 0.0)
KEEP.append((TL_X, TL_Y, 0.5 * math.hypot(TL_W, TL_D) + 6.0))
# the right terrace: smaller, a hall, a slimmer tower, a pavilion and a gallery
TR_W, TR_D, TR_Z = 54.0, 44.0, 12.0
TR_X = ax_m + w_m + 16.0 + TR_W / 2
TR_Y = front_y(TR_X) - 2.0 + TR_D / 2
terrace(TR_X, TR_Y, TR_W, TR_D, TR_Z)
TOPS['right hall'] = hall(TR_X + 6.0, TR_Y + 10.0, TR_Z, 28.0, 15.0, 2, 0.0, rh=11.0, roof=ROOFS[0])
TOPS['right tower'] = tower(TR_X - 17.0, TR_Y + 12.0, TR_Z, 7.5, 34.0, 0.0, rh=17.0, roof=ROOFS[3])
gallery(TR_X + 2.0, TR_Y - 13.0, TR_Z, 36.0, 10, 0.0)
pavilion(TR_X + 21.0, TR_Y - 12.0, TR_Z, 7.0, 0.0)
KEEP.append((TR_X, TR_Y, 0.5 * math.hypot(TR_W, TR_D) + 6.0))
print('  terraces at x %.0f and %.0f, y %.0f and %.0f' % (TL_X, TR_X, TL_Y, TR_Y), flush=True)

# the quays round the lake: lanterns on posts, trees between them; long galleries lit from within; boats with lanterns
QUAY_TREES = []
th = -0.62
while th < 0.62:
    t2 = th + rnd.uniform(-0.003, 0.003)
    r = float(shore_r(np.array(t2))) + 5.0
    x, y = polar(t2, r)
    clear = abs(x - float(axis_x(np.array(y)))) > float(river_w(np.array(y))) + 4.0
    clear = clear and all(math.hypot(x - kx, y - ky) > kr for (kx, ky, kr) in KEEP)
    if clear and rnd.random() < 0.88:
        lamp(x, y, QUAY + 4.0, 'quay', GOLD if rnd.random() < 0.7 else (WARM2 if rnd.random() < 0.7 else SILVER))
        QUAY_TREES.append(polar(t2 + 0.006, r + 6.0))
    th += 0.0125 * rnd.uniform(0.85, 1.15)
GALLERIES = []
for t in (-0.42, -0.30, -0.19, 0.21, 0.32, 0.44):
    r = float(shore_r(np.array(t))) + 16.0
    x, y = polar(t, r)
    z = gz(x, y)
    if z < 12.0:
        gallery(x, y, z, 36.0, 10, -t)
        GALLERIES.append((x, y))
        KEEP.append((x, y, 24.0))
for k in range(16):
    t2 = rnd.uniform(-0.40, 0.42)
    r = float(shore_r(np.array(t2))) - rnd.uniform(14.0, 90.0)
    lamp(r * math.sin(t2), r * math.cos(t2), rnd.uniform(1.4, 2.4), 'boat', GOLD if rnd.random() < 0.75 else SILVER)


# the walls of the quays and of the river
def wall_strip(B, line, z0, z1):
    """a wall along a line of (x, y) points, from z0 up to z1"""
    v, f = [], []
    for k, (x, y) in enumerate(line):
        v += [(x, y, z0), (x, y, z1)]
        if k:
            a = 2 * (k - 1)
            f.append([a, a + 2, a + 3, a + 1])
    if f:
        B.add(v, f, None, 0.0)


run = []
for t2 in np.linspace(-0.64, 0.64, 1000):
    r = float(shore_r(np.array(t2)))
    x, y = polar(t2, r)
    if abs(x - float(axis_x(np.array(y)))) < float(river_w(np.array(y))) - 1.0:
        if len(run) > 1:
            wall_strip(QW, run, -3.0, QUAY + 0.35)
        run = []
    else:
        run.append((x, y))
if len(run) > 1:
    wall_strip(QW, run, -3.0, QUAY + 0.35)
R_MOUTH = y_mouth
for side in (-1, 1):
    wall_strip(QW, [(float(axis_x(np.array(yy))) + side * float(river_w(np.array(yy))), yy) for yy in np.arange(R_MOUTH - 6.0, 3400.0, 6.0)],
               -3.0, QUAY + 0.35)

# ---------- the bridges ----------
print('bridges', flush=True)


def bridge(yc, xa, xb, deck, n, width=8.0, low=QUAY - 6.0, ends=False):
    """a bridge across the river at distance yc, from xa to xb, its deck at `deck`: n pointed arches on slender piers, a
    parapet each side with lanterns, a light under each arch; ends: steps down to the ground at each end"""
    if ends:
        for sgn, xe in ((-1.0, xa), (1.0, xb)):
            g0 = gz(xe + sgn * 13.0, yc)
            for k in range(5):
                top = deck - (deck - g0) * (k + 1) / 6.0
                L.house(SB, xe + sgn * (1.25 + 2.5 * k), yc, g0 - 2.0, 2.5, width, top - g0 + 2.0, 0.0, 0.0, roof='flat', sink=0.0,
                        blank=True)
    span = (xb - xa) / n
    pier = span * 0.12
    yf, yb = yc - width / 2, yc + width / 2
    L.house(SB, (xa + xb) / 2, yc, deck - 1.8, xb - xa, width, 1.8, 0.0, 0.0, roof='flat', sink=0.0)
    for yy in (yf + 0.3, yb - 0.3):
        L.house(SB, (xa + xb) / 2, yy, deck, xb - xa, 0.4, 1.0, 0.0, 0.0, roof='flat', sink=0.0)
    # the arches: pointed (two arcs meeting at the top), flattened where the deck is low
    R_K = 1.342
    for i in range(n):
        a = xa + i * span + pier / 2
        b = xa + (i + 1) * span - pier / 2
        xm, R = (a + b) / 2, (b - a) / 2
        rise = min(R * R_K, deck - 2.6 - (low + 1.2))
        spring = deck - 2.6 - rise
        for xp in ((xa + i * span,) + ((xb,) if i == n - 1 else ())):
            L.house(SB, xp, yc, low, pier, width + 1.4, spring - low + 1.0, 0.0, 0.0, roof='flat', sink=0.0)
        KK = 18
        verts, faces = [], []
        for y in (yf, yb):
            for k in range(KK + 1):
                xx = xm - R + 2.0 * R * k / KK
                q = abs(xx - xm)              # each half an arc of radius 1.4 R from beyond the middle
                zz = spring + rise * (math.sqrt(max((1.4 * R) ** 2 - (q + 0.4 * R) ** 2, 0.0)) / (R * R_K))
                verts.append((xx, y, zz))
                verts.append((xx, y, deck - 1.8))
        for k in range(KK):
            for o in (0, 1):
                base = o * (KK + 1) * 2
                faces.append([base + 2 * k, base + 2 * k + 2, base + 2 * k + 3, base + 2 * k + 1])
            faces.append([2 * k, (KK + 1) * 2 + 2 * k, (KK + 1) * 2 + 2 * k + 2, 2 * k + 2])
        SB.add(verts, faces, None, 0.0)
        lamp(xm, yf - 1.2, max(spring - 1.0, low + 2.0), 'arch', WARM2)
    x = xa + 4.0
    k = 0
    while x < xb - 3.0:
        for yy in (yf + 0.3, yb - 0.3):
            lamp(x, yy, deck + 2.6, 'bridge', GOLD if k % 3 else SILVER)
        k += 1
        x += 11.0


# the great bridge between the terraces, at their floor's height, over the river's mouth
yg = 0.5 * (TL_Y + TR_Y)
bridge(yg, TL_X + TL_W / 2 - 1.0, TR_X - TR_W / 2 + 1.0, TL_Z + 0.3, 4, width=9.0)
# up the valley, two footbridges with steps at either end
for yy in (1650.0, 2450.0):
    axx = float(axis_x(np.array(yy)))
    ww = float(river_w(np.array(yy)))
    bridge(yy, axx - ww - 6.0, axx + ww + 6.0, QUAY + 6.0, 3, width=5.0, ends=True)
    KEEP.append((axx, yy, ww + 30.0))

# ---------- the falls ----------
print('falls', flush=True)
FV, FF, FE = [], [], []
FALL_XY = []


def falls(th0, w0, w1, run=120.0):
    """a fall from the top of the cliff at bearing th0: over the edge, straight towards the eye, down the face to its
    foot, then down the steepest way as a cascade (until the slope eases): a sheet of water three strips wide, wider as
    it falls, its edges ragged, narrower in the cascade"""
    fr = float(cliff_line(np.array(th0)))
    # the edge: coming in towards the eye over the top, the first place where the ground falls away sharply; the water
    # starts 3 m behind it
    rr = np.arange(fr + 80.0, fr - 40.0, -0.5)
    zz = land_h(rr * math.sin(th0), rr * math.cos(th0))
    sharp = (zz[:-4] - zz[4:]) > 3.0
    r0 = float(rr[max(int(np.argmax(sharp)) - 6, 0)]) if sharp.any() else fr + 40.0
    x, y = polar(th0, r0)
    pts = []
    foot = fr - 26.0
    walked, best, since = 0.0, 1e9, 0
    for step in range(2500):
        z = gz(x, y)
        e = 0.8
        gx = (gz(x + e, y) - gz(x - e, y)) / (2 * e)
        gy = (gz(x, y + e) - gz(x, y - e)) / (2 * e)
        th, r = math.atan2(x, y), math.hypot(x, y)
        pts.append((x, y, z, gx, gy, walked))
        gl = math.hypot(gx, gy)
        if z < best - 0.3:
            best, since = z, 0
        else:
            since += 1
        if z < QUAY + 1.5 or r < float(shore_r(np.array(th))) + 4.0 or since > 40 or (r <= foot and (walked > run or gl < 0.22)):
            break
        if r > foot:
            x -= 0.6 * x / r
            y -= 0.6 * y / r
        else:
            x -= 1.4 * gx / max(gl, 1e-6)
            y -= 1.4 * gy / max(gl, 1e-6)
            walked += 1.4
    if len(pts) < 4:
        return 0
    P = np.array([(p[0], p[1], p[2]) for p in pts])
    z0 = pts[0][2]
    drop = max(z0 - min(p[2] for p in pts if p[5] == 0.0), 1.0)
    n0 = len(FV)
    ph = rnd.uniform(0.0, 6.0)
    for k, (x, y, z, gx, gy, wk) in enumerate(pts):
        a = P[max(k - 1, 0)]
        b = P[min(k + 1, len(P) - 1)]
        t = b - a
        t /= max(np.linalg.norm(t), 1e-6)
        nrm = np.array((-gx, -gy, 1.0))
        nrm /= np.linalg.norm(nrm)
        sd = np.cross(t, nrm)
        sl = np.linalg.norm(sd)
        sd = sd / sl if sl > 1e-6 else np.array((1.0, 0.0, 0.0))
        w = (w0 + (w1 - w0) * min(max(z0 - z, 0.0) / drop, 1.0) ** 0.7) * (1.0 - 0.45 * L.smooth(0.0, 80.0, wk))
        w *= 1.0 + 0.16 * math.sin(0.55 * k + ph) + 0.08 * math.sin(1.7 * k + 2.0 * ph)
        p = np.array((x, y, z)) + nrm * 1.1
        for j, f in enumerate((-0.5, -0.17, 0.17, 0.5)):
            FV.append(tuple(p + sd * w * f))
            FE.append(1.0 if j in (0, 3) else 0.0)
    for k in range(len(pts) - 1):
        a = n0 + 4 * k
        for j in range(3):
            FF.append([a + j, a + j + 1, a + 4 + j + 1, a + 4 + j])
    # the pool at the foot: silver lanterns by it
    x, y = pts[-1][0], pts[-1][1]
    for (ox, oy) in ((7.0, -9.0), (-8.0, -7.0)):
        lamp(x + ox, y + oy, gz(x + ox, y + oy) + 2.5, 'lantern', SILVER)
    FALL_XY.extend((p[0], p[1]) for p in pts[::3])
    return round(z0 - pts[-1][2])


drops = [falls(t, a, b) for (t, a, b) in FALLS]
if FF:
    # the falls' faces with 'edge' (1 at the sheet's edges) on each corner, as a point value
    L.mesh_object('falls', np.array(FV), np.array(FF), M_FALLS, point_attrs={'edge': ('FLOAT', np.array(FE))})
print('  falls: drops (m)', drops, flush=True)

# the river: a dark ribbon of water in its channel, from far up the valley down to the lake (level with it there)
RV, RF = [], []
for yy in np.arange(R_MOUTH - 6.0, 3400.0, 6.0):
    xc = float(axis_x(np.array(yy)))
    w = float(river_w(np.array(yy))) - 0.5
    z = 0.03 + (QUAY - 1.2) * float(L.smooth(R_MOUTH + 60.0, R_MOUTH + 400.0, yy))
    RV += [(xc - w, yy, z), (xc + w, yy, z)]
for k in range(len(RV) // 2 - 1):
    a = 2 * k
    RF.append([a, a + 1, a + 3, a + 2])
L.mesh_object('river', np.array(RV), np.array(RF), M_RIVER)

# the river walks: lanterns along both banks
for side in (-1, 1):
    yy = R_MOUTH + 70.0
    while yy < 3000.0:
        x = float(axis_x(np.array(yy))) + side * (float(river_w(np.array(yy))) + 4.0)
        if rnd.random() < 0.86:
            lamp(x, yy, QUAY + 3.6, 'walk')
            QUAY_TREES.append((x + side * 6.0, yy + 9.0))
        yy += 24.0 * rnd.uniform(0.85, 1.15)

# ---------- the paths: one along each terrace of the slopes, a lantern every 25 to 35 m where the city is; stairs ----------
print('paths', flush=True)
th_g = np.linspace(-0.66, 0.66, 2800)
r_g = np.linspace(900.0, 2150.0, 900)
TG, RG = np.meshgrid(th_g, r_g)
XG, YG = RG * np.sin(TG), RG * np.cos(TG)
HG = land_h(XG, YG)
DG = city_field(XG, YG)[0]
cols = np.arange(len(th_g))
n_lane = 0
for k in range(1, 17):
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
            if dd[j] > 0.12 and rnd.random() < 0.9:
                lamp(xx[j], yy[j], z + 3.6, 'street')
                n_lane += 1
n_stair = 0
ths_ = -0.62
while ths_ < 0.62:
    ths_ += rnd.uniform(0.035, 0.06)
    rr = float(shore_r(np.array(ths_))) + 12.0
    zl = -99.0
    k = 0
    while rr < 2100.0:
        x, y = polar(ths_, rr)
        f = city_field(np.array(x), np.array(y))
        z = float(f[4])
        if float(f[0]) < 0.10 or z > 198.0:
            if k > 0:
                break
            rr += 6.0
            continue
        if z - zl > 7.0:
            off = 3.5 * math.sin(k * 1.3)
            lamp(x + off * math.cos(ths_), y - off * math.sin(ths_), z + 3.4, 'stair')
            zl = z
            k += 1
            n_stair += 1
        rr += 3.0
print('  path lanterns', n_lane, 'stair lanterns', n_stair, flush=True)

# ---------- the halls and houses of the city on its slopes ----------
print('houses', flush=True)
lamp_xy = cKDTree(np.array([(it[0], it[1]) for it in LA.items]))
fall_xy = cKDTree(np.array(FALL_XY)) if FALL_XY else None
step = 9.5
xs = np.arange(-1900.0, 1900.0, step)
ys = np.arange(800.0, 2150.0, step)
GX, GY = np.meshgrid(xs, ys)
GX = GX + (np.random.RandomState(4).rand(*GX.shape) - 0.5) * step * 0.8
GY = GY + (np.random.RandomState(5).rand(*GY.shape) - 0.5) * step * 0.8
dens, TH, RR, U, Z, dxr, near_river, near_bay = city_field(GX, GY)
e = 1.6
slope = np.hypot((land_h(GX + e, GY) - land_h(GX - e, GY)) / (2 * e), (land_h(GX, GY + e) - land_h(GX, GY - e)) / (2 * e))
band = np.mod(Z, 12.0) / 12.0
ok = (U > 14.0) & (dxr > 9.0) & (slope < 0.80) & (Z > 2.0) & (Z < 202.0) & ((band > 0.17) | (Z < 14.0))
pick = ok & (np.random.RandomState(6).rand(*GX.shape) < np.clip(dens * 0.80, 0.0, 0.85))
n_h = n_t = n_skip = 0
HOUSE_XY = []
for cx, cy, z0, th in zip(GX[pick], GY[pick], Z[pick], TH[pick]):
    if any(math.hypot(cx - kx, cy - ky) < kr for (kx, ky, kr) in KEEP):
        n_skip += 1
        continue
    if fall_xy is not None and fall_xy.query_ball_point((cx, cy), 20.0):
        n_skip += 1
        continue
    kind = rnd.random()
    if kind < 0.08:
        w = d = rnd.uniform(6.0, 8.0)
    elif kind < 0.32:
        w, d = rnd.uniform(16.0, 24.0), rnd.uniform(10.0, 13.0)
    else:
        w, d = rnd.uniform(8.0, 13.0), rnd.uniform(7.5, 10.0)
    if lamp_xy.query_ball_point((cx, cy), 0.5 * math.hypot(w, d) + 1.0):
        n_skip += 1
        continue
    yaw = faces_downhill(cx, cy, th) + rnd.uniform(-0.10, 0.10)
    if kind < 0.08:
        tower(cx, cy, z0, w, rnd.uniform(18.0, 32.0) * (1.0 - 0.3 * L.smooth(100.0, 190.0, z0)), yaw)
        n_t += 1
    elif kind < 0.32:
        hall(cx, cy, z0, w, d, rnd.choice((2, 2, 3)), yaw, sty=HALL)
        n_h += 1
    else:
        hall(cx, cy, z0, w, d, rnd.choice((1, 2, 2, 2, 3)), yaw, sty=ELF)
        n_h += 1
    HOUSE_XY.append((cx, cy))
print('  halls and houses %d, towers %d, skipped %d' % (n_h, n_t, n_skip), flush=True)
house_xy = cKDTree(np.array(HOUSE_XY))

# lanterns hung in the trees of the gardens, among the houses
n_tl = 0
for k in range(1400):
    x, y = rnd.uniform(-1300.0, 1300.0), rnd.uniform(900.0, 2050.0)
    if float(city_field(np.array(x), np.array(y))[0]) < 0.10 or house_xy.query_ball_point((x, y), 6.0):
        continue
    lamp(x, y, gz(x, y) + rnd.uniform(4.0, 9.0), 'tree', GOLD if rnd.random() < 0.7 else SILVER)
    n_tl += 1
print('  tree lanterns', n_tl, flush=True)
# far up the valley: a few halls' lights among the trees
for k in range(26):
    yy = rnd.uniform(2300.0, 4400.0)
    xx = float(axis_x(np.array(yy))) + rnd.choice((-1, 1)) * rnd.uniform(60.0, 380.0)
    z = gz(xx, yy)
    if z < 4.0:
        continue
    for j in range(rnd.randint(2, 6)):
        x, y = xx + rnd.gauss(0.0, 14.0), yy + rnd.gauss(0.0, 14.0)
        LA.add(x, y, gz(x, y) + 4.0, 0.0, GOLD if rnd.random() < 0.7 else SILVER, bulb_r=0.45 + yy / 9000.0, bulb_e=28.0)

# ---------- trees: woods above the city and over the cliffs, gardens among the houses, trees along the quays ----------
print('trees', flush=True)
lamp_xy = cKDTree(np.array([(it[0], it[1]) for it in LA.items]))
TP = LR.Plants(sc)
NT = 150000
tx = np.random.RandomState(8).uniform(-2700.0, 2700.0, NT)
ty = np.random.RandomState(9).uniform(880.0, 4600.0, NT)
tth, trr = L.bearing_dist(tx, ty)
tu = trr - shore_r(tth)
tz = land_h(tx, ty)
e = 1.2
tsl = np.hypot(land_h(tx + e, ty) - land_h(tx - e, ty), land_h(tx, ty + e) - land_h(tx, ty - e)) / (2 * e)
tdx = np.abs(tx - axis_x(ty))
tcity = city_field(tx, ty)[0]
fr_t = cliff_line(tth)
on_face = (cliff_mask(tth) > 0.2) & (trr > fr_t - 40.0) & (trr < fr_t + 45.0)
ok = (tu > 9.0) & (tsl < 0.9) & (tdx > river_w(ty) + 5.0) & (np.abs(tth) < 0.86) & (tz > QUAY + 0.5) & (~on_face)
wood = (0.50 + 0.50 * L.smooth(0.30, 0.60, nz.fbm(tx / 380.0, ty / 380.0, 4))) * L.smooth(60.0, 150.0, tz) * (1.0 - L.smooth(560.0, 680.0, tz))
wood = wood * (1.0 - L.smooth(0.0, 0.05, tcity))
keep = ok & (np.random.RandomState(10).rand(NT) < wood * 0.85)
gard = ok & (~keep) & (np.random.RandomState(12).rand(NT) < 0.42 * (tcity > 0.004) * (1.0 - np.clip(tcity * 1.4, 0.0, 0.8)))
n_b = n_f = n_g = 0
for x, y, z in zip(tx[keep], ty[keep], tz[keep]):
    if fall_xy is not None and fall_xy.query_ball_point((x, y), 10.0):
        continue
    if z > 260.0 or rnd.random() < 0.35:
        TP.place('fir', x, y, z - 0.5, rnd.uniform(12.0, 22.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.04), squash=rnd.uniform(0.8, 1.1))
        n_f += 1
    else:
        TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z - 0.3, rnd.uniform(12.0, 20.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.05))
        n_b += 1
for x, y, z in zip(tx[gard], ty[gard], tz[gard]):
    if house_xy.query_ball_point((x, y), 8.0) or lamp_xy.query_ball_point((x, y), 3.0):
        continue
    if fall_xy is not None and fall_xy.query_ball_point((x, y), 10.0):
        continue
    if rnd.random() < 0.62:
        TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z - 0.3, rnd.uniform(8.0, 16.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.05))
    else:
        # a slender fir, drawn in to a column
        TP.place('fir', x, y, z - 0.5, rnd.uniform(10.0, 18.0), rnd.uniform(0, 2 * math.pi), 0.0, squash=rnd.uniform(0.30, 0.42))
    n_g += 1
for (x, y) in QUAY_TREES:
    TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, gz(x, y) - 0.3, rnd.uniform(8.0, 12.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.04))
# shrubs and small pines on the cliffs' ledges, in lines along them (as on any great cliff)
NS = 90000
sth = np.concatenate([np.random.RandomState(13).uniform(-0.80, CLIFF_L[1], NS // 2),
                      np.random.RandomState(16).uniform(CLIFF_R[0], 0.80, NS // 2)])
srr = cliff_line(sth) + np.random.RandomState(14).uniform(-30.0, 45.0, len(sth))
sx, sy = srr * np.sin(sth), srr * np.cos(sth)
sz = land_h(sx, sy)
e = 0.35
sl = np.hypot(land_h(sx + e, sy) - land_h(sx - e, sy), land_h(sx, sy + e) - land_h(sx, sy - e)) / (2 * e)
fz_ = land_h((cliff_line(sth) - 60.0) * np.sin(sth), (cliff_line(sth) - 60.0) * np.cos(sth))
ledge = (sl < 0.55) & (sz > fz_ + 25.0) & (cliff_mask(sth) > 0.5)
idx = np.nonzero(ledge)[0]
idx = idx[np.random.RandomState(15).permutation(len(idx))[:1400]]
n_l = 0
for x, y, z in zip(sx[idx], sy[idx], sz[idx]):
    if fall_xy is not None and fall_xy.query_ball_point((x, y), 8.0):
        continue
    if rnd.random() < 0.6:
        TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z - 0.3, rnd.uniform(2.5, 5.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.08))
    else:
        TP.place('fir', x, y, z - 0.4, rnd.uniform(4.0, 8.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.08), squash=rnd.uniform(0.7, 1.0))
    n_l += 1
print('  trees: broad', n_b, 'firs', n_f, 'in gardens', n_g, 'by the water', len(QUAY_TREES), 'on the ledges', n_l, flush=True)

EH.obj('halls', MATS)
PS.obj('stone', MATS)
SB.obj('bridges', MATS)
QW.obj('quays', MATS)
PL.obj('galleries', M_LOGGIA)
print('  tops', {k: round(v) for k, v in TOPS.items()}, flush=True)
if MODE == 'export':
    X.write(OUT, 'vale', dict(moon=(125.0, 30.0), world=(0.010, 0.013, 0.030), haze=9.0), LA.items, title='The elven valley')
    sys.exit(0)
LA.build(sc)

# ---------- the light: a moon behind the eye (not in the picture), and the sky ----------
moon = L.sun(sc, 125.0, 30.0, 0.0, colour=(0.74, 0.81, 1.0, 1.0), angle_deg=0.55)
moon['on'] = 1.0
bg = L.setup_world(sc, (0.010, 0.013, 0.030, 1.0), 1.0)
nfc = sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH' and o.data.users == 1)
print('  meshes: %d faces (each scanned plant counted once); scanned plants placed %d; lamps %d' % (nfc, TP.n, len(LA.items)), flush=True)
if MODE == 'check':
    sys.exit(0)
print('render', flush=True)
ch = LR.render_all(sc, OUT, moon, bg, 0.8, LA, SPP)
json.dump(dict(scene='vale', haze_km=8.0, moon_colour=(0.74, 0.81, 1.0)), open(os.path.join(OUT, 'info.json'), 'w'))
if not L.CROP:
    lights = L.halos(ch)
    n = L.save_channels(ch, lights, os.path.join(OUT, 'land_vale'))
    print('wrote', os.path.join(OUT, 'land_vale_*'), n, flush=True)
for k in ('S', 'Gr', 'Er', 'D'):
    a = ch[k][ch['A'] > 0.5]
    print(k, 'p50 %.4f p99 %.4f p999 %.4f max %.3f' % (np.percentile(a, 50), np.percentile(a, 99), np.percentile(a, 99.9), a.max()))
