"""stage.py NAME PLACE OUT [SIZE] [day|night|both] : an approved instrument standing in one of the heads' places (2 January 2027). The owner's
words: "These 3D instruments do not look like they belong or cohesive to the 3D landscapes, they have different colours and textures and it
looks like a digital last minute add-on rather than a part of the design". The design is the approved one (previews/ing_NAME.py), its layers the
kit's own (ing_layers.py); only its surroundings are new: a cradle on the place's own stone, the land's own camera, the panorama as its light,
one aged gold (or silver) and one true enamel for all. Writes OUT/NAME/{day,night}/... as ing_layers does, and OUT/near_NAME_{env,fire}.npy, the
stone, its plants and the cradle with the instrument's shadow on them. MODE=layers|near|both, METAL=gold|silver."""
import json, math, os, random, sys
S = "/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/"; V = S + "vreal/"; A_ = sys.argv[sys.argv.index("--") + 1:]; NAME, PLACE, OUT = A_[:3]; SIZE = int(A_[3]) if len(A_) > 3 else 1100; LOOKS = A_[4] if len(A_) > 4 else "both"; MODE = os.environ.get("MODE", "both"); SPP = int(os.environ.get("SPP", "64")); SILVER = os.environ.get("METAL") == "silver"
os.environ["ING_METAL"] = "" if SILVER else "gold"; os.environ.setdefault("ING_FONTS", S + "ipvi/fonts"); os.environ.setdefault("ING_CRISP", "30"); sys.path.insert(0, S + "gs9")
import numpy as np, bpy, bmesh
from mathutils import Vector, Matrix, noise as mn
from bpy_extras.object_utils import world_to_camera_view
import ing_layers_metal as LM
I = LM.I; C = I.C; R_ = random.Random(5); s = None; look = "day"
PL = {"guide": dict(hdr="dl_hdri/frans_4k.hdr", fw=200.0, wall=(0.74, 0.69, 0.60), win=(-0.72, 0.72, -0.245, 0.356), at=(842, 218), d=386, top=431, tint=(1.00, 0.80, 0.56), val=0.95, plants="cape"),
      "settings": dict(hdr="dl_hdri/garden_4k.hdr", fw=63.0, win=(-0.62, 0.62, -0.235, 0.282), at=(842, 218), d=386, top=431, tint=(0.98, 0.95, 0.88), val=1.05, plants="garden")}[PLACE]
ns = {"__name__": "kit"}; exec(open(V + PLACE + "/compose.py").read(), ns); grade = ns["grade"]
# ---- pieces of the hourglass's scene, used again: the aged metal, the enamel, the old stone, the blocks, the cradle's sweep
T = open(V + "near2.py").read(); cut = lambda a, b: T[T.index(a):T.index(b, T.index(a))]
exec(cut("def nmat(name):", "GOLD = old_metal(")); exec(cut("def old_enamel():", "EN = old_enamel();")); exec(cut("def old_stone():", "gold_frame = GOLD")); exec(cut("def block(nm,", "SL = [block(")); exec(cut("def load(n, names):", "PL = []\ndef leafy")); exec(cut("def leafy(objs):", "try:\n    src = load("))
MODELS = "/home/user/tools/assets/models/"; XC = 0.0; HN = 1.0; exec(cut("def arc_sweep(nm,", "AR = math.radians(33)"))
MATS = {}
def mat(k):
    if k in MATS: return MATS[k]
    g = not SILVER
    if k == "bright": m = old_metal("m_bright", (0.950, 0.620, 0.255), (0.74, 0.430, 0.150), (0.105, 0.052, 0.022), 0.16, 0.34) if g else old_metal("m_bright", (0.84, 0.835, 0.82), (0.62, 0.62, 0.625), (0.070, 0.066, 0.070), 0.16, 0.34)
    elif k == "satin": m = old_metal("m_satin", (0.860, 0.545, 0.215), (0.62, 0.350, 0.120), (0.090, 0.046, 0.020), 0.26, 0.44) if g else old_metal("m_satin", (0.72, 0.715, 0.70), (0.50, 0.50, 0.505), (0.060, 0.056, 0.060), 0.26, 0.44)
    elif k == "deep": m = old_metal("m_deep", (0.420, 0.240, 0.090), (0.290, 0.155, 0.055), (0.060, 0.032, 0.016), 0.26, 0.44) if g else old_metal("m_deep", (0.300, 0.295, 0.300), (0.200, 0.198, 0.205), (0.045, 0.043, 0.046), 0.26, 0.44)
    elif k == "blued": m = old_metal("m_blued", (0.200, 0.120, 0.470), (0.110, 0.060, 0.300), (0.030, 0.018, 0.070), 0.14, 0.30)       # steel blued by heat, toward violet
    elif k == "enamel": m = old_enamel()
    elif k == "ivory":
        m, nt, b = nmat("m_ivory"); tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nd(nt, "ShaderNodeTexNoise", Scale=5.0, Detail=8.0, Roughness=0.65); n2 = nd(nt, "ShaderNodeTexNoise", Scale=46.0, Detail=4.0, Roughness=0.6); [nt.links.new(tc.outputs["Object"], q.inputs["Vector"]) for q in (n1, n2)]
        c = mixc(nt, mrng(nt, n1.outputs["Fac"], 0.36, 0.68, 0.0, 1.0), (0.560, 0.455, 0.310), (0.700, 0.610, 0.460)); c = mixc(nt, mrng(nt, n2.outputs["Fac"], 0.56, 0.72, 0.0, 0.45), c, (0.400, 0.290, 0.170)); nt.links.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.42; b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Coat Roughness"].default_value = 0.16
    elif k == "ink": m, nt, b = nmat("m_ink"); b.inputs["Base Color"].default_value = (0.050, 0.026, 0.060, 1); b.inputs["Roughness"].default_value = 0.5
    elif k == "inkn": m, nt, b = nmat("m_inkn"); b.inputs["Base Color"].default_value = (0.700, 0.610, 0.460, 1); b.inputs["Roughness"].default_value = 0.5
    elif k == "starn": m, nt, b = nmat("m_starn"); b.inputs["Base Color"].default_value = (0.900, 0.820, 0.640, 1); b.inputs["Roughness"].default_value = 0.3; b.inputs["Emission Color"].default_value = (1.0, 0.90, 0.72, 1); b.inputs["Emission Strength"].default_value = 0.10
    MATS[k] = m; return m
I.silver = lambda look, polish=False: mat("bright" if polish else "satin"); I.steel = lambda look: mat("deep"); I.violet_metal = lambda look: mat("blued"); I.enamel = lambda look: mat("enamel"); I.band_mat = lambda look: mat("enamel"); I.body = lambda look: mat("satin")
I.face = lambda look, turned=True: mat("ivory") if look == "day" else mat("enamel"); I.face_mat = I.face; I.ink = lambda look: mat("ink" if look == "day" else "inkn"); I.glow = lambda look, k=1.0: mat("starn") if look == "night" else mat("blued"); I.striped = lambda look: mat("deep"); I.satin_enamel = lambda look: mat("enamel")
# ---- where it stands
WN = PL["win"]; tx = lambda x: WN[0] + x / 1127.0 * (WN[1] - WN[0]); ty = lambda y: WN[3] - y / 470.0 * (WN[3] - WN[2]); DIST = 3.9; PXU = 1127.0 / ((WN[1] - WN[0]) * DIST); CX, CZ, ZS = tx(PL["at"][0]) * DIST, ty(PL["at"][1]) * DIST, ty(PL["top"]) * DIST; RO_ = {"starchart": 1.385, "watch": 1.385, "dial": 1.385}.get(NAME, 1.385); K = PL["d"] / PXU / (2 * RO_); SQ = (PL["at"][0] - 235, 0, 470)     # the square of the card its pictures fill
def place_root(sc):
    """the dial turned to the eye, brought to its size, set in the cradle"""
    root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
    for o in list(sc.objects):
        if o is not root and o.parent is None and o.type in ("MESH", "CURVE", "FONT", "EMPTY"): o.parent = root
    root.matrix_world = Matrix.Translation(Vector((CX, DIST, CZ))) @ Matrix.Rotation(math.radians(float(os.environ.get("YAW", "0"))), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Scale(K, 4); bpy.context.view_layer.update()
I.face_on = place_root
def camera_(sc, **kw):
    cam = bpy.data.cameras.new("cam"); cam.clip_start = 0.05; cam.clip_end = 900; co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co; co.location = (0, 0, 0); co.rotation_euler = (math.radians(90), 0, 0); x0, x1 = tx(SQ[0]), tx(SQ[0] + SQ[2]); y0, y1 = ty(470), ty(0); cam.sensor_fit = "HORIZONTAL"; cam.angle = 2 * math.atan((x1 - x0) / 2); cam.shift_x = ((x0 + x1) / 2) / (x1 - x0); cam.shift_y = ((y0 + y1) / 2) / (x1 - x0); return co
C.camera = camera_; C.fit = lambda *a, **k: None
def proj(sc, cam, W, H):
    rnd = random.Random(3); A = []
    for _ in range(60):
        p = Vector((CX + rnd.uniform(-1.2, 1.2), DIST + rnd.uniform(-1.0, 1.0), CZ + rnd.uniform(-1.2, 1.2))); q = world_to_camera_view(sc, cam, p); x, y = q.x * W, (1 - q.y) * H; X, Y, Z = p; A.append([X, Y, Z, 1, 0, 0, 0, 0, -x * X, -x * Y, -x * Z, -x]); A.append([0, 0, 0, 0, X, Y, Z, 1, -y * X, -y * Y, -y * Z, -y])
    _, _, vt = np.linalg.svd(np.array(A)); P = vt[-1].reshape(3, 4); return (P / (P[2] @ np.array([CX, DIST, CZ, 1.0]))).tolist()
LM.proj_matrix = proj
# ---- the cradle, the stone, the plants: zz_ names, never a part of the instrument
ZZ = []
def surroundings(sc):
    global XC, HN, ZZ
    globals()["s"] = sc
    before = {o.name for o in sc.objects}; ro = RO_ * K; XC = 0.0; HN = (CZ - ZS); g = mat("bright"); w = 0.145 * K + 0.012; lo = ro - 0.045; hi = HN - 0.050
    o = arc_sweep("zz_cradle", [(lo, -w - 0.020), (hi - 0.010, -w - 0.020), (hi, -w - 0.008), (hi, w + 0.008), (hi - 0.010, w + 0.020), (lo, w + 0.020), (lo, w), (ro + 0.004, w - 0.002), (ro + 0.004, -w + 0.002), (lo, -w)], -math.radians(30), math.radians(30), g)
    for sg in (-1, 1): a = math.pi + sg * math.radians(30); rm = (lo + hi) / 2; o = C.lathe("zz_boss%d" % (sg + 1), [(0.0, -w - 0.040), (0.015, -w - 0.040), (0.026, -w - 0.034), (0.040, -w - 0.028), (0.048, -w - 0.022), (0.048, w + 0.022), (0.040, w + 0.028), (0.0, w + 0.030)], 64, g); o.matrix_world = Matrix.Translation(Vector((rm * math.sin(a), 0, HN + rm * math.cos(a)))) @ Matrix.Rotation(math.radians(-90), 4, "X")
    o = C.lathe("zz_foot", [(0.0, 0.0), (0.440, 0.0), (0.452, 0.006), (0.456, 0.016), (0.450, 0.026), (0.436, 0.030), (0.430, 0.036), (0.400, 0.042), (0.300, 0.050), (0.160, 0.058), (0.0, 0.060)], 192, g); o.scale = (1.0, 0.44, 1.0); o = C.torus("zz_footE", 0.424, 0.0065, mat("enamel"), loc=(0, 0, 0.038), major=192, minor=12); o.scale = (1.0, 0.44, 1.0)
    glob = globals(); glob["STONE"] = tinted_stone(); glob["s"] = sc; block("zz_slab1", -1.20, 0.86, -2.3, 0.62, -0.60, 0.0, 3.0 + len(PLACE)); block("zz_slab2", 0.878, 3.0, -2.3, 0.60, -0.60, -0.006, 8.0 + len(PLACE)); plants(sc); bpy.context.view_layer.update(); mv = Matrix.Translation(Vector((CX, DIST, ZS)))
    for o in sc.objects:
        if o.name not in before and o.type in ("MESH", "CURVE"):
            if not o.name.startswith("zz_"): o.name = "zz_" + o.name
            o.matrix_world = mv @ o.matrix_world; ZZ.append(o.name)
    bpy.context.view_layer.update()
def tinted_stone():
    m = old_stone(); nt = m.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; src = b.inputs["Base Color"].links[0].from_socket; t = PL["tint"]; nt.links.new(mixc(nt, 1.0, src, tuple(v * PL["val"] for v in t), "MULTIPLY"), b.inputs["Base Color"]); return m
def plants(sc):
    try:
        if PL["plants"] == "garden":
            src = load("periwinkle_plant", ["periwinkle_plant_0%d_LOD0" % k for k in (2, 3, 4, 5, 6)]); Kp = 1 / 0.295; leafy(src); L_ = ((1, -1.10, 0.40, -0.05, 0.56, 0.4, -0.10, -0.55), (2, -0.98, 0.52, -0.05, 0.58, 2.1, -0.30, -0.10), (3, -1.16, 0.20, -0.06, 0.58, 4.0, 0.05, -0.75), (0, -1.14, 0.54, -0.20, 0.46, 1.2, -0.45, -0.55), (4, -0.88, 0.57, -0.05, 0.56, 5.2, -0.35, 0.25), (2, -1.06, 0.58, -0.10, 0.50, 0.9, -0.65, -0.25), (4, -1.14, 0.02, -0.06, 0.48, 2.6, 0.1, -0.6), (4, -1.08, 0.28, -0.04, 0.46, 3.9, 0.2, -0.2))
        else:
            src = [o for o in load_all("grass_medium_02")]; Kp = 1.0 / max(o.dimensions.z for o in src); dry(src); L_ = tuple((k % len(src), -1.20 + 0.07 * (k % 4) + R_.uniform(-0.05, 0.10), -0.10 + 0.085 * k + R_.uniform(-0.04, 0.04), -0.08, R_.uniform(0.34, 0.60), R_.uniform(0, 6.28), R_.uniform(-0.25, 0.1), R_.uniform(-0.45, -0.05)) for k in range(9)) + tuple((k % len(src), 0.868 + R_.uniform(-0.01, 0.01), -0.30 + 0.16 * k, -0.06, R_.uniform(0.12, 0.20), R_.uniform(0, 6.28), 0, R_.uniform(-0.2, 0.2)) for k in range(5))
        for i, (k, x, y, z, sz, rz, rx, ry) in enumerate(L_): o = src[k].copy(); sc.collection.objects.link(o); o.parent = None; o.location = (x, y, z); o.scale = (sz * Kp,) * 3; o.rotation_euler = (rx, ry, rz); o.name = "zz_plant%d" % i
    except Exception as e: print("PLANTS LEFT OUT", repr(e)[:200])
def load_all(n):
    with bpy.data.libraries.load(MODELS + "%s/%s.blend" % (n, n), link=False) as (src, dst): dst.objects = list(src.objects)
    for im in bpy.data.images:
        if im.filepath.startswith("//"): im.filepath = MODELS + n + "/" + im.filepath[2:]
    return sorted([o for o in dst.objects if o and o.type == "MESH" and "LOD0" in o.name or (o and o.type == "MESH" and "LOD" not in o.name)], key=lambda o: o.name)[:6]
def dry(objs):
    """grass that grows by the sea: paler, a little straw in it"""
    seen = set()
    for o in objs:
        for ms in o.material_slots:
            if not ms.material or ms.material.name in seen: continue
            seen.add(ms.material.name); t = ms.material.node_tree
            for n_ in [n_ for n_ in t.nodes if n_.type == "TEX_IMAGE" and n_.image and "diff" in n_.image.filepath]: hs = nd(t, "ShaderNodeHueSaturation", Hue=0.468, Saturation=0.72, Value=1.15); tos = [l.to_socket for l in n_.outputs["Color"].links]; t.links.new(n_.outputs["Color"], hs.inputs["Color"]); [t.links.new(hs.outputs[0], q) for q in tos]
# ---- the light: the panorama in its true direction, or the night's fire alone
FIRES = []
def lights_(sc, lk):
    global FIRES, ZZ
    FIRES = []; ZZ = []; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; wn = w.node_tree; wn.nodes.clear(); wo = wn.nodes.new("ShaderNodeOutputWorld"); bg = wn.nodes.new("ShaderNodeBackground"); bg.name = "bg"; wn.links.new(bg.outputs[0], wo.inputs[0]); tc = wn.nodes.new("ShaderNodeTexCoord"); mp = wn.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, -math.radians(PL["fw"] - 90.0)); wn.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); tx_ = wn.nodes.new("ShaderNodeTexEnvironment"); tx_.image = bpy.data.images.load(S + PL["hdr"], check_existing=True); wn.links.new(mp.outputs[0], tx_.inputs["Vector"]); wn.links.new(tx_.outputs["Color"], bg.inputs[0])
    for (p, e, sz) in (((-2.6, -2.2, 0.9), 30.0, 0.18), ((2.4, -2.9, 1.3), 9.0, 0.25)):
        l = bpy.data.lights.new("fire", "AREA"); l.shape = "DISK"; l.size = sz * 2; l.energy = e; l.color = (1.0, 0.56, 0.24); o = bpy.data.objects.new("fire", l); sc.collection.objects.link(o); q = Vector((CX, DIST, CZ)); o.location = q + Vector(p); o.rotation_euler = (q - o.location).to_track_quat("-Z", "Y").to_euler(); o.hide_render = True; FIRES.append(o)
    surroundings(sc)
    if PL.get("wall"):
        m, nt, b = nmat("sunlit_wall"); b.inputs["Base Color"].default_value = (*PL["wall"], 1); b.inputs["Roughness"].default_value = 0.8
        o = C.box("zz_wall", (9.0, 0.3, 5.6), m, loc=(CX - 0.4, -3.3, 1.7)); ZZ.append("zz_wall"); o = C.box("zz_floor", (9.0, 6.0, 0.1), m, loc=(CX - 0.4, -0.9, -1.15)); ZZ.append("zz_floor")
        for k in range(5): o = C.cyl("zz_col%d" % k, 0.34, 5.6, m, loc=(CX - 4.0 + 1.9 * k, -2.75, 1.7), verts=48); ZZ.append(o.name)
I.lights = lights_
def light_by(sc, which):
    sc.world.node_tree.nodes["bg"].inputs[1].default_value = 1.0 if which == "env" else 0.0
    for o in FIRES: o.hide_render = which == "env"
def cyc(sc, samples):
    sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = samples; cy.filter_width = 1.15; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.018; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 10; cy.transmission_bounces = 10; cy.glossy_bounces = 5; cy.diffuse_bounces = 3; cy.transparent_max_bounces = 16; cy.blur_glossy = 0.6; cy.sample_clamp_indirect = 5.0; sc.render.film_transparent = True; cy.film_transparent_glass = True; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "16"; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", "4"))
def grab(sc, w, h):
    f = os.path.join(OUT, "tmp_%d.exr" % os.getpid()); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); ww, hh = im.size; a = np.empty(ww * hh * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(f); return a.reshape(hh, ww, 4)[::-1]
lin = lambda c: c * c * (0.305306 * c + 0.682171) + 0.012522 * c
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** 0.41667 - 0.055)
def moon(D): L_ = lin(D); g = (L_ @ np.array([0.25, 0.60, 0.15], np.float32))[..., None]; c = (g + (L_ - g) * 0.50) * np.array([0.60, 0.73, 1.10], np.float32); return c * (0.090 + 0.11 * g) + np.array([0.0006, 0.0008, 0.0020], np.float32)
FK = float(os.environ.get("FK", "1.0"))
def render_(sc, path, lk, size=900, samples=128):
    from PIL import Image
    cyc(sc, SPP); un = lambda a: np.maximum(a[..., :3], 0) / np.maximum(np.clip(a[..., 3:], 0, 1), 2e-3); light_by(sc, "env"); a = grab(sc, size, size); al = np.clip(a[..., 3:], 0, 1); o = grade(un(a))
    if lk == "night": light_by(sc, "fire"); f = grab(sc, size, size); light_by(sc, "env"); n = moon(o) + un(f) * FK; o = srgb(n * (1 + n / 6.0) / (1 + n) * 1.06)
    dark = np.clip(1 - o.max(-1, keepdims=True) * 12, 0, 1); al2 = np.clip((al - 0.10) / 0.90, 0, 1); al = al * (1 - dark) + al2 * dark
    Image.fromarray((np.dstack([np.clip(o, 0, 1), al]) * 255 + 0.5).astype(np.uint8), "RGBA").save(path); print("PIC", os.path.basename(path), flush=True)
I.render = render_
_objs = LM.objs; LM.objs = lambda sc: [o for o in _objs(sc) if not o.name.startswith("zz_")]; _sv = LM.set_vis
def set_vis_(sc, keep, catch=(), hold=(), hide_all_else=True):
    _sv(sc, keep, catch, hold)
    for n in ZZ: o = sc.objects[n]; cr = n.startswith(("zz_cradle", "zz_boss", "zz_foot")); o.hide_render = False; o.is_holdout = cr; o.visible_camera = cr
LM.set_vis = set_vis_; _idr = LM.id_render
def id_render_(sc, out, names_ids, size):
    for n in ZZ: sc.objects[n].hide_render = True
    bg_ = sc.world.node_tree.nodes["bg"].inputs[1]; v = bg_.default_value; bg_.default_value = 0.0; _idr(sc, out, names_ids, size); bg_.default_value = v
LM.id_render = id_render_
if MODE in ("layers", "both"): sys.argv = ["x", "--", NAME, os.path.join(OUT, NAME), LOOKS, str(SIZE)]; LM.main(); m = json.load(open(os.path.join(OUT, NAME, "layers.json"))); [L_.update(exact=True, stand=True, square=SQ) for L_ in m["looks"].values()]; json.dump(m, open(os.path.join(OUT, NAME, "layers.json"), "w"), indent=1)
if MODE in ("near", "both"):
    C.reset(); I._F.clear(); MATS.clear(); sc = bpy.context.scene; mod = __import__(LM.SPEC[NAME].get("module", "ing_" + NAME)); (mod.build_for(NAME) if hasattr(mod, "build_for") else mod.build)(sc, "day"); cutters = [o.name for o in sc.objects if o.type == "MESH" and o.hide_render]; place_root(sc); lights_(sc, "day"); cam = camera_(sc); X0_, X1_, Y0_, Y1_ = 560, 1127, 120, 470; KR = float(os.environ.get("KRES", "2")); a, b, c, d = tx(X0_), tx(X1_), ty(Y1_), ty(Y0_); cam.data.angle = 2 * math.atan((b - a) / 2); cam.data.shift_x = ((a + b) / 2) / (b - a); cam.data.shift_y = ((c + d) / 2) / (b - a); bpy.context.view_layer.update(); cyc(sc, SPP)
    for o in sc.objects:
        if o.type in ("MESH", "CURVE", "FONT") and not o.name.startswith("zz_") and o.name not in cutters: o.visible_camera = False
    W_, H_ = int((X1_ - X0_) * KR), int((Y1_ - Y0_) * KR)
    for which in ("env", "fire"): light_by(sc, which); np.save(os.path.join(OUT, "near_%s_%s.npy" % (NAME, which)), grab(sc, W_, H_).astype(np.float16)); print("NEAR", which, flush=True)
    json.dump({"box": [X0_, Y0_, X1_, Y1_]}, open(os.path.join(OUT, "near_%s.json" % NAME), "w"))
print("STAGED", NAME, PLACE)
