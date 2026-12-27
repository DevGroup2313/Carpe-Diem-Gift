"""ing_movement.py : Concordia's movement, in the compass's family: three gears turning together in a round silver case with a twisted
rope edge, on a turned pearl floor (deep violet with stars by Night), the great gear's heart Ingenium's star, a jewel at every hub."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
C = I.C
def gear(name, R, teeth, depth, mat, loc, hub=0.1, spokes=0, rot=0.0):
    bm = bmesh.new(); Rr = R - min(0.075, R * 0.16); pts = []
    for i in range(teeth):
        a = i * 2 * math.pi / teeth; w = 2 * math.pi / teeth
        for rr, da in ((Rr, 0.0), (R, 0.18), (R, 0.48), (Rr, 0.66)): pts.append((rr * math.cos(a + w * da), rr * math.sin(a + w * da)))
    top = [bm.verts.new((x, y, depth / 2)) for x, y in pts]; bot = [bm.verts.new((x, y, -depth / 2)) for x, y in pts]
    c0 = bm.verts.new((0, 0, depth / 2)); c1 = bm.verts.new((0, 0, -depth / 2)); n = len(pts)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((top[i], top[j], c0)); bm.faces.new((bot[j], bot[i], c1)); bm.faces.new((top[i], bot[i], bot[j], top[j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat)
    o.location = loc; o.rotation_euler = (0, 0, rot)
    b = o.modifiers.new("bevel", "BEVEL"); b.width = 0.008; b.segments = 2; b.limit_method = "ANGLE"
    return o
def build(s, look):
    R0 = 1.3
    C.lathe("case", [(0, -0.18), (R0 - 0.05, -0.18), (R0, -0.12), (R0 + 0.02, 0.0), (R0, 0.08), (R0 - 0.08, 0.11), (R0 - 0.1, 0.06), (0, 0.06)], 180, I.body(look))
    I.rope("rope", R0 + 0.035, 0.05, I.silver(look, True))
    C.lathe("band", [(1.0, 0.06), (1.2, 0.06), (1.22, 0.08), (1.2, 0.10), (1.0, 0.10), (0.98, 0.08)], 180, I.band_mat(look))
    I.letters("word", "CONCORDIA", 1.1, 0.102, 0.075, I.silver(look, True), "caps", start=90.0, spacing=1.25)
    I.letters("word2", "THE MOVEMENT OF YOUR MODELS", 1.1, 0.102, 0.05, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.05)
    C.lathe("floor", [(0, 0.06), (0.97, 0.06), (0.98, 0.07), (0, 0.07)], 160, I.face_mat(look))
    I.engine_rings("eng", 0.2, 0.92, 12, 0.072, look, skip=[(0.82, 0.34)])
    if look == "night":
        import random; rnd = random.Random(7)
        for k in range(46):
            a = rnd.random() * 6.283; r = 0.15 + rnd.random() * 0.8; C.sphere("star%d" % k, 0.006 + rnd.random() * 0.007, I.glow(look, 0.8), loc=(r * math.cos(a), r * math.sin(a), 0.072), segs=6)
    big = gear("big", 0.58, 30, 0.07, I.silver(look, True), (0, 0, 0.12), spokes=6)
    C.lathe("ring", [(0.22, 0.155), (0.38, 0.155), (0.39, 0.17), (0.38, 0.185), (0.22, 0.185), (0.21, 0.17)], 120, I.enamel(look))
    I.engraved_star("heart", 0.15, look, loc=(0, 0, 0.155), plate_r=0.205, into=[big])   # her star engraved flush at the heart (27 December 2026)
    off = 0.58 + 0.31 - 0.055
    for k, x in enumerate((-off, off)):
        gear("side%d" % k, 0.31, 16, 0.06, I.violet_metal(look), (x, 0, 0.11), rot=math.pi / 16)
        C.cyl("boss%d" % k, 0.085, 0.04, I.silver(look, True), loc=(x, 0, 0.16), verts=48)
        C.box("ph%d" % k, (0.1, 0.018, 0.012), I.ink(look), loc=(x, 0, 0.185)); C.box("pv%d" % k, (0.018, 0.1, 0.012), I.ink(look), loc=(x, 0, 0.185))
    pass   # (the stone that stood on the heart gives way to the engraved star's own point of light)
    for k, (x, y) in enumerate(((-0.55, 0.62), (0.55, 0.62), (-0.55, -0.62), (0.55, -0.62))):
        C.cyl("chaton%d" % k, 0.05, 0.03, I.silver(look, True), loc=(x, y, 0.085), verts=32); I.stone("cj%d" % k, 0.04, look, (x, y, 0.11))
if __name__ == "__main__":
    I.main(build, "movement", dict(el=14.0, az=-14.0), face=True)
