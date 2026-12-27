"""ing_vocatio.py NAME OUT [day|night|both] [SIZE] : three new options for Vocatio's head (27 December 2026), its compass kept as a choice.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal).
Vocatio is the career studio: finding where you stand and where you are going. So:
  sextant     a navigator's sextant in silver: its arc engraved with degrees, its index arm with a violet enamel vernier, mirrors and a
              small telescope, her star engraved on its frame, on a turned stand
  lighthouse  a lighthouse lens: rings of faceted crystal round a lilac light, in a silver lantern with a domed cap and a gallery, its
              beam turning
  telescope   a brass-free silver telescope on a tripod, its tube banded in violet enamel with VOCATIO engraved, a crystal at its eyepiece"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
from ing_valves import stand_up, rope_line
C = I.C
def glass(look):
    m = C.glass(rgb=(0.97, 0.96, 1.0) if look == "day" else (0.9, 0.88, 1.0), rough=0.012, ior=1.47); m.name = "vglass_" + look; return m
def build_sextant(s, look):
    # the frame: a sector of 60 degrees, its arc engraved; all built flat, then stood up to face the eye
    R = 1.0; obs = []
    a0, a1 = math.radians(240), math.radians(300)
    bm = bmesh.new(); pts = [(0, 0)] + [(R * math.cos(a0 + (a1 - a0) * k / 40), R * math.sin(a0 + (a1 - a0) * k / 40)) for k in range(41)]
    vs = [bm.verts.new((x, y + 0.55, 0.0)) for x, y in pts]; f = bm.faces.new(vs); ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, 0.04))
    me = bpy.data.meshes.new("frame"); bm.to_mesh(me); bm.free(); fr = bpy.data.objects.new("frame", me); s.collection.objects.link(fr); fr.data.materials.append(I.silver(look, True))
    bv = fr.modifiers.new("b", "BEVEL"); bv.width = 0.01; bv.segments = 2; obs.append(fr)
    cuts = [C.cyl("hole%d" % k, r, 0.2, None, loc=(x, y + 0.55, 0.02), verts=64) for k, (x, y, r) in enumerate(((0.0, -0.45, 0.16), (-0.22, -0.72, 0.1), (0.22, -0.72, 0.1)))]
    I.cut(fr, cuts)
    # the arc: violet enamel between two silver edges, over the frame's sixty degrees only
    apts = [(lambda a: ((R - 0.03) * math.cos(a), 0.55 + (R - 0.03) * math.sin(a), 0.05))(a0 + (a1 - a0) * k / 60) for k in range(61)]
    obs.append(C.tube("arc", apts, 0.032, I.enamel(look), res=6))
    for nm, rr in (("arci", R - 0.075), ("arco", R + 0.012)):
        obs.append(C.tube(nm, [(rr * math.cos(a0 + (a1 - a0) * k / 60), 0.55 + rr * math.sin(a0 + (a1 - a0) * k / 60), 0.05) for k in range(61)], 0.011, I.silver(look, True), res=4))
    for k in range(61):
        a = a0 + (a1 - a0) * k / 60; L = 0.06 if k % 10 == 0 else 0.03
        obs.append(C.box("tk%d" % k, (0.004, L, 0.004), I.silver(look, True), loc=((R - 0.03) * math.cos(a), 0.55 + (R - 0.03) * math.sin(a), 0.062), rot=(0, 0, a - math.pi / 2)))
    # the index arm, its vernier, the mirrors and the telescope
    obs.append(C.box("arm", (0.06, 1.0, 0.03), I.silver(look), loc=(0.08 * 0, 0.55 - 0.5, 0.07), rot=(0, 0, math.radians(8)), bevel=0.01))
    obs.append(C.box("vern", (0.16, 0.05, 0.02), I.violet_metal(look), loc=(0.07, 0.55 - 0.98, 0.07), rot=(0, 0, math.radians(8)), bevel=0.006))
    obs.append(C.box("mir1", (0.14, 0.02, 0.2), glass(look), loc=(0.0, 0.62, 0.15)))
    obs.append(C.box("mir2", (0.12, 0.02, 0.16), glass(look), loc=(-0.28, 0.2, 0.14), rot=(0, 0, 0.3)))
    obs.append(C.cyl("scope", 0.045, 0.5, I.steel(look), loc=(0.1, 0.25, 0.16), rot=(math.radians(90), 0, math.radians(-12)), verts=32))
    obs.append(C.torus("scoper", 0.05, 0.012, I.enamel(look), loc=(0.1, 0.25, 0.16), rot=(math.radians(90), 0, math.radians(-12)), major=32, minor=8))
    obs += I.engraved_star("star", 0.11, look, loc=(0.0, 0.1, 0.04), plate_r=0.135, into=[fr])
    stand_up(obs + [o for o in s.objects if o.name.startswith(("hole", "star"))], (0, 0, 1.05))
    # the stand
    C.lathe("foot", [(0, 0), (0.55, 0), (0.58, 0.04), (0.53, 0.1), (0.14, 0.14), (0.08, 0.18), (0, 0.18)], 96, I.body(look)); I.rope("rope", 0.56, 0.032, I.silver(look, True), z=0.05)
    C.lathe("band", [(0.36, 0.11), (0.52, 0.095), (0.525, 0.11), (0.37, 0.13)], 96, I.enamel(look)); I.letters("word", "VOCATIO", 0.44, 0.128, 0.045, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.35)
    C.cyl("post", 0.04, 0.5, I.silver(look, True), loc=(0, 0, 0.42), verts=32)
def build_lighthouse(s, look):
    # the lantern: a base, a gallery with a rope rail, the lens of crystal rings round a lilac light, a domed cap with a vane
    C.lathe("base", [(0, 0), (0.62, 0), (0.66, 0.05), (0.6, 0.12), (0.46, 0.18), (0.42, 0.42), (0.5, 0.46), (0, 0.46)], 96, I.body(look))
    C.lathe("band", [(0.43, 0.24), (0.45, 0.24), (0.45, 0.34), (0.43, 0.34)], 96, I.enamel(look))
    I.letters("word", "VOCATIO", 0.452, 0.0, 0.05, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.2)
    for o in [ob for ob in s.objects if ob.name.startswith("word")]:
        p = o.location.copy(); a = math.atan2(p.y, p.x); o.location = (0.455 * math.cos(a), 0.455 * math.sin(a), 0.29); o.rotation_euler = (math.radians(90), 0, a + math.pi / 2)
    C.lathe("gallery", [(0, 0.46), (0.62, 0.46), (0.64, 0.49), (0, 0.49)], 96, I.silver(look, True)); I.rope("rail", 0.6, 0.026, I.silver(look, True), z=0.62)
    for k in range(12): a = k * math.pi / 6; C.cyl("bal%d" % k, 0.01, 0.13, I.silver(look, True), loc=(0.6 * math.cos(a), 0.6 * math.sin(a), 0.555), verts=12)
    for k in range(8):   # the lens: eight belts of faceted crystal, stepped as a Fresnel lens is
        z = 0.56 + k * 0.08; r = 0.34 + 0.06 * math.sin(math.pi * k / 7)
        lp = C.lathe("lens%d" % k, [(r - 0.04, z), (r + 0.02, z + 0.01), (r, z + 0.07), (r - 0.04, z + 0.08)], 24, I.crystal(look)); [setattr(p_, "use_smooth", False) for p_ in lp.data.polygons]
    C.sphere("light", 0.13, I.glow(look, 2.0 if look == "night" else 1.0), loc=(0, 0, 0.88), segs=32)
    for k in range(6): a = k * math.pi / 3; C.cyl("mul%d" % k, 0.012, 0.66, I.silver(look, True), loc=(0.42 * math.cos(a), 0.42 * math.sin(a), 0.87), verts=12)
    C.lathe("cap", [(0, 1.2), (0.48, 1.2), (0.5, 1.23), (0.36, 1.36), (0.16, 1.44), (0.08, 1.5), (0, 1.52)], 96, I.silver(look, True))
    C.torus("capb", 0.46, 0.02, I.enamel(look), loc=(0, 0, 1.24), major=96, minor=10)
    I.stone("vgem", 0.05, look, (0, 0, 1.58))
def build_telescope(s, look):
    # the tripod, the mount and the tube, banded in enamel, VOCATIO engraved on its band, a crystal at its eye
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.4; C.tube("leg%d" % k, [(0, 0, 0.9), (0.42 * math.cos(a), 0.42 * math.sin(a), 0.4), (0.72 * math.cos(a), 0.72 * math.sin(a), 0.0)], 0.026, I.silver(look))
        C.sphere("foot%d" % k, 0.04, I.steel(look), loc=(0.72 * math.cos(a), 0.72 * math.sin(a), 0.02), segs=16)
    C.lathe("head", [(0, 0.86), (0.12, 0.86), (0.14, 0.9), (0.1, 0.96), (0, 0.98)], 64, I.silver(look, True))
    C.torus("collar", 0.13, 0.014, I.enamel(look), loc=(0, 0, 0.9), major=64, minor=10)
    from mathutils import Matrix
    parts = []
    parts.append(C.lathe("tube", [(0, -0.7), (0.06, -0.7), (0.075, -0.66), (0.075, 0.1), (0.09, 0.14), (0.09, 0.5), (0.11, 0.56), (0.11, 0.78), (0.0, 0.78)], 96, I.silver(look, True)))
    parts.append(C.lathe("tband", [(0.0925, 0.2), (0.096, 0.2), (0.096, 0.42), (0.0925, 0.42)], 96, I.enamel(look)))
    parts.append(C.torus("ring1", 0.093, 0.012, I.silver(look, True), loc=(0, 0, 0.2), major=64, minor=8)); parts.append(C.torus("ring2", 0.093, 0.012, I.silver(look, True), loc=(0, 0, 0.42), major=64, minor=8))
    parts.append(C.lathe("hood", [(0.105, 0.78), (0.13, 0.78), (0.13, 0.9), (0.115, 0.9)], 96, I.steel(look)))
    parts.append(C.cyl("lensf", 0.105, 0.01, I.crystal(look, dark=True), loc=(0, 0, 0.785), verts=64))
    parts.append(C.cyl("eye", 0.035, 0.12, I.steel(look), loc=(0, 0, -0.76), verts=32))
    g = I.gem("egem", 0.04, I.crystal(look), loc=(0, 0, -0.84)); parts.append(g)
    ltr = I.letters("word", "VOCATIO", 0.098, 0.31, 0.045, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.0)
    for o in ltr:
        p = o.location.copy(); a = math.atan2(p.y, p.x); o.location = (0.099 * math.cos(a), 0.099 * math.sin(a), 0.31); o.rotation_euler = (math.radians(90), 0, a + math.pi / 2)
    parts += ltr
    bpy.context.view_layer.update(); M = Matrix.Translation((0, 0, 1.0)) @ Matrix.Rotation(math.radians(-62), 4, "Y") @ Matrix.Rotation(math.radians(-18), 4, "Z")
    for o in parts: o.matrix_world = M @ o.matrix_world
B = {"sextant": build_sextant, "lighthouse": build_lighthouse, "telescope": build_telescope}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "voc_" + name, dict(el=12.0, az=-16.0))
