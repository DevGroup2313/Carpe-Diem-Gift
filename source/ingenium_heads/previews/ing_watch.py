"""ing_watch.py : Settings's watch movement, seen through its crystal back: a satin plate turned with fine stripes, shaped bridges held by
violet screws, a spoked wheel train, cut stones in silver settings, a balance with its timing screws and hairspring, and Settings's
eight rooms engraved round the rim."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
from ing_movement import gear
C = I.C
ROOMS = ["EVERYDAY", "CALM AND FOCUS", "MODELS AND AI", "YOUR DATA", "SECURITY", "OWNERSHIP", "AUTHOR STUDIO", "MORE"]
def bridge(name, pts, w, look, z):
    """a bridge: a thick plate along a curved path, rounded at its ends, its edges bevelled and polished"""
    left, right = [], []
    for k, (x, y) in enumerate(pts):
        x2, y2 = pts[min(k + 1, len(pts) - 1)]; x1, y1 = pts[max(k - 1, 0)]; dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        left.append((x + nx * w, y + ny * w)); right.append((x - nx * w, y - ny * w))
    bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, y in left + right[::-1]]; f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, 0.05))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(I.silver(look, True))
    bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.012; bv.segments = 3; return o
def screw(name, x, y, z, look):
    C.cyl(name, 0.032, 0.02, I.violet_metal(look), loc=(x, y, z), verts=32); C.box(name + "s", (0.05, 0.008, 0.01), I.silver(look) if look == "night" else I.ink(look), loc=(x, y, z + 0.012), rot=(0, 0, 0.6))
def build(s, look):
    R0 = 1.3
    C.lathe("case", [(0, -0.16), (R0 - 0.05, -0.16), (R0, -0.1), (R0 + 0.02, 0.0), (R0, 0.07), (R0 - 0.06, 0.1), (0, 0.1)], 180, I.body(look))
    I.rope("rope", R0 + 0.035, 0.05, I.silver(look, True))
    C.lathe("band", [(1.02, 0.10), (1.22, 0.10), (1.24, 0.12), (1.22, 0.14), (1.02, 0.14), (1.0, 0.12)], 180, I.band_mat(look))
    for i, r in enumerate(ROOMS): I.letters("r%d" % i, r, 1.12, 0.143, 0.042, I.silver(look, True), "caps", start=90 - i * 45, inward=i in (3, 4, 5))
    C.lathe("plate", [(0, 0.1), (0.99, 0.1), (1.0, 0.115), (0.99, 0.13), (0, 0.13)], 160, I.striped(look))
    g1 = gear("g1", 0.42, 30, 0.035, I.silver(look, True), (-0.3, 0.3, 0.155)); I.cut(g1, [C.cyl("h%d" % k, 0.09, 0.2, None, loc=(-0.3 + 0.22 * math.cos(k * 1.2566), 0.3 + 0.22 * math.sin(k * 1.2566), 0.155), verts=32) for k in range(5)])
    gear("g2", 0.25, 20, 0.035, I.violet_metal(look), (0.33, 0.38, 0.16), rot=0.1); gear("g3", 0.19, 16, 0.035, I.silver(look, True), (0.22, -0.08, 0.16), rot=0.2)
    bridge("br1", [(-0.75, -0.2), (-0.35, 0.05), (0.15, 0.25), (0.6, 0.62)], 0.085, look, 0.19)
    bridge("br2", [(0.75, -0.55), (0.45, -0.25), (0.05, -0.05)], 0.075, look, 0.19)
    for k, (x, y) in enumerate(((-0.7, -0.18), (0.56, 0.58), (0.72, -0.52), (0.08, -0.06))): screw("sc%d" % k, x, y, 0.255, look)
    bx, by = -0.15, -0.55
    C.torus("bal", 0.3, 0.025, I.silver(look, True), loc=(bx, by, 0.24), major=120, minor=12)
    for k in range(3): a = k * 2 * math.pi / 3 + 0.3; C.box("arm%d" % k, (0.3, 0.022, 0.014), I.silver(look, True), loc=(bx + 0.15 * math.cos(a), by + 0.15 * math.sin(a), 0.24), rot=(0, 0, a))
    for k in range(12): a = k * 2 * math.pi / 12; C.sphere("ts%d" % k, 0.016, I.violet_metal(look), loc=(bx + 0.325 * math.cos(a), by + 0.325 * math.sin(a), 0.24), segs=12)
    C.tube("hair", [(bx + (0.03 + 0.011 * tt) * math.cos(tt), by + (0.03 + 0.011 * tt) * math.sin(tt), 0.255) for tt in [k * 0.22 for k in range(80)]], 0.0028, I.silver(look, True))
    for k, (x, y) in enumerate(((-0.3, 0.3), (0.33, 0.38), (0.22, -0.08), (bx, by), (0.62, -0.25), (-0.62, -0.05), (0.0, 0.72))):
        C.lathe("cht%d" % k, [(0, 0), (0.05, 0), (0.055, 0.02), (0.045, 0.04), (0.03, 0.04)], 32, I.silver(look, True)).location = (x, y, 0.21); I.stone("j%d" % k, 0.028, look, (x, y, 0.255))
    I.text_flat("mk", "INGENIUM", (0.3, 0.06, 0.244), 0.055, I.ink(look), "caps", rot=0.42)
    I.text_flat("mk2", "SETTINGS", (0.42, -0.4, 0.244), 0.045, I.ink(look), "caps", rot=0.73)
if __name__ == "__main__":
    I.main(build, "watch", dict(el=14.0, az=-14.0), face=True)
