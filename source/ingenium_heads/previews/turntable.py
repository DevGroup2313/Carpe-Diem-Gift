"""turntable.py MODULE NAME OUT LOOK FRAMES SIZE : one new instrument option turning once round, in its own light and camera (1 January 2027),
for a live preview in which each option turns (the owner's words of 31 December 2026: "I want to see the live interactive previews of them
both. I am sick of you just sending still images of something that moves").

Built exactly as its page's option script builds it (ing_vocatio.py, ing_vesta.py ...: the same parts, materials, light and camera as its
full render), then turned about its upright axis, FRAMES pictures for one whole turn, each with a clear background."""
import importlib, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))   # (beside the option scripts it builds from)
sys.path.insert(0, HERE)
args = sys.argv[sys.argv.index("--") + 1:]
modname, name, out, look, frames, size = args[0], args[1], args[2], args[3], int(args[4]), int(args[5])
os.environ.setdefault("FINISH", "both")
import bpy
import ing_common as I
C = I.C
mod = importlib.import_module(modname)
build = mod.B[name]
os.makedirs(out, exist_ok=True)
C.reset(); I._F.clear(); s = bpy.context.scene
build(s, look)
I.lights(s, look)
CAMS = {"ing_vocatio": dict(el=12.0, az=-16.0), "ing_vesta": dict(el=12.0, az=-14.0), "ing_memoria": dict(el=12.0, az=-14.0),     # (each page's own, as its script
        "ing_opes": dict(el=12.0, az=-16.0), "ing_fabrica": dict(el=12.0, az=-16.0), "ing_custodia": dict(el=12.0, az=-14.0)}           #  renders it)
kw = dict(dict(dist=7.0, el=18.0, az=-14.0, lens=80), **CAMS.get(modname, {}))
cam = C.camera(s, **kw)
# one pivot under everything: the instrument turns, the light and the camera stay
piv = bpy.data.objects.new("turn", None); s.collection.objects.link(piv)
for o in list(s.objects):
    if o.type in ("MESH", "CURVE", "FONT") and o.parent is None:
        mw = o.matrix_world.copy(); o.parent = piv; o.matrix_world = mw
# the camera fitted to every angle of the turn at once (so nothing leaves the frame while it turns)
import mathutils
bpy.context.view_layer.update()
pts = []
for o in s.objects:
    if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render:
        pts += [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
r = max((p.x ** 2 + p.y ** 2) ** 0.5 for p in pts) if pts else 1.0
zmin, zmax = min(p.z for p in pts), max(p.z for p in pts)
ring = []
for k in range(16):
    a = 2 * math.pi * k / 16
    ring += [mathutils.Vector((r * math.cos(a), r * math.sin(a), zmin)), mathutils.Vector((r * math.cos(a), r * math.sin(a), zmax))]
holder = bpy.data.objects.new("fitbox", bpy.data.meshes.new("fitbox")); s.collection.objects.link(holder)
me = holder.data; me.from_pydata([tuple(v) for v in ring], [], []); holder.hide_render = True
C.fit(s, cam, 1.06)
bpy.data.objects.remove(holder, do_unlink=True)
samples = int(os.environ.get("ING_SAMPLES", "48"))
for k in range(frames):
    piv.rotation_euler = (0.0, 0.0, 2 * math.pi * k / frames)
    bpy.context.view_layer.update()
    I.render(s, os.path.join(out, "f%02d.png" % k), look, size, samples)
print("turntable:", modname, name, look, frames, "frames at", size, "->", out)
