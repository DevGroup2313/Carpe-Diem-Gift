"""The realism kit for the Quiet Screen's landscapes (version 5). The aim: cities that read as real places seen at
night, with depth and definition, and as lived in (the earlier, simpler models read as toys).

What it adds to land_lib and land_kit:
  * surfaces from photo scans (plaster, mud brick, dressed stone, roof tiles, reed, planks; sand, soil, rock, grass and
    palm bark), each laid on at its real size; each building has its own colour and its own patch of the scan, and is
    weathered (dirt at the foot of its walls, streaks under the roof line, patches of newer plaster);
  * windows and doorways as real openings in the walls that face the eye, deep enough to hold a shadow: most dark, some
    shuttered, some lit by a lamp within, whose light falls on the sill, the reveal and the street;
  * roofs that read as lived on: parapets of uneven height, roof rooms, awnings, jars;
  * trees and shrubs from photo scans, and date palms with feathered fronds;
  * the moon's light kept in colour (before, the land was one tint of grey).

The scans are CC0 (public domain) assets from Poly Haven (polyhaven.com). They are not kept in the repository:
tools/fetch_assets.sh fetches them into LAND_ASSETS (by default ./assets beside this file).

Use: import land_real as R after land_lib and land_kit; R.install() makes land_lib.house and land_kit.flat_house build
the detailed kind of house whenever they are given an R.Builder (an old land_lib.Builder still gets the old house).
"""
import os, math, random
import numpy as np
import bpy
import land_lib as L
import land_kit as K

ASSETS = os.environ.get('LAND_ASSETS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
try:
    # the downloaded files are data, never code: no script in a .blend may run
    bpy.context.preferences.filepaths.use_scripts_auto_execute = False
except Exception:
    pass

# the scans, and the real width of one tile of each (metres; from Poly Haven's own measures)
TEX = dict(white_stucco=2.0, clay_plaster=2.0, plastered_wall_02=2.23, clay_block_wall=2.0, large_sandstone_blocks_01=3.0,
           white_sandstone_blocks_02=2.0, seaworn_sandstone_brick=1.69, clay_roof_tiles_02=2.5, reed_roof_04=2.5,
           rock_face=2.38, cliff_side=1.83, coast_sand_01=15.0, dry_ground_01=4.0, aerial_grass_rock=15.0,
           brown_planks_05=1.0, palm_tree_bark=1.3)

# the kinds of surface; each is a material of its own, and a face's material is chosen by its kind
PLASTER, MUD, STONE, ROOF, TILES, WOOD, REED, OPENING, GILT, CLOTH, GLAZE = range(11)
NKINDS = 11

# lamplight in a room, as seen through its window: an oil lamp, a fire, a brighter lamp
LAMPS = ((1.0, 0.50, 0.18), (1.0, 0.40, 0.12), (1.0, 0.60, 0.28))
SPILL = []        # value nodes: the openings' lamplight on what is round them (on in the render of the lamps' light only)


def srgb(r, g, b):
    """a colour as the eye sees it on a screen (sRGB, 0 to 1), as the renderer takes it (linear)"""
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in (r, g, b))


# the colours of painted and lime-washed walls in old towns of the south: lime, the earths (ochres, siennas, red
# ochre), and a little blue and green (as seen in daylight; the scans add the grain and the stains)
PAINTS = dict(
    lime=srgb(0.90, 0.88, 0.82), cream=srgb(0.91, 0.83, 0.64), ivory=srgb(0.88, 0.84, 0.72), sand=srgb(0.84, 0.74, 0.56),
    ochre=srgb(0.86, 0.62, 0.28), saffron=srgb(0.92, 0.70, 0.26), mustard=srgb(0.80, 0.64, 0.24), straw=srgb(0.92, 0.80, 0.46),
    peach=srgb(0.93, 0.68, 0.50), apricot=srgb(0.92, 0.58, 0.34), coral=srgb(0.88, 0.48, 0.38), salmon=srgb(0.91, 0.60, 0.50),
    terracotta=srgb(0.76, 0.40, 0.25), sienna=srgb(0.68, 0.34, 0.20), oxblood=srgb(0.58, 0.22, 0.18), rust=srgb(0.72, 0.36, 0.22),
    rose=srgb(0.88, 0.56, 0.58), pink=srgb(0.93, 0.68, 0.68), raspberry=srgb(0.76, 0.34, 0.42),
    sky=srgb(0.58, 0.72, 0.82), cobalt=srgb(0.30, 0.46, 0.72), teal=srgb(0.30, 0.60, 0.60), turquoise=srgb(0.40, 0.70, 0.70),
    sage=srgb(0.62, 0.70, 0.52), olive=srgb(0.58, 0.60, 0.38), lilac=srgb(0.74, 0.64, 0.82), violet=srgb(0.56, 0.44, 0.70))


def paint(rnd, weights, fade=0.22, jitter=0.08):
    """a wall's colour: one of the paints in weights ({name: how often}), each wall a little different, and weathered (the
    paint faded towards lime, by up to fade)"""
    names = list(weights)
    c = PAINTS[rnd.choices(names, [weights[n] for n in names])[0]]
    k = 1.0 + rnd.uniform(-jitter, jitter)
    f = rnd.uniform(0.0, fade)
    w = PAINTS['lime']
    return tuple(min(1.0, (a * (1.0 - f) + b * f) * k * rnd.uniform(0.97, 1.03)) for a, b in zip(c, w))


# ---------------------------------------------------------------------------------------------------------------------
# the scans
_img = {}
_mean = {}


def image(name, m):
    key = (name, m)
    if key not in _img:
        p = os.path.join(ASSETS, 'tex', name, '%s_%s_1k.jpg' % (name, m))
        im = bpy.data.images.load(p, check_existing=True)
        if m != 'diff':
            im.colorspace_settings.name = 'Non-Color'
        _img[key] = im
    return _img[key]


def mean_colour(name):
    """a scan's average colour (linear): its detail is laid over a colour of our own by dividing by this"""
    if name not in _mean:
        from PIL import Image
        a = np.asarray(Image.open(os.path.join(ASSETS, 'tex', name, '%s_diff_1k.jpg' % name)).convert('RGB'), dtype=np.float32)[::4, ::4] / 255.0
        lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
        _mean[name] = lin.reshape(-1, 3).mean(0)
    return _mean[name]


def tex(N, name, m, vec, box=False):
    t = N.nt.nodes.new('ShaderNodeTexImage')
    t.image = image(name, m)
    t.interpolation = 'Linear'
    if box:
        t.projection = 'BOX'
        t.projection_blend = 0.3
    N.link(vec, t.inputs['Vector'])
    return t.outputs['Color']


def cmix(N, f, a, b):
    """colour a to b by f; each a socket or a constant"""
    m = N.nt.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    if isinstance(f, (int, float)):
        m.inputs[0].default_value = f
    else:
        N.link(f, m.inputs[0])
    ins = [s for s in m.inputs if s.type == 'RGBA']
    for s, v in zip(ins, (a, b)):
        if isinstance(v, (tuple, list)):
            s.default_value = tuple(v) + (1.0,) * (4 - len(v))
        else:
            N.link(v, s)
    return [s for s in m.outputs if s.type == 'RGBA'][0]


def fmix(N, f, a, b):
    return N.math('ADD', a, N.math('MULTIPLY', f, N.math('SUBTRACT', b, a)))


def cmul(N, a, b):
    """colour times colour (or times a number socket)"""
    return N.vmath('MULTIPLY', a, b)


def cscale(N, a, k):
    node = N.nt.nodes.new('ShaderNodeVectorMath')
    node.operation = 'SCALE'
    N.link(a, node.inputs[0])
    if isinstance(k, (int, float)):
        node.inputs['Scale'].default_value = k
    else:
        N.link(k, node.inputs['Scale'])
    return node.outputs[0]


def smoothstep(N, x, e0, e1):
    return N.n('ShaderNodeMapRange', x, e0, e1, 0.0, 1.0, interpolation_type='SMOOTHSTEP').outputs['Result']


def scans(N, names, U, V, sel, scale=1.0, offs=None, box_vec=None):
    """one of the scans in names, chosen by sel (0..1): its detail (a colour about 1 on average), roughness and height.
    Laid on by (U, V) in metres (each scan at its own size, times scale), offset by offs (x, y sockets); or, with box_vec
    (a position in metres), by a box projection"""
    outs = []
    for nm in names:
        size = TEX[nm] * scale
        if box_vec is not None:
            vec = N.vmath('MULTIPLY', box_vec, (1.0 / size, 1.0 / size, 1.0 / size))
            box = True
        else:
            uu = N.math('DIVIDE', U, size)
            vv = N.math('DIVIDE', V, size)
            if offs is not None:
                uu = N.math('ADD', uu, offs[0])
                vv = N.math('ADD', vv, offs[1])
            vec = N.n('ShaderNodeCombineXYZ', uu, vv, 0.0).outputs[0]
            box = False
        d = tex(N, nm, 'diff', vec, box)
        r = tex(N, nm, 'rough', vec, box)
        h = tex(N, nm, 'disp', vec, box)
        mc = mean_colour(nm)
        dn = N.vmath('MULTIPLY', d, tuple(float(1.0 / max(c, 1e-3)) for c in mc))
        outs.append((dn, r, h))
    dn, r, h = outs[0]
    for i in range(1, len(outs)):
        f = N.math('GREATER_THAN', sel, i / len(outs))
        dn = cmix(N, f, dn, outs[i][0])
        r = fmix(N, f, r, outs[i][1])
        h = fmix(N, f, h, outs[i][2])
    return dn, r, h


def attr(N, name, out='Factor'):
    return N.n('ShaderNodeAttribute', attribute_name=name).outputs[out]


# ---------------------------------------------------------------------------------------------------------------------
# the materials of the buildings
def surface(name, names, detail=1.0, rough=1.0, bump=0.35, grime=1.0, patch=0.10, scale=1.0, metal=0.0, macro=0.0):
    """a wall, roof or stone surface: the face's own colour (col) with the detail of a scan over it (detail: how much),
    each building its own patch of the scan; weathered (grime: dirt at the foot of the walls, streaks from the roof line;
    patch: blotches of newer and older plaster; macro: broad weathering, whole stretches of a great wall or a stage paler
    or darker, larger than any patch, so a monument seen from afar is never one flat colour)"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    fac = N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector']
    sep = N.n('ShaderNodeSeparateXYZ', fac)
    U, V = sep.outputs['X'], sep.outputs['Y']
    bid = attr(N, 'bid')
    col = attr(N, 'col', 'Color')
    top = attr(N, 'top')
    offs = (N.math('MULTIPLY', N.math('FRACT', N.math('MULTIPLY', bid, 12.9898)), 7.0),
            N.math('MULTIPLY', N.math('FRACT', N.math('MULTIPLY', bid, 78.233)), 7.0))
    sel = N.math('FRACT', N.math('MULTIPLY', bid, 5.37))
    dn, r, h = scans(N, names, U, V, sel, scale=scale, offs=offs)
    if detail != 1.0:
        dn = cmix(N, detail, (1.0, 1.0, 1.0), dn)
    alb = cmul(N, col, dn)
    geo = N.n('ShaderNodeNewGeometry')
    # walls only (top > 0: the wall's height over its foot): dirt at the foot, streaks from the roof line
    isw = N.math('GREATER_THAN', top, 0.1)
    if grime > 0:
        foot = N.math('EXPONENT', N.math('DIVIDE', N.math('MAXIMUM', V, 0.0), -0.8))
        foot = N.math('SUBTRACT', 1.0, N.math('MULTIPLY', N.math('MULTIPLY', foot, isw), 0.38 * grime))
        sv = N.n('ShaderNodeCombineXYZ', N.math('MULTIPLY', U, 1.7), N.math('MULTIPLY', V, 0.10), N.math('MULTIPLY', bid, 37.0)).outputs[0]
        sn = N.n('ShaderNodeTexNoise', sv, None, 1.0, 2.0, 0.5).outputs['Factor']
        st = N.math('MULTIPLY', smoothstep(N, sn, 0.46, 0.72), smoothstep(N, V, N.math('SUBTRACT', top, 7.0), N.math('SUBTRACT', top, 0.2)))
        st = N.math('SUBTRACT', 1.0, N.math('MULTIPLY', N.math('MULTIPLY', st, isw), 0.30 * grime))
        alb = cscale(N, alb, N.math('MULTIPLY', foot, st))
    if patch > 0:
        pn = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 0.33, 3.0, 0.55).outputs['Factor']
        alb = cscale(N, alb, N.math('ADD', 1.0, N.math('MULTIPLY', N.math('SUBTRACT', pn, 0.5), 2.0 * patch)))
    if macro > 0:
        mn = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 1.0 / 14.0, 4.0, 0.55).outputs['Factor']
        alb = cscale(N, alb, N.math('ADD', 1.0, N.math('MULTIPLY', N.math('SUBTRACT', mn, 0.5), 2.0 * macro)))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(alb, b.inputs['Base Color'])
    N.link(N.math('MINIMUM', N.math('MULTIPLY', r, rough), 1.0), b.inputs['Roughness'])
    b.inputs['Metallic'].default_value = metal
    if bump > 0:
        bn = N.n('ShaderNodeBump')
        bn.inputs['Strength'].default_value = bump
        bn.inputs['Distance'].default_value = 0.03
        N.link(h, bn.inputs['Height'])
        N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def opening_mat(name='openings', E=1.0):
    """the openings in the walls (fac: 0..1 across and up). lit > 0: lamplight within, of colour col, strongest low and
    in the middle of the room; some with one leaf of a shutter closed. lit == 0: a dark room. lit < 0: shutters (wood
    of colour col). The lamplight shows to the eye in the render of the lights, and falls on the sill, the reveal and the
    street in the render of the lamps' light (SPILL)."""
    m = L.new_mat(name)
    try:
        m.cycles.emission_sampling = 'FRONT'
    except Exception:
        pass
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    fs = N.value(0.0, 'SPILL')
    SPILL.append(fs)
    fac = N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector']
    sep = N.n('ShaderNodeSeparateXYZ', fac)
    u, v = sep.outputs['X'], sep.outputs['Y']
    lit = attr(N, 'lit')
    col = attr(N, 'col', 'Color')
    geo = N.n('ShaderNodeNewGeometry')
    rpi = geo.outputs['Random Per Island']
    is_lit = N.math('GREATER_THAN', lit, 0.001)
    is_shut = N.math('LESS_THAN', lit, -0.5)
    # shutters: planks, a dark seam between the two leaves
    pv = N.n('ShaderNodeCombineXYZ', N.math('MULTIPLY', u, 0.9), N.math('MULTIPLY', v, 1.4), 0.0).outputs[0]
    planks = tex(N, 'brown_planks_05', 'diff', pv)
    pm = mean_colour('brown_planks_05')
    planks = N.vmath('MULTIPLY', planks, tuple(float(1.0 / c) for c in pm))
    seam = N.math('SUBTRACT', 1.0, N.math('MULTIPLY', N.math('LESS_THAN', N.math('ABSOLUTE', N.math('SUBTRACT', u, 0.5)), 0.025), 0.85))
    wood = cscale(N, cmul(N, col, planks), seam)
    # one leaf closed on some lit windows (which leaf: by the window's own random number)
    half = N.math('MULTIPLY', is_lit, N.math('LESS_THAN', rpi, 0.30))
    left = N.math('LESS_THAN', rpi, 0.15)
    side = fmix(N, left, N.math('GREATER_THAN', u, 0.52), N.math('LESS_THAN', u, 0.48))
    closed = N.math('MAXIMUM', is_shut, N.math('MULTIPLY', half, side))
    room = (0.010, 0.009, 0.008, 1.0)
    base = cmix(N, closed, room, wood)
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(base, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    # the lamplight: a soft glow brightest low and in the middle; each window a little different
    prof = N.math('MULTIPLY', N.math('ADD', 0.55, N.math('MULTIPLY', N.math('SUBTRACT', 1.0, v), 0.45)),
                  N.math('SUBTRACT', 1.0, N.math('MULTIPLY', N.math('ABSOLUTE', N.math('SUBTRACT', u, 0.5)), 0.7)))
    var = N.math('ADD', 0.70, N.math('MULTIPLY', N.math('FRACT', N.math('MULTIPLY', rpi, 7.13)), 0.6))
    s = N.math('MULTIPLY', N.math('MULTIPLY', N.math('MAXIMUM', lit, 0.0), prof), N.math('MULTIPLY', var, E))
    s = N.math('MULTIPLY', s, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', closed, 0.93)))
    lp = N.n('ShaderNodeLightPath')
    cam = lp.outputs['Is Camera Ray']
    sw = fmix(N, cam, fs.outputs[0], fw)
    e = N.n('ShaderNodeEmission')
    N.link(col, e.inputs['Color'])
    N.link(N.math('MULTIPLY', s, sw), e.inputs['Strength'])
    add = N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0])
    N.link(add.outputs[0], N.out.inputs['Surface'])
    return m


def gilt_mat(name='gilt'):
    m = L.new_mat(name)
    N = L.Nodes(m)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.92, 0.70, 0.34, 1.0)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.32
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


def cloth_mat(name='cloth'):
    """awnings and furled sails: the face's colour, a little of the light behind showing through"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    col = attr(N, 'col', 'Color')
    geo = N.n('ShaderNodeNewGeometry')
    wv = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 2.5, 4.0, 0.6).outputs['Factor']
    c2 = cscale(N, col, N.math('ADD', 0.82, N.math('MULTIPLY', wv, 0.36)))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(c2, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    t = N.n('ShaderNodeBsdfTranslucent')
    N.link(c2, t.inputs['Color'])
    mx = N.n('ShaderNodeMixShader', 0.30, b.outputs[0], t.outputs[0])
    N.link(mx.outputs[0], N.out.inputs['Surface'])
    return m


def materials(prefix='', plaster=('plastered_wall_02', 'white_stucco', 'clay_plaster'),
              mud=('clay_block_wall', 'clay_plaster', 'seaworn_sandstone_brick'),
              stone=('white_sandstone_blocks_02', 'large_sandstone_blocks_01'), roof=('dry_ground_01', 'clay_plaster'),
              tiles=('clay_roof_tiles_02',), E=1.0, stone_detail=0.75, stone_patch=0.10, macro=0.0):
    """the materials of the buildings, one for each kind of surface (stone_detail: how strongly the stone scan's
    courses and blocks show; 1 for a great monument seen near; macro: the broad weathering of plaster, brick and stone)"""
    p = prefix
    return {PLASTER: surface(p + 'plaster', plaster, detail=0.85, rough=1.0, bump=0.30, grime=1.0, patch=0.10, macro=macro),
            MUD: surface(p + 'mud', mud, detail=1.0, rough=1.0, bump=0.45, grime=1.1, patch=0.12, macro=macro),
            STONE: surface(p + 'stone', stone, detail=stone_detail, rough=0.9, bump=0.30, grime=0.9, patch=stone_patch, macro=macro),
            ROOF: surface(p + 'roof', roof, detail=0.9, rough=1.0, bump=0.35, grime=0.0, patch=0.15),
            TILES: surface(p + 'tiles', tiles, detail=1.0, rough=0.9, bump=0.55, grime=0.0, patch=0.08),
            WOOD: surface(p + 'wood', ('brown_planks_05',), detail=0.9, rough=1.0, bump=0.3, grime=0.3, patch=0.10, scale=1.5),
            REED: surface(p + 'reed', ('reed_roof_04',), detail=1.0, rough=1.0, bump=0.5, grime=0.0, patch=0.12),
            OPENING: opening_mat(p + 'openings', E=E),
            GILT: gilt_mat(p + 'gilt'),
            CLOTH: cloth_mat(p + 'cloth'),
            GLAZE: surface(p + 'glaze', ('clay_block_wall',), detail=0.55, rough=0.55, bump=0.25, grime=0.5, patch=0.05, macro=macro * 0.6)}


def set_spill(on):
    for n in SPILL:
        n.outputs[0].default_value = 1.0 if on else 0.0


# ---------------------------------------------------------------------------------------------------------------------
# the builder
class Builder:
    """gathers the shapes of one part of a scene into one mesh. Each face has its kind of surface (its material), its
    colour (col), its building's number (bid), its lamplight (lit: openings only), the height of its wall over the wall's
    foot (top: walls only; 0 elsewhere) and its place on the surface in metres (fac; worked out from the face itself
    where a shape gives none). cur holds what the next shapes get: kind, col, roof (the kind of a flat roof), rcol (its
    colour), pitch (the kind of a sloping roof), pcol (its colour), open (how the walls are opened: a style, or None)"""
    def __init__(self, seed=1, kind=PLASTER, col=(0.60, 0.57, 0.50), open_style=None, lamps=None):
        self.v, self.f, self.uv = [], [], []
        self.kind, self.col, self.bid, self.lit, self.top = [], [], [], [], []
        self.nv = 0
        self.rs = random.Random(seed)
        self.lamps = lamps
        self.cur = dict(kind=kind, col=tuple(col), roof=None, rcol=None, pitch=TILES, pcol=(0.42, 0.20, 0.12), open=open_style,
                        lit=0.0, top=0.0)
        self.counts = dict(openings=0, lit=0, panes=0)

    def add(self, verts, faces, facs, bid, kind=None, col=None, lit=None, top=None):
        """faces: lists of indices into verts; facs: for each face its corners' (u, v) in metres, or None. kind, col, lit
        and top: one for all the faces, or a list with one for each"""
        n = len(faces)

        def each(x, dflt):
            x = dflt if x is None else x
            if isinstance(x, list):
                return x
            return [x] * n
        self.v.append(np.asarray(verts, dtype=np.float32).reshape(-1, 3))
        for k, fc in enumerate(faces):
            self.f.append([i + self.nv for i in fc])
            self.uv.append(None if facs is None or facs[k] is None or facs[k][0][0] < -0.5 and facs[k][0][1] < -0.5 else facs[k])
        self.kind += each(kind, self.cur['kind'])
        self.col += [tuple(c) for c in each(col, self.cur['col'])]
        self.bid += [float(bid)] * n
        self.lit += each(lit, self.cur['lit'])
        self.top += each(top, self.cur['top'])
        self.nv += len(verts)

    def obj(self, name, mats):
        """the mesh, with mats ({kind: material}) for the kinds it has"""
        if not self.v:
            return None
        V = np.concatenate(self.v)
        sizes = np.array([len(f) for f in self.f], dtype=np.int64)
        flat = np.concatenate([np.asarray(f, dtype=np.int64) for f in self.f])
        starts = np.zeros(len(sizes), dtype=np.int64)
        starts[1:] = np.cumsum(sizes)[:-1]
        # each face's own frame, for the faces that came without one: walls (u along the wall's level, v up), and
        # floors, roofs and slopes (u, v: x, y)
        p0, p1, p2 = V[flat[starts]], V[flat[starts + 1]], V[flat[starts + 2]]
        nrm = np.cross(p1 - p0, p2 - p0)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        hz = np.hypot(nrm[:, 0], nrm[:, 1])
        tx = np.where(hz > 1e-6, -nrm[:, 1] / np.maximum(hz, 1e-9), 1.0)
        ty = np.where(hz > 1e-6, nrm[:, 0] / np.maximum(hz, 1e-9), 0.0)
        face_of = np.repeat(np.arange(len(sizes)), sizes)
        P = V[flat]
        steep = np.abs(nrm[face_of, 2]) < 0.7
        au = np.where(steep, P[:, 0] * tx[face_of] + P[:, 1] * ty[face_of], P[:, 0])
        av = np.where(steep, P[:, 2], P[:, 1])
        uv = np.stack([au, av], -1).astype(np.float32)
        for k, given in enumerate(self.uv):
            if given is not None:
                uv[starts[k]:starts[k] + sizes[k]] = np.asarray(given, dtype=np.float32)
        kinds = np.array(self.kind, dtype=np.int64)
        present = sorted(set(kinds.tolist()))
        idx = np.zeros(NKINDS, dtype=np.int64)
        for i, k in enumerate(present):
            idx[k] = i
        col = np.array([tuple(c[:3]) + (1.0,) for c in self.col], dtype=np.float32)
        ob = L.mesh_object(name, V, self.f, None,
                           face_attrs={'bid': ('FLOAT', np.array(self.bid, dtype=np.float32)), 'col': ('FLOAT_COLOR', col),
                                       'lit': ('FLOAT', np.array(self.lit, dtype=np.float32)), 'top': ('FLOAT', np.array(self.top, dtype=np.float32))},
                           corner_attrs={'fac': ('FLOAT2', uv)})
        for k in present:
            ob.data.materials.append(mats[k])
        ob.data.polygons.foreach_set('material_index', idx[kinds].astype(np.int32))
        print('  %s: %d faces; openings %d (%d lit), far panes %d' % (name, len(self.f), self.counts['openings'], self.counts['lit'],
                                                                    self.counts['panes']), flush=True)
        return ob


# ---------------------------------------------------------------------------------------------------------------------
# houses with openings
STYLE = dict(storey=3.2, win=(0.60, 0.95), ratio=(1.15, 1.55), space=(2.7, 4.0), p_ground=0.22, p_upper=0.70, door=(7.0, 14.0),
             lit=0.28, shut=0.35, E=1.3, near=2400.0, far=7000.0, depth=0.32, shutter=(0.20, 0.13, 0.08),
             dark=(0.012, 0.010, 0.009), lamps=LAMPS, door_lit=0.16, g_sill=1.75, g_k=0.65, shopfront=False, shop_lit=0.8)


def style(**kw):
    s = dict(STYLE)
    s.update(kw)
    return s


def plan_openings(rs, length, h, sty):
    """where the windows and doors go on a wall `length` long and h high: (u0, u1, v0, v1, 'win' or 'door'), u along
    the wall from its start, v up from its foot. Ground floors mostly blank (as the streets of old towns were), small high
    windows if any; the floors above with windows in a row; a door every so often"""
    out = []
    if length < 2.2 or h < 2.3:
        return out
    st = sty['storey']
    floors = max(1, int((h + 0.4) / st))
    ww = rs.uniform(*sty['win'])
    wh = ww * rs.uniform(*sty['ratio'])
    sp = max(ww + 1.0, rs.uniform(*sty['space']))
    n = int((length - 0.6) / sp)
    if n < 1:
        n, sp = 1, length
    off = (length - n * sp) / 2.0 + sp / 2.0
    nd = int(length / rs.uniform(*sty['door']) + rs.random() * 0.8)
    doors = set(rs.sample(range(n), min(nd, n))) if nd > 0 else set()
    shop = sty.get('shopfront', False)
    if shop:
        # the ground floor a shop or a tavern: wide openings on the street, most of them lit, a step up from it
        k = max(1, int(length / rs.uniform(3.6, 5.0)))
        sw = length / k
        for i in range(k):
            ow = min(sw - 0.7, rs.uniform(2.0, 2.9))
            oh = min(st - 0.45, h - 0.4, rs.uniform(2.3, 2.7))
            u = (i + 0.5) * sw + rs.uniform(-0.15, 0.15)
            if ow > 1.0 and oh > 1.8:
                out.append((u - ow / 2, u + ow / 2, 0.25, oh, 'shop'))
    for f in range(floors):
        vb = f * st
        if shop and f == 0:
            continue
        for i in range(n):
            u = off + i * sp + rs.uniform(-0.12, 0.12)
            if f == 0 and i in doors:
                dw = min(sp - 0.6, rs.uniform(1.0, 1.5))
                dh = min(st - 0.5, h - 0.4, rs.uniform(2.0, 2.4))
                if dw > 0.7 and dh > 1.7:
                    out.append((u - dw / 2, u + dw / 2, 0.0, dh, 'door'))
                continue
            if rs.random() < (sty['p_ground'] if f == 0 else sty['p_upper']):
                sill = vb + (sty.get('g_sill', 1.75) if f == 0 else 0.95)
                hh = wh * (sty.get('g_k', 0.65) if f == 0 else 1.0)
                top = min(sill + hh, vb + st - 0.35, h - 0.35)
                if top - sill > 0.35:
                    out.append((u - ww / 2, u + ww / 2, sill, top, 'win'))
    return out


def _face(V, F, K_, C, LT, T, UV, pts, uvs, want, kind, col, lit, top):
    """one face from points (x, y, z), turned to face along want"""
    p = np.asarray(pts, dtype=np.float64)
    nrm = np.cross(p[1] - p[0], p[2] - p[0])
    if float(np.dot(nrm, want)) < 0:
        pts = pts[::-1]
        uvs = uvs[::-1]
    o = len(V)
    V.extend(pts)
    F.append(list(range(o, o + len(pts))))
    UV.append(list(uvs))
    K_.append(kind)
    C.append(col)
    LT.append(lit)
    T.append(top)


def wall(B, p0, p1, zb, z0, zt, bid, sty, glow):
    """one wall from p0 to p1 (seen from outside, p0 on the left), its foot at zb (sunk under the ground at z0), its top
    at zt; on the walls that face the eye, openings by sty (real ones near the eye, lit panes only beyond)"""
    x0, y0 = p0
    x1, y1 = p1
    length = math.hypot(x1 - x0, y1 - y0)
    if length < 1e-3:
        return
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = dy, -dx
    h = zt - z0
    kind, col = B.cur['kind'], B.cur['col']
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dist = math.hypot(mx, my)
    facing = (nx * -mx + ny * -my) > 0.0
    rs = B.rs
    ops = plan_openings(rs, length, h, sty) if (sty is not None and facing and dist < sty['far']) else []
    V, F, K_, C, LT, T, UV = [], [], [], [], [], [], []
    out = (nx, ny, 0.0)
    sink = z0 - zb

    def P(u, v, depth=0.0):
        return (x0 + dx * u - nx * depth, y0 + dy * u - ny * depth, z0 + v)

    def light_of(o):
        """lamplight for an opening: (lit, colour)"""
        if o[4] == 'shop':
            if rs.random() < sty.get('shop_lit', 0.8):
                c = sty['lamps'][rs.randrange(len(sty['lamps']))]
                return sty['E'] * rs.uniform(0.7, 1.4) * 1.25, c
            return 0.0, sty['dark']
        p = sty['lit'] * (0.25 + 1.6 * glow) * (sty['door_lit'] / max(sty['lit'], 1e-6) if o[4] == 'door' else 1.0)
        if rs.random() < p:
            ls = sty['lamps']
            c = ls[rs.choice((0, 0, 0, 1, 1, 2))] if len(ls) == 3 else ls[rs.randrange(len(ls))]
            return sty['E'] * rs.uniform(0.45, 1.3) * (1.3 if o[4] == 'door' else 1.0), c
        if o[4] == 'win' and rs.random() < sty['shut']:
            s = sty['shutter']
            k = rs.uniform(0.75, 1.25)
            return -1.0, (s[0] * k, s[1] * k, s[2] * k)
        return 0.0, sty['dark']
    near = dist < sty['near'] if sty is not None else False
    if ops and near:
        # real openings: the wall in strips round them, each opening a reveal (sill, lintel, jambs) and the room behind
        us = sorted(set([0.0, length] + [o[0] for o in ops] + [o[1] for o in ops]))
        vs = sorted(set([-sink, h] + [o[2] for o in ops] + [o[3] for o in ops]))
        for j in range(len(vs) - 1):
            va, vb_ = vs[j], vs[j + 1]
            vc = (va + vb_) / 2
            run = None
            for i in range(len(us) - 1):
                ua, ub = us[i], us[i + 1]
                uc = (ua + ub) / 2
                hole = any(o[0] < uc < o[1] and o[2] < vc < o[3] for o in ops)
                if not hole:
                    run = (ua if run is None else run[0], ub)
                if hole or i == len(us) - 2:
                    if run is not None:
                        a, b = run
                        _face(V, F, K_, C, LT, T, UV, [P(a, va), P(b, va), P(b, vb_), P(a, vb_)], [(a, va), (b, va), (b, vb_), (a, vb_)], out,
                              kind, col, 0.0, h)
                        run = None
        r = sty['depth']
        for o in ops:
            u0, u1, v0, v1, what = o
            lit, lc = light_of(o)
            _face(V, F, K_, C, LT, T, UV, [P(u0, v0), P(u1, v0), P(u1, v0, r), P(u0, v0, r)], [(u0, v0), (u1, v0), (u1, v0 + r), (u0, v0 + r)],
                  (0, 0, 1), kind, col, 0.0, h)
            _face(V, F, K_, C, LT, T, UV, [P(u0, v1), P(u1, v1), P(u1, v1, r), P(u0, v1, r)], [(u0, v1), (u1, v1), (u1, v1 + r), (u0, v1 + r)],
                  (0, 0, -1), kind, col, 0.0, h)
            _face(V, F, K_, C, LT, T, UV, [P(u0, v0), P(u0, v1), P(u0, v1, r), P(u0, v0, r)], [(u0, v0), (u0, v1), (u0 + r, v1), (u0 + r, v0)],
                  (dx, dy, 0), kind, col, 0.0, h)
            _face(V, F, K_, C, LT, T, UV, [P(u1, v0), P(u1, v1), P(u1, v1, r), P(u1, v0, r)], [(u1, v0), (u1, v1), (u1 + r, v1), (u1 + r, v0)],
                  (-dx, -dy, 0), kind, col, 0.0, h)
            _face(V, F, K_, C, LT, T, UV, [P(u0, v0, r), P(u1, v0, r), P(u1, v1, r), P(u0, v1, r)], [(0, 0), (1, 0), (1, 1), (0, 1)], out,
                  OPENING, lc, lit, 0.0)
            B.counts['openings'] += 1
            B.counts['lit'] += lit > 0
            if what == 'door' and B.lamps is not None and rs.random() < sty.get('door_torch', 0.0):
                side = rs.choice((-1, 1))
                ut = (u0 - 0.45) if side < 0 else (u1 + 0.45)
                if 0.3 < ut < length - 0.3:
                    tx, ty, tz = P(ut, v1 + 0.35, -0.35)
                    K.fire(B.lamps, tx, ty, tz, 'torch')
                    B.counts['torches'] = B.counts.get('torches', 0) + 1
    else:
        _face(V, F, K_, C, LT, T, UV, [P(0, -sink), P(length, -sink), P(length, h), P(0, h)], [(0, -sink), (length, -sink), (length, h), (0, h)],
              out, kind, col, 0.0, h)
        # beyond the near distance: only the lit windows, as panes on the wall (their openings would be under a point)
        for o in ops:
            lit, lc = light_of(o)
            if lit > 0:
                u0, u1, v0, v1, what = o
                e = -0.04
                _face(V, F, K_, C, LT, T, UV, [P(u0, v0, e), P(u1, v0, e), P(u1, v1, e), P(u0, v1, e)], [(0, 0), (1, 0), (1, 1), (0, 1)], out,
                      OPENING, lc, lit, 0.0)
                B.counts['panes'] += 1
                B.counts['lit'] += 1
    B.add(V, F, UV, bid, kind=K_, col=C, lit=LT, top=T)


def tower_windows(B, p0, p1, p2, p3, rows, cols, size=(1.1, 1.9), lit=0.3, bid=0.0, E=1.3, margin=0.12):
    """rows x cols small windows on a face given by its corners (p0 low left, p1 low right, p2 high right, p3 high left,
    seen from outside); dark, or lit by a lamp within (lit: the share); only on a face that looks towards the eye"""
    P0, P1, P2, P3 = (np.array(p, dtype=np.float64) for p in (p0, p1, p2, p3))
    nrm = np.cross(P1 - P0, P3 - P0)
    nrm /= np.linalg.norm(nrm)
    mid = (P0 + P1 + P2 + P3) / 4
    if float(np.dot(nrm, -mid)) <= 0:
        return
    rs = B.rs
    V, F, K_, C, LT, T, UV = [], [], [], [], [], [], []
    for i in range(rows):
        for j in range(cols):
            a = margin + (1 - 2 * margin) * (j + 0.5) / cols
            b = margin + (1 - 2 * margin) * (i + 0.5) / rows
            lo = P0 + (P1 - P0) * a
            hi = P3 + (P2 - P3) * a
            c = lo + (hi - lo) * b + nrm * 0.05
            ex = (P1 - P0) / np.linalg.norm(P1 - P0) * size[0] / 2
            ey = (hi - lo) / np.linalg.norm(hi - lo) * size[1] / 2
            if rs.random() < lit:
                lv, lc = E * rs.uniform(0.5, 1.2), LAMPS[rs.choice((0, 0, 1, 2))]
            else:
                lv, lc = 0.0, STYLE['dark']
            _face(V, F, K_, C, LT, T, UV, [tuple(c - ex - ey), tuple(c + ex - ey), tuple(c + ex + ey), tuple(c - ex + ey)],
                  [(0, 0), (1, 0), (1, 1), (0, 1)], tuple(nrm), OPENING, lc, lv, 0.0)
    if F:
        B.add(V, F, UV, bid, kind=K_, col=C, lit=LT, top=T)


_house0 = L.house
_flat0 = K.flat_house


def house(B, cx, cy, z0, w, d, h, yaw, bid, roof='gable', roof_h=None, sink=4.0, floor=False, blank=False):
    """land_lib.house, for a land_real Builder: walls in strips round real openings (on the faces the eye sees), the
    roof its own kind of surface, every face with its place in metres for the scans"""
    if not isinstance(B, Builder):
        return _house0(B, cx, cy, z0, w, d, h, yaw, bid, roof, roof_h, sink, floor, blank)
    c, s = math.cos(yaw), math.sin(yaw)
    hw, hd = w / 2.0, d / 2.0
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    P = [(cx + x * c - y * s, cy + x * s + y * c) for (x, y) in corners]
    zb, zt = z0 - sink, z0 + h
    sty = None if blank else B.cur['open']
    glow = B.rs.random() ** 1.4
    for k in range(4):
        wall(B, P[k], P[(k + 1) % 4], zb, z0, zt, bid, sty, glow)
    wk, wc = B.cur['kind'], B.cur['col']
    rk = B.cur['roof'] if (B.cur['roof'] is not None and not blank) else wk
    rc = B.cur['rcol'] if (B.cur['rcol'] is not None and not blank) else wc
    T = [(p[0], p[1], zt) for p in P]
    loc = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    if floor:
        B.add([(p[0], p[1], zb) for p in P][::-1], [[0, 1, 2, 3]], None, bid, kind=wk, col=wc, lit=0.0, top=0.0)
    rh = roof_h if roof_h is not None else min(w, d) * 0.42
    if roof == 'flat':
        B.add(T, [[0, 1, 2, 3]], [[(x + hw, y + hd) for (x, y) in loc]], bid, kind=rk, col=rc, lit=0.0, top=0.0)
    elif roof == 'gable':
        pk, pc = B.cur['pitch'], B.cur['pcol']
        r0 = (cx + (-hw) * c, cy + (-hw) * s, zt + rh)
        r1 = (cx + hw * c, cy + hw * s, zt + rh)
        sl = math.hypot(hd, rh)
        B.add([T[0], T[1], r1, r0], [[0, 1, 2, 3]], [[(0, 0), (w, 0), (w, sl), (0, sl)]], bid, kind=pk, col=pc, lit=0.0, top=0.0)
        B.add([T[2], T[3], r0, r1], [[0, 1, 2, 3]], [[(0, 0), (w, 0), (w, sl), (0, sl)]], bid, kind=pk, col=pc, lit=0.0, top=0.0)
        # the gable ends are wall
        B.add([T[1], T[2], r1], [[0, 1, 2]], [[(0, h), (d, h), (hd, h + rh)]], bid, kind=wk, col=wc, lit=0.0, top=h + rh)
        B.add([T[3], T[0], r0], [[0, 1, 2]], [[(0, h), (d, h), (hd, h + rh)]], bid, kind=wk, col=wc, lit=0.0, top=h + rh)
    elif roof in ('hip', 'spire'):
        pk, pc = B.cur['pitch'], B.cur['pcol']
        tz = zt + (rh if roof == 'hip' else rh * 3.2)
        top = (cx, cy, tz)
        for k in range(4):
            a, b = T[k], T[(k + 1) % 4]
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            sl = math.hypot(math.hypot((a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy), tz - zt)
            B.add([a, b, top], [[0, 1, 2]], [[(0, 0), (ln, 0), (ln / 2, sl)]], bid, kind=pk, col=pc, lit=0.0, top=0.0)


def flat_house(B, rnd, cx, cy, z0, w, d, h, yaw, bid, parapet=0.8, kiosk=0.25):
    """land_kit.flat_house, for a land_real Builder: parapets of uneven height (a side left open now and then), on some
    roofs a roof room with its door, an awning on posts, jars"""
    if not isinstance(B, Builder):
        return _flat0(B, rnd, cx, cy, z0, w, d, h, yaw, bid, parapet, kiosk)
    house(B, cx, cy, z0, w, d, h, yaw, bid, roof='flat')
    c, s = math.cos(yaw), math.sin(yaw)
    rs = B.rs
    zt = z0 + h
    if parapet > 0:
        for (ox, oy, pw, pd) in ((0.0, -d / 2 + 0.2, w, 0.4), (0.0, d / 2 - 0.2, w, 0.4), (-w / 2 + 0.2, 0.0, 0.4, d - 0.8), (w / 2 - 0.2, 0.0, 0.4, d - 0.8)):
            if rs.random() < 0.12:
                continue
            X, Y = L.rot(ox, oy, c, s)
            house(B, cx + X, cy + Y, zt, pw, pd, parapet * rs.uniform(0.55, 1.3), yaw, bid, roof='flat', sink=0.0, blank=True)
    if rs.random() < kiosk:
        kw, kd = w * rs.uniform(0.28, 0.42), d * rs.uniform(0.28, 0.42)
        X, Y = L.rot(rs.uniform(-w / 2 + kw / 2 + 0.4, w / 2 - kw / 2 - 0.4), rs.uniform(-d / 2 + kd / 2 + 0.4, d / 2 - kd / 2 - 0.4), c, s)
        house(B, cx + X, cy + Y, zt, kw, kd, rs.uniform(2.3, 2.8), yaw, bid, roof='flat', sink=0.0)
    if rs.random() < B.cur.get('awning', 0.14):
        aw, ad = rs.uniform(2.5, 4.0), rs.uniform(2.0, 3.0)
        ax, ay = rs.uniform(-w / 2 + aw / 2 + 0.5, w / 2 - aw / 2 - 0.5), rs.uniform(-d / 2 + ad / 2 + 0.5, d / 2 - ad / 2 - 0.5)
        k0, c0 = B.cur['kind'], B.cur['col']
        B.cur['kind'], B.cur['col'] = WOOD, (0.16, 0.11, 0.07)
        for (px, py) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            X, Y = L.rot(ax + px * (aw / 2 - 0.1), ay + py * (ad / 2 - 0.1), c, s)
            house(B, cx + X, cy + Y, zt, 0.14, 0.14, 2.2, yaw, bid, roof='flat', sink=0.0, blank=True)
        cloth = rs.random() < 0.6
        B.cur['kind'] = CLOTH if cloth else REED
        B.cur['col'] = rs.choice(((0.42, 0.36, 0.28), (0.36, 0.20, 0.14), (0.30, 0.30, 0.34), (0.45, 0.40, 0.30))) if cloth else (0.36, 0.30, 0.20)
        X, Y = L.rot(ax, ay, c, s)
        house(B, cx + X, cy + Y, zt + 2.2, aw, ad, 0.08, yaw + rs.uniform(-0.03, 0.03), bid, roof='flat', sink=0.0, blank=True)
        B.cur['kind'], B.cur['col'] = k0, c0
    if rs.random() < B.cur.get('jars', 0.15):
        k0, c0 = B.cur['kind'], B.cur['col']
        B.cur['kind'] = PLASTER
        for _ in range(rs.randint(1, 3)):
            B.cur['col'] = rs.choice(((0.42, 0.22, 0.13), (0.50, 0.30, 0.18), (0.36, 0.24, 0.16)))
            X, Y = L.rot(rs.uniform(-w / 2 + 0.8, w / 2 - 0.8), rs.uniform(-d / 2 + 0.8, d / 2 - 0.8), c, s)
            jh = rs.uniform(0.6, 0.95)
            K.lathe(B, cx + X, cy + Y, [(0.10, zt), (0.24, zt + jh * 0.3), (0.26, zt + jh * 0.55), (0.12, zt + jh * 0.9), (0.10, zt + jh)],
                    seg=7, bid=bid)
        B.cur['kind'], B.cur['col'] = k0, c0


def install():
    """land_lib.house and land_kit.flat_house build detailed houses for a land_real Builder (and the old ones otherwise)"""
    L.house = house
    K.flat_house = flat_house


# ---------------------------------------------------------------------------------------------------------------------
# the ground
def ground(name, soil_col, soil=('dry_ground_01',), rock=('rock_face', 'cliff_side'), rock_col=(0.30, 0.26, 0.21), sand=None,
           sand_col=(0.42, 0.37, 0.29), sand_to=2.5, grass=None, grass_col=(0.10, 0.11, 0.06), grass_share=0.35, slope=(0.62, 0.86),
           rock_scale=10.0, strata=None, snow_from=None, snow_col=(0.62, 0.65, 0.72), macro=0.28, blend=None, relief=None,
           rock_var=None, streaks=None, tint=None, snow_slope=(0.40, 0.72), slabs=None):
    """bare ground of soil_col with the soil scan's detail at two sizes (so it does not repeat), broad patches of lighter
    and darker earth (macro), sand below sand_to metres, grass in patches (grass_share of the land), rock on the steep
    faces (rock_scale: the rock scan made that many times larger, which reads as a cliff), in layers if strata=(metres,
    depth); snow above snow_from where it can lie; blend=(attribute, colour[, scans]) to change the soil where the land
    says; relief=(metres, strength): bumps too small for the land's mesh; rock_var=(metres, patches, streaks): the rock's
    own variety, larger than any scan (so a great face never shows a scan's repeat): patches lighter and darker, that
    many metres across, and dark streaks down the faces where water runs; streaks=(width, length, from, to): their size
    in metres and how much of the face they take (the noise's range, from 0.56 to 0.74 by default: higher is fewer);
    tint=[(colour, metres, from, to), ...]: stains of another colour in patches that many metres across (rust, lichen),
    each over the share of the face the noise's range gives; snow_slope: the steepness (the normal's height) from which
    the snow begins to lie, and from which it lies whole; slabs=(length, width, tone, lines apart, their colour): where blend
    says, great paving stones with their joints, each its own tone, and lines of paler stone between them"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    geo = N.n('ShaderNodeNewGeometry')
    Pp = geo.outputs['Position']
    sp = N.n('ShaderNodeSeparateXYZ', Pp)
    X, Y, Z = sp.outputs['X'], sp.outputs['Y'], sp.outputs['Z']
    nz_ = N.n('ShaderNodeSeparateXYZ', geo.outputs['Normal']).outputs['Z']
    d1, r1, h1 = scans(N, soil, X, Y, 0.0)
    d2, r2, h2 = scans(N, soil, N.math('ADD', X, 31.7), N.math('ADD', Y, 17.3), 0.0, scale=7.3)
    det = cmul(N, d1, cmix(N, 0.6, (1.0, 1.0, 1.0), d2))
    col = cmul(N, det, tuple(soil_col[:3]))
    mn = N.n('ShaderNodeTexNoise', Pp, None, 0.006, 4.0, 0.55).outputs['Factor']
    col = cscale(N, col, N.math('ADD', 1.0, N.math('MULTIPLY', N.math('SUBTRACT', mn, 0.5), 2.0 * macro)))
    hgt = h1
    if grass is not None:
        gd, gr, gh = scans(N, grass, X, Y, 0.0)
        gn = N.n('ShaderNodeTexNoise', Pp, None, 0.02, 5.0, 0.6).outputs['Factor']
        gf = smoothstep(N, gn, 0.62 - grass_share * 0.3, 0.70 - grass_share * 0.3)
        col = cmix(N, gf, col, cmul(N, gd, tuple(grass_col[:3])))
    if blend is not None:
        # blend = (attribute, colour) or (attribute, colour, scans): where the attribute says, another soil
        at = attr(N, blend[0])
        bdet = det if len(blend) < 3 else scans(N, blend[2], X, Y, 0.0)[0]
        bc = cmul(N, bdet, tuple(blend[1][:3]))
        if slabs is not None:
            bt = N.n('ShaderNodeTexBrick')
            N.link(Pp, bt.inputs['Vector'])
            bt.offset = 0.5
            for k_, v_ in (('Scale', 1.0), ('Mortar Size', 0.022), ('Mortar Smooth', 0.3), ('Bias', 0.0), ('Brick Width', slabs[0]), ('Row Height', slabs[1])):
                bt.inputs[k_].default_value = v_
            t_ = slabs[2]
            bt.inputs['Color1'].default_value, bt.inputs['Color2'].default_value, bt.inputs['Mortar'].default_value = (1.0 - t_,) * 3 + (1.0,), (1.0 + t_,) * 3 + (1.0,), (0.34, 0.32, 0.29, 1.0)
            bc = cmul(N, bc, bt.outputs['Color'])
            wear = N.n('ShaderNodeTexNoise', Pp, None, 0.09, 5.0, 0.62).outputs['Factor']    # where many feet have gone, and where the rain stands
            bc = cscale(N, bc, N.math('ADD', 0.74, N.math('MULTIPLY', wear, 0.52)))
            if len(slabs) > 3:
                ap = slabs[3]
                dist = lambda C_, off: N.math('MULTIPLY', N.math('ABSOLUTE', N.math('SUBTRACT', N.math('FRACT', N.math('DIVIDE', N.math('ADD', C_, off), ap)), 0.5)), ap)
                ln_ = N.math('MAXIMUM', N.math('LESS_THAN', dist(X, ap * 1000.5), 0.42), N.math('LESS_THAN', dist(Y, ap * 0.5), 0.42))
                bc = cmix(N, ln_, bc, cmul(N, bdet, tuple(slabs[4][:3])))
        col = cmix(N, at, col, bc)
    if sand is not None:
        sd, sr, sh = scans(N, sand, X, Y, 0.0)
        wob = N.n('ShaderNodeTexNoise', Pp, None, 0.03, 3.0, 0.5).outputs['Factor']
        sf = smoothstep(N, N.math('ADD', Z, N.math('MULTIPLY', wob, 2.0)), sand_to + 1.2, sand_to)
        col = cmix(N, sf, col, cmul(N, sd, tuple(sand_col[:3])))
    if rock is not None:
        rd, rr, rh = scans(N, rock, None, None, N.math('FRACT', N.math('MULTIPLY', X, 0.0007)), box_vec=Pp, scale=rock_scale)
        rd2, _, rh2 = scans(N, rock[:1], None, None, 0.0, box_vec=Pp, scale=rock_scale * 0.12)
        rdet = cmul(N, rd, cmix(N, 0.5, (1.0, 1.0, 1.0), rd2))
        rc = cmul(N, rdet, tuple(rock_col[:3]))
        for k, (tc, tm, t0, t1) in enumerate(tint or ()):
            tp = N.vmath('ADD', Pp, (37.1 * (k + 1), 11.3 * (k + 1), 5.7 * (k + 1)))
            tn_ = N.n('ShaderNodeTexNoise', tp, None, 1.0 / tm, 4.0, 0.6).outputs['Factor']
            rc = cmix(N, smoothstep(N, tn_, t0, t1), rc, cmul(N, rdet, tuple(tc[:3])))
        if rock_var is not None:
            pv = N.n('ShaderNodeTexNoise', Pp, None, 1.0 / rock_var[0], 5.0, 0.62).outputs['Factor']
            pf = N.math('ADD', 1.0, N.math('MULTIPLY', N.math('SUBTRACT', pv, 0.5), 2.0 * rock_var[1]))
            swid, slen, s0, s1 = streaks if streaks is not None else (5.0, 80.0, 0.56, 0.74)
            sv = N.vmath('MULTIPLY', Pp, (1.0 / swid, 1.0 / swid, 1.0 / slen))
            sk = N.n('ShaderNodeTexNoise', sv, None, 1.0, 3.0, 0.5).outputs['Factor']
            sf = N.math('SUBTRACT', 1.0, N.math('MULTIPLY', smoothstep(N, sk, s0, s1), rock_var[2]))
            rc = cscale(N, rc, N.math('MULTIPLY', pf, sf))
        if strata is not None:
            wob = N.n('ShaderNodeTexNoise', Pp, None, 0.01, 3.0, 0.5).outputs['Factor']
            zz = N.math('ADD', Z, N.math('MULTIPLY', wob, strata[0] * 1.5))
            wave = N.math('SINE', N.math('MULTIPLY', zz, 2 * math.pi / strata[0]))
            lay = N.math('ADD', 1.0 - strata[1], N.math('MULTIPLY', N.math('ADD', wave, 1.0), strata[1] * 0.5))
            rc = cscale(N, rc, lay)
        st = smoothstep(N, nz_, slope[1], slope[0])
        col = cmix(N, st, col, rc)
        hgt = fmix(N, st, hgt, N.math('ADD', N.math('MULTIPLY', rh, 0.7), N.math('MULTIPLY', rh2, 0.3)))
    if snow_from is not None:
        tn = N.n('ShaderNodeTexNoise', Pp, None, 0.002, 6.0, 0.6).outputs['Factor']
        hz = N.math('ADD', Z, N.math('MULTIPLY', N.math('SUBTRACT', tn, 0.5), 500.0))
        hi = smoothstep(N, hz, snow_from, snow_from + 200.0)
        fl = smoothstep(N, nz_, snow_slope[0], snow_slope[1])
        col = cmix(N, N.math('MULTIPLY', hi, fl), col, tuple(snow_col[:3]))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.6
    bn.inputs['Distance'].default_value = 0.08
    N.link(hgt, bn.inputs['Height'])
    nrm_out = bn.outputs['Normal']
    if relief is not None:
        # gullies and ribs too small for the mesh (relief: their size in metres, the bump's strength)
        rn = N.n('ShaderNodeTexNoise', Pp, None, 1.0 / relief[0], 6.0, 0.62).outputs['Factor']
        bn2 = N.n('ShaderNodeBump')
        bn2.inputs['Strength'].default_value = relief[1]
        bn2.inputs['Distance'].default_value = relief[0] * 0.25
        N.link(rn, bn2.inputs['Height'])
        N.link(nrm_out, bn2.inputs['Normal'])
        nrm_out = bn2.outputs['Normal']
    N.link(nrm_out, b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


# ---------------------------------------------------------------------------------------------------------------------
# plants
class Plants:
    """trees, shrubs and rocks from photo scans, each kind loaded once and placed many times (instances of one mesh: cheap)"""
    LIB = dict(tree1=('island_tree_01', 'island_tree_01_LOD1'), tree2=('island_tree_02', 'island_tree_02_LOD1'),
               tree3=('island_tree_03', 'island_tree_03_LOD1'), bush1=('searsia_lucida', 'searsia_lucida_a_LOD0'),
               bush2=('searsia_lucida', 'searsia_lucida_b_LOD0'), bush3=('searsia_lucida', 'searsia_lucida_c_LOD0'),
               shrub1=('shrub_02', 'shrub_02_a_LOD0'), shrub2=('shrub_02', 'shrub_02_c_LOD0'), boulder=('boulder_01', 'boulder_01_LOD2'))

    def __init__(self, sc):
        self.sc = sc
        self.mesh = {}
        self.h = {}
        self.n = 0

    def load(self, key):
        if key in self.mesh:
            return
        if key in self.GN:
            return self.load_gn(key)
        asset, objname = self.LIB[key]
        path = os.path.join(ASSETS, 'models', asset, '%s_1k.blend' % asset)
        before = set(bpy.data.images.keys())
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == objname]
        ob = dst.objects[0]
        lib_dir = os.path.dirname(path)
        for name in set(bpy.data.images.keys()) - before:
            im = bpy.data.images[name]
            fp = im.filepath
            if fp.startswith('//'):
                im.filepath = os.path.join(lib_dir, fp[2:])
            if not os.path.exists(bpy.path.abspath(im.filepath)):
                print('  missing texture', im.filepath, flush=True)
        me = ob.data
        zs = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get('co', zs)
        zs = zs.reshape(-1, 3)
        self.h[key] = float(zs[:, 2].max() - min(0.0, float(zs[:, 2].min())))
        self.mesh[key] = me
        bpy.data.objects.remove(ob)

    # plants that Poly Haven builds with a node setup (branches set on a trunk as it is evaluated): the setup is evaluated
    # once and made into one plain mesh, which is then placed like the others
    GN = dict(fir=('fir_tree_01', 'fir_tree_01_geometry_nodes', ('fir_tree_01_twig', 'fir_tree_01_trunk', 'fir_tree_01_dead')))

    def load_gn(self, key):
        asset, objname, parts = self.GN[key]
        path = os.path.join(ASSETS, 'models', asset, '%s_1k.blend' % asset)
        before = set(bpy.data.images.keys())
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == objname or n.startswith(parts)]
        lib_dir = os.path.dirname(path)
        for name in set(bpy.data.images.keys()) - before:
            im = bpy.data.images[name]
            if im.filepath.startswith('//'):
                im.filepath = os.path.join(lib_dir, im.filepath[2:])
        coll = bpy.data.collections.new('lib_' + key)
        self.sc.collection.children.link(coll)
        gn = None
        for ob in dst.objects:
            if ob is None:
                continue
            coll.objects.link(ob)
            if ob.name.startswith(objname):
                gn = ob
        # make the evaluated tree one mesh: join its branches (realize the instances) at the end of its node setup
        ng = [m for m in gn.modifiers if m.type == 'NODES'][0].node_group
        outn = [n for n in ng.nodes if n.type == 'GROUP_OUTPUT'][0]
        link = [lk for lk in ng.links if lk.to_node == outn][0]
        src_socket = link.from_socket
        ng.links.remove(link)
        rz = ng.nodes.new('GeometryNodeRealizeInstances')
        ng.links.new(src_socket, rz.inputs[0])
        ng.links.new(rz.outputs[0], outn.inputs[0])
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        ev = gn.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        # its foot at the origin
        foot = co[co[:, 2] < co[:, 2].min() + 0.5]
        cx_, cy_ = float(foot[:, 0].mean()), float(foot[:, 1].mean())
        co[:, 0] -= cx_
        co[:, 1] -= cy_
        co[:, 2] -= co[:, 2].min()
        me.vertices.foreach_set('co', co.reshape(-1))
        me.update()
        self.mesh[key] = me
        self.h[key] = float(co[:, 2].max())
        # the setup's own objects are not wanted in the picture
        for ob in list(coll.objects):
            coll.objects.unlink(ob)
        print('  %s: one mesh of %d faces, %.1f m tall' % (key, len(me.polygons), self.h[key]), flush=True)

    def variant(self, key, name, hue, spread=0.06, sat=1.15, val=1.05):
        """a copy of plant `key` whose leaves are turned in colour: hue is the turn (0.5 none; about 0.36 turns green leaves
        gold, about 0.30 amber), each plant a little different by its own random number (spread). Returns the copy's key,
        to place like any other"""
        vk = key + '@' + name
        if vk in self.mesh:
            return vk
        self.load(key)
        me = self.mesh[key].copy()
        for i, m in enumerate(me.materials):
            if m is None or m.node_tree is None or not any(w in m.name for w in ('leaves', 'leaf', 'twig')):
                continue
            m2 = m.copy()
            m2.name = m.name + '_' + name
            nt = m2.node_tree
            target = None
            for n in nt.nodes:
                for inp in n.inputs:
                    if inp.name in ('Diffuse', 'Base Color') and inp.is_linked:
                        target = inp
                        break
                if target is not None:
                    break
            if target is None:
                continue
            lk = target.links[0]
            src = lk.from_socket
            nt.links.remove(lk)
            hs = nt.nodes.new('ShaderNodeHueSaturation')
            oi = nt.nodes.new('ShaderNodeObjectInfo')
            ma = nt.nodes.new('ShaderNodeMath')
            ma.operation = 'MULTIPLY_ADD'
            nt.links.new(oi.outputs['Random'], ma.inputs[0])
            ma.inputs[1].default_value = spread
            ma.inputs[2].default_value = hue - 0.5 * spread
            nt.links.new(ma.outputs[0], hs.inputs['Hue'])
            hs.inputs['Saturation'].default_value = sat
            hs.inputs['Value'].default_value = val
            nt.links.new(src, hs.inputs['Color'])
            nt.links.new(hs.outputs['Color'], target)
            me.materials[i] = m2
        self.mesh[vk] = me
        self.h[vk] = self.h[key]
        return vk

    def place(self, key, x, y, z, height, yaw=0.0, lean=0.0, squash=1.0):
        if key in self.GN and key not in self.mesh:
            self.load_gn(key)
        self.load(key)
        ob = bpy.data.objects.new(key, self.mesh[key])
        ob.location = (x, y, z)
        ob.rotation_euler = (lean * math.cos(yaw * 3.1), lean * math.sin(yaw * 3.1), yaw)
        k = height / self.h[key]
        ob.scale = (k * squash, k * squash, k)
        self.sc.collection.objects.link(ob)
        self.n += 1
        return ob


def palm_mesh(name, rs, h, fronds=18, dead=5, mats=None):
    """a date palm h tall (its crown included): a ringed trunk leaning a little, a crown of fronds each a midrib with
    leaflets set in a V, the old fronds hanging dead below"""
    v, f, mi, uv = [], [], [], []
    lean = rs.uniform(0.02, 0.09) * h
    la = rs.uniform(0, 2 * math.pi)
    th = h * rs.uniform(0.80, 0.86)
    nr = max(4, int(th / 0.45) + 1)
    seg = 7
    for i in range(nr):
        t = i / (nr - 1)
        z = th * t
        cx, cy = lean * t ** 1.6 * math.cos(la), lean * t ** 1.6 * math.sin(la)
        r = (0.30 - 0.07 * t) * (1.08 if i % 2 else 0.95)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            v.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for i in range(nr - 1):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            f.append([a, b, b + seg, a + seg])
            mi.append(0)
            z0, z1 = th * i / (nr - 1), th * (i + 1) / (nr - 1)
            u0, u1 = j * 0.27, (j + 1) * 0.27
            uv.append([(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
    top = np.array((lean * math.cos(la), lean * math.sin(la), th))
    up = np.array((0.0, 0.0, 1.0))
    for k in range(fronds + dead):
        live = k < fronds
        az = 2 * math.pi * k / fronds + rs.uniform(-0.25, 0.25) if live else rs.uniform(0, 2 * math.pi)
        e0 = rs.uniform(-0.05, 0.95) if live else rs.uniform(-1.35, -1.0)
        Lf = rs.uniform(3.0, 4.4) * (h / 12.0) ** 0.25 * (1.0 if live else 0.8)
        droop = rs.uniform(0.25, 0.55) if live else 0.05
        d0 = np.array((math.cos(e0) * math.cos(az), math.cos(e0) * math.sin(az), math.sin(e0)))

        def pos(t):
            return top + d0 * Lf * t + np.array((0.0, 0.0, -droop * Lf * t * t))
        nl = 30
        for i in range(nl):
            t = 0.12 + 0.88 * i / (nl - 1)
            p = pos(t)
            tg = pos(min(1.0, t + 0.01)) - pos(max(0.0, t - 0.01))
            tg /= max(np.linalg.norm(tg), 1e-6)
            sd = np.cross(tg, up)
            if np.linalg.norm(sd) < 1e-4:
                sd = np.array((1.0, 0.0, 0.0))
            sd /= np.linalg.norm(sd)
            ln = 0.60 * (Lf / 4.0) * max(0.15, math.sin(math.pi * min(1.0, (t - 0.05) / 0.98))) ** 0.6
            for side in (-1, 1):
                dirv = side * sd * 0.80 + up * 0.45 + tg * 0.35 if live else side * sd * 0.5 + tg * 0.6 - up * 0.3
                dirv = dirv / np.linalg.norm(dirv)
                o = len(v)
                v += [tuple(p - tg * 0.035), tuple(p + tg * 0.035), tuple(p + dirv * ln + tg * 0.02)]
                f.append([o, o + 1, o + 2])
                mi.append(1 if live else 2)
                uv.append([(0, 0), (1, 0), (0.5, 1)])
    V = np.array(v, dtype=np.float32)
    ob = L.mesh_object(name, V, f, None, corner_attrs={'fac': ('FLOAT2', np.array([q for x in uv for q in x], dtype=np.float32))})
    me = ob.data
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', np.array(mi, dtype=np.int32))
    data = ob.data
    bpy.data.objects.remove(ob)
    return data


def palm_mats():
    trunk = L.new_mat('palm_trunk')
    N = L.Nodes(trunk)
    fac = N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector']
    sep = N.n('ShaderNodeSeparateXYZ', fac)
    dn, r, hh = scans(N, ('palm_tree_bark',), sep.outputs['X'], sep.outputs['Y'], 0.0)
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(cmul(N, dn, (0.16, 0.13, 0.10)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.7
    N.link(hh, bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    out = [trunk]
    for nm, c0, c1 in (('palm_frond', (0.040, 0.055, 0.022), (0.065, 0.070, 0.030)), ('palm_dead', (0.16, 0.12, 0.07), (0.20, 0.16, 0.10))):
        m = L.new_mat(nm)
        N = L.Nodes(m)
        geo = N.n('ShaderNodeNewGeometry')
        oi = N.n('ShaderNodeObjectInfo')
        k = N.math('FRACT', N.math('ADD', N.math('MULTIPLY', geo.outputs['Random Per Island'], 0.6), oi.outputs['Random']))
        c = cmix(N, k, c0, c1)
        b = N.n('ShaderNodeBsdfPrincipled')
        N.link(c, b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.55
        t = N.n('ShaderNodeBsdfTranslucent')
        N.link(cscale(N, c, 0.8), t.inputs['Color'])
        mx = N.n('ShaderNodeMixShader', 0.35, b.outputs[0], t.outputs[0])
        N.link(mx.outputs[0], N.out.inputs['Surface'])
        out.append(m)
    return out


class Palms:
    """date palms: a few kinds built once, each palm an instance of one, turned and sized"""
    def __init__(self, sc, seed=5, kinds=8):
        self.sc = sc
        rs = random.Random(seed)
        mats = palm_mats()
        self.kinds = []
        for k in range(kinds):
            h = 12.0
            self.kinds.append((palm_mesh('palm%d' % k, rs, h, fronds=rs.randint(15, 21), dead=rs.randint(3, 7), mats=mats), h))
        self.n = 0
        self.rs = rs

    def palm(self, rnd, x, y, z, h, fronds=None):
        me, h0 = self.kinds[rnd.randrange(len(self.kinds))]
        ob = bpy.data.objects.new('palm', me)
        ob.location = (x, y, z)
        ob.rotation_euler = (0.0, 0.0, rnd.uniform(0, 2 * math.pi))
        k = h / h0
        ob.scale = (k, k, k)
        self.sc.collection.objects.link(ob)
        self.n += 1

    def obj(self, *a, **kw):
        return None


# ---------------------------------------------------------------------------------------------------------------------
# rendering
# by day (LAND_DAY=1): the sun shines from the moon's bearing (behind the eye and to one side, so that each house shows a
# face in the sun and a face in shade), SUN_EL degrees up, as in the late afternoon: low enough to cast long shadows, and
# warm (golden white). The sky's light is a pale blue, weak enough that the shade stays several times darker than the sun,
# so that the warm lit faces stand out against cooler shade. The pixel filter is narrower than at night, for crisp detail
DAY = os.environ.get('LAND_DAY', '') not in ('', '0')
SUN_EL, SUN_E, SUN_COL = 27.0, 3.4, (1.0, 0.89, 0.75)
SUN_AZ = None           # a city may set its own bearing for the sun by day (None: the moon's bearing)
SKY_DAY, SKY_E = (0.14, 0.19, 0.29, 1.0), 0.55
DAY_FILTER = 1.15
CLEAR = 12              # how many clear surfaces (leaves' cut-out edges, sheets of mist or water) a ray may pass; a scene with much mist needs more


def render_day(sc, out, sun_light, world_bg, lamps, spp):
    """the city by day: the sun and the sky's light, no lamp and no lit window; two renders (the land in the sun, and how
    far), the lamps' channels left dark. Writes out/day.json (where the sun stood, its colour)"""
    import json
    from mathutils import Vector
    L.render_settings(sc)
    c = sc.cycles
    c.max_bounces = 6
    c.diffuse_bounces = 3
    c.glossy_bounces = 2
    c.transparent_max_bounces = CLEAR
    c.sample_clamp_indirect = 6.0
    c.filter_width = DAY_FILTER
    vl = sc.view_layers[0]
    L.set_switches(0.0, 0.0)
    set_spill(False)
    lamps.set(False)
    az = float(SUN_AZ) if SUN_AZ is not None else float(sun_light.get('az', 130.0))
    el = SUN_EL
    ob = [o for o in bpy.data.objects if o.data == sun_light][0]
    a, e = math.radians(az), math.radians(el)
    ob.rotation_euler = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
    sun_light.energy = SUN_E
    sun_light.color = SUN_COL
    sun_light.angle = math.radians(0.53)
    world_bg.inputs['Color'].default_value = SKY_DAY
    world_bg.inputs['Strength'].default_value = SKY_E
    L.render_to(sc, os.path.join(out, 'sun.exr'), int(spp['moon'] * 1.5), True)      # more samples: finer detail by day
    vl.material_override = L.depth_material()
    L.render_to(sc, os.path.join(out, 'depth.exr'), spp['depth'], False)
    vl.material_override = None
    mo = L.read_exr(os.path.join(out, 'sun.exr'))
    de = L.read_exr(os.path.join(out, 'depth.exr'))
    lum = lambda a: 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    A = np.clip(mo[..., 3], 0.0, 1.0)
    D = np.where(de[..., 3] > 0.02, de[..., 0] / np.maximum(de[..., 3], 1e-4), 60.0)
    z = np.zeros(A.shape, np.float32)
    ch = dict(S=np.maximum(lum(mo), 0.0), A=A, D=D, Mr=np.maximum(mo[..., 0], 0), Mg=np.maximum(mo[..., 1], 0), Mb=np.maximum(mo[..., 2], 0),
              Gr=z, Gg=z, Gb=z, Er=z, Eg=z, Eb=z)
    np.savez_compressed(os.path.join(out, 'channels.npz'), **{k: v.astype(np.float16) if k not in ('D',) else v for k, v in ch.items()})
    json.dump(dict(sun=[az, el], sun_colour=SUN_COL, sky=SKY_DAY[:3], sky_strength=SKY_E, sun_energy=SUN_E), open(os.path.join(out, 'day.json'), 'w'))
    return ch


WATER = []              # a land's falling water: the values that make it shine white, alone, in a pass of its own (see below)


def render_all(sc, out, moon_light, world_bg, world_strength, lamps, spp=None):
    """the four renders, as land_lib.render_all, but the moon's light kept in colour (Mr, Mg, Mb; S its brightness) and
    the openings' lamplight falling on what is round them in the render of the lamps' light"""
    spp = dict(dict(moon=96, glow=128, emit=32, depth=6), **(spp or {}))
    os.makedirs(out, exist_ok=True)
    if DAY:
        return render_day(sc, out, moon_light, world_bg, lamps, spp)
    L.render_settings(sc)
    c = sc.cycles
    c.max_bounces = 6
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transparent_max_bounces = CLEAR
    c.sample_clamp_indirect = 4.0
    vl = sc.view_layers[0]
    keep = [q for q in os.environ.get('LAND_KEEP', '').split(',') if q and os.path.exists(os.path.join(out, q + '.exr'))]      # passes already rendered that stay as they are
    if keep:
        print('  kept:', ', '.join(keep), flush=True)
    render = lambda q, n, clean: None if q in keep else L.render_to(sc, os.path.join(out, q + '.exr'), n, clean)
    # 1: the moon and the sky alone
    L.set_switches(0.0, 0.0)
    set_spill(False)
    lamps.set(False)
    moon_light.energy = moon_light['on']
    world_bg.inputs['Strength'].default_value = world_strength
    render('moon', spp['moon'], True)
    mb = c.max_bounces
    town = bool(lamps.items) or bool(SPILL)              # (a land without a lamp or a window has nothing to show in the next two)
    if town:
        # 2: what the lamps light, and the openings' lamplight on their sills, their reveals and the street
        moon_light.energy = 0.0
        world_bg.inputs['Strength'].default_value = 0.0
        lamps.set(True)
        set_spill(True)
        render('glow', spp['glow'], True)
        # 3: the lamps and the lit openings themselves, as the eye sees them
        lamps.set(False)
        set_spill(False)
        L.set_switches(1.0, 1.0)
        c.max_bounces = 0
        render('emit', spp['emit'], False)
        c.max_bounces = mb
    # 4: how far
    L.set_switches(0.0, 0.0)
    vl.material_override = L.depth_material()
    L.render_to(sc, os.path.join(out, 'depth.exr'), spp['depth'], False)
    vl.material_override = None
    # 5: where the falling water is, and how much of each point it covers (W), for the screen to set it moving
    wa = None
    if WATER:
        lamps.set(False)
        moon_light.energy = 0.0
        world_bg.inputs['Strength'].default_value = 0.0
        for q in WATER:
            q.outputs[0].default_value = 1.0
        c.max_bounces = 0
        L.render_to(sc, os.path.join(out, 'water.exr'), spp.get('water', 16), False)
        c.max_bounces = mb
        for q in WATER:
            q.outputs[0].default_value = 0.0
        wa = L.read_exr(os.path.join(out, 'water.exr'))
    mo = L.read_exr(os.path.join(out, 'moon.exr'))
    gl = L.read_exr(os.path.join(out, 'glow.exr')) if town else np.zeros_like(mo)
    em = L.read_exr(os.path.join(out, 'emit.exr')) if town else np.zeros_like(mo)
    de = L.read_exr(os.path.join(out, 'depth.exr'))
    lum = lambda a: 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    A = np.clip(mo[..., 3], 0.0, 1.0)
    D = np.where(de[..., 3] > 0.02, de[..., 0] / np.maximum(de[..., 3], 1e-4), 60.0)
    ch = dict(S=np.maximum(lum(mo), 0.0), A=A, D=D,
              Mr=np.maximum(mo[..., 0], 0), Mg=np.maximum(mo[..., 1], 0), Mb=np.maximum(mo[..., 2], 0),
              Gr=np.maximum(gl[..., 0], 0), Gg=np.maximum(gl[..., 1], 0), Gb=np.maximum(gl[..., 2], 0),
              Er=np.maximum(em[..., 0], 0), Eg=np.maximum(em[..., 1], 0), Eb=np.maximum(em[..., 2], 0))
    if wa is not None:
        ch['W'] = np.clip(wa[..., 0], 0.0, 1.0)
    np.savez_compressed(os.path.join(out, 'channels.npz'), **{k: v.astype(np.float16) if k not in ('D',) else v for k, v in ch.items()})
    return ch
