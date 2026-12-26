# The small objects of the doors' top keys, made with the still lifes' own materials and light, in Cycles.
# usage: python objects.py ITEM day|night OUT.png [SIZE] [SAMPLES]
import sys, math, os
import bpy, bmesh
from mathutils import Vector, Matrix
ITEM, MODE, OUT = sys.argv[1:4]
SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else 288
SAMPLES = int(sys.argv[5]) if len(sys.argv) > 5 else 128
NIGHT = MODE == 'night'; HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; col = scn.collection
def link(o): col.objects.link(o); return o
def act(o): bpy.context.view_layer.objects.active = o
def apply_mods(o):
    act(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def bevel(o, w, seg=4):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(38); m.harden_normals = True; apply_mods(o); smooth(o)
def give(o, m): o.data.materials.clear(); o.data.materials.append(m); return o
def mat(name, base, rough=0.5, metal=0.0, coat=0.0, emit=None, es=0.0, bump=0.0, scale=60):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N['Principled BSDF']
    B.inputs['Base Color'].default_value = (*base, 1); B.inputs['Roughness'].default_value = rough; B.inputs['Metallic'].default_value = metal
    B.inputs['Coat Weight'].default_value = coat; B.inputs['Coat Roughness'].default_value = 0.12
    if emit: B.inputs['Emission Color'].default_value = (*emit, 1); B.inputs['Emission Strength'].default_value = es
    if bump:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6
        b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.02
        L.new(n.outputs['Fac'], b.inputs['Height']); L.new(b.outputs['Normal'], B.inputs['Normal'])
    return m
GOLD = mat('gold', (1.0, 0.64, 0.22), 0.20, 1.0); PALE = mat('pale', (1.0, 0.76, 0.40), 0.26, 1.0)
SILVER = mat('silver', (0.80, 0.86, 0.95), 0.26, 1.0); STEEL = mat('steel', (0.52, 0.55, 0.60), 0.28, 1.0)
NAVY = mat('navy', (0.012, 0.040, 0.135), 0.42, 0.0, 0.5, bump=0.06, scale=40); ENAMEL = mat('enamel', (0.010, 0.050, 0.17), 0.14, 0.0, 1.0)
PAPER = mat('paper', (0.93, 0.89, 0.79), 0.8); INK = mat('ink', (0.16, 0.18, 0.25), 0.8); DARK = mat('dark', (0.02, 0.018, 0.016), 0.6)
COPPER = mat('copper', (0.95, 0.40, 0.18), 0.22, 1.0); LEATHER = mat('leather', (0.155, 0.060, 0.024), 0.5, 0.0, 0.25, bump=0.16, scale=70); WAX = mat('wax', (0.94, 0.88, 0.74), 0.55)
RIBBON = mat('ribbon', (0.55, 0.045, 0.05), 0.55)
def lathe(prof, segs=96):
    me = bpy.data.meshes.new('l'); bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)] for r, z in prof]
    for i in range(len(rings) - 1):
        for k in range(segs):
            try: bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('l', me)); smooth(o); return o
def prism(pts, depth, bev=0.0, seg=4):
    """a flat outline in the x z plane, facing the camera (-y), as thick as depth"""
    me = bpy.data.meshes.new('p'); bm = bmesh.new()
    a = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]; b = [bm.verts.new((x, depth / 2, z)) for x, z in pts]; n = len(pts)
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new('p', me))
    if bev: bevel(o, bev, seg)
    return o
def box(size, loc=(0, 0, 0), bev=0.0, seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bev: bevel(o, bev, seg)
    return o
def cyl(r, depth, loc=(0, 0, 0), rot=(0, 0, 0), v=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=depth, location=loc, rotation=rot); o = bpy.context.active_object; smooth(o); return o
def tube(pts, r, closed=False, res=10):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.resolution_u = res; s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    s.use_cyclic_u = closed; cu.use_fill_caps = True; o = link(bpy.data.objects.new('t', cu)); act(o); o.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object; o.select_set(False); smooth(o); return o
def group(obs, rot=(0, 0, 0), loc=(0, 0, 0), scale=1.0):
    r = link(bpy.data.objects.new('g', None))
    for o in obs: o.parent = r
    r.rotation_euler = rot; r.location = loc; r.scale = (scale,) * 3; return r
def bez(p, seg=14):
    """an outline from a list of cubic pieces: [(x0,y0),(c1),(c2),(x1,y1), (c1),(c2),(x), ...]"""
    out = [p[0]]; i = 0
    while i + 3 < len(p):
        a, b, c, d = p[i:i + 4]
        for k in range(1, seg + 1):
            t = k / seg; u = 1 - t; out.append(tuple(u**3 * a[j] + 3 * u * u * t * b[j] + 3 * u * t * t * c[j] + t**3 * d[j] for j in (0, 1)))
        i += 3
    return out[:-1] if math.dist(out[0], out[-1]) < 1e-6 else out
def lis(k, depth, bev, m):
    """a fleur-de-lis, 48 units high: a tall middle petal, two that curl over, the band, and three points below"""
    side = [(2.7, 3.4), (3.4, -4.5), (7.6, -13.2), (13.6, -12.6), (19.2, -12.0), (20.4, -3.8), (16.0, -0.4), (13.9, 1.2), (11.0, 0.2), (11.6, -2.2), (12.0, -3.9), (14.2, -3.6), (13.9, -5.8), (13.4, -8.6), (7.4, -5.4), (6.6, 3.4), (5.4, 3.4), (4.0, 3.4), (2.7, 3.4)]
    tail = [(2.6, 8.0), (3.4, 12.0), (5.6, 16.4), (9.6, 16.0), (11.6, 15.7), (12.0, 13.4), (10.4, 12.6), (8.6, 11.8), (7.0, 10.6), (6.4, 8.0), (5.2, 8.0), (3.8, 8.0), (2.6, 8.0)]
    P = [bez([(0, -24), (2.4, -19.6), (6.0, -14.2), (6.0, -8.4), (6.0, -3.6), (3.0, -1.2), (2.4, 3.6), (0.8, 3.6), (-0.8, 3.6), (-2.4, 3.6), (-3.0, -1.2), (-6.0, -3.6), (-6.0, -8.4), (-6.0, -14.2), (-2.4, -19.6), (0, -24)]),
         bez(side), bez([(-x, y) for x, y in side]), bez([(2.2, 8.0), (2.8, 13.6), (2.6, 18.6), (0, 24), (-2.6, 18.6), (-2.8, 13.6), (-2.2, 8.0), (-0.8, 8.0), (0.8, 8.0), (2.2, 8.0)]), bez(tail), bez([(-x, y) for x, y in tail]),
         [(-8.2, 3.2), (8.2, 3.2), (9.0, 4.0), (9.0, 7.6), (8.2, 8.4), (-8.2, 8.4), (-9.0, 7.6), (-9.0, 4.0)]]
    return [give(prism([(x * k, -y * k) for x, y in q], depth * (1.35 if i == 6 else 1.18 if i == 0 else 1.0), bev, 4), m) for i, q in enumerate(P)]
CAM = {'el': 14.0, 'az': -96.0, 'fit': 1.10, 'dist': 30.0}
# ------------------------------------------------------------------------------------------------ the objects
if ITEM == 'sunmoon':
    n = 14; me = bpy.data.meshes.new('rays'); bm = bmesh.new()
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / n; w = math.pi / n * 0.74; r0, r1 = 0.98, (1.78 if i % 2 == 0 else 1.46)
        P = lambda r, t, y: bm.verts.new((r * math.cos(t), y, r * math.sin(t)))
        p0, p1, c, tp, b0, b1 = P(r0, a - w, 0), P(r0, a + w, 0), P(r0 * .98, a, -0.22), P(r1, a, -0.01), P(r0, a - w, 0.08), P(r0, a + w, 0.08)
        for f in ((p0, c, tp), (c, p1, tp), (p0, tp, b0), (p1, b1, tp), (b0, tp, b1)): bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); rays = give(link(bpy.data.objects.new('rays', me)), GOLD)
    d = lathe([(0, 0.40), (0.2, 0.39), (0.4, 0.345), (0.58, 0.265), (0.70, 0.17), (0.755, 0.10), (0.785, 0.10), (0.81, 0.17), (0.87, 0.19), (0.93, 0.16), (0.955, 0.06), (0.955, 0.0), (0, 0.0)]); d.rotation_euler = (math.pi / 2, 0, 0); give(d, GOLD)
    sun = group([rays, d], loc=(-0.24, 0.35, 0.22), scale=1.0)
    R, r, cx = 1.06, 0.86, 0.46; a0 = math.acos((R * R + cx * cx - r * r) / (2 * R * cx)); a1 = math.pi - math.acos((r * r + cx * cx - R * R) / (2 * r * cx))
    pts = [(R * math.cos(t), R * math.sin(t)) for t in [a0 + (2 * math.pi - 2 * a0) * i / 60 for i in range(61)]] + [(cx + r * math.cos(t), r * math.sin(t)) for t in [2 * math.pi - a1 - (2 * math.pi - 2 * a1) * i / 50 for i in range(1, 50)]]
    moon = give(prism(pts, 0.26, 0.085, 5), SILVER); moon.rotation_euler = (0, math.radians(200), 0); moon.location = (0.52, -0.42, -0.42)
elif ITEM == 'book':
    def top(x): t = x / 1.5; return 0.10 + 0.36 * math.sin(min(1, t * 2.4) * math.pi / 2) - 0.20 * max(0, t - 0.28) ** 1.1
    obs = []
    for s in (-1, 1):
        xs = [1.5 * i / 28 for i in range(29)]; me = bpy.data.meshes.new('pg'); bm = bmesh.new(); D = 1.04
        f = [bm.verts.new((s * x, -D, top(x))) for x in xs] + [bm.verts.new((s * 1.52, -D, 0.06)), bm.verts.new((0, -D, 0.04))]; b = [bm.verts.new((v.co.x, D, v.co.z)) for v in f]; n = len(f)
        bm.faces.new(f); bm.faces.new(list(reversed(b)))
        for i in range(n): bm.faces.new((f[i], b[i], b[(i + 1) % n], f[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = give(link(bpy.data.objects.new('pg', me)), PAPER); bevel(o, 0.012, 2); obs.append(o)
        for j in range(8):
            y = 0.74 - j * 0.205; x1 = 1.30 if j != 7 else 0.8; q = [0.24 + (x1 - 0.24) * i / 18 for i in range(19)]; me = bpy.data.meshes.new('ln'); bm = bmesh.new()
            if j == 0 and s == -1: q = [0.40 + 0.7 * i / 18 for i in range(19)]
            u = [bm.verts.new((s * x, y + 0.034, top(x) + 0.006)) for x in q]; v = [bm.verts.new((s * x, y - 0.034, top(x) + 0.006)) for x in q]
            for i in range(18): bm.faces.new((u[i], u[i + 1], v[i + 1], v[i]))
            bm.to_mesh(me); bm.free(); obs.append(give(link(bpy.data.objects.new('ln', me)), INK))
        c = give(box((1.66, 2.26, 0.07), (s * 0.84, 0, 0.0), 0.03), NAVY); obs.append(c)
        for (sx, sy, lx, ly) in ((1.60, 0.03, 0.84, -1.09), (0.03, 2.18, 1.62, 0)): obs.append(give(box((sx, sy, 0.076), (s * lx, ly, 0.002)), GOLD))
    rb = [(0.02, 1.0, 0.13), (0.03, 0.3, 0.12), (0.05, -0.6, 0.125), (0.08, -1.06, 0.115), (0.12, -1.22, -0.02), (0.16, -1.36, -0.30), (0.17, -1.40, -0.56)]
    me = bpy.data.meshes.new('rb'); bm = bmesh.new(); u = [bm.verts.new((x - 0.07, y, z)) for x, y, z in rb]; v = [bm.verts.new((x + 0.07, y, z)) for x, y, z in rb]
    for i in range(len(rb) - 1): bm.faces.new((u[i], v[i], v[i + 1], u[i + 1]))
    bm.to_mesh(me); bm.free(); o = give(link(bpy.data.objects.new('rb', me)), RIBBON); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = 0.02; m2 = o.modifiers.new('ss', 'SUBSURF'); m2.levels = 2; apply_mods(o); smooth(o); obs.append(o)
    group(obs, rot=(math.radians(34), 0, math.radians(-7))); CAM.update(el=16, az=-94)
elif ITEM == 'medal':
    rim = lathe([(1.02, 0.10), (1.04, 0.20), (1.12, 0.25), (1.24, 0.24), (1.31, 0.17), (1.32, 0.0), (1.26, -0.08), (0, -0.08), (0, 0.0)]); rim.rotation_euler = (math.pi / 2, 0, 0); give(rim, GOLD)
    fld = lathe([(0, 0.13), (0.5, 0.125), (0.85, 0.11), (1.03, 0.09), (1.03, 0.0), (0, 0.0)]); fld.rotation_euler = (math.pi / 2, 0, 0); give(fld, ENAMEL)
    L = lis(0.0365, 0.17, 0.030, PALE)
    for o in L: o.location = (0, -0.20, 0.0)
    dots = []
    for i in range(24):
        a = 2 * math.pi * i / 24; bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.035, location=(0.93 * math.cos(a), -0.115, 0.93 * math.sin(a))); o = bpy.context.active_object; smooth(o); dots.append(give(o, GOLD))
    group([rim, fld] + L + dots, rot=(0, 0, math.radians(-14))); CAM.update(el=8)
elif ITEM == 'lis':
    group(lis(0.06, 0.42, 0.075, GOLD), rot=(0, 0, math.radians(-10))); CAM.update(el=6)
elif ITEM in ('lock_shut', 'lock_open'):
    body = give(box((1.72, 0.62, 1.36), (0, 0, 0), 0.17, 7), GOLD); pl = give(box((1.36, 0.04, 1.0), (0, -0.325, 0), 0.02), PALE)
    k1 = give(cyl(0.17, 0.05, (0, -0.35, 0.12), (math.pi / 2, 0, 0)), DARK); k2 = give(prism([(-0.075, 0.06), (0.075, 0.06), (0.125, -0.34), (-0.125, -0.34)], 0.05), DARK); k2.location = (0, -0.35, 0)
    up = 0.0 if ITEM == 'lock_shut' else 0.42; R = 0.55
    pts = [(-R, 0, 0.5 if ITEM == 'lock_shut' else 0.05)] + [(-R * math.cos(t), 0, 1.12 + R * math.sin(t)) for t in [math.pi * i / 28 for i in range(29)]] + [(R, 0, 0.5 if ITEM == 'lock_shut' else 0.72)]
    sh = give(tube(pts, 0.145), STEEL); sh.location = (0, 0, up)
    group([body, pl, k1, k2, sh], rot=(0, 0, math.radians(-20))); CAM.update(el=10)
elif ITEM.startswith('flag_'):
    W, H = 2.25, 1.5; nx, ny = 60, 30; me = bpy.data.meshes.new('cl'); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('u')
    def P(i, j):
        u, v = i / nx, j / ny; a = u ** 0.8; return Vector((W * u * 0.97, -0.20 * a * math.sin(u * 6.6 + v * 0.9), H * (v - 0.5) - 0.13 * u * u + 0.05 * a * math.sin(u * 6.2)))
    g = [[bm.verts.new(P(i, j)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (a / nx, b / ny)
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new('cl', me)); smooth(o); m = mat('cloth', (1, 1, 1), 0.66); N, L = m.node_tree.nodes, m.node_tree.links
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, ITEM[5:] + '.png')); L.new(t.outputs['Color'], N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.15; give(o, m)
    md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 0.03; apply_mods(o); smooth(o)
    pole = give(cyl(0.07, 2.42, (-0.03, 0, -0.28)), GOLD); bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=0.15, location=(-0.03, 0, 1.0)); ball = bpy.context.active_object; smooth(ball); give(ball, GOLD)
    group([o, pole, ball], rot=(0, math.radians(7), math.radians(-6))); CAM.update(el=6)
elif ITEM == 'lantern':
    obs = [give(lathe([(0, -1.30), (0.92, -1.30), (0.98, -1.25), (0.98, -1.12), (0.88, -1.06), (0.80, -0.98), (0.80, -0.92), (0, -0.92)]), STEEL),
           give(lathe([(0, 0.80), (0.84, 0.80), (0.92, 0.84), (0.92, 0.92), (0.72, 1.02), (0.52, 1.22), (0.40, 1.42), (0.40, 1.52), (0.46, 1.56), (0.46, 1.64), (0.30, 1.74), (0, 1.78)]), COPPER)]
    for i in range(4): a = math.radians(45 + 90 * i); obs.append(give(cyl(0.055, 1.78, (0.74 * math.cos(a), 0.74 * math.sin(a), -0.06), v=24), STEEL))
    for z in (-0.46, 0.36): bpy.ops.mesh.primitive_torus_add(major_radius=0.74, minor_radius=0.035, major_segments=64, minor_segments=12, location=(0, 0, z)); r = bpy.context.active_object; smooth(r); obs.append(give(r, STEEL))
    g = lathe([(0.60, -0.92), (0.66, -0.5), (0.66, 0.4), (0.60, 0.80)]); m = bpy.data.materials.new('glass'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (1.0, 0.93, 0.80, 1) if NIGHT else (0.90, 0.95, 1.0, 1); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.04; lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.22; mx = N.new('ShaderNodeMixShader'); L.new(lw.outputs['Facing'], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs['Surface']); give(g, m); obs.append(g)
    obs.append(give(lathe([(0, -0.92), (0.27, -0.92), (0.27, -0.24), (0.22, -0.20), (0, -0.19)], 48), WAX)); obs.append(give(cyl(0.022, 0.16, (0, 0, -0.12), v=12), DARK))
    fl = lathe([(0, -0.13), (0.09, -0.07), (0.145, 0.06), (0.125, 0.20), (0.07, 0.36), (0.02, 0.50), (0, 0.55)], 48); obs.append(give(fl, mat('flame', (1, .6, .2), .5, emit=(1.0, 0.56, 0.16) if NIGHT else (1.0, 0.62, 0.22), es=16.0 if NIGHT else 5.0)))
    pts = [(0.52 * math.cos(t), 0, 1.66 + 0.60 * math.sin(t)) for t in [math.pi * i / 30 for i in range(31)]]; obs.append(give(tube(pts, 0.055), STEEL))
    if NIGHT: ld = bpy.data.lights.new('f', 'POINT'); ld.energy = 95; ld.color = (1.0, .52, .18); ld.shadow_soft_size = .15; lo = link(bpy.data.objects.new('f', ld)); lo.location = (0, -0.2, 0.2); lo.parent = None
    group(obs, rot=(0, 0, math.radians(20))); CAM.update(el=11, fit=1.06)
elif ITEM == 'manual':
    W, H, T = 1.62, 2.16, 0.56; obs = [give(box((W - 0.10, T - 0.14, H - 0.12), (0.03, 0, 0), 0.01), PAPER)]
    for y in (-T / 2 + 0.035, T / 2 - 0.035): obs.append(give(box((W, 0.07, H), (0.04, y, 0), 0.03), LEATHER))
    sp = cyl(T / 2, H, (-W / 2 + 0.05, 0, 0)); sp.scale = (0.42, 1, 1); obs.append(give(sp, LEATHER))
    for z in (-0.72, -0.24, 0.24, 0.72): b = cyl(T / 2 + 0.03, 0.09, (-W / 2 + 0.05, 0, z)); b.scale = (0.46, 1, 1); obs.append(give(b, LEATHER))
    y0 = -T / 2 - 0.006
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        cx, cz = 0.04 + sx * (W / 2 - 0.0), sz * H / 2; c = prism([(cx, cz), (cx - sx * 0.46, cz), (cx, cz - sz * 0.46)], 0.05, 0.012, 2); c.location = (0, y0, 0); obs.append(give(c, STEEL))
    med = lathe([(0, 0.07), (0.30, 0.065), (0.36, 0.10), (0.44, 0.10), (0.47, 0.05), (0.47, 0)]); med.rotation_euler = (math.pi / 2, 0, 0); med.location = (0.04, y0 + 0.02, 0.08); obs.append(give(med, COPPER))
    hd = prism([(-0.22, 0.06), (0.10, 0.06), (0.24, 0.0), (0.24, -0.04), (0.10, -0.08), (-0.22, -0.08)], 0.07, 0.012, 2); hd.location = (0.05, y0 - 0.075, 0.22); obs.append(give(hd, STEEL)); hn = prism([(-0.045, 0.0), (0.045, 0.0), (0.05, -0.42), (-0.05, -0.42)], 0.05, 0.01, 2); hn.location = (0.05, y0 - 0.07, 0.18); obs.append(give(hn, PALE))
    rb = give(box((0.16, 0.02, 0.62), (0.30, 0.0, -H / 2 - 0.16)), RIBBON); obs.append(rb)
    group(obs, rot=(math.radians(-6), math.radians(4), math.radians(26))); CAM.update(el=12)
elif ITEM == 'mark':
    n = 20; pts = []
    for i in range(n):
        for da, r in ((-0.50, 1.22), (-0.27, 1.22), (-0.20, 1.40), (0.20, 1.40), (0.27, 1.22)): a = 2 * math.pi * (i + da) / n; pts.append((r * math.cos(a), r * math.sin(a)))
    gear = give(prism(pts, 0.24, 0.035, 3), COPPER); rim = lathe([(1.0, 0.0), (1.0, 0.18), (1.05, 0.22), (1.14, 0.22), (1.19, 0.17), (1.19, 0.0)]); rim.rotation_euler = (math.pi / 2, 0, 0); rim.location = (0, -0.06, 0); give(rim, COPPER)
    fld = lathe([(0, 0.10), (0.6, 0.095), (1.01, 0.07), (1.01, 0.0), (0, 0)]); fld.rotation_euler = (math.pi / 2, 0, 0); fld.location = (0, -0.09, 0); give(fld, ENAMEL)
    A = [(-0.72, 0.36), (0.36, 0.36), (0.40, 0.31), (0.60, 0.29), (0.88, 0.20), (0.58, 0.12), (0.36, 0.06), (0.22, -0.02), (0.17, -0.14), (0.20, -0.26), (0.40, -0.40), (0.44, -0.52), (-0.50, -0.52), (-0.46, -0.40), (-0.26, -0.26), (-0.23, -0.14), (-0.30, 0.0), (-0.46, 0.10), (-0.72, 0.16)]
    av = give(prism([(x * 0.98 - 0.05, z * 0.98 - 0.12) for x, z in A], 0.16, 0.03, 3), STEEL); av.location = (0, -0.26, 0); rays = []
    for i in range(7): a = math.radians(24 + 22 * i); r0, r1 = 0.42, 0.78 if i % 2 else 0.88; w = 0.075; c, s = math.cos(a), math.sin(a); q = prism([(r0 * c - w * s, r0 * s + w * c), (r0 * c + w * s, r0 * s - w * c), (r1 * c, r1 * s)], 0.06, 0.008, 2); q.location = (-0.05, -0.205, 0.10); rays.append(give(q, PALE))
    group([gear, rim, fld, av] + rays, rot=(0, 0, math.radians(-12))); CAM.update(el=8)
elif ITEM.startswith('plate_'):
    W, H = 2.2, 1.5; fr = give(box((W + 0.24, 0.16, H + 0.24), (0, 0, 0), 0.07, 5), STEEL); pn = box((W, 0.06, H), (0, -0.075, 0), 0.02)
    m = mat('en', (1, 1, 1), 0.16, coat=1.0); N, L = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, ITEM[6:] + '.png')); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (0.5, 0.5, 0); mp.inputs['Scale'].default_value = (1 / W, 1 / H, 1); mp.vector_type = 'POINT'; cx = N.new('ShaderNodeSeparateXYZ'); cb = N.new('ShaderNodeCombineXYZ'); L.new(tc.outputs['Object'], cx.inputs[0]); L.new(cx.outputs['X'], cb.inputs['X']); L.new(cx.outputs['Z'], cb.inputs['Y']); L.new(cb.outputs[0], mp.inputs['Vector']); L.new(mp.outputs[0], t.inputs['Vector']); L.new(t.outputs['Color'], N['Principled BSDF'].inputs['Base Color']); give(pn, m)
    pn.location = (0, 0, 0); pn.data.transform(Matrix.Translation((0, -0.075, 0))) if abs(pn.data.vertices[0].co.y) < 0.05 else None
    group([fr, pn], rot=(0, 0, math.radians(-16))); CAM.update(el=8)
else: raise SystemExit('unknown item ' + ITEM)
# ------------------------------------------------------------------------------------------------ the camera: far and long, so the object is not bent; framed on the object itself
bpy.context.view_layer.update(); pts = []
for o in scn.objects:
    if o.type == 'MESH': pts += [o.matrix_world @ v.co for v in o.data.vertices]
lo_ = Vector([min(p[i] for p in pts) for i in range(3)]); hi_ = Vector([max(p[i] for p in pts) for i in range(3)]); tgt = (lo_ + hi_) / 2
az, el, dist = math.radians(CAM['az']), math.radians(CAM['el']), CAM['dist']; d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
cd = bpy.data.cameras.new('c'); cam = link(bpy.data.objects.new('c', cd)); cam.location = tgt + d * dist; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cd.type = 'ORTHO'; scn.camera = cam; bpy.context.view_layer.update()
inv = cam.matrix_world.inverted(); q = [inv @ p for p in pts]; x0, x1, y0, y1 = min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)
cam.location += cam.matrix_world.to_3x3() @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0)); cd.ortho_scale = max(x1 - x0, y1 - y0) * CAM['fit']
S = max(x1 - x0, y1 - y0) / 3.0
def area(loc, size, energy, color):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = energy * S * S; l.size = size * S; l.color = color; o = link(bpy.data.objects.new('a', l)); o.location = tgt + Vector(loc) * S; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); scn.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; ramp = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sx.inputs[0]); L.new(sx.outputs['Z'], mr.inputs['Value']); L.new(mr.outputs[0], ramp.inputs['Fac']); L.new(ramp.outputs[0], bg.inputs['Color'])
e = ramp.color_ramp.elements
if not NIGHT:
    e[0].color = (0.20, 0.13, 0.07, 1); e[1].color = (1.0, 0.99, 0.97, 1); bg.inputs['Strength'].default_value = 0.50
    area((-5, -6, 7), 3.6, 560, (1.0, 0.96, 0.90)); area((6, -6, 3), 6.0, 130, (0.90, 0.95, 1.0)); area((2.5, 6, 6), 4.0, 300, (1.0, 0.94, 0.86)); area((-1.5, -9, 2.0), 2.4, 90, (1, 0.98, 0.95))
else:
    e[0].color = (0.055, 0.034, 0.022, 1); e[1].color = (0.34, 0.33, 0.40, 1); bg.inputs['Strength'].default_value = 0.95
    area((-5, -5.5, 5.0), 3.4, 520, (1.0, 0.82, 0.58)); area((5, 5, 6), 4.0, 280, (0.66, 0.77, 1.0)); area((6, -6, 3), 5.0, 110, (0.72, 0.82, 1.0)); area((-0.5, -9, 1.5), 3.0, 95, (1.0, 0.90, 0.78))
r = scn.render; r.engine = 'CYCLES'; r.resolution_x = r.resolution_y = SIZE; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
c = scn.cycles; c.samples = SAMPLES; c.use_denoising = True; c.max_bounces = 10; c.transparent_max_bounces = 10; c.caustics_reflective = False; c.caustics_refractive = False; c.film_transparent_glass = True; c.device = 'CPU'
scn.view_settings.view_transform = 'Standard'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('OBJ_THREADS', '2')); r.filepath = OUT; bpy.ops.render.render(write_still=True); print('rendered', ITEM, MODE)
