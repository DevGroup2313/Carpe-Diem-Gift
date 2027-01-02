"""tower_card.py -- OUT.npy SAMPLES day|lamps : the Tower of the Winds for Opes's card, set on the photographed green hills of Golden Gate
(Poly Haven, CC0) under their own sun. The tower is land4/winds.py's own (eight sides, each with its wind in flight and its sundial, two
porches, a marble roof, a bronze Triton); here it stands on a low paved platform in the grass, its shadow on the hill. Linear light."""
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
R = random.Random(47); LIGHTS = []; tick("kit")
stone("pent", "marble_01", 1.7, (0.99, 0.905, 0.775), rough=0.58, nor=0.7, sat=0.62, val=0.72, course=(1.55, 0.62, 0.0045), foot=0.9, bevel=0.014, grime=0.95)
stone("pent_c", "marble_01", 1.3, (0.99, 0.92, 0.80), rough=0.55, nor=0.6, sat=0.55, val=0.76, course=None, foot=None, bevel=0.012, grime=0.95)
stone("pent_d", "marble_01", 1.2, (0.86, 0.80, 0.70), rough=0.52, nor=0.35, sat=0.5, val=0.7, course=None, foot=None, bevel=0.006, grime=0.95)
stone("slab", "white_sandstone_blocks_02", 2.0, (0.95, 0.86, 0.72), rough=0.85, nor=0.9, sat=0.7, val=0.68, course=None, foot=None, bevel=0.02, grime=0.95)
M["line"] = L.mat_flat("line", (0.16, 0.115, 0.075), rough=0.9); M["doorway"] = L.mat_flat("doorway", (0.020, 0.016, 0.013), rough=0.95); M["roofm"] = M["pent_c"]
M["flame_"] = L.mat_flat("flame_", (0, 0, 0), emit=((1.0, 0.46, 0.13), 26.0))
SIDE = 3.20; AP = SIDE / 2 * (1 + math.sqrt(2))          # a side and the apothem (to the middle of a side)
RR = SIDE / (2 * math.sin(math.pi / 8))                   # to a corner
TH0 = math.radians(envf("TURN", "22.5"))                  # a corner toward the eye's left, so two sides show fully and two at an angle
def octa(r_scale=1.0, off=0.0):
    return [((RR * r_scale + off) * math.cos(TH0 + k * math.pi / 4), (RR * r_scale + off) * math.sin(TH0 + k * math.pi / 4)) for k in range(8)]
def oct_band(mat, off0, off1, z0, z1):
    """an eight sided course, mitred at its corners, from outset off0 at z0 to off1 at z1"""
    bm = bm_of(mat); a = [bm.verts.new((x, y, z0)) for x, y in octa(1.0, off0)]; b = [bm.verts.new((x, y, z1)) for x, y in octa(1.0, off1)]
    for k in range(8):
        quad(bm, a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k])
def oct_cap(mat, off, z, down=False):
    bm = bm_of(mat); vs = [bm.verts.new((x, y, z)) for x, y in octa(1.0, off)]; bm.faces.new(vs[::-1] if down else vs)
# three steps, the base moulding, the walls in courses, the moulding under the frieze, the frieze, the cornice
for k, (o, z0, z1) in enumerate(((0.95, 0.0, 0.27), (0.60, 0.27, 0.54), (0.26, 0.54, 0.80))):
    oct_band("pent_c", o, o, z0, z1); oct_cap("pent_c", o, z1)
z = 0.80
for o0, o1, dz in ((0.14, 0.14, 0.10), (0.14, 0.05, 0.07), (0.05, 0.02, 0.05)):
    oct_band("pent_c", o0, o1, z, z + dz); z += dz
ZW0, ZF0, ZF1 = z, 9.15, 10.42                            # the wall, and the winds' frieze from ZF0 to ZF1
oct_band("pent", 0.0, 0.0, ZW0, ZF0 - 0.16)
for o0, o1, z0, z1 in ((0.0, 0.05, ZF0 - 0.16, ZF0 - 0.10), (0.05, 0.05, ZF0 - 0.10, ZF0 - 0.05), (0.05, 0.02, ZF0 - 0.05, ZF0)):
    oct_band("pent_c", o0, o1, z0, z1)
oct_band("pent_c", -0.02, -0.02, ZF0, ZF1)
for o0, o1, z0, z1 in ((0.0, 0.06, ZF1, ZF1 + 0.06), (0.06, 0.10, ZF1 + 0.06, ZF1 + 0.13), (0.10, 0.40, ZF1 + 0.13, ZF1 + 0.16), (0.40, 0.40, ZF1 + 0.16, ZF1 + 0.33), (0.40, 0.46, ZF1 + 0.33, ZF1 + 0.40), (0.46, 0.30, ZF1 + 0.40, ZF1 + 0.44)):
    oct_band("pent_c", o0, o1, z0, z1)
ZR = ZF1 + 0.44
def face_frame(k, z):
    """the frame of side k: x along the side (right as you face it), y into the wall, z up, its origin at the middle of the side"""
    a = TH0 + (k + 0.5) * math.pi / 4; return (AP * math.cos(a), AP * math.sin(a), z, a + math.pi / 2)
def rel(F, x, d, z):                                       # a point on the relief: x along, d out of the wall, z up
    return xf((x, -d, z), F)
# the eight winds in flight, in relief: a long body leaning forward, two wings, a cloak streaming back, arms holding each wind's own sign
SIGNS = ("conch", "hail", "fruit", "cloak", "urn", "stern", "flowers", "cauldron")
def wind(k):
    F = face_frame(k, ZF0 + 0.06); rr = random.Random(300 + k); dir_ = 1 if k % 2 == 0 else -1; h = 1.14; cx = -0.10 * dir_
    def P(x, d, z_): return rel(F, cx + dir_ * x, d, z_)
    lean = rr.uniform(0.30, 0.42)
    def along(t): return (-0.62 + 1.18 * t, 0.10, 0.28 + 0.62 * t * lean / 0.36 - 0.10 * t * t)
    for t, r1, r2 in ((0.08, 0.10, 0.09), (0.22, 0.11, 0.10), (0.38, 0.12, 0.11), (0.54, 0.12, 0.13), (0.70, 0.12, 0.15), (0.84, 0.11, 0.13)):
        x, d, z_ = along(t); blob("pent_c", P(x, d, z_), (r1 * 1.35, 0.075, r2), sub=2, jitter=0.04, smooth=True, rot=F[3])
    x, d, z_ = along(1.02); blob("pent_c", P(x + 0.05, 0.14, z_ + 0.07), (0.088, 0.08, 0.105), sub=2, smooth=True, rot=F[3])                          # the head
    if SIGNS[k] in ("conch", "hail", "urn"):
        for a_ in range(7): blob("pent_c", P(x + 0.03 - 0.03 * a_, 0.12, z_ + 0.09 - 0.012 * a_), (0.03, 0.04, 0.035), sub=1, rot=F[3])          # a beard or streaming hair
    for s_, lift in ((1, 0.0), (-1, 0.03)):                                                                                                       # the wings, feathers in rows
        for f in range(7):
            x0, _, z0 = along(0.62); a0 = 2.05 + 0.10 * f * s_ + (0.35 if s_ < 0 else 0.0); L0 = 0.62 - 0.055 * f
            tube("pent_c", [P(x0, 0.06 + lift, z0 + 0.06), P(x0 + math.cos(a0) * L0 * 0.55, 0.10 + lift, z0 + 0.06 + math.sin(a0) * L0 * 0.55), P(x0 + math.cos(a0) * L0, 0.05 + lift, z0 + 0.06 + math.sin(a0) * L0)], lambda t: 0.032 * (1.0 - 0.75 * t), 6)
    for f in range(9):                                                                                                                            # the cloak and the robe's folds streaming back
        x0, _, z0 = along(0.05 + 0.05 * f); tube("pent_c", [P(x0, 0.07, z0 - 0.05), P(x0 - 0.22 - 0.05 * rr.random(), 0.10, z0 - 0.10 - 0.07 * rr.random()), P(x0 - 0.42 - 0.10 * rr.random(), 0.06, z0 - 0.02 - 0.12 * rr.random())], lambda t: 0.028 * (1.0 - 0.7 * t), 6)
    hx, _, hz = along(0.92); tip = (hx + 0.26, 0.15, hz - 0.04)
    tube("pent_c", [P(hx - 0.04, 0.12, hz + 0.02), P(hx + 0.12, 0.16, hz - 0.06), P(*tip)], 0.030, 8)                                            # the arm reaching forward with the wind's sign
    sg = SIGNS[k]
    if sg == "conch": tube("pent_c", [P(tip[0], 0.16, tip[2]), P(tip[0] + 0.10, 0.17, tip[2] + 0.04), P(tip[0] + 0.15, 0.15, tip[2] + 0.12)], lambda t: 0.022 + 0.05 * t, 10)
    elif sg == "hail": blob("pent_c", P(tip[0] + 0.07, 0.17, tip[2]), (0.11, 0.05, 0.11), sub=2, rot=F[3])
    elif sg in ("fruit", "flowers"):
        for i in range(9): blob("pent_c", P(tip[0] + 0.02 * (i % 3) + 0.01, 0.16, tip[2] - 0.05 + 0.03 * (i // 3)), (0.026, 0.026, 0.026), sub=1, rot=F[3])
    elif sg == "cloak": tube("pent_c", [P(hx, 0.15, hz + 0.05), P(hx + 0.10, 0.18, hz + 0.16), P(hx - 0.02, 0.14, hz + 0.24), P(hx - 0.28, 0.08, hz + 0.20)], lambda t: 0.035, 8)
    elif sg in ("urn", "cauldron"): lathe("pent_c", *P(tip[0] + 0.05, 0.16, 0.0)[:2], [(0.05, tip[2] + ZF0 - 0.06), (0.075, tip[2] + ZF0), (0.06, tip[2] + ZF0 + 0.07), (0.075, tip[2] + ZF0 + 0.09)], segs=20)
    else: tube("pent_c", [P(tip[0], 0.16, tip[2] - 0.05), P(tip[0] + 0.06, 0.17, tip[2] + 0.08), P(tip[0] + 0.01, 0.15, tip[2] + 0.18)], 0.022, 8)
def wind9(k):
    """a wind in flight: a draped figure (the kit's own) laid along the frieze, leaning into its course, a pair of feathered wings opened above
    and below it, its cloak blown back; half of it out of the wall, as the Tower's are"""
    global BMS
    F = face_frame(k, ZF0 + 0.60); d_ = 1 if k % 2 == 0 else -1; rr_ = random.Random(700 + k); keep = BMS; BMS = {}; figure("pent_c", 0.0, 0.0, -0.95, 1.9, None, 1); fb = BMS.pop("pent_c"); BMS = keep; tilt = math.radians(66 + rr_.uniform(-5, 5)); sc = 0.80
    T = Matrix.Rotation(d_ * tilt, 4, "Y") @ Matrix.Diagonal((sc, 0.62 * sc, sc, 1.0)); fb.transform(T); dst = bm_of("pent_c"); vm = {}
    for v in fb.verts: q = v.co; vm[v] = dst.verts.new(xf((q.x, q.y - 0.055, q.z), F))
    for f in fb.faces:
        try: nf = dst.faces.new([vm[v] for v in f.verts]); nf.smooth = True
        except ValueError: pass
    fb.free()
    for w_, (a0, ln) in enumerate(((math.radians(118), 0.72), (math.radians(-142), 0.50))):       # the wings: rows of feathers, long ones beneath short
        for row in range(3):
            for i in range(9):
                a = a0 - d_ * 0 + (i - 4) * 0.085; L0 = ln * (1.0 - 0.055 * abs(i - 3)) * (1.0 - 0.27 * row); bx, bz = d_ * 0.16, 0.06; ca, sa = d_ * math.cos(a), math.sin(a); w0 = 0.040 - 0.006 * row; out_ = 0.055 + 0.022 * row
                pts = []
                for t, ww in ((0.10, 0.5), (0.45, 1.0), (0.85, 0.85), (1.0, 0.15)): cx_, cz_ = bx + ca * L0 * t, bz + sa * L0 * t; pts.append((cx_ - sa * w0 * ww, cz_ + ca * w0 * ww, cx_ + sa * w0 * ww, cz_ - ca * w0 * ww))
                for (x0, z0, x1, z1), (x2, z2, x3, z3) in zip(pts[:-1], pts[1:]): quad(dst, *[dst.verts.new(rel(F, x, o, z)) for x, o, z in ((x0, out_ - 0.010, z0), (x1, out_ + 0.014, z1), (x3, out_ + 0.014, z3), (x2, out_ - 0.010, z2))])
    for i in range(7):                                                                              # the cloak blown back in folds
        y0 = 0.10 - 0.05 * i; tube("pent_c", [rel(F, d_ * 0.02, 0.07, y0 * 0.7), rel(F, -d_ * (0.30 + 0.04 * i), 0.10 + 0.02 * (i % 2), y0 * 0.9 + 0.05 * math.sin(i)), rel(F, -d_ * (0.66 + 0.05 * rr_.random()), 0.05, y0 * 1.2 - 0.04 + 0.05 * math.sin(i * 1.7))], lambda t: 0.034 * (1 - 0.65 * t), 6)
for k in range(8): wind9(k)
# the sundials: their hour lines fanning down the wall under each wind, the noon line long, the solstice curves across them
def sundial(k):
    F = face_frame(k, 0.0); z0 = ZF0 - 0.30
    for i in range(-6, 7):
        a = i * math.radians(9.0) * (1.0 + 0.02 * i * i); l = 1.9 * (1.0 - 0.03 * abs(i))
        x1, z1 = math.sin(a) * l * 1.15, z0 - math.cos(a) * l
        if abs(x1) > SIDE / 2 - 0.12: x1 = math.copysign(SIDE / 2 - 0.12, x1)
        bm = bm_of("line"); w = 0.012
        quad(bm, *[bm.verts.new(rel(F, *p)) for p in ((0.0 - w, 0.004, z0), (0.0 + w, 0.004, z0), (x1 + w, 0.004, z1), (x1 - w, 0.004, z1))])
    for d_, zz in ((0.38, 0.55), (0.62, 1.20), (0.50, 1.90)):
        pts = [(x / 10.0 * (SIDE / 2 - 0.18), z0 - zz - 0.10 * (x / 10.0) ** 2 * d_) for x in range(-10, 11)]; bm = bm_of("line"); w = 0.010
        for (xa, za), (xb, zb) in zip(pts[:-1], pts[1:]):
            quad(bm, *[bm.verts.new(rel(F, *p)) for p in ((xa, 0.004, za - w), (xb, 0.004, zb - w), (xb, 0.004, zb + w), (xa, 0.004, za + w))])
for k in range(8): sundial(k)
# the roof: twenty-four slabs of marble to a low cone, each a little raised at its joints; the finial a capital; the bronze Triton on it
bm = bm_of("pent_c"); top = (0.0, 0.0, ZR + 2.05)
ring = [((RR + 0.30) * math.cos(TH0 + k * math.pi / 12) * (0.985 if k % 3 else 1.0), (RR + 0.30) * math.sin(TH0 + k * math.pi / 12) * (0.985 if k % 3 else 1.0), ZR) for k in range(24)]
for k in range(24):
    a, b = ring[k], ring[(k + 1) % 24]; bm.faces.new((bm.verts.new(a), bm.verts.new(b), bm.verts.new((0.06 * math.cos(TH0 + (k + 1) * math.pi / 12), 0.06 * math.sin(TH0 + (k + 1) * math.pi / 12), top[2])), bm.verts.new((0.06 * math.cos(TH0 + k * math.pi / 12), 0.06 * math.sin(TH0 + k * math.pi / 12), top[2]))))
    tube("pent_c", [Vector(a) + Vector((0, 0, 0.02)), Vector((0.07 * a[0] / RR, 0.07 * a[1] / RR, top[2] + 0.02))], 0.045, 6)
bm2 = bm_of("pent_c"); bm2.faces.new([bm2.verts.new(p) for p in reversed(ring)])
lathe("pent_c", 0, 0, [(0.30, ZR + 1.90), (0.30, ZR + 2.02), (0.22, ZR + 2.10), (0.26, ZR + 2.40), (0.42, ZR + 2.62), (0.44, ZR + 2.74), (0.30, ZR + 2.76)], segs=40)
for a in range(8):
    an = a * math.pi / 4; tube("pent_c", [(0.24 * math.cos(an), 0.24 * math.sin(an), ZR + 2.12), (0.34 * math.cos(an), 0.34 * math.sin(an), ZR + 2.44), (0.43 * math.cos(an), 0.43 * math.sin(an), ZR + 2.60), (0.37 * math.cos(an), 0.37 * math.sin(an), ZR + 2.56)], lambda t: 0.05 * (1 - 0.5 * t), 8)
ZT = ZR + 2.76
cyl_axis("bronze", (0, 0, ZT), (0, 0, ZT + 0.30), 0.04, segs=12)
tube("bronze", [(-0.10, 0, ZT + 0.35), (-0.45, 0.05, ZT + 0.20), (-0.80, 0.02, ZT + 0.42), (-0.98, -0.02, ZT + 0.80)], lambda t: 0.13 * (1.0 - 0.75 * t), 14)          # the Triton's tail
tube("bronze", [(-0.96, -0.02, ZT + 0.74), (-1.10, -0.02, ZT + 0.98), (-1.04, 0.0, ZT + 1.10)], lambda t: 0.06 * (1 - 0.6 * t), 8); tube("bronze", [(-0.96, -0.02, ZT + 0.74), (-0.86, -0.02, ZT + 1.00), (-0.90, 0.0, ZT + 1.12)], lambda t: 0.06 * (1 - 0.6 * t), 8)
blob("bronze", (0.0, 0.0, ZT + 0.62), (0.13, 0.10, 0.22), sub=2); blob("bronze", (0.02, 0.0, ZT + 0.92), (0.075, 0.07, 0.09), sub=2)
tube("bronze", [(0.05, 0.0, ZT + 0.76), (0.28, -0.05, ZT + 0.70), (0.42, -0.02, ZT + 0.62)], 0.035, 8); cyl_axis("bronze", (0.40, -0.02, ZT + 0.62), (1.15, 0.0, ZT + 0.40), 0.018, segs=8)                # his rod, pointing down the wind
tick("tower")

# the porches: two columns of the Tower's own order and a pediment, before the doors on two sides; the round cistern at the back
def porch(k):
    F = face_frame(k, 0.0); hx = 1.15; y_ = -1.55
    box("pent_c", -1.75, 1.75, -2.05, 0.05, 0.0, 0.52, F); box("pent_c", -1.95, 1.95, -2.35, 0.05, 0.0, 0.26, F)
    for sx in (-1, 1):
        place(column_tpl(0.44, 4.35, "cor", "pent_c"), *xf((sx * hx, y_, 0.0), F)[:2], 0.52, F[3])
        box("pent_c", sx * hx - 0.24, sx * hx + 0.24, -0.24, 0.05, 0.52, 4.87, F)
    z_ = 0.52 + 4.35
    box("pent_c", -1.52, 1.52, y_ - 0.28, 0.02, z_, z_ + 0.46, F); box("pent_c", -1.62, 1.62, y_ - 0.38, 0.02, z_ + 0.46, z_ + 0.56, F); box("pent_c", -1.78, 1.78, y_ - 0.54, 0.02, z_ + 0.56, z_ + 0.66, F)
    bm = bm_of("pent_c"); zg = z_ + 0.66; hp = 0.72
    fr = [xf(p, F) for p in ((-1.82, y_ - 0.56, zg), (1.82, y_ - 0.56, zg), (0.0, y_ - 0.56, zg + hp))]; bk = [xf(p, F) for p in ((-1.82, 0.0, zg), (1.82, 0.0, zg), (0.0, 0.0, zg + hp))]
    bm.faces.new([bm.verts.new(p) for p in fr]); quad(bm, *[bm.verts.new(p) for p in (fr[0], fr[2], bk[2], bk[0])]); quad(bm, *[bm.verts.new(p) for p in (fr[2], fr[1], bk[1], bk[2])])
    for sgn in (-1, 1):                                                                       # the raking cornice
        p0, p1 = xf((sgn * 1.86, y_ - 0.60, zg), F), xf((0.0, y_ - 0.60, zg + hp + 0.05), F); tube("pent_c", [p0, p1], 0.055, 6)
    # the door: its moulded frame, the two leaves of bronze a little open on the dark inside
    box("doorway", -0.66, 0.66, -0.02, 0.10, 0.52, 3.32, F); box("pent_c", -0.84, -0.66, -0.12, 0.02, 0.52, 3.50, F); box("pent_c", 0.66, 0.84, -0.12, 0.02, 0.52, 3.50, F); box("pent_c", -0.90, 0.90, -0.16, 0.02, 3.32, 3.56, F)
    for sgn in (-1, 1):
        G = (*xf((sgn * 0.66, -0.06, 0.0), F)[:2], 0.0, F[3] + sgn * math.radians(24)); box("bronze", 0.0 if sgn < 0 else -0.60, 0.60 if sgn < 0 else 0.0, -0.03, 0.03, 0.56, 3.28, G)
    if NIGHT: LIGHTS.append((xf((0.0, 0.6, 1.9), F), 38.0, (1.0, 0.62, 0.32), 0.3))
KFRONT = int(envf("KFRONT", "5")); porch(KFRONT); porch((KFRONT + 2) % 8)
kb = (KFRONT + 4) % 8; Fb = face_frame(kb, 0.0); cx_, cy_0 = xf((0.0, -1.35, 0.0), Fb)[:2]
lathe("pent", cx_, cy_0, [(1.66, 0.0), (1.66, 0.3), (1.52, 0.42), (1.52, 4.1), (1.62, 4.2), (1.66, 4.34), (1.52, 4.38)], segs=64); oct_cap("pent_c", -1.6, 4.38) if False else None

tick("porches")
# ---- where it stands: a worn platform of slabs let into the hill, steps toward the eye, grass in every joint and round its edge
D0, TXC, EYE, BASEY = float(os.environ.get("D0", "58.0")), float(os.environ.get("TXC", "-0.030")), 1.6, float(os.environ.get("BASEY", "-0.0805")); ANCHOR = (TXC * D0, D0); ZB = EYE + BASEY * D0
CREST = bool(os.environ.get("CREST"))                                # on the hill's crest, seen from below: a round terrace on a retaining wall of the hill's own stone, its foot behind the grass
if CREST:
    stone("wall_", "white_sandstone_blocks_02", 2.2, (0.86, 0.80, 0.70), rough=0.85, nor=1.0, sat=0.55, val=0.66, course=None, foot=None, bevel=0.02, grime=0.95)
    lathe("wall_", 0.0, 0.0, [(8.15, -8.0), (7.75, -0.30), (7.75, -0.28), (8.0, -0.26), (8.0, 0.10), (7.5, 0.12), (7.45, 0.02), (0.0, 0.01)], segs=72, z0=0.0)
bm = bm_of("slab"); rr = random.Random(9)
for i in range(-6, 7):
    for j in range(-6, 7):
        cx, cy = i * 1.42 + (0.71 if j % 2 else 0.0), j * 1.18
        if math.hypot(cx, cy) > 6.9 + rr.uniform(-0.5, 0.5) or math.hypot(cx, cy) < 3.2 or cy > 2.0 - 0.55 * max(0.0, -cx): continue
        g = 0.035; dz = rr.uniform(-0.03, 0.02); p = [(cx - 0.71 + g, cy - 0.59 + g), (cx + 0.71 - g, cy - 0.59 + g), (cx + 0.71 - g, cy + 0.59 - g), (cx - 0.71 + g, cy + 0.59 - g)]; t = [bm.verts.new((x, y, 0.02 + dz + rr.uniform(-0.008, 0.008))) for x, y in p]; b = [bm.verts.new((x, y, -0.5)) for x, y in p]; quad(bm, *t)
        for a in range(4): quad(bm, b[a], b[(a + 1) % 4], t[(a + 1) % 4], t[a])
for s_ in (-1, 1):                                             # two braziers by the way in
    a = TH0 + (KFRONT + 0.5) * math.pi / 4; x = 6.2 * math.cos(a) - s_ * 2.0 * math.sin(a); y = 6.2 * math.sin(a) + s_ * 2.0 * math.cos(a); lathe("pent_c", x, y, [(0.34, 0), (0.34, 0.1), (0.26, 0.18), (0.20, 0.8), (0.30, 0.9), (0.30, 1.0)], segs=24, z0=0.02); lathe("bronze", x, y, [(0.08, 1.0), (0.14, 1.12), (0.36, 1.34), (0.38, 1.4), (0.32, 1.38), (0.0, 1.28)], segs=24, z0=0.02)
    if WHICH == "lamps": blob("flame_", (x, y, 1.62), (0.16, 0.16, 0.28), sub=2, jitter=0.15); LIGHTS.append(((x, y, 1.8), 520.0, (1.0, 0.55, 0.22), 0.25))
for (x, y, h, c) in ((-4.9, -4.2, 1.68, (0.30, 0.22, 0.34)), (-4.2, -4.5, 1.60, (0.42, 0.34, 0.25)), (4.6, -3.2, 1.66, (0.46, 0.40, 0.33))): nm = "robe%.1f" % x; M[nm] = L.mat_flat(nm, c, rough=0.9); figure_at(nm, x, y, 0.03, h)
HIDE_ = bpy.data.collections.new("hide_card"); SC.collection.children.link(HIDE_); cg, ng = grass_clumps(HIDE_, 0.30, float(os.environ.get("GHUE", "0.478")), 0.95, float(os.environ.get("GVAL", "2.7"))); pts = []
for i in range(5200):
    if CREST: break
    a = rr.uniform(0, 6.2832); q = rr.random(); r = 4.6 + 2.4 * rr.random() if q < 0.16 else 6.6 + abs(rr.gauss(0, 1.6)); x, y = r * math.cos(a), r * math.sin(a)
    if q < 0.16: i_ = round(x / 1.42); x = (i_ + 0.5) * 1.42 + rr.uniform(-0.05, 0.05)
    if y > 2.5 - 0.55 * max(0.0, -x) or x < -10.5: continue
    k = (0.35 if q < 0.16 else 0.7 * math.exp(-max(0, r - 8.2) / 3.2) + 0.32) * rr.uniform(0.7, 1.4); pts.append(((x, y, -0.02 - 0.02 * max(0, r - 8)), (rr.uniform(-0.15, 0.15), rr.uniform(-0.15, 0.15), rr.uniform(0, 6.28)), (k, k, k * rr.uniform(0.8, 1.25)), rr.randrange(ng)))
if pts: L.instancer("grasses", pts, cg, COLL, coll_mode=True)
tick("grass")
# all of it moved to its place on the hill
OFF = Matrix.Translation(Vector((ANCHOR[0], ANCHOR[1], ZB)))
for m_, bm_ in BMS.items(): bm_.transform(OFF)
for o in list(COLL.objects):
    if o.type in ("MESH", "EMPTY", "CURVE") and o.parent is None and not any(c.name.startswith(("src_", "hide")) for c in o.users_collection): o.matrix_world = OFF @ o.matrix_world
LIGHTS = [(tuple(Vector(p) + Vector((ANCHOR[0], ANCHOR[1], ZB))), e, c, sz) for p, e, c, sz in LIGHTS]; bpy.context.view_layer.update()
finish_card(S_ + "dl_hdri/golden_4k.hdr", 312.0, (-0.72, 0.72, -0.21, 0.391), (2818, 1176), [int(v) for v in os.environ.get("BOX", "900,1800,300,1176").split(",")], OUTN, SPP_, WHICH, EYE, shadow_z=None)
