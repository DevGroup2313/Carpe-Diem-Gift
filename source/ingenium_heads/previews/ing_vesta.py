"""ing_vesta.py NAME OUT [day|night|both] [SIZE] : three new options for Vesta's head (Focus; 27 December 2026), its pool of stepping stones
kept as a choice.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal).
Vesta keeps the hearth's flame; her page keeps the task in hand, step by step. So:
  flame      Vesta's flame: a silver oil lamp of the Roman kind on a turned stand, its flame lilac and steady, her star engraved on its lid
  abacus     an abacus of steps: a silver frame with five rods of violet beads, the steps done slid to the left, the step in hand lit
  hourglass  an hourglass in a silver frame of three turned pillars, its sand violet, its glass engraved with the steps"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
from ing_valves import stand_up
C = I.C
def glass(look):
    m = C.glass(rgb=(0.97, 0.96, 1.0) if look == "day" else (0.9, 0.88, 1.0), rough=0.012, ior=1.47); m.name = "hglass_" + look; return m
def sand(look):
    m, nt, b = C._bsdf("sand_" + look); C._set(b, "Base Color", ((0.42, 0.26, 0.9, 1) if look == "day" else (0.5, 0.34, 0.98, 1))); C._set(b, "Roughness", 0.8)
    if look == "night": C._set(b, "Emission Color", (0.5, 0.36, 1.0, 1)); C._set(b, "Emission Strength", 0.25)
    return m
def build_flame(s, look):
    C.lathe("foot", [(0, 0), (0.55, 0), (0.58, 0.04), (0.52, 0.1), (0.16, 0.16), (0.1, 0.22), (0, 0.22)], 96, I.body(look)); I.rope("rope", 0.56, 0.032, I.silver(look, True), z=0.05)
    C.lathe("band", [(0.36, 0.12), (0.51, 0.1), (0.515, 0.12), (0.37, 0.14)], 96, I.enamel(look)); I.letters("word", "VESTA", 0.44, 0.138, 0.05, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.4)
    C.lathe("stem", [(0, 0.22), (0.08, 0.22), (0.05, 0.5), (0.09, 0.56), (0.06, 0.6), (0, 0.6)], 64, I.silver(look, True))
    # the lamp: a round body with a long nozzle, its lid with her star, a ring handle; the flame at the nozzle
    body = C.lathe("lamp", [(0, 0.6), (0.3, 0.62), (0.4, 0.7), (0.38, 0.78), (0.26, 0.82), (0, 0.82)], 96, I.silver(look, True))
    C.torus("lampb", 0.39, 0.018, I.enamel(look), loc=(0, 0, 0.72), major=96, minor=10)
    I.engraved_star("lid", 0.17, look, loc=(0, 0, 0.82), plate_r=0.22, into=[body])
    C.tube("nozzle", [(0.3, 0, 0.72), (0.5, 0, 0.74), (0.66, 0, 0.78)], 0.06, I.silver(look, True), res=6)
    C.torus("handle", 0.1, 0.02, I.silver(look, True), loc=(-0.42, 0, 0.74), rot=(math.radians(90), 0, 0), major=48, minor=10)
    fl = C.lathe("flame", [(0, 0.8), (0.05, 0.84), (0.06, 0.9), (0.045, 0.98), (0.02, 1.06), (0, 1.12)], 48, I.glow(look, 2.6 if look == "night" else 1.6)); fl.location = (0.68, 0, 0)
    C.sphere("core", 0.03, I.glow(look, 4.0), loc=(0.68, 0, 0.87), segs=16)
def build_abacus(s, look):
    W, H = 1.9, 1.2
    for x in (-W / 2, W / 2): C.box("side%d" % (x > 0), (0.08, 0.12, H), I.silver(look, True), loc=(x, 0, H / 2 + 0.08), bevel=0.02)
    C.box("top", (W + 0.12, 0.14, 0.08), I.silver(look, True), loc=(0, 0, H + 0.12), bevel=0.02); C.box("bot", (W + 0.12, 0.14, 0.08), I.silver(look, True), loc=(0, 0, 0.08), bevel=0.02)
    C.box("plinth", (W + 0.4, 0.5, 0.06), I.body(look), loc=(0, 0, 0.0), bevel=0.02)
    C.box("bandf", (W - 0.1, 0.02, 0.06), I.enamel(look), loc=(0, -0.075, H + 0.12), bevel=0.008)
    w = I.text_flat("word", "VESTA", (0, 0, 0), 0.05, I.silver(look, True), "caps"); stand_up([w], (0, -0.088, H + 0.115))
    steps = [3, 5, 2, 6, 4]   # beads already slid to the left on each rod: the steps done
    for r in range(5):
        z = 0.32 + r * 0.2; C.cyl("rod%d" % r, 0.012, W, I.steel(look), loc=(0, 0, z), rot=(0, math.radians(90), 0), verts=16)
        for k in range(8):
            done = k < steps[r]; x = (-W / 2 + 0.12 + k * 0.1) if done else (W / 2 - 0.12 - (7 - k) * 0.1)
            m = I.violet_metal(look) if done else I.enamel(look)
            b = C.lathe("bead%d_%d" % (r, k), [(0.012, -0.04), (0.05, -0.03), (0.07, 0.0), (0.05, 0.03), (0.012, 0.04)], 48, m); b.location = (x, 0, z); b.rotation_euler = (0, math.radians(90), 0)
            if k == steps[r] and r == 2: I.stone("now", 0.03, look, (x, -0.075, z))
def build_hourglass(s, look):
    for zc, nm in ((0.0, "base"), (1.32, "cap")):
        C.lathe(nm, [(0, zc), (0.5, zc), (0.53, zc + 0.03), (0.5, zc + 0.08), (0, zc + 0.08)], 96, I.body(look) if nm == "base" else I.silver(look, True))
    I.rope("rope", 0.52, 0.03, I.silver(look, True), z=0.04); C.torus("capb", 0.5, 0.018, I.enamel(look), loc=(0, 0, 1.36), major=96, minor=10)
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.5; C.lathe("pil%d" % k, [(0, 0.08), (0.045, 0.08), (0.03, 0.3), (0.045, 0.7), (0.03, 1.1), (0.045, 1.32), (0, 1.32)], 32, I.silver(look, True)).location = (0.42 * math.cos(a), 0.42 * math.sin(a), 0)
    g = C.lathe("glass", [(0.06, 0.1), (0.3, 0.14), (0.33, 0.3), (0.24, 0.5), (0.05, 0.69), (0.035, 0.71), (0.05, 0.73), (0.24, 0.92), (0.33, 1.12), (0.3, 1.28), (0.06, 1.31)], 96, glass(look))
    so = g.modifiers.new("wall", "SOLIDIFY"); so.thickness = 0.008; so.offset = -1
    C.lathe("sandb", [(0, 0.11), (0.29, 0.15), (0.3, 0.22), (0.2, 0.34), (0, 0.4)], 64, sand(look))
    C.lathe("sandt", [(0, 0.9), (0.18, 0.86), (0.27, 0.98), (0.3, 1.06), (0, 1.06)], 64, sand(look))
    C.cyl("stream", 0.006, 0.32, sand(look), loc=(0, 0, 0.55), verts=12)
    I.engraved_star("star", 0.18, look, loc=(0, 0, 1.4), plate_r=0.22, into=[s.objects["cap"]])
    for k in range(5): C.torus("mark%d" % k, 0.3 - 0.03 * abs(k - 2), 0.004, I.faint(look), loc=(0, 0, 0.16 + k * 0.04), major=64, minor=6)
B = {"flame": build_flame, "abacus": build_abacus, "hourglass": build_hourglass}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "ves_" + name, dict(el=12.0, az=-14.0))
