"""ing_opes.py NAME OUT [day|night|both] [SIZE] : three new options for Opes's head (your tools; 27 December 2026), its astrolabe kept as a
choice.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme. Opes's own theme is its astrolabe's: turned
gold with violet enamel, under its night sky. Opes holds the riches you work with, your tools. So:
  coffer   a coffer in gold and violet enamel on four ball feet, its lid raised on the light within, her star engraved on the lid
  balance  a goldsmith's balance: a turned gold column, a beam with two pans on fine chains, gold pieces in one and a violet stone in the
           other, its pointer over a small engraved arc
  orb      an orb of state in gold: a violet enamel band round it and another over it, set with stones, her star at its top, on a turned
           stand"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
def gold(look, polish=False):
    """satin gold turned with fine lines, Opes's astrolabe's: warm by Day, deep and lit by Night"""
    if look == "day": rgb = (0.98, 0.76, 0.40) if polish else (0.90, 0.68, 0.34)
    else: rgb = (0.70, 0.50, 0.24) if polish else (0.56, 0.39, 0.18)
    m, nt, b = C._bsdf("gold%s_%s" % ("p" if polish else "", look)); C._set(b, "Base Color", (*rgb, 1)); C._set(b, "Metallic", 1.0); C._set(b, "Roughness", 0.26 if polish else 0.36)
    C._set(b, "Anisotropic", 0.45 if polish else 0.55); I._grain(nt, b, 0.011 if polish else 0.014, 0.07 if polish else 0.12, 1.2); return m
def foot(look, word, R=0.62, z0=0.0):
    C.lathe("foot", [(0, z0), (R, z0), (R + 0.04, z0 + 0.04), (R - 0.05, z0 + 0.1), (0.16, z0 + 0.15), (0.1, z0 + 0.2), (0, z0 + 0.2)], 128, gold(look))
    I.rope("rope", R + 0.01, 0.032, gold(look, True), z=z0 + 0.05)
    C.lathe("band", [(R * 0.62, z0 + 0.12), (R * 0.93, z0 + 0.1), (R * 0.94, z0 + 0.12), (R * 0.63, z0 + 0.145)], 128, I.enamel(look))
    I.letters("word", word, R * 0.78, z0 + 0.142, 0.05, gold(look, True), "caps", start=270.0, inward=True, spacing=1.35)
def build_coffer(s, look):
    W, D, H = 1.7, 1.0, 0.62; z0 = 0.12
    for k, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): C.sphere("ft%d" % k, 0.09, gold(look, True), loc=(x * (W / 2 - 0.1), y * (D / 2 - 0.1), 0.09), segs=24)
    C.box("body", (W - 0.06, D - 0.06, H), I.enamel(look), loc=(0, 0, z0 + H / 2), bevel=0.02)
    for x in (-W / 2 + 0.03, W / 2 - 0.03):
        for y in (-D / 2 + 0.03, D / 2 - 0.03): C.box("post%d%d" % (x > 0, y > 0), (0.07, 0.07, H + 0.02), gold(look, True), loc=(x, y, z0 + H / 2), bevel=0.012)
    for zz in (z0 + 0.03, z0 + H - 0.03):
        C.box("bf%d" % (zz > 0.5), (W, 0.06, 0.06), gold(look, True), loc=(0, -D / 2 + 0.02, zz), bevel=0.01); C.box("bb%d" % (zz > 0.5), (W, 0.06, 0.06), gold(look, True), loc=(0, D / 2 - 0.02, zz), bevel=0.01)
    for k in (-1, 1): C.box("mid%d" % k, (0.05, 0.03, H - 0.06), gold(look), loc=(k * W / 6, -D / 2 + 0.015, z0 + H / 2), bevel=0.008)
    w = I.text_flat("word", "OPES", (0, 0, 0), 0.11, gold(look, True), "caps"); w.rotation_euler = (math.radians(90), 0, 0); w.location = (0, -D / 2 + 0.005, z0 + H * 0.42)
    C.box("hasp", (0.12, 0.03, 0.16), gold(look, True), loc=(0, -D / 2 - 0.005, z0 + H - 0.1), bevel=0.01); I.gem("hgem", 0.035, I.crystal(look), loc=(0, -D / 2 - 0.03, z0 + H - 0.12))
    I.gem("glowin", 0.3, I.glow(look, 2.2), loc=(0, 0.05, z0 + H - 0.1))
    from mathutils import Matrix
    lid = [C.box("lid", (W, D, 0.08), gold(look), loc=(0, 0, 0.04), bevel=0.02), C.box("lidp", (W - 0.24, D - 0.24, 0.02), I.enamel(look), loc=(0, 0, 0.085), bevel=0.01)]
    lid += I.engraved_star("star", 0.2, look, loc=(0, 0, 0.095), plate_r=0.25, into=[lid[1]])
    lid.append(C.lathe("lidk", [(0, 0.09), (0.06, 0.09), (0.04, 0.13), (0.05, 0.16), (0, 0.17)], 32, gold(look, True))); lid[-1].location = (0, -D / 2 + 0.14, 0)
    bpy.context.view_layer.update(); M = Matrix.Translation((0, D / 2, z0 + H)) @ Matrix.Rotation(math.radians(-24), 4, "X") @ Matrix.Translation((0, -D / 2, 0))
    moved = {o.name: o for o in lid}; moved.update({ob.name: ob for ob in s.objects if ob.name.startswith("star")})   # (each once)
    for o in moved.values(): o.matrix_world = M @ o.matrix_world
def build_balance(s, look):
    foot(look, "OPES")
    C.lathe("col", [(0, 0.2), (0.07, 0.2), (0.05, 0.3), (0.045, 1.2), (0.07, 1.24), (0.05, 1.3), (0, 1.3)], 64, gold(look, True))
    C.torus("knop", 0.06, 0.02, I.enamel(look), loc=(0, 0, 0.7), major=64, minor=12)
    C.box("beam", (1.5, 0.05, 0.045), gold(look, True), loc=(0, 0, 1.34), bevel=0.012)
    I.gem("fulc", 0.05, I.crystal(look), loc=(0, -0.04, 1.34))
    C.box("needle", (0.018, 0.012, 0.34), I.violet_metal(look), loc=(0, -0.04, 1.52), bevel=0.004)
    arc = [(0.22 * math.cos(math.radians(a)), -0.05, 1.42 + 0.22 * math.sin(math.radians(a))) for a in range(60, 121, 5)]
    C.tube("arc", arc, 0.008, gold(look, True), res=4)
    for k, x in enumerate((-0.72, 0.72)):
        C.sphere("end%d" % k, 0.035, gold(look, True), loc=(x, 0, 1.34), segs=16)
        pan = C.lathe("pan%d" % k, [(0, 0.62), (0.26, 0.64), (0.3, 0.7), (0.28, 0.71), (0.24, 0.66), (0, 0.65)], 96, gold(look)); pan.location = (x, 0, 0)
        C.torus("panb%d" % k, 0.29, 0.012, I.enamel(look), loc=(x, 0, 0.7), major=96, minor=8)
        for j in range(3):
            a = j * 2 * math.pi / 3 + math.pi / 6; C.tube("ch%d%d" % (k, j), [(x, 0, 1.31), (x + 0.27 * math.cos(a), 0.27 * math.sin(a), 0.71)], 0.006, gold(look, True), res=4)
    for j, (dx, dy, dz) in enumerate(((-0.06, -0.04, 0.0), (0.07, 0.02, 0.0), (0.0, 0.06, 0.0), (0.01, -0.01, 0.03))):
        c = C.cyl("coin%d" % j, 0.09, 0.025, gold(look, True), loc=(-0.72 + dx, dy, 0.675 + dz + 0.012), verts=48); c.rotation_euler = (0.08 * j, 0.1, 0)
    I.gem("weight", 0.11, I.crystal(look, dark=True), loc=(0.72, 0, 0.75))
def build_orb(s, look):
    C.lathe("stand", [(0, 0), (0.52, 0), (0.56, 0.04), (0.5, 0.1), (0.24, 0.16), (0.2, 0.3), (0.3, 0.36), (0.32, 0.4), (0, 0.4)], 128, gold(look))
    I.rope("rope", 0.53, 0.03, gold(look, True), z=0.05); C.torus("standb", 0.3, 0.016, I.enamel(look), loc=(0, 0, 0.38), major=96, minor=10)
    R = 0.62; zc = 0.4 + R
    C.sphere("orb", R, gold(look, True), loc=(0, 0, zc), segs=96)
    C.torus("eq", R * 1.005, 0.06, I.enamel(look), loc=(0, 0, zc), major=160, minor=16)
    for k in range(12):
        a = k * math.pi / 6; I.stone("es%d" % k, 0.035, look, (R * 1.06 * math.cos(a), R * 1.06 * math.sin(a), zc))
    pts = [(0.0, R * 1.005 * math.sin(t), zc + R * 1.005 * math.cos(t)) for t in [math.radians(-90 + 180 * j / 48) for j in range(49)]]
    C.tube("mer", pts, 0.05, I.enamel(look), res=8)
    for t in (-60, -30, 30, 60): I.stone("ms%d" % (t + 90), 0.03, look, (0.0, R * 1.06 * math.sin(math.radians(t)), zc + R * 1.06 * math.cos(math.radians(t))))
    for e in (-1, 1): C.torus("eqe%d" % (e > 0), R * 1.0, 0.014, gold(look, True), loc=(0, 0, zc + e * 0.058), major=160, minor=8)
    top = C.lathe("top", [(0, zc + R - 0.02), (0.12, zc + R - 0.02), (0.1, zc + R + 0.06), (0.14, zc + R + 0.1), (0, zc + R + 0.11)], 64, gold(look, True))
    I.engraved_star("star", 0.11, look, loc=(0, 0, zc + R + 0.11), plate_r=0.135, into=[top])
B = {"coffer": build_coffer, "balance": build_balance, "orb": build_orb}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "opes_" + name, dict(el=12.0, az=-16.0))
