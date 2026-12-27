"""ing_custodia.py NAME OUT [day|night|both] [SIZE] : three new options for Custodia's head (27 December 2026), its combination dial kept
as a choice.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal).
Custodia keeps your ways back in: your passwords, keys and backups, on this device. So:
  vault    a round vault door in silver, eight bolts round its rim, its wheel of spokes at the heart with her star, in a steel frame
  key      a great silver key, its bow cut with her star, bands of violet enamel on its shank, resting on a turned stand
  padlock  a padlock in silver, its body banded in violet enamel, her star over the keyhole, its shackle closed"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
from ing_valves import stand_up
C = I.C
def build_vault(s, look):
    obs = []; R = 1.0
    obs.append(C.lathe("frame", [(R + 0.02, 0), (R + 0.26, 0), (R + 0.28, 0.04), (R + 0.26, 0.12), (R + 0.02, 0.12)], 8, I.steel(look)))
    obs[-1].rotation_euler = (0, 0, math.pi / 8)
    door = C.lathe("door", [(0, 0), (R, 0), (R + 0.01, 0.06), (R - 0.04, 0.16), (R - 0.1, 0.18), (0, 0.18)], 160, I.silver(look)); obs.append(door)
    for k, r in enumerate((R - 0.18, R - 0.34, R - 0.5)): obs.append(C.torus("ring%d" % k, r, 0.012, I.silver(look, True), loc=(0, 0, 0.182), major=160, minor=8))
    obs.append(C.lathe("band", [(R - 0.3, 0.181), (R - 0.22, 0.181), (R - 0.22, 0.19), (R - 0.3, 0.19)], 160, I.enamel(look)))
    obs += I.letters("word", "CUSTODIA", R - 0.26, 0.19, 0.06, I.silver(look, True), "caps", start=90.0, spacing=1.3)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        obs.append(C.cyl("bolt%d" % k, 0.05, 0.22, I.steel(look), loc=((R + 0.04) * math.cos(a), (R + 0.04) * math.sin(a), 0.09), rot=(0, math.radians(90), a), verts=24))
        obs.append(C.sphere("rv%d" % k, 0.028, I.silver(look, True), loc=((R - 0.08) * math.cos(a), (R - 0.08) * math.sin(a), 0.17), segs=16))
    hub = C.cyl("hub", 0.16, 0.12, I.silver(look, True), loc=(0, 0, 0.24), verts=96); obs.append(hub)
    for k in range(5):
        a = math.radians(90 + k * 72); obs.append(C.tube("spoke%d" % k, [(0.15 * math.cos(a), 0.15 * math.sin(a), 0.26), (0.5 * math.cos(a), 0.5 * math.sin(a), 0.3)], 0.03, I.silver(look, True), res=6))
        obs.append(C.sphere("knob%d" % k, 0.05, I.violet_metal(look), loc=(0.52 * math.cos(a), 0.52 * math.sin(a), 0.3), segs=24))
    obs += I.engraved_star("star", 0.11, look, loc=(0, 0, 0.3), plate_r=0.135, into=[hub])
    stand_up(obs + [o for o in s.objects if o.name.startswith("star")], (0, 0.1, 1.34))
    C.box("plinth", (2.0, 0.8, 0.1), I.body(look), loc=(0, 0.1, 0.05), bevel=0.02)
    for x in (-0.9, 0.9): C.box("leg%d" % (x > 0), (0.14, 0.3, 0.28), I.steel(look), loc=(x, 0.1, 0.2), bevel=0.02)
def build_key(s, look):
    C.lathe("foot", [(0, 0), (0.62, 0), (0.66, 0.04), (0.6, 0.1), (0.2, 0.16), (0, 0.16)], 128, I.body(look)); I.rope("rope", 0.63, 0.032, I.silver(look, True), z=0.05)
    C.lathe("band", [(0.38, 0.12), (0.57, 0.1), (0.575, 0.12), (0.39, 0.145)], 128, I.enamel(look)); I.letters("word", "CUSTODIA", 0.48, 0.142, 0.045, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.35)
    for x in (-0.36, 0.36): C.lathe("cr%d" % (x > 0), [(0, 0.16), (0.06, 0.16), (0.04, 0.3), (0.06, 0.34), (0, 0.36)], 32, I.silver(look, True)).location = (x, 0, 0)
    obs = []
    bow = C.lathe("bow", [(0.2, -0.03), (0.34, -0.03), (0.36, 0.0), (0.34, 0.03), (0.2, 0.03), (0.18, 0.0)], 96, I.silver(look, True)); bow.location = (-0.62, 0, 0); obs.append(bow)
    obs.append(C.torus("bowb", 0.27, 0.014, I.enamel(look), loc=(-0.62, 0, 0.032), major=96, minor=8))
    st = I.engraved_star("star", 0.15, look, loc=(-0.62, 0, 0.0), plate_r=0.18); obs += st
    obs.append(C.cyl("shank", 0.045, 1.1, I.silver(look, True), loc=(0.1, 0, 0), rot=(0, math.radians(90), 0), verts=48))
    for k, x in enumerate((-0.2, 0.0, 0.2)): obs.append(C.cyl("sb%d" % k, 0.055, 0.04, I.enamel(look), loc=(x, 0, 0), rot=(0, math.radians(90), 0), verts=48))
    for k, (x, h) in enumerate(((0.5, 0.2), (0.56, 0.14), (0.62, 0.22), (0.68, 0.12))): obs.append(C.box("bit%d" % k, (0.05, 0.02, h), I.silver(look), loc=(x, 0, -h / 2), bevel=0.006))
    obs.append(C.sphere("tip", 0.05, I.silver(look, True), loc=(0.66, 0, 0), segs=24))
    from mathutils import Matrix
    bpy.context.view_layer.update(); M = Matrix.Translation((0.13, 0, 0.42)) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(-8), 4, "Y")   # (centred over its stand)
    seen = set()
    for o in obs:
        if o.name in seen: continue
        seen.add(o.name); o.matrix_world = M @ o.matrix_world
def build_padlock(s, look):
    C.box("plinth", (1.3, 0.8, 0.08), I.body(look), loc=(0, 0, 0.04), bevel=0.02)
    C.box("plb", (1.2, 0.012, 0.04), I.enamel(look), loc=(0, -0.401, 0.04), bevel=0.006)
    w = I.text_flat("word", "CUSTODIA", (0, 0, 0), 0.045, I.silver(look, True), "caps"); stand_up([w], (0, -0.41, 0.04))
    bm = bmesh.new(); pts = []
    for k in range(40):
        a = math.pi * k / 39; pts.append((0.5 * math.cos(a), 0, 0.46 + 0.0 * math.sin(a)))
    body = C.box("body", (1.0, 0.36, 0.8), I.silver(look), loc=(0, 0, 0.5), bevel=0.14)
    C.box("bodyb", (1.02, 0.37, 0.08), I.enamel(look), loc=(0, 0, 0.72), bevel=0.03)
    C.box("bodyb2", (1.02, 0.37, 0.05), I.enamel(look), loc=(0, 0, 0.24), bevel=0.02)
    shk = [(-0.32, 0, 0.88)] + [(0.32 * math.cos(math.pi - math.pi * k / 24), 0, 0.98 + 0.34 * math.sin(math.pi * k / 24)) for k in range(25)] + [(0.32, 0, 0.88)]
    C.tube("shackle", shk, 0.07, I.steel(look), res=8)
    plate = C.cyl("kplate", 0.17, 0.02, I.silver(look, True), loc=(0, -0.185, 0.48), rot=(math.radians(90), 0, 0), verts=64)
    C.box("hole", (0.05, 0.03, 0.12), I.enamel(look), loc=(0, -0.2, 0.44), bevel=0.02)
    st = I.engraved_star("star", 0.075, look, loc=(0, 0, 0), plate_r=0.09); stand_up(st, (0, -0.205, 0.57))
B = {"vault": build_vault, "key": build_key, "padlock": build_padlock}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "cus_" + name, dict(el=12.0, az=-14.0))
