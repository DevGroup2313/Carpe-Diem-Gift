# Carpe Diem's door, third making (pass 1120; the second making was 1119's fleur_scene2.py): the centre of its own logo as a real object. A fleur-de-lis shelf cast in gilt bronze with
# fields of blue enamel by Day (all gold by Night, as the Night logo is), its outline taken line for line from the logo, holding
# the logo's five books bound in leather: boards that stand proud of the pages, rounded spines, raised bands with gilt fillets,
# the logo's gilt lozenge, headbands and gilt top edges. Lit by a real studio (Blender's own CC0 light), seen three-quarter on.
# usage: python fleur_scene2.py MODE OUT.png [SIZE] [SAMPLES]      MODE: day | night
#   env FL_LAYER: all | base (the shelf alone, the books unseen but casting) | rays
#                 book0..book4: one book, whole. 1119 held the other books out, so a lifted book showed the cut where its
#                 neighbour had hidden it; here the other books are only unseen by the camera (they still cast their shadows
#                 and show in reflections), and the door lays the books with the left-most on top, as this camera sees them.
#                 up0..up4: that book whole as in bookN, raised by FL_LIFT, its neighbours at rest: the book as it looks
#                 lifted (lit where its neighbour no longer shades it); the door fades it in over bookN as the book rises.
#                 lift0..lift4: the shelf alone as in base, with that book raised by FL_LIFT (world units, default 0.14):
#                 the shelf as it looks when that book is lifted (its footprint lit, its reflection and shadow moved).
import sys, math, os, re, random
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
MODE, OUT = argv[0], argv[1]
SIZE = int(argv[2]) if len(argv) > 2 else 1200
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
NIGHT = MODE == 'night'
AZ = float(os.environ.get('FL_AZ', '-104')); EL = float(os.environ.get('FL_EL', '12')); DIST = float(os.environ.get('FL_DIST', '12.2'))
LAYER = os.environ.get('FL_LAYER', 'all')
LIFT = float(os.environ.get('FL_LIFT', '0.14'))
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; col = scn.collection
K = 0.1
def X(x): return (x - 50.0) * K
def Z(y): return (68.0 - y) * K
def link(ob): col.objects.link(ob); return ob
def apply_mods(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
def set_in(b, k, v):
    if k in b.inputs: b.inputs[k].default_value = v
def give(ob, m): ob.data.materials.clear(); ob.data.materials.append(m)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)
def bump(N, L, B, scale, strength, dist=0.002, kind='noise', detail=4):
    t = N.new('ShaderNodeTexNoise' if kind == 'noise' else 'ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value = scale
    if kind == 'noise': t.inputs['Detail'].default_value = detail
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
    L.new(t.outputs['Fac' if kind == 'noise' else 'Distance'], b.inputs['Height']); L.new(b.outputs['Normal'], B.inputs['Normal']); return t

# ---------------- materials ----------------
def gilt_bronze(name, polish):
    m, N, L, B = mat(name)
    set_in(B, 'Base Color', (0.98, 0.74, 0.40, 1) if not NIGHT else (0.95, 0.69, 0.32, 1)); set_in(B, 'Metallic', 1.0)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 26; nz.inputs['Detail'].default_value = 6
    rp = N.new('ShaderNodeMapRange'); rp.inputs['To Min'].default_value = polish; rp.inputs['To Max'].default_value = polish + 0.1
    L.new(nz.outputs['Fac'], rp.inputs['Value']); L.new(rp.outputs['Result'], B.inputs['Roughness'])
    bump(N, L, B, 900, 0.025, 0.001)
    return m
m_bronze = gilt_bronze('bronze', 0.14)
m_satin = gilt_bronze('satin', 0.34)
m_enamel, N, L, B = mat('enamel')
set_in(B, 'Base Color', lin('#145a80')); set_in(B, 'Roughness', 0.05); set_in(B, 'Coat Weight', 1.0); set_in(B, 'Coat Roughness', 0.015)
set_in(B, 'Coat IOR', 1.52); set_in(B, 'Specular IOR Level', 0.5)
bump(N, L, B, 60, 0.015, 0.002)
m_field = m_satin if NIGHT else m_enamel           # by Night the fields are satin gold, as the Night logo is all gold
m_gilt, N, L, B = mat('gilt')                       # gold leaf tooled into leather
set_in(B, 'Base Color', (1.0, 0.77, 0.40, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.3)
bump(N, L, B, 1400, 0.06, 0.0008)
m_edge, N, L, B = mat('gilt_edge')                  # the gilt top edges of the pages
set_in(B, 'Base Color', (0.86, 0.62, 0.30, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.44)
wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 900
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], B.inputs['Normal'])
m_pages, N, L, B = mat('pages')
set_in(B, 'Base Color', (0.92, 0.86, 0.72, 1)); set_in(B, 'Roughness', 0.8)
wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 700; wv.inputs['Distortion'].default_value = 1.2
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.2; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], B.inputs['Normal'])
m_head, N, L, B = mat('headband')
wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 220
rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'; rp.color_ramp.elements[0].color = (0.55, 0.05, 0.06, 1); rp.color_ramp.elements[1].position = 0.5; rp.color_ramp.elements[1].color = (0.95, 0.78, 0.45, 1)
L.new(wv.outputs['Fac'], rp.inputs['Fac']); L.new(rp.outputs['Color'], B.inputs['Base Color']); set_in(B, 'Roughness', 0.6); set_in(B, 'Sheen Weight', 0.5)

def leather(name, light, mid, dark):
    m, N, L, B = mat(name)
    set_in(B, 'Coat Weight', 0.06); set_in(B, 'Coat Roughness', 0.38); set_in(B, 'Specular IOR Level', 0.36)
    lc, mc, dc = [tuple(v * 0.5 for v in lin(h)[:3]) + (1.0,) for h in (light, mid, dark)]
    soft = tuple(mc[k] * 0.62 + lc[k] * 0.38 for k in range(3)) + (1.0,)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 34; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = 0.5
    rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = 0.3; rp.color_ramp.elements[0].color = tuple(mc[k] * 0.72 + dc[k] * 0.28 for k in range(3)) + (1.0,)
    rp.color_ramp.elements[1].position = 0.75; rp.color_ramp.elements[1].color = soft
    geo = N.new('ShaderNodeNewGeometry'); pm = N.new('ShaderNodeMath'); pm.operation = 'MULTIPLY_ADD'
    pm.inputs[1].default_value = 0.9; pm.inputs[2].default_value = -0.38
    L.new(geo.outputs['Pointiness'], pm.inputs[0])
    mix = N.new('ShaderNodeMath'); mix.operation = 'ADD'; mix.use_clamp = True
    L.new(nz.outputs['Fac'], mix.inputs[0]); L.new(pm.outputs['Value'], mix.inputs[1])
    L.new(mix.outputs['Value'], rp.inputs['Fac']); L.new(rp.outputs['Color'], B.inputs['Base Color'])
    rg = N.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.52; rg.inputs['To Max'].default_value = 0.7
    L.new(nz.outputs['Fac'], rg.inputs['Value']); L.new(rg.outputs['Result'], B.inputs['Roughness'])
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 900
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 260; n2.inputs['Detail'].default_value = 2
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(vor.outputs['Distance'], ad.inputs[0]); L.new(n2.outputs['Fac'], ad.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.16; bp.inputs['Distance'].default_value = 0.0008
    L.new(ad.outputs['Value'], bp.inputs['Height']); L.new(bp.outputs['Normal'], B.inputs['Normal'])
    return m

# ---------------- the fleur-de-lis, line for line from the logo ----------------
def path_segments(d):
    toks = re.findall(r'[MLCQZ]|-?\d*\.?\d+', d); i = 0; cmd = None; cur = start = None; segs = []
    def nums(n): return [float(t) for t in toks[i:i + n]]
    while i < len(toks):
        t = toks[i]
        if t in 'MLCQZ': cmd = t; i += 1
        if cmd == 'M': cur = start = tuple(nums(2)); i += 2; cmd = 'L'
        elif cmd == 'L': p = tuple(nums(2)); i += 2; segs.append((cur, (cur[0] + (p[0] - cur[0]) / 3, cur[1] + (p[1] - cur[1]) / 3), (cur[0] + 2 * (p[0] - cur[0]) / 3, cur[1] + 2 * (p[1] - cur[1]) / 3), p)); cur = p
        elif cmd == 'C': v = nums(6); i += 6; segs.append((cur, (v[0], v[1]), (v[2], v[3]), (v[4], v[5]))); cur = (v[4], v[5])
        elif cmd == 'Q': v = nums(4); i += 4; q = (v[0], v[1]); p = (v[2], v[3]); segs.append((cur, (cur[0] + 2 / 3 * (q[0] - cur[0]), cur[1] + 2 / 3 * (q[1] - cur[1])), (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1])), p)); cur = p
        elif cmd == 'Z':
            if cur != start: segs.append((cur, cur, start, start))
            cur = start; cmd = None
        else: i += 1
    return segs

def shape(name, d, depth, y_front, bevel, offset, m, res=8):
    segs = path_segments(d)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = max(0.0005, depth / 2 - bevel); cu.bevel_depth = bevel; cu.bevel_resolution = res; cu.offset = offset - bevel; cu.resolution_u = 48
    sp = cu.splines.new('BEZIER'); n = len(segs); sp.bezier_points.add(n - 1); sp.use_cyclic_u = True
    for k, (p0, c1, c2, p3) in enumerate(segs):
        bp = sp.bezier_points[k]; bp.handle_left_type = bp.handle_right_type = 'FREE'
        bp.co = (X(p0[0]), Z(p0[1]), 0); bp.handle_right = (X(c1[0]), Z(c1[1]), 0); pc2 = segs[k - 1][2]; bp.handle_left = (X(pc2[0]), Z(pc2[1]), 0)
    ob = link(bpy.data.objects.new(name, cu)); ob.rotation_euler = (math.pi / 2, 0, 0); ob.location = (0, y_front + depth / 2, 0)
    cu.materials.append(m); return ob

PET_L = "M46.8,52.5 C46.2,47.6 43.2,42.4 38.6,41.4 C34.2,40.4 30.6,43.6 31,47.6 C31.3,50.6 33.8,52.4 36.2,51.6 C34.6,51 33.8,49.6 34.2,48.2 C34.8,46.2 37.2,45.6 39.4,46.8 C42,48.2 43.8,50.6 44.6,52.5 Z"
PET_R = "M53.2,52.5 C53.8,47.6 56.8,42.4 61.4,41.4 C65.8,40.4 69.4,43.6 69,47.6 C68.7,50.6 66.2,52.4 63.8,51.6 C65.4,51 66.2,49.6 65.8,48.2 C65.2,46.2 62.8,45.6 60.6,46.8 C58,48.2 56.2,50.6 55.4,52.5 Z"
BAR = "M41.6,52.6 L58.4,52.6 Q59.8,52.6 59.8,54 L59.8,54.9 Q59.8,56.3 58.4,56.3 L41.6,56.3 Q40.2,56.3 40.2,54.9 L40.2,54 Q40.2,52.6 41.6,52.6 Z"
TIP = "M47.8,56.3 L52.2,56.3 C52.6,60.4 51.8,64.6 50,68 C48.2,64.6 47.4,60.4 47.8,56.3 Z"
SHELF_FRONT, SHELF_D = -0.66, 1.32
PET_FRONT, PET_D = 0.34, 0.3
FLEUR = []
# gilt bronze bodies with rounded, polished edges, and a field of enamel set into each face, a little proud of it
FLEUR.append(shape('petal_l', PET_L, PET_D, PET_FRONT, 0.034, 0.0, m_bronze))
FLEUR.append(shape('petal_r', PET_R, PET_D, PET_FRONT, 0.034, 0.0, m_bronze))
FLEUR.append(shape('tip', TIP, 0.28, 0.36, 0.03, 0.0, m_bronze))
FLEUR.append(shape('shelf', BAR, SHELF_D, SHELF_FRONT, 0.042, 0.0, m_bronze))
def to_mesh(ob):
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.convert(target='MESH'); ob = bpy.context.view_layer.objects.active; ob.select_set(False); return ob
def field(name, d, front, inset):
    f = to_mesh(shape(name, d, 0.03, front - 0.012, 0.01, -inset, m_field, 4))
    cut = to_mesh(shape(name + '_cut', d, 0.6, front - 0.3, 0.0, -0.016, m_field, 1))
    md = f.modifiers.new('clip', 'BOOLEAN'); md.operation = 'INTERSECT'; md.object = cut; md.solver = 'EXACT'; apply_mods(f)
    bpy.data.objects.remove(cut, do_unlink=True); smooth(f); FLEUR.append(f)
field('petal_l_f', PET_L, PET_FRONT, 0.038); field('petal_r_f', PET_R, PET_FRONT, 0.038)
field('tip_f', TIP, 0.36, 0.034); field('shelf_f', BAR, SHELF_FRONT, 0.055)
SHELF_TOP = Z(52.6)

# ---------------- the five books, as the logo has them ----------------
BOOKS = [(43.17, 45.67, 36.45, ('#b02a37', '#7c0e1c', '#3a050e')), (45.85, 48.6, 33.05, ('#3560a8', '#1f3a72', '#0d1e40')),
         (48.78, 51.18, 35.25, ('#a8823a', '#7c5a22', '#3d2a0c')), (51.36, 54.21, 32.25, ('#33764c', '#1f4a2c', '#0b2013')),
         (54.39, 56.84, 37.05, ('#5e4288', '#3a2456', '#1a0e2c'))]
DEPTH, SPINE_Y, BT, SQ = 0.86, -0.54, 0.019, 0.016

def cyl(name, r, h, loc, squash, m, verts=64, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = (1, squash, 1); bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 4; md.limit_method = 'ANGLE'; apply_mods(o)
    smooth(o); give(o, m); return o
def box(name, size, loc, m, bevel=0.0, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'; apply_mods(o)
    smooth(o); give(o, m); return o
def lozenge(name, w, h, th, m):
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((0, 0, h), (w, 0, 0), (0, 0, -h), (-w, 0, 0))]; f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, -th, 0), verts=[v for v in ext['geom'] if isinstance(v, bmesh.types.BMVert)])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me))
    md = o.modifiers.new('b', 'BEVEL'); md.width = th * 0.45; md.segments = 2; apply_mods(o); give(o, m); return o

BOOK_ROOTS = []
for i, (x0, x1, ytop, cols) in enumerate(BOOKS):
    lm = leather('leather%d' % i, *cols)
    T = (x1 - x0) * K - 0.006; xc = (X(x0) + X(x1)) / 2; H = Z(ytop) - SHELF_TOP - 0.008; z0 = SHELF_TOP + 0.002
    ys = SPINE_Y + [0.0, 0.035, -0.012, 0.022, 0.05][i]
    parts = []
    # the pages, standing in from the boards at head, tail and fore-edge; gilt along the top
    pg = box('pages%d' % i, (T - 2 * BT - 0.004, DEPTH - 0.06 - SQ, H - 2 * SQ), (xc, ys + 0.06 + (DEPTH - 0.06 - SQ) / 2, z0 + H / 2), m_pages, 0.003)
    pg.data.materials.append(m_edge)
    for f in pg.data.polygons:
        if f.normal.z > 0.9: f.material_index = 1
    parts.append(pg)
    # the boards, covered in the leather
    for sx in (-1, 1):
        parts.append(box('board%d%d' % (i, sx), (BT, DEPTH - 0.02, H), (xc + sx * (T / 2 - BT / 2), ys + 0.02 + (DEPTH - 0.02) / 2, z0 + H / 2), lm, 0.0065, 3))
    # the rounded spine, a little proud of the boards, with its joints
    parts.append(cyl('spine%d' % i, T / 2, H, (xc, ys + T * 0.5 * 0.5, z0 + H / 2), 0.5, lm, 72))
    # raised bands where the logo has them (two below the head, one above the tail), each between gilt fillets
    for j, yb in enumerate((ytop + 1.81, ytop + 2.66, 50.66)):
        zb = Z(yb)
        parts.append(cyl('band%d%d' % (i, j), T / 2 + 0.013, 0.034, (xc, ys + T * 0.25, zb), 0.56, lm, 72, 0.011))
        for e in (-0.03, 0.03):
            parts.append(cyl('fil%d%d%d' % (i, j, e > 0), T / 2 + 0.0028, 0.0045, (xc, ys + T * 0.25, zb + e), 0.515, m_gilt, 64))
    # gilt lines at head and tail
    for zz in (z0 + H - 0.045, z0 + H - 0.058, z0 + 0.05, z0 + 0.063):
        parts.append(cyl('line%d_%d' % (i, int(zz * 1000)), T / 2 + 0.0022, 0.0032, (xc, ys + T * 0.25, zz), 0.512, m_gilt, 64))
    # the logo's gilt lozenge, tooled between the bands
    dz = (Z(ytop + 4.15) + Z(ytop + 5.95)) / 2
    lz = lozenge('loz%d' % i, T * 0.22, 0.085, 0.01, m_gilt); lz.location = (xc, ys + T * 0.25 - T * 0.5 * 0.5 + 0.002, dz); parts.append(lz)
    # the headband at the head of the spine
    parts.append(cyl('hb%d' % i, T / 2 - BT - 0.004, 0.016, (xc, ys + T * 0.25 + 0.03, z0 + H - SQ + 0.006), 0.55, m_head, 48))
    root = link(bpy.data.objects.new('book%d' % i, None)); root.location = (xc, ys, z0)
    for p in parts:
        p.location = p.location - Vector((xc, ys, z0)); p.parent = root
    root.rotation_euler = (0, math.radians(random.uniform(-0.8, 0.8)), math.radians(random.uniform(-1.6, 1.6)))
    BOOK_ROOTS.append(root)

# ---------------- the logo's gilt rays, as blades of gilt bronze behind the shelf (their own layer) ----------------
RAYS = []
if LAYER == 'rays':
    cx, cz, n = 0.0, 1.8, 24
    for k in range(n):
        a = 2 * math.pi * k / n + math.pi / n; long_ = k % 2 == 0
        r0, r1, w, h = 1.3, (2.55 if long_ else 2.12), (0.046 if long_ else 0.033), 0.026
        c, s_ = math.cos(a), math.sin(a); px, pz = -s_, c
        bm = bmesh.new()
        v = [bm.verts.new((cx + c * r0 + px * w, 0.0, cz + s_ * r0 + pz * w)), bm.verts.new((cx + c * r0 - px * w, 0.0, cz + s_ * r0 - pz * w)),
             bm.verts.new((cx + c * r0, -h, cz + s_ * r0)), bm.verts.new((cx + c * r1, 0.0, cz + s_ * r1))]
        bm.faces.new((v[0], v[2], v[3])); bm.faces.new((v[2], v[1], v[3])); bm.faces.new((v[1], v[0], v[3])); bm.faces.new((v[0], v[1], v[2]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('ray%d' % k); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new('ray%d' % k, me)); give(o, m_satin)
        o.location = (0, 0.6, 0); RAYS.append(o)

# ---------------- the wall behind, which only catches the shadow ----------------
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0.68, 0), rotation=(math.pi / 2, 0, 0))
wall = bpy.context.active_object; wall.is_shadow_catcher = True

# ---------------- the camera ----------------
target = Vector((0.02, 0, 1.8))
camd = bpy.data.cameras.new('cam'); cam = link(bpy.data.objects.new('cam', camd))
az, el = math.radians(AZ), math.radians(EL)
cam.location = target + Vector((math.cos(az) * math.cos(el) * DIST, math.sin(az) * math.cos(el) * DIST, math.sin(el) * DIST))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
camd.lens = 85; camd.sensor_width = 36; scn.camera = cam

# ---------------- the light: a real studio for reflections, and soft lamps ----------------
def area(name, loc, size, energy, color, tgt=Vector((0, 0, 1.8))):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = link(bpy.data.objects.new(name, ld)); lo.location = loc; lo.rotation_euler = (tgt - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; bg = wn['Background']
env = wn.new('ShaderNodeTexEnvironment'); hdr_dir = os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'studiolights', 'world')
env.image = bpy.data.images.load(os.path.join(hdr_dir, os.environ.get('FL_HDR', 'night.exr' if NIGHT else 'studio.exr')))
tc = wn.new('ShaderNodeTexCoord'); mp = wn.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(float(os.environ.get('FL_HDR_ROT', '-60'))))
wl.new(tc.outputs['Generated'], mp.inputs['Vector']); wl.new(mp.outputs['Vector'], env.inputs['Vector']); wl.new(env.outputs['Color'], bg.inputs['Color'])
if not NIGHT:
    bg.inputs['Strength'].default_value = 0.9
    area('key', (-6.0, -8.5, 7.5), 5.0, 1700, (1.0, 0.97, 0.92))
    area('rim', (4.5, -1.5, 8.5), 2.5, 420, (1.0, 0.98, 0.95))
    area('side', (7.5, -3.0, 4.5), 2.0, 900, (1.0, 0.97, 0.92))
    area('fill', (8.0, -7.0, 2.5), 6.0, 160, (0.92, 0.95, 1.0))
else:
    bg.inputs['Strength'].default_value = float(os.environ.get('FL_NIGHT_ENV', '1.2'))
    area('back', (1.5, 3.5, 8.0), 3.0, 300, (1.0, 0.8, 0.55))
    area('lamp', (-4.4, -5.2, 4.6), 1.6, 900, (1.0, 0.72, 0.40))
    area('moon', (5.0, -2.0, 7.5), 3.0, 230, (0.72, 0.78, 1.0))
    area('glow', (2.0, -7.0, 1.0), 4.0, 90, (1.0, 0.75, 0.45))

if LAYER == 'rays':
    # the rays alone, on a wider canvas at the same scale (they reach past the shelf's picture); the shelf neither seen nor shading them
    for o in list(scn.objects):
        if o.type in ('MESH', 'CURVE') and o not in RAYS and not getattr(o, 'is_shadow_catcher', False):
            o.visible_camera = False; o.visible_shadow = False
    camd.sensor_width = 36 * 1.35; SIZE = int(round(SIZE * 1.35))
if LAYER == 'base' or LAYER.startswith('lift'):
    for rt in BOOK_ROOTS:
        for c in rt.children: c.visible_camera = False
    if LAYER.startswith('lift'):
        up = [rt for rt in BOOK_ROOTS if rt.name == 'book' + LAYER[4:]][0]
        up.location.z += LIFT
elif LAYER.startswith('book') or LAYER.startswith('up'):
    nm = LAYER if LAYER.startswith('book') else 'book' + LAYER[2:]
    one = [rt for rt in BOOK_ROOTS if rt.name == nm][0]
    if LAYER.startswith('up'): one.location.z += LIFT
    keep = set(one.children)
    books = set(c for rt in BOOK_ROOTS for c in rt.children)
    for o in list(scn.objects):
        if o.type in ('MESH', 'CURVE') and o not in keep:
            if getattr(o, 'is_shadow_catcher', False) or o in books: o.visible_camera = False
            else: o.is_holdout = True

r = scn.render
if (LAYER.startswith('book') or LAYER.startswith('up') or LAYER.startswith('lift')) and os.environ.get('FL_BORDER', '1') == '1':
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    pts = []
    name = LAYER if LAYER.startswith('book') else 'book' + (LAYER[2:] if LAYER.startswith('up') else LAYER[4:])
    for c in [rt for rt in BOOK_ROOTS if rt.name == name][0].children:
        for v in c.bound_box: pts.append(world_to_camera_view(scn, cam, c.matrix_world @ Vector(v)))
    if LAYER.startswith('lift') or LAYER.startswith('up'):
        # the book at rest as well (its footprint) and the shelf's front edge below it
        for c in [rt for rt in BOOK_ROOTS if rt.name == name][0].children:
            for v in c.bound_box: pts.append(world_to_camera_view(scn, cam, (c.matrix_world @ Vector(v)) - Vector((0, 0, LIFT))))
        bx = [rt for rt in BOOK_ROOTS if rt.name == name][0].location.x
        pts.append(world_to_camera_view(scn, cam, Vector((bx, SHELF_FRONT, SHELF_TOP - 0.06))))
    m = 0.045 if LAYER.startswith('lift') else 0.03
    r.use_border = True; r.use_crop_to_border = False
    r.border_min_x = max(0, min(p.x for p in pts) - m); r.border_max_x = min(1, max(p.x for p in pts) + m)
    r.border_min_y = max(0, min(p.y for p in pts) - m); r.border_max_y = min(1, max(p.y for p in pts) + m)
r.engine = 'CYCLES'; r.resolution_x = SIZE; r.resolution_y = SIZE; r.film_transparent = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True; scn.cycles.max_bounces = 12
scn.cycles.caustics_reflective = False; scn.cycles.caustics_refractive = False
try:
    scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print('look', e)
r.filepath = OUT
bpy.ops.render.render(write_still=True)
print('rendered', OUT)
if LAYER.startswith('book') or LAYER.startswith('lift') or LAYER.startswith('up') or LAYER == 'base':
    # where the book stands on the picture: its box at rest and lifted, for the door's own measure of the lift
    from bpy_extras.object_utils import world_to_camera_view
    name = LAYER if LAYER.startswith('book') else ('book' + LAYER[4:] if LAYER.startswith('lift') else ('book' + LAYER[2:] if LAYER.startswith('up') else 'book0'))
    rt = [r_ for r_ in BOOK_ROOTS if r_.name == name][0]
    lo = world_to_camera_view(scn, cam, rt.matrix_world.translation)
    hi = world_to_camera_view(scn, cam, rt.matrix_world.translation + Vector((0, 0, LIFT)))
    print('LIFTPX', name, round((hi.y - lo.y) * SIZE, 2), 'of', SIZE)
