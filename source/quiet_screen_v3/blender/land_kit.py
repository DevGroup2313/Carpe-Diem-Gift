"""Shapes and lights for the ancient cities (land_ancient.py): temples, gates, towers, stepped pyramids, palms, ships and
firelight, built from simple solids into the shared builders of land_lib. Measures are in metres; a yaw of 0 turns a
building's face back towards the eye (along -Y).

Ancient cities at night were lit by fire: oil lamps in a few windows, torches, braziers, fires on the temples, the
beacon of a lighthouse. So these scenes are darker than a modern city, lit mostly by the moon, with firelight here and
there, deep orange.
"""
import math
import numpy as np
import land_lib as L

FIRE = (1.0, 0.40, 0.11)         # an open flame
EMBER = (1.0, 0.30, 0.07)        # a low fire
LAMPLIGHT = (1.0, 0.52, 0.20)    # an oil lamp behind a screen


def lathe(B, cx, cy, prof, seg=10, bid=0.0, cap=True, phase=0.0):
    """a solid turned round a vertical line through (cx, cy): prof is [(radius, z), ...] from the bottom up"""
    v, f = [], []
    for (r, z) in prof:
        for j in range(seg):
            a = 2 * math.pi * (j + phase) / seg
            v.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for j in range(seg):
            a = i * seg + j
            b = i * seg + (j + 1) % seg
            f.append([a, b, b + seg, a + seg])
    if cap and prof[-1][0] > 0:
        top = len(v)
        v.append((cx, cy, prof[-1][1]))
        base = (len(prof) - 1) * seg
        for j in range(seg):
            f.append([base + j, base + (j + 1) % seg, top])
    B.add(v, f, None, bid)


def frustum(B, cx, cy, z0, w0, d0, w1, d1, h, yaw, bid=0.0, sink=0.0, windows=False, top=True, ox=0.0, oy=0.0):
    """a box narrowing upwards (battered walls): w0 x d0 at the foot, w1 x d1 at the top; (ox, oy) shifts the top"""
    c, s = math.cos(yaw), math.sin(yaw)
    v = []
    for (w, d, z, dx, dy) in ((w0, d0, z0 - sink, 0.0, 0.0), (w1, d1, z0 + h, ox, oy)):
        for (x, y) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            X, Y = L.rot(x + dx, y + dy, c, s)
            v.append((cx + X, cy + Y, z))
    f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    if windows:
        lens = (w0, d0, w0, d0)
        facs = [[(0.0, -sink), (lens[k], -sink), (lens[k], h), (0.0, h)] for k in range(4)]
    else:
        facs = [[(0.0, -0.3)] * 4 for k in range(4)]
    if top:
        f.append([4, 5, 6, 7])
        facs.append([(-1.0, -1.0)] * 4)
    B.add(v, f, facs, bid)


def wedge(B, cx, cy, z0, w, length, height, yaw, bid=0.0):
    """a ramp or a stair seen from afar: rising from its front (towards the eye) to its back"""
    c, s = math.cos(yaw), math.sin(yaw)
    pts = ((-w / 2, -length / 2, 0.0), (w / 2, -length / 2, 0.0), (w / 2, length / 2, 0.0), (-w / 2, length / 2, 0.0),
           (w / 2, length / 2, height), (-w / 2, length / 2, height))
    v = []
    for (x, y, z) in pts:
        X, Y = L.rot(x, y, c, s)
        v.append((cx + X, cy + Y, z0 + z))
    f = [[0, 1, 4, 5], [1, 2, 4], [3, 0, 5], [2, 3, 5, 4]]
    B.add(v, f, None, bid)


def column(B, x, y, z0, r, h, seg=8, bid=0.0, taper=0.86, capital=True, inverse=False):
    """a column: a shaft narrowing upwards (or, for the Minoan kind, downwards), and a flat capital"""
    r0, r1 = (r * taper, r) if inverse else (r, r * taper)
    prof = [(r0, z0), (r1, z0 + h * 0.94)]
    if capital:
        prof += [(r1 * 1.5, z0 + h * 0.96), (r1 * 1.5, z0 + h)]
    else:
        prof += [(r1, z0 + h)]
    lathe(B, x, y, prof, seg=seg, bid=bid)


def colonnade(B, cx, cy, z0, length, n, r, h, yaw, bid=0.0, depth=0.0, inverse=False, seg=8):
    """a row of n columns along the face, and the beam over them"""
    c, s = math.cos(yaw), math.sin(yaw)
    for i in range(n):
        t = -length / 2 + length * (i + 0.5) / n
        X, Y = L.rot(t, -depth, c, s)
        column(B, cx + X, cy + Y, z0, r, h, bid=bid, inverse=inverse, seg=seg)
    X, Y = L.rot(0.0, -depth, c, s)
    L.house(B, cx + X, cy + Y, z0 + h, length + r * 2, r * 3.0, r * 1.6, yaw, bid, roof='flat', sink=0.0, blank=True)


def greek_temple(B, cx, cy, z0, w, d, yaw, nf=6, ns=13, col_h=None, bid=0.0):
    """a temple of the Greek kind: three steps, columns all round, a beam, a low gabled roof"""
    col_h = col_h or w * 0.42
    r = w / nf * 0.20
    for k in range(3):
        L.house(B, cx, cy, z0 + k * 0.5, w + 3.0 - k, d + 3.0 - k, 0.5, yaw, bid, roof='flat', sink=0.0 if k else 2.0, blank=True)
    zc = z0 + 1.5
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    for i in range(nf):
        t = -w / 2 + r + (w - 2 * r) * i / (nf - 1)
        pts += [(t, -d / 2 + r), (t, d / 2 - r)]
    for j in range(1, ns - 1):
        t = -d / 2 + r + (d - 2 * r) * j / (ns - 1)
        pts += [(-w / 2 + r, t), (w / 2 - r, t)]
    for (x, y) in pts:
        X, Y = L.rot(x, y, c, s)
        column(B, cx + X, cy + Y, zc, r, col_h, bid=bid)
    # the inner chamber, the beam and the roof
    L.house(B, cx, cy, zc, w * 0.62, d * 0.72, col_h, yaw, bid, roof='flat', sink=0.0, blank=True)
    L.house(B, cx, cy, zc + col_h, w + 0.4, d + 0.4, col_h * 0.22, yaw + math.pi / 2, bid, roof='gable', roof_h=w * 0.13, sink=0.0, blank=True)


def pylon(B, cx, cy, z0, w, d, h, yaw, bid=0.0, gate_w=None):
    """an Egyptian gateway: two towers with sloping faces either side of a lower gate"""
    gate_w = gate_w or w * 0.16
    tw = (w - gate_w) / 2
    c, s = math.cos(yaw), math.sin(yaw)
    for sg in (-1, 1):
        X, Y = L.rot(sg * (gate_w / 2 + tw / 2), 0.0, c, s)
        frustum(B, cx + X, cy + Y, z0, tw, d, tw * 0.84, d * 0.62, h, yaw, bid, sink=1.0)
        X, Y = L.rot(sg * (gate_w / 2 + tw / 2), 0.0, c, s)
        L.house(B, cx + X, cy + Y, z0 + h, tw * 0.90, d * 0.70, h * 0.035, yaw, bid, roof='flat', sink=0.0, blank=True)
    L.house(B, cx, cy, z0, gate_w + 2.0, d * 0.55, h * 0.62, yaw, bid, roof='flat', sink=1.0, blank=True)


def obelisk(B, x, y, z0, h, base=None, bid=0.0, yaw=0.0):
    base = base or h / 10.0
    frustum(B, x, y, z0, base, base, base * 0.66, base * 0.66, h * 0.92, yaw, bid, top=False)
    c, s = math.cos(yaw), math.sin(yaw)
    v = []
    for (px, py) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        X, Y = L.rot(px * base * 0.33, py * base * 0.33, c, s)
        v.append((x + X, y + Y, z0 + h * 0.92))
    v.append((x, y, z0 + h))
    B.add(v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], None, bid)


def stepped(B, cx, cy, z0, tiers, yaw, bid=0.0, batter=0.92, sink=2.0):
    """a stepped tower or pyramid: tiers [(width, depth, height), ...] from the bottom up, each on the one below"""
    z = z0
    for k, (w, d, h) in enumerate(tiers):
        frustum(B, cx, cy, z, w, d, w * batter, d * batter, h, yaw, bid, sink=sink if k == 0 else 0.0)
        z += h
    return z


def prang(B, cx, cy, z0, r, h, bid=0.0, seg=8):
    """a Khmer temple tower: a body, then tier on tier drawing in, like a closed lotus bud"""
    prof = [(r * 1.08, z0 - 1.0), (r * 1.08, z0 + h * 0.05), (r * 0.92, z0 + h * 0.08), (r * 0.92, z0 + h * 0.34)]
    z = z0 + h * 0.34
    n = 6
    for k in range(n):
        t = k / n
        rk = r * (1.0 - 0.80 * t)
        dz = h * 0.56 / n
        prof += [(rk * 1.12, z + dz * 0.25), (rk * 1.0, z + dz * 0.55), (rk * 0.86, z + dz * 0.95)]
        z += dz
    prof += [(r * 0.10, z0 + h * 0.96), (0.0, z0 + h)]
    lathe(B, cx, cy, prof, seg=seg, bid=bid, cap=False, phase=0.5)


def pharos(B, cx, cy, z0, scale=1.0, bid=0.0):
    """a great lighthouse in three stages: square and battered, eight-sided, round with a fire in an open lantern; it
    returns the height of the fire"""
    k = scale
    frustum(B, cx, cy, z0, 30 * k, 30 * k, 26 * k, 26 * k, 60 * k, 0.0, bid, sink=4.0, windows=True)
    L.house(B, cx, cy, z0 + 60 * k, 28 * k, 28 * k, 1.5 * k, 0.0, bid, roof='flat', sink=0.0, blank=True)
    z1 = z0 + 61.5 * k
    lathe(B, cx, cy, [(11.5 * k, z1), (10.0 * k, z1 + 28 * k), (11.0 * k, z1 + 28.5 * k), (11.0 * k, z1 + 29.5 * k)], seg=8, bid=bid, phase=0.5)
    z2 = z1 + 29.5 * k
    lathe(B, cx, cy, [(6.0 * k, z2), (5.6 * k, z2 + 6 * k)], seg=12, bid=bid, cap=True)
    z3 = z2 + 6 * k
    for j in range(8):
        a = 2 * math.pi * j / 8
        column(B, cx + 4.6 * k * math.cos(a), cy + 4.6 * k * math.sin(a), z3, 0.45 * k, 7 * k, seg=6, bid=bid, capital=False)
    lathe(B, cx, cy, [(5.6 * k, z3 + 7 * k), (5.2 * k, z3 + 8.2 * k), (2.6 * k, z3 + 10.2 * k), (0.0, z3 + 11.0 * k)], seg=12, bid=bid, cap=False)
    lathe(B, cx, cy, [(0.9 * k, z3 + 11.0 * k), (0.7 * k, z3 + 16.5 * k)], seg=6, bid=bid)
    return z3 + 3.2 * k


class Palms:
    """palms: a slim, slightly leaning trunk, and a crown of arching fronds"""
    def __init__(self):
        self.v = []
        self.f = []
        self.nv = 0

    def palm(self, rnd, x, y, z, h, fronds=13):
        lean = rnd.uniform(0.0, 0.10) * h
        la = rnd.uniform(0, 2 * math.pi)
        tx, ty = x + lean * math.cos(la), y + lean * math.sin(la)
        seg = 5
        o = self.nv
        for (r, t) in ((0.26, 0.0), (0.21, 0.55), (0.17, 1.0)):
            px, py = x + (tx - x) * t ** 1.5, y + (ty - y) * t ** 1.5
            for j in range(seg):
                a = 2 * math.pi * j / seg
                self.v.append((px + r * math.cos(a), py + r * math.sin(a), z + h * t))
        for i in range(2):
            for j in range(seg):
                a = o + i * seg + j
                b = o + i * seg + (j + 1) % seg
                self.f.append([a, b, b + seg, a + seg])
        self.nv += 3 * seg
        top = (tx, ty, z + h)
        for k in range(fronds):
            a = 2 * math.pi * k / fronds + rnd.uniform(-0.2, 0.2)
            up = rnd.uniform(-0.15, 0.75)
            length = rnd.uniform(0.26, 0.34) * h
            ca, sa = math.cos(a), math.sin(a)
            o = self.nv
            n = 5
            for i in range(n + 1):
                t = i / n
                # an arch: out and up first, then drooping
                dist = length * t
                zz = length * (up * t - 0.95 * t * t)
                wdt = 0.55 * math.sin(math.pi * min(1.0, t * 1.15 + 0.08)) * length / 4.0
                px, py = top[0] + ca * dist, top[1] + sa * dist
                self.v.append((px - sa * wdt, py + ca * wdt, top[2] + zz))
                self.v.append((px + sa * wdt, py - ca * wdt, top[2] + zz + wdt * 0.25))
            for i in range(n):
                a0 = o + 2 * i
                self.f.append([a0, a0 + 1, a0 + 3, a0 + 2])
            self.nv += 2 * (n + 1)

    def obj(self, name, mat):
        if not self.v:
            return None
        return L.mesh_object(name, np.array(self.v, dtype=np.float32), self.f, mat)


def flat_house(B, rnd, cx, cy, z0, w, d, h, yaw, bid, parapet=0.8, kiosk=0.25):
    """a flat-roofed house with a low parapet; on some roofs a small shelter (a roof room, a sun screen)"""
    L.house(B, cx, cy, z0, w, d, h, yaw, bid, roof='flat')
    c, s = math.cos(yaw), math.sin(yaw)
    if parapet > 0:
        for (ox, oy, pw, pd) in ((0.0, -d / 2 + 0.2, w, 0.4), (0.0, d / 2 - 0.2, w, 0.4), (-w / 2 + 0.2, 0.0, 0.4, d), (w / 2 - 0.2, 0.0, 0.4, d)):
            X, Y = L.rot(ox, oy, c, s)
            L.house(B, cx + X, cy + Y, z0 + h, pw, pd, parapet, yaw, bid, roof='flat', sink=0.0, blank=True)
    if rnd.random() < kiosk:
        X, Y = L.rot(rnd.uniform(-w / 4, w / 4), rnd.uniform(0.0, d / 4), c, s)
        L.house(B, cx + X, cy + Y, z0 + h, w * 0.36, d * 0.36, 2.4, yaw, bid, roof='flat', sink=0.0)


def wall_line(B, pts, z_of, h, thick, tower_every=36.0, tower=(9.0, 9.0, 1.35), bid=0.0, crenel=True, piece=12.0):
    """a city wall along a line of (x, y) points, standing on the ground (z_of(x, y)), with towers; each stretch is built
    in pieces of about `piece` metres, so the wall follows the ground and the towers come every tower_every metres; the
    battlements are on the wall's left side as it runs (its face to the eye when it runs from left to right)"""
    acc = 0.0
    for k in range(1, len(pts)):
        (xa, ya), (xb, yb) = pts[k - 1], pts[k]
        seg = math.hypot(xb - xa, yb - ya)
        if seg < 1e-3:
            continue
        yaw = math.atan2(yb - ya, xb - xa)
        c, s = math.cos(yaw), math.sin(yaw)
        n = max(1, int(math.ceil(seg / piece)))
        ln = seg / n
        for i in range(n):
            x0, y0 = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
            x1, y1 = xa + (xb - xa) * (i + 1) / n, ya + (yb - ya) * (i + 1) / n
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            z = z_of(mx, my)
            L.house(B, mx, my, z, ln + 0.4, thick, h, yaw, bid, roof='flat', sink=3.0, blank=True)
            if crenel:
                m = max(1, int(round(ln / 2.4)))
                for j in range(m):
                    t = -ln / 2 + (j + 0.5) * ln / m
                    X, Y = L.rot(t, -thick / 2 + 0.3, c, s)
                    L.house(B, mx + X, my + Y, z + h, 1.2, 0.6, 1.1, yaw, bid, roof='flat', sink=0.0, blank=True)
            acc += ln
            if acc >= tower_every:
                acc = 0.0
                L.house(B, x1, y1, z_of(x1, y1), tower[0], tower[1], h * tower[2], yaw, bid, roof='flat', sink=3.0, blank=True)


def ship(B, x, y, length, yaw, bid=0.0, mast=True):
    """a ship at anchor: a hull, a mast with its yard; returns where its lantern hangs"""
    c, s = math.cos(yaw), math.sin(yaw)
    w = length * 0.22
    v = []
    for (px, py, pz) in ((-length / 2, 0, 1.6), (-length * 0.3, -w / 2, 1.2), (length * 0.3, -w / 2, 1.2), (length / 2, 0, 2.2),
                         (length * 0.3, w / 2, 1.2), (-length * 0.3, w / 2, 1.2), (-length * 0.25, 0, -0.8), (length * 0.25, 0, -0.8)):
        X, Y = L.rot(px, py, c, s)
        v.append((x + X, y + Y, pz))
    f = [[0, 1, 6], [1, 2, 7, 6], [2, 3, 7], [3, 4, 7], [4, 5, 6, 7], [5, 0, 6], [0, 1, 2, 3, 4, 5]]
    B.add(v, f, None, bid)
    if mast:
        L.house(B, x, y, 1.2, 0.35, 0.35, length * 0.75, yaw, bid, roof='flat', sink=0.0, blank=True)
        L.house(B, x, y, 1.2 + length * 0.62, length * 0.55, 0.25, 0.25, yaw, bid, roof='flat', sink=0.0, blank=True)
    X, Y = L.rot(-length * 0.42, 0.0, c, s)
    return (x + X, y + Y, 3.4)


def fire(LA, x, y, z, kind, colour=FIRE):
    """firelight by kind: torch, brazier, bonfire (on a temple), beacon (a lighthouse); window lamps are in the walls"""
    p, br, be = dict(torch=(16.0, 0.22, 38.0), brazier=(60.0, 0.42, 40.0), bonfire=(700.0, 1.3, 34.0), beacon=(14000.0, 3.0, 40.0),
                     glim=(0.0, 0.30, 26.0))[kind]
    LA.add(x, y, z, p, colour, bulb_r=br, bulb_e=be, soft=max(0.12, br * 0.6))


def ancient_facade(name, walls, roofs, E0=1.25, share_lo=0.0, share_hi=0.16, cw=3.4, ch=3.3, wx=(0.40, 0.60), wy=(0.42, 0.72),
                   door=True, colours=(LAMPLIGHT, FIRE)):
    """plastered or brick walls with small windows; a few lit by lamps, deep orange; dark doorways, some lit"""
    m = L.new_mat(name)
    try:
        m.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    fac = N.n('ShaderNodeAttribute', attribute_name='fac')
    bid = N.n('ShaderNodeAttribute', attribute_name='bid').outputs['Factor']
    sep = N.n('ShaderNodeSeparateXYZ', fac.outputs['Vector'])
    U, V = sep.outputs['X'], sep.outputs['Y']
    cu = N.math('FLOOR', N.math('DIVIDE', U, cw))
    cv = N.math('FLOOR', N.math('DIVIDE', V, ch))
    fu = N.math('FRACT', N.math('DIVIDE', U, cw))
    fv = N.math('FRACT', N.math('DIVIDE', V, ch))
    win = N.math('MULTIPLY', N.math('GREATER_THAN', fu, wx[0]), N.math('LESS_THAN', fu, wx[1]))
    win = N.math('MULTIPLY', win, N.math('MULTIPLY', N.math('GREATER_THAN', fv, wy[0]), N.math('LESS_THAN', fv, wy[1])))
    win = N.math('MULTIPLY', win, N.math('GREATER_THAN', V, ch))
    if door:
        dr = N.math('MULTIPLY', N.math('LESS_THAN', V, 2.1), N.math('GREATER_THAN', V, 0.0))
        dr = N.math('MULTIPLY', dr, N.math('MULTIPLY', N.math('GREATER_THAN', fu, 0.38), N.math('LESS_THAN', fu, 0.62)))
        dsel = N.n('ShaderNodeTexWhiteNoise', N.n('ShaderNodeCombineXYZ', cu, N.math('MULTIPLY', bid, 311.0), 0.0).outputs[0], noise_dimensions='3D')
        dr = N.math('MULTIPLY', dr, N.math('LESS_THAN', dsel.outputs['Value'], 0.22))
        win = N.math('MAXIMUM', win, dr)
    seed = N.n('ShaderNodeCombineXYZ', cu, cv, N.math('MULTIPLY', bid, 977.0))
    wn = N.n('ShaderNodeTexWhiteNoise', seed.outputs[0], noise_dimensions='3D')
    rgb = N.n('ShaderNodeSeparateXYZ', wn.outputs['Color'])
    share = N.math('ADD', share_lo, N.math('MULTIPLY', N.math('POWER', N.math('FRACT', N.math('MULTIPLY', bid, 13.7)), 2.5), share_hi - share_lo))
    lit = N.math('MULTIPLY', win, N.math('LESS_THAN', wn.outputs['Value'], share))
    s = N.math('MULTIPLY', N.math('MULTIPLY', lit, N.math('ADD', 0.25, N.math('MULTIPLY', N.math('POWER', rgb.outputs['Y'], 2.0), 0.75))), E0)
    wl = L.mix_rgb(N, rgb.outputs['Z'], colours[0] + (1.0,), colours[1] + (1.0,))
    ew = N.n('ShaderNodeEmission')
    N.link(wl, ew.inputs['Color'])
    N.link(L.eye_only(N, N.math('MULTIPLY', s, fw)), ew.inputs['Strength'])
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.92
    isroof = N.math('LESS_THAN', V, -0.5)

    def ramp(colours_, fac_):
        rp = N.n('ShaderNodeValToRGB')
        cr = rp.color_ramp
        cr.interpolation = 'CONSTANT'
        while len(cr.elements) < len(colours_):
            cr.elements.new(0.5)
        for i, c in enumerate(colours_):
            cr.elements[i].position = i / len(colours_)
            cr.elements[i].color = (c[0], c[1], c[2], 1.0)
        N.link(fac_, rp.inputs[0])
        return rp.outputs['Color']
    wallc = ramp(walls, N.math('FRACT', N.math('MULTIPLY', bid, 7.31)))
    roofc = ramp(roofs, N.math('FRACT', N.math('MULTIPLY', bid, 3.91)))
    body = N.nt.nodes.new('ShaderNodeMix')
    body.data_type = 'RGBA'
    N.link(isroof, body.inputs[0])
    bi = [x for x in body.inputs if x.type == 'RGBA']
    N.link(wallc, bi[0])
    N.link(roofc, bi[1])
    bodyc = [x for x in body.outputs if x.type == 'RGBA'][0]
    hole = N.nt.nodes.new('ShaderNodeMix')
    hole.data_type = 'RGBA'
    N.link(N.math('MULTIPLY', win, N.math('SUBTRACT', 1.0, isroof)), hole.inputs[0])
    hi = [x for x in hole.inputs if x.type == 'RGBA']
    N.link(bodyc, hi[0])
    hi[1].default_value = (0.010, 0.009, 0.008, 1.0)
    N.link([x for x in hole.outputs if x.type == 'RGBA'][0], b.inputs['Base Color'])
    geo = N.n('ShaderNodeNewGeometry')
    bt = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 1.1, 6.0, 0.62)
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.16
    N.link(bt.outputs['Factor'], bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    a1 = N.n('ShaderNodeAddShader', b.outputs[0], ew.outputs[0])
    N.link(a1.outputs[0], N.out.inputs['Surface'])
    return m


def plain_mat(name, colour, rough=0.85, bump=0.15, bscale=1.0, metal=0.0):
    m = L.new_mat(name)
    N = L.Nodes(m)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = colour
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if bump > 0:
        geo = N.n('ShaderNodeNewGeometry')
        bt = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, bscale, 6.0, 0.6)
        bn = N.n('ShaderNodeBump')
        bn.inputs['Strength'].default_value = bump
        N.link(bt.outputs['Factor'], bn.inputs['Height'])
        N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m
