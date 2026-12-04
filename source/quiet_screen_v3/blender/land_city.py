"""The starlit night's landscape (Ingenium and Clavis): her own Velaris, the City of Starlight of A Court of Thorns and
Roses, seen across the bay at night. Her words (4 December 2026): "I want the landscape to be refined and darkened, I want
it to be my own version of the city of Velaris from the book series A Court of Thorns and Roses", and then: "The city
lacks depth and definition... it looks too bright and synthetically lit up."

An original city made for the Quiet Screen from the books' broad picture (not from any drawing): the river (the Sidra)
runs through the middle of the city into the bay, between stone walls, under three bridges of lamplit arches; quays and
river walks lined with lamps and trees; the city climbs the lower slopes on both banks in terraces, a lane along each
terrace and stairs between them; a quarter of many colours (the Rainbow) on the right bank; mountains ring it, dark, with
snow on their tops; high on the left a palace is cut into a sheer cliff (as the House of Wind is in the books): arcades
lit from within, a hall of tall windows, two towers, a long stair of lamps down to the city; far up the valley, villages;
boats with lanterns in the bay.

How it is lit, as a real city at night is: the lamps are real lights, so each lights the walls, the lanes and the trees
round it; most windows are dark, about one in ten is lit, a few ground floors by the water (taverns, shops) glow; the
moon, out of the picture behind the right shoulder, silvers the roofs, the stone and the snow.

usage: python land_city.py OUT_DIR [draft|final]      (Blender 5.3 as a Python module: pip install bpy)
writes OUT_DIR/land_city_light.jpg, OUT_DIR/land_city_grey.jpg and OUT_DIR/land_city_meta.json, and the renders (.exr)
"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L
import land_kit as K
from scipy.spatial import cKDTree

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_city'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'final'
SPP = dict(draft=dict(moon=16, glow=32, emit=8, depth=2), test=dict(moon=48, glow=96, emit=16, depth=4),
           final=dict(moon=96, glow=160, emit=32, depth=8))[MODE]
rnd = random.Random(1789)
nz = L.Noise(77)
nz2 = L.Noise(1312)

sc = L.reset()
L.setup_camera(sc)

TH_R = 0.05          # the river's mouth, a little right of straight ahead (radians)
CLIFF = (-0.300, -0.185)   # the cliff of the palace, by bearing
CLIFF_R = 2000.0           # and its distance (m)
QUAY = 3.4                 # the quays and the river walks, over the water (m)

WARM = (1.0, 0.60, 0.30)       # old lamps, candles
WARM2 = (1.0, 0.72, 0.46)      # warm white
SILVER = (0.76, 0.85, 1.0)     # the silver lights


def g(th, c, w):
    return np.exp(-((th - c) / w) ** 2)


def shore_r(th):
    return 950.0 + 90.0 * np.sin(th * 3.1 + 0.5) + 40.0 * np.sin(th * 7.3 + 1.9)


def river_x(Y):
    return Y * math.tan(TH_R) + 60.0 * np.sin((Y - 950.0) / 620.0) * L.smooth(950.0, 1700.0, Y)


def river_w(Y):
    return 52.0 - 12.0 * L.smooth(950.0, 2600.0, Y)


def cliff_mask(th):
    return L.smooth(CLIFF[0] - 0.035, CLIFF[0], th) * (1.0 - L.smooth(CLIFF[1], CLIFF[1] + 0.035, th))


def land_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    u = r - shore_r(th)
    plain = QUAY + 8.6 * L.smooth(30.0, 450.0, u)
    # the slopes the city climbs, either side of the river
    skirts = (100.0 * g(th, -0.20, 0.17) * L.smooth(1050.0, 1850.0, r) + 92.0 * g(th, 0.27, 0.17) * L.smooth(1050.0, 1950.0, r))
    # the mountains that ring the city: the high one on the left, with its cliff; a long ridge on the right
    left = (480.0 * g(th, -0.36, 0.12) ** 0.6 + 235.0 * g(th, -0.22, 0.10) + 205.0 * g(th, -0.50, 0.10)) * L.smooth(1350.0, 2900.0, r) ** 0.9
    cm = cliff_mask(th)
    # the cliff: its foot a shelf, then a sheer face (its line not quite straight), and over its top the mountain again
    fr = CLIFF_R + 16.0 * (nz2.fbm(th * 40.0 + 3.0, 0.5, 3) - 0.5)
    cliff = 140.0 * L.smooth(1450.0, fr - 50.0, r) + 220.0 * L.smooth(fr - 16.0, fr + 16.0, r)
    above = L.smooth(fr + 10.0, fr + 140.0, r)
    cliff = cliff * (1.0 - above) + np.maximum(cliff, left + 120.0 * L.smooth(fr, fr + 900.0, r)) * above
    left = left * (1.0 - cm) + cliff * cm
    right = 490.0 * g(th, 0.50, 0.22) ** 0.7 * L.smooth(1500.0, 3300.0, r) ** 1.3
    back = 60.0 * L.smooth(1600.0, 5200.0, r) * (0.6 + 0.4 * nz.fbm(X / 900.0, Y / 900.0, 3))
    h = plain + skirts + left + right + back
    # spurs and ravines down the mountains (over the cliff's top too), and the ground's small roughness
    steep = L.smooth(60.0, 220.0, h)
    rav = nz2.ridged(th * 26.0, r / 520.0, 5) - 0.45
    rw = 1.0 - cm * (1.0 - L.smooth(fr + 40.0, fr + 320.0, r))
    h = h + (95.0 * rav * steep * rw + 26.0 * (nz.fbm(X / 260.0, Y / 260.0, 4) - 0.5)) * L.smooth(0.0, 300.0, u)
    # the river: a broad low valley, and in it the river's channel between its walls
    dx = X - river_x(Y)
    rx = dx / (river_w(Y) + 0.09 * np.maximum(Y - 900.0, 0.0))
    valley = np.exp(-rx * rx)
    h = h * (1.0 - 0.93 * valley) + QUAY * valley
    h = np.maximum(h, QUAY)
    h = np.where(np.abs(dx) < river_w(Y), -4.0, h)
    ramp = L.smooth(0.0, 9.0, u)
    return np.where(u < 0.0, -4.0, -4.0 + (h + 4.0) * ramp)


def mount_h(X, Y):
    th, r = L.bearing_dist(X, Y)
    side = 0.40 + 0.60 * L.smooth(0.05, 0.56, np.abs(th - 0.02))
    rg = nz.ridged(X / 2600.0 + 3.1, Y / 2600.0 + 1.7, 7)
    gul = nz2.ridged(X / 650.0 + 9.0, Y / 650.0 + 4.0, 4)
    peaks = (1100.0 * g(th, -0.55, 0.08) * np.exp(-((r - 11500.0) / 2200.0) ** 2)
             + 1200.0 * g(th, 0.60, 0.08) * np.exp(-((r - 12500.0) / 2400.0) ** 2)
             + 800.0 * g(th, 0.10, 0.05) * np.exp(-((r - 15500.0) / 2500.0) ** 2))
    h = (240.0 + 1450.0 * rg * side + 150.0 * gul * side + peaks) * L.smooth(4200.0, 8000.0, r)
    return h - 30.0


def city_field(X, Y):
    """how thickly the city is built at each place (0..1), and what is known of the place on the way"""
    TH, RR = L.bearing_dist(X, Y)
    U = RR - shore_r(TH)
    Z = land_h(X, Y)
    dxr = np.abs(X - river_x(Y)) - river_w(Y)
    TJ = TH + 0.07 * (nz.fbm(X / 300.0 + 5.0, Y / 300.0, 3) - 0.5)
    mask = L.smooth(-0.62, -0.48, TJ) * (1.0 - L.smooth(0.54, 0.66, TJ))
    near_river = np.exp(-np.maximum(dxr, 0.0) / 380.0)
    near_bay = np.exp(-np.maximum(U - 30.0, 0.0) / 420.0)
    dens = np.clip(0.25 + 0.75 * np.maximum(near_river, 0.62 * near_bay), 0.0, 1.0) * np.exp(-np.maximum(Z - 25.0, 0.0) / 95.0) * mask
    dens *= np.clip(0.50 + 1.1 * (nz2.fbm(X / 260.0, Y / 260.0, 3) - 0.2), 0.0, 1.0)
    dens *= 1.0 - cliff_mask(TH) * L.smooth(1700.0, 1950.0, RR)
    dens *= (Z < 270.0) & (U > 6.0) & (dxr > 3.0)
    return dens, TH, RR, U, Z, dxr, near_river, near_bay


def urban(X, Y):
    d = city_field(X, Y)[0]
    return np.clip(d * 2.2, 0.0, 1.0)


# ---------- materials ----------
def ground_mat(name, base, rock=None, snow_from=None, snowy=(0.60, 0.63, 0.70, 1.0), paved=None, bump=0.30, bscale=0.09):
    """the ground: base; rock where it is steep; paving where the city is (the point attribute urb); snow up high"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.92
    geo = N.n('ShaderNodeNewGeometry')
    nsep = N.n('ShaderNodeSeparateXYZ', geo.outputs['Normal'])
    sep = N.n('ShaderNodeSeparateXYZ', geo.outputs['Position'])
    col = None
    if rock is not None:
        st = N.n('ShaderNodeMapRange', nsep.outputs['Z'], 0.62, 0.84, 1.0, 0.0)
        col = L.mix_rgb(N, st.outputs['Result'], base, rock)
    if paved is not None:
        ur = N.n('ShaderNodeAttribute', attribute_name='urb')
        mx = N.nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        N.link(ur.outputs['Factor'], mx.inputs[0])
        ins = [s for s in mx.inputs if s.type == 'RGBA']
        if col is not None:
            N.link(col, ins[0])
        else:
            ins[0].default_value = base
        ins[1].default_value = paved
        col = [s for s in mx.outputs if s.type == 'RGBA'][0]
    if snow_from is not None:
        tex = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.003, 6.0, 0.6)
        hgt = N.math('ADD', sep.outputs['Z'], N.math('MULTIPLY', N.math('SUBTRACT', tex.outputs['Factor'], 0.5), 260.0))
        hi = N.n('ShaderNodeMapRange', hgt, snow_from, snow_from + 120.0, 0.0, 1.0)
        flat = N.n('ShaderNodeMapRange', nsep.outputs['Z'], 0.45, 0.75, 0.0, 1.0)
        f = N.math('MULTIPLY', hi.outputs['Result'], flat.outputs['Result'])
        mx = N.nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        N.link(f, mx.inputs[0])
        ins = [s for s in mx.inputs if s.type == 'RGBA']
        if col is not None:
            N.link(col, ins[0])
        else:
            ins[0].default_value = base
        ins[1].default_value = snowy
        col = [s for s in mx.outputs if s.type == 'RGBA'][0]
    if col is None:
        b.inputs['Base Color'].default_value = base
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


RAINBOW = [(1.0, 0.42, 0.55), (0.72, 0.46, 1.0), (0.34, 0.84, 0.86), (1.0, 0.80, 0.34), (1.0, 0.54, 0.34), (0.46, 0.64, 1.0),
           (0.96, 0.50, 0.86), (0.56, 0.92, 0.56)]
WALLS = [(0.50, 0.47, 0.42), (0.58, 0.56, 0.52), (0.52, 0.44, 0.34), (0.55, 0.43, 0.29), (0.42, 0.41, 0.40), (0.54, 0.44, 0.41),
         (0.47, 0.46, 0.43), (0.60, 0.55, 0.46)]
ROOFS = [(0.065, 0.070, 0.085), (0.16, 0.085, 0.060), (0.10, 0.10, 0.11), (0.22, 0.11, 0.07), (0.085, 0.080, 0.075)]


def ramp(N, colours, fac):
    rp = N.n('ShaderNodeValToRGB')
    cr = rp.color_ramp
    cr.interpolation = 'CONSTANT'
    while len(cr.elements) < len(colours):
        cr.elements.new(0.5)
    for i, c in enumerate(colours):
        cr.elements[i].position = i / len(colours)
        cr.elements[i].color = (c[0], c[1], c[2], 1.0)
    N.link(fac, rp.inputs[0])
    return rp.outputs['Color']


def facade_mat(name, walls, roofs, E0=1.9, lit_lo=0.012, lit_hi=0.24, cool_share=0.06, cw=2.6, ch=3.0, wx=(0.32, 0.68),
               wy=(0.28, 0.80), shops=True, rainbow=True):
    """walls of stone with windows. Most windows are dark glass; each house has its own share of lit ones (from almost none
    to about a third; one in ten on the whole), warm, a few silver; some ground floors (the attribute shop) are lit
    taverns and shops; in the Rainbow quarter (rb 1) the houses are painted and their windows glow in many colours"""
    m = L.new_mat(name)
    try:
        m.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    fac = N.n('ShaderNodeAttribute', attribute_name='fac')
    bid = N.n('ShaderNodeAttribute', attribute_name='bid').outputs['Factor']
    rb = N.n('ShaderNodeAttribute', attribute_name='rb').outputs['Factor'] if rainbow else 0.0
    shop = N.n('ShaderNodeAttribute', attribute_name='shop').outputs['Factor'] if shops else 0.0
    sep = N.n('ShaderNodeSeparateXYZ', fac.outputs['Vector'])
    U, V = sep.outputs['X'], sep.outputs['Y']
    # each house its own rhythm of windows: their spacing, their storeys' height, their size
    vcw = N.math('MULTIPLY', cw, N.math('ADD', 0.80, N.math('MULTIPLY', N.math('FRACT', N.math('MULTIPLY', bid, 5.37)), 0.50)))
    vch = N.math('MULTIPLY', ch, N.math('ADD', 0.92, N.math('MULTIPLY', N.math('FRACT', N.math('MULTIPLY', bid, 2.71)), 0.20)))
    half = N.math('MULTIPLY', 0.5 * (wx[1] - wx[0]), N.math('ADD', 0.70, N.math('MULTIPLY', N.math('FRACT', N.math('MULTIPLY', bid, 9.13)), 0.55)))
    cu = N.math('FLOOR', N.math('DIVIDE', U, vcw))
    cv = N.math('FLOOR', N.math('DIVIDE', V, vch))
    fu = N.math('FRACT', N.math('DIVIDE', U, vcw))
    fv = N.math('FRACT', N.math('DIVIDE', V, vch))
    ground = N.math('MULTIPLY', N.math('LESS_THAN', V, vch), N.math('GREATER_THAN', V, 0.0))
    isshop = N.math('MULTIPLY', ground, N.math('GREATER_THAN', shop, 0.5)) if shops else 0.0
    # the opening: a window; a wide shop front on a lit ground floor
    wx0 = N.math('SUBTRACT', 0.5, half)
    wx1 = N.math('ADD', 0.5, half)
    x0 = N.math('ADD', wx0, N.math('MULTIPLY', isshop, N.math('SUBTRACT', 0.10, wx0))) if shops else wx0
    x1 = N.math('ADD', wx1, N.math('MULTIPLY', isshop, N.math('SUBTRACT', 0.90, wx1))) if shops else wx1
    y0 = N.math('ADD', wy[0], N.math('MULTIPLY', isshop, 0.06 - wy[0])) if shops else wy[0]
    win = N.math('MULTIPLY', N.math('GREATER_THAN', fu, x0), N.math('LESS_THAN', fu, x1))
    win = N.math('MULTIPLY', win, N.math('MULTIPLY', N.math('GREATER_THAN', fv, y0), N.math('LESS_THAN', fv, wy[1])))
    win = N.math('MULTIPLY', win, N.math('GREATER_THAN', V, 0.2))
    seed = N.n('ShaderNodeCombineXYZ', cu, cv, N.math('MULTIPLY', bid, 977.0))
    wn = N.n('ShaderNodeTexWhiteNoise', seed.outputs[0], noise_dimensions='3D')
    rgb = N.n('ShaderNodeSeparateXYZ', wn.outputs['Color'])
    # this house's share of lit windows: mostly few
    share = N.math('ADD', lit_lo, N.math('MULTIPLY', N.math('POWER', N.math('FRACT', N.math('MULTIPLY', bid, 13.7)), 2.2), lit_hi - lit_lo))
    if rainbow:
        share = N.math('ADD', share, N.math('MULTIPLY', rb, 0.12))
    if shops:
        share = N.math('ADD', share, N.math('MULTIPLY', isshop, 0.85))
    lit = N.math('MULTIPLY', win, N.math('LESS_THAN', wn.outputs['Value'], share))
    cool = N.math('LESS_THAN', rgb.outputs['X'], cool_share)
    if rainbow:
        cool = N.math('MULTIPLY', cool, N.math('SUBTRACT', 1.0, rb))
    warm = N.math('SUBTRACT', 1.0, cool)
    s = N.math('MULTIPLY', lit, N.math('ADD', 0.20, N.math('MULTIPLY', N.math('POWER', rgb.outputs['Y'], 2.0), 0.80)))
    if shops:
        s = N.math('MULTIPLY', s, N.math('ADD', 1.0, N.math('MULTIPLY', isshop, 0.6)))
    s = N.math('MULTIPLY', s, E0)
    # warm light, from candle-gold to warm white, by window
    wl = L.mix_rgb(N, rgb.outputs['Z'], WARM + (1.0,), WARM2 + (1.0,))
    if rainbow:
        wcol = N.nt.nodes.new('ShaderNodeMix')
        wcol.data_type = 'RGBA'
        N.link(rb, wcol.inputs[0])
        ci = [x for x in wcol.inputs if x.type == 'RGBA']
        N.link(wl, ci[0])
        N.link(ramp(N, RAINBOW, rgb.outputs['Z']), ci[1])
        wl = [x for x in wcol.outputs if x.type == 'RGBA'][0]
    ew = N.n('ShaderNodeEmission')
    N.link(wl, ew.inputs['Color'])
    N.link(L.eye_only(N, N.math('MULTIPLY', N.math('MULTIPLY', s, warm), fw)), ew.inputs['Strength'])
    ec = N.n('ShaderNodeEmission')
    ec.inputs['Color'].default_value = SILVER + (1.0,)
    N.link(L.eye_only(N, N.math('MULTIPLY', N.math('MULTIPLY', s, cool), fc)), ec.inputs['Strength'])
    # the surfaces: walls (by house), roofs (by house), dark glass in the windows
    b = N.n('ShaderNodeBsdfPrincipled')
    isroof = N.math('LESS_THAN', V, -0.5)
    wallc = ramp(N, walls, N.math('FRACT', N.math('MULTIPLY', bid, 7.31)))
    if rainbow:
        paint = N.nt.nodes.new('ShaderNodeMix')
        paint.data_type = 'RGBA'
        N.link(N.math('MULTIPLY', rb, 0.70), paint.inputs[0])
        pi = [x for x in paint.inputs if x.type == 'RGBA']
        N.link(wallc, pi[0])
        N.link(ramp(N, RAINBOW, N.math('FRACT', N.math('MULTIPLY', bid, 5.17))), pi[1])
        wallc = [x for x in paint.outputs if x.type == 'RGBA'][0]
    roofc = ramp(N, roofs, N.math('FRACT', N.math('MULTIPLY', bid, 3.91)))
    body = N.nt.nodes.new('ShaderNodeMix')
    body.data_type = 'RGBA'
    N.link(isroof, body.inputs[0])
    bi = [x for x in body.inputs if x.type == 'RGBA']
    N.link(wallc, bi[0])
    N.link(roofc, bi[1])
    bodyc = [x for x in body.outputs if x.type == 'RGBA'][0]
    # an unlit window: dark glass, or (about half of them) closed shutters, a little darker than the wall
    shut = N.math('MULTIPLY', N.math('GREATER_THAN', rgb.outputs['X'], 0.52), N.math('SUBTRACT', 1.0, lit))
    pane = N.nt.nodes.new('ShaderNodeMix')
    pane.data_type = 'RGBA'
    N.link(shut, pane.inputs[0])
    pn = [x for x in pane.inputs if x.type == 'RGBA']
    pn[0].default_value = (0.035, 0.037, 0.042, 1.0)
    shc = N.nt.nodes.new('ShaderNodeMix')
    shc.data_type = 'RGBA'
    shc.inputs[0].default_value = 0.45
    sh_in = [x for x in shc.inputs if x.type == 'RGBA']
    N.link(wallc, sh_in[0])
    sh_in[1].default_value = (0.0, 0.0, 0.0, 1.0)
    N.link([x for x in shc.outputs if x.type == 'RGBA'][0], pn[1])
    glass = N.nt.nodes.new('ShaderNodeMix')
    glass.data_type = 'RGBA'
    N.link(N.math('MULTIPLY', win, N.math('SUBTRACT', 1.0, isroof)), glass.inputs[0])
    gi = [x for x in glass.inputs if x.type == 'RGBA']
    N.link(bodyc, gi[0])
    N.link([x for x in pane.outputs if x.type == 'RGBA'][0], gi[1])
    N.link([x for x in glass.outputs if x.type == 'RGBA'][0], b.inputs['Base Color'])
    N.link(N.math('ADD', 0.88, N.math('MULTIPLY', N.math('MULTIPLY', win, N.math('SUBTRACT', 1.0, shut)), -0.62)), b.inputs['Roughness'])
    geo = N.n('ShaderNodeNewGeometry')
    bt = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 1.3, 6.0, 0.6)
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.12
    N.link(bt.outputs['Factor'], bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    a1 = N.n('ShaderNodeAddShader', b.outputs[0], ew.outputs[0])
    a2 = N.n('ShaderNodeAddShader', a1.outputs[0], ec.outputs[0])
    N.link(a2.outputs[0], N.out.inputs['Surface'])
    return m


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


M_LAND = ground_mat('land', (0.030, 0.036, 0.030, 1.0), rock=(0.085, 0.082, 0.078, 1.0), snow_from=470.0, paved=(0.17, 0.16, 0.15, 1.0))
M_MOUNT = ground_mat('mount', (0.040, 0.042, 0.050, 1.0), rock=(0.070, 0.070, 0.075, 1.0), snow_from=1050.0, bump=0.4, bscale=0.012)
M_CITY = facade_mat('city', WALLS, ROOFS)
M_GRAND = facade_mat('grand', [(0.60, 0.57, 0.52), (0.56, 0.54, 0.50)], [(0.12, 0.12, 0.15), (0.10, 0.11, 0.14)], E0=2.0,
                     lit_lo=0.30, lit_hi=0.62, cool_share=0.16, cw=4.2, ch=7.6, wx=(0.30, 0.70), wy=(0.12, 0.86), shops=False, rainbow=False)
M_LOGGIA = loggia_mat('loggia', (0.50, 0.47, 0.42, 1.0))
M_STONE = ground_mat('stone', (0.36, 0.34, 0.31, 1.0), bump=0.25, bscale=0.6)
M_PALE = ground_mat('pale', (0.58, 0.55, 0.50, 1.0), bump=0.15, bscale=0.9)
M_ROCK = ground_mat('rock', (0.11, 0.105, 0.10, 1.0), bump=0.5, bscale=0.05)
M_TREE = ground_mat('tree', (0.020, 0.032, 0.024, 1.0), bump=0.6, bscale=0.8)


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
L.polar_terrain('land', -0.90, 0.90, 1500, 650.0, 6000.0, 520, land_h, M_LAND, rpow=1.6, attrs={'urb': urban})
L.polar_terrain('mountains', -0.92, 0.92, 900, 4300.0, 24000.0, 180, mount_h, M_MOUNT, rpow=1.25)

LA = L.Lamps()


def lamp(x, y, z, kind, colour=None):
    """the lamps of the city, by kind: (power, bulb size, bulb brightness)"""
    p, br, be = dict(street=(70.0, 0.20, 55.0), stair=(45.0, 0.18, 50.0), quay=(95.0, 0.26, 60.0), walk=(80.0, 0.24, 60.0),
                     bridge=(55.0, 0.22, 60.0), arch=(160.0, 0.0, 0.0), lantern=(30.0, 0.20, 50.0), up=(420.0, 0.0, 0.0),
                     inner=(90.0, 0.0, 0.0), boat=(0.0, 0.30, 30.0))[kind]
    if colour is None:
        r = rnd.random()
        colour = WARM if r < 0.55 else (WARM2 if r < 0.82 else SILVER)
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
    while yy < 3000.0:
        x = float(river_x(np.array(yy))) + side * (float(river_w(np.array(yy))) + 4.0)
        if rnd.random() < 0.88:
            lamp(x, yy, QUAY + 4.4, 'walk')
            quay_trees.append((x + side * 6.0, yy + 9.0))
        yy += 22.0 * rnd.uniform(0.85, 1.15)

# ---------- the walls of the quays and of the river ----------
QW = L.Builder()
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
    for yy in np.arange(930.0, 3600.0, 6.0):
        line.append((float(river_x(np.array(yy))) + side * float(river_w(np.array(yy))), yy))
    wall_strip(QW, line, -3.0, QUAY + 0.35)
QW.obj('quays', M_STONE)

# ---------- the bridges: arches of stone, lamps along them and lights under the arches ----------
print('bridges', flush=True)
S = L.Builder()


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
            lamp(x, yy, deck + 3.6, 'bridge', WARM if k % 3 else SILVER)
        k += 1
        x += 12.0


bridge(1040.0, 17.0, 7)
bridge(1420.0, 15.0, 6, width=13.0, extra=28.0)
bridge(1840.0, 14.0, 5, width=12.0, extra=24.0)

# ---------- the palace cut into the cliff ----------
print('palace', flush=True)
r_f = R_BACK - 3.0        # the arcade's inner walls (9 m behind) are in the rock; its pillars stand out in front
px, py = r_f * math.sin(th_p), r_f * math.cos(th_p)
yaw_p = -th_p
c_, s_ = math.cos(yaw_p), math.sin(yaw_p)
P = L.Builder()          # its stone (pale), with windows
PL = L.Builder()         # the lit inner walls of its arcades
PS = L.Builder()         # its plain stone: pillars, slabs, balustrades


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
L.dome(P, x, y, Z2 + 24.3, 9.0, 0.21, seg=20, rings=8, stretch=1.15, spike=5.0)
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
    L.dome(P, xx, yy, z0 + 15.0, rr, 0.5, stretch=1.15, spike=4.0)
    for a in (-0.6, 0.6):
        lamp(xx + rr * 1.9 * math.sin(a), yy - rr * 1.9 * math.cos(a), z0 + 1.0, 'up', WARM2)

# ---------- boats in the bay, each with a lantern; villages far up the valley ----------
for k in range(34):
    t2 = rnd.uniform(-0.55, 0.60)
    if abs(t2 - TH_R) < 0.05:
        continue
    r = float(shore_r(np.array(t2))) - rnd.uniform(14.0, 90.0)
    lamp(r * math.sin(t2), r * math.cos(t2), rnd.uniform(1.4, 2.6), 'boat', WARM if rnd.random() < 0.8 else SILVER)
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
B = L.Builder(extras=('rb', 'shop'))
step = 8.5
xs = np.arange(-2100.0, 2000.0, step)
ys = np.arange(760.0, 3000.0, step)
GX, GY = np.meshgrid(xs, ys)
GX = GX + (np.random.RandomState(4).rand(*GX.shape) - 0.5) * step * 0.8
GY = GY + (np.random.RandomState(5).rand(*GY.shape) - 0.5) * step * 0.8
dens, TH, RR, U, Z, dxr, near_river, near_bay = city_field(GX, GY)
gx = 1.6
slope = np.hypot((land_h(GX + gx, GY) - land_h(GX - gx, GY)) / (2 * gx), (land_h(GX, GY + gx) - land_h(GX, GY - gx)) / (2 * gx))
band = np.mod(Z, 12.0) / 12.0
ok = (U > 14.0) & (dxr > 9.0) & (slope < 0.95) & (Z > 2.0) & (Z < 262.0) & ((band > 0.17) | (Z < 14.0))
pick = ok & (np.random.RandomState(6).rand(*GX.shape) < np.clip(dens, 0.0, 0.95))
rain = (TH > 0.13) & (TH < 0.31) & (U > 60.0) & (U < 700.0)
n_b = n_skip = n_shop = 0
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
    B.cur['rb'] = 1.0 if rbw else 0.0
    B.cur['shop'] = 1.0 if rnd.random() < 0.40 * fr else 0.0
    n_shop += B.cur['shop'] > 0
    bid = rnd.random()
    L.house(B, cx, cy, z0, w, d, h, yaw, bid, roof=roof, roof_h=min(w, d) * (0.24 if roof == 'hip' else 0.34))
    if roof == 'flat':
        c, s = math.cos(yaw), math.sin(yaw)
        for (ox, oy, pw, pd) in ((0.0, -d / 2 + 0.2, w, 0.4), (0.0, d / 2 - 0.2, w, 0.4), (-w / 2 + 0.2, 0.0, 0.4, d), (w / 2 - 0.2, 0.0, 0.4, d)):
            X, Y = L.rot(ox, oy, c, s)
            L.house(B, cx + X, cy + Y, z0 + h, pw, pd, 0.9, yaw, bid, roof='flat', sink=0.0, blank=True)
    elif floors >= 4 and nr > 0.5 and rnd.random() < 0.10:
        L.dome(B, cx, cy, z0 + h, min(w, d) * 0.36, bid, seg=12, rings=5, stretch=1.1)
    n_b += 1
print('  houses', n_b, 'skipped for lanes', n_skip, 'lit ground floors', n_shop, 'rainbow', int((pick & rain).sum()), flush=True)

# ---------- trees: woods on the mountains' lower slopes, cypresses and gardens in the city, trees along the quays ----------
print('trees', flush=True)
T = L.Trees()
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
    T.fir(x, y, z - 0.5, h, h * rnd.uniform(0.20, 0.30), tiers=2, seg=5)
cyp = (np.random.RandomState(11).rand(NT) < 0.035) & (tu > 20.0) & (~tin) & (np.abs(tth) < 0.6) & (tz > 3.0) & (tz < 160.0)
cyp &= np.array([not lamp_xy.query_ball_point((x, y), 3.0) for x, y in zip(tx, ty)]) if cyp.any() else cyp
for x, y, z in zip(tx[cyp], ty[cyp], tz[cyp]):
    if rnd.random() < 0.6:
        h = rnd.uniform(9.0, 15.0)
        T.fir(x, y, z - 0.5, h, rnd.uniform(1.1, 1.8), tiers=1, seg=6, trunk=0.05)
    else:
        h = rnd.uniform(7.0, 12.0)
        T.broad(x, y, z - 0.5, h, h * rnd.uniform(0.32, 0.42))
for (x, y) in quay_trees:
    h = rnd.uniform(8.0, 12.0)
    T.broad(x, y, QUAY - 0.3, h, h * rnd.uniform(0.34, 0.44), seg=8)
print('  trees', int(keep.sum()), 'in the city', int(cyp.sum()), 'by the water', len(quay_trees), flush=True)
T.obj('trees', M_TREE)

B.obj('houses', M_CITY)
P.obj('palace', M_GRAND)
ob = PL.obj('arcades', M_LOGGIA)
PS.obj('palace_stone', M_PALE)
S.obj('bridges', M_STONE)
LA.build(sc)

# ---------- the light: a moon behind the right shoulder (not in the picture), and the sky ----------
moon = L.sun(sc, 112.0, 28.0, 0.0, colour=(0.74, 0.81, 1.0, 1.0), angle_deg=0.55)
moon['on'] = 1.0
bg = L.setup_world(sc, (0.010, 0.013, 0.030, 1.0), 1.0)
print('render', flush=True)
ch = L.render_all(sc, OUT, moon, bg, 1.0, LA, SPP)
if not L.CROP:
    lights = L.halos(ch)
    n = L.save_channels(ch, lights, os.path.join(OUT, 'land_city'))
    print('wrote', os.path.join(OUT, 'land_city_*'), n, flush=True)
for k in ('S', 'Gr', 'Er', 'D'):
    a = ch[k][ch['A'] > 0.5]
    print(k, 'p50 %.4f p99 %.4f p999 %.4f max %.3f' % (np.percentile(a, 50), np.percentile(a, 99), np.percentile(a, 99.9), a.max()))
