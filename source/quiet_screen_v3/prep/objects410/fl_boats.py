"""The Quiet Screen's boats, made anew (21 December 2026), as the flowers were: path traced (Blender's Cycles), each an original model.
Her choices (20 December 2026): the Minoan ship for the Minoan town ("I want the recommended option of the Minoan lily as well as the
Minoan ship added as options"), the reed boat as one of Babylon's three ("I want to see all three"), and the white sailing ship for
Numenor. The first models (fl_render.py, before) were too coarse: the oars hung below the hull like legs, the reed boat was one smooth
roll with lines drawn on it, the white ship looked like a toy. Here:
  the Minoan ship   a planked hull, painted, with a frieze of running spirals along its upper strake (boat_tex.py); its stern sweeping
                    up into a curled post, a low spur at its bow; a cabin of posts and hide panels at the stern; one mast with a linen
                    sail strengthened by a grid of bands, its yard and boom, stays, shrouds and garlands; oars resting on the water and
                    two steering oars; by Night lanterns at stern and bow and a light in the cabin
  the reed boat     three bundles of single reeds (each reed its own stalk, a little twisted in the bundle, its colour its own), bound
                    every centimetre or so with cord wound three times round and pinching the reeds in; both ends drawn up into horns
                    that curl back, their tips fanned out; pitch (bitumen) on the reeds at the water; a reed mat inside, a punting
                    pole and a jar; by Night a clay lamp
  the white ship    a planked white hull with a gilded wale and rail, a raised stern with its cabin and windows, a high prow ending
                    in a gilded scroll, a bowsprit; two masts, each with a course and a topsail, and a jib, in white linen with its
                    seams; shrouds and stays; a pennant; by Night a lantern at the stern and at the bow and the cabin's windows lit
Used by fl_render.py: K is fl_render itself (its Acc and point), set there before the boats are built."""
import math, os
import numpy as np
import bpy
from mathutils import Matrix
import fl_geo as G
import fl_mat as M

K = None
TEX = next((d for d in (os.path.join(os.path.dirname(os.path.abspath(__file__)), n) for n in ("btex", "textures")) if os.path.isdir(d)), "btex")


def ss(a, b, x):
    return G.ss(a, b, x)


# ---------------------------------------------------------------- shapes shared by the boats
class Hull:
    """a hull lofted along x (t = 0 at the stern, x = -L/2; t = 1 at the bow): its half beam b(t) at the sheer, sheer zs(t), keel zk(t);
    each section a quarter superellipse on each side (e: its fullness), flaring out a little toward the top.
    UV: u = t, v = the share of the girth from the keel (0) to the sheer (1), on either side."""
    def __init__(self, L, b, zs, zk, e=2.4, flare=0.10, th=0.0016):
        self.L, self.b, self.zs, self.zk, self.e, self.flare, self.th = L, b, zs, zk, e, flare, th

    def section(self, T, h, inner=False):
        """the point of each section at height share h (0 keel .. 1 sheer) on the +y side"""
        B = self.b(T) - (self.th if inner else 0.0)
        B = np.maximum(B, 0.0)
        c = np.clip(1 - h, 0, 1) ** (self.e / 2.0)
        s = np.sqrt(np.clip(1 - c * c, 0, 1)) ** (2.0 / self.e)
        return B * s * (1 + self.flare * h * h) / (1 + self.flare)

    def mesh(self, n=140, m=26, inner=False, hmin=0.0):
        t = np.linspace(0, 1, n + 1)
        h = hmin + (1 - hmin) * np.linspace(0, 1, m + 1) ** 1.0
        T, H = np.meshgrid(t, np.concatenate([h[::-1], h[1:]]), indexing="ij")
        sgn = np.concatenate([-np.ones(m + 1), np.ones(m)])[None, :]
        Y = sgn * self.section(T, H, inner)
        ZS, ZK = self.zs(T), self.zk(T)
        Z = ZK + (ZS - ZK) * H
        X = (T - 0.5) * self.L
        P = np.stack([X, Y, Z], -1)
        seg = np.linalg.norm(np.diff(P, axis=1), axis=2)
        cum = np.concatenate([np.zeros((n + 1, 1)), np.cumsum(seg, 1)], 1)
        mid = cum[:, m:m + 1]; tot = cum[:, -1:]
        v = np.where(np.arange(2 * m + 1)[None, :] < m, (mid - cum) / np.maximum(mid, 1e-9), (cum - mid) / np.maximum(tot - mid, 1e-9))
        if hmin > 0:
            v = hmin + (1 - hmin) * v
        V = P.reshape(-1, 3); UV = np.stack([T, v], -1).reshape(-1, 2)
        return V, G.grid_faces(n, 2 * m, flip=not inner), UV

    def at(self, T, h, side=1, inner=False):
        T = np.asarray(T, float); h = np.asarray(h, float)
        return np.stack([(T - 0.5) * self.L, side * self.section(T, h, inner), self.zk(T) + (self.zs(T) - self.zk(T)) * h], -1)

    def deck(self, zd, t0, t1, n=90, m=10):
        """a deck at zd(t) between the inner skins"""
        t = np.linspace(t0, t1, n + 1); u = np.linspace(-1, 1, m + 1)
        T, U = np.meshgrid(t, u, indexing="ij")
        ZS, ZK = self.zs(T), self.zk(T)
        hd = np.clip((zd(T) - ZK) / np.maximum(ZS - ZK, 1e-6), 0, 1)
        W = self.section(T, hd, inner=True)
        V = np.stack([(T - 0.5) * self.L, U * W, zd(T) + 0.0006 * (1 - U * U)], -1).reshape(-1, 3)
        return V, G.grid_faces(n, m), np.stack([T, (U + 1) / 2], -1).reshape(-1, 2)

    def rail(self, t0=0.0, t1=1.0, n=160, h=1.0, side=1, out=0.0, dz=0.0):
        t = np.linspace(t0, t1, n + 1)
        p = self.at(t, np.full_like(t, h), side)
        p[:, 1] += side * out; p[:, 2] += dz
        return p

    def transom(self, t=0.0, m=14, k=10):
        """closes the hull's end at t (a flat stern): a grid from the keel to the sheer, across"""
        hh = np.linspace(0, 1, k + 1); u = np.linspace(-1, 1, m + 1)
        Hh, U = np.meshgrid(hh, u, indexing="ij")
        T = np.full_like(Hh, t)
        W = self.section(T, Hh)
        V = np.stack([(T - 0.5) * self.L - 0.0002, U * W, self.zk(T) + (self.zs(T) - self.zk(T)) * Hh], -1).reshape(-1, 3)
        return V, G.grid_faces(k, m), np.stack([U * 0 + 0.0, Hh], -1).reshape(-1, 2)


def clothoid(p0, ang0, length, turn, n=60, power=1.4):
    """a curve from p0 (x, z) starting at angle ang0 (radians, from +x toward +z), turning by `turn` over its length, the turning
    growing along it (power); returns (n, 2) points"""
    s = np.linspace(0, 1, n)
    th = ang0 + turn * s ** power
    ds = length / (n - 1)
    x = p0[0] + np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * ds)])
    z = p0[1] + np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * ds)])
    return np.stack([x, z], -1)


def frames(path):
    """frames along a path that stays near the x-z plane: N across it (toward +y), B up from it"""
    T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    y = np.array([0, 1.0, 0])
    N = y[None, :] - (T @ y)[:, None] * T; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    B = np.cross(T, N)
    return T, N, B


def ribbon(path, width, up, twist=None):
    """a flat strip along a path, `width` wide (k,) across `up` (k,3); UV: x across, y along"""
    k = len(path); w = np.broadcast_to(np.asarray(width, float), (k,))
    V = np.concatenate([path - up * w[:, None] / 2, path + up * w[:, None] / 2], 0)
    V = np.stack([path - up * w[:, None] / 2, path + up * w[:, None] / 2], 1).reshape(-1, 3)
    UV = np.stack([np.tile([0.0, 1.0], k), np.repeat(np.linspace(0, 1, k), 2)], -1)
    return V, G.grid_faces(k - 1, 1), UV


def sail(w, h, billow, rng, n=26, m=22, droop=0.0, wob=0.10):
    """a square sail hanging from its yard (top at z = 0), filled by the wind toward +x; it lies across y; UV x across, y down"""
    u = np.linspace(-1, 1, n + 1); v = np.linspace(0, 1, m + 1)
    U, Vv = np.meshgrid(u, v)
    Y = U * w / 2 * (1 - 0.05 * Vv)
    Z = -Vv * h + droop * U * U
    X = billow * (1 - U * U) ** 0.9 * np.sin(np.pi * np.clip(Vv * 0.9 + 0.05, 0, 1)) + wob * billow * G.Wob(rng, 4, 1.0, 3.0)(U, Vv)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); UV = np.stack([(U + 1) / 2, Vv], -1).reshape(-1, 2)
    return V, G.grid_faces(m, n, flip=True), UV, (X, Y, Z)


def tri_sail(head, tack, clew, billow, n=20):
    """a triangular sail (a jib) between head, tack and clew, filled a little toward its side"""
    head, tack, clew = (np.asarray(p, float) for p in (head, tack, clew))
    nrm = np.cross(tack - head, clew - head); nrm /= np.linalg.norm(nrm)
    P = []; UV = []
    for i in range(n + 1):
        a = i / n
        for j in range(n + 1):
            b = j / n
            p = head + a * (tack - head) + a * b * (clew - tack)
            f = math.sin(math.pi * a) * math.sin(math.pi * min(1.0, b + 0.001)) * (1 - 0.3 * a)
            P.append(p + nrm * billow * f); UV.append((b, a))
    return np.array(P), G.grid_faces(n, n), np.array(UV)


def lantern(gl, fr, pos, r=0.0055, h=0.011, hang=0.0):
    """a lantern: its glass and its frame (bronze), standing at pos (or hanging `hang` below it)"""
    x, y, z = pos; z = z - hang - h
    V, F, UV = G.lathe(np.array([0.0, r * 0.75, r, r * 0.95, r * 0.7, 0.0]), z + np.array([0, 0.0008, 0.003, h - 0.003, h - 0.0008, h]), seg=14)
    gl.add(V + np.array([x, y, 0]), F, UV)
    V, F, UV = G.lathe(np.array([0.0, r * 0.55, r * 1.08, r * 0.30, 0.0]), z + h + np.array([0, 0.0, 0.0014, 0.0036, 0.0046]), seg=14)
    fr.add(V + np.array([x, y, 0]), F, UV)
    V, F, UV = G.lathe(np.array([0.0, r * 1.05, r * 0.8, 0.0]), z + np.array([-0.0012, -0.0006, 0.0, 0.0]), seg=14)
    fr.add(V + np.array([x, y, 0]), F, UV)
    if hang > 0:
        V, F, UV = G.tube(np.array([[x, y, z + h + 0.0046], [x, y, pos[2]]]), 0.0004, seg=5); fr.add(V, F, UV)


def finish(objs, yaw):
    for o in objs.values():
        if o is None:
            continue
        o.rotation_euler = (0, 0, yaw)
    bpy.context.view_layer.update()
    for o in objs.values():
        if o is None:
            continue
        me = o.data; mw = o.matrix_world.copy()
        me.transform(mw); o.matrix_world = Matrix.Identity(4)
    return objs


def rot(p, yaw):
    return G.rotz(np.atleast_2d(np.asarray(p, float)), yaw)[0]


# ---------------------------------------------------------------- materials
def _tc(t):
    tc = t.n("ShaderNodeTexCoord"); sp = t.n("ShaderNodeSeparateXYZ"); t.ln(tc.outputs["Object"], sp.inputs[0])
    return tc, sp


def image(t, name, vec, interp="Cubic", ext="REPEAT"):
    im = t.n("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
    im.interpolation = interp; im.extension = ext; t.ln(vec, im.inputs["Vector"])
    return im


def combine(t, x, y, z=0.0):
    c = t.n("ShaderNodeCombineXYZ"); t.put(c.inputs["X"], x); t.put(c.inputs["Y"], y); t.put(c.inputs["Z"], z)
    return c.outputs[0]


def planked(name, look, L, bands, strakes=9, plank=0.05, frieze=None, wood=(0.46, 0.32, 0.20), rough=0.55, wear=0.25,
            grime=(0.20, 0.22, 0.14), clinker=0.5, coat=0.0, lines_k=0.55):
    """a planked, painted hull: bands of paint by the girth (UV y: 0 keel, 1 sheer); the strakes' seams and the planks' butts, staggered;
    the grain of the wood under the paint; the paint worn where it is rubbed; dark and green at the water.
    frieze: (v0, v1, picture, repeats) a painted band from its picture"""
    t = M.NT(name)
    u, v, _ = t.uv()
    tc, pos = _tc(t)
    col = t.ramp(v, bands, interp="CONSTANT")
    if frieze:
        v0, v1, pic, reps = frieze
        fy = t.math("DIVIDE", t.math("SUBTRACT", v, v0), v1 - v0)
        img = image(t, pic, combine(t, t.math("MULTIPLY", u, reps), t.math("SUBTRACT", 1.0, fy)))
        inb = t.math("MULTIPLY", t.math("GREATER_THAN", v, v0), t.math("LESS_THAN", v, v1))
        col = t.mix(inb, col, img.outputs["Color"])
    sv = t.math("MULTIPLY", v, strakes); fr = t.math("FRACT", sv); idx = t.math("FLOOR", sv)
    seam = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.maprange(fr, 0.0, 0.08), t.maprange(fr, 1.0, 0.93)))
    bu = t.math("FRACT", t.math("ADD", t.math("MULTIPLY", u, L / plank), t.math("MULTIPLY", idx, 0.37)))
    butt = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.maprange(bu, 0.0, 0.012), t.maprange(bu, 1.0, 0.988)))
    lines = t.math("MAXIMUM", seam, butt)
    # the grain, along the planks
    mp = t.n("ShaderNodeMapping"); t.ln(tc.outputs["Object"], mp.inputs["Vector"]); mp.inputs["Scale"].default_value = (1.0, 22.0, 22.0)
    gr = t.n("ShaderNodeTexNoise"); gr.inputs["Scale"].default_value = 160.0; gr.inputs["Detail"].default_value = 8.0
    gr.inputs["Roughness"].default_value = 0.6; t.ln(mp.outputs[0], gr.inputs["Vector"])
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90.0; nz.inputs["Detail"].default_value = 6.0
    t.ln(tc.outputs["Object"], nz.inputs["Vector"])
    # worn paint: wood shows where the noise is high, more at the seams
    wmask = t.maprange(t.math("ADD", nz.outputs["Fac"], t.math("MULTIPLY", lines, 0.18)), 0.72 - wear * 0.2, 0.80 - wear * 0.2)
    woodc = t.mix(1.0, M.lin(wood), M._grey(t, t.math("ADD", 0.75, t.math("MULTIPLY", gr.outputs["Fac"], 0.5))), "MULTIPLY")
    col = t.mix(t.math("MULTIPLY", wmask, wear), col, woodc)
    col = t.mix(1.0, col, M._grey(t, t.math("ADD", 0.90, t.math("MULTIPLY", gr.outputs["Fac"], 0.16))), "MULTIPLY")
    col = t.mix(t.math("MULTIPLY", lines, lines_k), col, M.lin((0.10, 0.07, 0.05)))
    # at the water: darker and a little green, ragged
    gz = t.maprange(t.math("ADD", pos.outputs["Z"], t.math("MULTIPLY", t.math("SUBTRACT", nz.outputs["Fac"], 0.5), 0.003)), 0.005, -0.001)
    col = t.mix(t.math("MULTIPLY", gz, 0.65), col, M.lin(grime))
    # relief: each strake overlapping the one below (clinker) or flush (carvel), the seams sunk, the grain
    h = t.math("ADD", t.math("MULTIPLY", fr, clinker), t.math("MULTIPLY", lines, -0.8))
    h = t.math("ADD", h, t.math("MULTIPLY", gr.outputs["Fac"], 0.25))
    b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.6; b.inputs["Distance"].default_value = 0.00035; t.ln(h, b.inputs["Height"])
    r = t.math("ADD", rough, t.math("MULTIPLY", wmask, 0.2))
    return t.done(t.principled(col, r, 0.4, 0.0, normal=b.outputs["Normal"], coat=coat, coat_rough=0.25))


def wood_mat(name, col, rough=0.55, scale=(1.0, 18.0, 18.0), k=0.35, metal=False):
    t = M.NT(name)
    tc, pos = _tc(t)
    mp = t.n("ShaderNodeMapping"); t.ln(tc.outputs["Object"], mp.inputs["Vector"]); mp.inputs["Scale"].default_value = scale
    gr = t.n("ShaderNodeTexNoise"); gr.inputs["Scale"].default_value = 200.0; gr.inputs["Detail"].default_value = 8.0; t.ln(mp.outputs[0], gr.inputs["Vector"])
    c = t.mix(1.0, M.lin(col), M._grey(t, t.math("ADD", 1 - k / 2, t.math("MULTIPLY", gr.outputs["Fac"], k))), "MULTIPLY")
    b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.25; b.inputs["Distance"].default_value = 0.0002; t.ln(gr.outputs["Fac"], b.inputs["Height"])
    pb = t.principled(c, rough, 0.45, normal=b.outputs["Normal"])
    if metal:
        for nd in t.N:
            if nd.type == "BSDF_PRINCIPLED":
                nd.inputs["Metallic"].default_value = 1.0
    return t.done(pb)


def gold_mat(name, col=(0.88, 0.70, 0.36), rough=0.28):
    t = M.NT(name)
    tc, pos = _tc(t)
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 500.0; nz.inputs["Detail"].default_value = 4.0; t.ln(tc.outputs["Object"], nz.inputs["Vector"])
    c = t.mix(1.0, M.lin(col), M._grey(t, t.math("ADD", 0.85, t.math("MULTIPLY", nz.outputs["Fac"], 0.3))), "MULTIPLY")
    pb = t.principled(c, t.math("ADD", rough, t.math("MULTIPLY", nz.outputs["Fac"], 0.15)), 0.5)
    for nd in t.N:
        if nd.type == "BSDF_PRINCIPLED":
            nd.inputs["Metallic"].default_value = 1.0
    return t.done(pb)


def linen(name, look, col=(0.92, 0.89, 0.80), grid=None, seams=8, trans=0.42, glow=None, band=(0.70, 0.58, 0.42), edge=True):
    """sailcloth: linen woven, the light through it; its seams (vertical panels) or a grid of strengthening bands; its edges roped"""
    t = M.NT(name)
    u, v, _ = t.uv()
    tc, pos = _tc(t)
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0; nz.inputs["Detail"].default_value = 5.0; t.ln(tc.outputs["Object"], nz.inputs["Vector"])
    c = t.mix(1.0, M.lin(col), M._grey(t, t.math("ADD", 0.93, t.math("MULTIPLY", nz.outputs["Fac"], 0.12))), "MULTIPLY")
    if grid:
        gu, gv, gw = grid
        a = t.math("FRACT", t.math("MULTIPLY", u, gu)); bb = t.math("FRACT", t.math("MULTIPLY", v, gv))
        la = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.maprange(a, 0.0, gw), t.maprange(a, 1.0, 1 - gw)))
        lb = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.maprange(bb, 0.0, gw), t.maprange(bb, 1.0, 1 - gw)))
        ln_ = t.math("MAXIMUM", la, lb)
        c = t.mix(t.math("MULTIPLY", ln_, 0.85), c, M.lin(band))
        rel = ln_
    else:
        a = t.math("FRACT", t.math("MULTIPLY", u, seams))
        rel = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.maprange(a, 0.0, 0.03), t.maprange(a, 1.0, 0.97)))
        c = t.mix(t.math("MULTIPLY", rel, 0.10), c, M.lin((0.55, 0.52, 0.46)))
    if edge:
        e = t.math("MAXIMUM", t.math("MAXIMUM", t.maprange(u, 0.02, 0.0), t.maprange(u, 0.98, 1.0)), t.math("MAXIMUM", t.maprange(v, 0.02, 0.0), t.maprange(v, 0.98, 1.0)))
        c = t.mix(t.math("MULTIPLY", e, 0.5), c, M.lin((0.60, 0.54, 0.44)))
        rel = t.math("MAXIMUM", rel, e)
    wv = t.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", wave_profile="SIN"); wv.inputs["Scale"].default_value = 1600.0
    t.ln(tc.outputs["Object"], wv.inputs["Vector"])
    h = t.math("ADD", t.math("MULTIPLY", rel, 0.6), t.math("MULTIPLY", wv.outputs["Fac"], 0.12))
    b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.25; b.inputs["Distance"].default_value = 0.0003; t.ln(h, b.inputs["Height"])
    emis = emis_k = None
    if glow:
        emis = c; emis_k = glow
    pb = t.principled(c, 0.85, 0.2, 0.25, normal=b.outputs["Normal"], emis=emis, emis_k=emis_k)
    tr = t.n("ShaderNodeBsdfTranslucent"); t.ln(c, tr.inputs["Color"])
    mx = t.n("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = trans; t.ln(pb, mx.inputs[1]); t.ln(tr.outputs[0], mx.inputs[2])
    return t.done(mx.outputs[0])


def rope_mat(name, col=(0.30, 0.23, 0.15)):
    return M.plain_mat(name, col, 0.85, 0.25, noise=0.15, nscale=900, bump=0.25)


def glass_lamp(name, col, k):
    return M.plain_mat(name, col, 0.25, 0.5, glow=dict(col=col, k=k))


# ---------------------------------------------------------------- the Minoan ship
def build_mship(look, seed=201):
    rng = np.random.default_rng(seed)
    A = K.Acc
    hl, inner, dk, post, cab, hide, sl, spar, rope, oars, garl, bead, lg, lf = (A() for _ in range(14))
    L = 0.32
    b = lambda T: 0.027 * np.sin(np.pi * np.clip(T, 0, 1)) ** 0.62
    zs = lambda T: 0.013 + 0.068 * np.clip(1 - T / 0.18, 0, 1) ** 2.1 + 0.008 * np.clip((T - 0.86) / 0.14, 0, 1) ** 2
    zk = lambda T: (-0.009 * np.sin(np.pi * np.clip(T, 0, 1)) ** 0.35 + 0.066 * np.clip(1 - T / 0.13, 0, 1) ** 2.0
                    + 0.006 * np.clip((T - 0.90) / 0.10, 0, 1) ** 2)
    H = Hull(L, b, zs, zk, e=2.2, flare=0.12, th=0.0014)
    V, F, UV = H.mesh(150, 26); hl.add(V, F, UV)
    V, F, UV = H.mesh(150, 6, inner=True, hmin=0.55); inner.add(V, F, UV)
    zd = lambda T: zs(T) - 0.0042
    V, F, UV = H.deck(zd, 0.10, 0.955); dk.add(V, F, UV)
    for side in (-1, 1):
        V, F, UV = G.tube(H.rail(0.02, 0.985, side=side, out=-0.0005, dz=0.0004), 0.0011, seg=7); post.add(V, F, UV)
    # the stern post: the hull's rising line carried on up, then forward into a curl
    st = np.array([(0 - 0.5) * L, zs(0.0) - 0.004])
    c1 = clothoid(st, math.radians(118), 0.042, math.radians(-150), n=50, power=1.3)
    c2 = clothoid(c1[-1], math.radians(118 - 150), 0.016, math.radians(-260), n=40, power=1.1)
    pth = np.concatenate([c1, c2[1:]]); pth3 = np.stack([pth[:, 0], 0 * pth[:, 0], pth[:, 1]], -1)
    rad = np.linspace(0.0040, 0.0015, len(pth3))
    V, F, UV = G.tube(pth3, rad, seg=10); post.add(V, F, UV)
    stern_top = pth3[len(c1) // 2]
    # the bow: a short stem post, and the spur running forward low over the water
    V, F, UV = G.tube(np.array([[L / 2 - 0.004, 0, zs(1.0) - 0.006], [L / 2 + 0.002, 0, zs(1.0) + 0.010], [L / 2 + 0.007, 0, zs(1.0) + 0.015]]), np.array([0.0026, 0.0022, 0.0014]), seg=8)
    post.add(V, F, UV)
    sp = np.stack([np.linspace(L / 2 - 0.012, L / 2 + 0.046, 16), np.zeros(16), 0.0012 + 0.0045 * ss(0.75, 1.0, np.linspace(0, 1, 16))], -1)
    V, F, UV = G.tube(sp, np.linspace(0.0034, 0.0014, 16), seg=8); V[:, 1] *= 0.7; post.add(V, F, UV)
    # the cabin (ikrion) at the stern: six posts, a roof, hide panels on its sides
    x0, x1 = -0.120, -0.074
    tc_ = lambda x: x / L + 0.5
    for x in (x0, (x0 + x1) / 2, x1):
        zb = float(zd(tc_(x))); yy = float(H.section(np.array(tc_(x)), np.array(0.95), inner=True)) - 0.002
        for s_ in (-1, 1):
            V, F, UV = G.tube(np.array([[x, s_ * yy, zb], [x, s_ * yy, zb + 0.026]]), 0.0011, seg=6); cab.add(V, F, UV)
    zb0 = float(zd(tc_(x0))); zb1 = float(zd(tc_(x1))); ytop = float(H.section(np.array(tc_(x1)), np.array(0.95), inner=True))
    u = np.linspace(-1, 1, 16); w_ = np.linspace(0, 1, 14); U, W_ = np.meshgrid(u, w_)
    X = x0 - 0.003 + (x1 - x0 + 0.006) * W_; Y = U * (ytop + 0.002); Z = np.maximum(zb0, zb1) + 0.027 + 0.004 * (1 - U * U)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); cab.add(V, G.grid_faces(13, 15), np.stack([(U + 1) / 2, W_], -1).reshape(-1, 2))
    for s_ in (-1, 1):
        xx = np.linspace(x0, x1, 12); zz = np.linspace(0, 1, 10); Xp, Zp = np.meshgrid(xx, zz)
        yy = s_ * (np.array([float(H.section(np.array(tc_(q)), np.array(0.95), inner=True)) for q in xx])[None, :] - 0.0016)
        zb = np.array([float(zd(tc_(q))) for q in xx])[None, :]
        V = np.stack([Xp, np.broadcast_to(yy, Xp.shape), zb + 0.004 + 0.018 * Zp], -1).reshape(-1, 3)
        hide.add(V, G.grid_faces(9, 11), np.stack([(Xp - x0) / (x1 - x0), Zp], -1).reshape(-1, 2))
    # the mast, the yard (bowed a little) and the boom, the sail between them
    mx = 0.006; mz0 = float(zd(tc_(mx))); mtop = 0.172
    V, F, UV = G.tube(np.array([[mx, 0, mz0], [mx, 0, mtop]]), np.array([0.0025, 0.0016]), seg=10); spar.add(V, F, UV)
    brace = math.radians(-38)
    nrig = (len(spar.V), len(sl.V), len(rope.V))
    yard_z, boom_z, sw = 0.158, 0.066, 0.144
    for zz_, hw, r_ in ((yard_z, 0.077, 0.0015), (boom_z, 0.071, 0.0013)):
        yy = np.linspace(-hw, hw, 24); V, F, UV = G.tube(np.stack([0 * yy + mx + 0.0035, yy, zz_ - 0.004 * (yy / hw) ** 2], -1), r_ * (1 - 0.4 * np.abs(yy / hw)), seg=7)
        spar.add(V, F, UV)
    V, F, UV, (Xs, Ys, Zs) = sail(sw, yard_z - boom_z - 0.004, 0.022, rng, droop=-0.004)
    V = V + np.array([mx + 0.0045, 0, yard_z - 0.002]); sl.add(V, F, UV)
    # the brails: lines down the sail's face
    for j in (5, 10, 16, 21):
        col_ = np.stack([Xs[:, j] + mx + 0.0045 + 0.0007, Ys[:, j], Zs[:, j] + yard_z - 0.002], -1)
        V, F, UV = G.tube(col_, 0.00035, seg=4); rope.add(V, F, UV)
    for acc, n0 in ((spar, nrig[0]), (sl, nrig[1]), (rope, nrig[2])):
        for i in range(n0, len(acc.V)):
            acc.V[i] = G.rotz(acc.V[i], brace, c=(mx, 0, 0))
    # stays and shrouds
    head = np.array([mx, 0, mtop - 0.004])
    for q in (np.array([L / 2 + 0.006, 0, zs(1.0) + 0.012]), stern_top + np.array([0.002, 0, 0])):
        V, F, UV = G.tube(np.linspace(head, q, 20), 0.00045, seg=5); rope.add(V, F, UV)
    for s_ in (-1, 1):
        for dx in (-0.022, 0.004):
            q = H.at(np.array([tc_(mx + dx)]), np.array([1.0]), s_)[0]
            V, F, UV = G.tube(np.linspace(head - [0, 0, 0.012], q, 16), 0.0004, seg=5); rope.add(V, F, UV)
    # garlands hung from the masthead to the stern post and to the stem, sagging, with flowers along them
    for q in (stern_top + np.array([0.004, 0.0, -0.006]), np.array([L / 2 + 0.004, 0, zs(1.0) + 0.012])):
        s_ = np.linspace(0, 1, 60)[:, None]
        pts = head * (1 - s_) + q * s_ - np.array([0, 0, 0.016]) * 4 * s_ * (1 - s_) + np.array([0, 0.004, 0]) * 4 * s_ * (1 - s_)
        V, F, UV = G.tube(pts, 0.0008, seg=5); garl.add(V, F, UV)
        for i in range(2, 58, 3):
            V, F, UV = G.sphere(0.0011, 8, 6, c=pts[i] + rng.normal(0, 0.0003, 3)); bead.add(V, F, UV, rnd=float(rng.random()))
    # oars at rest, their blades on the water, seven a side; two steering oars at the stern
    for s_ in (-1, 1):
        for k in range(7):
            x = -0.046 + 0.0165 * k
            p0 = H.at(np.array([tc_(x)]), np.array([1.0]), s_)[0] + np.array([0, -s_ * 0.002, 0.0005])
            tip = np.array([x - 0.012, s_ * 0.098, 0.0006])
            d = tip - p0; ln = np.linalg.norm(d); d /= ln
            shaft = p0 - d * 0.010 + np.outer(np.linspace(0, 1, 10), d * (ln + 0.010 - 0.016))
            V, F, UV = G.tube(shaft, 0.0008, seg=6); oars.add(V, F, UV)
            w = np.cross(d, [0, 0, 1.0]); w /= np.linalg.norm(w)
            bl = np.linspace(0, 1, 9); bc = shaft[-1] + np.outer(bl, d * 0.017)
            wid = 0.0050 * np.sin(np.pi * np.clip(bl * 0.85 + 0.12, 0, 1)) ** 0.6
            V, F, UV = ribbon(bc, wid, np.tile(w, (9, 1))); oars.add(V, F, UV)
        p0 = H.at(np.array([tc_(-0.112)]), np.array([1.0]), s_)[0] + np.array([0, 0, 0.002])
        tip = np.array([-0.160, s_ * 0.036, -0.002])
        d = tip - p0; ln = np.linalg.norm(d); d /= ln
        V, F, UV = G.tube(p0 + np.outer(np.linspace(-0.08, 0.78, 10), d * ln), 0.0011, seg=6); oars.add(V, F, UV)
        bl = np.linspace(0, 1, 9); bc = p0 + d * ln * 0.70 + np.outer(bl, d * ln * 0.34)
        w = np.cross(d, [0, 0, 1.0]); w /= np.linalg.norm(w)
        V, F, UV = ribbon(bc, 0.0075 * np.sin(np.pi * np.clip(bl * 0.9 + 0.08, 0, 1)) ** 0.5, np.tile(w, (9, 1))); oars.add(V, F, UV)
    lamps = []
    if look == "night":
        lamps = [stern_top + np.array([0.008, 0.0, -0.002]), np.array([L / 2 + 0.008, 0.0, zs(1.0) + 0.014])]
        lantern(lg, lf, lamps[0], r=0.0048, h=0.0095, hang=0.004)
        lantern(lg, lf, lamps[1], r=0.0045, h=0.009, hang=0.003)
    bands = [(0.0, (0.34, 0.15, 0.10)), (0.34, (0.84, 0.77, 0.62)), (0.97, (0.30, 0.20, 0.13))]
    reps = round(L / (0.30 * 0.044 * 4))
    objs = {"hull": hl.obj("hull", planked("mship_hull", look, L, bands, strakes=9, plank=0.045,
                                            frieze=(0.62, 0.90, "spiral_band.png", reps), clinker=0.15), "flower"),
            "inner": inner.obj("inner", wood_mat("mship_inner", (0.40, 0.27, 0.16)), "flower"),
            "deck": dk.obj("deck", wood_mat("mship_deck", (0.50, 0.36, 0.22), scale=(1.0, 30.0, 30.0)), "flower"),
            "post": post.obj("posts", wood_mat("mship_post", (0.38, 0.17, 0.10), rough=0.5), "flower"),
            "cab": cab.obj("cabin", wood_mat("mship_cab", (0.44, 0.30, 0.18)), "flower"),
            "spar": spar.obj("spars", wood_mat("mship_spar", (0.52, 0.38, 0.23)), "flower"),
            "sail": sl.obj("sail", linen("mship_sail", look, grid=(7, 6, 0.06), trans=0.42, glow=0.05 if look == "night" else None), "flower"),
            "rope": rope.obj("rigging", rope_mat("mship_rope"), "flower"),
            "oars": oars.obj("oars", wood_mat("mship_oar", (0.58, 0.44, 0.28)), "flower"),
            "garl": garl.obj("garland", M.plain_mat("mship_leaf", (0.24, 0.34, 0.16), 0.6, 0.3, noise=0.2, nscale=900, bump=0.3), "flower"),
            "bead": bead.obj("flowers", M.along_mat("mship_bead", [(0.0, (0.80, 0.22, 0.14)), (1.0, (0.80, 0.22, 0.14))]), "flower")}
    th = M.NT("mship_hide"); uu, vv, _ = th.uv(); im = image(th, "hide.png", combine(th, th.math("MULTIPLY", uu, 1.6), vv))
    objs["hide"] = hide.obj("hide", th.done(th.principled(im.outputs["Color"], 0.75, 0.3, 0.3)), "flower")
    # the garland's flowers: red, white and saffron, each its own
    bm = objs["bead"].data.materials[0]; nt = bm.node_tree
    for nd in list(nt.nodes):
        if nd.type == "VALTORGB":
            cr = nd.color_ramp; cr.interpolation = "CONSTANT"
            cr.elements[0].color = M.lin((0.82, 0.20, 0.12)) + (1.0,)
            e = cr.elements.new(0.34); e.color = M.lin((0.95, 0.93, 0.86)) + (1.0,)
            e = cr.elements.new(0.67); e.color = M.lin((0.92, 0.66, 0.18)) + (1.0,)
            att = nt.nodes.new("ShaderNodeAttribute"); att.attribute_name = "rnd"; nt.links.new(att.outputs["Fac"], nd.inputs["Fac"])
    if look == "night":
        objs["lg"] = lg.obj("lamp_glass", glass_lamp("mship_lamp", (1.0, 0.66, 0.34), 3.2), "flower")
        objs["lf"] = lf.obj("lamp_frame", wood_mat("mship_bronze", (0.56, 0.40, 0.20), rough=0.35, metal=True), "flower")
    yaw = math.radians(-16)
    finish(objs, yaw)
    if look == "night":
        for p in lamps:
            K.point(tuple(rot(p - np.array([0, 0, 0.009]), yaw)), (1.0, 0.72, 0.42), 0.12, 0.004)
        K.point(tuple(rot(np.array([(x0 + x1) / 2, 0, 0.030]), yaw)), (1.0, 0.70, 0.40), 0.08, 0.006)
    hc = list(rot(np.array([(x0 + x1) / 2, 0.0, 0.034]), yaw))
    return objs, {"heart": hc, "light": hc, "lightc": [1.0, 0.72, 0.42]}, {}


# ---------------------------------------------------------------- the reed boat
def horn_path(L0, n_mid=40, n_horn=70, rise=0.105, turn=2.5):
    """half the boat's line: from the middle (x 0) along the water, then up into a horn curling back; (x, z) from the middle out"""
    run = np.stack([np.linspace(0, L0, n_mid), np.zeros(n_mid)], -1)
    hrn = clothoid(run[-1], 0.0, rise, turn, n=n_horn, power=1.25)
    return np.concatenate([run, hrn[1:]], 0), n_mid


def bundle_line(path2, z0, yoff=0.0):
    p = np.stack([path2[:, 0], np.full(len(path2), yoff), path2[:, 1] + z0], -1)
    return p


def reeds(acc, line, rad, flat, n_layers, per_layer, rng, pinch_at, r_reed=0.00095, fan=0.012, twist=4.0, layer_r=(0.97, 0.80)):
    """single reeds laid along a bundle's line: each a thin stalk at its own place in the bundle, twisting a little, pinched in where
    the bundle is bound; at the bundle's end they fan out"""
    T, N, B = frames(line)
    seg = np.linalg.norm(np.diff(line, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    pin = np.ones_like(s)
    for p in pinch_at:
        pin -= 0.045 * np.exp(-((s - p) / 0.0022) ** 2)
    for layer in range(n_layers):
        rho = layer_r[min(layer, len(layer_r) - 1)]
        for i in range(per_layer):
            a0 = (i + 0.5 * layer) / per_layer * 2 * math.pi + rng.normal(0, 0.04)
            a = a0 + twist * s / s[-1] + rng.normal(0, 0.02)
            rr = rad * rho * pin * (1 + rng.normal(0, 0.015))
            P = line + rr[:, None] * (np.cos(a)[:, None] * N + (np.sin(a) * flat)[:, None] * B)
            P += 0.00025 * np.stack([G.Wob(rng, 3, 1.0, 4.0)(s / s[-1], i * 0.37 + 0 * s) for _ in range(3)], -1)
            # the fanned tips beyond both ends of the bundle
            out1 = np.cos(a0) * N[-1] + np.sin(a0) * B[-1]; out0 = np.cos(a0) * N[0] + np.sin(a0) * B[0]
            l1 = fan * (0.6 + 0.8 * rng.random()); l0 = fan * (0.6 + 0.8 * rng.random())
            st_ = np.linspace(0, 1, 8)[1:]
            tip1 = P[-1] + np.outer(st_, T[-1] * l1 * 0.8 + out1 * l1 * 0.55)
            tip0 = P[0] + np.outer(st_, -T[0] * l0 * 0.8 + out0 * l0 * 0.55)
            P = np.concatenate([tip0[::-1], P, tip1], 0)
            k = len(P)
            r = np.full(k, r_reed * (0.85 + 0.3 * rng.random())); r[-7:] *= np.linspace(0.9, 0.25, 7); r[:7] *= np.linspace(0.25, 0.9, 7)
            V, F, UV = G.tube(P, r, seg=5)
            acc.add(V, F, UV, rnd=float(rng.random()))


def lashings(acc, line, rad, flat, at, rng, turns=3.0, cord=0.00042):
    T, N, B = frames(line)
    seg = np.linalg.norm(np.diff(line, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    for p in at:
        i = int(np.searchsorted(s, p)); i = min(max(i, 1), len(s) - 2)
        a = np.linspace(0, turns * 2 * math.pi, int(28 * turns)); adv = np.linspace(-0.0013, 0.0013, len(a))
        r = rad[i] * 0.955 + cord * 0.9
        P = line[i] + np.outer(adv, T[i]) + r * (np.cos(a)[:, None] * N[i] + (np.sin(a) * flat[i])[:, None] * B[i])
        V, F, UV = G.tube(P, cord, seg=5); acc.add(V, F, UV, rnd=float(rng.random()))


def build_reedboat(look, seed=203):
    rng = np.random.default_rng(seed)
    A = K.Acc
    rd, core, cords, mat_, pole, jar, lg, lf = (A() for _ in range(8))
    half, nm = horn_path(0.072)
    full = np.concatenate([np.stack([-half[::-1, 0], half[::-1, 1]], -1)[:-1], half], 0)       # stern horn .. middle .. bow horn
    k = len(full)
    sgn_h = np.abs(np.linspace(-1, 1, k))
    seg = np.linalg.norm(np.diff(full, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)]); S = s[-1]
    # where along the line the horns begin (the run along the water is the middle part)
    hs = np.abs(s - S / 2) - 0.072
    horn = np.clip(hs / (S / 2 - 0.072), 0, 1)
    # the main bundle (below) and the two side bundles (the gunwales), which join it in the horns
    rad_m = 0.0155 * (1 - 0.74 * ss(0.0, 1.0, horn)) + 0.0006
    flat_m = 0.62 + 0.38 * ss(0.0, 0.5, horn)
    main = bundle_line(full, 0.0042)
    join = 1 - ss(0.0, 0.45, horn)
    rad_s = (0.0084 * (1 - 0.55 * ss(0.0, 0.6, horn)) + 0.0004)
    def binds(step_mid, step_horn, s0):
        out, p = [], s0
        while p < S - 0.004:
            out.append(p); hh = float(np.interp(p, s, horn)); p += step_mid + (step_horn - step_mid) * min(1.0, hh * 1.6)
        return out
    bind_main = binds(0.017, 0.010, 0.008)
    bind_side = binds(0.017, 0.010, 0.0165)
    for side in (-1, 1):
        sl_ = main + np.stack([np.zeros(k), side * (0.0150 * join), 0.0085 * join + 0.0002], -1)
        reeds(rd, sl_, rad_s, np.ones(k) * 0.92, 2, 26, rng, bind_side, twist=2.5, fan=0.010)
        lashings(cords, sl_, rad_s, np.ones(k) * 0.92, bind_side, rng)
        V, F, UV = G.tube(sl_, rad_s * 0.70, seg=10); core.add(V, F, UV)
    reeds(rd, main, rad_m, flat_m, 2, 44, rng, bind_main, twist=3.0, fan=0.014)
    lashings(cords, main, rad_m, flat_m, bind_main, rng)
    V, F, UV = G.tube(main, rad_m * 0.78, seg=12); V[:, 2] = main[:, 2].repeat(13) + (V[:, 2] - main[:, 2].repeat(13)) * 0.62; core.add(V, F, UV)
    # the mat inside, of split reed woven
    xs = np.linspace(-0.066, 0.066, 40); ys = np.linspace(-0.012, 0.012, 8); Xm, Ym = np.meshgrid(xs, ys)
    Zm = 0.0042 + 0.0155 * 0.62 * 0.92 + 0.0006 + 0.0006 * (Ym / 0.012) ** 2
    mat_.add(np.stack([Xm, Ym, Zm], -1).reshape(-1, 3), G.grid_faces(7, 39), np.stack([(Xm + 0.066) / 0.132, (Ym + 0.012) / 0.024], -1).reshape(-1, 2))
    # a punting pole laid along it, resting on the gunwales; a jar by the stern
    jz = 0.0150
    prof_r = np.array([0.0, 0.0030, 0.0052, 0.0060, 0.0052, 0.0030, 0.0022, 0.0028, 0.0])
    prof_z = jz + np.array([0.0, 0.0005, 0.003, 0.007, 0.011, 0.0135, 0.0155, 0.0165, 0.0166])
    V, F, UV = G.lathe(prof_r, prof_z, seg=20); jar.add(V + np.array([-0.050, 0.004, 0]), F, UV)
    lamp_at = None
    if look == "night":
        lamp_at = np.array([0.018, -0.002, 0.0152])
        V, F, UV = G.lathe(np.array([0.0, 0.0042, 0.0050, 0.0046, 0.0]), lamp_at[2] + np.array([0.0, 0.0006, 0.0024, 0.0030, 0.0030]), seg=18)
        lf.add(V + np.array([lamp_at[0], lamp_at[1], 0]), F, UV)
        fl = np.array([[lamp_at[0] + 0.0040, lamp_at[1], lamp_at[2] + 0.0028], [lamp_at[0] + 0.0046, lamp_at[1], lamp_at[2] + 0.0060],
                       [lamp_at[0] + 0.0047, lamp_at[1], lamp_at[2] + 0.0080]])
        V, F, UV = G.tube(fl, np.array([0.0011, 0.0008, 0.0001]), seg=8); lg.add(V, F, UV)
    # the reed: straw-gold, each stalk its own shade, fine lines along it and its nodes; pitch where it meets the water
    t = M.NT("reed")
    u, v, _ = t.uv(); rnd = t.attr("rnd")
    tc, pos = _tc(t)
    col = t.ramp(rnd, [(0.0, (0.60, 0.48, 0.28)), (0.35, (0.74, 0.62, 0.38)), (0.7, (0.82, 0.71, 0.47)), (0.86, (0.66, 0.62, 0.50)), (1.0, (0.56, 0.44, 0.26))])
    wv = t.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", wave_profile="SIN"); wv.inputs["Scale"].default_value = 3.0
    wv.inputs["Distortion"].default_value = 3.0; wv.inputs["Detail"].default_value = 4.0; t.ln(combine(t, u, t.math("MULTIPLY", v, 0.2)), wv.inputs["Vector"])
    col = t.mix(1.0, col, M._grey(t, t.math("ADD", 0.84, t.math("MULTIPLY", wv.outputs["Fac"], 0.24))), "MULTIPLY")
    node = t.math("FRACT", t.math("ADD", t.math("MULTIPLY", v, 14.0), t.math("MULTIPLY", rnd, 9.0)))
    nodes_ = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.maprange(node, 0.0, 0.03), t.maprange(node, 1.0, 0.97)))
    col = t.mix(t.math("MULTIPLY", nodes_, 0.35), col, M.lin((0.45, 0.34, 0.18)))
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 200.0; nz.inputs["Detail"].default_value = 5.0; t.ln(tc.outputs["Object"], nz.inputs["Vector"])
    pitch = t.maprange(t.math("ADD", pos.outputs["Z"], t.math("MULTIPLY", t.math("SUBTRACT", nz.outputs["Fac"], 0.5), 0.0016)), 0.0024, 0.0008)
    col = t.mix(pitch, col, M.lin((0.06, 0.05, 0.045)))
    h = t.math("ADD", t.math("MULTIPLY", wv.outputs["Fac"], 0.4), t.math("MULTIPLY", nodes_, 0.6))
    b_ = t.n("ShaderNodeBump"); b_.inputs["Strength"].default_value = 0.4; b_.inputs["Distance"].default_value = 0.00015; t.ln(h, b_.inputs["Height"])
    reed = t.done(t.principled(col, t.math("SUBTRACT", 0.52, t.math("MULTIPLY", pitch, 0.3)), 0.5, 0.15, normal=b_.outputs["Normal"]))
    tm = M.NT("reed_mat"); mu, mv, _ = tm.uv()
    wa = tm.math("FRACT", tm.math("MULTIPLY", mu, 46.0)); wb = tm.math("FRACT", tm.math("MULTIPLY", mv, 9.0))
    chk = tm.math("MODULO", tm.math("ADD", tm.math("FLOOR", tm.math("MULTIPLY", mu, 46.0)), tm.math("FLOOR", tm.math("MULTIPLY", mv, 9.0))), 2.0)
    shade = tm.mix(chk, M.lin((0.70, 0.58, 0.36)), M.lin((0.60, 0.48, 0.28)))
    edge = tm.math("MAXIMUM", tm.maprange(tm.math("ABSOLUTE", tm.math("SUBTRACT", wa, 0.5)), 0.38, 0.5), tm.maprange(tm.math("ABSOLUTE", tm.math("SUBTRACT", wb, 0.5)), 0.38, 0.5))
    shade = tm.mix(tm.math("MULTIPLY", edge, 0.5), shade, M.lin((0.30, 0.22, 0.12)))
    bm_ = tm.n("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.5; bm_.inputs["Distance"].default_value = 0.0003; tm.ln(tm.math("SUBTRACT", 1.0, edge), bm_.inputs["Height"])
    matm = tm.done(tm.principled(shade, 0.7, 0.3, 0.1, normal=bm_.outputs["Normal"]))
    objs = {"reeds": rd.obj("reeds", reed, "flower"),
            "core": core.obj("core", M.plain_mat("reed_core", (0.30, 0.24, 0.14), 0.8, 0.2), "flower"),
            "cords": cords.obj("cords", M.plain_mat("reed_cord", (0.42, 0.31, 0.18), 0.85, 0.2, noise=0.25, nscale=1200, bump=0.4), "flower"),
            "mat": mat_.obj("mat", matm, "flower"),
                        "jar": jar.obj("jar", M.plain_mat("reed_jar", (0.62, 0.42, 0.28), 0.8, 0.25, noise=0.15, nscale=400, bump=0.2), "flower")}
    if look == "night":
        objs["lf"] = lf.obj("lamp", M.plain_mat("reed_lamp", (0.58, 0.38, 0.24), 0.75, 0.25), "flower")
        objs["lg"] = lg.obj("flame", glass_lamp("reed_flame", (1.0, 0.62, 0.26), 6.0), "flower")
    yaw = math.radians(14)
    finish(objs, yaw)
    hc = list(rot(np.array([0.018, 0.0, 0.024]), yaw))
    if look == "night":
        K.point(tuple(rot(lamp_at + np.array([0.0046, 0, 0.007]), yaw)), (1.0, 0.66, 0.32), 0.20, 0.003)
    return objs, {"heart": hc, "light": hc, "lightc": [1.0, 0.66, 0.32]}, {}


# ---------------------------------------------------------------- the white ship
def build_whiteship(look, seed=207):
    rng = np.random.default_rng(seed)
    A = K.Acc
    hl, inner, dk, trans_, gold, house, win, sl, spar, rope, flag, lg, lf = (A() for _ in range(13))
    L = 0.34
    b = lambda T: 0.031 * np.sin(np.pi * np.clip(T * 0.94 + 0.04, 0, 1)) ** 0.5
    zs = lambda T: 0.026 + 0.020 * np.clip(1 - T / 0.24, 0, 1) ** 2 + 0.034 * np.clip((T - 0.76) / 0.24, 0, 1) ** 2.1
    zk = lambda T: (-0.017 * np.sin(np.pi * np.clip(T * 0.96 + 0.04, 0, 1)) ** 0.45 + 0.030 * np.clip((T - 0.90) / 0.10, 0, 1) ** 2
                    + 0.010 * np.clip(1 - T / 0.08, 0, 1) ** 2)
    H = Hull(L, b, zs, zk, e=2.6, flare=0.14, th=0.0016)
    V, F, UV = H.mesh(160, 28); hl.add(V, F, UV)
    V, F, UV = H.transom(0.0); trans_.add(V, F, UV)
    V, F, UV = H.mesh(160, 6, inner=True, hmin=0.6); inner.add(V, F, UV)
    zd = lambda T: zs(T) - 0.0055
    V, F, UV = H.deck(zd, 0.004, 0.965); dk.add(V, F, UV)
    tc_ = lambda x: x / L + 0.5
    # gilding: the cap rail along the sheer, the wale below it, a band across the transom
    for side in (-1, 1):
        V, F, UV = G.tube(H.rail(0.0, 0.995, side=side, out=-0.0006, dz=0.0005), 0.0012, seg=7); gold.add(V, F, UV)
        V, F, UV = G.tube(H.rail(0.02, 0.97, h=0.80, side=side, out=0.0007), 0.0010, seg=6); gold.add(V, F, UV)
    # the prow: the stem carried up and forward, curling back into a scroll at its head
    st = np.array([L / 2 - 0.002, zs(1.0) - 0.006])
    c1 = clothoid(st, math.radians(62), 0.060, math.radians(100), n=60, power=1.5)
    c2 = clothoid(c1[-1], math.radians(162), 0.028, math.radians(320), n=56, power=1.0)
    pth = np.concatenate([c1, c2[1:]]); pth3 = np.stack([pth[:, 0], 0 * pth[:, 0], pth[:, 1]], -1)
    V, F, UV = G.tube(pth3, np.concatenate([np.linspace(0.0052, 0.0030, len(c1)), np.linspace(0.0030, 0.0012, len(c2) - 1)]), seg=12)
    V[:, 1] *= 0.70; gold.add(V, F, UV)
    # the bowsprit
    bs0 = np.array([L / 2 - 0.020, 0, zs(0.94) - 0.002]); bs1 = np.array([L / 2 + 0.075, 0, zs(1.0) + 0.024])
    V, F, UV = G.tube(np.linspace(bs0, bs1, 10), np.linspace(0.0019, 0.0011, 10), seg=8); spar.add(V, F, UV)
    # the stern cabin, its roof and windows
    cx0, cx1 = -0.168, -0.112
    zc = float(zd(tc_(cx1)))
    zdx = lambda x: zd(np.asarray(x, float) / L + 0.5)
    xs = np.linspace(cx0, cx1, 14); zz = np.linspace(0, 1, 8); Xh, Zh = np.meshgrid(xs, zz)
    for s_ in (-1, 1):
        yy = s_ * (np.array([float(H.section(np.array(tc_(q)), np.array(0.96), inner=True)) for q in xs])[None, :] - 0.003)
        V = np.stack([Xh, np.broadcast_to(yy, Xh.shape), zdx(Xh) + 0.017 * Zh], -1).reshape(-1, 3)
        house.add(V, G.grid_faces(7, 13), np.stack([(Xh - cx0) / (cx1 - cx0), Zh], -1).reshape(-1, 2))
        for wx in (-0.158, -0.144, -0.130):
            yw = s_ * (float(H.section(np.array(tc_(wx)), np.array(0.96), inner=True)) - 0.0028)
            u = np.linspace(-1, 1, 3); w_ = np.linspace(0, 1, 3); U, W_ = np.meshgrid(u, w_)
            V = np.stack([wx + 0.0034 * U, np.full_like(U, yw), zdx(wx) + 0.006 + 0.007 * W_], -1).reshape(-1, 3)
            win.add(V, G.grid_faces(2, 2), np.stack([(U + 1) / 2, W_], -1).reshape(-1, 2))
    yfr = float(H.section(np.array(tc_(cx1)), np.array(0.96), inner=True)) - 0.003
    u = np.linspace(-1, 1, 10); zz2 = np.linspace(0, 1, 8); U, Z2 = np.meshgrid(u, zz2)
    house.add(np.stack([np.full_like(U, cx1), U * yfr, zc + 0.017 * Z2], -1).reshape(-1, 3), G.grid_faces(7, 9), np.stack([(U + 1) / 2, Z2], -1).reshape(-1, 2))
    yr = float(H.section(np.array(tc_(cx0 + 0.01)), np.array(1.0))) + 0.001
    u = np.linspace(-1, 1, 14); w_ = np.linspace(0, 1, 12); U, W_ = np.meshgrid(u, w_)
    Xr = cx0 - 0.004 + (cx1 - cx0 + 0.008) * W_
    V = np.stack([Xr, U * yr, zdx(np.clip(Xr, cx0, cx1)) + 0.0175 + 0.002 * (1 - U * U)], -1).reshape(-1, 3)
    house.add(V, G.grid_faces(11, 13), np.stack([(U + 1) / 2, W_], -1).reshape(-1, 2))
    for s_ in (-1, 1):
        xg = np.linspace(cx0 - 0.004, cx1 + 0.004, 12)
        V, F, UV = G.tube(np.stack([xg, np.full(12, s_ * yr), zdx(np.clip(xg, cx0, cx1)) + 0.0182], -1), 0.0008, seg=6); gold.add(V, F, UV)
    # the masts, their yards and sails: a course and a topsail on each, and a jib to the bowsprit
    rigs = ((-0.020, 0.272, ((0.172, 0.074, 0.088, 0.027), (0.246, 0.052, 0.066, 0.018))),
            (0.078, 0.224, ((0.152, 0.060, 0.070, 0.022), (0.206, 0.041, 0.048, 0.014))))
    heads = []
    brace = math.radians(-34)
    for mx, mh, yards in rigs:
        mz0 = float(zd(tc_(mx)))
        V, F, UV = G.tube(np.array([[mx, 0, mz0], [mx, 0, mh]]), np.array([0.0026, 0.0014]), seg=10); spar.add(V, F, UV)
        V, F, UV = G.sphere(0.0022, 10, 8, c=(mx, 0, mh + 0.001)); gold.add(V, F, UV)
        heads.append(np.array([mx, 0, mh - 0.004]))
        for yz, hw, sh, bil in yards:
            yy = np.linspace(-hw - 0.004, hw + 0.004, 24)
            V, F, UV = G.tube(np.stack([0 * yy + mx + 0.003, yy, yz - 0.003 * (yy / hw) ** 2], -1), 0.0013 * (1 - 0.45 * np.abs(yy / hw)), seg=7)
            spar.add(G.rotz(V, brace, c=(mx, 0, 0)), F, UV)
            V, F, UV, _ = sail(2 * hw, sh, bil, rng, droop=-0.003, wob=0.03); sl.add(G.rotz(V + np.array([mx + 0.0045, 0, yz - 0.002]), brace, c=(mx, 0, 0)), F, UV)
    V, F, UV = tri_sail(np.array([0.084, 0, 0.150]), bs1 + np.array([-0.004, 0, -0.001]), np.array([0.150, 0, zs(1.0) + 0.012]), -0.006)
    sl.add(V, F, UV)
    # stays and shrouds (tarred, dark)
    for p, q in ((heads[0], heads[1] - np.array([0, 0, 0.060])), (heads[1], bs1), (heads[0], np.array([-L / 2 + 0.004, 0, zs(0.0) + 0.004]))):
        V, F, UV = G.tube(np.linspace(p, q, 22), 0.0004, seg=5); rope.add(V, F, UV)
    for mx, mh, _ in rigs:
        for s_ in (-1, 1):
            for dx in (-0.014, -0.004, 0.006):
                q = H.at(np.array([tc_(mx + dx)]), np.array([1.0]), s_)[0] + np.array([0, s_ * 0.002, 0])
                V, F, UV = G.tube(np.linspace(np.array([mx, 0, mh - 0.030]), q, 18), 0.00034, seg=4); rope.add(V, F, UV)
    # a long pennant at the mainmast's head, flying forward with the wind
    sv = np.linspace(0, 1, 40); px = -0.020 + 0.064 * sv; pz = 0.272 - 0.004 + 0.003 * np.sin(sv * 7.0) * sv
    py = 0.004 * np.sin(sv * 5.0 + 0.5) * sv
    pth = np.stack([px, py, pz], -1)
    V, F, UV = ribbon(pth, np.linspace(0.0060, 0.0008, 40), np.tile([0, 0.25, 0.97], (40, 1)) / np.linalg.norm([0, 0.25, 0.97])); flag.add(V, F, UV)
    lamps = []
    if look == "night":
        lamps = [np.array([-L / 2 - 0.004, 0, zs(0.0) + 0.020]), np.array([L / 2 - 0.006, 0, zs(1.0) + 0.016])]
        V, F, UV = G.tube(np.array([[-L / 2 + 0.006, 0, zs(0.0) + 0.002], [-L / 2 - 0.004, 0, zs(0.0) + 0.012], [-L / 2 - 0.004, 0, zs(0.0) + 0.022]]), 0.0008, seg=6)
        gold.add(V, F, UV)
        lantern(lg, lf, lamps[0], r=0.0058, h=0.0115, hang=0.0)
        lantern(lg, lf, lamps[1], r=0.0045, h=0.009, hang=0.0)
    bands = [(0.0, (0.52, 0.56, 0.52)), (0.30, (0.16, 0.20, 0.30)), (0.335, (0.93, 0.92, 0.88)), (0.86, (0.16, 0.26, 0.44)), (0.955, (0.93, 0.92, 0.88))]
    objs = {"hull": hl.obj("hull", planked("ship_hull", look, L, bands, strakes=12, plank=0.055, wood=(0.70, 0.62, 0.50), wear=0.10,
                                           clinker=0.05, rough=0.42, coat=0.25, lines_k=0.28), "flower"),
            "transom": trans_.obj("transom", M.plain_mat("ship_transom", (0.92, 0.91, 0.87), 0.45, 0.4, noise=0.08, nscale=300), "flower"),
            "inner": inner.obj("inner", M.plain_mat("ship_inner", (0.88, 0.86, 0.80), 0.5, 0.35, noise=0.08, nscale=300), "flower"),
            "deck": dk.obj("deck", wood_mat("ship_deck", (0.66, 0.55, 0.40), scale=(1.0, 40.0, 40.0)), "flower"),
            "gold": gold.obj("gilding", gold_mat("ship_gold"), "flower"),
            "house": house.obj("cabin", M.plain_mat("ship_cabin", (0.93, 0.92, 0.88), 0.45, 0.4, noise=0.06, nscale=300), "flower"),
            "spar": spar.obj("spars", wood_mat("ship_spar", (0.62, 0.50, 0.36)), "flower"),
            "sail": sl.obj("sails", linen("ship_sail", look, col=(0.96, 0.95, 0.91), seams=9, trans=0.48, glow=0.04 if look == "night" else None), "flower"),
            "rope": rope.obj("rigging", rope_mat("ship_rope", (0.22, 0.19, 0.16)), "flower"),
            "flag": flag.obj("pennant", linen("ship_flag", look, col=(0.94, 0.95, 0.97), seams=1, trans=0.4, edge=False), "flower")}
    if look == "night":
        objs["win"] = win.obj("windows", glass_lamp("ship_window", (1.0, 0.74, 0.46), 2.6), "flower")
        objs["lg"] = lg.obj("lamp_glass", glass_lamp("ship_lamp", (1.0, 0.76, 0.48), 3.2), "flower")
        objs["lf"] = lf.obj("lamp_frame", gold_mat("ship_lamp_gold"), "flower")
    else:
        objs["win"] = win.obj("windows", M.plain_mat("ship_glass", (0.10, 0.12, 0.16), 0.08, 0.9), "flower")
    yaw = math.radians(-18)
    finish(objs, yaw)
    if look == "night":
        for p in lamps:
            K.point(tuple(rot(p + np.array([0, 0, 0.006]), yaw)), (1.0, 0.84, 0.60), 0.10, 0.004)
        K.point(tuple(rot(np.array([-0.140, 0, float(zdx(-0.140)) + 0.009]), yaw)), (1.0, 0.80, 0.54), 0.06, 0.008)
    hc = list(rot(np.array([-0.140, 0.0, float(zdx(-0.140)) + 0.010]), yaw))
    return objs, {"heart": hc, "light": hc, "lightc": [1.0, 0.84, 0.60]}, {}
