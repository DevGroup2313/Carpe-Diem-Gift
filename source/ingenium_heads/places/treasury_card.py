"""treasury_card.py -- OUT.npy SAMPLES day|lamps : for Adamas's card, a small marble treasury (after the Treasury of the Athenians at Delphi:
two Doric columns between its antae), the house the ancients built for precious things, in the snow on the shore of a photographed frozen lake
(Lago d'Isola, Poly Haven, CC0). In spirit only; the sizes are approximate. Linear light."""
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
R = random.Random(61); LIGHTS = []; tick("kit")
stone("lime", "white_sandstone_blocks_02", 2.2, (0.985, 0.94, 0.86), rough=0.72, nor=0.8, sat=0.55, val=0.74, course=(1.3, 0.50, 0.005), foot=1.0, bevel=0.02, grime=0.95)
stone("lime_c", "marble_01", 1.4, (0.985, 0.955, 0.895), rough=0.58, nor=0.6, sat=0.5, val=0.77, course=None, foot=None, bevel=0.012, grime=0.95)
stone("lime_d", "marble_01", 1.3, (0.80, 0.77, 0.72), rough=0.6, nor=0.5, sat=0.4, val=0.66, course=None, foot=None, bevel=0.01, grime=0.95)
stone("wallst", "large_sandstone_blocks", 1.1, (0.88, 0.74, 0.58), rough=0.92, nor=1.3, sat=0.75, val=0.62, course=None, foot=2.0, bevel=0.06, grime=0.95)
M["door"] = L.mat_flat("door", (0.030, 0.020, 0.013), rough=0.8); M["bronze_"] = L.mat_flat("bronze_", (0.10, 0.085, 0.05), rough=0.45); M["flame_"] = L.mat_flat("flame_", (0, 0, 0), emit=((1.0, 0.46, 0.13), 26.0)); M["glow_"] = L.mat_flat("glow_", (0, 0, 0), emit=((1.0, 0.50, 0.19), 3.0))
def doric_tpl(D, H, mat="lime_c", flutes=16):
    key = "doric_%s_%.2f_%.2f_%d" % (mat, D, H, flutes)
    def build():
        r0 = D / 2; ha = 0.15 * D * 1.0; he = 0.15 * D; hs = H - ha - he
        prof = [(r0 * (1.0 - 0.20 * t) + 0.010 * D * math.sin(math.pi * t), hs * t) for t in (0.0, 0.08, 0.2, 0.35, 0.5, 0.65, 0.8, 0.92, 1.0)]
        lathe(mat, 0, 0, prof, segs=128, cap=False, rfun=flute_fn(n=flutes, depth=0.055, fillet=0.0))
        rt = r0 * 0.80
        for k in range(3):
            lathe(mat, 0, 0, [(rt * 1.01, hs - 0.06 * D - k * 0.035 * D), (rt * 1.035, hs - 0.05 * D - k * 0.035 * D), (rt * 1.01, hs - 0.04 * D - k * 0.035 * D)], segs=48)
        ech = [(rt * 1.0, hs), (rt * 1.07, hs + 0.02 * D), (rt * 1.2, hs + 0.055 * D), (rt * 1.34, hs + 0.10 * D), (rt * 1.44, hs + 0.13 * D), (rt * 1.48, hs + ha)]
        lathe(mat, 0, 0, ech, segs=64)
        a = 0.60 * D
        box(mat, -a, a, -a, a, hs + ha, hs + ha + he)
    return template(key, build)


stone("ash", "marble_01", 1.7, (0.99, 0.955, 0.895), rough=0.55, nor=0.6, sat=0.45, val=0.90, course=(1.45, 0.60, 0.0040), foot=0.6, bevel=0.012, grime=0.97); stone("lime_c", "marble_01", 1.4, (0.99, 0.96, 0.90), rough=0.55, nor=0.6, sat=0.42, val=0.93, course=None, foot=None, bevel=0.012, grime=0.97); stone("lime_d", "marble_01", 1.3, (0.90, 0.88, 0.85), rough=0.6, nor=0.5, sat=0.4, val=0.80, course=None, foot=None, bevel=0.01, grime=0.97)
M["snow_"] = L.mat_flat("snow_", (0.84, 0.87, 0.91), rough=0.95); M["tile"] = M["snow_"]; M["tympanum"] = M["lime_d"]
D0, EYE = float(os.environ.get("D0", "57")), 1.6; TXC, BASEY, TURN = float(os.environ.get("TXC", "0.0339")), float(os.environ.get("BASEY", "-0.0509")), float(os.environ.get("TURN", "-36")); ANCHOR = (TXC * D0, D0); ZB = EYE + BASEY * D0
F0 = (ANCHOR[0], ANCHOR[1], ZB, math.radians(TURN)); W, Dp, D, H = 6.6, 9.7, 0.82, 5.0; rr = random.Random(14)
for k in range(3): o = (2 - k) * 0.35; box("ash", -W / 2 - o, W / 2 + o, -Dp / 2 - o, Dp / 2 + o, -1.4 + k * 0.3 if k == 0 else -0.6 + k * 0.3, -0.3 + k * 0.3, F0)
box("ash", -W / 2, -W / 2 + 0.7, -Dp / 2, Dp / 2, 0.3, 0.3 + H, F0); box("ash", W / 2 - 0.7, W / 2, -Dp / 2, Dp / 2, 0.3, 0.3 + H, F0); box("ash", -W / 2 + 0.04, W / 2 - 0.04, Dp / 2 - 0.7, Dp / 2 - 0.02, 0.3, 0.3 + H, F0)
for a, b in ((-W / 2 + 0.04, -0.95), (0.95, W / 2 - 0.04)): box("ash", a, b, -Dp / 2 + 2.6, -Dp / 2 + 3.2, 0.3, 0.3 + H, F0)
box("ash", -0.95, 0.95, -Dp / 2 + 2.6, -Dp / 2 + 3.2, 0.3 + 3.7, 0.3 + H, F0); box("lime_c", -1.15, -0.95, -Dp / 2 + 2.5, -Dp / 2 + 2.75, 0.3, 4.2, F0); box("lime_c", 0.95, 1.15, -Dp / 2 + 2.5, -Dp / 2 + 2.75, 0.3, 4.2, F0); box("lime_c", -1.25, 1.25, -Dp / 2 + 2.45, -Dp / 2 + 2.75, 4.0, 4.3, F0)
for s_ in (-1, 1): box("bronze_", s_ * 0.92 - (0.86 if s_ > 0 else 0), s_ * 0.92 + (0.86 if s_ < 0 else 0), -Dp / 2 + 2.9, -Dp / 2 + 2.98, 0.3, 4.0, F0)
for x in (-1.3, 1.3): place(doric_tpl(D, H, "lime_c"), x, -Dp / 2 + 0.7, 0.3, 0.0, F0)
for s_ in (-1, 1): box("lime_c", s_ * (W / 2 - 0.35) - 0.42, s_ * (W / 2 - 0.35) + 0.42, -Dp / 2 - 0.07, -Dp / 2 + 0.75, 0.3 + H - 0.42, 0.3 + H, F0)            # the antae's caps
zt = 0.3 + H; box("lime_c", -W / 2 - 0.1, W / 2 + 0.1, -Dp / 2 - 0.1, Dp / 2 + 0.1, zt, zt + 0.7, F0); box("lime_d", -W / 2 - 0.03, W / 2 + 0.03, -Dp / 2 - 0.03, Dp / 2 + 0.03, zt + 0.7, zt + 1.35, F0); box("lime_c", -W / 2 - 0.16, W / 2 + 0.16, -Dp / 2 - 0.16, Dp / 2 + 0.16, zt + 0.66, zt + 0.74, F0)
def trig(x0, x1, fixed, along, n):
    for k in range(n + 1):
        c_ = x0 + (x1 - x0) * k / n
        for g in range(3):
            a = c_ - 0.24 + g * 0.165; b = a + 0.135; lo, hi = (fixed - 0.07, fixed) if fixed < 0 else (fixed, fixed + 0.07)
            box("lime_c", *((a, b, lo, hi) if along == "x" else (lo, hi, a, b)), zt + 0.76, zt + 1.34, F0)
trig(-W / 2 + 0.25, W / 2 - 0.25, -Dp / 2 - 0.03, "x", 6); trig(-Dp / 2 + 0.25, Dp / 2 - 0.25, W / 2 + 0.03, "y", 8); trig(-Dp / 2 + 0.25, Dp / 2 - 0.25, -W / 2 - 0.03, "y", 8)
for k in range(5):                                             # the metopes' small figures, in low relief
    x = -W / 2 + 0.25 + (W - 0.5) * (k + 0.5) / 6 + (0 if k < 3 else 0); X = xf((x, -Dp / 2 - 0.06, zt + 1.02), F0); blob("lime_c", X, (0.13, 0.06, 0.20), sub=2); X = xf((x + 0.05, -Dp / 2 - 0.08, zt + 1.24), F0); blob("lime_c", X, (0.06, 0.05, 0.07), sub=2)
box("lime_c", -W / 2 - 0.25, W / 2 + 0.25, -Dp / 2 - 0.25, Dp / 2 + 0.25, zt + 1.35, zt + 1.6, F0); gable(-W / 2 - 0.25, W / 2 + 0.25, -Dp / 2 - 0.25, Dp / 2 + 0.25, zt + 1.6, 14.0, D, F0, front=True, statues=False)
xe_, yf_, zc_ = W / 2 + 0.25, -Dp / 2 - 0.25, zt + 1.6; ho_ = (xe_ + 0.45) * math.tan(math.radians(14.0)); hh_ = xe_ * math.tan(math.radians(14.0))          # the gable made whole to its cornice, its roof carried forward over it
prism_y("lime_d", [(-xe_ + 0.05, zc_), (xe_ - 0.05, zc_), (0.0, zc_ + hh_ - 0.02)], yf_ + 0.20, yf_ + 1.6, F0); prism_y("snow_", [(-xe_ - 0.50, zc_ + 0.12), (-xe_ - 0.50, zc_ + 0.02), (0.0, zc_ + ho_ + 0.10), (0.0, zc_ + ho_ + 0.30)], yf_ - 0.02, yf_ + 1.5, F0); prism_y("snow_", [(0.0, zc_ + ho_ + 0.30), (0.0, zc_ + ho_ + 0.10), (xe_ + 0.50, zc_ + 0.02), (xe_ + 0.50, zc_ + 0.12)], yf_ - 0.02, yf_ + 1.5, F0)
# snow: on the steps, and drifted against its foot, as the shore's own lies
for i in range(260):
    a = rr.uniform(0, 1); side = rr.choice((0, 0, 1, 1, 2, 3)); hx, hy = W / 2 + 0.75, Dp / 2 + 0.75; u, v = ((rr.uniform(-hx, hx), -hy), (hx, rr.uniform(-hy, hy)), (-hx, rr.uniform(-hy, hy)), (rr.uniform(-hx, hx), hy))[side]
    u += rr.uniform(-0.1, 0.9) * (1 if u > 0 else -1) * (1 if side in (1, 2) else 0); v += rr.uniform(-0.1, 0.9) * (1 if v > 0 else -1) * (1 if side in (0, 3) else 0); blob("snow_", xf((u, v, -0.66), F0), (rr.uniform(0.7, 1.7), rr.uniform(0.6, 1.3), rr.uniform(0.18, 0.46)), sub=2)
for i in range(60):
    side = rr.choice((0, 1)); k = rr.choice((0, 1)); o = (2 - k) * 0.35 - 0.16; u, v = ((rr.uniform(-W / 2 - o, W / 2 + o), -Dp / 2 - o), (W / 2 + o, rr.uniform(-Dp / 2 - o, Dp / 2 + o)))[side]
    if side == 0 and abs(u) < 1.5: continue
    blob("snow_", xf((u, v, -0.3 + k * 0.3), F0), (rr.uniform(0.2, 0.55), rr.uniform(0.12, 0.2), rr.uniform(0.04, 0.10)), sub=2)
for s_ in (-1, 1):
    x, y, z = xf((s_ * 2.9, -Dp / 2 - 2.3, 0.0), F0); lathe("lime_c", x, y, [(0.36, -0.9), (0.36, -0.5), (0.24, -0.42), (0.20, 0.35), (0.34, 0.46), (0.34, 0.56)], segs=24, z0=ZB); lathe("bronze_", x, y, [(0.08, 0.56), (0.14, 0.66), (0.36, 0.88), (0.38, 0.94), (0.0, 0.84)], segs=24, z0=ZB)
    if WHICH == "lamps": blob("flame_", (x, y, ZB + 1.16), (0.16, 0.16, 0.30), sub=2, jitter=0.15); LIGHTS.append(((x, y, ZB + 1.35), 560.0, (1.0, 0.56, 0.24), 0.22))
if WHICH == "lamps": x, y, z = xf((0.0, -1.2, 0.0), F0); LIGHTS.append(((x, y, ZB + 2.4), 420.0, (1.0, 0.62, 0.32), 0.4)); x, y, z = xf((0.0, -Dp / 2 + 1.7, 0.0), F0); LIGHTS.append(((x, y, ZB + 4.4), 160.0, (1.0, 0.62, 0.32), 0.2))
# the snow all round throws its light back on the marble: a wide white ground, felt but not seen
me = bpy.data.meshes.new("snowfield"); me.from_pydata([(-300, 2, ZB - 0.75), (300, 2, ZB - 0.75), (300, 400, ZB - 0.75), (-300, 400, ZB - 0.75)], [], [(0, 1, 2, 3)]); me.materials.append(M["snow_"]); ob = bpy.data.objects.new("snowfield", me); SC.collection.objects.link(ob); ob.visible_camera = False; tick("treasury")
finish_card(S_ + "dl_ice/lago_4k.hdr", float(os.environ.get("FACE", "288")), (-0.72, 0.72, -0.235, 0.366), (2818, 1176), [int(v) for v in os.environ.get("BOX", "1180,1800,440,880").split(",")], OUTN, SPP_, WHICH, EYE)
