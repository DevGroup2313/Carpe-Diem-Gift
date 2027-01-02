"""garden_card.py -- OUT.npy SAMPLES day|lamps : for the Settings card, a marble exedra after the Canopus of Hadrian's Villa (columns on a
half circle, arches and lintels by turns, statues between), on the round lawn of a photographed garden (Symmetrical Garden 02, Poly Haven,
CC0) in its own light, a fountain's basin before it. In spirit only; the sizes are approximate. Linear light."""
import numpy as np, sys
ARGS = sys.argv[sys.argv.index("--") + 1:]; OUTN, SPP_, WHICH = ARGS[0], int(ARGS[1]), ARGS[2]; S_ = "/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/"
sys.argv = ["x", "--", "/tmp/none.png", "100", "100", "8", "night" if WHICH == "lamps" else "day"]
import bpy, bmesh, math, os, random, sys, time
from mathutils import Vector, Matrix

FORUM = "/home/user/tools/forum"
os.environ.setdefault("DOORGLOW", "0.5")
_src = open(os.path.join(FORUM, "forum2.py"), encoding="utf-8").read()
_kit = _src[:_src.index("# ------------------------------------------------------------------ the scene")]
_kit = _kit.replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = %r" % FORUM)
exec(compile(_kit, os.path.join(FORUM, "forum2.py"), "exec"))
_rest = open(os.path.join(FORUM, "forum2_rest.py"), encoding="utf-8").read()
exec(compile(_rest[_rest.index("def card(bm, uvl, shl"):_rest.index("OLIVE = coll_of(")], os.path.join(FORUM, "forum2_rest.py"), "exec"))

exec(open(S_ + "vreal/card_tail.py").read())
R = random.Random(33); LIGHTS = []; tick("kit")
stone("marble_w", "marble_01", 1.5, (0.985, 0.94, 0.865), rough=0.56, nor=0.6, sat=0.5, val=0.80, course=None, foot=None, bevel=0.010, grime=0.95)
stone("marble_c", "marble_01", 1.3, (0.985, 0.935, 0.85), rough=0.55, nor=0.6, sat=0.5, val=0.78, course=None, foot=None, bevel=0.010, grime=0.95)
stone("rim", "white_sandstone_blocks_02", 1.8, (0.95, 0.87, 0.74), rough=0.8, nor=0.9, sat=0.6, val=0.70, course=None, foot=None, bevel=0.02, grime=0.95)
M["flame_"] = L.mat_flat("flame_", (0, 0, 0), emit=((1.0, 0.46, 0.13), 24.0))
def lintel(ax, ay, bx, by, z):
    """an entablature between two column tops: architrave in two bands, frieze, a small cornice"""
    L_ = math.hypot(bx - ax, by - ay); rot = math.atan2(by - ay, bx - ax); F = ((ax + bx) / 2, (ay + by) / 2, z, rot); h = L_ / 2 + 0.32
    w = 0.30
    box("marble_c", -h, h, -w, w, 0.0, 0.20, F); box("marble_c", -h, h, -w - 0.03, w + 0.03, 0.20, 0.42, F)
    box("marble_w", -h, h, -w, w, 0.42, 0.74, F)
    for k, (o, u0, u1) in enumerate(((0.05, 0.74, 0.79), (0.10, 0.79, 0.84), (0.22, 0.84, 0.93), (0.27, 0.93, 0.98))):
        box("marble_c", -h - o * 0.6, h + o * 0.6, -w - o, w + o, u0, u1, F)
def arch(ax, ay, bx, by, z):
    """an arch springing from two column tops on short blocks: a moulded archivolt, its crown above the lintels beside it"""
    L_ = math.hypot(bx - ax, by - ay); rot = math.atan2(by - ay, bx - ax); F = ((ax + bx) / 2, (ay + by) / 2, z, rot); w = 0.30
    for sx in (-1, 1):
        box("marble_c", sx * L_ / 2 - 0.34, sx * L_ / 2 + 0.34, -w - 0.02, w + 0.02, 0.0, 0.34, F)
    ri = L_ / 2 - 0.30; ro = L_ / 2 + 0.12; z0 = 0.34; bm = bm_of("marble_c"); n = 36
    prof = [(ri, -w), (ri, w), (ri + 0.08, w + 0.02), (ri + 0.08, w + 0.05), (ro - 0.08, w + 0.05), (ro - 0.05, w + 0.10), (ro, w + 0.10), (ro, -w - 0.10), (ro - 0.05, -w - 0.10),
            (ro - 0.08, -w - 0.05), (ri + 0.08, -w - 0.05), (ri + 0.08, -w - 0.02)]
    rows = []
    for k in range(n + 1):
        a = math.pi * k / n; c, s_ = math.cos(a), math.sin(a); rows.append([bm.verts.new(xf((r * c, t, z0 + r * s_), F)) for r, t in prof])
    for p, q in zip(rows[:-1], rows[1:]):
        for i in range(len(prof)):
            j = (i + 1) % len(prof); quad(bm, p[i], q[i], q[j], p[j], True)

D0, EYE = 30.5, 1.6; ANCHOR = (float(os.environ.get("TXC", "-0.147")) * D0, D0); ZB = EYE - float(os.environ.get("DROP", "0.0555")) * (D0 - 3.4)
RC, CH, CD, NC = 3.55, 2.72, 0.33, 9; ct = column_tpl(CD, CH, "cor", "marble_c")
for k, (r0, z0, z1) in enumerate(((RC + 0.95, -0.6, 0.10), (RC + 0.62, 0.10, 0.22))):       # two steps, a half round and its front
    bm = bm_of("rim"); pts = [(r0 * math.cos(a), r0 * math.sin(a)) for a in [math.pi * i / 48 for i in range(49)]]; pts += [(-r0, -0.75 + 0.25 * k), (r0, -0.75 + 0.25 * k)]; lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; bm.faces.new(hi)
    for i in range(len(pts)): j = (i + 1) % len(pts); quad(bm, lo[i], lo[j], hi[j], hi[i])
spots = [(RC * math.cos(math.pi - math.pi * k / (NC - 1)), RC * math.sin(math.pi * k / (NC - 1))) for k in range(NC)]
SCL = 0.60                                                          # the Canopus's own mouldings, at this garden's size
def small(fn, xa, ya, xb, yb, z):
    global BMS
    keep = BMS; BMS = {}; fn(xa / SCL, ya / SCL, xb / SCL, yb / SCL, 0.0); new = BMS; BMS = keep
    for m_, bm_ in new.items():
        bm_.transform(Matrix.Translation((0, 0, z)) @ Matrix.Scale(SCL, 4)); me = bpy.data.meshes.new("t"); bm_.to_mesh(me); bm_.free(); bm_of(m_).from_mesh(me); bpy.data.meshes.remove(me)
for x, y in spots: place(ct, x, y, 0.22, 0.0)
for k, ((xa, ya), (xb, yb)) in enumerate(zip(spots[:-1], spots[1:])): small(arch if k % 2 == 1 else lintel, xa, ya, xb, yb, 0.22 + CH)
for k, ((xa, ya), (xb, yb)) in enumerate(zip(spots[:-1], spots[1:])):
    if k % 2 == 1: xm, ym = (xa + xb) / 2, (ya + yb) / 2; lathe("marble_w", xm, ym, [(0.27, 0), (0.27, 0.06), (0.22, 0.10), (0.22, 0.52), (0.28, 0.58), (0.28, 0.64)], segs=28, z0=0.22); figure_at("marble_w", xm, ym, 0.84, 1.42, k % 3, math.atan2(ym, xm) - math.pi / 2)
cx, cy = 0.0, -2.6                                               # the fountain: a round basin in the grass, a cup on its stem, water standing in both
if os.environ.get("BASIN"):                                        # (the garden has a round pool with a jet of its own, so none is added)
    lathe("rim", cx, cy, [(1.75, -0.4), (1.75, 0.24), (1.70, 0.30), (1.56, 0.30), (1.52, 0.24), (1.52, 0.02), (0.0, 0.0)], segs=72, z0=0.0); lathe("marble_w", cx, cy, [(0.30, 0.0), (0.30, 0.10), (0.16, 0.2), (0.11, 0.55), (0.16, 0.72), (0.52, 0.90), (0.56, 0.96), (0.50, 0.95), (0.0, 0.86)], segs=48, z0=0.02)
    mw, nw, ow = L.new_mat("basin_water"); bw = L.principled(nw, ow); bw.inputs["Base Color"].default_value = (0.02, 0.045, 0.045, 1); bw.inputs["Roughness"].default_value = 0.04; M["basin_water"] = mw
    for r_, z_ in ((1.52, 0.20), (0.50, 0.945)): lathe("basin_water", cx, cy, [(r_, 0.0), (0.0, 0.0)], segs=48, z0=z_)
if WHICH == "lamps":
    for k in (1, 3, 5, 7): x, y = spots[k]; LIGHTS.append(((x * 0.80, y * 0.80 - 0.2, 0.9), 60.0, (1.0, 0.58, 0.28), 0.12)); blob("flame_", (x * 0.84, y * 0.84 - 0.15, 0.62), (0.045, 0.045, 0.085), sub=1)
    for s_ in (-1, 1): LIGHTS.append(((s_ * 4.3, -1.3, 1.5), 130.0, (1.0, 0.56, 0.25), 0.15)); blob("flame_", (s_ * 4.3, -1.3, 1.38), (0.09, 0.09, 0.16), sub=1)
for s_ in (-1, 1): lathe("marble_c", s_ * 4.3, -1.3, [(0.20, 0), (0.20, 0.07), (0.13, 0.14), (0.11, 0.9), (0.20, 1.0), (0.30, 1.14), (0.31, 1.22), (0.0, 1.16)], segs=28, z0=-0.02)
HIDE_ = bpy.data.collections.new("hide_card"); SC.collection.children.link(HIDE_); cg, ng = grass_clumps(HIDE_, 0.10, 0.487, 1.0, 2.6); pts = []
for i in range(5200):
    a = R.uniform(0, 6.2832); q = R.random()
    if q < 0.45 and os.environ.get("BASIN"): x, y = cx + (1.78 + abs(R.gauss(0, 0.16))) * math.cos(a), cy + (1.78 + abs(R.gauss(0, 0.16))) * math.sin(a)
    else: x, y = R.uniform(-4.7, 4.7), -0.80 - abs(R.gauss(0, 0.16))
    k = R.uniform(0.6, 1.5); pts.append(((x, y, -0.01), (R.uniform(-0.2, 0.2), R.uniform(-0.2, 0.2), R.uniform(0, 6.28)), (k, k, k), R.randrange(ng)))
L.instancer("grasses", pts, cg, COLL, coll_mode=True); tick("exedra")
OFF = Matrix.Translation(Vector((ANCHOR[0], ANCHOR[1], ZB)))
for bm_ in BMS.values(): bm_.transform(OFF)
for o in list(COLL.objects):
    if o.type in ("MESH", "EMPTY", "CURVE") and o.parent is None and not any(c.name.startswith(("src_", "hide")) for c in o.users_collection): o.matrix_world = OFF @ o.matrix_world
LIGHTS = [(tuple(Vector(p) + Vector((ANCHOR[0], ANCHOR[1], ZB))), e, c, sz) for p, e, c, sz in LIGHTS]; bpy.context.view_layer.update()
finish_card(S_ + "dl_hdri/garden_4k.hdr", 63.0, (-0.62, 0.62, -0.235, 0.282), (2818, 1175), [int(v) for v in os.environ.get("BOX", "640,1510,370,880").split(",")], OUTN, SPP_, WHICH, EYE, shadow_z=ZB, slope=(0.0, 0.0))
