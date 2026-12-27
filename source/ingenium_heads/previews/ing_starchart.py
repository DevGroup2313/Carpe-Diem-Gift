"""ing_starchart.py : the Guide's star chart, a planisphere: an engraved star wheel turning inside a silver ring with a rope edge, a
window of the sky above a pearl horizon plate, and the Guide's six rooms named round the rim in an enamel band."""
import math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
C = I.C
ROOMS = ["START HERE", "CHAT AND CODE", "MODELS AND DEVICES", "MAKING AND STUDY", "AROUND THE APP", "MORE"]
def build(s, look):
    R0 = 1.3
    C.lathe("case", [(0, -0.14), (R0 - 0.05, -0.14), (R0, -0.09), (R0 + 0.02, 0.0), (R0, 0.07), (R0 - 0.07, 0.10), (0, 0.10)], 180, I.body(look))
    I.rope("rope", R0 + 0.035, 0.05, I.silver(look, True))
    C.lathe("band", [(1.0, 0.10), (1.22, 0.10), (1.24, 0.12), (1.22, 0.14), (1.0, 0.14), (0.98, 0.12)], 180, I.enamel(look))
    for i, r in enumerate(ROOMS):   # the six rooms round the rim, each with a silver star between
        a = 90 - i * 60
        I.letters("room%d" % i, r, 1.11, 0.143, 0.05, I.silver(look, True), "caps", start=a, inward=(i in (2, 3, 4)), spacing=1.0)
        aa = math.radians(a - 30); C.sphere("sep%d" % i, 0.022, I.silver(look, True), loc=(1.11 * math.cos(aa), 1.11 * math.sin(aa), 0.145), segs=12)
    # the star wheel: deep enamel by Night, pearl by Day, its constellations engraved, Ingenium's star at the pole
    wheel = C.lathe("wheel", [(0, 0.10), (0.96, 0.10), (0.97, 0.12), (0.96, 0.14), (0, 0.14)], 160, I.face(look) if look == "day" else I.enamel(look))
    rnd = random.Random(11)
    for k in range(140):
        a = rnd.random() * 6.283; r = 0.08 + math.sqrt(rnd.random()) * 0.85; sz = 0.004 + rnd.random() ** 3 * 0.016
        C.sphere("st%d" % k, sz, I.glow(look, 0.9) if look == "night" else I.violet_metal(look), loc=(r * math.cos(a), r * math.sin(a), 0.145), segs=6)
    for c in range(9):   # constellation lines, engraved
        a0 = rnd.random() * 6.283; r0 = 0.25 + rnd.random() * 0.6; pts = []
        for j in range(4): pts.append(((r0 + rnd.uniform(-0.12, 0.12)) * math.cos(a0 + j * 0.16), (r0 + rnd.uniform(-0.12, 0.12)) * math.sin(a0 + j * 0.16), 0.146))
        C.tube("con%d" % c, pts, 0.0035, I.silver(look, True))
    I.engine_rings("eng", 0.3, 0.9, 4, 0.142, look, width=0.002)
    # the horizon plate: pearl silver over the lower part, its window open to the sky
    bm = bmesh.new()
    outer = [(0.96 * math.cos(math.radians(a)), 0.96 * math.sin(math.radians(a))) for a in [200 + 140 * k / 48 for k in range(49)]]
    inner = [(x, -0.33 - 0.07 * (1 - (x / 0.902) ** 2)) for x in [0.902 - 1.804 * k / 36 for k in range(1, 36)]]
    vs = [bm.verts.new((x, y, 0.16)) for x, y in outer + inner]; bm.faces.new(vs)
    me = bpy.data.meshes.new("plate"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("plate", me); s.collection.objects.link(o); o.data.materials.append(I.silver(look))
    so = o.modifiers.new("solid", "SOLIDIFY"); so.thickness = 0.02
    C.tube("horizon", [(x, -0.33 - 0.07 * (1 - (x / 0.902) ** 2) + 0.004, 0.172) for x in [0.902 - 1.804 * k / 40 for k in range(41)]], 0.008, I.silver(look, True))
    I.text_flat("hz", "THE GUIDE", (0, -0.62, 0.182), 0.085, I.ink(look), "caps")
    I.engraved_star("rose", 0.1, look, loc=(0, 0, 0.142), plate_r=0.13, into=[wheel])   # her star engraved flush at the pole (27 December 2026)
if __name__ == "__main__":
    I.main(build, "starchart", dict(el=14.0, az=-14.0), face=True)
