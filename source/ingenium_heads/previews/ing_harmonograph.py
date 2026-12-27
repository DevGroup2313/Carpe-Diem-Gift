"""ing_harmonograph.py : Concordia's harmonograph (a new option, 27 December 2026): two pendulums, one for each model joined, swinging
beneath a silver table, and between them on the table a pearl card on its turntable where a pen on a silver arm draws the one figure their
two motions make together, in violet ink; violet enamel bobs with cut stones at their hearts; CONCORDIA on a violet enamel band along the
table's edge, a rope above it.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
from ing_valves import rope_line, stand_up
C = I.C
def build(s, look):
    TZ, TW, TD = 1.02, 1.7, 1.0
    C.box("table", (TW, TD, 0.05), I.body(look), loc=(0, 0, TZ), bevel=0.012)
    C.box("band", (TW - 0.06, 0.02, 0.1), I.enamel(look), loc=(0, -TD / 2 - 0.006, TZ - 0.055), bevel=0.008)
    rope_line("rope", (-TW / 2, -TD / 2 - 0.012, TZ + 0.022), (TW / 2, -TD / 2 - 0.012, TZ + 0.022), 0.028, I.silver(look, True))
    w = I.text_flat("word", "CONCORDIA", (0, 0, 0), 0.066, I.silver(look, True), "caps"); stand_up([w], (0, -TD / 2 - 0.02, TZ - 0.058))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (TW / 2 - 0.08), sy * (TD / 2 - 0.08)
            C.tube("leg%d%d" % (sx > 0, sy > 0), [(x, y, TZ - 0.02), (x * 1.05, y * 1.05, 0.04)], 0.028, I.silver(look))
            C.lathe("foot%d%d" % (sx > 0, sy > 0), [(0, 0), (0.06, 0), (0.065, 0.02), (0.04, 0.05), (0, 0.05)], 32, I.steel(look)).location = (x * 1.05, y * 1.05, 0)
    for sy in (-1, 1): C.tube("bar%d" % (sy > 0), [(-(TW / 2 - 0.05), sy * (TD / 2 - 0.05), 0.18), ((TW / 2 - 0.05), sy * (TD / 2 - 0.05), 0.18)], 0.016, I.steel(look))
    # the card on its turntable, and the figure the two motions make on it
    C.lathe("turn", [(0, TZ + 0.025), (0.4, TZ + 0.025), (0.41, TZ + 0.04), (0.39, TZ + 0.055), (0, TZ + 0.055)], 128, I.silver(look, True))
    C.cyl("card", 0.37, 0.008, I.face(look), loc=(0, 0, TZ + 0.06), verts=128)
    pts = []
    for k in range(0, 1201):
        t = k * 0.05; e = math.exp(-0.035 * t); pts.append((0.31 * e * math.sin(2 * t + 0.35), 0.31 * e * math.sin(3 * t), TZ + 0.066))
    C.tube("figure", pts, 0.0028, I.ink(look) if look == "day" else I.glow(look, 0.7), res=2)
    # the pen on its arm, from a post at the back
    C.cyl("post", 0.03, 0.34, I.silver(look, True), loc=(-0.62, 0.36, TZ + 0.2), verts=24); C.sphere("postk", 0.045, I.silver(look, True), loc=(-0.62, 0.36, TZ + 0.38), segs=24)
    end = pts[-1]
    C.tube("arm", [(-0.62, 0.36, TZ + 0.36), (-0.3, 0.2, TZ + 0.3), (end[0], end[1], TZ + 0.16)], 0.012, I.silver(look, True))
    C.cyl("pen", 0.012, 0.1, I.steel(look), loc=(end[0], end[1], TZ + 0.115), verts=16); I.stone("tip", 0.022, look, (end[0], end[1], TZ + 0.075))
    # the two pendulums beneath the table, their bobs facing the eye
    for k, x in enumerate((-0.42, 0.42)):
        C.cyl("piv%d" % k, 0.04, 0.12, I.steel(look), loc=(x, 0, TZ - 0.06), rot=(math.radians(90), 0, 0), verts=24)
        C.tube("rod%d" % k, [(x, -0.02, TZ - 0.08), (x, -0.02, 0.36)], 0.014, I.silver(look, True))
        bob = C.cyl("bob%d" % k, 0.15, 0.06, I.enamel(look), verts=96); rim = C.torus("bobr%d" % k, 0.15, 0.018, I.silver(look, True), major=96, minor=12)
        star = I.engraved_star("bh%d" % k, 0.1, look, loc=(0, 0, 0.03), plate_r=0.125, into=[bob])   # her star engraved flush on each bob
        stand_up([bob, rim] + star, (x, -0.04, 0.28))
if __name__ == "__main__":
    I.main(build, "harmonograph", dict(el=18.0, az=-16.0))
