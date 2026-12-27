"""ing_bookwheel.py : Mentes's bookwheel (a new option, 27 December 2026): a reading wheel in the manner of Ramelli's (1588), its five
lecterns each holding an open book, one for each model kept, hanging level from the rim as the wheel turns; a silver wheel with a
violet enamel rim and a cut stone at its hub, on a silver frame and a turned foot with a rope edge, MENTES engraved on its band.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
NUM = ["I", "II", "III", "IV", "V"]
def stand_up(obs, at):
    """parts built lying face up, stood up to face the eye at a place"""
    from mathutils import Matrix
    M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(90), 4, "X"); bpy.context.view_layer.update()
    for o in obs: o.matrix_world = M @ o.matrix_world
def book(name, look, x, z, y=-0.16):
    """an open book on its lectern, hanging level from a pin on the rim"""
    C.cyl(name + "pin", 0.026, 0.14, I.silver(look, True), loc=(x, y + 0.08, z), rot=(math.radians(90), 0, 0), verts=24)
    for sx in (-1, 1): C.tube(name + "h%d" % (sx > 0), [(x, y, z), (x + sx * 0.2, y, z - 0.2)], 0.009, I.silver(look, True))
    C.box(name + "shelf", (0.5, 0.15, 0.022), I.steel(look), loc=(x, y - 0.02, z - 0.215), bevel=0.007)
    C.box(name + "lip", (0.5, 0.02, 0.05), I.silver(look, True), loc=(x, y - 0.1, z - 0.2), bevel=0.006)
    for sx in (-1, 1):   # the two pages, tilted up from the spine, in their violet covers
        rot = (math.radians(-14), sx * math.radians(16), 0)
        C.box(name + "c%d" % (sx > 0), (0.23, 0.026, 0.3), I.enamel(look), loc=(x + sx * 0.115, y - 0.035, z - 0.06), rot=rot, bevel=0.008)
        C.box(name + "p%d" % (sx > 0), (0.21, 0.016, 0.275), I.face(look, turned=False), loc=(x + sx * 0.11, y - 0.055, z - 0.055), rot=rot, bevel=0.004)
        for k in range(6): C.box(name + "l%d%d" % (sx > 0, k), (0.14, 0.004, 0.0035), I.faint(look), loc=(x + sx * 0.11, y - 0.066 - k * 0.0012, z + 0.03 - k * 0.032), rot=rot)
    C.box(name + "rib", (0.012, 0.01, 0.2), I.violet_metal(look), loc=(x + 0.01, y - 0.07, z - 0.16))
    st = I.stud(name + "s", (0, 0, 0), 0.032, look, None); nm = I.text_flat(name + "n", NUM[int(name[-1])], (0, 0, 0.027), 0.026, I.ink(look), "caps")
    stand_up([st, nm], (x, y - 0.115, z - 0.2))
def build(s, look):
    Z = 1.42; R = 0.9
    # the foot: a turned base with a rope edge, its enamel band engraved MENTES, and the frame's two legs rising to the axle
    C.lathe("foot", [(0, 0), (0.72, 0), (0.76, 0.05), (0.7, 0.12), (0.2, 0.16), (0.12, 0.2), (0, 0.2)], 120, I.body(look)); I.rope("rope", 0.74, 0.035, I.silver(look, True), z=0.06)
    C.lathe("band", [(0.45, 0.13), (0.68, 0.11), (0.69, 0.13), (0.46, 0.155)], 120, I.enamel(look))
    I.letters("word", "MENTES", 0.57, 0.152, 0.055, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.4)
    for sx in (-1, 1):
        C.tube("leg%d" % (sx > 0), [(sx * 0.42, 0.22, 0.12), (sx * 0.28, 0.22, 0.75), (sx * 0.08, 0.22, Z)], 0.035, I.silver(look))
        C.cyl("brace%d" % (sx > 0), 0.02, 0.5, I.steel(look), loc=(sx * 0.3, 0.22, 0.6), rot=(0, math.radians(90), 0), verts=16)
    C.cyl("axle", 0.05, 0.5, I.steel(look), loc=(0, 0.05, Z), rot=(math.radians(90), 0, 0), verts=32)
    C.cyl("boss", 0.13, 0.08, I.silver(look, True), loc=(0, 0.2, Z), rot=(math.radians(90), 0, 0), verts=64)
    # the wheel: a violet enamel band engraved MENTES and YOUR MODELS between two silver ropes, five spokes to its hub, a stone at its heart
    parts = [C.lathe("band", [(R - 0.09, 0), (R + 0.05, 0), (R + 0.05, 0.035), (R - 0.09, 0.035)], 200, I.enamel(look)),
             C.lathe("bandb", [(R - 0.11, -0.03), (R + 0.07, -0.03), (R + 0.07, 0.0), (R - 0.11, 0.0)], 200, I.silver(look, True))]
    parts.append(I.rope("ropeo", R + 0.07, 0.04, I.silver(look, True), z=0.02)); parts.append(I.rope("ropei", R - 0.11, 0.035, I.silver(look, True), z=0.02))
    parts += I.letters("wtop", "MENTES", R - 0.02, 0.037, 0.07, I.silver(look, True), "caps", start=54.0, spacing=1.35)
    parts += I.letters("wbot", "YOUR MODELS", R - 0.02, 0.037, 0.05, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.1)
    for k in range(5):
        a = math.radians(90 + k * 72); parts.append(C.tube("spoke%d" % k, [(0.12 * math.cos(a), 0.12 * math.sin(a), 0.0), ((R - 0.1) * math.cos(a), (R - 0.1) * math.sin(a), 0.0)], 0.024, I.silver(look, True)))
        a2 = a + math.radians(36); parts.append(C.sphere("bead%d" % k, 0.026, I.violet_metal(look), loc=((R - 0.02) * math.cos(a2), (R - 0.02) * math.sin(a2), 0.045), segs=16))
    parts.append(C.cyl("hub", 0.15, 0.09, I.silver(look, True), verts=64)); parts.append(C.torus("hubr", 0.15, 0.014, I.silver(look, True), loc=(0, 0, 0.045), major=96, minor=8))
    parts += [o for o in I.heart("heart", 0.09, look, (0, 0, 0.05))]; parts += [o for o in s.objects if o.name.startswith("heart") and o not in parts]
    stand_up(parts, (0, -0.02, Z))
    # the five lecterns, each hanging level from its pin on the rim
    for k in range(5):
        a = math.radians(90 + k * 72); book("book%d" % k, look, R * math.cos(a), Z + R * math.sin(a))
if __name__ == "__main__":
    I.main(build, "bookwheel", dict(el=10.0, az=-16.0))
