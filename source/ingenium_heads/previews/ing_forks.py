"""ing_forks.py : Concordia's tuning forks (a new option, 27 December 2026): two silver tuning forks, one for each model joined, standing on a
sounding box in satin silver, one a fifth above the other, so that struck together they sound as one; the box's face in violet enamel with
two round sound holes ringed in steel, CONCORDIA engraved between them, a rope along its top; a cut stone at each fork's foot and a mallet
with a violet enamel head resting in its cradle before them.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
from ing_valves import rope_line, stand_up
C = I.C
def fork(name, look, x, y, z, L, w=0.1, t=0.052):
    """a tuning fork: a stem in a collar, a rounded crown, two long tines"""
    C.lathe(name + "col", [(0, z), (0.07, z), (0.075, z + 0.02), (0.05, z + 0.06), (0.03, z + 0.08), (0, z + 0.08)], 48, I.silver(look, True)).location = (x, y, 0)
    C.cyl(name + "stem", 0.03, 0.3, I.steel(look), loc=(x, y, z + 0.2), verts=24)
    pts = [(x + w * math.cos(a), y, z + 0.38 + w + w * math.sin(a)) for a in [math.pi + k * math.pi / 16 for k in range(17)]]
    C.tube(name + "crown", pts, t * 0.6, I.silver(look, True), res=6)
    for sx in (-1, 1): C.box(name + "t%d" % (sx > 0), (t, t * 0.9, L), I.silver(look, True), loc=(x + sx * w, y, z + 0.38 + w + L / 2), bevel=t * 0.3)
    I.stone(name + "gem", 0.03, look, (0, 0, 0)); stand_up([bpy.context.scene.objects[name + "gem"]], (x, y - 0.075, z + 0.045))
def build(s, look):
    W, D, H = 1.6, 0.66, 0.4
    C.box("box", (W, D, H), I.body(look), loc=(0, 0, H / 2), bevel=0.03)
    C.box("face", (W - 0.14, 0.02, H - 0.12), I.enamel(look), loc=(0, -D / 2 - 0.005, H / 2), bevel=0.012)
    rope_line("rope", (-W / 2 + 0.02, -D / 2 - 0.006, H - 0.004), (W / 2 - 0.02, -D / 2 - 0.006, H - 0.004), 0.03, I.silver(look, True))
    for k, x in enumerate((-0.5, 0.5)):
        C.cyl("hole%d" % k, 0.1, 0.03, I.steel(look) if look == "day" else I.steel(look), loc=(x, -D / 2 - 0.01, H / 2), rot=(math.radians(90), 0, 0), verts=64)
        C.cyl("dark%d" % k, 0.075, 0.032, I.ink(look) if look == "day" else I.enamel(look), loc=(x, -D / 2 - 0.012, H / 2), rot=(math.radians(90), 0, 0), verts=64)
        C.torus("holer%d" % k, 0.1, 0.012, I.silver(look, True), loc=(x, -D / 2 - 0.027, H / 2), rot=(math.radians(90), 0, 0), major=64, minor=8)
    w = I.text_flat("word", "CONCORDIA", (0, 0, 0), 0.075, I.silver(look, True), "caps"); stand_up([w], (0, -D / 2 - 0.02, H / 2 - 0.01))
    fork("fa", look, -0.36, 0.05, H, 0.95)
    fork("fb", look, 0.36, 0.05, H, 0.74)
    # the mallet in its cradle, before the forks
    for sx in (-1, 1): C.box("cr%d" % (sx > 0), (0.03, 0.1, 0.08), I.steel(look), loc=(sx * 0.2, -0.18, H + 0.04), bevel=0.008)
    C.cyl("handle", 0.016, 0.52, I.silver(look, True), loc=(0.0, -0.18, H + 0.09), rot=(0, math.radians(90), 0), verts=24)
    C.cyl("head", 0.055, 0.12, I.enamel(look), loc=(0.3, -0.18, H + 0.09), rot=(0, math.radians(90), 0), verts=48, bevel=0.01)
    C.sphere("hend", 0.024, I.silver(look, True), loc=(-0.26, -0.18, H + 0.09), segs=16)
if __name__ == "__main__":
    I.main(build, "forks", dict(el=12.0, az=-14.0))
