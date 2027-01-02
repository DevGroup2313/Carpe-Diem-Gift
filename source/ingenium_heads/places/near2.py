"""near2.py -- OUTDIR PASS MODE [N] : the near part of Vesta's card, second design (2 January 2027). The owner's words: "These 3D
instruments do not look like they belong or cohesive to the 3D landscapes ... I want the sand to look realistic and lifelike as well as the
hourglass itself in both gold and silver ... I want the animations and transitions to also be realistic and lifelike".
A glass cannot turn over in the air, so the approved hourglass (its plates, its fluted columns, its blown glass) hangs in a ring that rolls
in a cradle standing on the parapet; lit by the lake's own sky and sun, in their true direction. Its sand has grains of its own.
PASS day | fire (the night's own fire, alone).  MODE test | slab | base | rest | states N | full | turn N | mask N | metal N"""
import json, math, os, random, sys, time
S = "/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/"
sys.path.insert(0, "/home/user/ingenium-mac-mini/source/ingenium_heads/previews")
args = sys.argv[sys.argv.index("--") + 1:]; out, PASS, mode = args[0], args[1], args[2]; N = int(args[3]) if len(args) > 3 else 16; samples = int(os.environ.get("SPP", "96")); KRES = float(os.environ.get("KRES", "2")); SILVER = os.environ.get("ING_METAL") == "silver"; look = "day"
if not SILVER: os.environ["ING_METAL"] = "gold"
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise as mn
from bpy_extras.object_utils import world_to_camera_view
import ing_common as I
C = I.C; os.makedirs(out, exist_ok=True); T00 = time.time(); R_ = random.Random(5)
# ---------------------------------------------------------------- the glass's profile: a smooth curve through its points
def catmull(pts, n=12):
    P = [pts[0]] + list(pts) + [pts[-1]]; outp = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = [np.array(P[j], float) for j in (i - 1, i, i + 1, i + 2)]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            outp.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    outp.append(tuple(pts[-1])); return outp
Z0, ZN, Z1 = 0.12, 0.705, 1.29                     # the glass's bottom end, its neck, its top end
HALF = [(0.115, 0.12), (0.200, 0.134), (0.262, 0.172), (0.297, 0.232), (0.311, 0.305), (0.307, 0.375), (0.286, 0.445), (0.244, 0.515),
        (0.182, 0.580), (0.115, 0.636), (0.062, 0.675), (0.036, 0.696), (0.028, 0.705)]
low = catmull(HALF, 10); up = [(r, 2 * ZN - z) for r, z in reversed(low[:-1])]
PROF = low + up                                      # from the bottom end, round the lower bulb, the neck, the upper bulb, to the top end
WALL = 0.011
zs_ = np.array([p[1] for p in low]); rs_ = np.array([p[0] for p in low])
def R(z):
    z = np.asarray(z, float); zz = np.where(z <= ZN, z, 2 * ZN - z)
    return np.interp(zz, zs_, rs_)
def Ri(z): return np.maximum(R(z) - WALL - 0.004, 0.0)   # inside the glass, with a hair's gap so the sand never touches the glass's own surface

# ---------------------------------------------------------------- the sand's shapes, from its volume
TAN_T = math.tan(math.radians(30.0))   # the funnel over the neck: an inverted cone, a little under sand's angle of rest
Z_INIT = 1.00                            # the level when the glass is turned
TAN_B = math.tan(math.radians(32.0))   # the cone below: sand's angle of rest
ZNT, ZFL = ZN + 0.010, Z0 + 0.008        # the top of the neck (where the top sand drains), the floor of the lower bulb
rr = np.linspace(0, 0.33, 700)[:, None]; zz = np.linspace(Z0, Z1, 1300)[None, :]; DR, DZ = rr[1, 0] - rr[0, 0], zz[0, 1] - zz[0, 0]
INSIDE = rr < Ri(zz)
def top_surface(za, r):
    """the top sand's surface as sand drains: an inverted cone whose point stands over the neck and sinks, never above the first level;
    early it is a small funnel in a level surface, then it reaches the glass, then the whole cone sinks"""
    return np.minimum(Z_INIT, za + r * TAN_T)
def vol_top(za):
    zs = top_surface(za, rr); m = INSIDE & (zz < zs) & (zz > ZNT); return float((2 * np.pi * rr * m).sum() * DR * DZ)
def vol_bot(za):
    m = INSIDE & (zz < za - rr * TAN_B) & (zz > ZFL) & (zz < ZN); return float((2 * np.pi * rr * m).sum() * DR * DZ)
V0 = vol_top(Z_INIT)
def solve(fn, target, lo, hi):
    for _ in range(50):
        mid = (lo + hi) / 2
        if fn(mid) < target: lo = mid
        else: hi = mid
    return (lo + hi) / 2
def state_of(f):
    vt = V0 * (1 - f); vb = V0 * f
    zt = solve(vol_top, vt, ZNT - 0.34 * TAN_T, Z_INIT) if vt > 1e-7 else None
    za = solve(vol_bot, vb, ZFL, ZN + 0.2) if vb > 1e-7 else None
    return zt, za

# ---------------------------------------------------------------- the materials, each with its wear
C.reset(); I._F.clear(); s = bpy.context.scene
def nmat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], o.inputs[0]); return m, nt, b
def nd(nt, kind, **k):
    n = nt.nodes.new(kind)
    for a, v in k.items(): n.inputs[a].default_value = v
    return n
def mrng(nt, src, a, b, c, d): n = nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = a, b, c, d; nt.links.new(src, n.inputs[0]); return n.outputs[0]
def mixc(nt, f, a, b, mode="MIX"):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = mode
    for k, v in ((0, f), (6, a), (7, b)):
        if hasattr(v, "node"): nt.links.new(v, m.inputs[k])
        else: m.inputs[k].default_value = v if k == 0 else (*v, 1.0)
    return m.outputs[2]
def mth(nt, op, a, b=0.0):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for k, v in enumerate((a, b)):
        if hasattr(v, "node"): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n.outputs[0]
def old_metal(name, bright, mid, dark, r0, r1):
    """old gold (or silver): bright where hands and cloths have rubbed it, dull and brown where they never reach; fine scratches, a few dents"""
    m, nt, b = nmat(name); tc = nt.nodes.new("ShaderNodeTexCoord"); ob = tc.outputs["Object"]; b.inputs["Metallic"].default_value = 1.0
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 0.075; n1 = nd(nt, "ShaderNodeTexNoise", Scale=9.0, Detail=8.0, Roughness=0.62); nt.links.new(ob, n1.inputs["Vector"]); n2 = nd(nt, "ShaderNodeTexNoise", Scale=60.0, Detail=5.0, Roughness=0.6); nt.links.new(ob, n2.inputs["Vector"])
    cav = mth(nt, "ADD", ao.outputs["AO"], mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", n1.outputs["Fac"], 0.5), 0.55)); worn = mrng(nt, cav, 0.36, 0.86, 0.0, 1.0)
    c = mixc(nt, worn, dark, mixc(nt, mrng(nt, n1.outputs["Fac"], 0.34, 0.66, 0.0, 1.0), mid, bright)); nt.links.new(c, b.inputs["Base Color"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3.0, 3.0, 55.0); nt.links.new(ob, mp.inputs[0]); sc = nd(nt, "ShaderNodeTexNoise", Scale=7.0, Detail=6.0, Roughness=0.7); nt.links.new(mp.outputs[0], sc.inputs["Vector"])
    ro = mth(nt, "ADD", mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", 1.0, worn), 0.26), mth(nt, "ADD", r0, mth(nt, "MULTIPLY", mth(nt, "ADD", mth(nt, "MULTIPLY", n2.outputs["Fac"], 0.5), mth(nt, "MULTIPLY", sc.outputs["Fac"], 0.5)), r1 - r0))); nt.links.new(ro, b.inputs["Roughness"])
    bp = nd(nt, "ShaderNodeBump", Strength=0.16, Distance=0.004); nt.links.new(mth(nt, "ADD", mth(nt, "MULTIPLY", n1.outputs["Fac"], 1.4), mth(nt, "ADD", mth(nt, "MULTIPLY", sc.outputs["Fac"], 0.35), mth(nt, "MULTIPLY", n2.outputs["Fac"], 0.25))), bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m
GOLD = old_metal("old_metal", (0.950, 0.620, 0.255), (0.74, 0.430, 0.150), (0.105, 0.052, 0.022), 0.14, 0.34) if not SILVER else old_metal("old_metal", (0.84, 0.835, 0.82), (0.62, 0.62, 0.625), (0.070, 0.066, 0.070), 0.14, 0.34)
def blown_glass():
    m, nt, b = nmat("glass_blown"); tc = nt.nodes.new("ShaderNodeTexCoord"); b.inputs["Base Color"].default_value = (0.965, 0.99, 0.975, 1); b.inputs["Roughness"].default_value = 0.0; b.inputs["IOR"].default_value = 1.48; b.inputs["Transmission Weight"].default_value = 1.0
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 0.45); nt.links.new(tc.outputs["Object"], mp.inputs[0]); n = nd(nt, "ShaderNodeTexNoise", Scale=4.2, Detail=2.0, Roughness=0.4); nt.links.new(mp.outputs[0], n.inputs["Vector"]); bp = nd(nt, "ShaderNodeBump", Strength=0.10, Distance=0.02); nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m
def old_stone():
    """travertine that has stood by a lake: cream and grey, pitted, darker where rain lies, lichen in rings, moss in its joint"""
    m, nt, b = nmat("old_stone"); tc = nt.nodes.new("ShaderNodeTexCoord"); ob = tc.outputs["Object"]; T = "/home/user/tools/assets/tex/"
    def bx(f, sc, nc=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(T + f, check_existing=True); t.projection = "BOX"; t.projection_blend = 0.25
        if nc: t.image.colorspace_settings.name = "Non-Color"
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sc,) * 3; nt.links.new(ob, mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    d = bx("marble_01_diff.jpg", 0.62); hs = nd(nt, "ShaderNodeHueSaturation", Saturation=0.60, Value=0.56); nt.links.new(d, hs.inputs["Color"]); rk = bx("rock_face_03_diff.jpg", 0.85); h2 = nd(nt, "ShaderNodeHueSaturation", Saturation=0.35, Value=1.15); nt.links.new(rk, h2.inputs["Color"])
    n1 = nd(nt, "ShaderNodeTexNoise", Scale=1.7, Detail=9.0, Roughness=0.62); nt.links.new(ob, n1.inputs["Vector"]); n2 = nd(nt, "ShaderNodeTexNoise", Scale=9.0, Detail=8.0, Roughness=0.68); nt.links.new(ob, n2.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.5, 2.6, 2.6); nt.links.new(ob, mp.inputs[0]); ve = nd(nt, "ShaderNodeTexNoise", Scale=3.4, Detail=7.0, Roughness=0.6, Distortion=0.7); nt.links.new(mp.outputs[0], ve.inputs["Vector"])
    c = mixc(nt, 1.0, hs.outputs[0], (0.98, 0.83, 0.63), "MULTIPLY"); c = mixc(nt, mrng(nt, ve.outputs["Fac"], 0.40, 0.62, 0.0, 0.60), c, (0.34, 0.245, 0.155)); c = mixc(nt, mrng(nt, n1.outputs["Fac"], 0.47, 0.70, 0.0, 0.62), c, mixc(nt, 1.0, h2.outputs[0], (0.46, 0.43, 0.38), "MULTIPLY"))
    vo = nd(nt, "ShaderNodeTexVoronoi", Scale=2.3); nt.links.new(ob, vo.inputs["Vector"]); ring = mth(nt, "MULTIPLY", mrng(nt, vo.outputs["Distance"], 0.17, 0.10, 0.0, 1.0), mrng(nt, n2.outputs["Fac"], 0.46, 0.60, 0.0, 1.0)); c = mixc(nt, mth(nt, "MULTIPLY", ring, 0.62), c, (0.43, 0.42, 0.33))
    pv = nd(nt, "ShaderNodeTexVoronoi", Scale=26.0); nt.links.new(ob, pv.inputs["Vector"]); pit = mth(nt, "MULTIPLY", mrng(nt, pv.outputs["Distance"], 0.30, 0.12, 0.0, 1.0), mrng(nt, ve.outputs["Fac"], 0.50, 0.58, 0.0, 1.0)); c = mixc(nt, mth(nt, "MULTIPLY", pit, 0.8), c, (0.085, 0.062, 0.042))
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "moss"; mo = mrng(nt, mth(nt, "ADD", at.outputs["Fac"], mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", n2.outputs["Fac"], 0.5), 1.3)), 0.45, 0.70, 0.0, 1.0); c = mixc(nt, mo, c, mixc(nt, mrng(nt, n2.outputs["Fac"], 0.35, 0.65, 0.0, 1.0), (0.030, 0.040, 0.010), (0.110, 0.125, 0.030)))
    nt.links.new(c, b.inputs["Base Color"]); nt.links.new(mth(nt, "ADD", 0.62, mth(nt, "MULTIPLY", n2.outputs["Fac"], 0.28)), b.inputs["Roughness"])
    bp = nd(nt, "ShaderNodeBump", Strength=0.75, Distance=0.016); nt.links.new(mth(nt, "ADD", mth(nt, "MULTIPLY", n2.outputs["Fac"], 1.0), mth(nt, "ADD", mth(nt, "MULTIPLY", pit, -1.6), mth(nt, "MULTIPLY", mo, 0.9))), bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m
gold_frame = GOLD
# ---------------------------------------------------------------- the hourglass: two like plates, three fluted columns, the blown glass
def plate(nm, z0, up=True):
    pr = [(0, 0), (0.492, 0), (0.505, 0.004), (0.514, 0.016), (0.512, 0.028), (0.500, 0.036), (0.494, 0.040), (0.494, 0.052), (0.486, 0.056), (0.474, 0.058), (0.462, 0.064), (0.452, 0.076), (0.446, 0.080), (0.430, 0.0815), (0.424, 0.0775), (0.400, 0.0775), (0.394, 0.0815), (0.235, 0.0835), (0.228, 0.0795), (0.212, 0.0795), (0.206, 0.0845), (0.0, 0.086)]
    return C.lathe(nm, [(r, z0 + z) for r, z in pr] if up else [(r, z0 - z) for r, z in reversed(pr)], 192, gold_frame)
plate("base", 0.0, True); plate("cap", 1.405, False); I.rope("rope", 0.510, 0.0155, gold_frame, z=0.019); I.rope("rope2", 0.510, 0.0155, gold_frame, z=1.405 - 0.019)
def old_enamel():
    m, nt, b = nmat("old_enamel"); tc = nt.nodes.new("ShaderNodeTexCoord"); n = nd(nt, "ShaderNodeTexNoise", Scale=38.0, Detail=5.0, Roughness=0.6); nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(mixc(nt, mrng(nt, n.outputs["Fac"], 0.40, 0.66, 0.0, 1.0), (0.052, 0.020, 0.098), (0.094, 0.042, 0.158)), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.24; b.inputs["Coat Weight"].default_value = 0.8; b.inputs["Coat Roughness"].default_value = 0.10; return m
EN = old_enamel(); C.torus("band", 0.489, 0.0095, EN, loc=(0, 0, 0.046), major=192, minor=16); C.torus("band2", 0.489, 0.0095, EN, loc=(0, 0, 1.405 - 0.046), major=192, minor=16)
for nm, zc, sg in (("collar", 0.084, 1), ("collar2", 1.321, -1)):
    q = [(0.100, 0), (0.160, 0), (0.160, 0.010), (0.148, 0.016), (0.143, 0.024), (0.143, 0.040), (0.150, 0.046), (0.146, 0.054), (0.130, 0.058), (0.100, 0.058)]; C.lathe(nm, [(r, zc + sg * z) for r, z in (q if sg > 0 else q[::-1])], 128, gold_frame)
I.engraved_star("star", 0.15, look, loc=(0, 0, 1.405), plate_r=0.19, into=[s.objects["cap"]])
def column(nm):
    """a small column, alike at both ends (the glass is turned over): a base of two rolls and a hollow, a fluted shaft with its swell, leaves at its head"""
    z0, z1 = 0.084, 1.321; L_ = z1 - z0; half = [(0.052, 0.0), (0.052, 0.018), (0.047, 0.021), (0.0505, 0.030), (0.047, 0.040), (0.0385, 0.046), (0.037, 0.052), (0.043, 0.060), (0.0395, 0.069), (0.0315, 0.073), (0.030, 0.082), (0.0345, 0.100), (0.0335, 0.112), (0.0285, 0.120)]
    a = [(0.0, z0)] + [(r, z0 + z) for r, z in half] + [(0.0, z0 + 0.120)]; o1 = C.lathe(nm + "a", a, 64, gold_frame); o2 = C.lathe(nm + "b", [(r, z0 + z1 - z) for r, z in reversed(a)], 64, gold_frame)
    bm = bmesh.new(); rings = []; NZ, NA, FL = 40, 120, 12
    for i in range(NZ + 1):
        u = i / NZ; z = z0 + 0.118 + (L_ - 0.236) * u; e = min(u, 1 - u); r0 = 0.0262 * (1.0 + 0.10 * math.sin(math.pi * u)); dep = 0.20 * min(1.0, e / 0.035); rg = []
        for k in range(NA): th = 2 * math.pi * k / NA; f = abs(math.sin(FL * th / 2)) ** 0.75; r = r0 * (1 - dep * f); rg.append(bm.verts.new((r * math.cos(th), r * math.sin(th), z)))
        rings.append(rg)
    for i in range(NZ):
        for k in range(NA): f = bm.faces.new((rings[i][k], rings[i][(k + 1) % NA], rings[i + 1][(k + 1) % NA], rings[i + 1][k])); f.smooth = True
    me = bpy.data.meshes.new(nm + "s"); bm.to_mesh(me); bm.free(); me.materials.append(gold_frame); o3 = bpy.data.objects.new(nm + "s", me); s.collection.objects.link(o3); return [o1, o2, o3]
cam_az = math.degrees(math.atan2(-3.898, -0.295)); PANG = [35.0, 145.0, 215.0, 325.0]; FRONT = []; COLS = []                 # four, alike when the ring has turned half round, and clear of the glass
for k, a in enumerate(PANG):
    obs = column("post%d" % k); ar = math.radians(a)
    for o in obs: o.location = (0.440 * math.cos(ar), 0.440 * math.sin(ar), 0); COLS.append(o.name)
    if math.sin(ar) < 0: FRONT += [o.name for o in obs]
g = C.lathe("glass", PROF, 192, blown_glass()); g.name = "glass"; so = g.modifiers.new("wall", "SOLIDIFY"); so.thickness = WALL; so.offset = -1; so.use_even_offset = True
for k in range(7):                                                      # a few seeds of air in the glass
    z = R_.uniform(0.2, 1.2); th = R_.uniform(0, 6.28); rr_ = float(R(z)) - WALL * 0.5; bpy.ops.mesh.primitive_uv_sphere_add(radius=R_.uniform(0.0018, 0.0036), segments=12, ring_count=8, location=(rr_ * math.cos(th), rr_ * math.sin(th), z)); o = bpy.context.object; o.name = "seed%d" % k; am, an, ab = nmat("air%d" % k); ab.inputs["Transmission Weight"].default_value = 1.0; ab.inputs["IOR"].default_value = 1.0 / 1.48; ab.inputs["Roughness"].default_value = 0; o.data.materials.append(am)
# the sand: pale honey, its grains in its colour and its surface
SANDCOL = os.environ.get("SAND", "natural")
def sand_mat():
    m, nt, b = nmat("sand_" + SANDCOL); tc = nt.nodes.new("ShaderNodeTexCoord"); ob = tc.outputs["Object"]; vo = nd(nt, "ShaderNodeTexVoronoi", Scale=float(os.environ.get("GRAIN", "400"))); nt.links.new(ob, vo.inputs["Vector"]); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(vo.outputs["Color"], sp.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); E = ramp.color_ramp.elements; cols = [(0.0, (0.028, 0.006, 0.085)), (0.22, (0.060, 0.014, 0.190)), (0.52, (0.120, 0.034, 0.340)), (0.82, (0.215, 0.085, 0.540)), (0.95, (0.400, 0.235, 0.760)), (1.0, (0.720, 0.600, 0.900))] if SANDCOL == "purple" else [(0.0, (0.130, 0.072, 0.034)), (0.16, (0.330, 0.205, 0.100)), (0.50, (0.560, 0.390, 0.205)), (0.82, (0.740, 0.560, 0.335)), (0.95, (0.860, 0.730, 0.520)), (1.0, (0.950, 0.900, 0.800))]
    E[0].position, E[0].color = cols[0][0], (*cols[0][1], 1); E[1].position, E[1].color = cols[-1][0], (*cols[-1][1], 1)
    for p_, c_ in cols[1:-1]: e = E.new(p_); e.color = (*c_, 1)
    nt.links.new(sp.outputs[0], ramp.inputs["Fac"]); n = nd(nt, "ShaderNodeTexNoise", Scale=15.0, Detail=6.0, Roughness=0.62); nt.links.new(ob, n.inputs["Vector"]); hs = nt.nodes.new("ShaderNodeHueSaturation"); nt.links.new(ramp.outputs[0], hs.inputs["Color"]); nt.links.new(mth(nt, "ADD", 0.72, mth(nt, "MULTIPLY", n.outputs["Fac"], 0.56)), hs.inputs["Value"]); nt.links.new(hs.outputs[0], b.inputs["Base Color"])
    bp = nd(nt, "ShaderNodeBump", Strength=0.85, Distance=0.0022); nt.links.new(mth(nt, "SUBTRACT", 1.0, vo.outputs["Distance"]), bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); nt.links.new(mth(nt, "ADD", 0.38, mth(nt, "MULTIPLY", sp.outputs[1], 0.5)), b.inputs["Roughness"]); b.inputs["Specular IOR Level"].default_value = 0.5; return m
SAND = sand_mat()
def sand_mesh(nm, prof):
    o = C.lathe(nm, prof, 160, SAND); me = o.data
    for v in me.vertices:                                              # where the sand lies free (not against the glass): small slides and hollows, a blunt tip
        x, y, z = v.co; r = math.hypot(x, y)
        if r < float(Ri(z)) - 0.006 and z > ZFL + 0.002 and abs(z - ZNT) > 0.004: v.co.z = z + 0.0065 * mn.noise((x * 7.0, y * 7.0, z * 3.0 + 4.0)) * min(1.0, r / 0.05) + 0.0024 * mn.noise((x * 26.0, y * 26.0, 2.0)) - 0.0075 * math.exp(-(r / 0.016) ** 2)
    o.matrix_world = U_ @ o.matrix_world; return o
def top_prof(za):
    r = np.linspace(0, 0.32, 160); zsv = top_surface(za, r); ok = (r < Ri(zsv)) & (zsv > ZNT)
    if not ok.any(): return None
    i0 = int(np.nonzero(ok)[0].min()); k = int(np.nonzero(ok)[0].max())
    pts = ([(0.0, ZNT), (float(r[i0]), ZNT)] if i0 > 0 else []) + [(float(r[i]), float(zsv[i])) for i in range(i0, k + 1)]
    zw = float(zsv[k]); walls = [(float(Ri(z)), float(z)) for z in np.linspace(zw, ZNT, 50)[1:]]
    return pts + walls + [(0.0, ZNT)]
def bot_prof(za):
    r = np.linspace(0, 0.32, 160); zc = za - r * TAN_B; pts = [(0.0, za)]
    for i in range(1, len(r)):
        z = zc[i]
        if z <= ZFL: pts.append((float((za - ZFL) / TAN_B), ZFL)); return pts + [(0.0, ZFL)]
        if r[i] >= Ri(z):
            walls = [(float(Ri(zq)), float(zq)) for zq in np.linspace(z, ZFL, 40)]; return pts + walls + [(0.0, ZFL)]
        pts.append((float(r[i]), float(z)))
    return pts + [(0.0, ZFL)]

K_, XC, HN = 0.90, -0.055, 0.940                                      # the hourglass's size in its ring; the ring's centre over the stone
U_ = Matrix.Translation(Vector((XC, 0, HN))) @ Matrix.Scale(K_, 4) @ Matrix.Translation(Vector((0, 0, -ZN)))
bpy.context.view_layer.update(); UNIT = [o.name for o in s.objects if o.type == "MESH"]
for n in UNIT: s.objects[n].matrix_world = U_ @ s.objects[n].matrix_world
def ring_lathe(nm, prof, mat, seg=256):
    """a profile (radius from the centre, depth toward the back) swept round the ring's own axis"""
    bm = bmesh.new(); rg = []
    for k in range(seg): a = 2 * math.pi * k / seg; rg.append([bm.verts.new((XC + r * math.sin(a), y, HN + r * math.cos(a))) for r, y in prof])
    for k in range(seg):
        for j in range(len(prof)): f = bm.faces.new((rg[k][j], rg[(k + 1) % seg][j], rg[(k + 1) % seg][(j + 1) % len(prof)], rg[k][(j + 1) % len(prof)])); f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(nm, me); s.collection.objects.link(o); return o
ring_lathe("ring", [(0.792, -0.040), (0.797, -0.052), (0.810, -0.058), (0.822, -0.056), (0.828, -0.050), (0.838, -0.050), (0.846, -0.056), (0.856, -0.052), (0.860, -0.040), (0.860, 0.040), (0.856, 0.052), (0.846, 0.056), (0.838, 0.050), (0.828, 0.050), (0.822, 0.056), (0.810, 0.058), (0.797, 0.052), (0.792, 0.040), (0.788, 0.020), (0.788, -0.020)], gold_frame, 320)
ring_lathe("ring_e", [(0.829, -0.0535), (0.837, -0.0535), (0.837, -0.047), (0.829, -0.047)], EN, 320)
for nm, y_ in (("ropeF", -0.052), ("ropeB", 0.052)):
    o = I.rope(nm, 0.849, 0.0135, gold_frame, z=0.0); o = o if o is not None and hasattr(o, "matrix_world") else s.objects[nm]; o.matrix_world = Matrix.Translation(Vector((XC, y_, HN))) @ Matrix.Rotation(math.radians(90), 4, "X") @ o.matrix_world
SP = [(0.0, 0.0), (0.060, 0.0), (0.060, 0.006), (0.046, 0.012), (0.030, 0.020), (0.022, 0.034), (0.020, 0.052), (0.027, 0.064), (0.034, 0.074), (0.027, 0.084), (0.020, 0.096), (0.022, 0.116), (0.034, 0.134), (0.040, 0.150), (0.040, 0.166), (0.0, 0.166)]; HZ_ = K_ * 0.7025
for nm, sg in (("spinA", 1), ("spinB", -1)): C.lathe(nm, [(r, HN + sg * (HZ_ - 0.004 + z)) for r, z in (SP if sg > 0 else SP[::-1])], 64, gold_frame).location.x = XC
WHEEL = UNIT + [o.name for o in s.objects if o.type == "MESH" and o.name not in UNIT]
# ---- the cradle: a channel in which the ring rolls, on an oval foot
def arc_sweep(nm, prof, a0, a1, mat, seg=120):
    bm = bmesh.new(); rg = []
    for k in range(seg + 1): a = math.pi + a0 + (a1 - a0) * k / seg; rg.append([bm.verts.new((XC + r * math.sin(a), y, HN + r * math.cos(a))) for r, y in prof])
    for k in range(seg):
        for j in range(len(prof)): f = bm.faces.new((rg[k][j], rg[k + 1][j], rg[k + 1][(j + 1) % len(prof)], rg[k][(j + 1) % len(prof)])); f.smooth = len(prof) > 8
    bm.faces.new(rg[0]); bm.faces.new(rg[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(nm, me); s.collection.objects.link(o); bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.005; bv.segments = 3; bv.limit_method = "ANGLE"; return o
AR = math.radians(33); CH = [(0.830, -0.092), (0.898, -0.092), (0.906, -0.080), (0.906, 0.080), (0.898, 0.092), (0.830, 0.092), (0.830, 0.070), (0.868, 0.068), (0.868, -0.068), (0.830, -0.070)]; arc_sweep("cradle", CH, -AR, AR, gold_frame)
for sg in (-1, 1):                                                 # scrolled ends, a small turned boss on each
    a = math.pi + sg * AR; x, z = XC + 0.868 * math.sin(a), HN + 0.868 * math.cos(a); o = C.lathe("boss%d" % sg, [(0.0, -0.108), (0.016, -0.108), (0.026, -0.103), (0.040, -0.098), (0.050, -0.094), (0.050, 0.094), (0.040, 0.098), (0.0, 0.100)], 64, gold_frame); o.matrix_world = Matrix.Translation(Vector((x, 0, z))) @ Matrix.Rotation(math.radians(-90), 4, "X")
FT = [(0.0, 0.0), (0.470, 0.0), (0.482, 0.006), (0.486, 0.016), (0.480, 0.026), (0.466, 0.030), (0.460, 0.038), (0.440, 0.046), (0.400, 0.052), (0.330, 0.058), (0.240, 0.070), (0.150, 0.080), (0.0, 0.082)]; o = C.lathe("foot", FT, 192, gold_frame); o.location.x = XC; o.scale = (1.0, 0.46, 1.0); o = C.torus("foot_e", 0.452, 0.0075, EN, loc=(0, 0, 0.041), major=192, minor=12); o.location.x = XC; o.scale = (1.0, 0.46, 1.0)
bpy.context.view_layer.update(); HOUR = [o.name for o in s.objects if o.type == "MESH"]; STAND = [n for n in HOUR if n not in WHEEL]
# ---------------------------------------------------------------- the parapet: two blocks of old travertine, their edges worn and chipped
STONE = old_stone()
def block(nm, x0, x1, y0, y1, z0, z1, seed):
    bm = bmesh.new(); nx, ny = int((x1 - x0) * 46), int((y1 - y0) * 46); G = []
    lx, ly = x1 - x0, y1 - y0
    def rim(d): return 0.0 if d > 0.10 else -0.085 * (1 - math.sqrt(max(0.0, 1 - ((0.10 - d) / 0.10) ** 2)))           # a rounded edge
    MO = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x, y = x0 + lx * i / nx, y0 + ly * j / ny; d = min(x - x0, x1 - x, y1 - y); chip = max(0.0, mn.noise((x * 3.1 + seed, y * 3.1, seed)) - 0.18) * 0.16 * max(0.0, 1 - d / 0.16); z = z1 + rim(d) - chip + 0.0050 * mn.noise((x * 2.1, y * 2.1, seed)) + 0.0022 * mn.noise((x * 9.0, y * 9.0, seed)); row.append(bm.verts.new((x, y, z)))
            MO.append(max(0.0, 1 - min(x - x0, x1 - x) / 0.055) * 0.55 + max(0.0, 1 - (y1 - y) / 0.10) * 0.25 + max(0.0, 0.34 - math.hypot(x + 0.98, y - 0.36)) * 1.6)
        G.append(row)
    for j in range(ny):
        for i in range(nx): f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i])); f.smooth = True
    nv = len(bm.verts)
    def skirt(line):                                                       # the faces below the edge
        low = []
        for v in line: low.append([bm.verts.new((v.co.x, v.co.y, v.co.z + (z0 - z1) * t)) for t in (0.25, 1.0)])
        for a in range(len(line) - 1): bm.faces.new((line[a], low[a][0], low[a + 1][0], line[a + 1])); bm.faces.new((low[a][0], low[a][1], low[a + 1][1], low[a + 1][0]))
    skirt(G[-1][::-1]); skirt([r[0] for r in G][::-1]); skirt([r[-1] for r in G]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(STONE); a = me.attributes.new("moss", "FLOAT", "POINT"); a.data.foreach_set("value", MO + [0.25] * (len(me.vertices) - nv)); o = bpy.data.objects.new(nm, me); s.collection.objects.link(o); return o
SL = [block("slab1", -1.12, 0.795, -1.75, 0.60, -0.55, 0.0, 3.0), block("slab2", 0.812, 2.6, -1.75, 0.585, -0.55, -0.006, 8.0)]
MODELS = "/home/user/tools/assets/models/"
def load(n, names):
    with bpy.data.libraries.load(MODELS + "%s/%s.blend" % (n, n), link=False) as (src, dst): dst.objects = [o for o in src.objects if o in names]
    for im in bpy.data.images:
        if im.filepath.startswith("//"): im.filepath = MODELS + n + "/" + im.filepath[2:]
    return [o for o in dst.objects if o]
PL = []
def leafy(objs):
    seen = set()
    for o in objs:
        for ms in o.material_slots:
            if not ms.material or ms.material.name in seen: continue
            seen.add(ms.material.name); t = ms.material.node_tree
            for n_ in [n_ for n_ in t.nodes if n_.type == "TEX_IMAGE" and n_.image and "_diff" in n_.image.filepath]:
                sp = t.nodes.new("ShaderNodeSeparateColor"); gr = nd(t, "ShaderNodeHueSaturation", Hue=0.585, Saturation=0.92, Value=0.62); fl = nd(t, "ShaderNodeHueSaturation", Hue=0.435, Saturation=1.06, Value=0.90)
                tos = [l.to_socket for l in n_.outputs["Color"].links]; [t.links.new(n_.outputs["Color"], q.inputs["Color"]) for q in (gr, fl)]; t.links.new(n_.outputs["Color"], sp.inputs[0])
                isf = mrng(t, mth(t, "SUBTRACT", sp.outputs[2], sp.outputs[1]), 0.0, 0.08, 0.0, 1.0); m_ = mixc(t, isf, gr.outputs[0], fl.outputs[0]); [t.links.new(m_, q) for q in tos]
try:
    src = load("periwinkle_plant", ["periwinkle_plant_0%d_LOD0" % k for k in (2, 3, 4, 5, 6)]); K = 1 / 0.295; leafy(src)
    for i, (k, x, y, z, sc, rz, rx, ry) in enumerate(((1, -1.02, 0.40, -0.05, 0.60, 0.4, -0.10, -0.55), (2, -0.90, 0.50, -0.05, 0.62, 2.1, -0.30, -0.10), (3, -1.08, 0.20, -0.06, 0.62, 4.0, 0.05, -0.75), (0, -1.06, 0.54, -0.20, 0.50, 1.2, -0.45, -0.55), (4, -0.80, 0.55, -0.05, 0.60, 5.2, -0.35, 0.25), (3, -1.12, -0.06, -0.12, 0.50, 3.0, 0.10, -0.95), (2, -0.98, 0.58, -0.10, 0.55, 0.9, -0.65, -0.25), (4, -1.06, 0.02, -0.06, 0.52, 2.6, 0.1, -0.6), (3, -0.92, 0.36, -0.05, 0.44, 0.2, 0.25, 0.1), (4, -1.00, 0.28, -0.04, 0.50, 3.9, 0.2, -0.2), (3, -0.86, 0.57, -0.08, 0.46, 1.9, -0.7, 0.2), (4, -1.10, 0.44, -0.10, 0.56, 0.6, -0.2, -0.9), (2, -1.10, 0.30, -0.12, 0.42, 5.0, 0.0, -1.0), (4, -0.94, 0.12, -0.03, 0.42, 1.0, 0.3, -0.1))):
        o = src[k].copy(); s.collection.objects.link(o); o.parent = None; o.location = (x, y, z); o.scale = (sc * K,) * 3; o.rotation_euler = (rx, ry, rz); o.name = "plant%d" % i; PL.append(o.name)
except Exception as e: print("PLANT LEFT OUT", repr(e)[:200])
NEAR = [o.name for o in SL] + PL
# ---------------------------------------------------------------- the light and the eye
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; wn = w.node_tree; wn.nodes.clear(); wo = wn.nodes.new("ShaderNodeOutputWorld"); bg = wn.nodes.new("ShaderNodeBackground"); wn.links.new(bg.outputs[0], wo.inputs[0])
if PASS == "day":
    tc = wn.nodes.new("ShaderNodeTexCoord"); mp = wn.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, -math.radians(324.6 - 90.0)); wn.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); tx = wn.nodes.new("ShaderNodeTexEnvironment"); tx.image = bpy.data.images.load(S + "dl_hdri/radkow_4k.hdr"); wn.links.new(mp.outputs[0], tx.inputs["Vector"]); wn.links.new(tx.outputs["Color"], bg.inputs[0]); bg.inputs[1].default_value = 1.0
else:
    bg.inputs[0].default_value = (0, 0, 0, 1)
    for (p, e, sz) in (((-2.7, -1.9, 0.85), 34.0, 0.17), ((-2.3, 3.4, 1.5), 16.0, 0.45)):
        l = bpy.data.lights.new("fire", "AREA"); l.shape = "DISK"; l.size = sz * 2; l.energy = e; l.color = (1.0, 0.56, 0.24); o = bpy.data.objects.new("fire", l); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector((0, 0, 0.6)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
X0, X1, TH = -0.3140, 0.4614, 0.27732; cam = bpy.data.cameras.new("cam"); cam.clip_start = 0.05; cam.clip_end = 400; co = bpy.data.objects.new("cam", cam); s.collection.objects.link(co); s.camera = co; co.location = (-0.295, -3.898, 1.108); co.rotation_euler = (math.radians(90 - 2.7), 0, 0)
cam.sensor_fit = "HORIZONTAL"; cam.angle = 2 * math.atan((X1 - X0) / 2); cam.shift_x = ((X0 + X1) / 2) / (X1 - X0); W_, H_ = int(round(657 * KRES)), int(round(470 * KRES)); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W_, H_, 100
s.render.engine = "CYCLES"; cy = s.cycles; cy.device = "CPU"; cy.samples = samples; cy.filter_width = 1.2; cy.use_adaptive_sampling = True; cy.adaptive_threshold = float(os.environ.get("ADAPT", "0.02")); cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 14; cy.transmission_bounces = 12; cy.glossy_bounces = 5; cy.diffuse_bounces = 3; cy.transparent_max_bounces = 16; cy.caustics_refractive = True; cy.caustics_reflective = False; cy.blur_glossy = 0.6; cy.sample_clamp_indirect = 5.0
s.render.film_transparent = True; cy.film_transparent_glass = True; cy.film_transparent_roughness = 0.1; s.view_settings.view_transform = "Raw"; s.render.image_settings.file_format = "OPEN_EXR"; s.render.image_settings.color_mode = "RGBA"; s.render.image_settings.color_depth = "16"; s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ.get("THREADS", "4")); bpy.context.view_layer.update()
def px(p): v = world_to_camera_view(s, co, Vector(p)); return [round(v.x * W_, 2), round((1 - v.y) * H_, 2)]
UP_ = lambda p: U_ @ Vector(p); pts = [px(UP_((R(z) * math.cos(a), R(z) * math.sin(a), z))) for z in np.linspace(Z0, Z1, 30) for a in np.linspace(0, 6.28, 24)]; GB = [int(min(p[0] for p in pts)) - 6, int(min(p[1] for p in pts)) - 6, int(max(p[0] for p in pts)) + 7, int(max(p[1] for p in pts)) + 7]; HB = [px((XC + 0.885 * math.sin(a), y, HN + 0.885 * math.cos(a))) for a in np.linspace(0, 6.28, 64) for y in (-0.1, 0.1)] + [px((XC + x, y, 0.0)) for x in (-0.50, 0.50) for y in (-0.26, 0.26)]; HB = [int(min(p[0] for p in HB)) - 8, int(min(p[1] for p in HB)) - 8, int(max(p[0] for p in HB)) + 9, int(max(p[1] for p in HB)) + 9]
meta = {"size": [W_, H_], "glass": GB, "hour": HB, "neck": px(UP_((0, 0, ZN))), "neck_top": px(UP_((0, 0, ZNT))), "floor": px(UP_((0, 0, ZFL))), "foot": px((XC, 0, 0)), "head": px(UP_((0, 0, 1.405))), "k": K_, "centre": px((XC, 0, HN)), "top": px(UP_((0, 0, Z1))), "bot": px(UP_((0, 0, Z0))), "lo": [px(UP_((-0.311, 0, 0.305))), px(UP_((0.311, 0, 0.305)))], "states": []}
def shot(tag, box=None):
    if box: s.render.use_border = s.render.use_crop_to_border = True; q = 0.25; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = (box[0] + q) / W_, (box[2] + q) / W_, (H_ - box[3] + q) / H_, (H_ - box[1] + q) / H_
    else: s.render.use_border = False
    f = os.path.join(out, tag + ".exr"); s.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); ww, hh = im.size; a = np.empty(ww * hh * 4, np.float32); im.pixels.foreach_get(a); np.save(os.path.join(out, tag + ".npy"), a.reshape(hh, ww, 4)[::-1].astype(np.float16)); bpy.data.images.remove(im); os.remove(f); print("NEAR %s %dx%d at %.0f s" % (tag, ww, hh, time.time() - T00), flush=True)
def hide(names, yes=True):
    for n in names: s.objects[n].hide_render = yes
def unseen(names):                                                      # not drawn, yet still lighting and mirrored in the metal
    for n in names: s.objects[n].visible_camera = False
def sand_at(f):
    zf, za = state_of(f)
    for nm in ("sandt", "sandb"):
        if nm in s.objects: bpy.data.objects.remove(s.objects[nm], do_unlink=True)
    if zf and top_prof(zf): sand_mesh("sandt", top_prof(zf))
    if za: sand_mesh("sandb", bot_prof(za))
    return zf, za
STEP = lambda a: Matrix.Translation(Vector((XC, 0, HN))) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(Vector((-XC, 0, -HN)))
def body_full():
    zs1 = np.linspace(ZFL, ZN - 0.002, 90); zs2 = np.linspace(ZN + 0.002, Z1 - 0.012, 90); q = []
    for nm, pr in (("sandb", [(0.0, ZFL)] + [(float(Ri(z)), float(z)) for z in zs1] + [(0.0, ZN - 0.002)]), ("sandt", [(0.0, ZN + 0.002)] + [(float(Ri(z)), float(z)) for z in zs2] + [(0.0, Z1 - 0.012)])): o = C.lathe(nm, pr, 160, SAND); o.matrix_world = U_ @ o.matrix_world; q.append(o)
    return q
def flat_white(k=1.0):
    em = bpy.data.materials.new("flat"); em.use_nodes = True; nt_ = em.node_tree; nt_.nodes.clear(); e_ = nt_.nodes.new("ShaderNodeEmission"); e_.inputs[1].default_value = k; o_ = nt_.nodes.new("ShaderNodeOutputMaterial"); nt_.links.new(e_.outputs[0], o_.inputs[0]); return em
def quick(): cy.samples = 12; cy.use_adaptive_sampling = False; cy.use_denoising = False; cy.max_bounces = 0; cy.film_transparent_glass = False
BX = [max(0, HB[0] - 6), max(0, HB[1] - 6), min(W_, HB[2] + 6), min(H_, HB[3] + 6)]; meta["box"] = BX; F_, T_0 = int(os.environ.get("FROM", "0")), int(os.environ.get("TO", "999"))
def turned(names, a): T_ = STEP(a); [setattr(s.objects[n], "matrix_world", T_ @ M0[n]) for n in names]; bpy.context.view_layer.update()
if mode == "test": sand_at(float(os.environ.get("F", "0.45"))); bpy.context.view_layer.update(); M0 = {o.name: o.matrix_world.copy() for o in s.objects}; turned(WHEEL + [n for n in ("sandt", "sandb") if n in s.objects], math.radians(float(os.environ.get("TURN", "0")))); shot("test", None if os.environ.get("WHOLE", "1") == "1" else BX)
elif mode == "slab": hide(HOUR); shot("slab")
elif mode == "base": unseen(WHEEL); shot("base")
elif mode == "rest": unseen(NEAR + STAND); shot("t00", BX)
elif mode == "front":                                           # all that stands before the wheel: the cradle's near wall, a leaf or two
    em = flat_white()
    for n in NEAR + STAND: s.objects[n].data.materials.clear(); s.objects[n].data.materials.append(em)
    for n in WHEEL: s.objects[n].is_holdout = True
    for n in PL: s.objects[n].hide_render = True
    quick(); shot("front")
elif mode in ("states", "full"):
    unseen(NEAR)
    for n in HOUR:
        if n == "glass" or n.startswith("seed"): continue
        if n in FRONT and mode == "states": s.objects[n].is_holdout = True
        else: s.objects[n].visible_camera = False
    if mode == "full": body_full(); shot("full_" + SANDCOL, GB)
    else:
        if not os.path.exists(os.path.join(out, "empty.npy")): shot("empty", GB)
        for i in range(N):
            f = i / (N - 1); zf, za = sand_at(f); up = lambda z: px(UP_((0, 0, z)))[1]; meta["states"].append({"f": round(f, 4), "apex": up(za) if za else meta["floor"][1], "top": up(max(zf, ZNT)) if zf else meta["neck_top"][1]})
            if F_ <= i <= T_0: shot("s%02d_%s" % (i, SANDCOL), GB)
elif mode == "turn":
    unseen(NEAR + STAND); bpy.context.view_layer.update(); M0 = {n: s.objects[n].matrix_world.copy() for n in WHEEL}
    for i in range(N):
        if F_ <= i <= T_0 and i: turned(WHEEL, math.pi * i / N); shot("t%02d" % i, BX)
elif mode in ("mask", "metal"):
    hide(NEAR); em = flat_white(); bd = body_full() if mode == "mask" else []; bpy.context.view_layer.update()
    for o in bd: o.data.materials.clear(); o.data.materials.append(em)
    for n in HOUR:
        o = s.objects[n]
        if n == "glass" or n.startswith("seed"): o.hide_render = True
        elif mode == "mask": o.is_holdout = True
        elif o.data.materials and o.data.materials[0] == gold_frame: o.data.materials.clear(); o.data.materials.append(em)
        else: o.is_holdout = True
    quick(); MV = WHEEL + [o.name for o in bd]; M0 = {n: s.objects[n].matrix_world.copy() for n in MV}
    for i in range(N):
        if F_ <= i <= T_0: turned(MV, math.pi * i / N); shot("%s%02d" % ("m" if mode == "mask" else "g", i), BX)
json.dump(meta, open(os.path.join(out, "meta_%s%s.json" % (mode, "_" + SANDCOL if mode in ("states", "full") else "")), "w"), indent=1); print("NEAR DONE", mode, PASS, "%.0f s" % (time.time() - T00))
