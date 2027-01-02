"""poseidon_card.py -- OUT.npy SAMPLES day|lamps : the temple of Poseidon for the Guide's card, on the great rock of a photographed cape
(Fransmanshoek, Poly Haven, CC0) under its own sun: Sounion's Doric temple (land4/sounion.py's own: six columns by thirteen), on a terrace of
rough blocks, as the real one stands on its terrace. In spirit only; the sizes are approximate. Linear light."""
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
stone("lime", "white_sandstone_blocks_02", 2.2, (0.98, 0.91, 0.79), rough=0.72, nor=0.8, sat=0.55, val=0.74, course=(1.3, 0.50, 0.005), foot=1.0, bevel=0.02, grime=0.95)
stone("lime_c", "marble_01", 1.4, (0.985, 0.93, 0.83), rough=0.58, nor=0.6, sat=0.5, val=0.77, course=None, foot=None, bevel=0.012, grime=0.95)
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

def temple(F, W, Dp, nf, ns, H, D, steps_h=1.2, pitch=13.0):
    """a Doric peripteral temple, its front at local y0 (facing -y): three steps, the peristyle, the cella with its porch in antis,
    the entablature with its triglyph frieze, the roof and the pediments; returns the top of the cornice"""
    x0, x1, y0, y1 = -W / 2, W / 2, -Dp / 2, Dp / 2
    for k in range(3):
        o = (2 - k) * 0.42; zz0 = k * steps_h / 3; zz1 = (k + 1) * steps_h / 3
        box("lime", x0 - o, x1 + o, y0 - o, y1 + o, zz0, zz1, F)
        box("lime_d", x0 - o - 0.02, x1 + o + 0.02, y0 - o - 0.02, y0 - o + 0.02, zz1 - 0.03, zz1, F)
    zb = steps_h
    ct = doric_tpl(D, H)
    inset = 0.60 * D + 0.18
    xs = [x0 + inset + (W - 2 * inset) * i / (nf - 1) for i in range(nf)]
    ys = [y0 + inset + (Dp - 2 * inset) * j / (ns - 1) for j in range(ns)]
    posts = set()
    for x in xs:
        posts.add((x, ys[0])); posts.add((x, ys[-1]))
    for y in ys:
        posts.add((xs[0], y)); posts.add((xs[-1], y))
    for (x, y) in posts:
        place(ct, x, y, zb, 0.0, F)
    # the cella: its walls in courses, a porch in antis at each end (two columns between the antae), the great door
    cx0, cx1 = xs[1] - 0.25, xs[-2] + 0.25; cy0, cy1 = ys[1] + 0.6, ys[-2] - 0.6; t = 0.75
    box("lime", cx0, cx0 + t, cy0, cy1, zb, zb + H, F); box("lime", cx1 - t, cx1, cy0, cy1, zb, zb + H, F)
    for wy in (cy0 + 3.6, cy1 - 3.6):                        # the cross walls behind each porch, the door in the east one
        box("lime", cx0, -1.15, wy, wy + t, zb, zb + H, F); box("lime", 1.15, cx1, wy, wy + t, zb, zb + H, F)
        box("lime", -1.15, 1.15, wy, wy + t, zb + 4.4, zb + H, F)
        box("door", -1.1, 1.1, wy + 0.3, wy + 0.42, zb, zb + 4.4, F)
    for (yy) in (cy0 + 0.5, cy1 - 0.5):
        for x in (-1.75, 1.75):
            place(doric_tpl(D * 0.9, H), x, yy, zb, 0.0, F)
    # the entablature: the architrave and its taenia; the frieze of triglyphs and metopes; the cornice
    za = zb + H; ha = 0.72 * D; hf = 0.78 * D; ex0, ex1, ey0, ey1 = xs[0] - 0.60 * D, xs[-1] + 0.60 * D, ys[0] - 0.60 * D, ys[-1] + 0.60 * D
    box("lime_c", ex0, ex1, ey0, ey1, za, za + ha, F)
    box("lime_c", ex0 - 0.04, ex1 + 0.04, ey0 - 0.04, ey1 + 0.04, za + ha - 0.09, za + ha, F)
    zf = za + ha
    box("lime_d", ex0 + 0.05, ex1 - 0.05, ey0 + 0.05, ey1 - 0.05, zf, zf + hf, F)
    tw = 0.5 * D
    def trig_row(a0, a1, fixed, along):
        n = int(round((a1 - a0) / ((xs[1] - xs[0]) / 2.0)))
        for k in range(n + 1):
            tt = a0 + (a1 - a0) * k / n
            for g in range(3):
                g0 = tt - tw / 2 + g * tw / 3 + 0.025; g1 = g0 + tw / 3 - 0.05
                if along == "x":
                    box("lime_c", g0, g1, fixed - 0.06, fixed + 0.0, zf + 0.02, zf + hf - 0.05, F)
                else:
                    box("lime_c", fixed, fixed + 0.06, g0, g1, zf + 0.02, zf + hf - 0.05, F)
    trig_row(ex0 + tw / 2, ex1 - tw / 2, ey0, "x"); trig_row(ex0 + tw / 2, ex1 - tw / 2, ey1 + 0.06, "x")
    trig_row(ey0 + tw / 2, ey1 - tw / 2, ex1, "y"); trig_row(ey0 + tw / 2, ey1 - tw / 2, ex0 - 0.06, "y")
    zc = zf + hf
    cor = [(0.0, 0.0), (0.12 * D, 0.0), (0.12 * D, 0.06 * D), (0.40 * D, 0.10 * D), (0.40 * D, 0.28 * D), (0.44 * D, 0.30 * D), (0.44 * D, 0.38 * D), (0.0, 0.38 * D)]
    sweep_rect("lime_c", ex0, ex1, ey0, ey1, zc, cor, F)
    zt = zc + 0.38 * D
    gable(ex0, ex1, ey0, ey1, zt, pitch, D, F, front=True, statues=False)
    return zt


D0, EYE = float(os.environ.get("D0", "126")), 1.6; TXC, BASEY, TURN = float(os.environ.get("TXC", "-0.325")), float(os.environ.get("BASEY", "-0.033")), float(os.environ.get("TURN", "52")); ANCHOR = (TXC * D0, D0); ZB = EYE + BASEY * D0
F0 = (ANCHOR[0], ANCHOR[1], ZB, math.radians(TURN)); temple(F0, 13.47, 31.12, 6, 13, 6.10, 1.00); tick("temple")
rr = random.Random(12)                                          # its terrace: rough blocks in courses, the lower ones lost among the rocks
for side in range(4):
    hx, hy = 8.9, 17.6; L_, fixed, along = ((2 * hx, -hy, "x"), (2 * hy, hx, "y"), (2 * hx, hy, "x"), (2 * hy, -hx, "y"))[side]
    for c in range(9):
        z1 = -0.02 - 0.62 * c; a = -L_ / 2 + rr.uniform(-0.6, 0.0)
        while a < L_ / 2:
            w_ = rr.uniform(0.9, 2.0); o = rr.uniform(-0.10, 0.10) + 0.055 * c; b_ = min(a + w_ - 0.03, L_ / 2 + 0.3); s_ = 1 if fixed > 0 else -1
            if along == "x": box("wallst", a, b_, min(fixed, fixed + s_ * (0.7 + o)), max(fixed, fixed + s_ * (0.7 + o)), z1 - 0.60, z1 - rr.uniform(0, 0.03), F0)
            else: box("wallst", min(fixed, fixed + s_ * (0.7 + o)), max(fixed, fixed + s_ * (0.7 + o)), a, b_, z1 - 0.60, z1 - rr.uniform(0, 0.03), F0)
            a += w_
box("wallst", -8.9, 8.9, -17.6, 17.6, -6.0, -0.04, F0); M["tympanum"] = M["lime_d"]
for s_ in (-1, 1):
    x, y, z = xf((s_ * 5.6, -16.9, 0.0), F0); lathe("lime_c", x, y, [(0.42, 0), (0.42, 0.12), (0.30, 0.22), (0.26, 0.9), (0.38, 1.0), (0.38, 1.12)], segs=20, z0=ZB); lathe("bronze_", x, y, [(0.1, 1.12), (0.46, 1.5), (0.48, 1.58), (0.0, 1.45)], segs=20, z0=ZB)
    if WHICH == "lamps": blob("flame_", (x, y, ZB + 1.8), (0.24, 0.24, 0.40), sub=2, jitter=0.15); LIGHTS.append(((x, y, ZB + 2.0), 1500.0, (1.0, 0.55, 0.22), 0.3))
if WHICH == "lamps":
    for v in (-9.0, 0.0, 9.0): x, y, z = xf((5.2, v, 0.0), F0); LIGHTS.append(((x, y, ZB + 5.4), 520.0, (1.0, 0.60, 0.30), 0.3)); x, y, z = xf((-5.2, v, 0.0), F0); LIGHTS.append(((x, y, ZB + 5.4), 520.0, (1.0, 0.60, 0.30), 0.3))
    x, y, z = xf((0.0, -10.5, 0.0), F0); LIGHTS.append(((x, y, ZB + 3.6), 900.0, (1.0, 0.58, 0.26), 0.4))
for (u, v, h, c) in ((-3.0, -18.4, 1.7, (0.42, 0.34, 0.25)), (-2.0, -18.7, 1.62, (0.30, 0.20, 0.34)), (9.3, 2.0, 1.68, (0.50, 0.44, 0.35))): nm = "robe%.1f" % v; M[nm] = L.mat_flat(nm, c, rough=0.9); x, y, z = xf((u, v, 0.0), F0); figure_at(nm, x, y, ZB, h)
HIDE_ = bpy.data.collections.new("hide_card"); SC.collection.children.link(HIDE_); cg, ng = grass_clumps(HIDE_, 0.42, 0.478, 0.8, 2.3); pts = []
for i in range(1400):
    u, v = rr.choice((-1, 1)) * (7.6 + 2.6 * rr.random()), rr.uniform(-19, 19)
    if rr.random() < 0.4: u, v = rr.uniform(-10, 10), rr.choice((-1, 1)) * (16.6 + 2.8 * rr.random())
    if abs(u) < 3.2 and v < 0: continue
    x, y, z = xf((u, v, 0.0), F0); k = rr.uniform(0.6, 1.9); pts.append(((x, y, ZB - 0.03), (rr.uniform(-0.15, 0.15), rr.uniform(-0.15, 0.15), rr.uniform(0, 6.28)), (k, k, k), rr.randrange(ng)))
L.instancer("grasses", pts, cg, COLL, coll_mode=True); tick("grass")
finish_card(S_ + "dl_hdri/frans_4k.hdr", 200.0, (-0.72, 0.72, -0.245, 0.356), (2818, 1176), [int(v) for v in os.environ.get("BOX", "380,1180,420,900").split(",")], OUTN, SPP_, WHICH, EYE)
