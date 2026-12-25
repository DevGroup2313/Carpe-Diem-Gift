"""The elven valley, four looks (21 December 2026), to choose from before the long renders. Her words (19 and 20 December
2026): she wants to see all four looks, by Day and by Night; of today's valley, "looks really weird still", and "The waterfalls
and the rocks on the Elven city look fake and synthetic". LAND_LOOK chooses the look (the city of the elves the same in each):
  real     today's layout made lifelike: the rock walls less blocky and stained by water, a wooded talus at their feet, more
           plants on their ledges
  hidden   a hidden valley: no great walls; steep wooded slopes rising high and close on both sides, short bands of rock
           with falls threading down through the trees, mist lying in the valley, a smaller city
  forest   a forest of great trees: low wooded hills, no cliffs and no falls, the halls among trees three times the usual
           height, lanterns in their boughs
  alpine   a high Alpine valley: open meadows round the lake with a few firs, the rock walls further back and lower with long
           falls, great snowy mountains close behind, a smaller city by the water
(everything below is land_vale.py's, with each change marked LOOK)

The elven valley (every app): an original city of the elves round the head of a lake, where a river comes down out of a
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
# by day, the valley in the late sun: lower and more golden than over the other cities, and from the side (the right,
# a little behind the eye), so that the left side's cliffs take it slantwise and show their relief, and the right side's
# stand in cool shade
LR.SUN_EL, LR.SUN_COL = 17.0, (1.0, 0.83, 0.62)
LR.SUN_AZ = 100.0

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
# LOOK: the four looks' settings
LOOK = os.environ.get('LAND_LOOK', 'real')
LK = dict(cliffs=1.0, cliff_h=1.0, cliff_back=0.0, blocks=1.0, talus=0.0, skirts=1.0, sides=1.0, side_r=(1500.0, 3200.0),
          mount=1.0, mount_r=(4200.0, 8000.0), snow=1.0, city=1.0, wood=1.0, tree_scale=1.0, fir_share=0.35, ledges=12000, mist=0,
          rav=1.0, tree_slope=0.9, crag=1.0, puffs=0, cling=0.0, far_mist=0)
LK.update(dict(real=dict(blocks=0.45, talus=1.0, ledges=22000, wood=1.15),
               hidden=dict(cliff_h=0.55, skirts=2.6, sides=3.6, side_r=(1100.0, 2300.0), city=0.55, wood=1.35, fir_share=0.75,
                           ledges=16000, mist=14, blocks=0.6, talus=0.8, crag=0.30, puffs=8, cling=0.30, far_mist=3),
               forest=dict(cliffs=0.0, skirts=0.55, sides=0.65, city=0.70, wood=1.0, tree_scale=3.0, fir_share=0.62),
               alpine=dict(cliff_h=0.70, cliff_back=700.0, skirts=0.55, sides=0.8, mount=1.55, mount_r=(4300.0, 6600.0), snow=0.62,
                           city=0.60, wood=0.30, fir_share=0.95, blocks=0.6))[LOOK])
print('look', LOOK, LK, flush=True)
# her pictures of 21 December 2026 ("Please use these pictures as inspiration for the Elven valley"), for the hidden valley: the low
# gold light of late afternoon raking across the gorge, many ribbon falls, autumn gold among the dark firs, open domed pavilions.
# Qualities taken, never a copy: the valley, its halls and its pavilions are this file's own design
if LOOK == 'hidden':
    LR.SUN_EL, LR.SUN_COL = 11.0, (1.0, 0.75, 0.48)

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
FALLS = ((-0.56, 30.0, 64.0), (-0.44, 20.0, 42.0), (-0.31, 15.0, 31.0), (0.29, 15.0, 31.0), (0.41, 21.0, 45.0), (0.54, 28.0, 59.0))
CLIFF_L = (-0.86, -0.17)       # by bearing (out past the band's edges)
CLIFF_R = (0.15, 0.86)
if LOOK == 'hidden':           # LOOK: short bands of rock high in the wooded slopes, falls threading down from them
    CLIFF_L, CLIFF_R = (-0.58, -0.30), (0.28, 0.56)
    FALLS = ((-0.555, 9.0, 20.0), (-0.52, 15.0, 32.0), (-0.475, 7.0, 15.0), (-0.43, 12.0, 26.0), (-0.38, 8.0, 18.0), (-0.335, 6.0, 13.0),
             (0.325, 6.0, 13.0), (0.37, 8.0, 18.0), (0.42, 12.0, 26.0), (0.465, 7.0, 15.0), (0.51, 15.0, 32.0), (0.545, 9.0, 20.0))
elif LOOK == 'forest':
    FALLS = ()
elif LOOK == 'alpine':
    FALLS = ((-0.62, 16.0, 40.0), (-0.47, 12.0, 30.0), (-0.33, 8.0, 20.0), (0.32, 8.0, 20.0), (0.46, 12.0, 30.0), (0.60, 16.0, 40.0))
# the rock walls (built below, rock_walls) stand on the cliffs' line; the land's own sheer rise stands LAND_BACK metres
# behind it, hidden, so that the wall's ledges, buttresses and blocks are its own; the wall never stands back further
# than WALL_MAX from the line
LAND_BACK = 78.0
WALL_MAX = 66.0


def cliff_mask(th):
    left = L.smooth(CLIFF_L[0] - 0.03, CLIFF_L[0], th) * (1.0 - L.smooth(CLIFF_L[1], CLIFF_L[1] + 0.03, th))
    right = L.smooth(CLIFF_R[0] - 0.03, CLIFF_R[0], th) * (1.0 - L.smooth(CLIFF_R[1], CLIFF_R[1] + 0.03, th))
    return (left + right) * LK['cliffs']


def cliff_line(th):
    """the distance of the cliffs' foot at each bearing, in bays and buttresses tens of metres deep"""
    base = np.where(th < 0.0, 2000.0 + 120.0 * L.smooth(-0.25, -0.60, th), 2080.0 + 100.0 * L.smooth(0.25, 0.60, th))
    return base + LK['cliff_back'] + 60.0 * (nz2.fbm(th * 14.0 + 7.0, 0.3, 3) - 0.5) + 18.0 * (nz2.fbm(th * 40.0 + 3.0, 0.5, 3) - 0.5)


def cliff_top(th):
    """how high the cliffs stand (m), by bearing: lower towards the middle, where the words are; rising and falling along
    their length (wooded slopes rise on above them)"""
    a = np.abs(th)
    return LK['cliff_h'] * (90.0 + 140.0 * L.smooth(0.17, 0.46, a) + 80.0 * L.smooth(0.45, 0.62, a)) * (0.80 + 0.40 * nz.fbm(th * 6.0 + 2.3, 0.9, 3))


def bluff(th):
    """where the cliffs stand sheer (1) and where a steep slope takes their place (0): sheer all along (the rock walls run
    on, as the walls of a great glacial valley do, in buttresses and recesses), giving way to the slope only where the
    cliffs end"""
    return np.ones_like(np.asarray(th, dtype=float))


def cliff_face(th, r, fr, top):
    """the cliffs' rise in the land itself: sheer, LAND_BACK metres behind the cliffs' line, where the rock wall stands in
    front of it and hides it; where a ravine breaks the cliffs (bluff), a steep wooded slope"""
    b = bluff(th)
    sheer = top * L.smooth(fr + LAND_BACK - 4.0, fr + LAND_BACK + 4.0, r)
    ramp = top * L.smooth(fr - 140.0, fr + 120.0, r) ** 1.2
    return b * sheer + (1.0 - b) * ramp


def land_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    u = r - shore_r(th)
    plain = QUAY + 7.0 * L.smooth(25.0, 380.0, u)
    # the slopes the city climbs on either side of the valley, up to the cliffs' foot
    cen = L.smooth(0.26, 0.52, np.abs(th))       # LOOK: the extra height kept to the sides, clear of the words
    skirts = (1.0 + (LK['skirts'] - 1.0) * (cen if LK['skirts'] > 1.0 else 1.0)) * (165.0 * g(th, -0.38, 0.23) + 150.0 * g(th, 0.38, 0.23)) * L.smooth(920.0, 1850.0, r) ** 1.10
    # the cliffs, and over their tops the land rising on towards the mountains
    cm = cliff_mask(th)
    fr = cliff_line(th)
    top = cliff_top(th)
    above = (0.30 * top + 230.0 * L.smooth(0.25, 0.62, np.abs(th))) * L.smooth(fr + 20.0, fr + 1300.0, r)
    h = plain + skirts + cm * (cliff_face(th, r, fr, top) + above)
    # LOOK: a wooded talus of fallen rock at the walls' feet, rising against them (it hides their lowest part)
    h = h + cm * LK['talus'] * 0.24 * top * L.smooth(fr - 300.0, fr - 30.0, r) ** 1.4 * (1.0 - L.smooth(fr + LAND_BACK - 6.0, fr + LAND_BACK + 6.0, r))
    # in the middle, the valley's sides: lower, wooded, closing in towards its head; and the land far behind
    ax = np.abs(X - axis_x(Y))
    h = h + (1.0 - cm) * (1.0 + (LK['sides'] - 1.0) * (cen if LK['sides'] > 1.0 else 1.0)) * (90.0 + 70.0 * nz.fbm(X / 600.0, Y / 600.0, 3)) * L.smooth(LK['side_r'][0], LK['side_r'][1], r) * L.smooth(60.0, 300.0, ax)
    h = h + 150.0 * L.smooth(2600.0, 5200.0, r) * (0.6 + 0.4 * nz.fbm(X / 900.0, Y / 900.0, 3))
    # spurs and gullies down the slopes and the mountains (not on the cliffs' faces), and the ground's small roughness
    face_zone = cm * bluff(th) * L.smooth(fr - 60.0, fr - 30.0, r) * (1.0 - L.smooth(fr + LAND_BACK + 10.0, fr + LAND_BACK + 40.0, r))
    steep = L.smooth(40.0, 160.0, h) * (1.0 - face_zone)
    rav = nz2.ridged(th * 26.0, r / 520.0, 5) - 0.45
    h = h + (60.0 * LK['rav'] * rav * steep + 14.0 * (nz.fbm(X / 220.0, Y / 220.0, 4) - 0.5)) * L.smooth(0.0, 300.0, u)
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
             + 1120.0 * g(th, 0.015, 0.035) * np.exp(-((r - 15500.0) / 2000.0) ** 2))
    peaks = peaks * (0.30 + 1.10 * nz2.ridged(X / 1300.0 + 1.7, Y / 1300.0 + 6.2, 6) ** 1.4)
    # crags on the far peak in the valley's line: ridges and gullies, so that its snow lies in fields between bare rock
    peaks = peaks + LK['crag'] * 150.0 * nz.ridged(X / 380.0 + 3.3, Y / 380.0 + 1.9, 5) * g(th, 0.015, 0.05) * np.exp(-((r - 15500.0) / 2600.0) ** 2)
    mk = 1.0 + (LK['mount'] - 1.0) * L.smooth(0.20, 0.50, np.abs(th))     # LOOK: the great mountains to the sides
    h = mk * (240.0 + 1350.0 * rg * side + 150.0 * gul * side + peaks) * L.smooth(LK['mount_r'][0], LK['mount_r'][1], r)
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
    """the falls: a sheet of pale water at the lip, breaking into streaks as it falls (the rock showing between them) and,
    towards the foot, into spray: softer, in clumps, more see-through. It catches the moon (by day the sun), with a
    faint silver sheen of its own at night (seen in the lamps' own render). 'drop': 0 at the lip, 1 at the foot and on
    the cascades below; 'edge': 1 at the sheet's edges"""
    m = L.new_mat('falls')
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    geo = N.n('ShaderNodeNewGeometry')
    mp = N.n('ShaderNodeMapping', geo.outputs['Position'])
    mp.inputs['Scale'].default_value = (0.34, 0.34, 0.022)
    streak = N.n('ShaderNodeTexNoise', mp.outputs[0], None, 1.6, 6.0, 0.62)
    fine = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.9, 4.0, 0.55)
    puff = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.16, 5.0, 0.62)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.86, 0.89, 0.93, 1.0)
    b.inputs['Roughness'].default_value = 0.42
    e = N.n('ShaderNodeEmission')
    e.inputs['Color'].default_value = (0.80, 0.88, 1.0, 1.0)
    N.link(L.eye_only(N, N.math('MULTIPLY', N.math('MULTIPLY', fine.outputs['Factor'], 0.30), fc)), e.inputs['Strength'])
    a = N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0])
    ed = N.n('ShaderNodeAttribute', attribute_name='edge').outputs['Factor']
    dr = N.n('ShaderNodeAttribute', attribute_name='drop').outputs['Factor']
    # the sheet: a whole white core, ragged in streaks at its edges, more broken lower down
    core = N.math('SUBTRACT', 1.0, ed)
    w = N.math('MULTIPLY', N.math('SUBTRACT', streak.outputs['Factor'], 0.42), 5.0)
    w = N.math('ADD', w, N.math('SUBTRACT', N.math('MULTIPLY', core, 0.78), N.math('MULTIPLY', LR.smoothstep(N, dr, 0.0, 0.5), 0.22)))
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
# the cliffs' rock is pale limestone in beds: layers a few metres thick, lighter and darker, with a few dark streaks where
# water runs down (so that the great faces read as layered rock, not as a curtain)
M_LAND = LR.ground('land', (0.056, 0.055, 0.048), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.032, 0.044, 0.028),
                   grass_share=0.72, rock=('rock_face',), rock_col=(0.205, 0.19, 0.165), rock_scale=24.0, rock_var=(60.0, 0.45, 0.16),
                   strata=(16.0, 0.30), snow_from=640.0, blend=('urb', (0.24, 0.23, 0.21), ('large_sandstone_blocks_01',)),
                   relief=(5.0, 0.30))
# the mountains: wooded low down (dark green through the air), bare rock higher, snow only where it can lie (the steep
# faces and the ribs between the snowfields stay bare)
M_MOUNT = LR.ground('mount', (0.052, 0.053, 0.058), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.026, 0.040, 0.024),
                    grass_share=0.60, rock=('rock_face', 'cliff_side'), rock_col=(0.12, 0.12, 0.125), rock_scale=30.0,
                    rock_var=(300.0, 0.35, 0.25), snow_from=1120.0 * LK['snow'], snow_slope=(0.55, 0.80), macro=0.35, relief=(60.0, 0.35))
# the walls' rock: pale granite, a little warm, from a scan of solid weathered rock (no beds: granite has none) at a smaller
# scale than the land's (the faces are in real relief now), in broad patches lighter and darker, many long dark streaks
# where water runs down, stains of rust and patches of dark lichen, and grass and moss on every ledge
M_WALL = LR.ground('wall', (0.060, 0.058, 0.050), soil=('dry_ground_01',), grass=('aerial_grass_rock',), grass_col=(0.034, 0.048, 0.026),
                   grass_share=0.85, rock=('rock_face',), rock_col=(0.235, 0.215, 0.185), rock_scale=6.0,
                   rock_var=(70.0, 0.55, 0.65), streaks=(6.0, 110.0, 0.50, 0.64),
                   tint=[((0.33, 0.245, 0.16), 45.0, 0.56, 0.70), ((0.115, 0.12, 0.10), 18.0, 0.60, 0.72)],
                   slope=(0.55, 0.80), relief=(2.5, 0.35), macro=0.30)
M_MIST = mist_mat()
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
# the stone: honey and cream, warm (golden in the low sun), none of it white; the roofs: slate, verdigris, dark slate, old
# copper and shingle
STONES = [(0.68, 0.60, 0.46), (0.64, 0.58, 0.48), (0.70, 0.62, 0.47), (0.62, 0.57, 0.50), (0.72, 0.64, 0.51)]
ROOFS = [(0.10, 0.13, 0.14), (0.12, 0.17, 0.16), (0.09, 0.11, 0.13), (0.14, 0.24, 0.21), (0.20, 0.15, 0.11), (0.11, 0.12, 0.16)]
ROOF_W = [4, 2, 3, 1, 3, 3]

# ---------- the land ----------
print('land', flush=True)
# the land's points: closer together near the eye and where the city stands, and through the cliffs (where the land's
# own rise, hidden behind the rock walls, and the ravines are)
ths = np.linspace(-0.90, 0.90, 1500)
ths = np.unique(np.concatenate([ths, np.arange(CLIFF_L[0] - 0.04, CLIFF_L[1] + 0.04, 0.002),
                                np.arange(CLIFF_R[0] - 0.04, CLIFF_R[1] + 0.04, 0.002)]))
rs = 650.0 + (6000.0 - 650.0) * np.linspace(0.0, 1.0, 520) ** 1.6
rs = np.unique(np.round(np.concatenate([rs, np.arange(1935.0, 2420.0, 3.0), np.arange(860.0, 1935.0, 4.0)]), 2))
print('  land points %d x %d' % (len(ths), len(rs)), flush=True)
L.polar_terrain('land', 0, 0, 0, 0, 0, 0, land_h, M_LAND, attrs={'urb': urban}, ths=ths, rs=rs)
L.polar_terrain('mountains', -0.92, 0.92, 1600, 4300.0, 24000.0, 360, mount_h, M_MOUNT, rpow=1.25)

# ---------- the rock walls: the cliffs' faces in real relief ----------
print('walls', flush=True)
WALLS = []          # each: its bearings, heights, the face's distance at each, and its foot and top
LEDGES = []         # places on the walls' ledges where a plant can stand: (x, y, z)


def hash2(a, b, seed):
    x = np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453
    return x - np.floor(x)


def blocks(S, Z, sx, sz, seed, depth, tilt):
    """jointed rock: the face broken into blocks about sx by sz metres (taller than wide, as granite splits), their joints
    irregular; each block's face stands back by its own amount (up to depth metres) and leans its own way (up to tilt
    metres in a metre, either way), so that each catches the light differently and steps at its joints"""
    u, v = S / sx, Z / sz
    iu, iv = np.floor(u), np.floor(v)
    best = np.full(u.shape, 1e9)
    out = np.zeros(u.shape)
    for du in (-1.0, 0.0, 1.0):
        for dv in (-1.0, 0.0, 1.0):
            cu, cv = iu + du, iv + dv
            px = cu + 0.15 + 0.70 * hash2(cu, cv, seed)
            py = cv + 0.15 + 0.70 * hash2(cu, cv, seed + 1.0)
            dd = (u - px) ** 2 + (v - py) ** 2
            val = depth * hash2(cu, cv, seed + 2.0) + tilt * (2.0 * hash2(cu, cv, seed + 3.0) - 1.0) * (S - px * sx) \
                + tilt * (2.0 * hash2(cu, cv, seed + 4.0) - 1.0) * (Z - py * sz)
            m = dd < best
            best = np.where(m, dd, best)
            out = np.where(m, val, out)
    return out


def wall_relief(S, Z, zf, zt, bl):
    """how far back the rock face stands (m) behind the cliffs' line, at S metres along the cliff and height Z (zf, zt:
    the wall's foot and top there; bl: 1 where the cliff is sheer, 0 where a ravine breaks it). The face leans back a
    little; great buttresses and recesses run up it, and narrow chimneys in parts of its height; it is jointed into
    blocks, large and small, each with its own face at its own lean; broken ledges run across it here and there, a little
    askew; here and there it overhangs a recess (a roof, with its shadow under it); it is rough at the size of a man, and
    its top rounds over. Where a ravine breaks the cliffs it goes back, out of sight, into the slope"""
    h = np.maximum(zt - zf, 30.0)
    d = 0.02 * (Z - zf)
    # great buttresses and recesses, wandering a little as they rise
    Sk = S + 30.0 * (nz.fbm(Z / 280.0 + 1.1, S / 600.0 + 0.4, 2) - 0.5)
    d = d + 15.0 * L.smooth(0.28, 0.72, nz2.fbm(Sk / 150.0 + 9.1, Z / 1400.0, 3))
    # chimneys and deep joints: narrow slots up parts of the face
    jm = L.smooth(0.42, 0.62, nz.fbm(S / 55.0 + 1.3, Z / 150.0 + 2.0, 3))
    d = d + 7.0 * L.smooth(0.82, 0.96, nz2.ridged(Sk / 24.0 + 4.0, Z / 450.0, 2)) * jm
    # the joints: great blocks and small ones in them
    d = d + LK['blocks'] * (blocks(Sk, Z, 34.0, 85.0, 3.0, 5.0, 0.07) + blocks(Sk, Z, 11.0, 26.0, 11.0, 2.0, 0.10))
    # broken ledges, here and there, a little askew
    for k in range(5):
        zk = zf + h * (0.12 + 0.18 * k) + 0.12 * h * (nz.fbm(S / 420.0 + 3.1 * k, 0.5 + k, 3) - 0.5)
        mk = L.smooth(0.50, 0.60, nz2.fbm(S / 120.0 + 5.3 * k, 3.7 + k, 3))
        dk = (1.5 + 3.0 * nz2.fbm(S / 75.0 + 1.7 * k, 2.0 + k, 3)) * mk
        d = d + dk * L.smooth(zk - 0.7, zk + 0.7, Z)
    # roofs: the face overhangs a recess below it, here and there
    for k in range(4):
        zr = zf + h * (0.22 + 0.19 * k) + 0.08 * h * (nz2.fbm(S / 260.0 + 2.3 * k, 1.5 + k, 3) - 0.5)
        hr = 9.0 + 14.0 * nz.fbm(S / 90.0 + k, 4.0 + k, 2)
        mr = L.smooth(0.56, 0.66, nz.fbm(S / 70.0 + 9.7 * k, 2.2 + k, 3))
        dr = 3.0 + 6.0 * nz2.fbm(S / 40.0 + k, 6.0 + k, 2)
        d = d + mr * dr * L.smooth(zr - hr, zr - 0.35 * hr, Z) * (1.0 - L.smooth(zr - 1.0, zr + 0.2, Z))
    # rough at the size of a man, and rounding over at the top
    d = d + 1.2 * (nz.fbm(S / 5.0, Z / 5.0, 3) - 0.5)
    d = d + 9.0 * L.smooth(zt - 16.0, zt + 2.0, Z) ** 2
    return np.clip(d, -4.0, WALL_MAX) + (1.0 - bl) * 230.0


def rock_wall(a, b_, name):
    R0 = 2100.0
    ths_w = np.arange(a - 0.03, b_ + 0.03, 1.15 / R0)
    fr = cliff_line(ths_w)
    bl = np.clip(bluff(ths_w) * L.smooth(0.0, 0.6, cliff_mask(ths_w)), 0.0, 1.0)
    rf = fr - 22.0
    zf = land_h(rf * np.sin(ths_w), rf * np.cos(ths_w))
    rb = fr + LAND_BACK + 30.0
    zt = land_h(rb * np.sin(ths_w), rb * np.cos(ths_w))
    NU = 330
    u = np.linspace(0.0, 1.0, NU)
    TH = np.repeat(ths_w[:, None], NU, 1)
    Z = (zf - 12.0)[:, None] + (zt + 2.0 - (zf - 12.0))[:, None] * u[None, :]
    S = TH * R0
    D = wall_relief(S, Z, zf[:, None], zt[:, None], bl[:, None])
    Rr = fr[:, None] + D
    V = np.stack([Rr * np.sin(TH), Rr * np.cos(TH), Z], -1).reshape(-1, 3)
    nt = len(ths_w)
    idx = np.arange(nt * NU).reshape(nt, NU)
    F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    L.mesh_object('wall_' + name, V, F, M_WALL, smooth_shade=True)
    WALLS.append((ths_w, Z, Rr, zf, zt))
    # the ledges: where the face steps back steeply as it rises (its top nearly level), on the sheer stretches, between
    # the foot and the top, in clusters
    G = (D[:, 1:] - D[:, :-1]) / np.maximum(Z[:, 1:] - Z[:, :-1], 1e-3)
    Zm = 0.5 * (Z[:, 1:] + Z[:, :-1])
    clus = L.smooth(0.30, 0.62, nz2.fbm(S[:, 1:] / 60.0 + 4.4, 1.9, 3))
    ok = (G > 1.0) & (bl[:, None] > 0.85) & (Zm > zf[:, None] + 14.0) & (Zm < zt[:, None] - 5.0)
    ok &= np.random.RandomState(31).rand(*G.shape) < 0.85 * clus
    ii, jj = np.nonzero(ok)
    rr = fr[ii] + 0.5 * (D[ii, jj] + D[ii, jj + 1])
    for t, r, z in zip(ths_w[ii], rr, Zm[ii, jj]):
        LEDGES.append((r * math.sin(t), r * math.cos(t), z - 0.4))
    return len(F)


nw = rock_wall(CLIFF_L[0], CLIFF_L[1], 'left') + rock_wall(CLIFF_R[0], CLIFF_R[1], 'right')
print('  rock walls: %d faces; ledge places %d' % (nw, len(LEDGES)), flush=True)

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
    EH.cur['pcol'] = roof or ROOFS[rnd.choice((0, 2, 5, 3))]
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


def bar(B, p, q, w, bid=0.0):
    """a square-cut bar of stone from p to q (each (x, y, z)), w across"""
    d = np.array(q, float) - np.array(p, float)
    ln = float(np.linalg.norm(d))
    if ln < 1e-6:
        return
    d /= ln
    h0 = np.array((0.0, 0.0, 1.0)) if abs(d[2]) < 0.95 else np.array((1.0, 0.0, 0.0))
    sv = np.cross(d, h0)
    sv /= np.linalg.norm(sv)
    uv = np.cross(sv, d)
    hw = w / 2.0
    offs = (sv * hw + uv * hw, -sv * hw + uv * hw, -sv * hw - uv * hw, sv * hw - uv * hw)
    P, Q = np.array(p, float), np.array(q, float)
    verts = [tuple(P + o) for o in offs] + [tuple(Q + o) for o in offs]
    faces = [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [0, 1, 2, 3], [7, 6, 5, 4]]
    B.add(verts, faces, None, bid)


def dome_pavilion(x, y, z, size, yaw, cols=8, h=5.2):
    """an open pavilion, after the kind in her pictures (this file's own design): slender columns in a ring, a band over them, and a
    dome of stone ribs open between them, held by a ring halfway up, a finial at its crown; a lantern within"""
    r = size * 0.5
    b = rnd.random()
    for i in range(cols):
        a = 2 * math.pi * (i + 0.5) / cols + yaw
        K.column(PS, x + r * math.cos(a), y + r * math.sin(a), z, 0.20, h, seg=8, bid=b)
    zb = z + h
    K.lathe(PS, x, y, [(r + 0.30, zb), (r + 0.30, zb + 0.45), (r - 0.25, zb + 0.45), (r - 0.25, zb), (r + 0.30, zb)], seg=28, bid=b, cap=False)
    hd = r * 1.25
    n_r, n_k = cols * 2, 7
    ribs = []
    for i in range(n_r):
        a = 2 * math.pi * i / n_r + yaw
        pts = []
        for k in range(n_k + 1):
            t = (k / n_k) * math.pi / 2
            rr = r * math.cos(t) ** 0.92
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a), zb + 0.45 + hd * math.sin(t) ** 1.15))
        ribs.append(pts)
        for k in range(n_k):
            bar(PS, pts[k], pts[k + 1], 0.13, b)
    for k in (2, 4):                    # two rings across the ribs: the lace of the dome
        for i in range(n_r):
            bar(PS, ribs[i][k], ribs[(i + 1) % n_r][k], 0.095, b)
    apex = zb + 0.45 + hd
    K.lathe(PS, x, y, [(0.34, apex - 0.10), (0.30, apex + 0.25), (0.12, apex + 0.70), (0.03, apex + 1.45)], seg=10, bid=b)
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
(dome_pavilion if LOOK == 'hidden' else pavilion)(TL_X - 27.0, TL_Y - 15.0, TL_Z, 7.5, 0.0)
KEEP.append((TL_X, TL_Y, 0.5 * math.hypot(TL_W, TL_D) + 6.0))
# the right terrace: smaller, a hall, a slimmer tower, a pavilion and a gallery
TR_W, TR_D, TR_Z = 54.0, 44.0, 12.0
TR_X = ax_m + w_m + 16.0 + TR_W / 2
TR_Y = front_y(TR_X) - 2.0 + TR_D / 2
terrace(TR_X, TR_Y, TR_W, TR_D, TR_Z)
TOPS['right hall'] = hall(TR_X + 6.0, TR_Y + 10.0, TR_Z, 28.0, 15.0, 2, 0.0, rh=11.0, roof=ROOFS[0])
TOPS['right tower'] = tower(TR_X - 17.0, TR_Y + 12.0, TR_Z, 7.5, 34.0, 0.0, rh=17.0, roof=ROOFS[3])
gallery(TR_X + 2.0, TR_Y - 13.0, TR_Z, 36.0, 10, 0.0)
(dome_pavilion if LOOK == 'hidden' else pavilion)(TR_X + 21.0, TR_Y - 12.0, TR_Z, 7.0, 0.0)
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


def wall_at(th0):
    """the rock wall's column nearest bearing th0: its heights, the face's distance at each, its foot and its top"""
    for (ths_w, Z, Rr, zf, zt) in WALLS:
        if ths_w[0] <= th0 <= ths_w[-1]:
            i = int(np.argmin(np.abs(ths_w - th0)))
            return Z[i], Rr[i], float(zf[i]), float(zt[i])
    return None


MISTS = []
FALL_INFO = []      # each fall: its bearing, the top and foot of its free fall, its widths, and its distance at each


def falls(th0, w0, w1, run=120.0):
    """a fall from the top of the rock wall at bearing th0. The water leaves the lip and falls free in front of the
    face, a little further out from it the further it falls (never touching the rock), widening, and breaking into spray
    towards the foot; from the foot it goes on down the steepest way as a cascade, until the slope eases. A cloud of
    mist rises where it lands. Returns the height it falls free"""
    col = wall_at(th0)
    if col is None:
        return 0
    Zc, Rc, zf, zt = col
    n = 150
    zz = np.linspace(zt - 1.0, zf + 3.0, n)
    face = np.interp(zz, Zc, Rc)
    t = (zz[0] - zz) / max(zz[0] - zz[-1], 1.0)
    want = float(np.interp(zt - 1.0, Zc, Rc)) - 1.5 - (1.5 + 20.0 * t ** 0.85)
    rr = np.empty(n)
    cur = 1e9
    for k in range(n):
        cur = min(cur, want[k], face[k] - 3.0)
        rr[k] = cur
    pts = [(r * math.sin(th0), r * math.cos(th0), z, tk) for r, z, tk in zip(rr, zz, t)]
    # the cascade: from the foot down the steepest way over the land
    x, y = pts[-1][0], pts[-1][1]
    x -= 6.0 * math.sin(th0)
    y -= 6.0 * math.cos(th0)
    walked, best, since = 0.0, 1e9, 0
    for step in range(1500):
        z = gz(x, y)
        e = 0.8
        gx = (gz(x + e, y) - gz(x - e, y)) / (2 * e)
        gy = (gz(x, y + e) - gz(x, y - e)) / (2 * e)
        th, r = math.atan2(x, y), math.hypot(x, y)
        pts.append((x, y, z + 1.0, 1.0))
        gl = math.hypot(gx, gy)
        if z < best - 0.3:
            best, since = z, 0
        else:
            since += 1
        if z < QUAY + 1.5 or r < float(shore_r(np.array(th))) + 4.0 or since > 40 or walked > run or gl < 0.22:
            break
        x -= 1.4 * gx / max(gl, 1e-6)
        y -= 1.4 * gy / max(gl, 1e-6)
        walked += 1.4
    P = np.array([(p[0], p[1], p[2]) for p in pts])
    n0 = len(FV)
    ph = rnd.uniform(0.0, 6.0)
    along = np.array((math.cos(th0), -math.sin(th0), 0.0))
    out_ = np.array((-math.sin(th0), -math.cos(th0), 0.0))      # out from the face, towards the eye

    def width(tk, k):
        # narrow where it leaves the lip, fanning out as it falls (a horsetail), its edges fluttering
        return (w0 * (0.55 + 0.45 * L.smooth(0.0, 0.06, tk)) + (w1 - w0) * tk ** 0.7) \
            * (1.0 + 0.10 * math.sin(0.21 * k + ph) + 0.05 * math.sin(0.67 * k + 2.0 * ph))

    def sway(tk):
        # the wind swings the falling water a little from side to side, more the further it has fallen
        return (0.20 * math.sin(2 * math.pi * 1.1 * tk + ph) + 0.07 * math.sin(2 * math.pi * 3.3 * tk + 2.0 * ph)) * tk ** 0.5
    for k, (x, y, z, tk) in enumerate(pts):
        if k < n:
            # falling free: the sheet across the face, wider as it falls, swinging a little
            sd = along
            w = width(tk, k)
            x, y = x + along[0] * w * sway(tk), y + along[1] * w * sway(tk)
            dr = tk
        else:
            a = P[max(k - 1, 0)]
            b = P[min(k + 1, len(P) - 1)]
            tt = b - a
            tt /= max(np.linalg.norm(tt), 1e-6)
            sd = np.cross(tt, (0.0, 0.0, 1.0))
            sl = np.linalg.norm(sd)
            sd = sd / sl if sl > 1e-6 else along
            w = w1 * 0.55 * (1.0 - 0.45 * L.smooth(0.0, run, (k - n) * 1.4))
            dr = 1.0
        p = np.array((x, y, z))
        for j, f in enumerate((-0.5, -0.17, 0.17, 0.5)):
            FV.append(tuple(p + sd * w * f))
            FE.append(1.0 if j in (0, 3) else 0.0)
            FD.append(dr)
            FVL.append(0.0)
    for k in range(len(pts) - 1):
        a = n0 + 4 * k
        for j in range(3):
            FF.append([a + j, a + j + 1, a + 4 + j + 1, a + 4 + j])
    # the veil: a wider, thin sheet of spray round the falling water, a little nearer the eye, growing as it falls
    n1 = len(FV)
    for k in range(n):
        x, y, z, tk = pts[k]
        w = width(tk, k) * (1.2 + 1.3 * tk ** 0.8)
        p = np.array((x, y, z)) + along * width(tk, k) * sway(tk) * 0.8 + out_ * 2.5
        for j, f in enumerate((-0.5, -0.25, 0.0, 0.25, 0.5)):
            FV.append(tuple(p + along * w * f))
            FE.append(1.0 if j in (0, 4) else (0.5 if j in (1, 3) else 0.0))
            FD.append(tk)
            FVL.append(1.0)
    for k in range(n - 1):
        a = n1 + 5 * k
        for j in range(4):
            FF.append([a + j, a + j + 1, a + 5 + j + 1, a + 5 + j])
    # the mist where it lands, and silver lanterns by the pool below
    fx, fy, fz_ = pts[n - 1][0], pts[n - 1][1], pts[n - 1][2]
    MISTS.append((fx - 14.0 * math.sin(th0), fy - 14.0 * math.cos(th0), fz_ + 8.0 + 0.10 * (zt - zf), th0, w1, zt - zf))
    FALL_INFO.append((th0, zt, zf, w0, w1, float(rr[0]), float(rr[n - 1])))
    x, y = pts[-1][0], pts[-1][1]
    for (ox, oy) in ((7.0, -9.0), (-8.0, -7.0)):
        lamp(x + ox, y + oy, gz(x + ox, y + oy) + 2.5, 'lantern', SILVER)
    FALL_XY.extend((p[0], p[1]) for p in pts[::3])
    return round(zt - zf)


FD = []
FVL = []
drops = [falls(t, a, b) for (t, a, b) in FALLS]
if FF:
    # the falls' faces with 'edge' (1 at the sheet's edges) and 'drop' (how far down it has fallen) at each point
    L.mesh_object('falls', np.array(FV), np.array(FF), M_FALLS, point_attrs={'edge': ('FLOAT', np.array(FE)), 'drop': ('FLOAT', np.array(FD)),
                                                                           'veil': ('FLOAT', np.array(FVL))})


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


for k, (x, y, z, th0, w1, drop) in enumerate(MISTS):
    # the cloud where it lands: wider than the fall, standing out from the face, taller the further the water fell
    ellipsoid('mist%d' % k, x, y, z, w1 * 1.7 + 14.0, 38.0, 0.13 * drop + 14.0, th0, M_MIST)
# LOOK: banks of mist lying along the hidden valley's slopes, low over the trees, among the spires. Each bank is made of
# puffs of its own size and height (soft, ragged at the edges, holed), not one smooth cloud: a smooth one reads as a disc
def mist2_mat():
    m = L.new_mat('mist2')
    N = L.Nodes(m)
    tc = N.n('ShaderNodeTexCoord')
    gr = N.n('ShaderNodeTexGradient', tc.outputs['Object'], gradient_type='SPHERICAL')
    n1 = N.n('ShaderNodeTexNoise', tc.outputs['Object'], None, 3.4, 8.0, 0.66)
    n2 = N.n('ShaderNodeTexNoise', tc.outputs['Object'], None, 9.0, 4.0, 0.55)
    body = N.math('MULTIPLY', LR.smoothstep(N, n1.outputs['Factor'], 0.36, 0.72), LR.smoothstep(N, n2.outputs['Factor'], 0.25, 0.75))
    den = N.math('MULTIPLY', N.math('POWER', gr.outputs['Factor'], 1.1), N.math('MULTIPLY', body, 0.085))
    v = N.n('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = (0.97, 0.975, 1.0, 1.0)
    v.inputs['Anisotropy'].default_value = 0.35
    N.link(den, v.inputs['Density'])
    N.link(v.outputs[0], N.out.inputs['Volume'])
    return m


M_MIST2 = mist2_mat() if LK['puffs'] else M_MIST
mrs = random.Random(5150)
n_puff = 0
for k in range(LK['mist']):
    t_ = (-1.0 if k % 2 else 1.0) * (0.18 + 0.40 * ((k * 0.37) % 1.0))
    r_ = 1500.0 + 900.0 * ((k * 0.61) % 1.0)
    x_, y_ = r_ * math.sin(t_), r_ * math.cos(t_)
    z_ = gz(x_, y_) + 30.0 + 40.0 * ((k * 0.29) % 1.0)
    half = 130.0 + 80.0 * ((k * 0.43) % 1.0)
    if not LK['puffs']:
        ellipsoid('valley_mist%d' % k, x_, y_, z_, 2.0 * half, 120.0, 26.0, t_, M_MIST)
        continue
    ax_, ay_ = math.cos(t_), -math.sin(t_)          # across the line of sight
    for j in range(LK['puffs']):
        u = (j / max(1, LK['puffs'] - 1) * 2.0 - 1.0) * 1.6 * half + mrs.uniform(-25.0, 25.0)
        rx = mrs.uniform(55.0, 120.0) * (1.0 - 0.35 * abs(u) / (1.6 * half))
        ellipsoid('valley_mist%d_%d' % (k, j), x_ + ax_ * u + mrs.uniform(-30.0, 30.0) * math.sin(t_), y_ + ay_ * u + mrs.uniform(-30.0, 30.0) * math.cos(t_),
                  z_ + mrs.uniform(-12.0, 14.0), rx, rx * mrs.uniform(0.55, 0.85), mrs.uniform(16.0, 34.0), t_ + mrs.uniform(-0.3, 0.3), M_MIST2)
        n_puff += 1
# the valley fading into mist far up its middle, low (clear of the words)
for k in range(LK['far_mist']):
    t_ = (k - (LK['far_mist'] - 1) / 2.0) * 0.07
    r_ = 3300.0 + 600.0 * k
    x_, y_ = r_ * math.sin(t_), r_ * math.cos(t_)
    for j in range(6):
        u = (j / 5.0 * 2.0 - 1.0) * 260.0 + mrs.uniform(-40.0, 40.0)
        rx = mrs.uniform(120.0, 210.0)
        ellipsoid('far_mist%d_%d' % (k, j), x_ + math.cos(t_) * u, y_ - math.sin(t_) * u, gz(x_, y_) + 60.0 + mrs.uniform(-15.0, 25.0),
                  rx, rx * 0.7, mrs.uniform(26.0, 48.0), t_, M_MIST2)
        n_puff += 1
print('  mist puffs', n_puff, flush=True)
print('  falls: free (m)', drops, 'mists', len(MISTS), flush=True)
# where each fall is seen from the eye (degrees), for the Quiet Screen, which sets its water moving
os.makedirs(OUT, exist_ok=True)
json.dump(dict(falls=[dict(az=round(math.degrees(t0), 3), top=round(math.degrees(math.atan2(zt_ - 1.0 - L.CAM_H, rt)), 3),
                           foot=round(math.degrees(math.atan2(zf_ + 3.0 - L.CAM_H, rf)), 3),
                           w=[round(math.degrees(w0_ / rt), 3), round(math.degrees(w1_ / rf), 3)])
                      for (t0, zt_, zf_, w0_, w1_, rt, rf) in FALL_INFO]), open(os.path.join(OUT, 'falls.json'), 'w'))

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
pick = ok & (np.random.RandomState(6).rand(*GX.shape) < np.clip(dens * 0.30 * LK['city'], 0.0, 0.36))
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
    if kind < 0.04:
        w = d = rnd.uniform(6.0, 8.0)
    elif kind < 0.30:
        w, d = rnd.uniform(16.0, 24.0), rnd.uniform(10.0, 13.0)
    else:
        w, d = rnd.uniform(8.0, 13.0), rnd.uniform(7.5, 10.0)
    if lamp_xy.query_ball_point((cx, cy), 0.5 * math.hypot(w, d) + 1.0):
        n_skip += 1
        continue
    yaw = faces_downhill(cx, cy, th) + rnd.uniform(-0.10, 0.10)
    if kind < 0.04:
        tower(cx, cy, z0, w, rnd.uniform(18.0, 32.0) * (1.0 - 0.3 * L.smooth(100.0, 190.0, z0)), yaw)
        n_t += 1
    elif LOOK == 'hidden' and kind < 0.075:
        dome_pavilion(cx, cy, z0, rnd.uniform(6.0, 8.5), yaw)
        n_t += 1
    elif kind < 0.30:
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
# the broad trees: most green, some turned gold and some amber, as in early autumn
AUTUMN = [TP.variant(k, 'gold', 0.38, spread=0.05) for k in ('tree1', 'tree2', 'tree3')] + \
         [TP.variant(k, 'amber', 0.33, spread=0.05, sat=1.25) for k in ('tree1', 'tree2', 'tree3')]


AUT_K = 1.7 if LOOK == 'hidden' else 1.0      # her pictures: much more gold and amber among the firs


def broad(share=0.32):
    return rnd.choice(AUTUMN) if rnd.random() < min(0.85, share * AUT_K) else rnd.choice(('tree1', 'tree2', 'tree3'))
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
in_cliffs = cliff_mask(tth) > 0.2
blt = bluff(tth)
on_face = in_cliffs & (blt > 0.25) & (trr > fr_t - 14.0) & (trr < fr_t + LAND_BACK + 14.0)
in_ravine = in_cliffs & (blt < 0.5) & (trr > fr_t - 150.0) & (trr < fr_t + 140.0)
ok = (tu > 9.0) & (tsl < np.where(in_ravine, 1.7, LK['tree_slope'])) & (tdx > river_w(ty) + 5.0) & (np.abs(tth) < 0.86) & (tz > QUAY + 0.5) & (~on_face)
wood = (0.50 + 0.50 * L.smooth(0.30, 0.60, nz.fbm(tx / 380.0, ty / 380.0, 4))) * L.smooth(60.0, 150.0, tz) * (1.0 - L.smooth(560.0, 680.0, tz))
wood = wood * (1.0 - L.smooth(0.0, 0.05, tcity))
if LOOK == 'hidden':          # LOOK: the woods climb the high slopes, nearly to their tops
    wood = (0.55 + 0.45 * L.smooth(0.30, 0.60, nz.fbm(tx / 380.0, ty / 380.0, 4))) * L.smooth(20.0, 90.0, tz) * (1.0 - L.smooth(820.0, 980.0, tz)) * (1.0 - L.smooth(0.0, 0.05, tcity))
wood = wood * LK['wood'] / LK['tree_scale'] ** 2
keep = ok & (np.random.RandomState(10).rand(NT) < np.clip(wood * 0.85, 0.0, 0.97))
gard = ok & (~keep) & (np.random.RandomState(12).rand(NT) < 0.80 * (tcity > 0.004) * (1.0 - np.clip(tcity * 1.0, 0.0, 0.6)))
n_b = n_f = n_g = 0
for x, y, z in zip(tx[keep], ty[keep], tz[keep]):
    if fall_xy is not None and fall_xy.query_ball_point((x, y), 10.0):
        continue
    TS = LK['tree_scale']
    if z > 260.0 or rnd.random() < LK['fir_share']:
        TP.place('fir', x, y, z - 0.5 * TS, rnd.uniform(12.0, 22.0) * TS, rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.04), squash=rnd.uniform(0.8, 1.1) * (0.75 if TS > 1.5 else 1.0))
        n_f += 1
    else:
        TP.place(broad(0.26), x, y, z - 0.3 * TS, rnd.uniform(12.0, 20.0) * (0.75 * TS if TS > 1.5 else 1.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.05))
        n_b += 1
# LOOK: small trees clinging to the spires' steep faces (as on karst towers): fewer the steeper the face
n_c = 0
if LK['cling'] > 0:
    cl = (tu > 9.0) & (tsl >= LK['tree_slope']) & (tsl < 3.2) & (tdx > river_w(ty) + 5.0) & (np.abs(tth) < 0.86) & (tz > 40.0) & (~on_face)
    cl &= np.random.RandomState(17).rand(NT) < LK['cling'] * (1.15 - 0.30 * np.clip(tsl, 0.9, 3.2))
    for x, y, z in zip(tx[cl], ty[cl], tz[cl]):
        if fall_xy is not None and fall_xy.query_ball_point((x, y), 10.0):
            continue
        if rnd.random() < 0.6:
            TP.place('fir', x, y, z - 0.4, rnd.uniform(4.0, 10.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.12), squash=rnd.uniform(0.7, 1.0))
        else:
            TP.place(broad(0.30), x, y, z - 0.3, rnd.uniform(3.0, 7.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.15))
        n_c += 1
    print('  trees clinging to the spires', n_c, flush=True)
for x, y, z in zip(tx[gard], ty[gard], tz[gard]):
    if house_xy.query_ball_point((x, y), 8.0) or lamp_xy.query_ball_point((x, y), 3.0):
        continue
    if fall_xy is not None and fall_xy.query_ball_point((x, y), 10.0):
        continue
    GS = 2.6 if LOOK == 'forest' else 1.0       # LOOK: great trees among the halls
    if GS > 1.0 and rnd.random() < 0.55:
        continue
    if rnd.random() < (0.62 if GS == 1.0 else 0.30):
        TP.place(broad(0.40), x, y, z - 0.3 * GS, rnd.uniform(8.0, 16.0) * GS, rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.05))
    else:
        # a slender fir, drawn in to a column
        TP.place('fir', x, y, z - 0.5 * GS, rnd.uniform(10.0, 18.0) * GS * (1.25 if GS > 1.0 else 1.0), rnd.uniform(0, 2 * math.pi), 0.0, squash=rnd.uniform(0.30, 0.42) * (1.5 if GS > 1.0 else 1.0))
    n_g += 1
for (x, y) in QUAY_TREES:
    TP.place(broad(0.45), x, y, gz(x, y) - 0.3, rnd.uniform(8.0, 12.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.04))
# shrubs and small pines on the walls' ledges, in lines along them (as on any great cliff), never in the falls
li = np.random.RandomState(15).permutation(len(LEDGES))[:LK['ledges']]
n_l = 0
for k in li:
    x, y, z = LEDGES[k]
    if fall_xy is not None and fall_xy.query_ball_point((x, y), 9.0):
        continue
    q = rnd.random()
    if q < 0.45:
        TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z, rnd.uniform(2.5, 6.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.10))
    elif q < 0.80:
        TP.place('fir', x, y, z - 0.2, rnd.uniform(4.0, 9.0), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.08), squash=rnd.uniform(0.7, 1.0))
    else:
        TP.place(rnd.choice(('tree1', 'tree2', 'tree3')), x, y, z, rnd.uniform(1.2, 2.2), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.15), squash=rnd.uniform(1.4, 1.9))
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
json.dump(dict(scene='vale', haze_km=10.5, moon_colour=(0.74, 0.81, 1.0)), open(os.path.join(OUT, 'info.json'), 'w'))
if not L.CROP:
    lights = L.halos(ch)
    n = L.save_channels(ch, lights, os.path.join(OUT, 'land_vale'))
    print('wrote', os.path.join(OUT, 'land_vale_*'), n, flush=True)
for k in ('S', 'Gr', 'Er', 'D'):
    a = ch[k][ch['A'] > 0.5]
    print(k, 'p50 %.4f p99 %.4f p999 %.4f max %.3f' % (np.percentile(a, 50), np.percentile(a, 99), np.percentile(a, 99.9), a.max()))
