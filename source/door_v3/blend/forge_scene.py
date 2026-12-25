# The Forge's door: its anvil, hammer, glowing bar and gold sunburst, rendered in Cycles.
# usage: python forge_scene.py MODE VARIANT OUT.png [SIZE] [SAMPLES]
#   MODE: day | night      VARIANT: full | nohammer | hammer (the hammer alone, the rest held out)
import sys, math
import bpy, bmesh
from mathutils import Vector, Matrix

argv = sys.argv[1:]
MODE, VARIANT, OUT = argv[0], argv[1], argv[2]
SIZE = int(argv[3]) if len(argv) > 3 else 900
SAMPLES = int(argv[4]) if len(argv) > 4 else 96
NIGHT = MODE == 'night'
import os
AZ = float(os.environ.get('FORGE_AZ', '-105')); EL = float(os.environ.get('FORGE_EL', '20'))
EXPO = float(os.environ.get('FORGE_EXPO', '0'))

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col_main = scn.collection


def hull_obj(name, pts):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(Vector(p)) for p in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    col_main.objects.link(ob)
    return ob


def rect(x0, x1, y0, y1, z):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def circle(cx, cz, r, x, n=24, squash=1.0):
    return [(x, r * math.cos(2 * math.pi * i / n) * squash, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def apply_mods(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def boolean(ob, cutter, op='DIFFERENCE'):
    m = ob.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'EXACT'
    apply_mods(ob)


def smooth_shade(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


# ---------------- the anvil (London pattern): face and heel, step, horn, waist, feet, fused as one casting ----------------
parts = []
parts.append(hull_obj('face', rect(-4.2, 3.0, -1.25, 1.25, 3.86) + rect(-4.2, 3.0, -1.25, 1.25, 3.2)
                      + [(-4.35, -1.05, 3.86), (-4.35, 1.05, 3.86), (-4.35, -1.0, 3.5), (-4.35, 1.0, 3.5)]))
parts.append(hull_obj('step', rect(2.9, 3.95, -1.02, 1.02, 3.64) + rect(2.9, 3.95, -1.0, 1.0, 3.0)))
horn = circle(3.05, 0.0, 0.64, 3.7, 28, 1.0)
horn = [(x, y, z + 3.0) for (x, y, z) in horn]
tip = [(7.7, 0.05 * math.cos(a), 3.42 + 0.05 * math.sin(a)) for a in [i * math.pi / 4 for i in range(8)]]
mid = [(5.6, 0.36 * math.cos(2 * math.pi * i / 20), 3.24 + 0.36 * math.sin(2 * math.pi * i / 20)) for i in range(20)]
parts.append(hull_obj('horn1', horn + mid))
parts.append(hull_obj('horn2', mid + tip))
parts.append(hull_obj('waistT', rect(-2.7, 2.7, -1.02, 1.02, 3.25) + rect(-1.6, 1.45, -0.74, 0.74, 2.05)))
parts.append(hull_obj('waistB', rect(-1.6, 1.45, -0.74, 0.74, 2.05) + rect(-2.45, 2.25, -1.12, 1.12, 1.0)))
feet = hull_obj('feet', rect(-3.35, 3.05, -1.58, 1.58, 0.0) + rect(-2.65, 2.45, -1.22, 1.22, 1.06))
parts.append(feet)
# the arches that leave four feet
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.25, depth=6, location=(-0.1, 0, -0.55), rotation=(math.pi / 2, 0, 0))
arch1 = bpy.context.active_object
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.78, depth=9, location=(-0.1, 0, -0.42), rotation=(0, math.pi / 2, 0))
arch2 = bpy.context.active_object
boolean(feet, arch1); boolean(feet, arch2)
bpy.data.objects.remove(arch1); bpy.data.objects.remove(arch2)

for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
anvil = bpy.context.active_object
anvil.name = 'anvil'
m = anvil.modifiers.new('remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.05
m = anvil.modifiers.new('smooth', 'SMOOTH'); m.factor = 1.0; m.iterations = 24
apply_mods(anvil)
smooth_shade(anvil)

# the face: a hardened steel plate, ground bright, its hardy and pritchel holes
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.62, 0, 3.875))
plate = bpy.context.active_object; plate.name = 'plate'
plate.scale = (7.1, 2.44, 0.2)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.45, 0, 3.8))
hh = bpy.context.active_object; hh.scale = (0.34, 0.34, 1.0); bpy.ops.object.transform_apply(scale=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.12, depth=1.0, location=(-2.75, 0, 3.8))
ph = bpy.context.active_object
boolean(plate, hh); boolean(plate, ph)
boolean(anvil, hh); boolean(anvil, ph)
bpy.data.objects.remove(hh); bpy.data.objects.remove(ph)
mb = plate.modifiers.new('bevel', 'BEVEL'); mb.width = 0.035; mb.segments = 3; mb.limit_method = 'ANGLE'; mb.harden_normals = True
apply_mods(plate); smooth_shade(plate)

# ---------------- the bar on the face, hot from the fire ----------------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.55, -0.15, 4.06))
bar = bpy.context.active_object; bar.name = 'bar'
bar.scale = (2.3, 0.34, 0.2); bar.rotation_euler = (0, 0, math.radians(-14))
bpy.ops.object.transform_apply(scale=True, rotation=True)
mb = bar.modifiers.new('bevel', 'BEVEL'); mb.width = 0.07; mb.segments = 4
apply_mods(bar); smooth_shade(bar)

# ---------------- the hammer: a cross-peen head in polished steel, a hickory handle ----------------
hammer_parts = []
head = hull_obj('head', [(-0.5, y, z) for y in (-0.27, 0.27) for z in (-0.27, 0.27)]
                + [(0.42, y, z) for y in (-0.27, 0.27) for z in (-0.22, 0.22)]
                + [(0.95, y, z) for y in (-0.27, 0.27) for z in (-0.05, 0.05)])
# the striking face, a short round boss
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.3, depth=0.36, location=(-0.62, 0, 0), rotation=(0, math.pi / 2, 0))
boss = bpy.context.active_object
mb = head.modifiers.new('u', 'BOOLEAN'); mb.operation = 'UNION'; mb.object = boss; mb.solver = 'EXACT'
apply_mods(head); bpy.data.objects.remove(boss)
mb = head.modifiers.new('bevel', 'BEVEL'); mb.width = 0.04; mb.segments = 3; mb.limit_method = 'ANGLE'; mb.harden_normals = True
apply_mods(head); smooth_shade(head)
# the handle, an oval taper, its swell at the grip
hp = []
for i in range(13):
    t = i / 12.0
    z = -0.25 - t * 3.6
    rx = 0.13 + 0.05 * math.sin(t * math.pi) + 0.03 * t
    ry = 0.085 + 0.03 * math.sin(t * math.pi) + 0.02 * t
    for k in range(16):
        a = 2 * math.pi * k / 16
        hp.append((rx * math.cos(a) * 0.9, ry * math.sin(a) * 1.0 + 0, z))
handle = hull_obj('handle', hp + [(0, 0, 0.3)])
handle.scale = (1, 1, 1)
mh = handle.modifiers.new('sub', 'SUBSURF'); mh.levels = 2
apply_mods(handle); smooth_shade(handle)
head.select_set(False); handle.select_set(False)
hammer = bpy.data.objects.new('hammer', None); col_main.objects.link(hammer)
head.parent = hammer; handle.parent = hammer
# leaning against the anvil: its head on the floor before the heel, the handle resting on the heel's front edge
hammer.scale = (1.22, 1.22, 1.22)
H = Vector((-2.35, -2.95, 0.34)); R = Vector((-3.55, -1.46, 3.5))
hammer.rotation_euler = (R - H).normalized().to_track_quat('-Z', 'Y').to_euler()
hammer.location = H
bpy.context.view_layer.update()
mz = min((head.matrix_world @ v.co).z for v in head.data.vertices)
hammer.location = H - Vector((0, 0, mz - 0.004))
bpy.context.view_layer.update()

# ---------------- the sunburst behind: ridged gold rays round a disc, as the seal's ----------------
def sunburst(n=28, r_in=1.9, r_long=5.0, r_short=3.9, ridge=0.45):
    me = bpy.data.meshes.new('sun'); bm = bmesh.new()
    for i in range(n):
        a = 2 * math.pi * i / n
        if math.sin(a) < -0.2:
            continue   # a rising sun: the rays stand above the anvil's face, none beneath it
        rl = r_long if i % 2 == 0 else r_short
        w = (math.pi / n) * (1.0 if i % 2 == 0 else 0.82)
        p0 = bm.verts.new((r_in * math.cos(a - w), r_in * math.sin(a - w), 0))
        p1 = bm.verts.new((r_in * math.cos(a + w), r_in * math.sin(a + w), 0))
        c0 = bm.verts.new((r_in * 0.98 * math.cos(a), r_in * 0.98 * math.sin(a), ridge))
        tp = bm.verts.new((rl * math.cos(a), rl * math.sin(a), 0.02))
        bm.faces.new((p0, tp, c0)); bm.faces.new((c0, tp, p1))
        b0 = bm.verts.new((r_in * math.cos(a - w), r_in * math.sin(a - w), -0.08))
        b1 = bm.verts.new((r_in * math.cos(a + w), r_in * math.sin(a + w), -0.08))
        bt = bm.verts.new((rl * math.cos(a), rl * math.sin(a), -0.06))
        bm.faces.new((b1, bt, b0))
        bm.faces.new((p0, b0, bt, tp)); bm.faces.new((tp, bt, b1, p1))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('sun', me); col_main.objects.link(ob)
    return ob

sun = sunburst()
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.95, depth=0.26, location=(0, 0, 0.05))
disc = bpy.context.active_object; disc.name = 'disc'
mb = disc.modifiers.new('bevel', 'BEVEL'); mb.width = 0.12; mb.segments = 6
apply_mods(disc); smooth_shade(disc)
bpy.ops.mesh.primitive_torus_add(major_radius=1.99, minor_radius=0.08, major_segments=96, minor_segments=12, location=(0, 0, 0.12))
ring = bpy.context.active_object; ring.name = 'ring'; smooth_shade(ring)
bpy.ops.mesh.primitive_torus_add(major_radius=1.25, minor_radius=0.05, major_segments=96, minor_segments=12, location=(0, 0, 0.2))
ring2 = bpy.context.active_object; ring2.name = 'ring2'; smooth_shade(ring2)
halo = bpy.data.objects.new('halo', None); col_main.objects.link(halo)
for o in (sun, disc, ring, ring2):
    o.parent = halo

# ---------------- the camera ----------------
target = Vector((1.35, 0.0, 2.65))
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); col_main.objects.link(cam)
az, el, dist = math.radians(AZ), math.radians(EL), 34.0
cam.location = target + Vector((math.cos(az) * math.cos(el) * dist, math.sin(az) * math.cos(el) * dist, math.sin(el) * dist))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam_d.lens = 85; cam_d.sensor_width = 36
scn.camera = cam
# the halo stands behind the anvil, facing the camera
back = (target - cam.location).normalized()
halo.location = Vector((0.2, 0.0, 3.6)) + back * 3.2
halo.rotation_euler = (-back).to_track_quat('Z', 'Y').to_euler()
halo.scale = (1.05, 1.05, 1.05)

# ---------------- the floor that only catches the shadow ----------------
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
floor = bpy.context.active_object; floor.name = 'floor'
floor.is_shadow_catcher = True

# ---------------- materials ----------------
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']

def set_in(bsdf, key, val):
    if key in bsdf.inputs:
        bsdf.inputs[key].default_value = val

# the navy enamel of the body, with the faint pitting of a casting under its paint
m_navy, N, L, B = mat('navy')
set_in(B, 'Base Color', (0.006, 0.018, 0.058, 1)); set_in(B, 'Roughness', 0.36); set_in(B, 'Metallic', 0.0)
set_in(B, 'Coat Weight', 0.8); set_in(B, 'Coat Roughness', 0.1)
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 8
bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.08; bump.inputs['Distance'].default_value = 0.02
L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], B.inputs['Normal'])
anvil.data.materials.append(m_navy)

# the ground steel of the face, its fine grinding lines
m_face, N, L, B = mat('face')
set_in(B, 'Base Color', (0.78, 0.79, 0.81, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.17)
set_in(B, 'Anisotropic', 0.6)
wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 140; wv.inputs['Distortion'].default_value = 4
wv.bands_direction = 'X'
mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.12; mr.inputs['To Max'].default_value = 0.24
L.new(wv.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], B.inputs['Roughness'])
plate.data.materials.append(m_face)

# the hot bar: a yellow heart, orange skin, dark scale at its ends
m_bar, N, L, B = mat('bar')
set_in(B, 'Base Color', (0.08, 0.04, 0.03, 1)); set_in(B, 'Roughness', 0.6)
geo = N.new('ShaderNodeNewGeometry')
sep = N.new('ShaderNodeTexCoord')
grad = N.new('ShaderNodeTexGradient'); grad.gradient_type = 'SPHERICAL'
mapn = N.new('ShaderNodeMapping'); mapn.inputs['Scale'].default_value = (0.55, 2.4, 3.0)
L.new(sep.outputs['Object'], mapn.inputs['Vector']); L.new(mapn.outputs['Vector'], grad.inputs['Vector'])
ramp = N.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.6, 0.06, 0.0, 1)
ramp.color_ramp.elements[1].position = 0.8; ramp.color_ramp.elements[1].color = (1.0, 0.6, 0.1, 1)
e = ramp.color_ramp.elements.new(0.35); e.color = (1.0, 0.28, 0.02, 1)
L.new(grad.outputs['Fac'], ramp.inputs['Fac'])
L.new(ramp.outputs['Color'], B.inputs['Emission Color'])
set_in(B, 'Emission Strength', 4.2 if NIGHT else 3.0)
bar.data.materials.append(m_bar)

# polished steel for the hammer's head
m_steel, N, L, B = mat('steel')
set_in(B, 'Base Color', (0.44, 0.45, 0.48, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.3)
head.data.materials.append(m_steel)

# hickory: long grain, waxed
m_wood, N, L, B = mat('wood')
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, 0.35)
L.new(tc.outputs['Object'], mp.inputs['Vector'])
wvn = N.new('ShaderNodeTexWave'); wvn.wave_type = 'RINGS'; wvn.inputs['Scale'].default_value = 3.0
wvn.inputs['Distortion'].default_value = 9; wvn.inputs['Detail'].default_value = 6; wvn.inputs['Detail Scale'].default_value = 2.5
L.new(mp.outputs['Vector'], wvn.inputs['Vector'])
rw = N.new('ShaderNodeValToRGB')
rw.color_ramp.elements[0].color = (0.42, 0.25, 0.12, 1); rw.color_ramp.elements[1].color = (0.56, 0.36, 0.19, 1)
L.new(wvn.outputs['Fac'], rw.inputs['Fac']); L.new(rw.outputs['Color'], B.inputs['Base Color'])
set_in(B, 'Roughness', 0.42); set_in(B, 'Coat Weight', 0.35); set_in(B, 'Coat Roughness', 0.25)
handle.data.materials.append(m_wood)

# gold, polished, its rays brushed outward
m_gold, N, L, B = mat('gold')
set_in(B, 'Base Color', (1.0, 0.70, 0.28, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.17)
set_in(B, 'Anisotropic', 0.4)
for o in (sun, disc, ring, ring2):
    o.data.materials.append(m_gold)

# ---------------- the light ----------------
def area(name, loc, size, energy, color, target=Vector((0.8, 0, 3.0))):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); col_main.objects.link(lo); lo.location = loc
    lo.rotation_euler = (target - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return lo

world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links
bg = wn['Background']
sky = wn.new('ShaderNodeTexGradient'); tcw = wn.new('ShaderNodeTexCoord'); mpw = wn.new('ShaderNodeMapping')
mpw.inputs['Rotation'].default_value = (0, math.radians(90), 0)
wl.new(tcw.outputs['Generated'], mpw.inputs['Vector']); wl.new(mpw.outputs['Vector'], sky.inputs['Vector'])
rr = wn.new('ShaderNodeValToRGB'); wl.new(sky.outputs['Fac'], rr.inputs['Fac']); wl.new(rr.outputs['Color'], bg.inputs['Color'])
if not NIGHT:
    rr.color_ramp.elements[0].color = (0.16, 0.13, 0.1, 1); rr.color_ramp.elements[1].color = (1.0, 0.96, 0.9, 1)
    bg.inputs['Strength'].default_value = 0.35
    area('key', (-7, -9, 11), 5.0, 2300, (1.0, 0.96, 0.9))
    area('fill', (9, -7, 4), 7.0, 480, (0.9, 0.94, 1.0))
    area('rim', (3, 9, 8), 4.0, 1400, (1.0, 0.95, 0.88))
    area('top', (0, -2, 14), 6.0, 170, (1.0, 0.98, 0.95))
else:
    rr.color_ramp.elements[0].color = (0.004, 0.006, 0.014, 1); rr.color_ramp.elements[1].color = (0.05, 0.07, 0.13, 1)
    bg.inputs['Strength'].default_value = 0.7
    area('moon', (-6, -8, 10), 4.0, 650, (0.72, 0.8, 1.0))
    area('ember', (-6, -5, 1.2), 3.0, 850, (1.0, 0.42, 0.12))
    area('cool', (8, -6, 5), 5.0, 420, (0.6, 0.7, 1.0))
    area('ember2', (5, -6, 0.8), 3.0, 500, (1.0, 0.5, 0.18))
    area('rim', (3, 9, 7), 3.5, 900, (0.55, 0.66, 1.0))
    ptl = bpy.data.lights.new('glow', 'POINT'); ptl.energy = 160; ptl.color = (1.0, 0.45, 0.1); ptl.shadow_soft_size = 0.6
    po = bpy.data.objects.new('glow', ptl); col_main.objects.link(po); po.location = (0.55, -0.4, 4.6)

# ---------------- the variants ----------------
if VARIANT == 'nohammer':
    for o in (head, handle):
        o.hide_render = True
elif VARIANT == 'hammer':
    for o in (anvil, plate, bar, sun, disc, ring, ring2):
        o.is_holdout = True

# ---------------- the render ----------------
r = scn.render
r.engine = 'CYCLES'; r.resolution_x = SIZE; r.resolution_y = SIZE; r.resolution_percentage = 100
r.film_transparent = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
scn.cycles.max_bounces = 8; scn.cycles.glossy_bounces = 6; scn.cycles.transparent_max_bounces = 8
scn.view_settings.view_transform = os.environ.get('FORGE_VT', 'Standard')
try:
    scn.view_settings.look = 'AgX - Medium High Contrast' if scn.view_settings.view_transform == 'AgX' else 'None'
except Exception:
    pass
scn.cycles.device = 'CPU'
scn.view_settings.exposure = EXPO
r.threads_mode = 'AUTO'
r.filepath = OUT
scn.use_nodes = True
tree = scn.node_tree
for nd in list(tree.nodes):
    tree.nodes.remove(nd)
rl = tree.nodes.new('CompositorNodeRLayers'); gl = tree.nodes.new('CompositorNodeGlare'); co = tree.nodes.new('CompositorNodeComposite')
gl.glare_type = 'FOG_GLOW'; gl.threshold = 1.6 if NIGHT else 50.0; gl.size = 6; gl.mix = -0.35
tree.links.new(rl.outputs['Image'], gl.inputs['Image']); tree.links.new(gl.outputs['Image'], co.inputs['Image'])
if 'Alpha' in co.inputs:
    tree.links.new(rl.outputs['Alpha'], co.inputs['Alpha'])
bpy.ops.render.render(write_still=True)
print('rendered', OUT)
if VARIANT == 'full':
    from bpy_extras.object_utils import world_to_camera_view
    import json
    pts = {'bar': bar.matrix_world @ Vector((0, 0, 0.1)), 'face': plate.matrix_world @ Vector((0, 0, 0.1))}
    o = {}
    for k, v in pts.items():
        c = world_to_camera_view(scn, cam, v); o[k] = [round(c.x, 4), round(1 - c.y, 4)]
    json.dump(o, open(OUT.replace('.png', '.json'), 'w'))
    print('points', o)
