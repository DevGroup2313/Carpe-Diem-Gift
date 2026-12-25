# Carpe Diem's door: a brass hourglass standing on two blue leather books tooled in gold, rendered in Cycles.
# usage: python cd_scene.py MODE STATE OUT.png [SIZE] [SAMPLES]
#   MODE: day | night      STATE: down (the sand nearly run through) | up (just turned: the sand above, beginning to fall)
#   env CD_LAYER: all (default) | books (the books and their shadows, the hourglass unseen but casting) | glass (the hourglass alone)
import sys, math, os
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[1:]
MODE, STATE, OUT = argv[0], argv[1], argv[2]
SIZE = int(argv[3]) if len(argv) > 3 else 900
SAMPLES = int(argv[4]) if len(argv) > 4 else 96
NIGHT = MODE == 'night'
AZ = float(os.environ.get('CD_AZ', '-98')); EL = float(os.environ.get('CD_EL', '15'))
LAYER = os.environ.get('CD_LAYER', 'all')
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Cinzel-600-flat.ttf')   # Cinzel, with each letter's overlapping parts joined (the overlaps rendered as holes)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col = scn.collection


def link(ob):
    col.objects.link(ob); return ob


def apply_mods(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


def lathe(name, prof, segs=96, z0=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), z + z0)) for k in range(segs)])
    for i in range(len(rings) - 1):
        for k in range(segs):
            try:
                bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me)); smooth(ob); return ob


def box(name, size, loc, bevel=0.0, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object; ob.name = name; ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = ob.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3; m.limit_method = 'ANGLE'; m.harden_normals = True
        apply_mods(ob)
    smooth(ob)
    if rot is not None:
        ob.rotation_euler = rot
    return ob


def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']


def set_in(b, k, v):
    if k in b.inputs:
        b.inputs[k].default_value = v


# ---------------- materials ----------------
m_leather, N, L, B = mat('leather')
set_in(B, 'Base Color', (0.012, 0.035, 0.11, 1)); set_in(B, 'Roughness', 0.58); set_in(B, 'Coat Weight', 0.12); set_in(B, 'Coat Roughness', 0.35)
vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 90
nzl = N.new('ShaderNodeTexNoise'); nzl.inputs['Scale'].default_value = 14; nzl.inputs['Detail'].default_value = 6
add = N.new('ShaderNodeMath'); add.operation = 'ADD'
L.new(vor.outputs['Distance'], add.inputs[0]); L.new(nzl.outputs['Fac'], add.inputs[1])
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.01
L.new(add.outputs[0], bp.inputs['Height']); L.new(bp.outputs['Normal'], B.inputs['Normal'])
# a little wear, lighter where the leather is rubbed
rmp = N.new('ShaderNodeValToRGB'); rmp.color_ramp.elements[0].color = (0.008, 0.026, 0.085, 1); rmp.color_ramp.elements[1].color = (0.022, 0.06, 0.16, 1)
L.new(nzl.outputs['Fac'], rmp.inputs['Fac']); L.new(rmp.outputs['Color'], B.inputs['Base Color'])

m_pages, N, L, B = mat('pages')
set_in(B, 'Base Color', (0.86, 0.81, 0.7, 1)); set_in(B, 'Roughness', 0.85)
wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 260; wv.inputs['Distortion'].default_value = 2
bp2 = N.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = 0.25
L.new(wv.outputs['Fac'], bp2.inputs['Height']); L.new(bp2.outputs['Normal'], B.inputs['Normal'])

m_gold, N, L, B = mat('gold')
set_in(B, 'Base Color', (1.0, 0.72, 0.33, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.22)

# the title's gilt (1114): flat letters of bare metal mirrored the dark room beside the books and read half black; gold leaf on
# leather is duller, so it takes the light from every side, with a little of its own so that every letter reads by Day and by Night
m_gilt, N, L, B = mat('gilt')
set_in(B, 'Base Color', (1.0, 0.74, 0.36, 1)); set_in(B, 'Metallic', 0.45); set_in(B, 'Roughness', 0.46)
set_in(B, 'Emission Color', (1.0, 0.68, 0.28, 1)); set_in(B, 'Emission Strength', 0.30)

m_brass, N, L, B = mat('brass')
set_in(B, 'Base Color', (0.98, 0.7, 0.36, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.26)

m_glass, N, L, B = mat('glass')
set_in(B, 'Base Color', (0.97, 0.98, 1.0, 1)); set_in(B, 'Transmission Weight', 1.0); set_in(B, 'IOR', 1.45); set_in(B, 'Roughness', 0.0)
# shadow rays pass the glass, so the sand inside is lit (Cycles stops lamp light at refracting glass)
lp = N.new('ShaderNodeLightPath'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
out = N['Material Output']
L.new(lp.outputs['Is Shadow Ray'], mx.inputs['Fac']); L.new(B.outputs['BSDF'], mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2])
L.new(mx.outputs['Shader'], out.inputs['Surface'])

m_sand, N, L, B = mat('sand')
set_in(B, 'Base Color', (0.82, 0.62, 0.36, 1)); set_in(B, 'Roughness', 0.92)
nzs = N.new('ShaderNodeTexNoise'); nzs.inputs['Scale'].default_value = 400; nzs.inputs['Detail'].default_value = 4
bps = N.new('ShaderNodeBump'); bps.inputs['Strength'].default_value = 0.3
L.new(nzs.outputs['Fac'], bps.inputs['Height']); L.new(bps.outputs['Normal'], B.inputs['Normal'])


def give(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(m)


# ---------------- the books ----------------
def book(name, W, D, H, loc, rot_z, bands=(0.2, 0.4, 0.6, 0.8), title=None):
    parts = []
    pb = box(name + '_pages', (W - 0.14, D - 0.12, H - 0.1), (0, 0.04, H / 2), 0.01); give(pb, m_pages); parts.append(pb)
    for z in (0.03, H - 0.03):
        bd = box(name + '_board', (W, D, 0.06), (0, 0, z), 0.02); give(bd, m_leather); parts.append(bd)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=H / 2, depth=W, location=(0, -D / 2 + 0.02, H / 2), rotation=(0, math.pi / 2, 0))
    sp = bpy.context.active_object; sp.scale = (1, 0.32, 1); bpy.ops.object.transform_apply(scale=True); smooth(sp); give(sp, m_leather); parts.append(sp)
    # raised bands across the spine, and gold lines between them
    for fb in bands:
        x = -W / 2 + W * fb
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=H / 2 + 0.025, depth=0.07, location=(x, -D / 2 + 0.02, H / 2), rotation=(0, math.pi / 2, 0))
        bb = bpy.context.active_object; bb.scale = (1, 0.36, 1); bpy.ops.object.transform_apply(scale=True); smooth(bb); give(bb, m_leather); parts.append(bb)
        for dx in (-0.06, 0.06):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=H / 2 + 0.008, depth=0.012, location=(x + dx, -D / 2 + 0.02, H / 2), rotation=(0, math.pi / 2, 0))
            gl = bpy.context.active_object; gl.scale = (1, 0.34, 1); bpy.ops.object.transform_apply(scale=True); smooth(gl); give(gl, m_gold); parts.append(gl)
    # a gold rule round the top board, inset from its edge
    inset, t = 0.16, 0.018
    for (sx, sy, lx, ly) in ((W - 2 * inset, t, 0, -D / 2 + inset), (W - 2 * inset, t, 0, D / 2 - inset),
                             (t, D - 2 * inset, -W / 2 + inset, 0), (t, D - 2 * inset, W / 2 - inset, 0)):
        r = box(name + '_rule', (sx, sy, 0.006), (lx, ly, H + 0.0015)); give(r, m_gold); parts.append(r)
    if title:
        fnt = bpy.data.fonts.load(FONT)
        cu = bpy.data.curves.new(name + '_title', 'FONT'); cu.body = title; cu.font = fnt; cu.size = H * 0.5; cu.extrude = 0.006
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = 1.12
        tt = link(bpy.data.objects.new(name + '_title', cu)); tt.data.materials.append(m_gilt)
        tt.location = (0, -D / 2 + 0.02 - H / 2 * 0.32 - 0.004, H / 2); tt.rotation_euler = (math.pi / 2, 0, 0)
        parts.append(tt)
        # two fine gold rules framing the title
        for dz in (-H * 0.3, H * 0.3):
            pass
    root = link(bpy.data.objects.new(name, None))
    for p in parts:
        p.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rot_z)
    return root

b1 = book('book1', 4.4, 3.0, 0.62, (0, 0, 0), math.radians(4))
b2 = book('book2', 3.8, 2.6, 0.5, (0.12, 0.08, 0.62), math.radians(-7), bands=(0.1, 0.9), title='CARPE DIEM')
TOP = 0.62 + 0.5 + 0.004

# the fleur-de-lis in gold on the lower book's spine
try:
    fnt = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    cu = bpy.data.curves.new('lis', 'FONT'); cu.body = '\u269C'; cu.font = fnt; cu.size = 0.42; cu.extrude = 0.012
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    lis = link(bpy.data.objects.new('lis', cu))
    lis.data.materials.append(m_gold)
    lis.parent = b1
    lis.location = (0, -1.5 + 0.02 - 0.105, 0.31)
    lis.rotation_euler = (math.pi / 2, 0, 0)
except Exception as e:
    print('no lis', e)

# ---------------- the hourglass ----------------
HZ = 3.6
plate_prof = [(0.0, 0.0), (1.02, 0.0), (1.07, 0.03), (1.08, 0.09), (1.03, 0.13), (0.96, 0.15), (0.92, 0.2), (0.0, 0.2)]
bot = lathe('bot', plate_prof, z0=TOP)
top = lathe('top', [(r, 0.2 - z) for (r, z) in reversed(plate_prof)], z0=TOP + HZ - 0.2)
cap = lathe('cap', [(1.0, 0.0), (0.98, 0.035), (0.86, 0.075), (0.62, 0.115), (0.36, 0.14), (0.0, 0.15)], z0=TOP + HZ)
fin = lathe('fin', [(0.0, 0.13), (0.13, 0.13), (0.15, 0.16), (0.1, 0.2), (0.085, 0.24), (0.13, 0.29), (0.11, 0.34), (0.05, 0.37), (0.0, 0.38)], segs=48, z0=TOP + HZ)
# the hourglass stays the same both ways up (it is turned over when pressed), so no cap on one end only
for o in (bot, top):
    give(o, m_brass)
bpy.data.objects.remove(fin)
bpy.data.objects.remove(cap)
# three turned columns
col_prof = [(0.07, 0.0), (0.1, 0.04), (0.1, 0.1), (0.065, 0.16), (0.055, 0.5), (0.075, 0.62), (0.055, 0.74), (0.05, 1.3),
            (0.085, 1.42), (0.05, 1.54), (0.05, 2.1), (0.075, 2.22), (0.055, 2.34), (0.055, 2.74), (0.065, 2.74 + 0.0), (0.1, 2.8),
            (0.1, 2.86), (0.07, 2.9)]
for k in range(3):
    a = math.radians(90 + k * 120)
    c = lathe('col%d' % k, [(r, z * (HZ - 0.4) / 2.9) for (r, z) in col_prof], segs=32, z0=TOP + 0.2)   # 1114: they reach the upper plate (they stopped 0.3 short, and it seemed to float)
    c.location = (0.86 * math.cos(a), 0.86 * math.sin(a), 0)
    give(c, m_brass)
# the glass: two bulbs and the neck between, thin walled
gl_prof = []
NZ = 0.2 + (HZ - 0.4) / 2
for i in range(41):
    t = i / 40
    z = 0.2 + t * (HZ - 0.4)
    u = abs(z - NZ) / ((HZ - 0.4) / 2)     # 0 at the neck, 1 at the plates
    r = 0.05 + 0.66 * math.sin(min(1, u) ** 0.9 * math.pi * 0.62) ** 1.3
    if u > 0.93:
        r = r * (1 - (u - 0.93) * 3.2)
    gl_prof.append((max(0.05, r), z))
glass = lathe('glass', gl_prof, segs=96, z0=TOP)
m = glass.modifiers.new('s', 'SOLIDIFY'); m.thickness = 0.022; m.offset = 1.0
give(glass, m_glass)


def inner_r(z):
    """the glass's inner radius at a height above the lower plate"""
    best = None
    for (r, zz) in gl_prof:
        if best is None or abs(zz - z) < abs(best[1] - z):
            best = (r, zz)
    return max(0.0, best[0] - 0.035)

# the sand
def sand_pile(z_base, z_top_edge, peak, name):
    """a mound in the lower bulb: level with the glass at z_top_edge, rising to its peak in the middle"""
    prof = [(0.0, z_base)]
    steps = 14
    for i in range(steps + 1):
        z = z_base + (z_top_edge - z_base) * i / steps
        prof.append((inner_r(z), z))
    redge = inner_r(z_top_edge)
    for i in range(1, 9):
        rr = redge * (1 - i / 8)
        prof.append((max(0.0, rr), z_top_edge + (peak - z_top_edge) * (1 - (rr / redge) ** 1.6)))
    return lathe(name, prof, segs=72, z0=TOP)

def sand_upper(z_neck, z_level, dip, name):
    """the sand above: filling the upper bulb from its neck to a level, its surface dipping to a funnel over the neck"""
    prof = [(0.0, z_neck)]
    steps = 16
    for i in range(1, steps + 1):
        z = z_neck + (z_level - z_neck) * i / steps
        prof.append((inner_r(z), z))
    redge = inner_r(z_level)
    for i in range(1, 9):
        rr = redge * (1 - i / 8)
        prof.append((max(0.0, rr), z_level - dip * (1 - (rr / redge)) ** 1.8))
    return lathe(name, prof, segs=72, z0=TOP)

if STATE == 'down':
    pile = sand_pile(0.24, 0.86, 1.18, 'pile')
    rest = sand_upper(NZ + 0.02, NZ + 0.2, 0.16, 'rest')
    stream_top, stream_bot = NZ, 1.18
else:
    pile = sand_pile(0.24, 0.27, 0.36, 'pile')
    rest = sand_upper(NZ + 0.02, NZ + 0.98, 0.22, 'rest')
    stream_top, stream_bot = NZ, 0.36
for o in (pile, rest):
    give(o, m_sand)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.011, depth=stream_top - stream_bot, location=(0, 0, TOP + (stream_top + stream_bot) / 2))
stream = bpy.context.active_object; stream.name = 'stream'; give(stream, m_sand)

# ---------------- the camera ----------------
target = Vector((0.1, -0.2, 2.25))
camd = bpy.data.cameras.new('cam'); cam = link(bpy.data.objects.new('cam', camd))
az, el, dist = math.radians(AZ), math.radians(EL), float(os.environ.get('CD_DIST', '21'))
cam.location = target + Vector((math.cos(az) * math.cos(el) * dist, math.sin(az) * math.cos(el) * dist, math.sin(el) * dist))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
camd.lens = 85; camd.sensor_width = 36; scn.camera = cam

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
bpy.context.active_object.is_shadow_catcher = True

# ---------------- the light ----------------
def area(name, loc, size, energy, color, tgt=Vector((0, 0, 1.8))):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = link(bpy.data.objects.new(name, ld)); lo.location = loc
    lo.rotation_euler = (tgt - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; bg = wn['Background']
grad = wn.new('ShaderNodeTexGradient'); tcw = wn.new('ShaderNodeTexCoord'); mpw = wn.new('ShaderNodeMapping')
mpw.inputs['Rotation'].default_value = (0, math.radians(90), 0)
wl.new(tcw.outputs['Generated'], mpw.inputs['Vector']); wl.new(mpw.outputs['Vector'], grad.inputs['Vector'])
rr = wn.new('ShaderNodeValToRGB'); wl.new(grad.outputs['Fac'], rr.inputs['Fac']); wl.new(rr.outputs['Color'], bg.inputs['Color'])
if not NIGHT:
    rr.color_ramp.elements[0].color = (0.16, 0.15, 0.14, 1); rr.color_ramp.elements[1].color = (0.96, 0.97, 1.0, 1)
    bg.inputs['Strength'].default_value = 0.45
    area('window', (-8, -7, 9), 6.0, 2200, (1.0, 0.97, 0.93))
    area('fill', (8, -7, 4), 7.0, 450, (0.9, 0.94, 1.0))
    area('rim', (3, 8, 7), 4.0, 1100, (1.0, 0.97, 0.92))
else:
    rr.color_ramp.elements[0].color = (0.004, 0.006, 0.014, 1); rr.color_ramp.elements[1].color = (0.05, 0.07, 0.13, 1)
    bg.inputs['Strength'].default_value = 0.7
    lamp = bpy.data.lights.new('lamp', 'AREA'); lamp.energy = 900; lamp.size = 1.4; lamp.color = (1.0, 0.68, 0.34)
    lo = link(bpy.data.objects.new('lamp', lamp)); lo.location = (-5.2, -3.4, 4.6)
    lo.rotation_euler = (Vector((0, 0, 1.6)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
    area('moon', (5, 7, 8), 4.0, 650, (0.6, 0.7, 1.0))
    area('cool', (8, -6, 4), 5.0, 150, (0.6, 0.7, 1.0))

GLASS_OBS = [o for o in scn.objects if o.name.startswith(('bot', 'top', 'cap', 'fin', 'col', 'glass', 'pile', 'rest', 'stream'))]
BOOK_OBS = [o for o in scn.objects if o.type in ('MESH', 'FONT') and o not in GLASS_OBS and not o.is_shadow_catcher]
if LAYER == 'books':
    for o in GLASS_OBS:
        o.visible_camera = False
elif LAYER == 'glass':
    for o in BOOK_OBS:
        o.visible_camera = False
    # the floor stays for the light it gives back (hidden, the sand inside the glass goes dark), but the camera does not see it, so no shadow is drawn
    for o in scn.objects:
        if getattr(o, 'is_shadow_catcher', False):
            o.visible_camera = False
print('layer', LAYER, 'glass parts', len(GLASS_OBS), 'book parts', len(BOOK_OBS))
r = scn.render
r.engine = 'CYCLES'; r.resolution_x = SIZE; r.resolution_y = SIZE; r.film_transparent = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
scn.cycles.max_bounces = 16; scn.cycles.transmission_bounces = 16; scn.cycles.transparent_max_bounces = 16
scn.cycles.caustics_reflective = False; scn.cycles.caustics_refractive = False
scn.cycles.film_transparent_glass = True; scn.cycles.film_transparent_roughness = 0.1
scn.view_settings.view_transform = 'Standard'
r.filepath = OUT
bpy.ops.render.render(write_still=True)
print('rendered', OUT)
