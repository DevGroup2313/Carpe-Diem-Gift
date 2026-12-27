"""ing_fabrica.py NAME OUT [day|night|both] [SIZE] : three new options for Fabrica's head (27 December 2026), its tree of your versions
kept as a choice.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal).
Fabrica is the workshop where your apps are made, version after version. So:
  loom   a loom in silver: its warp in violet, a band woven row after row (a version a row), the shuttle at its edge, her star on its
         breast beam
  press  a hand press in silver and steel: its great screw and bar, the platen over a sheet printed with her star
  tower  a tower of floors, one for each version, banded in violet, with a crane at its top lowering the newest floor"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
from ing_valves import stand_up
C = I.C
def build_loom(s, look):
    W, H = 1.7, 1.5
    C.box("plinth", (W + 0.4, 0.6, 0.08), I.body(look), loc=(0, 0, 0.04), bevel=0.02)
    for x in (-W / 2, W / 2):
        C.box("up%d" % (x > 0), (0.09, 0.12, H), I.silver(look, True), loc=(x, 0, 0.08 + H / 2), bevel=0.02)
        C.sphere("fin%d" % (x > 0), 0.06, I.silver(look, True), loc=(x, 0, 0.08 + H + 0.05), segs=24)
    top = C.cyl("beamt", 0.05, W, I.silver(look, True), loc=(0, 0, 0.08 + H - 0.08), rot=(0, math.radians(90), 0), verts=32)
    C.cyl("beamb", 0.07, W, I.steel(look), loc=(0, 0, 0.3), rot=(0, math.radians(90), 0), verts=32)
    br = C.box("breast", (W - 0.06, 0.1, 0.12), I.silver(look), loc=(0, -0.02, 0.5), bevel=0.02)
    C.box("brb", (W - 0.3, 0.012, 0.05), I.enamel(look), loc=(0, -0.075, 0.5), bevel=0.006)
    st = I.engraved_star("star", 0.07, look, loc=(0, 0, 0), plate_r=0.085); stand_up(st, (0, -0.082, 0.5))
    n = 34
    for k in range(n):
        x = -W / 2 + 0.14 + k * (W - 0.28) / (n - 1); C.tube("warp%d" % k, [(x, 0.0, 0.5), (x, 0.0, 0.08 + H - 0.08)], 0.005, I.violet_metal(look), res=4)
    for r in range(9):   # the band woven, a version a row: violet and silver by turns
        z = 0.58 + r * 0.045; C.box("row%d" % r, (W - 0.24, 0.02, 0.036), I.enamel(look) if r % 2 else I.silver(look, True), loc=(0, 0.0, z), bevel=0.006)
    C.box("reed", (W - 0.12, 0.05, 0.05), I.steel(look), loc=(0, -0.02, 1.05), bevel=0.012)
    sh = C.lathe("shuttle", [(0, -0.22), (0.03, -0.18), (0.05, -0.06), (0.05, 0.06), (0.03, 0.18), (0, 0.22)], 32, I.silver(look, True)); sh.rotation_euler = (0, math.radians(90), 0); sh.location = (W / 2 - 0.25, -0.12, 0.98)
    C.tube("thread", [(W / 2 - 0.47, -0.12, 0.98), (W / 2 - 0.6, -0.04, 0.96), (W / 2 - 0.75, 0.0, 0.95)], 0.006, I.glow(look, 1.2), res=4)
def build_press(s, look):
    C.box("bed", (1.4, 0.8, 0.14), I.body(look), loc=(0, 0, 0.07), bevel=0.03)
    C.box("bedb", (1.3, 0.012, 0.06), I.enamel(look), loc=(0, -0.401, 0.08), bevel=0.006)
    w = I.text_flat("word", "FABRICA", (0, 0, 0), 0.05, I.silver(look, True), "caps"); w.rotation_euler = (math.radians(90), 0, 0); w.location = (0, -0.41, 0.08)
    for x in (-0.55, 0.55): C.box("cheek%d" % (x > 0), (0.12, 0.2, 1.3), I.silver(look, True), loc=(x, 0.1, 0.14 + 0.65), bevel=0.025)
    C.box("head", (1.34, 0.26, 0.2), I.silver(look, True), loc=(0, 0.1, 1.34), bevel=0.03)
    C.box("headb", (1.1, 0.012, 0.06), I.enamel(look), loc=(0, -0.031, 1.34), bevel=0.006)
    C.cyl("screw", 0.08, 0.6, I.steel(look), loc=(0, 0.1, 1.0), verts=48)
    hel = [(0.085 * math.cos(t), 0.1 + 0.085 * math.sin(t), 0.72 + 0.56 * t / (12 * math.pi)) for t in [12 * math.pi * k / 240 for k in range(241)]]
    C.tube("thread", hel, 0.012, I.silver(look, True), res=4)
    C.cyl("hub", 0.11, 0.12, I.silver(look, True), loc=(0, 0.1, 0.84), verts=48)
    C.cyl("bar", 0.025, 1.3, I.silver(look, True), loc=(0, 0.1, 0.84), rot=(0, math.radians(90), math.radians(-28)), verts=24)
    for e in (-1, 1): C.sphere("ball%d" % (e > 0), 0.06, I.violet_metal(look), loc=(e * 0.65 * math.cos(math.radians(-28)), 0.1 + e * 0.65 * math.sin(math.radians(-28)), 0.84), segs=24)
    C.box("platen", (0.8, 0.5, 0.08), I.silver(look), loc=(0, 0.1, 0.62), bevel=0.02)
    sheet = C.box("sheet", (0.66, 0.46, 0.008), I.face(look, turned=False), loc=(0, 0.05, 0.148), bevel=0.002)
    I.engraved_star("star", 0.14, look, loc=(0, 0.05, 0.153), plate_r=0.17, rings=True)
def build_tower(s, look):
    ft = C.lathe("foot", [(0, 0), (0.7, 0), (0.74, 0.04), (0.68, 0.1), (0, 0.1)], 8, I.body(look)); ft.rotation_euler = (0, 0, math.pi / 8)
    C.lathe("footb", [(0.6, 0.06), (0.69, 0.06), (0.69, 0.09), (0.6, 0.09)], 8, I.enamel(look)).rotation_euler = (0, 0, math.pi / 8)
    z = 0.1; r = 0.5
    for k in range(6):
        f = C.lathe("floor%d" % k, [(0, z), (r, z), (r + 0.02, z + 0.03), (r, z + 0.06), (0, z + 0.06)], 8, I.silver(look, True)); f.rotation_euler = (0, 0, math.pi / 8)
        C.lathe("fb%d" % k, [(r - 0.005, z + 0.015), (r + 0.012, z + 0.015), (r + 0.012, z + 0.045), (r - 0.005, z + 0.045)], 8, I.enamel(look)).rotation_euler = (0, 0, math.pi / 8)
        for j in range(8):
            a = j * math.pi / 4 + math.pi / 8; C.cyl("c%d_%d" % (k, j), 0.016, 0.16, I.silver(look), loc=((r - 0.06) * math.cos(a), (r - 0.06) * math.sin(a), z + 0.14), verts=12)
        I.stone("lt%d" % k, 0.026, look, (0, -(r + 0.02), z + 0.03))
        z += 0.22; r *= 0.9
    top = C.lathe("roof", [(0, z), (r + 0.02, z), (r, z + 0.04), (0, z + 0.04)], 8, I.silver(look, True)); top.rotation_euler = (0, 0, math.pi / 8)
    C.cyl("mast", 0.025, 0.5, I.steel(look), loc=(0, 0, z + 0.29), verts=16)
    C.box("jib", (0.9, 0.04, 0.04), I.silver(look, True), loc=(0.3, 0, z + 0.52), bevel=0.008)
    C.tube("stay", [(0, 0, z + 0.62), (0.72, 0, z + 0.54)], 0.006, I.silver(look, True), res=4)
    C.tube("cable", [(0.66, 0, z + 0.5), (0.66, 0, z + 0.2)], 0.004, I.silver(look, True), res=4)
    nf = C.lathe("newfloor", [(0, 0), (0.2, 0), (0.21, 0.02), (0.2, 0.04), (0, 0.04)], 8, I.violet_metal(look)); nf.location = (0.66, 0, z + 0.14); nf.rotation_euler = (0, 0, math.pi / 8)
    I.engraved_star("star", 0.07, look, loc=(0, -0.6, 0.1), plate_r=0.085, into=[ft])   # (on the foot, before the first floor)
B = {"loom": build_loom, "press": build_press, "tower": build_tower}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "fab_" + name, dict(el=12.0, az=-16.0))
