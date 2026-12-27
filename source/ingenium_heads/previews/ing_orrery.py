"""ing_orrery.py : the Guide's orrery: a planet for each of the six rooms on engraved silver arms round Ingenium's star, a jewel at its
heart, on a silver drum with a rope edge and an enamel band naming the rooms."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
ROOMS = ["START HERE", "CHAT AND CODE", "MODELS", "MAKING", "AROUND THE APP", "MORE"]
def build(s, look):
    C.lathe("base", [(0, 0), (0.95, 0), (1.0, 0.04), (1.0, 0.16), (0.96, 0.2), (0.4, 0.24), (0.14, 0.3), (0, 0.3)], 160, I.body(look))
    I.rope("rope", 1.0, 0.045, I.silver(look, True), z=0.1)
    C.lathe("band", [(0.62, 0.21), (0.94, 0.17), (0.95, 0.19), (0.63, 0.235)], 160, I.enamel(look))
    for i, r in enumerate(ROOMS): I.letters("r%d" % i, r, 0.80, 0.215, 0.045, I.silver(look, True), "caps", start=90 - i * 60, inward=i in (2, 3, 4))
    C.cyl("post", 0.035, 1.0, I.silver(look, True), loc=(0, 0, 0.75), verts=32)
    C.sphere("sun", 0.17, I.jewel(look), loc=(0, 0, 1.3), segs=24); I.rose("rose", 0.26, look, z=1.3)
    for i in range(6):
        r = 0.38 + i * 0.15; a = i * 1.7; z = 1.3 - i * 0.02
        C.torus("orbit%d" % i, r, 0.004, I.silver(look), loc=(0, 0, z), major=200, minor=6)
        C.tube("arm%d" % i, [(0, 0, z), (r * math.cos(a), r * math.sin(a), z)], 0.007, I.silver(look, True))
        mat = [I.enamel(look), I.silver(look, True), I.violet_metal(look), I.jewel(look), I.face(look), I.violet_metal(look)][i]
        C.sphere("pl%d" % i, 0.05 + (i % 3) * 0.018, mat, loc=(r * math.cos(a), r * math.sin(a), z), segs=24)
        if i == 2: C.torus("ringp", 0.11, 0.008, I.silver(look, True), loc=(r * math.cos(a), r * math.sin(a), z), rot=(1.1, 0, 0))
if __name__ == "__main__":
    I.main(build, "orrery", dict(el=24.0, az=-16.0))
