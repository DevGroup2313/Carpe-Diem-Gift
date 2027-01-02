"""temple_card.py -- OUT.npy SAMPLES day|lamps [x0 x1 y0 y1] : the round temple of Vesta on its landing, for the photographed lake shore
(retouch.py), lit by that very place's light (its panorama's HDR, Radkow Lake, Poly Haven, CC0), drawn in the shore frame's own pixels
(4096 by 598; the piece x0 to x1, y0 to y1). `lamps` is the light of its hearth and its braziers alone, for the night. Linear light, with
its own outline (nothing behind it). A reconstruction in spirit only: no measured temple is copied; the sizes are approximate."""
import bpy, bmesh, math, os, random, sys, time
import numpy as np
from mathutils import Vector, Matrix
FORUM = "/home/user/tools/forum"; S = "/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/"
ARGS = sys.argv[sys.argv.index("--") + 1:]; OUTN, SAMP_, WHICH = ARGS[0], int(ARGS[1]), ARGS[2]; BOX = [int(v) for v in ARGS[3:7]] if len(ARGS) > 6 else [1960, 2660, 40, 404]
sys.argv = ["x", "--", "/tmp/none.png", "100", "100", "8", "day"]; os.environ.setdefault("DOORGLOW", "0.5"); os.environ.setdefault("FINETREES", "1")
_src = open(os.path.join(FORUM, "forum2.py"), encoding="utf-8").read(); _kit = _src[:_src.index("# ------------------------------------------------------------------ the scene")]
_kit = _kit.replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = %r" % FORUM); exec(compile(_kit, os.path.join(FORUM, "forum2.py"), "exec"))
_rest = open(os.path.join(FORUM, "forum2_rest.py"), encoding="utf-8").read(); exec(compile(_rest[_rest.index("def card(bm, uvl, shl"):_rest.index("OLIVE = coll_of(")], os.path.join(FORUM, "forum2_rest.py"), "exec"))
exec(open(S + "vreal/card_tail.py").read()); R = random.Random(71); LIGHTS = []; tick("kit")
SC_, X0, X1, TY0, TY1, FRW, FRH = 0.8, -1.25, 0.60, -0.10, 0.17, 4096, 598
# stone: weathered travertine and warm marble, darker where rain runs and dust gathers, with its joints
stone("trav", "white_sandstone_blocks_02", 2.6, (0.96, 0.84, 0.67), rough=0.88, nor=1.3, sat=0.85, val=0.70, course=None, foot=None, bevel=0.03, grime=0.95)
stone("marb", "marble_01", 2.1, (0.98, 0.90, 0.775), rough=0.60, nor=0.7, sat=0.6, val=0.73, course=None, foot=None, bevel=0.02, grime=0.95)
stone("marb_c", "marble_01", 1.4, (0.99, 0.925, 0.815), rough=0.55, nor=0.6, sat=0.5, val=0.78, course=None, foot=None, bevel=0.012, grime=0.9)
def flat(name, col, rough=0.8, em=None):
    M[name] = L.mat_flat(name, col, rough=rough); return M[name]
# fired clay tiles, each its own tone, lichen on some
m, nt, out = L.new_mat("claytile"); b = L.principled(nt, out); tx = L.boxtex(nt, f"{PH}/clay_roof_tiles_diff.jpg" if os.path.exists(f"{PH}/clay_roof_tiles_diff.jpg") else "/home/user/tools/assets/tex/clay_roof_tiles_diff.jpg", L.wpos(nt, 2.2)) if isinstance(PH, str) else L.boxtex(nt, "/home/user/tools/assets/tex/clay_roof_tiles_diff.jpg", L.wpos(nt, 2.2))
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.1; nz.inputs["Detail"].default_value = 6.0; nt.links.new(L.wpos(nt, 1.0), nz.inputs["Vector"]); k_ = L.maprange(nt, nz.outputs["Fac"], 0.32, 0.70, 0.55, 1.25)
cc = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(k_, cc.inputs[0]); nt.links.new(k_, cc.inputs[1]); nt.links.new(k_, cc.inputs[2]); hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.95; hs.inputs["Value"].default_value = 0.95; nt.links.new(tx.outputs[0], hs.inputs["Color"]); warm_ = L.mix_rgb(nt, hs.outputs[0], (1.0, 0.70, 0.50, 1.0))
nt.links.new(L.mix_rgb(nt, warm_, cc.outputs[0]), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.88; M["claytile"] = m
flat("bronze_", (0.10, 0.085, 0.05), 0.45); flat("dark_", (0.012, 0.010, 0.009), 0.9); flat("wood_", (0.060, 0.034, 0.018), 0.7)
EYE_H = 1.08; YQ = EYE_H / 0.00988; XT = -0.26 * (YQ + 15.0); YT = YQ + 15.0; ZQ = 1.55; QW = 17.0      # the landing's front stands on the shore's own line
# ---- the landing: a wall of coursed travertine with a marble coping, steps into the water, two bases with braziers
box("trav", XT - QW, XT + QW, YQ, YQ + 2.0, -1.5, ZQ); box("marb", XT - QW - 0.25, XT + QW + 0.25, YQ - 0.25, YQ + 1.6, ZQ, ZQ + 0.24); box("trav", XT - QW, XT + QW, YQ + 1.9, YT + 11.0, -1.0, ZQ + 0.02)
for k in range(9): box("marb", XT - 5.2, XT + 5.2, YQ - 0.25 - 0.55 * (k + 1), YQ - 0.2, -1.2, ZQ + 0.24 - k * (ZQ + 0.6) / 9.0)
for s_ in (-1, 1):
    x_ = XT + s_ * 5.75; box("trav", x_ - 0.55, x_ + 0.55, YQ - 5.3, YQ + 0.6, -1.2, ZQ + 0.55); box("marb", x_ - 0.66, x_ + 0.66, YQ - 5.42, YQ + 0.7, ZQ + 0.55, ZQ + 0.74)
    for xx in (x_, XT + s_ * (QW - 0.9)):
        yb = YQ - 4.6 if xx == x_ else YQ + 0.8; zb = ZQ + 0.74 if xx == x_ else ZQ + 0.24
        lathe("marb_c", xx, yb, [(0.42, 0), (0.42, 0.12), (0.34, 0.2), (0.28, 0.9), (0.36, 1.0), (0.36, 1.1)], segs=24, z0=zb); lathe("bronze_", xx, yb, [(0.10, 1.1), (0.16, 1.25), (0.44, 1.5), (0.47, 1.56), (0.40, 1.54), (0.0, 1.42)], segs=24, z0=zb)
# ---- the temple: eighteen Corinthian columns round a round cella, on a stepped podium
RC, NC, D, H, PODH = 6.7, 18, 0.72, 7.4, 2.3
lathe("trav", XT, YT, [(8.65, -2.0), (8.65, 0.28), (8.45, 0.42), (8.30, 0.50), (8.30, PODH - 0.42), (8.44, PODH - 0.30), (8.58, PODH - 0.16), (8.58, PODH)], segs=96, z0=ZQ)
for k in range(9): t = k / 9.0; w = 2.9 - 0.08 * k; box("marb", XT - w, XT + w, YT - 8.4 - 2.9 + 2.9 * t, YT - 7.6, ZQ, ZQ + PODH * (k + 1) / 9.0)
for s_ in (-1, 1): box("trav", XT + s_ * 3.25 - 0.33, XT + s_ * 3.25 + 0.33, YT - 11.5, YT - 8.0, ZQ, ZQ + PODH * 0.72)
ct = column_tpl(D, H, "cor", "marb_c")
for k in range(NC): an = -math.pi / 2 + 2 * math.pi * (k + 0.5) / NC; place(ct, XT + RC * math.cos(an), YT + RC * math.sin(an), ZQ + PODH, an)
ZE = ZQ + PODH + H; lathe("marb", XT, YT, [(RC - 0.5 + o, z) for (o, z) in entab_prof(D)], segs=144, z0=ZE, cap=False); lathe("marb", XT, YT, [(RC - 0.55, 0.0), (RC - 0.55, 2.58 * D)], segs=96, z0=ZE, cap=False)
for k in range(NC * 2):                                                    # garlands and rosettes along the frieze
    an = 2 * math.pi * k / (NC * 2); cx, cy = XT + (RC - 0.14 + 0.20) * math.cos(an), YT + (RC - 0.14 + 0.20) * math.sin(an)
    if k % 2: blob("marb_c", (cx, cy, ZE + 1.05), (0.16, 0.16, 0.16), sub=1)
    for j in range(5):
        aj = an + (j - 2) * 0.030; dz = 0.20 - 0.05 * (4 - (j - 2) ** 2) * 1.1
        blob("marb_c", (XT + (RC + 0.07) * math.cos(aj), YT + (RC + 0.07) * math.sin(aj), ZE + 1.0 + dz), (0.11, 0.11, 0.09), sub=1)
FIRE = WHICH in ("hearth", "braziers")
def arcwall(mat, ri, ro, z0, z1, a0, a1, n=72):
    bm = bm_of(mat); prev = None
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n; c, s__ = math.cos(a), math.sin(a); q = [bm.verts.new((XT + r * c, YT + r * s__, z)) for r, z in ((ri, z0), (ro, z0), (ro, z1), (ri, z1))]
        if prev: [bm.faces.new((prev[j], prev[(j + 1) % 4], q[(j + 1) % 4], q[j])) for j in range(4)]
        else: bm.faces.new(q)
        prev = q
    bm.faces.new(prev[::-1])
if FIRE:
    dg = math.asin(1.2 / 4.9); arcwall("marb", 4.62, 4.9, ZQ + PODH, ZQ + PODH + H, -math.pi / 2 + dg, 1.5 * math.pi - dg); arcwall("marb", 4.62, 4.9, ZQ + PODH + 4.7, ZQ + PODH + H, -math.pi / 2 - dg, -math.pi / 2 + dg, 12); arcwall("marb", 4.9, 5.06, ZQ + PODH, ZQ + PODH + 0.75, -math.pi / 2 + dg + 0.09, 1.5 * math.pi - dg - 0.09)
    lathe("marb_c", XT - 0.55, YT + 0.2, [(0.0, 0.0), (1.05, 0.0), (1.05, 0.18), (0.80, 0.24), (0.76, 0.92), (0.90, 1.02), (0.90, 1.14), (0.62, 1.16), (0.0, 1.06)], segs=40, z0=ZQ + PODH)       # the round hearth
else:
    lathe("marb", XT, YT, [(4.9, 0.0), (4.9, H)], segs=96, z0=ZQ + PODH, cap=False); lathe("marb", XT, YT, [(4.98, 0), (5.06, 0.1), (5.06, 0.7), (4.96, 0.82)], segs=96, z0=ZQ + PODH, cap=False)
dw, dh = 1.2, 4.7
if not FIRE: box("dark_", XT - dw, XT + dw, YT - 5.0, YT - 4.55, ZQ + PODH, ZQ + PODH + dh)
box("marb_c", XT - dw - 0.4, XT + dw + 0.4, YT - 5.2, YT - 4.9, ZQ + PODH + dh, ZQ + PODH + dh + 0.5)
for s in (-1, 1): box("marb_c", XT + s * (dw + 0.18) - 0.2, XT + s * (dw + 0.18) + 0.2, YT - 5.16, YT - 4.9, ZQ + PODH, ZQ + PODH + dh)
for s in (-1, 1):                                                          # its bronze-bound doors, standing open
    box("wood_", XT + s * (dw - 0.02) - 0.04, XT + s * (dw - 0.02) + 0.04, YT - 6.1, YT - 5.0, ZQ + PODH, ZQ + PODH + dh - 0.1)
ZR = ZE + 2.58 * D; RP = [(RC + 0.82, 0.0), (RC * 0.82, 0.98), (RC * 0.55, 2.12), (RC * 0.25, 3.10), (0.5, 3.66)]
lathe("claytile", XT, YT, RP + [(0.0, 3.72)], segs=144, z0=ZR)
_bt = bm_of("claytile"); NR = 84                                              # the cover tiles in rows up the roof, course over course
for k in range(NR):
    an = 2 * math.pi * k / NR; ca, sa = math.cos(an), math.sin(an); N_ = 22
    for j in range(N_):
        u0, u1 = j / N_, (j + 1) / N_; 
        def rz(u): i = min(3, int(u * 4)); f = u * 4 - i; return RP[i][0] + (RP[i + 1][0] - RP[i][0]) * f, RP[i][1] + (RP[i + 1][1] - RP[i][1]) * f
        r0, z0 = rz(u0); r1, z1 = rz(u1); hw0, hw1 = min(0.13, 2 * math.pi * r0 / NR * 0.36), min(0.115, 2 * math.pi * r1 / NR * 0.33); jz = R.uniform(-0.012, 0.018)
        if r1 < 0.9 and k % 2: continue
        def P(r, z, s, h): return _bt.verts.new((XT + r * ca - s * sa, YT + r * sa + s * ca, ZR + z + h))
        pr = ((-1.0, 0.005), (-0.62, 0.075), (0.0, 0.105), (0.62, 0.075), (1.0, 0.005)); A_ = [P(r0, z0, s * hw0, h + 0.035 + jz) for s, h in pr]; B_ = [P(r1, z1, s * hw1, h + jz) for s, h in pr]
        for q in range(4): f = _bt.faces.new((A_[q], A_[q + 1], B_[q + 1], B_[q])); f.smooth = True
        _bt.faces.new(A_[::-1])
    r0, z0 = RP[0]; blob("claytile", (XT + (r0 + 0.02) * ca, YT + (r0 + 0.02) * sa, ZR + z0 + 0.13), (0.10, 0.10, 0.17), sub=1)      # the eaves' tile ends
lathe("bronze_", XT, YT, [(0.55, 0.0), (0.42, 0.25), (0.16, 0.55), (0.14, 0.9), (0.30, 1.15), (0.34, 1.4), (0.16, 1.75), (0.05, 2.1), (0.0, 2.15)], segs=24, z0=ZR + 3.6)
tick("temple")
# ---- what grows at the landing's feet and ends, so it sits in its bank (scanned shrubs and grass, Poly Haven, CC0)
def tint(objs, hue, sat, val):
    seen = set()
    for o in objs:
        for ms in o.material_slots:
            if not ms.material or ms.material.name in seen: continue
            seen.add(ms.material.name); t = ms.material.node_tree
            for n_ in [n_ for n_ in t.nodes if n_.type == "TEX_IMAGE" and n_.image and "_diff" in n_.image.filepath and "alpha" not in n_.image.filepath]:
                h_ = t.nodes.new("ShaderNodeHueSaturation"); h_.inputs["Hue"].default_value, h_.inputs["Saturation"].default_value, h_.inputs["Value"].default_value = hue, sat, val
                tos = [l.to_socket for l in n_.outputs["Color"].links]; t.links.new(n_.outputs["Color"], h_.inputs["Color"]); [t.links.new(h_.outputs["Color"], q) for q in tos]
HIDE_ = bpy.data.collections.new("hide_card"); SC.collection.children.link(HIDE_)
def sized(objs, target):
    for o in objs: k = target / max(0.01, o.dimensions.z); o.data.transform(Matrix.Scale(k, 4)); o.data.update()
    return objs
try:
    import glob
    def names(model):
        with bpy.data.libraries.load(os.path.join(L.MODELS, model, model + ".blend"), link=False) as (src, dst): return list(src.objects)
    sn = [n for n in names("shrub_02") if "LOD0" in n or "LOD" not in n][:4]; gn = ["grass_medium_01_tall_a_LOD1", "grass_medium_01_tall_b_LOD1", "grass_medium_01_mid_a_LOD1", "grass_medium_01_mid_b_LOD1"]
    bpy.context.view_layer.update(); sh = L.load_model("shrub_02", sn, HIDE_); bpy.context.view_layer.update(); sh = sized([o for o in sh if o.type == "MESH"], 1.3); tint(sh, 0.545, 1.1, 1.5); c_sh = coll_of("src_shrub_c", sh)
    gr = L.load_model("grass_medium_01", gn, HIDE_); bpy.context.view_layer.update(); gr = sized([o for o in gr if o.type == "MESH"], 0.34); tint(gr, 0.488, 1.05, 2.5); c_gr = coll_of("src_grass_c", gr); pts = []
    def put(x, y, z, k): pts.append(((x, y, z), (R.uniform(-0.1, 0.1), R.uniform(-0.1, 0.1), R.uniform(0, 6.28)), (k * R.uniform(0.85, 1.15), k * R.uniform(0.85, 1.15), k), R.randrange(4)))
    for i in range(54): s_ = -1 if i % 2 else 1; put(XT + s_ * (QW + R.uniform(-0.2, 9.0)), YQ + R.uniform(0.4, 8.0), R.uniform(0.0, 0.5), R.uniform(0.7, 1.9))
    for i in range(24): a = R.uniform(0.15, math.pi - 0.15); rr = R.uniform(9.8, 13.5); put(XT + rr * math.cos(a) * 1.15, YT + rr * math.sin(a), ZQ, R.uniform(0.8, 1.6))
    pts = [(p[0], p[1], p[2], p[3] % max(1, len(sh))) for p in pts]; L.instancer("shrubs", pts, c_sh, COLL, coll_mode=True); pts = []
    for i in range(1500):
        k = R.random()
        if k < 0.5: x, y, z = XT + R.choice((-1, 1)) * (6.6 + (QW - 6.6) * R.random()), YQ + 1.65 + abs(R.gauss(0, 1.5)), ZQ + 0.02
        elif k < 0.75: a = R.uniform(0, 6.28); rr = 8.8 + abs(R.gauss(0, 0.6)); x, y, z = XT + rr * math.cos(a), YT + rr * math.sin(a), ZQ + 0.02
        else: x, y, z = XT + R.choice((-1, 1)) * (QW + R.uniform(0, 8)), YQ + R.uniform(-0.2, 5), 0.02
        if abs(x - XT) < 3.6 and y < YT - 7.5: continue
        put(x, y, z, R.uniform(0.5, 1.5))
    pts = [(p[0], p[1], p[2], p[3] % max(1, len(gr))) for p in pts]; L.instancer("grasses", pts, c_gr, COLL, coll_mode=True); print("PLANTS", len(sh), "shrub models", len(gr), "grass models")
except Exception as e:
    import traceback; traceback.print_exc(); print("PLANTS LEFT OUT")
tick("plants")
for (x_, y_, h_, c_) in ((XT - 7.9, YQ + 1.1, 1.66, (0.42, 0.34, 0.26)), (XT - 7.1, YQ + 1.4, 1.58, (0.30, 0.20, 0.34)), (XT + 2.2, YQ + 2.4, 1.7, (0.55, 0.50, 0.42)), (XT + 10.5, YQ + 1.2, 1.62, (0.34, 0.16, 0.12))):        # a few people, for its size
    nm = "robe_%.1f" % x_; flat(nm, c_, 0.9); figure_at(nm, x_, y_, ZQ + 0.24 if y_ < YQ + 1.6 else ZQ + 0.02, h_)
# ---- the night's fires: the hearth within, the braziers
def flame_mat(nm, lo, hi, z0, z1):
    """white-gold where it burns, orange at its tongue"""
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], sp.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = z0, z1; nt.links.new(sp.outputs[2], mr.inputs[0]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*lo, 1); mx.inputs[7].default_value = (*hi, 1); nt.links.new(mx.outputs[2], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); M[nm] = m
def flame(nm, x, y, z, w, h, lean=0.0):
    """three tongues of one fire"""
    flame_mat(nm, (9.0, 5.2, 1.9), (4.4, 1.15, 0.18), z, z + h); bm = bm_of(nm)
    for dx, kw, kh in ((0.0, 1.0, 1.0), (-0.55, 0.62, 0.62), (0.5, 0.66, 0.74)):
        P_ = [(0.0, 0.0), (0.72, 0.06), (1.0, 0.22), (0.80, 0.45), (0.44, 0.70), (0.14, 0.92), (0.0, 1.0)]; rg = []
        for r_, t_ in P_: cx = x + dx * w * 0.6 + lean * t_ * t_ * h + 0.10 * w * math.sin(t_ * 7 + dx * 5); rg.append([bm.verts.new((cx + r_ * w * 0.5 * kw * math.cos(a_ * 0.5236), y + r_ * w * 0.5 * kw * math.sin(a_ * 0.5236), z + t_ * h * kh)) for a_ in range(12)])
        for a in range(len(rg) - 1): [bm.faces.new((rg[a][q], rg[a][(q + 1) % 12], rg[a + 1][(q + 1) % 12], rg[a + 1][q])) for q in range(12)]
FL_ = []
if WHICH == "hearth":                                                       # one fire, on its hearth within; nothing else shines in the house
    zf = ZQ + PODH + 1.12; flame("flame_h", XT - 0.55, YT + 0.2, zf, 0.85, 1.25, 0.05); FL_.append("flame_h"); LIGHTS.append(((XT - 0.55, YT + 0.1, zf + 0.75), 2600.0, (1.0, 0.47, 0.165), 0.30))
elif WHICH == "braziers":                                                   # two small fires by the water
    for k_, s_ in enumerate((-1, 1)): xx, yb, zb = XT + s_ * 5.75, YQ - 4.6, ZQ + 0.74; flame("flame_%d" % k_, xx, yb, zb + 1.46, 0.50, 0.95 + 0.12 * k_, 0.05 * s_); FL_.append("flame_%d" % k_); LIGHTS.append(((xx, yb, zb + 2.0), 260.0 + 40 * k_, (1.0, 0.46, 0.155), 0.16))
for mat, bm in BMS.items():
    me = bpy.data.meshes.new(mat); bm.to_mesh(me); bm.free(); me.materials.append(M[mat]); ob = bpy.data.objects.new(mat, me); COLL.objects.link(ob)
    if mat.startswith("flame_"): ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False
BMS.clear(); tick("meshes")
# nothing below the water's face is drawn: the water is the card's own
wm = bpy.data.meshes.new("waterhold"); wm.from_pydata([(-400, -50, 0), (400, -50, 0), (400, 900, 0), (-400, 900, 0)], [], [(0, 1, 2, 3)]); wo = bpy.data.objects.new("waterhold", wm); COLL.objects.link(wo); wo.is_holdout = True; wm.materials.append(L.mat_flat("wh", (0.02, 0.03, 0.03)))
# ---- the light: the lake's own (its sun at azimuth 216, 38 degrees up; the eye faces 324.6)
world = bpy.data.worlds.new("w"); SC.world = world; world.use_nodes = True; wn = world.node_tree; wn.nodes.clear(); wout = wn.nodes.new("ShaderNodeOutputWorld"); bg = wn.nodes.new("ShaderNodeBackground"); wn.links.new(bg.outputs[0], wout.inputs[0])
if WHICH == "day":
    tc = wn.nodes.new("ShaderNodeTexCoord"); mp = wn.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, -math.radians(324.6 - 90.0)); wn.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    tx = wn.nodes.new("ShaderNodeTexEnvironment"); tx.image = bpy.data.images.load(S + "dl_hdri/radkow_4k.hdr"); wn.links.new(mp.outputs[0], tx.inputs["Vector"]); wn.links.new(tx.outputs["Color"], bg.inputs[0]); bg.inputs[1].default_value = 1.0
else: bg.inputs[0].default_value = (0, 0, 0, 1)
for i, (p, e, c, sz) in enumerate(LIGHTS): lt = bpy.data.lights.new("l%d" % i, "POINT"); lt.energy = e; lt.color = c; lt.shadow_soft_size = sz; lo = bpy.data.objects.new("l%d" % i, lt); COLL.objects.link(lo); lo.location = p
cam = bpy.data.cameras.new("cam"); cam.clip_start = 0.5; cam.clip_end = 3000; co = bpy.data.objects.new("cam", cam); COLL.objects.link(co); SC.camera = co; co.location = (0, 0, EYE_H); co.rotation_euler = (math.radians(90), 0, 0)
cam.sensor_fit = "HORIZONTAL"; cam.angle = 2 * math.atan((X1 - X0) / 2 / SC_); cam.shift_x = ((X0 + X1) / 2) / (X1 - X0); cam.shift_y = ((TY0 + TY1) / 2) / (X1 - X0)
SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = FRW, FRH, 100; SC.render.use_border = SC.render.use_crop_to_border = True
SC.render.border_min_x, SC.render.border_max_x, SC.render.border_min_y, SC.render.border_max_y = BOX[0] / FRW, BOX[1] / FRW, 1 - BOX[3] / FRH, 1 - BOX[2] / FRH
SC.render.engine = "CYCLES"; cy = SC.cycles; cy.device = "CPU"; cy.samples = SAMP_; cy.filter_width = 1.15; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.015; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 8.0
SC.render.film_transparent = True; SC.view_settings.view_transform = "Raw"; SC.render.image_settings.file_format = "OPEN_EXR"; SC.render.image_settings.color_mode = "RGBA"; SC.render.image_settings.color_depth = "16"; SC.render.threads_mode = "FIXED"; SC.render.threads = int(os.environ.get("THREADS", "4"))
SC.render.filepath = OUTN[:-4] + ".exr"; tick("render"); bpy.ops.render.render(write_still=True); tick("rendered")
im = bpy.data.images.load(OUTN[:-4] + ".exr"); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; np.save(OUTN, a.astype(np.float16)); os.remove(OUTN[:-4] + ".exr"); print("SAVED", a.shape, "brightest", a[..., :3].max())
