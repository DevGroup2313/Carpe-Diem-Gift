"""ing_book.py : the Guide's book, open on a silver lectern: bound in violet enamel with silver corners and a cut stone in its clasp, its
pages curving from the spine with silver edges, the title engraved in Cinzel, a violet ribbon between the leaves."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
C = I.C
def pages(name, side, W, H, look, lift=0.11):
    """one side's block of pages: its top curving up from the spine and down to the fore edge"""
    bm = bmesh.new(); nx, ny = 28, 2; top, bot = [], []
    for i in range(nx + 1):
        u = i / nx; x = side * (0.02 + u * W); z = 0.03 + lift * math.sin(math.pi * min(1, u * 1.15)) ** 0.6 * (1 - 0.25 * u)
        top.append([bm.verts.new((x, y, z)) for y in (-H / 2, H / 2)]); bot.append([bm.verts.new((x, y, 0.0)) for y in (-H / 2, H / 2)])
    for i in range(nx):
        a, b = top[i], top[i + 1]; f = (a[0], b[0], b[1], a[1]) if side > 0 else (a[0], a[1], b[1], b[0]); bm.faces.new(f)
        c, d = bot[i], bot[i + 1]; bm.faces.new((c[1], d[1], d[0], c[0]) if side > 0 else (c[1], c[0], d[0], d[1]))
        for j in (0, 1): bm.faces.new((top[i][j], bot[i][j], bot[i + 1][j], top[i + 1][j]) if (side > 0) == (j == 0) else (top[i][j], top[i + 1][j], bot[i + 1][j], bot[i][j]))
    e = top[-1] + bot[-1][::-1]; bm.faces.new(e if side > 0 else e[::-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(I.face(look, turned=False)); return o
def build(s, look):
    W, H = 0.95, 1.3
    for sx in (-1, 1):
        C.box("cover%d" % sx, (W + 0.08, H + 0.1, 0.045), I.enamel(look), loc=(sx * (W / 2 + 0.04), 0, -0.025), bevel=0.014)
        pages("pg%d" % sx, sx, W, H, look)
        C.box("edge%d" % sx, (0.014, H, 0.05), I.silver(look, True), loc=(sx * (W + 0.03), 0, 0.012))
        for cy in (-1, 1):
            for L in ((0.2, 0.05), (0.05, 0.2)):
                C.box("cn%d%d%g" % (sx, cy, L[0]), (L[0], L[1], 0.055), I.silver(look, True), loc=(sx * (W + 0.07 - L[0] / 2), cy * (H / 2 + 0.05 - L[1] / 2), -0.02), bevel=0.01)
    C.cyl("spine", 0.05, H + 0.1, I.enamel(look), loc=(0, 0, -0.02), rot=(math.radians(90), 0, 0), verts=32)
    for k in range(4): C.torus("sb%d" % k, 0.052, 0.008, I.silver(look, True), loc=(0, -H / 2 + 0.2 + k * 0.3, -0.02), rot=(math.radians(90), 0, 0), major=32, minor=6)
    I.text_flat("t1", "THE GUIDE", (W * 0.52, 0.42, 0.135), 0.085, I.ink(look), "caps"); I.text_flat("t2", "Start here", (W * 0.52, 0.28, 0.13), 0.075, I.ink(look), "italic")
    for k in range(7): C.box("ln%d" % k, (0.52, 0.006, 0.004), I.faint(look), loc=(W * 0.52, 0.12 - k * 0.09, 0.122 - 0.004 * k))
    for k in range(9): C.box("ll%d" % k, (0.56, 0.006, 0.004), I.faint(look), loc=(-W * 0.52, 0.42 - k * 0.09, 0.128 - 0.003 * k))
    hr = I.heart("hr", 0.07, look, (W * 0.52, -0.38, 0.1))
    C.box("clasp", (0.07, 0.24, 0.05), I.silver(look, True), loc=(W + 0.1, 0, -0.01), bevel=0.012); I.stone("cj", 0.05, look, (W + 0.12, 0, 0.02))
    C.tube("ribbon", [(0.02, H / 2 - 0.15, 0.06), (0.05, H / 2 + 0.08, 0.0), (0.03, H / 2 + 0.35, -0.12), (0.06, H / 2 + 0.5, -0.2)], 0.012, I.violet_metal(look))
    # the lectern: a slanted silver board on a stem with a rope collar, its foot turned
    lt = I.silver(look); C.box("board", (2 * W + 0.3, H + 0.2, 0.04), lt, loc=(0, 0, -0.075), bevel=0.012)
    C.box("lip", (2 * W + 0.3, 0.05, 0.08), lt, loc=(0, -H / 2 - 0.12, -0.04), bevel=0.01)
    for o in list(s.objects):
        if o.parent is None: o.rotation_euler.rotate_axis("X", math.radians(58)); o.location = (o.location.x, o.location.y * math.cos(math.radians(58)) - o.location.z * math.sin(math.radians(58)), o.location.y * math.sin(math.radians(58)) + o.location.z * math.cos(math.radians(58)) + 1.35)
    C.cyl("stem", 0.05, 1.2, lt, loc=(0, 0.05, 0.62), verts=32); I.rope("rope", 0.07, 0.03, I.silver(look, True), z=1.18)
    C.lathe("foot", [(0, 0), (0.5, 0), (0.53, 0.04), (0.47, 0.09), (0.12, 0.13), (0, 0.13)], 96, I.body(look))
if __name__ == "__main__":
    I.main(build, "book", dict(el=16.0, az=-12.0))
