"""The city to walk through: what the Quiet Screen's explorer needs to draw a city live in the browser, taken from the very
build that the Blender render makes, so the city one walks in is the city seen across the water.

`land_ancient.py SCENE OUT_DIR export` (and `land_city.py OUT_DIR export`) build the scene as for a render, with
recorders in the place of the parts that make Blender objects, then write OUT_DIR/explore_SCENE.json and stop (nothing is
rendered). What is kept:

  boxes   every block made by land_real.house (houses, their parapets and roof rooms, walls and battlements, towers,
          masts): its middle, foot, size, turn, roof (flat, gable, hip or spire), the kinds and colours of its walls and
          roof, and whether its walls have windows (and how many, and how many lit)
  shapes  everything else built of faces (stages, stairs, columns, domes, towers like lotus buds, ships, doorways): its
          corners and faces, each face with its kind of surface, its colour and its lamplight
  trees   each tree, shrub, cypress, boulder and palm: its kind, place and height
  lamps   each fire and lamp: place, colour, strength
  ground  the land's height on a grid over the town (a few metres a step), and on a coarse fan to the horizon (the far
          hills and mountains); the colours of its soil, sand, grass and rock
  marks   the landmarks the scene names (the lighthouse, the ziggurat...): places to go to

Each table is packed as columns of whole numbers (each in its own step: centimetres for corners, decimetres for places),
each column as the differences from one row to the next, written as variable-length numbers and deflated; the explorer
reads them back with its own small inflater. The JSON says each column's name and step.
"""
import math, json, zlib, base64, os, sys, pickle
import numpy as np

ROOFS = dict(flat=0, gable=1, hip=2, spire=3)
TREE_KINDS = ['tree1', 'tree2', 'tree3', 'bush1', 'bush2', 'bush3', 'shrub1', 'shrub2', 'boulder', 'fir', 'palm']
SCHEMA = 1


class Recorder:
    def __init__(self):
        self.boxes, self.flats, self.shapes, self.trees = [], [], [], []
        self.grounds, self.marks, self.lines = [], [], []
        self.styles = []         # the ways walls are opened (land_real styles), each kept once
        self.polars = []         # the fans of land (land_lib.polar_terrain): their bearings, distances and heights
        self.hdepth = 0          # within a house (its walls and roof are not recorded: the explorer makes its own)
        self.inflat = 0          # within a flat house (its parapets, roof room, awning and jars: made again by the explorer)

    def style(self, sty):
        if sty is None:
            return -1
        for i, s in enumerate(self.styles):
            if s is sty or s == sty:
                return i
        self.styles.append(sty)
        return len(self.styles) - 1


REC = Recorder()


def lin(c):
    return tuple(float(v) for v in tuple(c)[:3])


def install(L, K, R, mod):
    """the recorders in place: L, K, R are land_lib, land_kit and land_real (after R.install()); mod is the scene module's
    globals (its line_terrain() and report(), where it has them, are replaced there)"""
    house0, flat0, add0 = R.house, R.flat_house, R.Builder.add

    def house(B, cx, cy, z0, w, d, h, yaw, bid, roof='gable', roof_h=None, sink=4.0, floor=False, blank=False):
        if REC.hdepth == 0 and REC.inflat == 0 and not isinstance(B, R.Builder):
            # a land_lib builder (the starlit city's arcades): a wall lit from within
            REC.boxes.append(dict(x=cx, y=cy, z=z0, sink=sink, w=w, d=d, h=h, yaw=yaw, roof=0, rh=0.0, wk=R.OPENING, rk=R.STONE,
                                  wc=(0.50, 0.47, 0.42), rc=(0.50, 0.47, 0.42), floor=bool(floor), style=-1))
        if REC.hdepth == 0 and REC.inflat == 0 and isinstance(B, R.Builder):
            wk, wc = B.cur['kind'], B.cur['col']
            if roof == 'flat':
                rk = B.cur['roof'] if (B.cur['roof'] is not None and not blank) else wk
                rc = B.cur['rcol'] if (B.cur['rcol'] is not None and not blank) else wc
            else:
                rk, rc = B.cur['pitch'], B.cur['pcol']
            rh = roof_h if roof_h is not None else min(w, d) * 0.42
            if roof == 'spire':
                rh *= 3.2
            REC.boxes.append(dict(x=cx, y=cy, z=z0, sink=sink, w=w, d=d, h=h, yaw=yaw, roof=ROOFS.get(roof, 0), rh=rh if roof != 'flat' else 0.0,
                                  wk=int(wk), rk=int(rk), wc=lin(wc), rc=lin(rc), floor=bool(floor),
                                  style=REC.style(None if blank else B.cur['open'])))
        REC.hdepth += 1
        try:
            return house0(B, cx, cy, z0, w, d, h, yaw, bid, roof, roof_h, sink, floor, blank)
        finally:
            REC.hdepth -= 1

    def flat_house(B, rnd, cx, cy, z0, w, d, h, yaw, bid, parapet=0.8, kiosk=0.25):
        if REC.hdepth != 0 or REC.inflat or not isinstance(B, R.Builder):
            return flat0(B, rnd, cx, cy, z0, w, d, h, yaw, bid, parapet, kiosk)
        rk = B.cur['roof'] if B.cur['roof'] is not None else B.cur['kind']
        rc = B.cur['rcol'] if B.cur['rcol'] is not None else B.cur['col']
        REC.flats.append(dict(x=cx, y=cy, z=z0, w=w, d=d, h=h, yaw=yaw, parapet=parapet, kiosk=kiosk, awning=float(B.cur.get('awning', 0.14)),
                              jars=float(B.cur.get('jars', 0.15)), wk=int(B.cur['kind']), rk=int(rk), wc=lin(B.cur['col']), rc=lin(rc),
                              style=REC.style(B.cur['open'])))
        REC.inflat += 1
        try:
            return flat0(B, rnd, cx, cy, z0, w, d, h, yaw, bid, parapet, kiosk)
        finally:
            REC.inflat -= 1

    def add(self, verts, faces, facs, bid, kind=None, col=None, lit=None, top=None):
        # the faces of a shape (not of a house's walls and roof, nor of the jars on a flat roof)
        if REC.hdepth == 0 and REC.inflat == 0 and len(faces):
            n = len(faces)

            def each(x, dflt):
                x = dflt if x is None else x
                return x if isinstance(x, list) else [x] * n
            REC.shapes.append((np.asarray(verts, dtype=np.float64).reshape(-1, 3), [list(f) for f in faces],
                               [int(k) for k in each(kind, self.cur['kind'])], [lin(c) for c in each(col, self.cur['col'])],
                               [float(v) for v in each(lit, self.cur['lit'])]))
        return add0(self, verts, faces, facs, bid, kind, col, lit, top)

    def builder_obj(self, name, mats):
        print('  %s: %d faces' % (name, len(self.f)), flush=True)
        return None

    def place(self, key, x, y, z, height, yaw=0.0, lean=0.0, squash=1.0):
        REC.trees.append((key, float(x), float(y), float(z), float(height), float(squash)))
        self.n += 1

    def palm(self, rnd, x, y, z, h, fronds=None):
        rnd.randrange(len(self.kinds))
        rnd.uniform(0, 2 * math.pi)
        REC.trees.append(('palm', float(x), float(y), float(z), float(h), 1.0))
        self.n += 1

    def palms_init(self, sc, seed=5, kinds=8):
        self.sc, self.kinds, self.n = sc, list(range(kinds)), 0

    ground0 = R.ground

    def ground(name, soil_col, **kw):
        REC.grounds.append(dict(name=name, soil=lin(soil_col), sand=lin(kw.get('sand_col', (0.42, 0.37, 0.29))) if kw.get('sand') else None,
                                grass=lin(kw.get('grass_col', (0.10, 0.11, 0.06))) if kw.get('grass') else None,
                                grass_share=float(kw.get('grass_share', 0.35)),
                                rock=lin(kw.get('rock_col', (0.30, 0.26, 0.21))) if kw.get('rock', ('rock_face',)) else None,
                                snow=float(kw['snow_from']) if kw.get('snow_from') is not None else None,
                                blend=lin(kw['blend'][1]) if kw.get('blend') else None))
        return ground0(name, soil_col, **kw)

    R.house = house
    L.house = house
    R.flat_house = flat_house
    K.flat_house = flat_house
    R.Builder.add = add
    R.Builder.obj = builder_obj
    L.Builder.obj = lambda self, name, mat: None
    R.Plants.place = place
    R.Plants.variant = lambda self, key, name, *a, **kw: key      # a plant turned in colour: the explorer draws its kind
    R.Palms.palm = palm
    R.Palms.__init__ = palms_init
    R.ground = ground

    def polar_terrain(name, th0, th1, nth, r0, r1, nr, height, mat, rpow=1.0, attrs=None, ths=None, rs=None):
        if ths is not None:
            th0, th1 = float(np.min(ths)), float(np.max(ths))
        if rs is not None:
            r0, r1 = float(np.min(rs)), float(np.max(rs))
        REC.polars.append(dict(name=name, th0=th0, th1=th1, r0=r0, r1=r1, height=height, attrs=attrs or {}))
    L.polar_terrain = polar_terrain

    def line_terrain(name, nth, line_r, s, height, mat, attrs=None):
        REC.lines.append(dict(name=name, line_r=line_r, s=np.asarray(s, dtype=np.float64), height=height, attrs=attrs or {}))
    if 'line_terrain' in mod:
        mod['line_terrain'] = line_terrain
    report0 = mod.get('report')

    def report(name, x, y, ztop):
        REC.marks.append((name, float(x), float(y), float(ztop)))
        if report0:
            return report0(name, x, y, ztop)
    mod['report'] = report


# ---------------------------------------------------------------------------------------------------------------------
# the ground, sampled while the scene's functions are at hand
def ground_fn():
    """the land's height anywhere: the highest of the fans of land that reach there (as the render shows the higher where
    two overlap), and the cliffs' finer land"""
    polars, lines = REC.polars, REC.lines

    def fn(X, Y):
        r = np.hypot(X, Y)
        th = np.arctan2(X, Y)
        z = np.full(np.shape(r), -1e4)
        for P in polars:
            inside = (th >= P['th0'] - 1e-6) & (th <= P['th1'] + 1e-6) & (r >= P['r0'] * 0.98) & (r <= P['r1'] * 1.02)
            if inside.any():
                z = np.where(inside, np.maximum(z, P['height'](X, Y)), z)
        for ln in lines:
            s = r - ln['line_r'](th)
            inside = (s >= ln['s'][0]) & (s <= ln['s'][-1]) & (np.abs(th) <= 0.90)
            if inside.any():
                z = np.where(inside, np.maximum(z, ln['height'](X, Y)), z)
        return np.where(z < -1e3, -40.0, z)
    return fn


def attr_fn(name):
    for P in REC.polars + REC.lines:
        if name in P['attrs']:
            return P['attrs'][name]
    return None


def write(out, scene, info, lamps, world='elven', sea=0.0, start=None, title=None, near_step=None, extra=None):
    """sample the ground, keep everything recorded in OUT/explore_SCENE.pkl, and pack it into OUT/explore_SCENE.json.
    start: (x, y, facing) where the walk begins (by default on the shore straight ahead, facing the town)"""
    fn = ground_fn()
    # the town's ground: over the houses, blocks and shapes, a margin round them, a few metres a step
    xs = [b['x'] for b in REC.boxes] + [f['x'] for f in REC.flats] + [float(s[0][:, 0].mean()) for s in REC.shapes]
    ys = [b['y'] for b in REC.boxes] + [f['y'] for f in REC.flats] + [float(s[0][:, 1].mean()) for s in REC.shapes]
    xs, ys = np.array(xs), np.array(ys)
    x0, x1 = float(np.percentile(xs, 0.5)) - 250.0, float(np.percentile(xs, 99.5)) + 250.0
    y0, y1 = max(float(np.percentile(ys, 0.5)) - 250.0, 60.0), float(np.percentile(ys, 99.5)) + 250.0
    step = near_step or max(4.0, math.sqrt((x1 - x0) * (y1 - y0) / 260000.0))
    nx, ny = int(math.ceil((x1 - x0) / step)) + 1, int(math.ceil((y1 - y0) / step)) + 1
    X, Y = np.meshgrid(x0 + step * np.arange(nx), y0 + step * np.arange(ny))
    Zn = np.asarray(fn(X, Y), dtype=np.float64)
    # where the soil is sand (by the water, in the desert): on a grid four times coarser
    sand = attr_fn('sand')
    Sn = np.clip(sand(X[::4, ::4], Y[::4, ::4]), 0.0, 1.0) if sand is not None else None
    # the far land: a fan from the eye, its rows further apart as they go out (each about twice as deep as it is wide)
    nth, th0, th1 = 300, -0.92, 0.92
    r_in, r_out = 60.0, 90000.0
    kr = (th1 - th0) / (nth - 1) * 2.0
    nr = int(math.ceil(math.log(r_out / r_in) / kr)) + 1
    T_, R_ = np.meshgrid(np.linspace(th0, th1, nth), r_in * np.exp(np.arange(nr) * kr))
    Zf = np.asarray(fn(R_ * np.sin(T_), R_ * np.cos(T_)), dtype=np.float64)
    if start is None:
        # on the shore straight ahead: the first dry point along the bearing 0, a few metres in
        yy = np.arange(60.0, 3000.0, 1.0)
        zz = fn(np.zeros_like(yy), yy)
        k = int(np.argmax(zz > sea + 0.6))
        start = (0.0, float(yy[min(len(yy) - 1, k + 6)]), 0.0)
    az, el = info['moon']
    a, e = math.radians(az), math.radians(el)
    styles = [{k: (list(v) if isinstance(v, tuple) else v) for k, v in st.items() if k in STYLE_KEYS} for st in REC.styles]
    for st, src in zip(styles, REC.styles):
        st['lamps'] = [list(c[:3]) for c in src.get('lamps', ())]
    rec = dict(scene=scene, title=title or scene, world=world, sea=sea, start=start,
               moon=[math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)], sky=list(info.get('world', (0.010, 0.013, 0.030))),
               haze_km=info.get('haze', 9.0), marks=REC.marks, grounds=REC.grounds, styles=styles,
               boxes=REC.boxes, flats=REC.flats, shapes=REC.shapes, trees=REC.trees, lamps=list(lamps),
               near=dict(x0=x0, y0=y0, step=step, Z=Zn, sand=Sn), far=dict(th0=th0, th1=th1, r_in=r_in, k=kr, Z=Zf), extra=extra or {})
    pkl = os.path.join(out, 'explore_%s.pkl' % scene)
    with open(pkl, 'wb') as f:
        pickle.dump(rec, f, protocol=4)
    return pack(rec, os.path.join(out, 'explore_%s.json' % scene))


STYLE_KEYS = ('storey', 'win', 'ratio', 'space', 'p_ground', 'p_upper', 'door', 'lit', 'shut', 'E', 'shutter', 'dark', 'door_lit', 'g_sill', 'g_k',
              'shopfront', 'shop_lit', 'door_torch')


# ---------------------------------------------------------------------------------------------------------------------
# packing: tables of columns of whole numbers
def varints(a, signed=True):
    """(zigzagged, when signed) 7 bits a byte, the high bit set when more bytes follow"""
    a = np.asarray(a, dtype=np.int64).reshape(-1)
    if signed:
        z = ((a << 1) ^ (a >> 63)).astype(np.uint64)
    else:
        assert a.size == 0 or a.min() >= 0
        z = a.astype(np.uint64)
    out = bytearray()
    for v in z.tolist():
        while v >= 0x80:
            out.append((v & 0x7F) | 0x80)
            v >>= 7
        out.append(v)
    return bytes(out)


def deflate(raw):
    c = zlib.compressobj(9, zlib.DEFLATED, -15, 9)
    return c.compress(raw) + c.flush()


def table(cols, n):
    """cols: [(name, values, step, how)]: each column's values divided by its step and rounded; how: 'u' as they are
    (none below 0), 's' as they are (signed), 'd' each the difference from the one before, 'dd' the difference of
    those differences (after the first two), 'd2' (rows of a grid: n
    columns given as the step) the difference from the neighbour before it and that from the same in the row before.
    A name starting with * has its own length. Returns (spec, base64 of the deflated varints, column after column, raw
    length, deflated length of each column alone)"""
    raw = bytearray()
    spec, each = [], {}
    for col in cols:
        name, vals, step, how = col[:4]
        v = np.round(np.asarray(vals, dtype=np.float64) / step).astype(np.int64)
        if how == 'd2':
            v2 = v.copy()
            v2[:, 1:] = v[:, 1:] - v[:, :-1]
            v = v2.copy()
            v[1:, :] = v2[1:, :] - v2[:-1, :]
            v = v.reshape(-1)
        v = v.reshape(-1)
        assert len(v) == n or name.startswith('*'), (name, len(v), n)
        if how == 'd' and len(v):
            v = np.concatenate([v[:1], np.diff(v)])
        if how == 'dd' and len(v) > 1:
            # houses along a row: each step like the last, so the difference of the differences is small
            d1 = np.concatenate([v[:1], np.diff(v)])
            v = np.concatenate([d1[:2], np.diff(d1[1:])])
        part = varints(v, signed=(how != 'u'))
        spec.append([name.lstrip('*'), step, how, int(len(v))])
        each[name.lstrip('*')] = len(deflate(part))
        raw += part
    return spec, base64.b64encode(deflate(bytes(raw))).decode('ascii'), len(raw), each


class Palette:
    """the colours of a city, gathered first (pal.add), then made into one palette of at most 256 (pal.make: the
    colours of the town's houses are many, each a little different; 256 chosen well among them differ from them by
    less than the eye can tell on a wall by night); each house, block and face names its colour by number"""
    def __init__(self):
        self.seen = {}
        self.cols = None

    @staticmethod
    def srgb(c):
        return tuple(int(round(255.0 * min(1.0, max(0.0, v)) ** (1.0 / 2.2))) for v in c)

    def add(self, c):
        k = self.srgb(c)
        self.seen[k] = self.seen.get(k, 0) + 1

    def make(self, n=256, rounds=12):
        keys = list(self.seen)
        P = np.array(keys, dtype=np.float64)
        W = np.array([self.seen[k] for k in keys], dtype=np.float64)
        if len(P) <= n:
            C = P
        else:
            # k-means, from the most used colours and then the farthest ones (so a rare blue door still has its blue)
            C = [P[int(np.argmax(W))]]
            d = np.full(len(P), np.inf)
            for _ in range(n - 1):
                d = np.minimum(d, ((P - C[-1]) ** 2).sum(1))
                C.append(P[int(np.argmax(d * np.sqrt(W)))])
            C = np.array(C)
            for _ in range(rounds):
                a = np.argmin(((P[:, None, :] - C[None, :, :]) ** 2).sum(2), axis=1)
                for j in range(len(C)):
                    m = a == j
                    if m.any():
                        C[j] = (P[m] * W[m, None]).sum(0) / W[m].sum()
        self.C = C
        self.cols = [tuple(int(round(v)) for v in c) for c in C]
        a = np.argmin(((P[:, None, :] - C[None, :, :]) ** 2).sum(2), axis=1)
        self.map = {k: int(i) for k, i in zip(keys, a)}
        err = np.sqrt(((P - C[a]) ** 2).sum(1))
        print('  palette: %d colours in %d; error mean %.1f, worst %.1f (of 255)' % (len(P), len(C), float((err * W).sum() / W.sum()), float(err.max())),
              flush=True)

    def __call__(self, c):
        return self.map[self.srgb(c)]


def turn(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def pack_flats(F, pal):
    """the flat houses of the towns, in the order they were built (neighbours after each other): place (decimetres),
    foot (5 cm), size (decimetres), turn (thousandths of a radian), parapet, roof room, awning and jar shares, kinds,
    colours and style"""
    cols = [('x', [f['x'] for f in F], 0.1, 'd'), ('y', [f['y'] for f in F], 0.1, 'd'), ('z', [f['z'] for f in F], 0.05, 'd'),
            ('w', [f['w'] for f in F], 0.1, 'u'), ('d', [f['d'] for f in F], 0.1, 'u'), ('h', [f['h'] for f in F], 0.1, 'u'),
            ('yaw', [turn(f['yaw']) for f in F], 0.002, 'd'), ('parapet', [f['parapet'] for f in F], 0.05, 'u'),
            ('kiosk', [f['kiosk'] for f in F], 0.01, 'u'), ('awning', [f['awning'] for f in F], 0.01, 'u'), ('jars', [f['jars'] for f in F], 0.01, 'u'),
            ('wk', [f['wk'] for f in F], 1, 'u'), ('rk', [f['rk'] for f in F], 1, 'u'), ('wc', [pal(f['wc']) for f in F], 1, 'u'),
            ('rc', [pal(f['rc']) for f in F], 1, 'u'), ('style', [f['style'] + 1 for f in F], 1, 'u')]
    return table(cols, len(F))


def pack_boxes(B, pal):
    """every other block: place and foot (centimetres), how far it is sunk into the ground, size (centimetres), turn,
    roof and its height, kinds, colours, style (0: walls without windows), a floor under it"""
    cols = [('x', [b['x'] for b in B], 0.02, 'd'), ('y', [b['y'] for b in B], 0.02, 'd'), ('z', [b['z'] for b in B], 0.02, 'd'),
            ('sink', [b['sink'] for b in B], 0.1, 'u'), ('w', [b['w'] for b in B], 0.02, 'u'), ('d', [b['d'] for b in B], 0.02, 'u'),
            ('h', [b['h'] for b in B], 0.02, 'u'), ('yaw', [turn(b['yaw']) for b in B], 0.0005, 'd'), ('roof', [b['roof'] for b in B], 1, 'u'),
            ('rh', [b['rh'] for b in B], 0.05, 'u'), ('wk', [b['wk'] for b in B], 1, 'u'), ('rk', [b['rk'] for b in B], 1, 'u'),
            ('wc', [pal(b['wc']) for b in B], 1, 'u'), ('rc', [pal(b['rc']) for b in B], 1, 'u'), ('style', [b['style'] + 1 for b in B], 1, 'u'),
            ('floor', [1 if b['floor'] else 0 for b in B], 1, 'u')]
    return table(cols, len(B))


def pack_shapes(shapes, pal):
    """all the shapes' corners in one list (centimetres, each the difference from the one before), and their faces: how
    many corners each has, the corners (the first as the difference from the last face's first, the rest from the
    face's first), its kind, colour and lamplight (hundredths; -1 a shutter)"""
    V, nfc, idx, kinds, cols, lits = [], [], [], [], [], []
    base = 0
    for (verts, faces, ks, cs, ls) in shapes:
        V.append(verts)
        for f, k, c, l in zip(faces, ks, cs, ls):
            nfc.append(len(f))
            idx.extend(i + base for i in f)
            kinds.append(k)
            cols.append(pal(c))
            lits.append(max(-1.0, l))
        base += len(verts)
    V = np.concatenate(V) if V else np.zeros((0, 3))
    nv, nf = len(V), len(nfc)
    rel = []
    prev = 0
    k = 0
    for m in nfc:
        f = idx[k:k + m]
        rel.append(f[0] - prev)
        prev = f[0]
        rel.extend(i - f[0] for i in f[1:])
        k += m
    cols_ = [('*vx', V[:, 0], 0.01, 'd'), ('*vy', V[:, 1], 0.01, 'd'), ('*vz', V[:, 2], 0.01, 'd'),
             ('nfc', nfc, 1, 'u'), ('*idx', rel, 1, 's'), ('kind', kinds, 1, 'u'), ('col', cols, 1, 'u'), ('lit', lits, 0.01, 's')]
    spec, data, raw, each = table(cols_, nf)
    return spec, data, raw, each, nv, nf


def pack_trees(trees):
    order = sorted(range(len(trees)), key=lambda i: (round(trees[i][2] / 50.0), trees[i][1]))
    T = [trees[i] for i in order]
    cols = [('kind', [TREE_KINDS.index(t[0]) if t[0] in TREE_KINDS else 0 for t in T], 1, 'u'), ('x', [t[1] for t in T], 0.1, 'd'),
            ('y', [t[2] for t in T], 0.1, 'd'), ('z', [t[3] for t in T], 0.1, 'd'), ('h', [t[4] for t in T], 0.1, 'u'),
            ('sq', [t[5] for t in T], 0.02, 'u')]
    return table(cols, len(T))


def pack_lamps(items):
    """each lamp: place, colour, power (watts, as Blender has it; 0 for a glimmer that lights nothing), its flame's size"""
    cs = []
    for i in items:
        c = Palette.srgb(i[4])
        if c not in cs:
            cs.append(c)
    cols = [('x', [i[0] for i in items], 0.05, 'd'), ('y', [i[1] for i in items], 0.05, 'd'), ('z', [i[2] for i in items], 0.05, 'd'),
            ('p', [i[3] for i in items], 0.5, 'u'), ('col', [cs.index(Palette.srgb(i[4])) for i in items], 1, 'u'), ('r', [i[5] for i in items], 0.01, 'u')]
    spec, data, raw, each = table(cols, len(items))
    return spec, data, raw, each, cs


def pack(rec, path):
    pal = Palette()
    for f in rec['flats']:
        pal.add(f['wc'])
        pal.add(f['rc'])
    for b in rec['boxes']:
        pal.add(b['wc'])
        pal.add(b['rc'])
    for sh in rec['shapes']:
        for c in sh[3]:
            pal.add(c)
    pal.make()
    N, Fr = rec['near'], rec['far']
    near_spec, near_data, near_raw, _ = table([('h', N['Z'], 0.05, 'd2')], N['Z'].size)
    far_spec, far_data, far_raw, _ = table([('h', Fr['Z'], 0.25, 'd2')], Fr['Z'].size)
    soil = None
    if N['sand'] is not None:
        S = N['sand']
        soil = dict(nx=int(S.shape[1]), ny=int(S.shape[0]), data=base64.b64encode(deflate(np.round(S * 255).astype(np.uint8).tobytes())).decode('ascii'))
    fs, fd, fraw, feach = pack_flats(rec['flats'], pal)
    bs, bd, braw, beach = pack_boxes(rec['boxes'], pal)
    ss, sd, sraw, seach, nv, nf = pack_shapes(rec['shapes'], pal)
    ts, td, traw, _ = pack_trees(rec['trees'])
    ls, ld, lraw, _, lpal = pack_lamps(rec['lamps'])
    grounds = {g['name']: {k: (round_col(v) if isinstance(v, tuple) else v) for k, v in g.items() if v is not None and k != 'name'}
               for g in rec['grounds']}
    doc = dict(v=SCHEMA, scene=rec['scene'], title=rec['title'], world=rec['world'], sea=rec['sea'],
               moon=[round(v, 5) for v in rec['moon']], sky=[round(v, 4) for v in rec['sky']], haze_km=rec['haze_km'],
               start=[round(v, 2) for v in rec['start']], marks=[[n, round(x, 1), round(y, 1), round(z, 1)] for (n, x, y, z) in rec['marks']],
               grounds=grounds, styles=rec['styles'], palette=pal.cols, lamp_palette=lpal,
               near=dict(x0=N['x0'], y0=N['y0'], step=N['step'], nx=int(N['Z'].shape[1]), ny=int(N['Z'].shape[0]), spec=near_spec, data=near_data, sand=soil),
               far=dict(th0=Fr['th0'], th1=Fr['th1'], nth=int(Fr['Z'].shape[1]), nr=int(Fr['Z'].shape[0]), r_in=Fr['r_in'], k=Fr['k'], spec=far_spec,
                        data=far_data),
               flats=dict(n=len(rec['flats']), spec=fs, data=fd), boxes=dict(n=len(rec['boxes']), spec=bs, data=bd),
               shapes=dict(n=nf, nv=nv, spec=ss, data=sd), trees=dict(n=len(rec['trees']), kinds=TREE_KINDS, spec=ts, data=td),
               lamps=dict(n=len(rec['lamps']), spec=ls, data=ld))
    doc.update(rec.get('extra') or {})
    with open(path, 'w') as f:
        json.dump(doc, f, separators=(',', ':'))
    print('explore: %s %d bytes; flat houses %d, blocks %d, shape faces %d (%d corners), trees %d, lamps %d; near %dx%d at %.1f m, far %dx%d'
          % (path, os.path.getsize(path), len(rec['flats']), len(rec['boxes']), nf, nv, len(rec['trees']), len(rec['lamps']), doc['near']['nx'],
             doc['near']['ny'], N['step'], doc['far']['nth'], doc['far']['nr']), flush=True)
    print('  base64: flats %d boxes %d shapes %d trees %d lamps %d near %d far %d sand %d' % (len(fd), len(bd), len(sd), len(td), len(ld), len(near_data),
                                                                                         len(far_data), len(soil['data']) if soil else 0), flush=True)
    print('  deflated, by column: flats', feach, '\n  boxes', beach, '\n  shapes', seach, flush=True)
    return path


def round_col(c):
    return [round(float(v), 4) for v in c]


if __name__ == '__main__':
    # pack again from what an export kept: python land_explore.py OUT/explore_SCENE.pkl [OUT.json]
    with open(sys.argv[1], 'rb') as f:
        rec = pickle.load(f)
    pack(rec, sys.argv[2] if len(sys.argv) > 2 else sys.argv[1][:-4] + '.json')
