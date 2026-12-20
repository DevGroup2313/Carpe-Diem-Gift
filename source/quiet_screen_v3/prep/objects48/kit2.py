"""Mesh and texture kit for the live 3D floating things, second version (20 December 2026).

What changed from the first (meshkit.py), after her word that the first ones looked "cartoonish and not realistic": each part
carries texture coordinates into one painted sheet per thing (the atlas: colour in red, green and blue, roughness in alpha),
painted here in numpy with the detail a real thing has (a petal's veins and blush, a leaf's veins, calcite's bands, gold
leaf's wear); the meshes are finer; each vertex keeps a tint, its ambient occlusion, a material and one more weight (how much
it sways, for plants; how much it glows, for lamps).

Record for the page: p int16 x4 (x, y, z, material), nr int8 x4 (normal, weight), cl uint8 x4 (tint, occlusion), uv uint16 x2,
ix uint16, tex (a WebP of the atlas, as a data address), mats (three vec4 per material), and the thing's anchors."""
import base64, io, math
import numpy as np
from PIL import Image

TAU = 2 * math.pi
RNG = np.random.default_rng(20261220)


class Part:
    def __init__(self, V, F, UV=None, C=None, mat=0, w=None):
        self.V = np.asarray(V, np.float64).reshape(-1, 3)
        self.F = np.asarray(F, np.int64).reshape(-1, 3)
        n = len(self.V)
        self.UV = np.zeros((n, 2)) if UV is None else np.asarray(UV, np.float64).reshape(n, 2)
        C = np.ones(3) if C is None else np.asarray(C, np.float64)
        self.C = np.repeat(C[None, :], n, 0) if C.ndim == 1 else C.reshape(n, 3)
        self.M = np.full(n, mat, np.int64) if np.isscalar(mat) else np.asarray(mat, np.int64)
        self.W = np.zeros(n) if w is None else (np.full(n, float(w)) if np.isscalar(w) else np.asarray(w, np.float64))
        self.flat_ = False

    def xf(self, R=None, t=(0, 0, 0), s=1.0):
        V = self.V * s
        if R is not None:
            V = V @ np.asarray(R).T
        self.V = V + np.asarray(t)
        return self

    def rect(self, r):
        """map this part's (0..1) texture coordinates into the atlas rectangle r = (x0, y0, x1, y1)"""
        x0, y0, x1, y1 = r
        self.UV = np.stack([x0 + self.UV[:, 0] * (x1 - x0), y0 + self.UV[:, 1] * (y1 - y0)], 1)
        return self

    def flat(self):
        idx = self.F.reshape(-1)
        self.V, self.C, self.M, self.W, self.UV = self.V[idx], self.C[idx], self.M[idx], self.W[idx], self.UV[idx]
        self.F = np.arange(len(idx)).reshape(-1, 3)
        self.flat_ = True
        return self


def rot_axis(ax, a):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def rot_x(a): return rot_axis((1, 0, 0), a)
def rot_y(a): return rot_axis((0, 1, 0), a)
def rot_z(a): return rot_axis((0, 0, 1), a)


def align(a, b):
    """the rotation that turns direction a onto direction b"""
    a = np.asarray(a, float) / np.linalg.norm(a); b = np.asarray(b, float) / np.linalg.norm(b)
    v = np.cross(a, b); s = np.linalg.norm(v); c = np.dot(a, b)
    if s < 1e-9:
        return np.eye(3) if c > 0 else rot_axis((1, 0, 0) if abs(a[0]) < 0.9 else (0, 1, 0), math.pi)
    return rot_axis(v / s, math.atan2(s, c))


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grid(nu, nv, fn, wrap_u=False):
    """a surface over (u, v); fn(U, V) -> X, Y, Z. Texture coordinates are (u, v) themselves (a wrapped u gets a seam column)"""
    us = np.linspace(0, 1, nu + (1 if wrap_u else 0)) if wrap_u else np.linspace(0, 1, nu)
    vs = np.linspace(0, 1, nv)
    U, Vv = np.meshgrid(us, vs, indexing="ij")
    X, Y, Z = fn(U % 1.0 if wrap_u else U, Vv)
    if wrap_u:      # the seam's two columns at exactly the same place
        X[-1], Y[-1], Z[-1] = X[0], Y[0], Z[0]
    P = np.stack([X, Y, Z], -1).reshape(-1, 3)
    n1 = len(us)
    F = []
    for i in range(n1 - 1):
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1
            F += [(a, b, c), (a, c, d)]
    return P, np.array(F), np.stack([U.reshape(-1), Vv.reshape(-1)], 1)


def lathe(prof, seg, fn=None):
    """revolve [(r, y), ...] about y; fn(phi, k, r, y) -> (r, y) may shape each point; texture u round, v along the profile"""
    prof = np.asarray(prof, float)
    n = len(prof)
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(prof[:, 0]), np.diff(prof[:, 1])))])
    L = L / max(L[-1], 1e-9)
    V, UV = [], []
    for i in range(seg + 1):
        ph = TAU * i / seg
        for k in range(n):
            r, y = prof[k]
            if fn:
                r, y = fn(ph % TAU, k, r, y)
            V.append((r * math.sin(ph), y, r * math.cos(ph)))
            UV.append((i / seg, L[k]))
    F = []
    for i in range(seg):
        for k in range(n - 1):
            a, b, c, d = i * n + k, (i + 1) * n + k, (i + 1) * n + k + 1, i * n + k + 1
            F += [(a, c, b), (a, d, c)]
    return np.array(V), np.array(F), np.array(UV)


def tube(path, radius, seg=10, cap=True):
    """a tube along a path; texture u along it (by length), v round it"""
    P = np.asarray(path, float)
    n = len(P)
    R = np.full(n, float(radius)) if np.isscalar(radius) else np.asarray(radius, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    up = np.array([0.0, 0.0, 1.0]) if abs(T[0][1]) > 0.9 else np.array([0.0, 1.0, 0.0])
    Nc = np.cross(T[0], up); Nc /= np.linalg.norm(Nc)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L /= max(L[-1], 1e-9)
    V, UV = [], []
    for i in range(n):
        Nc = Nc - T[i] * np.dot(Nc, T[i]); Nc /= np.linalg.norm(Nc) + 1e-12
        Bc = np.cross(T[i], Nc)
        for j in range(seg + 1):
            a = TAU * j / seg
            V.append(P[i] + R[i] * (math.cos(a) * Nc + math.sin(a) * Bc)); UV.append((L[i], j / seg))
    F = []
    s1 = seg + 1
    for i in range(n - 1):
        for j in range(seg):
            a, b, c, d = i * s1 + j, i * s1 + j + 1, (i + 1) * s1 + j + 1, (i + 1) * s1 + j
            F += [(a, b, c), (a, c, d)]
    if cap:
        for end, sgn in ((0, -1), (n - 1, 1)):
            ci = len(V); V.append(P[end]); UV.append((L[end], 0.5))
            for j in range(seg):
                a, b = end * s1 + j, end * s1 + j + 1
                F.append((ci, b, a) if sgn < 0 else (ci, a, b))
    return np.array(V), np.array(F), np.array(UV)


def normals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    l = np.linalg.norm(N, axis=1, keepdims=True)
    N = N / np.maximum(l, 1e-12)
    N[l[:, 0] < 1e-12] = (0.0, 1.0, 0.0)
    # vertices that share a place within one part (a seam) share their normal
    key = np.round(V * 1e5).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    acc = np.zeros((inv.max() + 1, 3))
    np.add.at(acc, inv, N)
    acc /= np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)
    return acc[inv]


def ambient(V, F, N, rays=48, dist=0.3, strength=0.9, seed=7):
    import bpy  # noqa: F401
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in F], epsilon=0.0)
    rng = np.random.default_rng(seed)
    u1, u2 = rng.random(rays), rng.random(rays)
    r = np.sqrt(u1); th = TAU * u2
    local = np.stack([r * np.cos(th), r * np.sin(th), np.sqrt(np.maximum(0, 1 - u1))], -1)
    out = np.ones(len(V))
    for i in range(len(V)):
        best = 0.0
        for side in (1, -1):
            n = N[i] * side
            a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
            t = np.cross(n, a); t /= np.linalg.norm(t); b = np.cross(n, t)
            D = local[:, 0:1] * t + local[:, 1:2] * b + local[:, 2:3] * n
            o = V[i] + n * 2e-4
            hit = 0
            for d in D:
                loc, _, _, _ = tree.ray_cast(Vector(o), Vector(d), dist)
                if loc is not None:
                    hit += 1
            best = max(best, 1.0 - hit / rays)
        out[i] = best
    return 1.0 - strength * (1.0 - out)


# ---------------------------------------------------------------- painting the atlas
class Atlas:
    """an RGBA float picture (colour 0..1 in sRGB, roughness in alpha), painted region by region"""
    def __init__(self, size=1024):
        self.S = size
        self.A = np.zeros((size, size, 4))
        self.A[..., 3] = 0.6

    def region(self, r):
        x0, y0, x1, y1 = r
        S = self.S
        X0, Y0, X1, Y1 = int(round(x0 * S)), int(round(y0 * S)), int(round(x1 * S)), int(round(y1 * S))
        h, w = Y1 - Y0, X1 - X0
        v, u = np.meshgrid((np.arange(h) + 0.5) / h, (np.arange(w) + 0.5) / w, indexing="ij")
        return (X0, Y0, X1, Y1), u, v

    def paint(self, r, fn):
        (X0, Y0, X1, Y1), u, v = self.region(r)
        rgb, rough = fn(u, v)
        self.A[Y0:Y1, X0:X1, :3] = np.clip(rgb, 0, 1)
        self.A[Y0:Y1, X0:X1, 3] = np.clip(rough, 0, 1)

    def webp(self, q=88):
        a = np.clip(self.A * 255 + 0.5, 0, 255).astype(np.uint8)
        im = Image.fromarray(a, "RGBA")
        b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6, alpha_quality=90)
        return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode(), len(b.getvalue()), im


def vnoise(u, v, fu, fv, seed=0, octaves=4, gain=0.5):
    """smooth value noise over the picture (tileable along u when fu is whole)"""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(u); amp = 1.0; tot = 0.0
    for o in range(octaves):
        nu, nv = int(fu * 2 ** o) + 1, int(fv * 2 ** o) + 1
        G = rng.random((nv + 1, nu + 1))
        G[:, -1] = G[:, 0]
        x = u * (nu); y = v * (nv)
        x0 = np.floor(x).astype(int) % nu; y0 = np.clip(np.floor(y).astype(int), 0, nv - 1)
        fx = x - np.floor(x); fy = y - np.floor(y)
        sx = fx * fx * (3 - 2 * fx); sy = fy * fy * (3 - 2 * fy)
        a = G[y0, x0]; b = G[y0, x0 + 1]; c = G[y0 + 1, x0]; d = G[y0 + 1, x0 + 1]
        out += amp * (a * (1 - sx) * (1 - sy) + b * sx * (1 - sy) + c * (1 - sx) * sy + d * sx * sy)
        tot += amp; amp *= gain
    return out / tot


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lerp(a, b, t):
    t = np.asarray(t, float)
    return np.asarray(a, float) * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]


# ---------------------------------------------------------------- the record
def b64(a):
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def export(parts, meta, atlas=None, ao=(48, 0.3, 0.9), tex_q=88):
    Vs, Fs, Cs, Ms, Ws, Us, Ns = [], [], [], [], [], [], []
    off = 0
    for p in parts:
        Vs.append(p.V); Fs.append(p.F + off); Cs.append(p.C); Ms.append(p.M); Ws.append(p.W); Us.append(p.UV)
        if p.flat_:
            fn = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]])
            fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
            N = np.zeros_like(p.V); N[p.F[:, 0]] = fn; N[p.F[:, 1]] = fn; N[p.F[:, 2]] = fn
            Ns.append(N)
        else:
            Ns.append(normals(p.V, p.F))
        off += len(p.V)
    V, F, C, M, W, UV, N = map(np.concatenate, (Vs, Fs, Cs, Ms, Ws, Us, Ns))
    noao = np.concatenate([np.full(len(p.V), bool(getattr(p, "noao", False))) for p in parts])
    R = float(meta.get("normR") or np.max(np.sqrt(V[:, 0] ** 2 + V[:, 2] ** 2)))
    V = V / R
    meta = dict(meta); meta["scale_from"] = round(R, 5)
    an = {}
    for k, v in (meta.get("anch") or {}).items():
        if k.endswith("c"):
            an[k] = v
        elif v and isinstance(v[0], (list, tuple)):
            an[k] = [[x / R for x in q[:4]] + list(q[4:]) for q in v]
        else:
            an[k] = [x / R for x in v[:3]] + list(v[3:])
    meta["anch"] = an
    A = ambient(V, F, N, rays=ao[0], dist=ao[1], strength=ao[2]) if ao and ao[0] else np.ones(len(V))
    A[noao] = 1.0
    lo, hi = V.min(0), V.max(0)
    c, h = (lo + hi) / 2, np.maximum((hi - lo) / 2, 1e-6) * 1.0001
    Q = np.round((V - c) / h * 32767).astype(np.int16)
    P4 = np.concatenate([Q, M[:, None].astype(np.int16)], 1).astype("<i2")
    N4 = np.concatenate([np.round(N * 127), np.round(np.clip(W, 0, 1) * 127)[:, None]], 1).astype(np.int8)
    C8 = np.concatenate([np.round(np.clip(C, 0, 1) * 255), np.round(np.clip(A, 0, 1) * 255)[:, None]], 1).astype(np.uint8)
    T2 = np.round(np.clip(UV, 0, 1) * 65535).astype("<u2")
    assert len(V) < 65536, len(V)
    rec = dict(meta)
    rec.update({"n": int(len(V)), "t": int(len(F)), "c": [round(float(x), 6) for x in c], "h": [round(float(x), 6) for x in h],
                "bb": [round(float(x), 4) for x in list(lo) + list(hi)],
                "p": b64(P4), "nr": b64(N4), "cl": b64(C8), "uv": b64(T2), "ix": b64(F.astype("<u2"))})
    if atlas is not None:
        url, nb, im = atlas.webp(tex_q)
        rec["tex"] = url
        rec["texb"] = nb
    return rec
