# Inkwell's door: a brass and navy inkwell with its quill, and a folded letter under a navy wax seal, rendered in Cycles.
# usage: python ink_scene.py MODE OUT.png [SIZE] [SAMPLES]      MODE: day | night
import sys, math, os
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[1:]
MODE, OUT = argv[0], argv[1]
SIZE = int(argv[2]) if len(argv) > 2 else 900
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
NIGHT = MODE == 'night'
# the letter's paper: a shade deeper by Day, where the window light would blow it white
PAPER = (0.84, 0.79, 0.69, 1) if NIGHT else (0.74, 0.68, 0.56, 1)
AZ = float(os.environ.get('INK_AZ', '-100')); EL = float(os.environ.get('INK_EL', '17'))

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


def lathe(name, prof, segs=96):
    """a turned part from its profile [(r, z), ...], drawn from the axis outward and up"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for (r, z) in prof:
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            a, b = rings[i][k], rings[i][(k + 1) % segs]
            c, d = rings[i + 1][(k + 1) % segs], rings[i + 1][k]
            if a.co == d.co and b.co == c.co:
                continue
            try:
                bm.faces.new((a, b, c, d))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me)); smooth(ob)
    return ob


def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']


def set_in(b, k, v):
    if k in b.inputs:
        b.inputs[k].default_value = v


# ---------------- the inkwell ----------------
base = lathe('base', [(0.0, 0.0), (1.72, 0.0), (1.79, 0.035), (1.8, 0.1), (1.74, 0.155), (1.6, 0.18), (1.52, 0.215),
                      (1.48, 0.25), (1.36, 0.27), (0.0, 0.27)])
body = lathe('body', [(0.0, 0.25), (1.24, 0.25), (1.3, 0.3), (1.36, 0.42), (1.39, 0.62), (1.36, 0.86), (1.25, 1.08),
                      (1.06, 1.28), (0.84, 1.43), (0.64, 1.53), (0.54, 1.58), (0.0, 1.58)])
band1 = lathe('band1', [(1.3, 0.3), (1.335, 0.33), (1.36, 0.38), (1.37, 0.43), (1.355, 0.46), (1.3, 0.47)])
bpy.ops.mesh.primitive_torus_add(major_radius=1.215, minor_radius=0.035, major_segments=128, minor_segments=12, location=(0, 0, 1.1))
band2 = bpy.context.active_object; smooth(band2)
bpy.ops.mesh.primitive_torus_add(major_radius=0.79, minor_radius=0.03, major_segments=128, minor_segments=12, location=(0, 0, 1.47))
band3 = bpy.context.active_object; smooth(band3)
collar = lathe('collar', [(0.47, 1.5), (0.6, 1.5), (0.62, 1.56), (0.58, 1.62), (0.57, 1.78), (0.64, 1.82), (0.66, 1.88),
                          (0.6, 1.92), (0.5, 1.92), (0.46, 1.86), (0.46, 1.5)])
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.47, depth=0.02, location=(0, 0, 1.8))
ink = bpy.context.active_object; ink.name = 'ink'

# ---------------- the quill: shaft and vane, curved, standing in the ink ----------------
def quill():
    """the vane lies in the x-z plane (facing a camera on the -y side), curving within its own plane as a wing feather does"""
    me = bpy.data.meshes.new('vane'); bm = bmesh.new()
    n = 80
    Lq = 6.1
    pts = []
    for i in range(n + 1):
        t = i / n
        x = -0.34 * t * t + 0.05 * math.sin(t * math.pi)
        pts.append(Vector((x, 0, t * Lq)))
    left, right, mid, info = [], [], [], []
    for i, p in enumerate(pts):
        t = i / n
        q = pts[min(n, i + 1)] - pts[max(0, i - 1)]
        q.normalize()
        nrm = Vector((q.z, 0, -q.x)).normalized()
        if t < 0.24:
            wl = wr = 0.0
        else:
            u = (t - 0.24) / 0.76
            env = math.sin(min(1.0, u * 1.3) * math.pi * 0.5) * (1 - u ** 2.6)
            wl, wr = 0.8 * env, 0.46 * env
        mid.append(bm.verts.new(p))
        left.append(bm.verts.new(p - nrm * wl + Vector((0, 0.16 * wl, -0.12 * wl))))
        right.append(bm.verts.new(p + nrm * wr + Vector((0, 0.12 * wr, -0.1 * wr))))
        info.append((wl, wr))
    for i in range(n):
        bm.faces.new((mid[i], left[i], left[i + 1], mid[i + 1]))
        bm.faces.new((mid[i], mid[i + 1], right[i + 1], right[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops:
            v = lp.vert.co
            t = max(0.0, min(1.0, v.z / Lq))
            sx = (v.x - (-0.34 * t * t + 0.05 * math.sin(t * math.pi)))
            lp[uv].uv = (0.5 + sx * 0.8, t)
    bm.to_mesh(me); bm.free()
    vane = link(bpy.data.objects.new('vane', me)); smooth(vane)
    cu = bpy.data.curves.new('shaft', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.05; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        t = i / n
        sp.points[i].co = (p.x, p.y - 0.01, p.z, 1.0)
        sp.points[i].radius = 1.0 - 0.88 * t
    shaft = link(bpy.data.objects.new('shaft', cu))
    return vane, shaft

vane, shaft = quill()
qroot = link(bpy.data.objects.new('quill', None))
vane.parent = qroot; shaft.parent = qroot
qroot.location = (0.0, 0.05, 0.9)
qroot.rotation_euler = (math.radians(8), math.radians(17), math.radians(-6))

# ---------------- the letter, folded, its navy seal ----------------
def letter():
    me = bpy.data.meshes.new('letter'); bm = bmesh.new()
    W, Hh = 3.2, 2.2
    nx, ny = 24, 16
    vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = -W / 2 + W * i / nx; y = -Hh / 2 + Hh * j / ny
            # a fold across its middle, opened a little, and a soft curl at the far edge
            z = 0.06 * max(0.0, 1 - abs(y) / 0.25) * 0 + 0.09 * abs(y / (Hh / 2)) ** 1.6 + 0.02 * math.sin(x * 1.7)
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops:
            v = lp.vert.co; lp[uv].uv = ((v.x + W / 2) / W, (v.y + Hh / 2) / Hh)
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new('letter', me)); smooth(ob)
    m = ob.modifiers.new('solid', 'SOLIDIFY'); m.thickness = 0.012
    return ob

paper = letter()
paper.location = (-2.5, -2.75, 0.034)
paper.rotation_euler = (0, 0, math.radians(-22))
seal_pts = []
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.36, depth=0.09, location=(0, 0, 0))
seal = bpy.context.active_object; seal.name = 'seal'
m = seal.modifiers.new('b', 'BEVEL'); m.width = 0.05; m.segments = 5
dsp = seal.modifiers.new('d', 'DISPLACE')
tex = bpy.data.textures.new('sealnoise', 'CLOUDS'); tex.noise_scale = 0.12; dsp.texture = tex; dsp.strength = 0.03
apply_mods(seal); smooth(seal)
seal.location = (-2.35, -2.85, 0.16)
seal.rotation_euler = (0, 0, math.radians(10))
# the seal's emblem: a raised ring and a small star of four points, pressed into the wax
bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.018, major_segments=64, minor_segments=8, location=(-2.35, -2.85, 0.215))
sring = bpy.context.active_object; smooth(sring)

# ---------------- the camera ----------------
target = Vector((-0.55, -0.95, 2.75))
camd = bpy.data.cameras.new('cam'); cam = link(bpy.data.objects.new('cam', camd))
az, el, dist = math.radians(AZ), math.radians(EL), float(os.environ.get('INK_DIST', '20.5'))
cam.location = target + Vector((math.cos(az) * math.cos(el) * dist, math.sin(az) * math.cos(el) * dist, math.sin(el) * dist))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
camd.lens = 85; camd.sensor_width = 36
scn.camera = cam

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
floor = bpy.context.active_object; floor.is_shadow_catcher = True

# ---------------- materials ----------------
m_brass, N, L, B = mat('brass')
set_in(B, 'Base Color', (1.0, 0.72, 0.36, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.24)
for o in (base, collar, band1, band2, band3, sring):
    o.data.materials.append(m_brass)
sring.data.materials.clear()

m_navy, N, L, B = mat('navy')
set_in(B, 'Base Color', (0.012, 0.03, 0.085, 1)); set_in(B, 'Roughness', 0.18)
set_in(B, 'Coat Weight', 1.0); set_in(B, 'Coat Roughness', 0.05)
body.data.materials.append(m_navy)

m_ink, N, L, B = mat('ink')
set_in(B, 'Base Color', (0.005, 0.008, 0.03, 1)); set_in(B, 'Roughness', 0.03); set_in(B, 'Coat Weight', 1.0)
ink.data.materials.append(m_ink)

m_feather, N, L, B = mat('feather')
uvn = N.new('ShaderNodeTexCoord')
barb = N.new('ShaderNodeTexWave'); barb.wave_type = 'BANDS'; barb.bands_direction = 'DIAGONAL'
barb.inputs['Scale'].default_value = 90; barb.inputs['Distortion'].default_value = 1.6; barb.inputs['Detail'].default_value = 3
L.new(uvn.outputs['UV'], barb.inputs['Vector'])
bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.5
L.new(barb.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], B.inputs['Normal'])
# a little warmth toward the shaft, cream at the edges
fcol = N.new('ShaderNodeValToRGB'); fcol.color_ramp.elements[0].color = (0.95, 0.93, 0.88, 1); fcol.color_ramp.elements[1].position = 1.0
fcol.color_ramp.elements[1].color = (0.62, 0.56, 0.47, 1)
fsep = N.new('ShaderNodeSeparateXYZ'); L.new(uvn.outputs['UV'], fsep.inputs['Vector'])
fd = N.new('ShaderNodeMath'); fd.operation = 'SUBTRACT'; fd.inputs[1].default_value = 0.5
L.new(fsep.outputs['X'], fd.inputs[0])
fa = N.new('ShaderNodeMath'); fa.operation = 'ABSOLUTE'; L.new(fd.outputs[0], fa.inputs[0])
fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY_ADD'; fm.inputs[1].default_value = 1.1
L.new(fa.outputs[0], fm.inputs[0]); L.new(fsep.outputs['Y'], fm.inputs[2])
fp = N.new('ShaderNodeMath'); fp.operation = 'POWER'; fp.inputs[1].default_value = 3.0; L.new(fm.outputs[0], fp.inputs[0])
L.new(fp.outputs[0], fcol.inputs['Fac']); L.new(fcol.outputs['Color'], B.inputs['Base Color'])
set_in(B, 'Roughness', 0.55)
set_in(B, 'Subsurface Weight', 0.25); set_in(B, 'Sheen Weight', 0.6)
# splits at the vane's edge: the barbs part where the noise is high and the edge is near
sep = N.new('ShaderNodeSeparateXYZ'); L.new(uvn.outputs['UV'], sep.inputs['Vector'])
edge = N.new('ShaderNodeMath'); edge.operation = 'ABSOLUTE'
sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.5
L.new(sep.outputs['X'], sub.inputs[0]); L.new(sub.outputs[0], edge.inputs[0])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 3
L.new(uvn.outputs['UV'], nz.inputs['Vector'])
mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1.9
L.new(edge.outputs[0], mul.inputs[0])
cmp_ = N.new('ShaderNodeMath'); cmp_.operation = 'ADD'
L.new(mul.outputs[0], cmp_.inputs[0]); L.new(nz.outputs['Fac'], cmp_.inputs[1])
thr = N.new('ShaderNodeMath'); thr.operation = 'LESS_THAN'; thr.inputs[1].default_value = 1.08
L.new(cmp_.outputs[0], thr.inputs[0])
L.new(thr.outputs[0], B.inputs['Alpha'])
vane.data.materials.append(m_feather)
m_shaft, N, L, B = mat('shaft')
set_in(B, 'Base Color', (0.86, 0.8, 0.66, 1)); set_in(B, 'Roughness', 0.35); set_in(B, 'Subsurface Weight', 0.3)
shaft.data.materials.append(m_shaft)

m_paper, N, L, B = mat('paper')
set_in(B, 'Base Color', PAPER); set_in(B, 'Roughness', 0.85)
pn = N.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 120; pn.inputs['Detail'].default_value = 10
pb = N.new('ShaderNodeBump'); pb.inputs['Strength'].default_value = 0.05
L.new(pn.outputs['Fac'], pb.inputs['Height']); L.new(pb.outputs['Normal'], B.inputs['Normal'])
# a few lines of writing, faint, in the ink's navy
tcn = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Y'
wv.inputs['Scale'].default_value = 9.0; wv.inputs['Distortion'].default_value = 0.6; wv.inputs['Detail'].default_value = 2
wv.inputs['Detail Scale'].default_value = 1
L.new(tcn.outputs['UV'], wv.inputs['Vector'])
wn2 = N.new('ShaderNodeTexNoise'); wn2.inputs['Scale'].default_value = 22; wn2.inputs['Detail'].default_value = 2
L.new(tcn.outputs['UV'], wn2.inputs['Vector'])
wmul = N.new('ShaderNodeMath'); wmul.operation = 'MULTIPLY'; L.new(wv.outputs['Fac'], wmul.inputs[0])
wgt = N.new('ShaderNodeMath'); wgt.operation = 'GREATER_THAN'; wgt.inputs[1].default_value = 0.46; L.new(wn2.outputs['Fac'], wgt.inputs[0])
L.new(wgt.outputs[0], wmul.inputs[1])
rmp = N.new('ShaderNodeValToRGB'); rmp.color_ramp.elements[0].position = 0.93; rmp.color_ramp.elements[0].color = PAPER
rmp.color_ramp.elements[1].position = 0.975; rmp.color_ramp.elements[1].color = (0.16, 0.2, 0.34, 1)
L.new(wmul.outputs[0], rmp.inputs['Fac'])
# writing only on the middle of the sheet, inside its margins
sepp = N.new('ShaderNodeSeparateXYZ'); L.new(tcn.outputs['UV'], sepp.inputs['Vector'])
mx1 = N.new('ShaderNodeMath'); mx1.operation = 'GREATER_THAN'; mx1.inputs[1].default_value = 0.14
mx2 = N.new('ShaderNodeMath'); mx2.operation = 'LESS_THAN'; mx2.inputs[1].default_value = 0.8
my1 = N.new('ShaderNodeMath'); my1.operation = 'GREATER_THAN'; my1.inputs[1].default_value = 0.2
my2 = N.new('ShaderNodeMath'); my2.operation = 'LESS_THAN'; my2.inputs[1].default_value = 0.86
L.new(sepp.outputs['X'], mx1.inputs[0]); L.new(sepp.outputs['X'], mx2.inputs[0])
L.new(sepp.outputs['Y'], my1.inputs[0]); L.new(sepp.outputs['Y'], my2.inputs[0])
a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY'; L.new(mx1.outputs[0], a1.inputs[0]); L.new(mx2.outputs[0], a1.inputs[1])
a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'; L.new(my1.outputs[0], a2.inputs[0]); L.new(my2.outputs[0], a2.inputs[1])
a3 = N.new('ShaderNodeMath'); a3.operation = 'MULTIPLY'; L.new(a1.outputs[0], a3.inputs[0]); L.new(a2.outputs[0], a3.inputs[1])
mixc = N.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
L.new(a3.outputs[0], mixc.inputs['Factor']); mixc.inputs['A'].default_value = PAPER
L.new(rmp.outputs['Color'], mixc.inputs['B']); L.new(mixc.outputs['Result'], B.inputs['Base Color'])
paper.data.materials.append(m_paper)

m_wax, N, L, B = mat('wax')
set_in(B, 'Base Color', (0.03, 0.06, 0.16, 1)); set_in(B, 'Roughness', 0.3); set_in(B, 'Subsurface Weight', 0.2)
set_in(B, 'Coat Weight', 0.4); set_in(B, 'Coat Roughness', 0.2)
seal.data.materials.append(m_wax)
m_gold, N, L, B = mat('gold')
set_in(B, 'Base Color', (1.0, 0.74, 0.34, 1)); set_in(B, 'Metallic', 1.0); set_in(B, 'Roughness', 0.25)
sring.data.materials.append(m_gold)

# ---------------- the light ----------------
def area(name, loc, size, energy, color, tgt=Vector((0, 0, 1.3))):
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
    rr.color_ramp.elements[0].color = (0.18, 0.15, 0.12, 1); rr.color_ramp.elements[1].color = (1.0, 0.96, 0.9, 1)
    bg.inputs['Strength'].default_value = 0.4
    area('window', (-8, -6, 9), 6.0, 2300, (1.0, 0.97, 0.92))
    area('fill', (8, -7, 4), 7.0, 420, (0.92, 0.95, 1.0))
    area('rim', (3, 8, 7), 4.0, 1100, (1.0, 0.96, 0.9))
else:
    rr.color_ramp.elements[0].color = (0.004, 0.006, 0.014, 1); rr.color_ramp.elements[1].color = (0.05, 0.07, 0.13, 1)
    bg.inputs['Strength'].default_value = 0.7
    cdl = bpy.data.lights.new('candle', 'POINT'); cdl.energy = 520; cdl.color = (1.0, 0.62, 0.28); cdl.shadow_soft_size = 0.35
    co = link(bpy.data.objects.new('candle', cdl)); co.location = (-4.2, -3.6, 2.6)
    area('moon', (5, 7, 8), 4.0, 700, (0.6, 0.7, 1.0))
    area('cool', (8, -6, 4), 5.0, 160, (0.6, 0.7, 1.0))

# ---------------- render ----------------
r = scn.render
r.engine = 'CYCLES'; r.resolution_x = SIZE; r.resolution_y = SIZE; r.film_transparent = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True; scn.cycles.max_bounces = 10
scn.cycles.transparent_max_bounces = 16
scn.view_settings.view_transform = 'Standard'
# the lamps light the scene but are never seen themselves (an area lamp in view showed as a grey slab)
for o in scn.objects:
    if o.type == 'LIGHT':
        o.visible_camera = False
r.filepath = OUT
bpy.ops.render.render(write_still=True)
print('rendered', OUT)
