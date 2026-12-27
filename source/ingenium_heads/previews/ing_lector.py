"""ing_lector.py NAME OUT [day|night|both] [SIZE] : three new options for Lector's head (27 December 2026), its fan of papers with the seal
kept as a choice.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal).
Lector reads your papers and your apps. So:
  lectern    a silver lectern on a turned column, a great book open on its desk with a violet ribbon, her star engraved on its front
  magnifier  a reading glass of crystal in a silver rim on a small arm, over a page written in violet ink
  scroll     a scroll open between two silver rollers with finials, on a turned stand, sealed with a violet ribbon and her star"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
from ing_valves import stand_up
C = I.C
def lines(name, x0, x1, y0, n, dy, z, look, rot=None, at=None):
    obs = []
    for k in range(n):
        L = (x1 - x0) * (0.6 + 0.4 * ((k * 37) % 10) / 10); obs.append(C.box("%s%d" % (name, k), (L, 0.006, 0.0025), I.ink(look), loc=(x0 + L / 2, y0 - k * dy, z)))
    return obs
def page(name, W, H, look, bend=0.05, side=1):
    bm = bmesh.new(); nx = 16; vs = []
    for i in range(nx + 1):
        u = i / nx; x = side * u * W; z = bend * math.sin(math.pi * u * 0.9)
        vs.append((bm.verts.new((x, -H / 2, z)), bm.verts.new((x, H / 2, z))))
    for i in range(nx): bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]) if side > 0 else (vs[i][1], vs[i + 1][1], vs[i + 1][0], vs[i][0]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(I.face(look, turned=False))
    so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.03; return o
def build_lectern(s, look):
    C.lathe("foot", [(0, 0), (0.55, 0), (0.58, 0.04), (0.52, 0.1), (0.16, 0.14), (0.1, 0.2), (0, 0.2)], 128, I.body(look)); I.rope("rope", 0.56, 0.032, I.silver(look, True), z=0.05)
    C.lathe("band", [(0.34, 0.11), (0.5, 0.095), (0.505, 0.11), (0.35, 0.13)], 128, I.enamel(look)); I.letters("word", "LECTOR", 0.42, 0.128, 0.045, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.4)
    C.lathe("col", [(0, 0.2), (0.08, 0.2), (0.05, 0.3), (0.045, 0.9), (0.08, 0.94), (0.06, 1.0), (0, 1.0)], 64, I.silver(look, True)); C.torus("knop", 0.06, 0.02, I.enamel(look), loc=(0, 0, 0.6), major=64, minor=12)
    from mathutils import Matrix
    desk = [C.box("desk", (1.2, 0.8, 0.06), I.silver(look), loc=(0, 0, 0), bevel=0.02), C.box("lip", (1.2, 0.05, 0.08), I.silver(look, True), loc=(0, -0.41, 0.04), bevel=0.012)]
    desk += [page("pgl", 0.54, 0.72, look, 0.06, -1), page("pgr", 0.54, 0.72, look, 0.06, 1)]
    for o in desk[2:]: o.location = (0, 0, 0.06)
    desk += lines("ll", -0.48, -0.08, 0.26, 10, 0.05, 0.11, look) + lines("lr", 0.08, 0.48, 0.26, 10, 0.05, 0.11, look)
    desk.append(C.box("ribbon", (0.03, 0.5, 0.004), I.violet_metal(look), loc=(0.02, -0.38, 0.1)))
    desk += I.engraved_star("star", 0.1, look, loc=(0, 0, 0), plate_r=0.12)
    bpy.context.view_layer.update()
    M = Matrix.Translation((0, 0, 1.12)) @ Matrix.Rotation(math.radians(28), 4, "X")
    for o in desk:
        if o.name.startswith("star"): continue
        o.matrix_world = M @ o.matrix_world
    stand_up([o for o in s.objects if o.name.startswith("star")], (0, -0.43, 1.0))
def build_magnifier(s, look):
    C.box("plinth", (1.6, 1.0, 0.08), I.body(look), loc=(0, 0, 0.04), bevel=0.02)
    C.box("plb", (1.5, 0.012, 0.04), I.enamel(look), loc=(0, -0.501, 0.04), bevel=0.006)
    w = I.text_flat("word", "LECTOR", (0, 0, 0), 0.05, I.silver(look, True), "caps"); stand_up([w], (0, -0.51, 0.04))
    pg = C.box("sheet", (1.2, 0.8, 0.01), I.face(look, turned=False), loc=(-0.05, 0.02, 0.085), rot=(0, 0, math.radians(-6)), bevel=0.003)
    for k in range(13):
        L = 0.95 * (0.6 + 0.4 * ((k * 37) % 10) / 10); a = math.radians(-6)
        x0, y0 = -0.55, 0.3 - k * 0.05; cx, cy = x0 + L / 2, y0
        C.box("ln%d" % k, (L, 0.008, 0.003), I.ink(look), loc=(-0.05 + cx * math.cos(a) - cy * math.sin(a), 0.02 + cx * math.sin(a) + cy * math.cos(a), 0.092), rot=(0, 0, a))
    C.lathe("post", [(0, 0.08), (0.09, 0.08), (0.06, 0.14), (0.035, 0.6), (0.05, 0.64), (0, 0.66)], 48, I.silver(look, True)).location = (0.62, 0.3, 0)
    C.tube("arm", [(0.62, 0.3, 0.64), (0.5, 0.15, 0.72), (0.3, 0.02, 0.72)], 0.02, I.silver(look, True), res=6)
    lens = C.cyl("lens", 0.3, 0.03, I.crystal(look), loc=(0.05, -0.05, 0.62), verts=96); lens.rotation_euler = (math.radians(12), 0, 0)
    rim = C.torus("rim", 0.3, 0.025, I.silver(look, True), loc=(0.05, -0.05, 0.62), major=128, minor=12); rim.rotation_euler = (math.radians(12), 0, 0)
    C.torus("rimb", 0.3, 0.012, I.enamel(look), loc=(0.05, -0.05, 0.645), major=128, minor=8).rotation_euler = (math.radians(12), 0, 0)
    I.engraved_star("star", 0.07, look, loc=(0.62, 0.3, 0.66), plate_r=0.085)
def build_scroll(s, look):
    C.box("plinth", (1.7, 0.7, 0.08), I.body(look), loc=(0, 0, 0.04), bevel=0.02)
    for x in (-0.72, 0.72):
        C.lathe("st%d" % (x > 0), [(0, 0.08), (0.08, 0.08), (0.05, 0.14), (0.03, 0.5), (0.05, 0.54), (0, 0.56)], 48, I.silver(look, True)).location = (x, 0.1, 0)
    W = 1.24; Hh = 0.62
    from mathutils import Matrix
    parts = []
    for x in (-W / 2, W / 2):
        parts.append(C.cyl("roll%d" % (x > 0), 0.06, Hh + 0.04, I.face(look, turned=False), loc=(x, 0, 0), verts=48))
        for e in (-1, 1):
            f = C.lathe("fin%d%d" % (x > 0, e > 0), [(0, 0), (0.035, 0), (0.05, 0.03), (0.03, 0.07), (0.04, 0.1), (0, 0.12)], 32, I.silver(look, True)); f.location = (x, 0, e * (Hh / 2 + 0.02)); f.rotation_euler = (0 if e > 0 else math.pi, 0, 0); parts.append(f)
    parts.append(C.box("sheet", (W, 0.008, Hh), I.face(look, turned=False), loc=(0, -0.04, 0), bevel=0.002))
    for k in range(9):
        L = (W - 0.3) * (0.6 + 0.4 * ((k * 37) % 10) / 10); parts.append(C.box("ln%d" % k, (L, 0.004, 0.008), I.ink(look), loc=(-W / 2 + 0.15 + L / 2, -0.046, Hh / 2 - 0.1 - k * 0.055)))
    parts.append(C.box("rib", (0.06, 0.006, Hh * 0.5), I.violet_metal(look), loc=(0.42, -0.05, -0.1)))
    seal = C.cyl("seal", 0.07, 0.02, I.enamel(look), loc=(0.42, -0.055, -0.2), rot=(math.radians(90), 0, 0), verts=48); parts.append(seal)
    bpy.context.view_layer.update(); M = Matrix.Translation((0, 0.1, 0.62)) @ Matrix.Rotation(math.radians(0), 4, "X")
    for o in parts: o.matrix_world = M @ o.matrix_world
    st = I.engraved_star("star", 0.05, look, loc=(0, 0, 0), plate_r=0.06); stand_up(st, (0.42, -0.067, 0.42))
B = {"lectern": build_lectern, "magnifier": build_magnifier, "scroll": build_scroll}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "lec_" + name, dict(el=14.0, az=-14.0))
