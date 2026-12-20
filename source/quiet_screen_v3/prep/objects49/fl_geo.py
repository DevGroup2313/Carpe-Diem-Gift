"""Geometry for the path-traced flowers (Blender 4.5, numpy): petals, tubes, lathes, pads. Everything in metres, z up, the
water at z = 0. Each maker returns (V, F, UV, extra) with V (n,3), F (m,4) quads (or tris repeated), UV (n,2)."""
import math
import numpy as np

TAU = 2 * math.pi


def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


class Wob:
    """smooth random wobble over (u, v): a few sines of random direction and phase"""
    def __init__(self, rng, n=6, fmin=1.0, fmax=4.0):
        self.k = [(rng.uniform(fmin, fmax), rng.uniform(0, TAU), rng.uniform(0, TAU), rng.uniform(0.5, 1.0)) for _ in range(n)]
        s = sum(a for *_, a in self.k)
        self.k = [(f, d, p, a / s) for f, d, p, a in self.k]

    def __call__(self, u, v):
        out = np.zeros_like(np.asarray(u, float))
        for f, d, p, a in self.k:
            out += a * np.sin(f * (np.cos(d) * u + np.sin(d) * v) * math.pi + p)
        return out


def grid_faces(nv, nu, flip=False):
    """quads of a (nv+1) x (nu+1) grid of points, numbered row by row"""
    F = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; b = a + 1; c = a + nu + 2; d = a + nu + 1
            F.append((a, d, c, b) if flip else (a, b, c, d))
    return np.array(F, np.int64)


def width_profile(kind, v):
    """half width (0..1) along a petal (v: 0 at its base, 1 at its tip)"""
    v = np.clip(v, 0, 1)
    if kind == "lotus":          # broad, obovate-elliptic, a blunt tip with a small point
        w = ((v + 0.035) / 1.035) ** 0.55 * (1 - v) ** 0.40
    elif kind == "lily":         # the water lily's: narrower, elliptic to lanceolate, a pointed tip
        w = ((v + 0.05) / 1.05) ** 0.62 * (1 - v) ** 0.62
    elif kind == "sepal":
        w = ((v + 0.06) / 1.06) ** 0.55 * (1 - v) ** 0.70
    elif kind == "bud":
        w = ((v + 0.05) / 1.05) ** 0.50 * (1 - v) ** 0.55
    elif kind == "round":        # a dahlia's ray: widest near its end, the end rounded
        w = ((v + 0.06) / 1.06) ** 0.50 * np.sqrt(np.clip(1 - v ** 3, 0, 1))
    else:
        w = ((v + 0.04) / 1.04) ** 0.6 * (1 - v) ** 0.5
    vv = np.linspace(0, 1, 401)
    if kind == "lotus":
        m = (((vv + 0.035) / 1.035) ** 0.55 * (1 - vv) ** 0.40).max()
    elif kind == "lily":
        m = (((vv + 0.05) / 1.05) ** 0.62 * (1 - vv) ** 0.62).max()
    elif kind == "sepal":
        m = (((vv + 0.06) / 1.06) ** 0.55 * (1 - vv) ** 0.70).max()
    elif kind == "bud":
        m = (((vv + 0.05) / 1.05) ** 0.50 * (1 - vv) ** 0.55).max()
    elif kind == "round":
        m = (((vv + 0.06) / 1.06) ** 0.50 * np.sqrt(np.clip(1 - vv ** 3, 0, 1))).max()
    else:
        m = (((vv + 0.04) / 1.04) ** 0.6 * (1 - vv) ** 0.5).max()
    return w / m


def petal(L, W, kind="lotus", nu=22, nv=44, cup=0.5, cup_base=0.25, bend=(0.25, 0.25), tipcurl=0.0, rib=0.06, keel=0.0,
          wave=0.0, wave_n=3.0, wob=0.0, rng=None, edge_curl=0.0, twist=0.0, asym=0.0):
    """one petal, lying along +y from its base at the origin, its inner face (the face toward the flower's heart) toward +z.
    cup: how deep it is across (as a part of its half width) at its widest; bend: its curve along its length (radians over
    its length, linear and quadratic parts); tipcurl: the tip's own curl (radians, + inward); rib: the midrib's groove;
    wave: the edge's waviness; wob: a random unevenness of the whole (as a part of its width)."""
    rng = rng or np.random.default_rng(0)
    u = np.linspace(-1, 1, nu + 1); v = np.linspace(0, 1, nv + 1) ** 1.15
    U, Vv = np.meshgrid(u, v)
    hw = 0.5 * W * width_profile(kind, Vv) * (1 + asym * U * ss(0.1, 0.8, Vv))
    X = U * hw
    cupk = cup_base + (cup - cup_base) * ss(0.0, 0.55, Vv)
    Zc = cupk * hw * (U ** 2 - 0.33)
    Zc -= rib * hw * np.exp(-(U / 0.11) ** 2) * ss(0.0, 0.25, Vv) * (1 - 0.6 * ss(0.7, 1.0, Vv))
    Zc += keel * hw * np.exp(-(U / 0.08) ** 2)
    ph = rng.uniform(0, TAU)
    Zc += wave * hw * np.sin(wave_n * math.pi * Vv + ph + 1.7 * U) * np.abs(U) ** 2.2 * ss(0.2, 0.6, Vv)
    Zc += edge_curl * hw * np.abs(U) ** 4 * ss(0.3, 0.9, Vv)
    if wob > 0:
        wb = Wob(rng, 7, 0.6, 2.6)
        Zc += wob * W * wb(U * 0.8, Vv * 1.6) * ss(0.0, 0.3, Vv)
        X += 0.35 * wob * W * Wob(rng, 4, 0.5, 1.8)(U, Vv) * np.abs(U)
    vc = Vv[:, 0]
    th = bend[0] * vc + bend[1] * vc ** 2 + tipcurl * ss(0.72, 1.0, vc)
    ds = np.diff(vc) * L
    cy = np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * ds)])
    cz = np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * ds)])
    Y = cy[:, None] - np.sin(th)[:, None] * Zc
    Z = cz[:, None] + np.cos(th)[:, None] * Zc
    if twist:
        a = twist * ss(0.2, 1.0, Vv)
        X, Z = X * np.cos(a) - (Z - cz[:, None]) * np.sin(a), X * np.sin(a) + (Z - cz[:, None]) * np.cos(a) + cz[:, None]
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    UV = np.stack([(U + 1) / 2, Vv], -1).reshape(-1, 2)
    F = grid_faces(nv, nu)
    return V, F, UV


def place(V, base, az, open_ang, roll=0.0):
    """a petal made by petal() set on the flower: its base at `base`, along the azimuth az (radians), opened open_ang from
    the upright (0 upright, pi/2 lying flat), its inner face toward the flower's axis; rolled about its own length by roll"""
    r = np.array([math.cos(az), math.sin(az), 0.0]); t = np.array([-math.sin(az), math.cos(az), 0.0]); z = np.array([0, 0, 1.0])
    d = math.sin(open_ang) * r + math.cos(open_ang) * z          # along the petal
    n = -math.cos(open_ang) * r + math.sin(open_ang) * z         # its inner face
    if roll:
        c, s = math.cos(roll), math.sin(roll); t, n = c * t + s * n, -s * t + c * n
    return base + V[:, :1] * t + V[:, 1:2] * d + V[:, 2:3] * n


def tube(path, radius, seg=8, cap=False):
    """a tube along a path (k,3) with radius (k,) or a number; UV: u round, v along"""
    path = np.asarray(path, float); k = len(path)
    rad = np.broadcast_to(np.asarray(radius, float), (k,))
    T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    ref = np.array([0, 0, 1.0]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
    Nn = np.cross(T[0], ref); Nn /= np.linalg.norm(Nn)
    rings = []; UV = []
    for i in range(k):
        if i > 0:                                  # parallel transport
            b = np.cross(T[i - 1], T[i]); s = np.linalg.norm(b)
            if s > 1e-8:
                b /= s; a = math.asin(min(1.0, s))
                Nn = Nn * math.cos(a) + np.cross(b, Nn) * math.sin(a) + b * np.dot(b, Nn) * (1 - math.cos(a))
        B = np.cross(T[i], Nn)
        for j in range(seg + 1):
            ang = TAU * j / seg
            rings.append(path[i] + rad[i] * (math.cos(ang) * Nn + math.sin(ang) * B)); UV.append((j / seg, i / max(1, k - 1)))
    V = np.array(rings); F = grid_faces(k - 1, seg)
    return V, F, np.array(UV)


def lathe(prof_r, prof_z, seg=48, u0=0.0):
    """a surface of revolution about z: prof_r, prof_z (k,) from its bottom up"""
    k = len(prof_r); V = []; UV = []
    for i in range(k):
        for j in range(seg + 1):
            a = TAU * j / seg + u0
            V.append((prof_r[i] * math.cos(a), prof_r[i] * math.sin(a), prof_z[i])); UV.append((j / seg, i / (k - 1)))
    return np.array(V), grid_faces(k - 1, seg, flip=True), np.array(UV)


def pad(R, slit=0.30, rng=None, na=140, nr=22, lift=0.0012, rim_up=0.004, dish=0.0, wavy=0.010):
    """a round pad (a water lily's) with its slit, lying on the water: the slit's half angle `slit` (radians), centred on +x;
    its rim turned up a little; UV is (angle around / tau, radius / R) so the shader can draw its veins"""
    rng = rng or np.random.default_rng(1)
    wb = Wob(rng, 5, 1.0, 3.0); ph = rng.uniform(0, TAU, 4)
    a = slit + (TAU - 2 * slit) * np.linspace(0, 1, na + 1)
    f = np.linspace(0, 1, nr + 1) ** 0.85
    A, Fr = np.meshgrid(a, f)
    rr = R * Fr * (1 + wavy * np.sin(A * 5 + ph[0]) + 0.6 * wavy * np.sin(A * 11 + ph[1]))
    lobe = 1 - 0.06 * np.exp(-((A - slit) / 0.22) ** 2) - 0.06 * np.exp(-((TAU - slit - A) / 0.22) ** 2)
    rr = rr * lobe
    X, Y = rr * np.cos(A), rr * np.sin(A)
    Z = lift + rim_up * Fr ** 9 * (0.6 + 0.4 * np.sin(A * 3 + ph[2])) - dish * (1 - Fr ** 2) + 0.0010 * wb(X / R, Y / R) * Fr ** 2
    # the two lobes by the slit rise a little more
    Z += 0.003 * (np.exp(-((A - slit) / 0.35) ** 2) + np.exp(-((TAU - slit - A) / 0.35) ** 2)) * Fr ** 3
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    UV = np.stack([(A - slit) / (TAU - 2 * slit), Fr], -1).reshape(-1, 2)
    F = grid_faces(nr, na, flip=True)                 # its upper face up
    return V, F, UV


def rotz(V, a, c=(0, 0, 0)):
    c = np.asarray(c, float); ca, sa = math.cos(a), math.sin(a); P = V - c
    return np.stack([P[:, 0] * ca - P[:, 1] * sa, P[:, 0] * sa + P[:, 1] * ca, P[:, 2]], -1) + c


def rot_axis(V, axis, ang, c=(0, 0, 0)):
    axis = np.asarray(axis, float); axis = axis / np.linalg.norm(axis); c = np.asarray(c, float); P = V - c
    cs, sn = math.cos(ang), math.sin(ang)
    return P * cs + np.cross(axis, P) * sn + np.outer(P @ axis, axis) * (1 - cs) + c


def sphere(r, nu=16, nv=10, c=(0, 0, 0), sx=1.0, sy=1.0, sz=1.0):
    th = np.linspace(0, math.pi, nv + 1); ph = np.linspace(0, TAU, nu + 1)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    X = r * sx * np.sin(TH) * np.cos(PH); Y = r * sy * np.sin(TH) * np.sin(PH); Z = -r * sz * np.cos(TH)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3) + np.asarray(c, float)
    UV = np.stack([PH / TAU, TH / math.pi], -1).reshape(-1, 2)
    return V, grid_faces(nv, nu, flip=True), UV
