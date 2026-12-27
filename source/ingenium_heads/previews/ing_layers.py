"""ing_layers.py NAME OUT_DIR [day|night|both] [SIZE] : one approved instrument, rendered in layers for the app (27 December 2026).

The owner's words (27 December 2026), of a live redraw: "These are not the designs that I approved of. Please stop and put the ones that I
chose and not this mess." So the app shows the very pictures she approved (refined at her word: ING_LOOK v2), not a redraw. For each look
this renders, with the approved camera and light:
  full.png       the whole picture, as approved (the app shows it until the layers are ready, and where motion is minimal)
  <layer>.png    each layer alone, bottom to top. What lies under a layer catches its shadow (Cycles's shadow catcher); what lies above it
                 is left out; parts drawn lower that stand in front of a layer whose outline never changes (a turning disc, a sphere) are
                 held out of it. The moving layers turn in the app about their own centres in their own planes.
  ids_<layer>.png every part of a layer that answers a press, each in its own flat colour (its index in the red channel), at half size
  sprite_*.png   small pictures moved whole (the orrery's planets; the panel's lamps lit; a toggle's other position; the book's pages)
  layers.json    the camera as a 3x4 projection (world to pixel), each layer's place, pivot and axis, the parts' names, the rooms' band, and
                 for the globe its stars and engraved lines (drawn turning in the app)
"""
import importlib, json, math, os, re, sys
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault("FINISH", "both")
import ing_common as I   # noqa: E402
C = I.C

def L(name, rx, kind="static", **kw):
    d = dict(name=name, rx=rx, kind=kind); d.update(kw); return d
# each instrument: its camera (as its preview), whether it was built flat and turned to the eye, its layers bottom to top (the first takes
# every part no other layer names), the parts that answer a press (id, pattern), and the band whose rooms are read by their angle
SPEC = {
  "turret": dict(cam=dict(el=14.0, az=-14.0), face=True, layers=[
      L("base", None), L("drum", r"^(drum|floor|eng\d+|lip\d|bowl\d|jewel\d|stud\d|heart)", "spin", pivot=(0, 0, 0.15))],
      parts=[("cup%d" % i, r"^(lip|bowl|jewel|stud)%d(n)?$" % i) for i in range(5)] + [("heart", r"^heart"), ("drum", r"^(drum|floor|eng)"),
             ("case", r"^(case|rope|band|bandlip|tick|num|gb|index)")]),
  "movement": dict(cam=dict(el=14.0, az=-14.0), face=True, layers=[
      L("base", None), L("left", r"^(side0|boss0|ph0|pv0)$", "spin", pivot=(-0.835, 0, 0.11)), L("right", r"^(side1|boss1|ph1|pv1)$", "spin", pivot=(0.835, 0, 0.11)),
      L("big", r"^(big|ring|heart|jewel0)", "spin", pivot=(0, 0, 0.12))],
      parts=[("left", r"^(side0|boss0|ph0|pv0)$"), ("right", r"^(side1|boss1|ph1|pv1)$"), ("big", r"^(big|ring|heart|jewel0)"), ("case", r"^(case|rope|band|word|floor|eng|star|chaton|cj)")]),
  "starchart": dict(cam=dict(el=14.0, az=-14.0), face=True, band=dict(z=0.143, r=1.11, n=6, first=90, step=-60), layers=[
      L("base", None), L("wheel", r"^(st\d+|con\d|eng\d)", "spin", pivot=(0, 0, 0.145)),
      L("cover", r"^(plate|horizon|hz|pole|rose)", "static")],
      parts=[("band", r"^(band|room\d|sep\d)"), ("wheel", r"^(wheel|st\d+|con\d|eng\d)"), ("cover", r"^(plate|horizon|hz)"), ("pole", r"^(pole|rose)"), ("case", r"^(case|rope)")]),
  "watch": dict(cam=dict(el=14.0, az=-14.0), face=True, band=dict(z=0.143, r=1.12, n=8, first=90, step=-45), layers=[
      L("base", None), L("g1", r"^g1$", "spin", pivot=(-0.3, 0.3, 0.155)), L("g2", r"^g2$", "spin", pivot=(0.33, 0.38, 0.16)), L("g3", r"^g3$", "spin", pivot=(0.22, -0.08, 0.16)),
      L("bal", r"^(bal|arm\d|ts\d+|hair)$", "spin", pivot=(-0.15, -0.55, 0.24)), L("over", r"^(br\d|sc\d|cht\d|j\d|mk)", "static")],
      parts=[("band", r"^(band|r\d)"), ("g1", r"^g1$"), ("g2", r"^g2$"), ("g3", r"^g3$"), ("bal", r"^(bal|arm\d|ts\d+|hair)$"), ("bridge", r"^(br\d|sc\d|cht\d|j\d|mk)"),
             ("case", r"^(case|rope|plate)")]),
  "dial": dict(cam=dict(el=14.0, az=-14.0), face=True, band=dict(z=0.163, r=1.11, n=8, first=90, step=-45), layers=[
      L("base", None), L("face", r"^(face|t\d+|n\d+|eng\d)", "spin", pivot=(0, 0, 0.163)), L("knob", r"^(knob|kn\d+|cap|rose|heart)", "static"),
      L("lever", r"^(lever|lb)$", "spin", pivot=(1.48, -0.25, 0.0), axis=(1, 0, 0))],
      parts=[("band", r"^(band|r\d)"), ("knob", r"^(knob|kn\d+|cap|rose|heart)"), ("face", r"^(face|t\d+|n\d+|eng\d)"), ("lever", r"^(lever|lb)$"), ("case", r"^(bezel|rope|idx)")]),
  "gyro": dict(cam=dict(el=10.0, az=-20.0), face=False, layers=[
      L("base", None), L("outer", r"^(outer|outer_e|s\d(n)?)$", "spin", pivot=(0, 0, 1.25), axis=(0, -1, 0)),
      L("rotor", r"^(rstar.*)$", "spin", pivot=(0.06 * math.sin(math.radians(35)), -0.06 * math.cos(math.radians(35)), 1.25), axis=(math.sin(math.radians(35)), -math.cos(math.radians(35)), 0), holdout=r"^mid$"),
      L("over", r"^(axle|j1)$", "static")],
      parts=[("s%d" % i, r"^s%d(n)?$" % i) for i in range(8)] + [("outer", r"^(outer|outer_e)$"), ("rotor", r"^(rotor|rrim|axle|j1|rstar.*)$"), ("frame", r"^(mid|fork|foot|rope|post)")]),
  "panel": dict(cam=dict(el=16.0, az=-12.0), face=True, layers=[
      L("base", None), L("sel", r"^pointer$", "spin", pivot=(-0.6, -0.05, 0.32)), L("kb0", r"^kd0$", "spin", pivot=(0.5, 0.48, 0.175)),
      L("kb1", r"^kd1$", "spin", pivot=(0.98, 0.48, 0.175)), L("needle", r"^needle$", "spin", pivot=(0.728, -0.072, 0.08)),
      L("tg0", r"^(tg0|tt0)$", "swap"), L("tg1", r"^(tg1|tt1)$", "swap"), L("tg2", r"^(tg2|tt2)$", "swap")],
      parts=[("lamp%d" % i, r"^(lamp|lc|ln)%d$" % i) for i in range(8)] + [("sel", r"^(sel|sk\d+|pointer)$"), ("kb0", r"^(kb0|kd0)$"), ("kb1", r"^(kb1|kd1)$"),
             ("tg0", r"^(tg0|tt0|tb0)$"), ("tg1", r"^(tg1|tt1|tb1)$"), ("tg2", r"^(tg2|tt2|tb2)$"), ("meter", r"^(meter|mrim|mring|mt\d+|needle)$"), ("plate", r"^(plate|fr|field|frim|title)")]),
  "orrery": dict(cam=dict(el=24.0, az=-16.0), face=False, band=dict(z=0.215, r=0.80, n=6, first=90, step=-60, tilt=True), layers=[
      L("base", None), L("planets", r"^(arm\d|pl\d|ringp)$", "orbit"), L("top", r"^(sun|rose)", "static")],
      parts=[("pl%d" % i, r"^pl%d$|^ringp$" % i if i == 2 else r"^pl%d$" % i) for i in range(6)] + [("sun", r"^(sun|rose)"), ("band", r"^(band|r\d)"), ("stand", r"^(base|rope|post|orbit)")]),
  "book": dict(cam=dict(el=16.0, az=-12.0), face=False, layers=[
      L("base", None), L("words", r"^(t1|t2)$", "pages"), L("ribbon", r"^ribbon$", "static")],
      parts=[("right", r"^(pg1|t1|t2|ln\d|hr)"), ("left", r"^(pg-1|ll\d)"), ("clasp", r"^(clasp|cj)"), ("ribbon", r"^ribbon$"), ("book", r"^(cover|edge|cn|spine|sb)"), ("stand", r"^(board|lip|stem|rope|foot)")]),
  "globe": dict(cam=dict(el=14.0, az=-18.0), face=False, band=dict(z=1.216, r=1.0, n=6, first=90, step=-60), layers=[
      L("base", None), L("sphere", r"^globe$", "sphere", holdout=r"^(meridian|dg\d+|horizon|hz_o|hz_i|r\d+|pole)"), L("marks", r"^(cl\d+|cs\d+_\d+|st\d+)$", "marks")],
      parts=[("band", r"^(horizon|hz_o|hz_i|r\d)"), ("globe", r"^(globe|cl\d+|cs\d+_\d+|st\d+)$"), ("stand", r"^(meridian|dg\d+|leg|foot|rope|pole)")]),
  # Mentes's new options: five places, one for each model kept (cup0..cup4, as the turret's chambers)
  "cloches": dict(cam=dict(el=14.0, az=-14.0), face=False, layers=[L("base", None)] + [L("bell%d" % i, r"^(bell|bellr|knob|kgem)%d$" % i, "lift") for i in range(5)],
      parts=[("cup%d" % i, r"^(bell|bellr|knob|kgem|plinth|pring|coll|mind|stud|num)%d$" % i) for i in range(5)] + [("heart", r"^(cstar|col)"), ("case", r"^(tray|rope|inlay|word|eng)")]),
  "bookwheel": dict(cam=dict(el=10.0, az=-16.0), face=False, layers=[
      L("base", None), L("wheel", r"^(band|bandb|ropeo|ropei|wtop\d+|wbot\d+|spoke\d|bead\d|hub|hubr|heart)", "spin", pivot=(0, -0.02, 1.42), axis=(0, -1, 0)),
      L("books", r"^book\d", "orbit", groups=[dict(rx=r"^book%d" % k, centre=(0.9 * math.cos(math.radians(90 + k * 72)), -0.16, 1.42 + 0.9 * math.sin(math.radians(90 + k * 72))),
                                                 axis_point=(0, -0.16, 1.42), e1=(1, 0, 0), e2=(0, 0, 1)) for k in range(5)])],
      parts=[("cup%d" % i, r"^book%d" % i) for i in range(5)] + [("heart", r"^(hub|heart)"), ("wheel", r"^(band|bandb|ropeo|ropei|wtop|wbot|spoke|bead)"), ("stand", r"^(foot|fband|rope|word|leg|brace|axle|boss)")]),
  "valves": dict(cam=dict(el=16.0, az=-14.0), face=False, lamps=dict(rx=r"^fil%d$", n=5, k=2.6), layers=[
      L("base", None), L("needle", r"^needle$", "spin", pivot=(0.5, -0.4, 0.104), axis=(0, -1, 0))],
      parts=[("cup%d" % i, r"^(sock|sring|bulb|getter|plate|grid|fil|mica|stud|num)%d$" % i) for i in range(5)] + [("meter", r"^(meter|mrim|mt\d+|needle)$"), ("lamp", r"^(lamp|lampr)$"), ("case", r"^(chassis|deck|rope|band|word)")]),
  # Concordia's: two places, one for each model joined (left, right), and their joining
  "alembic": dict(cam=dict(el=14.0, az=-14.0), face=False, fx=dict(bubbles=["fl0q", "fl1q", "blendq"], drop=((0.0, -0.42, 0.75), (0.0, -0.42, 0.34))), layers=[L("base", None)],
      parts=[("left", r"^(fl0|fl0q|fl0c|ring0|tl0\d|neck0)$"), ("right", r"^(fl1|fl1q|fl1c|ring1|tl1\d|neck1)$"), ("still", r"^(still|sband|word\d+|sh|finial|fgem)"),
             ("blend", r"^(blend|blendq|blendc|spout|drop)$"), ("base", r"^base$")]),
  "harmonograph": dict(cam=dict(el=18.0, az=-16.0), face=False, card=dict(centre=(0, 0, 1.02 + 0.066), r=0.33), layers=[
      L("base", None), L("penA", r"^(rod0|bob0|bobr0|bh0.*)$", "spin", pivot=(-0.42, -0.02, 1.02 - 0.08), axis=(0, -1, 0)),
      L("penB", r"^(rod1|bob1|bobr1|bh1.*)$", "spin", pivot=(0.42, -0.02, 1.02 - 0.08), axis=(0, -1, 0))],
      parts=[("left", r"^(rod0|bob0|bobr0|bh0)"), ("right", r"^(rod1|bob1|bobr1|bh1)"), ("card", r"^(card|figure|turn|pen|tip|arm|post)"), ("table", r"^(table|band|rope|word|leg|foot|bar|piv)")]),
  # the Adamas holders (Ingenium 8.93), beneath the page's own live diamond: seen through its scene's camera (ing_hold.py)
  "hcradle": dict(module="ing_hold", shader_cam=True, face=False, lamps=dict(rx=r"^hs%d$", n=4, k=2.2), layers=[L("base", None)],
      parts=[("stones", r"^hs\d"), ("horizon", r"^(horizon|horizone)$"), ("meridians", r"^(mer\d|tropic)$"), ("star", r"^star"), ("base", r"^(base|rope|band|word|post)")]),
  "hcrown": dict(module="ing_hold", shader_cam=True, face=False, lamps=dict(rx=r"^cs%d$", n=8, k=2.2), layers=[L("base", None)],
      parts=[("points", r"^fl\d"), ("stones", r"^cs\d"), ("coronet", r"^(coronet|corrim|corband)$"), ("star", r"^star"), ("foot", r"^(foot|rope|band|word|stem|knop)")]),
  "hhalo": dict(module="ing_hold", shader_cam=True, face=False, layers=[L("base", None), L("halo", r"^(halo\d+|hring)$", "spin", pivot=(0, 0, 0.505), axis=(0, 0, 1))],
      parts=[("halo", r"^(halo\d+|hring)$"), ("pearls", r"^pearl\d+"), ("star", r"^star"), ("seat", r"^seat$"), ("plinth", r"^(plinth|band)$")]),
  "forks": dict(cam=dict(el=12.0, az=-14.0), face=False, layers=[
      L("base", None)] + [L("%s_t%d" % (f, k), r"^%st%d$" % (f, k), "spin", pivot=(x, 0.05, 0.4 + 0.38 + 0.1), axis=(0, -1, 0)) for f, x in (("fa", -0.36), ("fb", 0.36)) for k in (0, 1)],
      parts=[("left", r"^fa(t\d|col|stem|crown|gem)$"), ("right", r"^fb(t\d|col|stem|crown|gem)$"), ("mallet", r"^(cr\d|handle|head|hend)$"), ("box", r"^(box|face|rope|hole|dark|holer|word)")]),
}

CUT = set()   # (27 December 2026) the cutters: the meshes the build left hidden, taken once, before any layer hides a part
def objs(s):
    # a part a layer hid stays a part (it was taken for a cutter when its name began with h: the halo's stones, the hub, her star "heart")
    return [o for o in s.objects if o.type in ("MESH", "CURVE", "FONT") and not (o.type == "MESH" and (o.display_type == "WIRE" or o.name in CUT))]
def layer_of(spec, name):
    for k, Ly in enumerate(spec["layers"]):
        if k and Ly["rx"] and re.search(Ly["rx"], name): return k
    return 0
def proj_matrix(s, cam, W, H):
    """the camera as a 3x4 matrix taking world points to pixels (fitted to Blender's own projection: exact for a pinhole camera)"""
    import random
    rnd = random.Random(3); A = []; bb = []
    for _ in range(40):
        p = Vector((rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6), rnd.uniform(-0.4, 2.6))); q = world_to_camera_view(s, cam, p)
        x, y = q.x * W, (1 - q.y) * H; X, Y, Z = p
        A.append([X, Y, Z, 1, 0, 0, 0, 0, -x * X, -x * Y, -x * Z, -x]); A.append([0, 0, 0, 0, X, Y, Z, 1, -y * X, -y * Y, -y * Z, -y])
    import numpy as np
    _, _, vt = np.linalg.svd(np.array(A)); P = vt[-1].reshape(3, 4); P = P / P[2, 3] if abs(P[2, 3]) > 1e-12 else P
    return P.tolist()
def crisp(path):
    """sharpened a little (her word: "crisp and sharp"): an unsharp mask on the colour, premultiplied so that no edge gains a halo"""
    from PIL import Image, ImageFilter
    import numpy as np
    im = Image.open(path).convert("RGBA"); a = np.asarray(im).astype(np.float32) / 255.0; al = a[..., 3:4]
    pm = Image.fromarray((np.clip(a[..., :3] * al, 0, 1) * 255 + 0.5).astype(np.uint8)); sh = np.asarray(pm.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55, threshold=1))).astype(np.float32) / 255.0
    rgb = np.where(al > 0.004, np.clip(sh / np.maximum(al, 0.004), 0, 1), 0.0); out = np.concatenate([rgb, al], axis=-1)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA").save(path)
def bbox(path):
    from PIL import Image
    im = Image.open(path); b = im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox(); return list(b) if b else [0, 0, 0, 0]
def border(s, cam, names, margin=0.05):
    """render only the part of the frame a layer covers (its shadow's reach added): the same picture, made far sooner"""
    xs, ys = [], []
    for n in names:
        o = s.objects[n]
        for c in o.bound_box:
            q = world_to_camera_view(s, cam, o.matrix_world @ Vector(c)); xs.append(q.x); ys.append(q.y)
    r = s.render
    if not xs: r.use_border = False; return
    r.use_border = True; r.use_crop_to_border = False
    r.border_min_x = max(0.0, min(xs) - margin); r.border_max_x = min(1.0, max(xs) + margin); r.border_min_y = max(0.0, min(ys) - margin); r.border_max_y = min(1.0, max(ys) + margin)
def set_vis(s, keep, catch=(), hold=(), hide_all_else=True):
    for o in objs(s):
        o.is_shadow_catcher = o.name in catch; o.is_holdout = o.name in hold
        vis = (o.name in keep) or (o.name in catch) or (o.name in hold)
        o.hide_render = not vis
def id_render(s, out, names_ids, size):
    """the parts of a layer, each in its own flat colour (red = its index): Cycles, one sample, light from nothing but the parts' own
    flat glow, no smoothing, no dither, the colours written raw (Blender's quick engine needs a graphics card this machine has not)"""
    sc = s; mats = {}; saved = {}
    for o, i in names_ids:
        m = mats.get(i)
        if m is None:
            m = bpy.data.materials.new("id%d" % i); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (i / 255.0, 0.0, 0.0, 1.0); em.inputs["Strength"].default_value = 1.0
            on = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], on.inputs["Surface"]); mats[i] = m
        saved[o.name] = [sl.material for sl in o.material_slots]
        if o.material_slots:
            for sl in o.material_slots: sl.material = m
        else: o.data.materials.append(m)
    sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = False; sc.cycles.filter_width = 0.01; sc.cycles.max_bounces = 0
    sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0; sc.render.dither_intensity = 0.0; sc.render.film_transparent = True
    rx, ry = sc.render.resolution_x, sc.render.resolution_y; sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "8"; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.dither_intensity = 1.0
    for o, i in names_ids:
        ms = saved[o.name]
        if ms:
            for sl, m0 in zip(o.material_slots, ms): sl.material = m0
        else: o.data.materials.clear()
def main():
    args = sys.argv[sys.argv.index("--") + 1:]; name, out = args[0], args[1]; looks = ["day", "night"] if len(args) < 3 or args[2] == "both" else [args[2]]
    size = int(args[3]) if len(args) > 3 else 1100; samples = int(os.environ.get("ING_SAMPLES", "160")); spec = SPEC[name]
    mod = importlib.import_module(spec.get("module", "ing_" + name)); os.makedirs(out, exist_ok=True); meta = {"name": name, "size": size, "looks": {}}
    build = mod.build_for(name) if hasattr(mod, "build_for") else mod.build
    for look in looks:
        d = os.path.join(out, look); os.makedirs(d, exist_ok=True)
        C.reset(); I._F.clear(); s = bpy.context.scene; build(s, look)
        if name == "panel":   # every lamp dark in the picture; the lit lamp is drawn on it in the app (the open room's)
            for o in s.objects:
                if re.match(r"^lamp\d$", o.name): o.data.materials.clear(); o.data.materials.append(I.jewel(look))
        if spec["face"]: I.face_on(s)
        CUT.clear(); CUT.update(o.name for o in s.objects if o.type == "MESH" and o.hide_render)
        I.lights(s, look)
        if spec.get("shader_cam"): cam = s.camera   # (the Adamas holders: the scene's own camera, set by the build; nothing fitted)
        else: kw = dict(dict(dist=7.0, el=18.0, az=-14.0, lens=80), **spec["cam"]); cam = C.camera(s, **kw); C.fit(s, cam, 1.08)
        # (27 December 2026) the instrument is framed as it always was, in Blender's first frame; its camera is then taken in the square
        # frame its pictures are made in (taken in the first frame, it stretched every place the app reckons, nine to sixteen, up and down)
        s.render.resolution_x = s.render.resolution_y = size; s.render.pixel_aspect_x = s.render.pixel_aspect_y = 1.0
        bpy.context.view_layer.update(); root = s.objects.get("root"); M = root.matrix_world.copy() if (spec["face"] and root) else Matrix.Identity(4)
        if spec.get("shader_cam") and "ing_M" in s: v = list(s["ing_M"]); M = Matrix([v[0:4], v[4:8], v[8:12], v[12:16]])   # (pivots given in the holder's own frame)
        P = proj_matrix(s, cam, size, size); allo = objs(s); names = [o.name for o in allo]
        lay_of = {o.name: layer_of(spec, o.name) for o in allo}
        lm = {"P": P, "layers": [], "parts": [p for p, _ in spec["parts"]]}
        # the whole picture first, as approved
        def R(path, part=None, sz=None):
            if os.environ.get("ING_LAYER_REUSE") and os.path.exists(path): return
            if part: border(s, cam, part)
            else: s.render.use_border = False
            I.render(s, path, look, sz or size, samples); crisp(path); s.render.use_border = False
        # the whole picture, at half size: the app shows it only while the layers are made ready, and takes the sheen's outline from it
        set_vis(s, set(names)); R(os.path.join(d, "full.png"), names, size // 2); lm["full_scale"] = 0.5
        for k, Ly in enumerate(spec["layers"]):
            mine = [n for n in names if lay_of[n] == k]
            if not mine: continue
            below = [n for n in names if lay_of[n] < k]
            hold = [n for n in names if Ly.get("holdout") and re.search(Ly["holdout"], n) and lay_of[n] < k]
            catch = [n for n in below if n not in hold] if k else []
            entry = {"name": Ly["name"], "kind": Ly["kind"]}
            if Ly["kind"] in ("spin",):
                piv = M @ Vector(Ly["pivot"]); ax = (M.to_3x3() @ Vector(Ly.get("axis", (0, 0, 1)))).normalized()
                entry["pivot"] = list(piv); entry["axis"] = list(ax)
            if Ly["kind"] == "orbit" and Ly.get("groups"):   # sprites carried round a wheel, kept upright (the bookwheel's books)
                orb = []
                for i, g in enumerate(Ly["groups"]):
                    keep = {n for n in mine if re.search(g["rx"], n)}; set_vis(s, keep, catch=set(below)); f = os.path.join(d, "sprite_%s%d.png" % (Ly["name"], i)); R(f, list(keep))
                    c = Vector(g["centre"]); ap = Vector(g["axis_point"]); e1 = Vector(g["e1"]); e2 = Vector(g["e2"]); v = c - ap
                    orb.append({"i": i, "centre": list(c), "axis_point": list(ap), "e1": list(e1), "e2": list(e2), "r": v.length, "a0": math.atan2(v.dot(e2), v.dot(e1)), "box": bbox(f), "file": "sprite_%s%d.png" % (Ly["name"], i)})
                entry["orbits"] = orb; entry["upright"] = True; lm["layers"].append(entry); continue
            if Ly["kind"] == "orbit":   # the planets apart: each a sprite; the arms drawn in the app from these points
                orb = []
                for i in range(6):
                    pl = s.objects.get("pl%d" % i); arm0 = Vector((0, 0, pl.location.z)); r = Vector((pl.location.x, pl.location.y, 0)).length
                    keep = {"pl%d" % i} | ({"ringp"} if i == 2 else set())
                    set_vis(s, keep); f = os.path.join(d, "sprite_pl%d.png" % i); R(f, list(keep))
                    orb.append({"i": i, "centre": list(pl.matrix_world.translation), "axis_point": list(arm0), "r": r, "a0": math.atan2(pl.location.y, pl.location.x), "box": bbox(f), "file": "sprite_pl%d.png" % i})
                entry["orbits"] = orb; lm["layers"].append(entry); continue
            if Ly["kind"] == "marks":   # the globe's stars and lines, drawn turning in the app
                st = []
                for n in mine:
                    o = s.objects[n]
                    if o.type == "MESH" and re.match(r"^(cs|st)", n): st.append([round(v, 5) for v in o.matrix_world.translation] + [round(max(o.dimensions) / 2, 5), 1 if n.startswith("cs") else 0])
                ln = []
                for n in mine:
                    o = s.objects[n]
                    if o.type == "CURVE" and n.startswith("cl"):
                        pts = [list(o.matrix_world @ Vector(p.co[:3])) for p in o.data.splines[0].points]; ln.append([[round(v, 5) for v in q] for q in pts])
                entry["stars"] = st; entry["lines"] = ln; entry["centre"] = [0, 0, 1.2]; entry["axis"] = [0, 0, 1]; lm["layers"].append(entry); continue
            if Ly["kind"] == "swap":    # a toggle: its picture as built, and its other position
                set_vis(s, set(mine), catch=set(below)); f = os.path.join(d, Ly["name"] + "_a.png"); R(f, mine)
                k0 = int(Ly["name"][-1]); x = [0.38, 0.74, 1.1][k0]; piv = Vector((x, -0.45, 0.08)); ang = math.radians(61.2) * (1 if k0 != 1 else -1)
                Rm = Matrix.Translation(M @ piv) @ (M.to_3x3() @ Matrix.Rotation(ang, 3, "X") @ M.to_3x3().inverted()).to_4x4() @ Matrix.Translation(-(M @ piv))
                saved = {n: s.objects[n].matrix_world.copy() for n in mine}
                for n in mine: s.objects[n].matrix_world = Rm @ s.objects[n].matrix_world
                f2 = os.path.join(d, Ly["name"] + "_b.png"); R(f2, mine)
                for n in mine: s.objects[n].matrix_world = saved[n]
                entry["files"] = [Ly["name"] + "_a.png", Ly["name"] + "_b.png"]; entry["boxes"] = [bbox(f), bbox(f2)]; entry["on"] = k0 != 1; lm["layers"].append(entry); continue
            set_vis(s, set(mine), catch=set(catch), hold=set(hold)); f = os.path.join(d, Ly["name"] + ".png"); R(f, mine if k else names)
            entry["file"] = Ly["name"] + ".png"; entry["box"] = bbox(f)
            if Ly["kind"] == "pages":   # the book's title words for each room: the right page's words, made again for each
                entry["files"] = [entry["file"]]
            # the parts of this layer that answer a press, at half size
            ids = []
            for n in mine:
                for pi, (pid, prx) in enumerate(spec["parts"]):
                    if re.search(prx, n): ids.append((s.objects[n], pi + 1)); break
            if ids:
                set_vis(s, set(o.name for o, _ in ids)); fi = os.path.join(d, "ids_" + Ly["name"] + ".png"); id_render(s, fi, ids, size // 2); entry["ids"] = "ids_" + Ly["name"] + ".png"
            lm["layers"].append(entry)
        if name == "panel":   # the eight lamps lit: one picture, each lamp's place in it
            lamps = [s.objects["lamp%d" % i] for i in range(8)]
            for o in lamps: o.data.materials.clear(); o.data.materials.append(I.glow(look, 1.6))
            set_vis(s, set(o.name for o in lamps)); f = os.path.join(d, "sprite_lamps.png"); R(f, [o.name for o in lamps])
            pts = []
            for o in lamps:
                q = world_to_camera_view(s, cam, o.matrix_world.translation); pts.append([q.x * size, (1 - q.y) * size])
            lm["lamps"] = {"file": "sprite_lamps.png", "at": pts, "r": 0.06 * size / 2.9}
        if spec.get("lamps"):   # the lit pieces, one picture, and each piece's place in it (its box)
            lp = spec["lamps"]; lit = [s.objects[n] for n in names if re.match(lp["rx"].replace("%d", r"\d"), n)]
            for o in lit: o.data.materials.clear(); o.data.materials.append(I.glow(look, lp.get("k", 2.0)))
            set_vis(s, set(o.name for o in lit)); f = os.path.join(d, "sprite_lamps.png"); R(f, [o.name for o in lit])
            boxes = []
            for i in range(lp["n"]):
                o = s.objects[lp["rx"].replace("^", "").replace("$", "") % i]; xs, ys = [], []
                for c in o.bound_box:
                    q = world_to_camera_view(s, cam, o.matrix_world @ Vector(c)); xs.append(q.x * size); ys.append((1 - q.y) * size)
                boxes.append([min(xs) - 6, min(ys) - 6, max(xs) + 6, max(ys) + 6])
            lm["lamps"] = {"file": "sprite_lamps.png", "boxes": boxes}
        if spec.get("fx"):   # the alembic's bubbles and its drop: where they are drawn in the picture
            fx = spec["fx"]; fxo = {"bubbles": []}
            for k, n in enumerate(fx.get("bubbles", [])):
                o = s.objects[n]; xs, ys = [], []
                for c in o.bound_box:
                    q = world_to_camera_view(s, cam, o.matrix_world @ Vector(c)); xs.append(q.x * size); ys.append((1 - q.y) * size)
                fxo["bubbles"].append({"box": [min(xs), min(ys), max(xs), max(ys)], "k": k})
            if fx.get("drop"):
                pts = []
                for p in fx["drop"]:
                    q = world_to_camera_view(s, cam, Vector(p)); pts.append([q.x * size, (1 - q.y) * size])
                fxo["drop"] = pts
            lm["fx"] = fxo
        if spec.get("card"):   # the harmonograph's card, where the trace is drawn: its plane
            cd = spec["card"]; lm["card"] = {"centre": list(M @ Vector(cd["centre"])), "e1": [1, 0, 0], "e2": [0, 1, 0], "r": cd["r"]}
        if spec.get("band"):
            b = spec["band"]; c = M @ Vector((0, 0, b["z"])); n = (M.to_3x3() @ Vector((0, 0, 1))).normalized(); e1 = (M.to_3x3() @ Vector((1, 0, 0))).normalized(); e2 = n.cross(e1)
            lm["band"] = {"centre": list(c), "e1": list(e1), "e2": list(e2), "r": b["r"], "n": b["n"], "first": b["first"], "step": b["step"]}
        if spec.get("shader_cam"): lm["exact"] = True; lm["lift"] = float(s.get("ing_lift", 0.0)); lm["fit"] = float(s.get("ing_fit", 1.0))
        meta["looks"][look] = lm
        print("LAYERS", name, look, [x["name"] for x in lm["layers"]])
    json.dump(meta, open(os.path.join(out, "layers.json"), "w"), indent=1)
if __name__ == "__main__":
    main()
