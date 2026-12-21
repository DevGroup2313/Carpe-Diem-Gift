"""The Quiet Screen's flowers, path traced (20 December 2026). Her words: "The flowers still look fake and cartoonish";
before: "I want it refined and sharpened so that it looks like a real flower".

    venv45/bin/python fl_render.py OUT ids [samples] [res_flower] [looks] [what]

Each flower is drawn as the screen sees it: from 10 degrees above the water. Three pictures for each look (day, night):
  <id>_<look>.png      the flower alone (its leaves left out of the picture but there for its light and shadows)
  <id>_<look>_r.png    the flower seen from as far below the water: its reflection
  <id>_p<look>.png     the leaves on the water alone (the flower left out of the picture, but its shadow and light kept)
and <id>.json: for each picture its size in metres, pixels, where the world's middle (the flower's foot on the water) is in it,
and for the flower its front waterline (64 heights), as the screen reads them (the same as the 4.7 things).
The flower is kept down to SLAB below the water so that the screen can let it sink a little, or rise, and hide what is under."""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fl_geo as G
import fl_mat as M

A = sys.argv[1:]
OUT = A[0] if A else "/tmp/fl"
WHICH = A[1].split(",") if len(A) > 1 else ["lotus"]
SAMPLES = int(A[2]) if len(A) > 2 else 256
RESF = int(A[3]) if len(A) > 3 else 720
LOOKS = A[4].split(",") if len(A) > 4 else ["day", "night"]
WHAT = A[5].split(",") if len(A) > 5 else ["f", "r", "p"]
RESP = int(RESF * 1.45)
EL = math.radians(10.0)
NCOL = 64
SLAB = 0.008
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- the scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.006
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 16; sc.cycles.diffuse_bounces = 6; sc.cycles.glossy_bounces = 6; sc.cycles.transmission_bounces = 16
    sc.cycles.transparent_max_bounces = 16; sc.cycles.blur_glossy = 0.5; sc.cycles.sample_clamp_indirect = 8.0
    sc.render.film_transparent = True; sc.render.filter_size = 1.2
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.0
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
    return sc


class Acc:
    """parts of one mesh, gathered (each with its own random number, rnd, for its colour to differ a little)"""
    def __init__(self):
        self.V, self.F, self.UV, self.R, self.W, self.n = [], [], [], [], [], 0

    def add(self, V, F, UV, rnd=0.5, wet=0.0):
        self.V.append(np.asarray(V, float)); self.F.append(np.asarray(F) + self.n); self.UV.append(np.asarray(UV, float))
        self.R.append(np.broadcast_to(np.asarray(rnd, float), (len(V),)).copy())
        self.W.append(np.broadcast_to(np.asarray(wet, float), (len(V),)).copy())
        self.n += len(V)
        return self

    def obj(self, name, mat, layer):
        if not self.V:
            return None
        V = np.concatenate(self.V); F = np.concatenate(self.F); UV = np.concatenate(self.UV)
        me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist())
        uvl = me.uv_layers.new(name="UVMap")
        li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li)
        uvl.data.foreach_set("uv", UV[li].astype(np.float32).ravel())
        for key, arr in (("rnd", self.R), ("wet", self.W)):
            at = me.attributes.new(key, 'FLOAT', 'POINT'); at.data.foreach_set("value", np.concatenate(arr).astype(np.float32))
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.materials.append(mat); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o["layer"] = layer
        return o


def world(look, sun_az, sun_el):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links
    N.clear(); out = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground")
    if look == "day":
        sk = N.new("ShaderNodeTexSky"); sk.sky_type = 'NISHITA'; sk.sun_disc = False
        sk.sun_elevation = sun_el; sk.sun_rotation = sun_az; sk.altitude = 0.0; sk.air_density = 1.0; sk.dust_density = 1.6
        sk.ozone_density = 1.0
        L.new(sk.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = SKYK
    else:
        tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
        rp = N.new("ShaderNodeValToRGB"); L.new(sp.outputs["Z"], rp.inputs["Fac"]); cr = rp.color_ramp
        cr.elements[0].position = 0.45; cr.elements[0].color = (0.004, 0.006, 0.012, 1)
        cr.elements[1].position = 1.0; cr.elements[1].color = (0.010, 0.016, 0.040, 1)
        L.new(rp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.6
    L.new(bg.outputs[0], out.inputs[0])


def lamp(look, az, el):
    ld = bpy.data.lights.new("key", 'SUN'); o = bpy.data.objects.new("key", ld); bpy.context.scene.collection.objects.link(o)
    if look == "day":
        ld.energy = SUNK; ld.color = (1.0, 0.955, 0.90); ld.angle = math.radians(0.8)
    else:
        ld.energy = MOONK.get(CUR, 0.32); ld.color = (0.70, 0.80, 1.0); ld.angle = math.radians(0.6)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))     # toward the light
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return o


def point(pos, col, watts, radius=0.006):
    ld = bpy.data.lights.new("glow", 'POINT'); ld.energy = watts; ld.color = col; ld.shadow_soft_size = radius
    o = bpy.data.objects.new("glow", ld); o.location = pos; bpy.context.scene.collection.objects.link(o)
    return o


def water():
    me = bpy.data.meshes.new("water"); s = 30.0
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("water", me); bpy.context.scene.collection.objects.link(o); me.materials.append(M.water_mat())
    o.visible_camera = False; o.visible_shadow = False; o["layer"] = "water"
    return o


def waterline(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.0), plane_no=(0, 0, 1))
    pts = []
    for e in r["geom_cut"]:
        if isinstance(e, bmesh.types.BMEdge):
            a, b = e.verts[0].co, e.verts[1].co
            if abs(a.z) < 1e-6 and abs(b.z) < 1e-6:
                n = max(1, int((b - a).length / 0.0004))
                pts += [a.lerp(b, i / n) for i in range(n + 1)]
    bm.free()
    return pts


def cut(o, z0):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z0), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(o.data); bm.free()


def camera(objs, below, res, margin=0.05):
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o)
    cd = bpy.data.cameras.new("cam"); cd.type = 'ORTHO'
    co = bpy.data.objects.new("cam", cd); sc.collection.objects.link(co); sc.camera = co
    s = -1 if below else 1
    fwd = Vector((0, math.cos(EL), -s * math.sin(EL)))
    rot = fwd.to_track_quat('-Z', 'Y'); co.rotation_euler = rot.to_euler()
    bpy.context.view_layer.update()
    r = rot @ Vector((1, 0, 0)); u = rot @ Vector((0, 1, 0))
    xs, ys = [], []
    for o in objs:
        V = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
        if below:
            V = V[V[:, 2] > -SLAB - 1e-4]
        if not len(V):
            continue
        xs.append(V @ np.array(r)); ys.append(V @ np.array(u))
    xs = np.concatenate(xs); ys = np.concatenate(ys)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); m = margin * max(x1 - x0, y1 - y0)
    x0 -= m; x1 += m; y0 -= m; y1 += m
    W_, H_ = x1 - x0, y1 - y0; cd.ortho_scale = max(W_, H_)
    sc.render.resolution_x = res if W_ >= H_ else int(round(res * W_ / H_))
    sc.render.resolution_y = int(round(res * H_ / W_)) if W_ >= H_ else res
    c = r * ((x0 + x1) / 2) + u * ((y0 + y1) / 2)
    co.location = c - fwd * 3.0; cd.clip_start = 0.01; cd.clip_end = 10.0
    bpy.context.view_layer.update()
    a = world_to_camera_view(sc, co, Vector((0, 0, 0)))
    return co, {"w": W_, "h": H_, "px": sc.render.resolution_x, "py": sc.render.resolution_y, "ax": a.x, "ay": a.y}


def profile(sc, co, pts, flip):
    col = [None] * NCOL
    for p in pts:
        q = world_to_camera_view(sc, co, p); x, y = q.x, (1 - q.y) if flip else q.y
        i = int(x * NCOL)
        if 0 <= i < NCOL:
            col[i] = y if col[i] is None else min(col[i], y)
    have = [i for i in range(NCOL) if col[i] is not None]
    if not have:
        return [2.0 if flip else -1.0] * NCOL
    for i in range(NCOL):
        if col[i] is None:
            lo = max([j for j in have if j < i], default=None); hi = min([j for j in have if j > i], default=None)
            if lo is None:
                col[i] = col[hi]
            elif hi is None:
                col[i] = col[lo]
            else:
                f = (i - lo) / (hi - lo); col[i] = col[lo] * (1 - f) + col[hi] * f
    return [round(v, 5) for v in col]


SKYK = 0.30
SUNK = 3.6
MOONK = {"mship": 0.95, "reedboat": 0.95, "whiteship": 0.80}     # 4.10: a boat by night is seen by the moon (a flower glows by its own)
CUR = ""


# ---------------------------------------------------------------- the lotus (Nelumbo nucifera), pink, as at Angkor's ponds
def lotus_petal_mat(look, tag=""):
    inside = [(0.0, (0.98, 0.93, 0.70)), (0.16, (0.99, 0.96, 0.90)), (0.42, (0.99, 0.90, 0.92)), (0.70, (0.96, 0.66, 0.78)),
              (0.90, (0.90, 0.40, 0.60)), (1.0, (0.82, 0.27, 0.50))]
    outside = [(0.0, (0.93, 0.88, 0.72)), (0.20, (0.97, 0.86, 0.86)), (0.50, (0.95, 0.66, 0.77)), (0.80, (0.88, 0.40, 0.60)),
               (1.0, (0.80, 0.26, 0.48))]
    glow = None
    if look == "night":
        glow = dict(stops=[(0.0, (1.0, 0.82, 0.70)), (0.5, (1.0, 0.55, 0.70)), (1.0, (0.95, 0.35, 0.58))], k=1.15,
                    shape=[(0.0, 1.0), (0.35, 0.75), (0.75, 0.42), (1.0, 0.30)])
    return M.petal_mat("lotus_petal" + tag, inside, outside, trans=0.40, rough=0.48, spec=0.40, sheen=0.25,
                       veins=dict(n=24, k=0.30, tint=(0.82, 0.46, 0.64), sharp=0.80, dist=2.2, grow=0.8, fade=0.6), glow=glow, mott=0.05,
                       rndv=0.10, bump=0.10, tsat=0.55, base_blush=dict(col=(0.97, 0.88, 0.48), to=0.14, k=0.55),
                       edge=dict(col=(0.86, 0.36, 0.56), k=0.18, **{"from": 0.86}))


def build_lotus(look, seed=11):
    rng = np.random.default_rng(seed)
    pet, sep, sta, rec, carp, stalk, leaf, bud, drops, fstalk = (Acc() for _ in range(10))
    Hf = 0.070                     # the petals' foot above the water
    # the stalk: from below the water up to the flower, leaning a little
    tz = np.linspace(-0.03, Hf - 0.004, 24)
    path = np.stack([0.004 * np.sin((tz + 0.03) * 18), 0.006 * ((tz + 0.03) / (Hf + 0.03)) ** 2, tz], -1)
    V, F, UV = G.tube(path, np.linspace(0.0050, 0.0058, 24), seg=14); fstalk.add(V, F, UV, rnd=0.4)
    # the receptacle (the seed head): an upturned cone, flat on top, the pistils in it as little domes
    pr = np.array([0.0040, 0.0060, 0.0085, 0.0115, 0.0140, 0.0158, 0.0166, 0.0168, 0.0160, 0.0120, 0.0060, 0.0])
    pz = np.array([-0.002, 0.000, 0.003, 0.0065, 0.010, 0.0130, 0.0150, 0.0162, 0.0170, 0.0176, 0.0179, 0.0180])
    V, F, UV = G.lathe(pr, Hf + pz, seg=56); rec.add(V, F, UV, rnd=0.5)
    top = Hf + 0.0180
    n_c = 17
    for k in range(n_c):
        r = 0.0125 * math.sqrt((k + 0.5) / n_c); a = k * 2.39996
        cx, cy = r * math.cos(a), r * math.sin(a)
        V, F, UV = G.sphere(0.0019, 14, 8, c=(cx, cy, top - 0.0004), sz=0.55); carp.add(V, F, UV, rnd=rng.random())
        V, F, UV = G.sphere(0.0007, 10, 6, c=(cx, cy, top + 0.0007), sz=0.8); carp.add(V, F, UV, rnd=0.9)
    # the stamens: many, round the seed head, their filaments pale, their anthers long and gold, a white club at each tip
    n_s = 170
    for k in range(n_s):
        a = k * 2.39996 + rng.uniform(-0.05, 0.05); r0 = 0.0155 + rng.uniform(0, 0.004)
        L = rng.uniform(0.020, 0.028); out = rng.uniform(0.35, 0.95); bend = rng.uniform(0.2, 0.6)
        t = np.linspace(0, 1, 9)
        rr = r0 + L * (out * t + 0.15 * bend * t * t); zz = Hf - 0.0015 + L * (np.sqrt(np.clip(1 - out * out, 0.05, 1)) * t - 0.25 * bend * t * t * out)
        aa = a + 0.08 * rng.uniform(-1, 1) * t
        path = np.stack([rr * np.cos(aa), rr * np.sin(aa), zz], -1)
        rad = np.where(t < 0.42, 0.00028, np.where(t < 0.90, 0.00075, 0.00060))
        rad = np.convolve(np.pad(rad, 1, mode="edge"), [0.25, 0.5, 0.25], "valid")
        V, F, UV = G.tube(path, rad, seg=6); sta.add(V, F, UV, rnd=rng.random())
    # the petals: three rings of them, the inner ones upright and cupped round the heart, the outer opened wide
    rings = [  # (count, length, width, open angle, its spread, bend, cup, foot radius, foot height)
        (5, 0.064, 0.046, math.radians(26), 0.10, (0.26, 0.40), 0.58, 0.011, 0.000),
        (6, 0.071, 0.051, math.radians(43), 0.12, (0.28, 0.34), 0.54, 0.012, -0.002),
        (7, 0.076, 0.054, math.radians(61), 0.12, (0.30, 0.28), 0.50, 0.013, -0.004),
        (6, 0.074, 0.052, math.radians(80), 0.12, (0.28, 0.22), 0.46, 0.013, -0.006)]
    k_all = 0
    for ri, (n, L, W, oa, spr, bend, cup, fr, fz) in enumerate(rings):
        off = rng.uniform(0, math.tau)
        for i in range(n):
            az = off + math.tau * i / n + rng.uniform(-0.18, 0.18)
            Li = L * rng.uniform(0.92, 1.06); Wi = W * rng.uniform(0.90, 1.08); oai = oa + rng.uniform(-spr, spr)
            V, F, UV = G.petal(Li, Wi, "lotus", nu=26, nv=50, cup=cup * rng.uniform(0.9, 1.1), cup_base=0.30,
                               bend=(bend[0] * rng.uniform(0.8, 1.2), bend[1] * rng.uniform(0.8, 1.2)), tipcurl=rng.uniform(0.05, 0.25),
                               rib=0.05, wave=0.04, wave_n=2.5, wob=0.020, rng=rng, edge_curl=0.06, asym=rng.uniform(-0.08, 0.08),
                               twist=rng.uniform(-0.12, 0.12))
            base = np.array([fr * math.cos(az), fr * math.sin(az), Hf + fz])
            pet.add(G.place(V, base, az, oai, roll=rng.uniform(-0.06, 0.06)), F, UV, rnd=rng.random())
            k_all += 1
    # two sepals, small and green-flushed, under the outer ring, bent down
    for i in range(3):
        az = rng.uniform(0, math.tau)
        V, F, UV = G.petal(0.040, 0.030, "sepal", nu=16, nv=24, cup=0.45, bend=(0.3, 0.2), tipcurl=0.2, rib=0.04, wob=0.02, rng=rng)
        sep.add(G.place(V, np.array([0.009 * math.cos(az), 0.009 * math.sin(az), Hf - 0.008]), az, math.radians(rng.uniform(84, 100))), F, UV, rnd=rng.random())
    # its leaves: one great round leaf floating behind it, one smaller one in front of it to the right, a bud on its own stalk
    def leaf_at(R, cx, cy, rot, dish, seed_, zlift=0.003):
        rr = np.random.default_rng(seed_)
        V, F, UV = G.pad(R, slit=0.0001, rng=rr, na=160, nr=26, lift=zlift, rim_up=0.0045, dish=dish, wavy=0.016)
        # a lotus leaf is whole (no slit) and its middle a little lower, its rim waved up and down
        A = np.arctan2(V[:, 1], V[:, 0]); Rr = np.hypot(V[:, 0], V[:, 1]) / R
        V[:, 2] += 0.0022 * np.sin(A * 7 + rr.uniform(0, 6)) * Rr ** 4 + 0.0010 * np.sin(A * 13 + rr.uniform(0, 6)) * Rr ** 5
        V = G.rotz(V, rot) + np.array([cx, cy, 0.0])
        # water left in its middle (where it is low)
        wet = np.clip(1 - Rr / 0.22, 0, 1) ** 1.5
        leaf.add(V, F, UV, rnd=rr.random(), wet=wet)
        return np.array([cx, cy])
    R1 = 0.118
    c1 = leaf_at(R1, -0.072, 0.118, 0.4, 0.003, 5)
    c2 = leaf_at(0.076, 0.122, -0.036, 2.0, 0.002, 6)
    # drops of water on the great leaf (it sheds water: the drops stand round, like quicksilver)
    for k in range(9):
        a = rng.uniform(0, math.tau); r = R1 * rng.uniform(0.25, 0.85)
        x, y = c1[0] + r * math.cos(a), c1[1] + r * math.sin(a); rd = rng.uniform(0.0014, 0.0034)
        V, F, UV = G.sphere(rd, 16, 10, c=(x, y, 0.004 + rd * 0.7), sz=0.75); drops.add(V, F, UV)
    # the bud: a closed pointed bud, pink, on its own stalk to the right, a little behind
    bx, by, bh = 0.085, 0.060, 0.105
    tz = np.linspace(-0.03, bh, 22); path = np.stack([bx + 0.010 * ((tz + 0.03) / (bh + 0.03)) ** 2, by + 0.0 * tz, tz], -1)
    V, F, UV = G.tube(path, 0.0038, seg=12); stalk.add(V, F, UV, rnd=0.6)
    for i in range(7):
        az = math.tau * i / 7 + rng.uniform(-0.1, 0.1)
        V, F, UV = G.petal(0.046, 0.032, "bud", nu=16, nv=30, cup=0.75, cup_base=0.5, bend=(0.15, 0.85), tipcurl=0.3, rib=0.03, wob=0.01, rng=rng)
        bud.add(G.place(V, np.array([bx + 0.010 + 0.003 * math.cos(az), by + 0.003 * math.sin(az), bh - 0.002]), az, math.radians(9), roll=0.0), F, UV, rnd=rng.random())
    objs = {}
    objs["pet"] = pet.obj("petals", lotus_petal_mat(look), "flower")
    budm = lotus_petal_mat(look, "_bud")
    objs["bud"] = bud.obj("bud", budm, "pads")
    objs["sep"] = sep.obj("sepals", M.petal_mat("lotus_sepal", [(0, (0.62, 0.66, 0.40)), (1, (0.78, 0.55, 0.55))],
                                                [(0, (0.45, 0.52, 0.28)), (1, (0.62, 0.45, 0.40))], trans=0.25, rough=0.55, spec=0.35,
                                                veins=dict(n=18, k=0.25, tint=(0.7, 0.75, 0.6)), mott=0.08), "flower")
    gl = dict(stops=[(0, (1.0, 0.75, 0.30)), (1, (1.0, 0.85, 0.55))], k=2.0) if look == "night" else None
    objs["sta"] = sta.obj("stamens", M.along_mat("lotus_stamen", [(0.0, (0.96, 0.92, 0.66)), (0.40, (0.97, 0.86, 0.45)),
                                                                   (0.46, (0.95, 0.74, 0.18)), (0.86, (0.93, 0.70, 0.16)),
                                                                   (0.90, (0.98, 0.95, 0.86)), (1.0, (0.99, 0.97, 0.90))],
                                                  rough=0.55, spec=0.35, trans=0.25, glow=gl), "flower")
    objs["rec"] = rec.obj("receptacle", M.along_mat("lotus_rec", [(0.0, (0.55, 0.62, 0.30)), (0.6, (0.80, 0.80, 0.40)), (0.95, (0.88, 0.84, 0.44)),
                                                                   (1.0, (0.92, 0.86, 0.48))], rough=0.5, spec=0.3, trans=0.1,
                                                   glow=dict(stops=[(0, (1, 0.8, 0.4)), (1, (1, 0.85, 0.5))], k=1.2) if look == "night" else None), "flower")
    objs["carp"] = carp.obj("pistils", M.plain_mat("lotus_carpel", (0.86, 0.82, 0.42), 0.45, 0.35, noise=0.06,
                                                   glow=dict(col=(1.0, 0.8, 0.45), k=1.0) if look == "night" else None), "flower")
    stm = M.plain_mat("lotus_stalk", (0.40, 0.50, 0.24), 0.50, 0.35, noise=0.10, nscale=900, bump=0.15)
    objs["stalk"] = stalk.obj("stalk", stm, "pads")
    objs["fstalk"] = fstalk.obj("fstalk", stm, "flower")
    lf = M.pad_mat("lotus_leaf", [(0.0, (0.60, 0.64, 0.38)), (0.05, (0.42, 0.53, 0.30)), (0.30, (0.27, 0.41, 0.22)), (1.0, (0.25, 0.38, 0.21))],
                   (0.985, (0.36, 0.44, 0.24)), (0.40, 0.46, 0.30), rough=0.58, spec=0.28, veins=22, vein_col=(0.40, 0.52, 0.32),
                   vein_k=0.30, sheen=0.30, sheen_tint=(0.80, 0.90, 0.88), patches=0.14, wet=True)
    objs["leaf"] = leaf.obj("leaves", lf, "pads")
    objs["drops"] = drops.obj("drops", M.glass_mat(), "pads")
    # the stalk under the flower belongs to the flower (it sinks with it): split by height
    anch = {"heart": [0.0, 0.0, Hf + 0.020], "light": [0.0, 0.0, Hf + 0.028], "lightc": [1.0, 0.62, 0.72]}
    if look == "night":
        point((0.0, 0.0, Hf + 0.028), (1.0, 0.62, 0.70), 0.22, 0.010)
    return objs, anch, {"stalk_f": True}


# ---------------------------------------------------------------- the water lily (Nymphaea): white (N. alba) or blue (N. caerulea)
def lily_colours(kind):
    if kind == "white":
        inside = [(0.0, (0.86, 0.88, 0.66)), (0.12, (0.96, 0.97, 0.90)), (0.4, (0.985, 0.985, 0.965)), (1.0, (0.99, 0.99, 0.975))]
        outside = [(0.0, (0.80, 0.84, 0.62)), (0.25, (0.94, 0.95, 0.90)), (1.0, (0.97, 0.97, 0.95))]
        vt = (0.92, 0.94, 0.88); gl = (0.92, 0.96, 1.0)
    else:
        inside = [(0.0, (0.93, 0.93, 0.80)), (0.12, (0.90, 0.93, 0.97)), (0.36, (0.68, 0.79, 0.98)), (0.72, (0.50, 0.64, 0.96)),
                  (1.0, (0.42, 0.54, 0.93))]
        outside = [(0.0, (0.86, 0.88, 0.80)), (0.3, (0.66, 0.77, 0.96)), (1.0, (0.45, 0.56, 0.91))]
        vt = (0.85, 0.88, 0.98); gl = (0.62, 0.78, 1.0)
    return inside, outside, vt, gl


def build_lily(look, kind="white", seed=23):
    rng = np.random.default_rng(seed)
    pet, sep, sta, disc, stalk, pads, drops = (Acc() for _ in range(7))
    inside, outside, vt, glc = lily_colours(kind)
    Hf = 0.004                                   # the flower floats: its foot just over the water
    caer = kind == "blue"
    if caer:
        Hf = 0.022                               # the blue lily holds its flower a little over the water
    # the receptacle under the petals, round, and its stalk down into the water
    tz = np.linspace(-0.03, Hf - 0.002, 16); V, F, UV = G.tube(np.stack([0 * tz, 0 * tz, tz], -1), 0.0055, seg=14); stalk.add(V, F, UV)
    pr = np.array([0.0055, 0.0090, 0.0125, 0.0140, 0.0135, 0.0105]); pz = np.array([-0.004, -0.0015, 0.0015, 0.0045, 0.0070, 0.0090])
    V, F, UV = G.lathe(pr, Hf + pz, seg=40); stalk.add(V, F, UV)
    # four sepals: green outside, pale within, opened wide
    for i in range(4):
        az = math.pi / 4 + math.tau * i / 4 + rng.uniform(-0.08, 0.08)
        L = 0.062 if not caer else 0.058
        V, F, UV = G.petal(L, 0.024, "lily", nu=18, nv=36, cup=0.45, cup_base=0.3, bend=(0.10, -0.12 if not caer else 0.05), tipcurl=0.05,
                           rib=0.05, wob=0.012, rng=rng, keel=0.04)
        oa = math.radians(rng.uniform(93, 98) if not caer else rng.uniform(70, 78))
        sep.add(G.place(V, np.array([0.011 * math.cos(az), 0.011 * math.sin(az), Hf + 0.002]), az, oa), F, UV, rnd=rng.random())
    # the petals: four or five rings, the outer opened flat, the inner more upright
    if not caer:
        rings = [(6, 0.060, 0.026, 76, 0.0115, 0.003), (6, 0.057, 0.025, 62, 0.0105, 0.004), (6, 0.053, 0.023, 48, 0.0095, 0.005),
                 (5, 0.046, 0.020, 34, 0.0085, 0.006)]
    else:
        rings = [(5, 0.060, 0.020, 64, 0.0115, 0.004), (5, 0.058, 0.019, 52, 0.0105, 0.005), (5, 0.054, 0.018, 40, 0.0095, 0.006),
                 (4, 0.048, 0.016, 30, 0.0085, 0.007)]
    for ri, (n, L, W, oa, fr, fz) in enumerate(rings):
        off = math.pi / 4 + (ri + 1) * math.pi / n + rng.uniform(-0.1, 0.1)
        for i in range(n):
            az = off + math.tau * i / n + rng.uniform(-0.12, 0.12)
            Li = L * rng.uniform(0.93, 1.06); Wi = W * rng.uniform(0.9, 1.1); oai = math.radians(oa + rng.uniform(-7, 7))
            V, F, UV = G.petal(Li, Wi, "lily", nu=22, nv=44, cup=rng.uniform(0.35, 0.55), cup_base=0.35,
                               bend=(rng.uniform(0.10, 0.25), rng.uniform(-0.05, 0.20)), tipcurl=rng.uniform(-0.05, 0.12), rib=0.06,
                               wave=0.02, wob=0.014, rng=rng, asym=rng.uniform(-0.08, 0.08), twist=rng.uniform(-0.15, 0.15), keel=0.03)
            pet.add(G.place(V, np.array([fr * math.cos(az), fr * math.sin(az), Hf + fz]), az, oai, roll=rng.uniform(-0.08, 0.08)), F, UV, rnd=rng.random())
    # the stamens: many flat golden stamens curving in toward the middle, the outer ones longer and broader
    n_s = 64 if not caer else 56
    for k in range(n_s):
        a = k * 2.39996 + rng.uniform(-0.04, 0.04); f = k / n_s
        L = 0.017 + 0.008 * f + rng.uniform(-0.002, 0.002); W = 0.0016 + 0.0016 * f
        r0 = 0.0060 + 0.0025 * f
        V, F, UV = G.petal(L, W, "sepal", nu=4, nv=12, cup=0.3, cup_base=0.2, bend=(-0.6 - 0.4 * (1 - f), -0.6), tipcurl=-0.3, rib=0.0, wob=0.0, rng=rng)
        oa = math.radians(28 + 22 * f + rng.uniform(-6, 6))
        sta.add(G.place(V, np.array([r0 * math.cos(a), r0 * math.sin(a), Hf + 0.007]), a, oa), F, UV, rnd=rng.random())
    # the stigma's disc in the middle, its rays
    V, F, UV = G.lathe(np.array([0.0062, 0.0058, 0.0040, 0.0015, 0.0]), Hf + 0.007 + np.array([0.0, 0.0012, 0.0016, 0.0011, 0.0008]), seg=36)
    disc.add(V, F, UV)
    # the pads: three, on the water about it, one behind, one beside, one small in front
    for (R, cx, cy, rot, sd) in ((0.080, -0.046, 0.090, 2.2, 31), (0.071, 0.096, 0.051, -0.6, 32), (0.049, 0.069, -0.068, 0.9, 33),
                                 (0.059, -0.106, -0.012, -2.4, 34)):
        rr = np.random.default_rng(sd)
        V, F, UV = G.pad(R, slit=math.radians(rr.uniform(9, 14)), rng=rr, na=150, nr=22, lift=0.0012, rim_up=0.0045)
        V = G.rotz(V, rot) + np.array([cx, cy, 0.0]); pads.add(V, F, UV, rnd=rr.random())
        for k in range(int(rr.integers(2, 6))):
            a_ = rr.uniform(0.4, math.tau - 0.4); r_ = R * rr.uniform(0.3, 0.8); a_ += rot
            rd = rr.uniform(0.0012, 0.0028); x_, y_ = cx + r_ * math.cos(a_), cy + r_ * math.sin(a_)
            V2, F2, UV2 = G.sphere(rd, 14, 8, c=(x_, y_, 0.0016 + rd * 0.55), sz=0.6); drops.add(V2, F2, UV2)
    gk = 0.70 if look == "night" else 0
    glow = dict(stops=[(0.0, (1.0, 0.95, 0.78)), (0.4, glc), (1.0, glc)], k=gk, shape=[(0.0, 1.0), (0.4, 0.70), (1.0, 0.32)]) if gk else None
    objs = {}
    objs["pet"] = pet.obj("petals", M.petal_mat("lily_petal_" + kind, inside, outside, trans=0.50, rough=0.34, spec=0.50, sheen=0.10,
                                                veins=dict(n=26, k=0.12, tint=vt, sharp=0.86, dist=0.8, grow=0.5), glow=glow, mott=0.03,
                                                rndv=0.06, bump=0.06, tsat=0.35), "flower")
    sep_in = [(0, (0.78, 0.84, 0.62)), (1, (0.92, 0.94, 0.88) if not caer else (0.78, 0.84, 0.94))]
    sep_out = [(0, (0.30, 0.42, 0.18)), (0.7, (0.34, 0.46, 0.20)), (1, (0.40, 0.44, 0.24))]
    objs["sep"] = sep.obj("sepals", M.petal_mat("lily_sepal_" + kind, sep_in, sep_out, trans=0.25, rough=0.40, spec=0.45,
                                                veins=dict(n=16, k=0.2, tint=(0.75, 0.8, 0.7)), mott=0.10, rndv=0.08), "flower")
    gl2 = dict(stops=[(0, (1.0, 0.80, 0.35)), (1, (1.0, 0.90, 0.55))], k=2.2) if look == "night" else None
    stc = [(0.0, (0.96, 0.80, 0.24)), (0.6, (0.98, 0.84, 0.30)), (1.0, (0.99, 0.90, 0.48))]
    if caer:
        stc = [(0.0, (0.96, 0.80, 0.24)), (0.55, (0.98, 0.84, 0.30)), (0.85, (0.90, 0.88, 0.62)), (1.0, (0.62, 0.70, 0.94))]
    objs["sta"] = sta.obj("stamens", M.along_mat("lily_stamen_" + kind, stc, rough=0.45, spec=0.40, trans=0.30, glow=gl2), "flower")
    objs["disc"] = disc.obj("disc", M.plain_mat("lily_disc", (0.96, 0.82, 0.30), 0.45, 0.4, noise=0.05,
                                                 glow=dict(col=(1.0, 0.85, 0.4), k=1.5) if look == "night" else None), "flower")
    objs["stalk"] = stalk.obj("foot", M.plain_mat("lily_foot", (0.36, 0.44, 0.20), 0.5, 0.4, noise=0.08), "flower")
    top = [(0.0, (0.22, 0.36, 0.13)), (0.5, (0.20, 0.36, 0.12)), (1.0, (0.20, 0.34, 0.11))]
    if caer:
        top = [(0.0, (0.24, 0.38, 0.15)), (0.5, (0.22, 0.37, 0.14)), (1.0, (0.24, 0.35, 0.14))]
    pm = M.pad_mat("lily_pad_" + kind, top, (0.978, (0.42, 0.24, 0.14)), (0.42, 0.14, 0.16), rough=0.34, spec=0.32, veins=40,
                   vein_col=(0.30, 0.46, 0.19), vein_k=0.35, patches=0.14, coat=0.0)
    objs["pads"] = pads.obj("pads", pm, "pads")
    objs["drops"] = drops.obj("drops", M.glass_mat(), "pads")
    anch = {"heart": [0.0, 0.0, Hf + 0.012], "light": [0.0, 0.0, Hf + 0.018], "lightc": list(glc)}
    if look == "night":
        point((0.0, 0.0, Hf + 0.018), glc, 0.12, 0.010)
    return objs, anch, {}


# ---------------------------------------------------------------- the dahlia (Dahlia), red: Mexico's flower, as on Xochimilco's canals
def leaflet(L, W, rng, teeth=9):
    """a dahlia's leaflet: ovate, pointed, its edge toothed"""
    V, F, UV = G.petal(L, W, "sepal", nu=14, nv=28, cup=0.18, cup_base=0.1, bend=(0.05, -0.10), tipcurl=-0.05, rib=0.10, wob=0.015, rng=rng)
    u = UV[:, 0] * 2 - 1; v = UV[:, 1]
    tooth = 0.10 * np.abs(np.sin(v * teeth * math.pi)) ** 0.6 * (np.abs(u) > 0.92) * G.ss(0.1, 0.3, v)
    V[:, 0] *= 1 + tooth
    return V, F, UV


def build_dahlia(look, seed=41):
    rng = np.random.default_rng(seed)
    flo, ctr, stem, leaves = (Acc() for _ in range(4))
    Hf = 0.012                                   # the head floats, its outer florets on the water
    n = 170
    for k in range(n):
        f = (k + 1) / n                          # 0 at the middle, 1 at the rim
        az = k * 2.39996 + rng.uniform(-0.03, 0.03)
        L = 0.009 + 0.046 * f ** 0.7; W = L * (0.66 - 0.16 * f)
        oa = math.radians(6 + 104 * f ** 1.15 + rng.uniform(-4, 4))
        r0 = 0.0015 + 0.011 * f ** 0.8
        cup = 1.05 - 0.60 * f; bend = (-0.15 - 0.45 * f, -0.15 * f) if f > 0.4 else (0.45 - 0.7 * f, 0.5 * (1 - f))
        V, F, UV = G.petal(L, W, "round", nu=12, nv=22, cup=cup, cup_base=0.7, bend=bend, tipcurl=0.12 - 0.22 * f, rib=0.08, wob=0.010,
                           rng=rng, edge_curl=-0.06 * f, asym=rng.uniform(-0.05, 0.05))
        base = np.array([r0 * math.cos(az), r0 * math.sin(az), Hf + 0.010 * (1 - f) ** 1.5])
        flo.add(G.place(V, base, az, oa), F, UV, rnd=rng.random())
    # the closed florets at its very middle: small tight buds
    for k in range(30):
        r = 0.0035 * math.sqrt((k + 0.5) / 30); a = k * 2.39996
        V, F, UV = G.sphere(0.0011, 10, 6, c=(r * math.cos(a), r * math.sin(a), Hf + 0.0125), sz=1.3); ctr.add(V, F, UV, rnd=rng.random())
    # its green bracts under the head, its stem going down into the water
    tz = np.linspace(-0.03, Hf, 12); V, F, UV = G.tube(np.stack([0 * tz + 0.002, 0 * tz, tz], -1), 0.0035, seg=10); stem.add(V, F, UV)
    # two leaves (each of five leaflets) lying on the water beside it
    for (cx, cy, rot, sd) in ((-0.070, 0.050, 2.6, 51), (0.080, 0.045, 0.5, 52)):
        rr = np.random.default_rng(sd)
        for j, (dx, dy, aa, sc) in enumerate(((0, 0, 0, 1.0), (-0.020, -0.012, 0.9, 0.75), (0.020, -0.012, -0.9, 0.75), (-0.030, -0.035, 1.3, 0.6),
                                             (0.030, -0.035, -1.3, 0.6))):
            V, F, UV = leaflet(0.050 * sc, 0.028 * sc, rr)
            V = G.place(V, np.array([0, 0, 0.0016]), 0.0, math.radians(90))      # lying flat, pointing +x... then turned
            V = G.rotz(V, aa + math.pi / 2)
            V = V + np.array([dx, dy, 0.0])
            V = G.rotz(V, rot) + np.array([cx, cy, 0])
            leaves.add(V, F, UV, rnd=rr.random())
    gl = dict(stops=[(0.0, (1.0, 0.45, 0.30)), (1.0, (1.0, 0.25, 0.22))], k=1.3, shape=[(0.0, 1.0), (0.6, 0.6), (1.0, 0.35)]) if look == "night" else None
    pm = M.petal_mat("dahlia_ray", [(0.0, (0.52, 0.03, 0.07)), (0.30, (0.76, 0.06, 0.10)), (1.0, (0.86, 0.11, 0.13))],
                     [(0.0, (0.60, 0.06, 0.10)), (1.0, (0.86, 0.16, 0.18))], trans=0.34, rough=0.55, spec=0.35, sheen=0.60,
                     veins=dict(n=7, k=0.20, tint=(0.75, 0.6, 0.65), sharp=0.75, dist=0.6, grow=0.3), glow=gl, mott=0.05, rndv=0.12, bump=0.05, tsat=0.6)
    objs = {"flo": flo.obj("florets", pm, "flower"),
            "ctr": ctr.obj("buds", M.plain_mat("dahlia_bud", (0.45, 0.06, 0.06), 0.5, 0.3, sheen=0.5,
                                                glow=dict(col=(1.0, 0.4, 0.3), k=1.2) if look == "night" else None), "flower"),
            "stem": stem.obj("stem", M.plain_mat("dahlia_stem", (0.28, 0.36, 0.16), 0.5, 0.3, noise=0.08), "flower"),
            "leaves": leaves.obj("leaves", M.pad_mat("dahlia_leaf", [(0, (0.16, 0.30, 0.10)), (1, (0.17, 0.30, 0.10))], (0.99, (0.18, 0.28, 0.10)),
                                                     (0.30, 0.40, 0.22), rough=0.40, spec=0.40, veins=8, vein_col=(0.26, 0.40, 0.16), vein_k=0.3,
                                                     patches=0.10), "pads")}
    anch = {"heart": [0.0, 0.0, Hf + 0.015], "light": [0.0, 0.0, Hf + 0.020], "lightc": [1.0, 0.36, 0.28]}
    if look == "night":
        point((0.0, 0.0, Hf + 0.022), (1.0, 0.40, 0.30), 0.25, 0.010)
    return objs, anch, {}


# ---------------------------------------------------------------- the hibiscus (Hibiscus rosa-sinensis), red, fallen on the water
def build_hibiscus(look, seed=61):
    rng = np.random.default_rng(seed)
    pet, col, anth, stig, cal, leaves = (Acc() for _ in range(6))
    Hf = 0.010
    # five broad petals, overlapping, their edges ruffled, opened wide (a fallen flower lies open on the water)
    off = rng.uniform(0, math.tau)
    for i in range(5):
        az = off + math.tau * i / 5 + rng.uniform(-0.06, 0.06)
        V, F, UV = G.petal(0.066 * rng.uniform(0.96, 1.04), 0.062 * rng.uniform(0.95, 1.05), "round", nu=30, nv=50, cup=0.20, cup_base=0.55,
                           bend=(0.40, -0.32), tipcurl=-0.08, rib=0.05, wave=0.045, wave_n=4.0, wob=0.016, rng=rng, edge_curl=-0.05,
                           asym=0.14, twist=0.10)
        pet.add(G.place(V, np.array([0.004 * math.cos(az), 0.004 * math.sin(az), Hf]), az, math.radians(rng.uniform(63, 69)), roll=0.14), F, UV, rnd=rng.random())
    # the staminal column: long, red, rising out of the heart and leaning, gold anthers along its top, five stigma pads at its tip
    t = np.linspace(0, 1, 30); lean = math.radians(38); az = off + 0.9
    path = np.stack([0.070 * t * math.sin(lean) * math.cos(az) + 0.006 * t * t, 0.070 * t * math.sin(lean) * math.sin(az),
                     Hf + 0.004 + 0.070 * t * math.cos(lean) - 0.012 * t * t], -1)
    V, F, UV = G.tube(path, np.linspace(0.0020, 0.0011, 30), seg=10); col.add(V, F, UV)
    for k in range(34):
        f = rng.uniform(0.55, 0.92); i = int(f * 29); p0 = path[i]; d = rng.normal(size=3); d /= np.linalg.norm(d)
        tip = p0 + d * rng.uniform(0.003, 0.005)
        V, F, UV = G.tube(np.linspace(p0, tip, 4), 0.00028, seg=5); anth.add(V, F, UV)
        V, F, UV = G.sphere(0.0010, 8, 6, c=tuple(tip), sz=0.7); anth.add(V, F, UV, rnd=0.95)
    tipp = path[-1]; tdir = (path[-1] - path[-4]); tdir /= np.linalg.norm(tdir)
    for k in range(5):
        a = math.tau * k / 5; side = np.cross(tdir, [0, 0, 1.0]); side /= np.linalg.norm(side); up = np.cross(side, tdir)
        d = tdir * 0.6 + (side * math.cos(a) + up * math.sin(a)) * 0.8; d /= np.linalg.norm(d)
        q = tipp + d * 0.006
        V, F, UV = G.tube(np.linspace(tipp, q, 4), 0.00045, seg=6); stig.add(V, F, UV)
        V, F, UV = G.sphere(0.0015, 10, 6, c=tuple(q), sz=0.8); stig.add(V, F, UV)
    # its green calyx under the petals
    for i in range(5):
        az2 = off + math.tau * (i + 0.5) / 5
        V, F, UV = G.petal(0.020, 0.010, "sepal", nu=8, nv=12, cup=0.5, bend=(0.2, 0.1), rib=0.05, wob=0.01, rng=rng)
        cal.add(G.place(V, np.array([0.003 * math.cos(az2), 0.003 * math.sin(az2), Hf - 0.004]), az2, math.radians(35)), F, UV)
    tz = np.linspace(-0.03, Hf - 0.002, 10); V, F, UV = G.tube(np.stack([0 * tz, 0 * tz, tz], -1), 0.0030, seg=10); cal.add(V, F, UV)
    # two glossy leaves floating beside it, toothed
    for (cx, cy, rot, sd, L) in ((-0.075, 0.055, 2.5, 71, 0.085), (0.080, 0.050, 0.6, 72, 0.070)):
        rr = np.random.default_rng(sd)
        V, F, UV = leaflet(L, L * 0.62, rr, teeth=14)
        V = G.place(V, np.array([0, 0, 0.0016]), 0.0, math.radians(90)); V = G.rotz(V, rot) + np.array([cx, cy, 0])
        leaves.add(V, F, UV, rnd=rr.random())
    gl = dict(stops=[(0.0, (1.0, 0.55, 0.40)), (0.5, (1.0, 0.30, 0.28)), (1.0, (1.0, 0.25, 0.25))], k=1.4,
              shape=[(0.0, 1.0), (0.35, 0.65), (1.0, 0.35)]) if look == "night" else None
    pm = M.petal_mat("hibiscus_petal", [(0.0, (0.42, 0.02, 0.06)), (0.16, (0.55, 0.03, 0.07)), (0.24, (0.80, 0.06, 0.10)), (1.0, (0.88, 0.10, 0.12))],
                     [(0.0, (0.60, 0.10, 0.12)), (1.0, (0.86, 0.16, 0.16))], trans=0.38, rough=0.42, spec=0.45, sheen=0.25,
                     veins=dict(n=30, k=0.28, tint=(0.70, 0.50, 0.55), sharp=0.80, dist=1.6, grow=0.4, fade=0.5), glow=gl, mott=0.05, rndv=0.08,
                     bump=0.12, tsat=0.6)
    g2 = lambda c, k: dict(col=c, k=k) if look == "night" else None
    objs = {"pet": pet.obj("petals", pm, "flower"),
            "col": col.obj("column", M.along_mat("hib_column", [(0, (0.80, 0.12, 0.14)), (1, (0.85, 0.18, 0.18))], rough=0.45, spec=0.4, trans=0.2,
                                                   glow=dict(stops=[(0, (1, 0.3, 0.25)), (1, (1, 0.35, 0.3))], k=1.0) if look == "night" else None), "flower"),
            "anth": anth.obj("anthers", M.plain_mat("hib_anther", (0.98, 0.76, 0.20), 0.5, 0.3, glow=g2((1.0, 0.8, 0.4), 1.6)), "flower"),
            "stig": stig.obj("stigma", M.plain_mat("hib_stigma", (0.72, 0.06, 0.12), 0.5, 0.3, sheen=0.6, glow=g2((1.0, 0.3, 0.3), 1.0)), "flower"),
            "cal": cal.obj("calyx", M.plain_mat("hib_calyx", (0.24, 0.36, 0.12), 0.45, 0.4, noise=0.08), "flower"),
            "leaves": leaves.obj("leaves", M.pad_mat("hib_leaf", [(0, (0.10, 0.24, 0.07)), (1, (0.11, 0.25, 0.08))], (0.99, (0.12, 0.24, 0.07)),
                                                     (0.26, 0.38, 0.18), rough=0.18, spec=0.55, veins=10, vein_col=(0.22, 0.38, 0.14), vein_k=0.35,
                                                     patches=0.08), "pads")}
    anch = {"heart": [0.0, 0.0, Hf + 0.010], "light": [0.0, 0.0, Hf + 0.016], "lightc": [1.0, 0.30, 0.28]}
    if look == "night":
        point((0.0, 0.0, Hf + 0.016), (1.0, 0.35, 0.30), 0.25, 0.010)
    return objs, anch, {}


# ---------------------------------------------------------------- Velaris: the moonflower (Ipomoea alba) and the night-blooming cereus
def tilt_x(V, a, lift):
    """turned about x so that its face (+z) leans toward the eye (-y) by a; then raised by lift"""
    return G.rot_axis(V, (1, 0, 0), a) + np.array([0, 0, lift])


def moon_mat(name, look, glow_col=(0.86, 0.93, 1.0)):
    t = M.NT(name)
    x, y, _ = t.uv(); geo = t.n("ShaderNodeNewGeometry")
    # its five pale bands (the folds from its throat to its five points) and its green-gold throat
    d = t.math("ABSOLUTE", t.math("SUBTRACT", t.math("FRACT", t.math("ADD", t.math("MULTIPLY", x, 5.0), 0.5)), 0.5))
    band = t.math("MULTIPLY", t.maprange(d, 0.10, 0.0), t.maprange(y, 1.0, 0.50, 0.25, 1.0))
    col = t.ramp(y, [(0.0, (0.86, 0.90, 0.56)), (0.12, (0.92, 0.95, 0.74)), (0.26, (0.97, 0.98, 0.94)), (1.0, (0.985, 0.985, 0.975))])
    col = t.mix(t.math("MULTIPLY", band, 0.90), col, M.lin((0.84, 0.91, 0.64)))
    col = t.mix(geo.outputs["Backfacing"], col, t.mix(0.35, col, M.lin((0.85, 0.90, 0.72))))
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 140.0; nz.inputs["Detail"].default_value = 4.0
    tc = t.n("ShaderNodeTexCoord"); t.ln(tc.outputs["Object"], nz.inputs["Vector"])
    col = t.mix(1.0, col, M._grey(t, t.math("ADD", 0.97, t.math("MULTIPLY", nz.outputs["Fac"], 0.06))), "MULTIPLY")
    b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.10; b.inputs["Distance"].default_value = 0.0004; t.ln(nz.outputs["Fac"], b.inputs["Height"])
    emis = emis_k = None
    if look == "night":
        emis = t.mix(0.5, col, M.lin(glow_col)); emis_k = t.math("MULTIPLY", t.vramp(y, [(0.0, 1.0), (0.4, 0.65), (1.0, 0.32)]), 0.75)
    pb = t.principled(col, 0.38, 0.45, 0.20, normal=b.outputs["Normal"], emis=emis, emis_k=emis_k)
    tr = t.n("ShaderNodeBsdfTranslucent"); t.ln(col, tr.inputs["Color"])
    mx = t.n("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = 0.48; t.ln(pb, mx.inputs[1]); t.ln(tr.outputs[0], mx.inputs[2])
    return t.done(mx.outputs[0])


def heart_leaf(R, rng, slit=0.30):
    V, F, UV = G.pad(R, slit=slit, rng=rng, na=120, nr=18, lift=0.0014, rim_up=0.002, wavy=0.010)
    A = np.arctan2(V[:, 1], V[:, 0]); k = 1 + 0.55 * np.clip(np.cos(A - math.pi), 0, 1) ** 5      # drawn out to a point opposite its notch
    V[:, 0] *= k; V[:, 1] *= np.where(np.cos(A - math.pi) > 0, 1 - 0.12 * np.clip(np.cos(A - math.pi), 0, 1) ** 2, 1.0)
    return V, F, UV


def build_moonflower(look, seed=81):
    rng = np.random.default_rng(seed)
    limb, tube, leaves = Acc(), Acc(), Acc()
    R = 0.064; na, nr = 200, 34
    TH, RR = np.meshgrid(np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nr + 1))
    lobe = 1 + 0.065 * np.cos(5 * TH) + 0.015 * np.cos(10 * TH) + 0.05 * np.maximum(0, np.cos(5 * TH)) ** 14
    rad = R * (0.06 + 0.94 * RR) * lobe
    X, Y = rad * np.cos(TH), rad * np.sin(TH)
    dth = np.abs(((TH * 5 / math.tau + 0.5) % 1.0) - 0.5) * math.tau / 5
    Z = 0.030 * RR ** 1.45 + 0.0034 * RR * np.exp(-(dth / 0.06) ** 2) - 0.0012 * RR * (1 - np.exp(-(dth / 0.30) ** 2)) \
        - 0.012 * np.clip(1 - RR / 0.16, 0, 1) ** 2 - 0.005 * G.ss(0.86, 1.0, RR)
    Z += 0.0030 * np.sin(5 * TH + 1.3) * RR ** 3 + 0.0012 * np.sin(13 * TH + 0.4) * RR ** 4
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); UV = np.stack([TH / math.tau, RR], -1).reshape(-1, 2)
    F = G.grid_faces(nr, na, flip=True)
    tilt = math.radians(38)
    limb.add(tilt_x(V, tilt, 0.044), F, UV)
    # its long green tube, back and down into the water
    t = np.linspace(0, 1, 20); path = np.stack([0 * t, 0.10 * t, -0.010 - 0.050 * t], -1)
    path = tilt_x(path, tilt, 0.044)
    V2, F2, UV2 = G.tube(path, np.linspace(0.0045, 0.0032, 20), seg=12); tube.add(V2, F2, UV2)
    for (R2, cx, cy, rot, sd) in ((0.060, -0.085, 0.040, 0.3, 91), (0.050, 0.090, 0.030, 2.6, 92)):
        rr = np.random.default_rng(sd); V3, F3, UV3 = heart_leaf(R2, rr); leaves.add(G.rotz(V3, rot) + np.array([cx, cy, 0]), F3, UV3, rnd=rr.random())
    objs = {"limb": limb.obj("limb", moon_mat("moon_limb", look), "flower"),
            "tube": tube.obj("tube", M.plain_mat("moon_tube", (0.62, 0.72, 0.42), 0.45, 0.4, trans=0.2, noise=0.05), "flower"),
            "leaves": leaves.obj("leaves", M.pad_mat("moon_leaf", [(0, (0.17, 0.32, 0.11)), (1, (0.18, 0.33, 0.12))], (0.99, (0.20, 0.32, 0.12)),
                                                     (0.30, 0.40, 0.22), rough=0.35, spec=0.40, veins=14, vein_col=(0.28, 0.44, 0.18), vein_k=0.3), "pads")}
    hc = [0.0, -0.020, 0.044 + 0.026]
    anch = {"heart": hc, "light": hc, "lightc": [0.80, 0.88, 1.0]}
    if look == "night":
        point(tuple(np.array(hc) + np.array([0, -0.012, 0.004])), (0.85, 0.92, 1.0), 0.10, 0.010)
    return objs, anch, {}


def build_cereus(look, seed=83):
    rng = np.random.default_rng(seed)
    inner, outer, sta, sty, tube, leaves = (Acc() for _ in range(6))
    tilt = math.radians(42); lift = 0.040
    def put(V):
        return tilt_x(V, tilt, lift)
    for ri, (n, L, W, oa, fr) in enumerate(((9, 0.064, 0.024, 26, 0.009), (10, 0.068, 0.025, 42, 0.011), (11, 0.070, 0.024, 58, 0.013))):
        off = rng.uniform(0, math.tau)
        for i in range(n):
            az = off + math.tau * i / n + rng.uniform(-0.1, 0.1)
            V, F, UV = G.petal(L * rng.uniform(0.94, 1.05), W * rng.uniform(0.9, 1.1), "lily", nu=18, nv=36, cup=0.5, cup_base=0.4,
                               bend=(0.15, 0.30 - 0.15 * ri), tipcurl=0.10, rib=0.05, wob=0.012, rng=rng, twist=rng.uniform(-0.1, 0.1))
            inner.add(put(G.place(V, np.array([fr * math.cos(az), fr * math.sin(az), 0.0]), az, math.radians(oa + rng.uniform(-5, 5)))), F, UV, rnd=rng.random())
    off = rng.uniform(0, math.tau)
    for i in range(16):
        az = off + math.tau * i / 16 + rng.uniform(-0.08, 0.08)
        V, F, UV = G.petal(0.070 * rng.uniform(0.9, 1.08), 0.0075, "lily", nu=8, nv=30, cup=0.4, bend=(0.2, -0.9), tipcurl=-0.3, rib=0.04,
                           wob=0.006, rng=rng, twist=rng.uniform(-0.3, 0.3))
        outer.add(put(G.place(V, np.array([0.014 * math.cos(az), 0.014 * math.sin(az), -0.004]), az, math.radians(rng.uniform(78, 96)))), F, UV, rnd=rng.random())
    for k in range(60):
        a = k * 2.39996; r0 = 0.007 + 0.004 * rng.random(); L = rng.uniform(0.028, 0.040)
        t = np.linspace(0, 1, 8); rr = r0 + L * 0.35 * t; zz = 0.002 + L * t - 0.25 * L * t * t
        path = np.stack([rr * np.cos(a), rr * np.sin(a), zz], -1)
        V, F, UV = G.tube(put(path), 0.00022, seg=5); sta.add(V, F, UV)
        V, F, UV = G.sphere(0.0008, 8, 5, c=tuple(put(path[-1:])[0]), sz=0.7); sta.add(V, F, UV, rnd=0.9)
    t = np.linspace(0, 1, 12); path = np.stack([0.002 * t, 0.003 * t, 0.002 + 0.048 * t], -1)
    V, F, UV = G.tube(put(path), 0.0007, seg=6); sty.add(V, F, UV)
    tip = put(path[-1:])[0]
    for k in range(12):
        a = math.tau * k / 12; d = np.array([math.cos(a), math.sin(a), 0.5]); d /= np.linalg.norm(d)
        q = put(path[-1:] + d * 0.006)[0]
        V, F, UV = G.tube(np.linspace(tip, q, 4), 0.0005, seg=5); sty.add(V, F, UV)
    t = np.linspace(0, 1, 24); path = np.stack([0 * t, 0.012 * t + 0.05 * t * t, -0.006 - 0.11 * t], -1)
    V, F, UV = G.tube(put(path), np.linspace(0.0060, 0.0040, 24), seg=12); tube.add(V, F, UV)
    for (cx, cy, rot, sd, L) in ((-0.085, 0.050, 2.8, 95, 0.11), (0.090, 0.035, 0.4, 96, 0.10)):
        rr = np.random.default_rng(sd)
        V, F, UV = G.petal(L, L * 0.28, "lily", nu=12, nv=30, cup=0.10, bend=(0.0, 0.0), rib=0.08, wave=0.06, wave_n=6, wob=0.01, rng=rr)
        V = G.place(V, np.array([0, 0, 0.0015]), 0.0, math.radians(90)); leaves.add(G.rotz(V, rot) + np.array([cx, cy, 0]), F, UV, rnd=rr.random())
    gl = dict(stops=[(0.0, (1.0, 0.96, 0.84)), (1.0, (0.92, 0.95, 1.0))], k=0.70, shape=[(0.0, 1.0), (0.5, 0.6), (1.0, 0.3)]) if look == "night" else None
    objs = {"inner": inner.obj("inner", M.petal_mat("cereus_in", [(0.0, (0.90, 0.92, 0.80)), (0.2, (0.97, 0.97, 0.95)), (1.0, (0.99, 0.99, 0.98))],
                                                     [(0.0, (0.86, 0.88, 0.76)), (1.0, (0.96, 0.96, 0.93))], trans=0.50, rough=0.34, spec=0.5, sheen=0.1,
                                                     veins=dict(n=20, k=0.08, tint=(0.92, 0.94, 0.9)), glow=gl, mott=0.03), "flower"),
            "outer": outer.obj("outer", M.petal_mat("cereus_out", [(0.0, (0.86, 0.76, 0.52)), (0.5, (0.86, 0.56, 0.30)), (1.0, (0.70, 0.36, 0.20))],
                                                     [(0.0, (0.80, 0.64, 0.40)), (1.0, (0.62, 0.30, 0.18))], trans=0.35, rough=0.4, spec=0.4,
                                                     glow=dict(stops=[(0, (1, 0.8, 0.55)), (1, (1, 0.6, 0.35))], k=0.25) if look == "night" else None), "flower"),
            "sta": sta.obj("stamens", M.along_mat("cereus_sta", [(0, (0.95, 0.94, 0.86)), (0.9, (0.96, 0.94, 0.84)), (1, (0.98, 0.92, 0.66))], rough=0.5,
                                                  glow=dict(stops=[(0, (1, 0.95, 0.85)), (1, (1, 0.92, 0.7))], k=0.6) if look == "night" else None), "flower"),
            "sty": sty.obj("style", M.plain_mat("cereus_sty", (0.96, 0.95, 0.88), 0.5, 0.4), "flower"),
            "tube": tube.obj("tube", M.plain_mat("cereus_tube", (0.55, 0.40, 0.26), 0.45, 0.4, noise=0.08), "flower"),
            "leaves": leaves.obj("leaves", M.pad_mat("cereus_leaf", [(0, (0.20, 0.36, 0.12)), (1, (0.22, 0.37, 0.13))], (0.99, (0.22, 0.34, 0.12)),
                                                     (0.30, 0.42, 0.22), rough=0.30, spec=0.45, veins=6, vein_col=(0.30, 0.46, 0.20), vein_k=0.3), "pads")}
    hc = list(put(np.array([[0, 0, 0.010]]))[0])
    anch = {"heart": hc, "light": hc, "lightc": [1.0, 0.95, 0.86]}
    if look == "night":
        point(tuple(hc), (1.0, 0.95, 0.86), 0.10, 0.010)
    return objs, anch, {}


# ---------------------------------------------------------------- the Minoan town: the Madonna lily (Lilium candidum), as on its frescoes
def build_mlily(look, seed=87):
    rng = np.random.default_rng(seed)
    tep, sta, anth, sty, stem, leaves = (Acc() for _ in range(6))
    ax = np.array([-0.35, -0.62, 0.70]); ax /= np.linalg.norm(ax)       # the trumpet's axis: up, toward the eye, a little left
    base = np.array([0.012, 0.030, 0.012])
    # its frame: local z along the axis
    zz = ax; xx = np.cross([0, 0, 1.0], zz); xx /= np.linalg.norm(xx); yy = np.cross(zz, xx)
    def put(V):
        return base + V[:, :1] * xx + V[:, 1:2] * yy + V[:, 2:3] * zz
    for i in range(6):
        az = math.tau * i / 6 + (0.0 if i % 2 == 0 else 0.10) + rng.uniform(-0.06, 0.06)
        L = 0.078 if i % 2 == 0 else 0.074; W = 0.024 if i % 2 == 0 else 0.028
        V, F, UV = G.petal(L, W, "lily", nu=20, nv=48, cup=0.55, cup_base=0.65, bend=(0.10, -1.75), tipcurl=-0.55, rib=0.10, wave=0.03,
                           wob=0.010, rng=rng, twist=rng.uniform(-0.1, 0.1))
        tep.add(put(G.place(V, np.array([0.0035 * math.cos(az), 0.0035 * math.sin(az), 0.0]), az, math.radians(14))), F, UV, rnd=rng.random())
    for i in range(6):
        az = math.tau * i / 6 + 0.5; L = 0.060
        t = np.linspace(0, 1, 10); rr = 0.002 + L * 0.30 * t ** 1.5; z = L * t
        path = np.stack([rr * np.cos(az), rr * np.sin(az), z], -1)
        V, F, UV = G.tube(put(path), 0.00045, seg=6); sta.add(V, F, UV)
        tip = put(path[-1:])[0]; d = put(path[-1:] + np.array([[math.cos(az + 1.4) * 0.006, math.sin(az + 1.4) * 0.006, 0.0]]))[0]
        V, F, UV = G.tube(np.linspace(tip - (d - tip) * 0.5, d, 6), 0.0014, seg=8); anth.add(V, F, UV)
    t = np.linspace(0, 1, 10); path = np.stack([0.001 * t, -0.002 * t, 0.068 * t], -1)
    V, F, UV = G.tube(put(path), 0.0008, seg=6); sty.add(V, F, UV)
    V, F, UV = G.sphere(0.0022, 10, 6, c=tuple(put(path[-1:])[0]), sz=0.7); sty.add(V, F, UV)
    # its stem lying on the water behind it, with its narrow leaves
    t = np.linspace(0, 1, 20); path = base + np.stack([0.02 + 0.10 * t, 0.04 + 0.05 * t, -0.010 - 0.002 * t], -1) * np.array([1, 1, 1])
    path[:, 2] = np.minimum(path[:, 2], 0.004)
    path = np.vstack([put(np.array([[0, 0, -0.012]])), path])
    V, F, UV = G.tube(path, 0.0028, seg=10); stem.add(V, F, UV)
    for k in range(7):
        f = (k + 1) / 8; p0 = base + np.array([0.02 + 0.10 * f, 0.04 + 0.05 * f, 0.0]); p0[2] = 0.002
        V, F, UV = G.petal(0.055, 0.010, "lily", nu=8, nv=24, cup=0.25, bend=(0.0, 0.0), rib=0.08, wob=0.008, rng=rng)
        az = math.atan2(0.05, 0.10) + (1 if k % 2 else -1) * rng.uniform(0.6, 1.2)
        V = G.place(V, np.zeros(3), 0.0, math.radians(90)); V = G.rotz(V, az) + p0; leaves.add(V, F, UV, rnd=rng.random())
    gl = dict(stops=[(0.0, (1.0, 0.98, 0.84)), (1.0, (0.96, 0.97, 1.0))], k=0.70, shape=[(0.0, 1.0), (0.5, 0.55), (1.0, 0.30)]) if look == "night" else None
    objs = {"tep": tep.obj("tepals", M.petal_mat("mlily_tepal", [(0.0, (0.80, 0.86, 0.56)), (0.12, (0.93, 0.95, 0.84)), (0.35, (0.985, 0.985, 0.975)),
                                                                   (1.0, (0.99, 0.99, 0.985))],
                                                  [(0.0, (0.74, 0.82, 0.52)), (0.3, (0.94, 0.95, 0.90)), (1.0, (0.97, 0.97, 0.95))], trans=0.45,
                                                  rough=0.30, spec=0.5, sheen=0.12, veins=dict(n=16, k=0.10, tint=(0.9, 0.93, 0.86), sharp=0.85),
                                                  glow=gl, mott=0.03), "flower"),
            "sta": sta.obj("filaments", M.plain_mat("mlily_fil", (0.90, 0.93, 0.80), 0.4, 0.4, trans=0.3), "flower"),
            "anth": anth.obj("anthers", M.plain_mat("mlily_anth", (0.96, 0.70, 0.16), 0.55, 0.3, noise=0.12, nscale=900,
                                                    glow=dict(col=(1.0, 0.75, 0.35), k=1.0) if look == "night" else None), "flower"),
            "sty": sty.obj("style", M.plain_mat("mlily_sty", (0.86, 0.90, 0.70), 0.4, 0.4, trans=0.2), "flower"),
            "stem": stem.obj("stem", M.plain_mat("mlily_stem", (0.30, 0.42, 0.18), 0.45, 0.4, noise=0.06), "pads"),
            "leaves": leaves.obj("leaves", M.pad_mat("mlily_leaf", [(0, (0.20, 0.36, 0.13)), (1, (0.22, 0.37, 0.14))], (0.99, (0.22, 0.34, 0.12)),
                                                     (0.30, 0.42, 0.22), rough=0.35, spec=0.40, veins=5, vein_col=(0.30, 0.46, 0.20), vein_k=0.3), "pads")}
    hc = list(put(np.array([[0, 0, 0.020]]))[0])
    anch = {"heart": hc, "light": hc, "lightc": [1.0, 0.96, 0.86]}
    if look == "night":
        point(tuple(hc), (1.0, 0.96, 0.86), 0.08, 0.010)
    return objs, anch, {}


# ---------------------------------------------------------------- Babylon: the pomegranate's blossom (Punica granatum)
def build_pomegranate(look, seed=89):
    rng = np.random.default_rng(seed)
    cal, pet, sta, leaves, bud = (Acc() for _ in range(5))
    def blossom(base, ax, s, open_=True, rnd0=0.0):
        ax = np.asarray(ax, float); ax /= np.linalg.norm(ax); xx = np.cross([0, 0, 1.0], ax)
        if np.linalg.norm(xx) < 1e-6:
            xx = np.array([1.0, 0, 0])
        xx /= np.linalg.norm(xx); yy = np.cross(ax, xx)
        def put(V):
            return base + s * (V[:, :1] * xx + V[:, 1:2] * yy + V[:, 2:3] * ax)
        pr = np.array([0.0035, 0.0062, 0.0080, 0.0083, 0.0078, 0.0070, 0.0071, 0.0082]); pz = np.array([0.0, 0.003, 0.008, 0.012, 0.016, 0.019, 0.021, 0.023])
        V, F, UV = G.lathe(pr, pz, seg=36); (cal if True else bud).add(put(V), F, UV, rnd=rnd0)
        for i in range(6):
            a = math.tau * i / 6
            V, F, UV = G.petal(0.009, 0.0065, "sepal", nu=8, nv=12, cup=0.6, cup_base=0.6, bend=(0.2, 0.2 if open_ else 0.9), tipcurl=0.2, rib=0.0, rng=rng)
            cal.add(put(G.place(V, np.array([0.0075 * math.cos(a), 0.0075 * math.sin(a), 0.022]), a, math.radians(38 if open_ else 8))), F, UV, rnd=rnd0)
        if not open_:
            return put
        for i in range(6):
            a = math.tau * (i + 0.5) / 6 + rng.uniform(-0.1, 0.1)
            V, F, UV = G.petal(0.022, 0.021, "round", nu=20, nv=26, cup=0.55, cup_base=0.4, bend=(0.5, -0.3), tipcurl=0.0, rib=0.02, wave=0.18,
                               wave_n=6.0, wob=0.06, rng=rng, edge_curl=0.10)
            pet.add(put(G.place(V, np.array([0.006 * math.cos(a), 0.006 * math.sin(a), 0.021]), a, math.radians(rng.uniform(48, 62)))), F, UV, rnd=rng.random())
        for k in range(70):
            a = k * 2.39996; r0 = 0.0035 + 0.0035 * rng.random(); L = rng.uniform(0.007, 0.010)
            t = np.linspace(0, 1, 6); rr = r0 + L * 0.3 * t; z = 0.019 + L * t
            path = np.stack([rr * np.cos(a), rr * np.sin(a), z], -1)
            V, F, UV = G.tube(put(path), 0.00018 * s, seg=4); sta.add(V, F, UV)
            V, F, UV = G.sphere(0.0005 * s, 6, 4, c=tuple(put(path[-1:])[0])); sta.add(V, F, UV, rnd=0.95)
        return put
    s = 1.45
    # both lie on the water, the open one turned toward the eye, the foot of each a little under the surface
    blossom(np.array([0.0, 0.0, -0.003]), [0.30, -0.72, 0.55], s, True, 0.3)
    blossom(np.array([0.040, 0.030, -0.003]), [0.75, 0.25, 0.45], s * 0.85, False, 0.7)
    for k in range(6):
        rr = np.random.default_rng(97 + k)
        V, F, UV = G.petal(0.055, 0.016, "lily", nu=8, nv=24, cup=0.25, bend=(0.0, 0.0), rib=0.08, wob=0.008, rng=rr)
        V = G.place(V, np.array([0, 0, 0.0016]), 0.0, math.radians(90)); a = rr.uniform(0, math.tau); r = rr.uniform(0.015, 0.030)
        leaves.add(G.rotz(V, a) + np.array([r * math.cos(a), r * math.sin(a), 0]), F, UV, rnd=rr.random())
    gl = dict(stops=[(0.0, (1.0, 0.45, 0.20)), (1.0, (1.0, 0.35, 0.15))], k=1.0) if look == "night" else None
    objs = {"cal": cal.obj("calyx", M.along_mat("pom_calyx", [(0.0, (0.70, 0.28, 0.10)), (0.5, (0.86, 0.26, 0.10)), (1.0, (0.90, 0.30, 0.12))],
                                                 rough=0.30, spec=0.55, trans=0.10, sss=0.0,
                                                 glow=dict(stops=[(0, (1, 0.35, 0.15)), (1, (1, 0.4, 0.2))], k=0.3) if look == "night" else None), "flower"),
            "pet": pet.obj("petals", M.petal_mat("pom_petal", [(0.0, (0.80, 0.16, 0.06)), (1.0, (0.93, 0.24, 0.08))], [(0.0, (0.82, 0.20, 0.08)), (1.0, (0.92, 0.30, 0.12))],
                                                  trans=0.42, rough=0.45, spec=0.4, sheen=0.2, veins=dict(n=14, k=0.15, tint=(0.8, 0.6, 0.6)), glow=gl, mott=0.05), "flower"),
            "sta": sta.obj("stamens", M.along_mat("pom_sta", [(0, (0.95, 0.60, 0.30)), (0.8, (0.98, 0.70, 0.30)), (1, (0.99, 0.85, 0.30))], rough=0.5,
                                                  glow=dict(stops=[(0, (1, 0.7, 0.3)), (1, (1, 0.85, 0.4))], k=1.0) if look == "night" else None), "flower"),
            "leaves": leaves.obj("leaves", M.pad_mat("pom_leaf", [(0, (0.24, 0.40, 0.12)), (1, (0.26, 0.42, 0.13))], (0.99, (0.26, 0.38, 0.12)),
                                                     (0.30, 0.42, 0.22), rough=0.25, spec=0.5, veins=6, vein_col=(0.34, 0.50, 0.20), vein_k=0.3), "pads")}
    hc = [0.010, -0.022, 0.026]
    anch = {"heart": hc, "light": hc, "lightc": [1.0, 0.45, 0.20]}
    if look == "night":
        point(tuple(hc), (1.0, 0.50, 0.25), 0.10, 0.008)
    return objs, anch, {}


# ---------------------------------------------------------------- the boats: the Minoan ship, the reed boat, the white ship
def hull(L, beam, depth, n=64, m=28, sheer=None, keel=None, bfun=None, flare=1.0, close=0.0):
    """a hull lofted along x (stern at -L/2, bow at +L/2): its half beam b(t), its keel line, its sheer line (t from stern 0 to bow 1);
    each section a U (the sides flaring out at the top); UV: x along it (0 stern .. 1 bow), y round it (0 one sheer, 0.5 keel, 1 other)"""
    t = np.linspace(0, 1, n + 1); u = np.linspace(-1, 1, m + 1)
    T, U = np.meshgrid(t, u, indexing="ij")
    b = bfun(T) if bfun else beam * np.sin(np.pi * np.clip(T, 0, 1)) ** 0.6
    kz = keel(T) if keel else -depth * np.sin(np.pi * T) ** 0.4
    sz = sheer(T) if sheer else 0.0 * T + 0.02
    X = (T - 0.5) * L
    Y = b * np.sign(U) * np.abs(U) ** (1.0 / (1.0 + 0.8 * flare)) * (1 - close * (1 - np.abs(U)))
    Z = kz + (sz - kz) * np.abs(U) ** 2.2
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); UV = np.stack([T, (U + 1) / 2], -1).reshape(-1, 2)
    return V, G.grid_faces(n, m, flip=True), UV


def deck(L, bfun, sheer, n=48, m=8, inset=0.96, drop=0.004):
    t = np.linspace(0.02, 0.98, n + 1); u = np.linspace(-1, 1, m + 1)
    T, U = np.meshgrid(t, u, indexing="ij")
    X = (T - 0.5) * L; Y = bfun(T) * U * inset; Z = sheer(T) - drop - 0.002 * (1 - U * U)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); UV = np.stack([T, (U + 1) / 2], -1).reshape(-1, 2)
    return V, G.grid_faces(n, m), UV


def sail(w, h, billow, rng, n=24, m=20):
    """a square sail hanging from its yard, filled a little by the wind (toward -y)"""
    u = np.linspace(-1, 1, n + 1); v = np.linspace(0, 1, m + 1)
    U, Vv = np.meshgrid(u, v)
    X = U * w / 2 * (1 - 0.04 * Vv); Z = -Vv * h
    Y = -billow * (1 - U * U) * np.sin(np.pi * np.clip(Vv * 0.92 + 0.04, 0, 1)) - 0.08 * billow * G.Wob(rng, 4, 1.0, 3.0)(U, Vv)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); UV = np.stack([(U + 1) / 2, Vv], -1).reshape(-1, 2)
    return V, G.grid_faces(m, n), UV


def place_boat(V, yaw, x0=0.0, y0=0.0):
    return G.rotz(V, yaw) + np.array([x0, y0, 0.0])


def paint_mat(name, look, bands, wood=(0.45, 0.30, 0.18), rough=0.62, glow=None):
    """a painted hull: bands of colour by height round it (UV y: 0 and 1 at the sheer, 0.5 at the keel), a little worn, wood grain"""
    t = M.NT(name)
    x, y, _ = t.uv()
    h = t.math("ABSOLUTE", t.math("SUBTRACT", t.math("MULTIPLY", y, 2.0), 1.0))       # 0 at the keel, 1 at the sheer
    col = t.ramp(h, bands, interp="CONSTANT")
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0; nz.inputs["Detail"].default_value = 6.0
    tc = t.n("ShaderNodeTexCoord"); t.ln(tc.outputs["Object"], nz.inputs["Vector"])
    gr = t.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", wave_profile="SIN"); gr.inputs["Scale"].default_value = 120.0
    gr.inputs["Distortion"].default_value = 6.0; t.ln(tc.outputs["Object"], gr.inputs["Vector"])
    col = t.mix(1.0, col, M._grey(t, t.math("ADD", 0.90, t.math("MULTIPLY", nz.outputs["Fac"], 0.20))), "MULTIPLY")
    col = t.mix(t.math("MULTIPLY", t.maprange(nz.outputs["Fac"], 0.62, 0.75), 0.35), col, M.lin(wood))
    b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.15; b.inputs["Distance"].default_value = 0.0005
    t.ln(gr.outputs["Fac"], b.inputs["Height"])
    pb = t.principled(col, rough, 0.35, 0.0, normal=b.outputs["Normal"])
    return t.done(pb)


def cloth_mat(name, look, stripes, n=7, trans=0.35, glow=None):
    """sailcloth: woven, the light through it, in stripes (UV x across it)"""
    t = M.NT(name)
    x, y, _ = t.uv()
    s = t.math("FRACT", t.math("MULTIPLY", x, n / 2.0))
    col = t.mix(t.math("GREATER_THAN", s, 0.5), M.lin(stripes[0]), M.lin(stripes[1]))
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0; nz.inputs["Detail"].default_value = 3.0
    tc = t.n("ShaderNodeTexCoord"); t.ln(tc.outputs["Object"], nz.inputs["Vector"])
    col = t.mix(1.0, col, M._grey(t, t.math("ADD", 0.92, t.math("MULTIPLY", nz.outputs["Fac"], 0.16))), "MULTIPLY")
    wv = t.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", wave_profile="SIN"); wv.inputs["Scale"].default_value = 900.0
    t.ln(tc.outputs["Object"], wv.inputs["Vector"])
    b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.05; t.ln(wv.outputs["Fac"], b.inputs["Height"])
    emis = emis_k = None
    if glow:
        emis = col; emis_k = glow
    pb = t.principled(col, 0.8, 0.2, 0.3, normal=b.outputs["Normal"], emis=emis, emis_k=emis_k)
    tr = t.n("ShaderNodeBsdfTranslucent"); t.ln(col, tr.inputs["Color"])
    mx = t.n("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = trans; t.ln(pb, mx.inputs[1]); t.ln(tr.outputs[0], mx.inputs[2])
    return t.done(mx.outputs[0])


def lantern(acc_glass, acc_frame, pos, r=0.006, h=0.012):
    V, F, UV = G.lathe(np.array([0.0, r * 0.8, r, r, r * 0.8, 0.0]), pos[2] + np.array([0, 0.001, 0.003, h - 0.003, h - 0.001, h]), seg=12)
    acc_glass.add(V + np.array([pos[0], pos[1], 0]), F, UV)
    V, F, UV = G.lathe(np.array([0.0, r * 0.6, r * 1.05, r * 0.3, 0.0]), pos[2] + h + np.array([0, 0.0, 0.0015, 0.004, 0.005]), seg=12)
    acc_frame.add(V + np.array([pos[0], pos[1], 0]), F, UV)


def build_mship(look, seed=101):
    """the Minoan ship, after the ships painted on the walls of Akrotiri (Thera): long and low, its stern sweeping up high, a spur at
    its bow; a cabin with an awning at the stern; one mast, a square striped sail; oars along its side (an original model)"""
    rng = np.random.default_rng(seed)
    hl, dk, cab, sl, mast, rope, oars, lamps_g, lamps_f = (Acc() for _ in range(9))
    L = 0.30
    bfun = lambda T: 0.030 * np.clip(np.sin(np.pi * np.clip(T, 0, 1)), 0, 1) ** 0.55
    sheer = lambda T: 0.018 + 0.070 * np.clip(1 - T / 0.16, 0, 1) ** 2.2 + 0.010 * np.clip((T - 0.88) / 0.12, 0, 1) ** 2
    keel = lambda T: -0.010 * np.sin(np.pi * np.clip(T, 0, 1)) ** 0.5 + 0.060 * np.clip(1 - T / 0.12, 0, 1) ** 2.4
    V, F, UV = hull(L, 0.030, 0.010, n=80, m=30, sheer=sheer, keel=keel, bfun=bfun); hl.add(V, F, UV)
    V, F, UV = deck(L, bfun, sheer); dk.add(V, F, UV)
    # the spur at the bow: a horizontal beam running forward low over the water
    t = np.linspace(0, 1, 10); path = np.stack([L / 2 - 0.01 + 0.06 * t, 0 * t, 0.004 + 0.004 * t], -1)
    V, F, UV = G.tube(path, np.linspace(0.0040, 0.0018, 10), seg=8); hl.add(V, F, UV)
    # the stern ornament: a curl at the top of the stern post
    a = np.linspace(0, 1.5 * math.pi, 16); path = np.stack([-L / 2 + 0.010 + 0.012 * np.sin(a), 0 * a, 0.088 + 0.012 * (1 - np.cos(a))], -1)
    V, F, UV = G.tube(path, 0.0022, seg=8); hl.add(V, F, UV)
    # the cabin (ikrion) at the stern: four posts and an awning
    cx0, cx1, cw = -0.10, -0.055, 0.020
    for (px_, py_) in ((cx0, -cw), (cx0, cw), (cx1, -cw), (cx1, cw)):
        V, F, UV = G.tube(np.array([[px_, py_, 0.024], [px_, py_, 0.052]]), 0.0012, seg=6); cab.add(V, F, UV)
    u = np.linspace(-1, 1, 12); v = np.linspace(0, 1, 12); U, Vv = np.meshgrid(u, v)
    X = cx0 + (cx1 - cx0) * Vv; Y = U * cw * 1.15; Z = 0.052 + 0.006 * (1 - U * U)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); UV = np.stack([(U + 1) / 2, Vv], -1).reshape(-1, 2); cab.add(V, G.grid_faces(11, 11), UV)
    # the mast, its yard and boom, the sail
    mx = 0.010
    V, F, UV = G.tube(np.array([[mx, 0, 0.014], [mx, 0, 0.165]]), 0.0022, seg=8); mast.add(V, F, UV)
    V, F, UV = G.tube(np.array([[mx, -0.072, 0.150], [mx, 0.072, 0.150]]), 0.0014, seg=6); mast.add(V, F, UV)
    V, F, UV = G.tube(np.array([[mx, -0.066, 0.062], [mx, 0.066, 0.062]]), 0.0012, seg=6); mast.add(V, F, UV)
    V, F, UV = sail(0.140, 0.086, 0.020, rng); V = G.rotz(V, math.pi / 2) + np.array([mx - 0.003, 0, 0.149]); sl.add(V, F, UV)
    # the rigging: forestay and backstay
    for q in ((0.15, 0, 0.012), (-0.13, 0, 0.040)):
        V, F, UV = G.tube(np.linspace([mx, 0, 0.162], q, 12), 0.0005, seg=5); rope.add(V, F, UV)
    # the oars: along both sides, dipping into the water
    for side in (-1, 1):
        for k in range(9):
            x = -0.040 + 0.017 * k; y0 = side * 0.027; z0 = 0.020
            tip = np.array([x - 0.010, side * 0.090, -0.010])
            V, F, UV = G.tube(np.linspace([x, y0, z0], tip, 6), 0.0010, seg=5); oars.add(V, F, UV)
            d = tip - np.array([x, y0, z0]); d /= np.linalg.norm(d)
            w = np.cross(d, [0, 0, 1.0]); w /= np.linalg.norm(w); nn = np.cross(w, d)
            Vb, Fb, UVb = G.petal(0.016, 0.0065, "sepal", nu=4, nv=6, cup=0.0, rng=rng)
            oars.add(tip - d * 0.006 + Vb[:, :1] * w + Vb[:, 1:2] * d + Vb[:, 2:3] * nn, Fb, UVb)
    if look == "night":
        for (lx, lz) in ((-0.128, 0.098), (0.155, 0.020)):
            lantern(lamps_g, lamps_f, np.array([lx, 0.0, lz]))
    bands = [(0.0, (0.56, 0.22, 0.14)), (0.62, (0.90, 0.86, 0.76)), (0.74, (0.22, 0.36, 0.62)), (0.80, (0.90, 0.86, 0.76)), (0.93, (0.30, 0.20, 0.13))]
    yaw = math.radians(16)
    objs = {}
    for k, acc in (("hull", hl), ("deck", dk), ("cab", cab), ("sail", sl), ("mast", mast), ("rope", rope), ("oars", oars), ("lg", lamps_g), ("lf", lamps_f)):
        for i in range(len(acc.V)):
            acc.V[i] = place_boat(acc.V[i], yaw)
    objs["hull"] = hl.obj("hull", paint_mat("mship_hull", look, bands), "flower")
    objs["deck"] = dk.obj("deck", M.plain_mat("mship_deck", (0.52, 0.38, 0.24), 0.7, 0.3, noise=0.15, nscale=80), "flower")
    objs["cab"] = cab.obj("cabin", cloth_mat("mship_awning", look, ((0.90, 0.84, 0.70), (0.66, 0.24, 0.14)), n=9, trans=0.2), "flower")
    objs["sail"] = sl.obj("sail", cloth_mat("mship_sail", look, ((0.92, 0.86, 0.72), (0.70, 0.30, 0.16)), n=9, trans=0.40,
                                           glow=0.10 if look == "night" else None), "flower")
    objs["mast"] = mast.obj("mast", M.plain_mat("mship_wood", (0.42, 0.28, 0.16), 0.6, 0.3, noise=0.15, nscale=120), "flower")
    objs["rope"] = rope.obj("rope", M.plain_mat("mship_rope", (0.40, 0.32, 0.22), 0.8, 0.2), "flower")
    objs["oars"] = oars.obj("oars", M.plain_mat("mship_oar", (0.55, 0.40, 0.24), 0.6, 0.3, noise=0.12, nscale=150), "flower")
    if look == "night":
        objs["lg"] = lamps_g.obj("lamp_glass", M.plain_mat("lamp_glass", (1.0, 0.80, 0.50), 0.3, 0.5, glow=dict(col=(1.0, 0.72, 0.38), k=9.0)), "flower")
        objs["lf"] = lamps_f.obj("lamp_frame", M.plain_mat("lamp_bronze", (0.55, 0.40, 0.20), 0.35, 0.6), "flower")
        for (lx, lz) in ((-0.128, 0.098), (0.155, 0.020)):
            p = place_boat(np.array([[lx, 0.0, lz + 0.006]]), yaw)[0]; point(tuple(p), (1.0, 0.72, 0.40), 0.05, 0.004)
    hc = list(place_boat(np.array([[-0.12, 0.0, 0.10]]), yaw)[0])
    anch = {"heart": hc, "light": hc, "lightc": [1.0, 0.72, 0.40]}
    return objs, anch, {}


def build_reedboat(look, seed=103):
    """a reed boat of the Mesopotamian marshes: bundles of reeds bound tight, both ends drawn up high and curled; a few reeds loose"""
    rng = np.random.default_rng(seed)
    body, binds, lamps_g, lamps_f, pole = (Acc() for _ in range(5))
    L = 0.30
    t = np.linspace(0, 1, 90)
    xs = (t - 0.5) * L
    lift = 0.085 * np.clip(np.abs(t - 0.5) / 0.5, 0, 1) ** 4.0
    zc = 0.006 + lift
    # the ends curl back inward at their tops
    curl = np.clip((np.abs(t - 0.5) - 0.42) / 0.08, 0, 1)
    xs = xs - np.sign(t - 0.5) * 0.020 * curl ** 2
    path = np.stack([xs, 0 * t, zc], -1)
    rad = 0.026 * np.sin(np.pi * np.clip(t, 0.0, 1.0)) ** 0.45 + 0.004
    # the body: a fat bundle, flattened a little (wider than deep), each part of it many reeds (their lines along it in the shader)
    V, F, UV = G.tube(path, rad, seg=36)
    V[:, 2] = zc.repeat(37) + (V[:, 2] - zc.repeat(37)) * 0.62
    body.add(V, F, UV)
    # a hollow along its top (where one sits): a second, lower bundle on each side makes the gunwales
    for side in (-1, 1):
        p2 = path + np.array([0, side * 0.016, 0.010]); r2 = rad * 0.42
        V, F, UV = G.tube(p2, r2, seg=16); body.add(V, F, UV, rnd=0.6)
    # the bindings: bands of cord round it every few centimetres
    for k in range(1, 22):
        f = k / 22; i = int(f * 89)
        r = rad[i] * 1.03 + 0.0007; c = path[i]
        d = path[min(89, i + 1)] - path[max(0, i - 1)]; d /= np.linalg.norm(d)
        ring = []
        nrm = np.cross(d, [0, 1.0, 0]); nrm /= np.linalg.norm(nrm) + 1e-9; bi = np.cross(d, nrm)
        a = np.linspace(0, math.tau, 25)
        pts = c + r * (np.outer(np.cos(a), nrm) * 0.62 + np.outer(np.sin(a), bi))
        V, F, UV = G.tube(pts, 0.0011, seg=5); binds.add(V, F, UV)
    # a punting pole lying along it
    V, F, UV = G.tube(np.array([[-0.10, 0.010, 0.030], [0.12, -0.012, 0.034]]), 0.0016, seg=6); pole.add(V, F, UV)
    if look == "night":
        lantern(lamps_g, lamps_f, np.array([0.02, 0.0, 0.026]), r=0.0065, h=0.013)
    yaw = math.radians(14)
    for acc in (body, binds, lamps_g, lamps_f, pole):
        for i in range(len(acc.V)):
            acc.V[i] = place_boat(acc.V[i], yaw)
    # reed: golden, its many stalks as fine lines along it, darker where wet near the water
    t_ = M.NT("reed")
    x, y, _ = t_.uv()
    wv = t_.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", wave_profile="SIN")
    cx = t_.n("ShaderNodeCombineXYZ"); t_.put(cx.inputs["X"], y); t_.put(cx.inputs["Y"], t_.math("MULTIPLY", x, 0.05))
    t_.ln(cx.outputs[0], wv.inputs["Vector"]); wv.inputs["Scale"].default_value = 26.0; wv.inputs["Distortion"].default_value = 2.0
    wv.inputs["Detail"].default_value = 3.0
    tc = t_.n("ShaderNodeTexCoord"); pos = t_.n("ShaderNodeSeparateXYZ"); t_.ln(tc.outputs["Object"], pos.inputs[0])
    col = t_.ramp(wv.outputs["Fac"], [(0.0, (0.48, 0.38, 0.20)), (0.5, (0.72, 0.60, 0.36)), (1.0, (0.80, 0.68, 0.42))])
    wet = t_.maprange(pos.outputs["Z"], 0.010, 0.002)
    col = t_.mix(t_.math("MULTIPLY", wet, 0.55), col, M.lin((0.30, 0.26, 0.16)))
    b = t_.n("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.35; b.inputs["Distance"].default_value = 0.0006; t_.ln(wv.outputs["Fac"], b.inputs["Height"])
    reed = t_.done(t_.principled(col, 0.72, 0.30, 0.15, normal=b.outputs["Normal"]))
    objs = {"body": body.obj("reeds", reed, "flower"),
            "binds": binds.obj("cords", M.plain_mat("reed_cord", (0.36, 0.28, 0.17), 0.85, 0.2, noise=0.2, nscale=600, bump=0.3), "flower"),
            "pole": pole.obj("pole", M.plain_mat("reed_pole", (0.50, 0.42, 0.26), 0.6, 0.3, noise=0.15, nscale=200), "flower")}
    if look == "night":
        objs["lg"] = lamps_g.obj("lamp_glass", M.plain_mat("lamp_glass", (1.0, 0.80, 0.50), 0.3, 0.5, glow=dict(col=(1.0, 0.70, 0.36), k=9.0)), "flower")
        objs["lf"] = lamps_f.obj("lamp_frame", M.plain_mat("lamp_clay", (0.55, 0.36, 0.22), 0.7, 0.3), "flower")
        p = place_boat(np.array([[0.02, 0.0, 0.033]]), yaw)[0]; point(tuple(p), (1.0, 0.70, 0.38), 0.05, 0.004)
    hc = list(place_boat(np.array([[0.02, 0.0, 0.035]]), yaw)[0])
    anch = {"heart": hc, "light": hc, "lightc": [1.0, 0.70, 0.38]}
    return objs, anch, {}


def build_whiteship(look, seed=107):
    """a white sailing ship (an original design for Númenor, the sea-kingdom): a slender white hull, its prow rising in a swept curve,
    a gilded line along it; one tall mast with a great white sail and a smaller sail before it; by night lamps at prow and stern"""
    rng = np.random.default_rng(seed)
    hl, dk, sl, mast, rope, trim, lamps_g, lamps_f = (Acc() for _ in range(8))
    L = 0.32
    bfun = lambda T: 0.034 * np.clip(np.sin(np.pi * np.clip(T, 0, 1)), 0, 1) ** 0.5
    sheer = lambda T: 0.026 + 0.010 * np.clip(1 - T / 0.2, 0, 1) ** 2 + 0.050 * np.clip((T - 0.80) / 0.20, 0, 1) ** 2.2
    keel = lambda T: -0.016 * np.sin(np.pi * np.clip(T, 0, 1)) ** 0.5 + 0.040 * np.clip((T - 0.88) / 0.12, 0, 1) ** 2
    V, F, UV = hull(L, 0.034, 0.016, n=90, m=30, sheer=sheer, keel=keel, bfun=bfun); hl.add(V, F, UV)
    V, F, UV = deck(L, bfun, sheer); dk.add(V, F, UV)
    # the prow's curve: rising and sweeping back, ending in a scroll
    a = np.linspace(0, 1, 24); path = np.stack([L / 2 + 0.006 + 0.030 * np.sin(a * 1.2), 0 * a, 0.060 + 0.060 * a - 0.020 * a ** 3], -1)
    V, F, UV = G.tube(path, np.linspace(0.0045, 0.0020, 24), seg=10); hl.add(V, F, UV)
    s = np.linspace(0, 1.6 * math.pi, 18); end = path[-1]
    path2 = np.stack([end[0] - 0.008 * (1 - np.cos(s)), 0 * s, end[2] + 0.008 * np.sin(s)], -1)
    V, F, UV = G.tube(path2, 0.0018, seg=8); trim.add(V, F, UV)
    # the gilded line along the hull, just under the sheer
    tt = np.linspace(0.03, 0.97, 60)
    for side in (-1, 1):
        pts = np.stack([(tt - 0.5) * L, side * bfun(tt) * 1.005, sheer(tt) - 0.006], -1)
        V, F, UV = G.tube(pts, 0.0011, seg=6); trim.add(V, F, UV)
    # the masts and sails
    for (mx, mh, sw, shh, bil) in ((0.0, 0.235, 0.150, 0.150, 0.026), (0.085, 0.165, 0.090, 0.095, 0.018)):
        V, F, UV = G.tube(np.array([[mx, 0, 0.020], [mx, 0, mh]]), 0.0022, seg=8); mast.add(V, F, UV)
        V, F, UV = G.tube(np.array([[mx, -sw / 2 - 0.004, mh - 0.010], [mx, sw / 2 + 0.004, mh - 0.010]]), 0.0013, seg=6); mast.add(V, F, UV)
        V, F, UV = sail(sw, shh, bil, rng); V = G.rotz(V, math.pi / 2) + np.array([mx - 0.003, 0, mh - 0.011]); sl.add(V, F, UV)
    for q in ((L / 2 + 0.03, 0, 0.11), (-L / 2, 0, 0.036), (0.0, 0.034, 0.026), (0.0, -0.034, 0.026)):
        V, F, UV = G.tube(np.linspace([0.0, 0, 0.232], q, 14), 0.0005, seg=5); rope.add(V, F, UV)
    if look == "night":
        for (lx, lz) in ((-0.150, 0.046), (0.170, 0.115)):
            lantern(lamps_g, lamps_f, np.array([lx, 0.0, lz]), r=0.0055, h=0.011)
    yaw = math.radians(-18)
    for acc in (hl, dk, sl, mast, rope, trim, lamps_g, lamps_f):
        for i in range(len(acc.V)):
            acc.V[i] = place_boat(acc.V[i], yaw)
    bands = [(0.0, (0.80, 0.82, 0.84)), (0.30, (0.93, 0.93, 0.92)), (0.94, (0.86, 0.80, 0.64))]
    objs = {"hull": hl.obj("hull", paint_mat("ship_hull", look, bands, wood=(0.80, 0.78, 0.74), rough=0.45), "flower"),
            "deck": dk.obj("deck", M.plain_mat("ship_deck", (0.62, 0.52, 0.38), 0.6, 0.3, noise=0.12, nscale=90), "flower"),
            "sail": sl.obj("sails", cloth_mat("ship_sail", look, ((0.96, 0.95, 0.92), (0.93, 0.92, 0.89)), n=12, trans=0.45,
                                               glow=0.06 if look == "night" else None), "flower"),
            "mast": mast.obj("masts", M.plain_mat("ship_mast", (0.70, 0.62, 0.50), 0.55, 0.3, noise=0.1, nscale=150), "flower"),
            "rope": rope.obj("rigging", M.plain_mat("ship_rope", (0.62, 0.58, 0.50), 0.8, 0.2), "flower"),
            "trim": trim.obj("gilding", M.plain_mat("ship_gold", (0.86, 0.68, 0.32), 0.30, 0.9), "flower")}
    try:
        b = objs["trim"].data.materials[0].node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = 1.0
    except Exception:
        for nd in objs["trim"].data.materials[0].node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED":
                nd.inputs["Metallic"].default_value = 1.0
    if look == "night":
        objs["lg"] = lamps_g.obj("lamp_glass", M.plain_mat("lamp_glass", (0.95, 0.92, 0.80), 0.3, 0.5, glow=dict(col=(0.90, 0.92, 1.0), k=9.0)), "flower")
        objs["lf"] = lamps_f.obj("lamp_frame", M.plain_mat("lamp_silver", (0.80, 0.80, 0.82), 0.3, 0.8), "flower")
        for (lx, lz) in ((-0.150, 0.046), (0.170, 0.115)):
            p = place_boat(np.array([[lx, 0.0, lz + 0.006]]), yaw)[0]; point(tuple(p), (0.86, 0.90, 1.0), 0.05, 0.004)
    hc = list(place_boat(np.array([[0.0, 0.0, 0.10]]), yaw)[0])
    anch = {"heart": hc, "light": hc, "lightc": [0.86, 0.90, 1.0]}
    return objs, anch, {}


BUILD = {"lotus": lambda look: build_lotus(look), "wl_white": lambda look: build_lily(look, "white"), "hibiscus": lambda look: build_hibiscus(look),
         "wl_blue": lambda look: build_lily(look, "blue"), "dahlia": lambda look: build_dahlia(look)}
LIGHT = {"lotus": (math.radians(-78), math.radians(32)), "wl_white": (math.radians(-78), math.radians(32)),
         "wl_blue": (math.radians(-78), math.radians(32)), "dahlia": (math.radians(-78), math.radians(32)),
         "hibiscus": (math.radians(-78), math.radians(32))}
for _k in ("moonflower", "cereus", "mlily", "pomegranate"):
    LIGHT[_k] = (math.radians(-78), math.radians(32))
BUILD.update({"moonflower": lambda look: build_moonflower(look), "cereus": lambda look: build_cereus(look),
              "mlily": lambda look: build_mlily(look), "pomegranate": lambda look: build_pomegranate(look),
              "mship": lambda look: build_mship(look), "reedboat": lambda look: build_reedboat(look), "whiteship": lambda look: build_whiteship(look)})
for _k in ("mship", "reedboat", "whiteship"):
    LIGHT[_k] = (math.radians(-60), math.radians(30))
# 21 December 2026: the boats made anew (fl_boats.py)
import fl_boats as BT
BT.K = sys.modules[__name__]
BUILD.update({"mship": BT.build_mship, "reedboat": BT.build_reedboat, "whiteship": BT.build_whiteship})


def render(path):
    sc = bpy.context.scene; sc.render.filepath = path; bpy.ops.render.render(write_still=True)


for oid in WHICH:
    CUR = oid
    meta = {"slab": SLAB}
    for look in LOOKS:
        reset()
        objs, anch, opt = BUILD[oid](look)
        az, el = LIGHT[oid]
        world(look, az, el); lamp(look, az, el); water()
        sc = bpy.context.scene
        flo = [o for o in objs.values() if o is not None and o.get("layer") == "flower"]
        pad = [o for o in objs.values() if o is not None and o.get("layer") == "pads"]
        pts = []
        for o in flo:
            pts += waterline(o)
            cut(o, -SLAB)
        for o in pad:
            cut(o, -0.0005)
        if "f" in WHAT:
            for o in pad:
                o.visible_camera = False
            for o in flo:
                o.visible_camera = True
            co, info = camera(flo, False, RESF)
            info["wl"] = profile(sc, co, pts, False)
            render(os.path.join(OUT, "%s_%s.png" % (oid, look))); meta[look] = info
            print("rendered", oid, look, {k: v for k, v in info.items() if k != "wl"}, "waterline points", len(pts), flush=True)
        if "r" in WHAT:
            co, info = camera(flo, True, RESF // 2)
            info["wl"] = profile(sc, co, pts, True); info["ay"] = 1 - info["ay"]
            render(os.path.join(OUT, "%s_%s_r.png" % (oid, look))); meta[look + "_r"] = info
            print("rendered reflection", oid, look, flush=True)
        if "p" in WHAT and pad:
            for o in flo:
                o.visible_camera = False
            for o in pad:
                o.visible_camera = True
            co, info = camera(pad, False, RESP)
            render(os.path.join(OUT, "%s_p%s.png" % (oid, look))); meta["p" + look] = info
            print("rendered leaves", oid, look, {k: v for k, v in info.items()}, flush=True)
        meta["anch"] = anch
    old = os.path.join(OUT, oid + ".json")
    if os.path.exists(old):
        prev = json.load(open(old)); prev.update(meta); meta = prev
    json.dump(meta, open(old, "w"), indent=1)
print("done", flush=True)
