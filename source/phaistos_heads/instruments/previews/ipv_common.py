"""ipv_common.py : what every preview of Phaistos's new instruments shares (Blender, Cycles): its materials, its light by Day and by Night,
its camera and its render. Each option is its own script (ipv_<name>.py), which builds its object at the world's centre and calls render().

    python ipv_<name>.py OUT_DIR [day|night|both] [SIZE]

The owner's words (26 December 2026), of the copies of Ingenium's instruments first offered: "you just took Ingenium's designs and added
Phaistos' colours to them. That was not my requests." So none of these is drawn from Ingenium: each is made here, for Phaistos alone, and
carries no mark of Ingenium's (its star, its engine, its seal)."""
import math
import os
import sys

import bpy
from mathutils import Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    return s


# ---------- materials ----------
def _bsdf(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    return m, nt, b


def _set(b, key, value):
    if key in b.inputs:
        b.inputs[key].default_value = value


def metal(name, rgb, rough=0.22, aniso=0.0):
    m, nt, b = _bsdf(name)
    _set(b, 'Base Color', (*rgb, 1)); _set(b, 'Metallic', 1.0); _set(b, 'Roughness', rough)
    if aniso: _set(b, 'Anisotropic', aniso)
    return m


def gold(rough=0.2):
    return metal('gold', (1.0, 0.70, 0.27), rough)


def pale_gold(rough=0.26):
    return metal('pale gold', (0.98, 0.79, 0.45), rough)


def bronze(rough=0.34):
    return metal('bronze', (0.78, 0.48, 0.22), rough)


def dielectric(name, rgb, rough=0.4, coat=0.0, spec=0.5):
    m, nt, b = _bsdf(name)
    _set(b, 'Base Color', (*rgb, 1)); _set(b, 'Roughness', rough)
    _set(b, 'Coat Weight', coat); _set(b, 'Specular IOR Level', spec)
    return m


def noisy(name, rgb_a, rgb_b, scale=6.0, rough=0.4, bump=0.0, detail=6.0, coat=0.0, veins=False, metal_flecks=None):
    """a stone or a fired clay: two colours mixed by noise (or by veins), with a little bump"""
    m, nt, b = _bsdf(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if veins:
        tx = nt.nodes.new('ShaderNodeTexWave'); tx.inputs['Scale'].default_value = scale; tx.inputs['Distortion'].default_value = 9.0
        tx.inputs['Detail'].default_value = detail
    else:
        tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = scale; tx.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs['Object'], tx.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*rgb_a, 1); ramp.color_ramp.elements[1].color = (*rgb_b, 1)
    if veins:
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.12
    nt.links.new(tx.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    _set(b, 'Roughness', rough); _set(b, 'Coat Weight', coat)
    if bump:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale * 9; n2.inputs['Detail'].default_value = 8
        nt.links.new(tc.outputs['Object'], n2.inputs['Vector']); nt.links.new(n2.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if metal_flecks:
        # lapis: small flecks of pyrite, gold and metal, in the blue
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = metal_flecks
        nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
        th = nt.nodes.new('ShaderNodeMath'); th.operation = 'LESS_THAN'; th.inputs[1].default_value = 0.075
        nt.links.new(vo.outputs['Distance'], th.inputs[0])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        nt.links.new(th.outputs[0], mix.inputs['Factor']); nt.links.new(ramp.outputs['Color'], mix.inputs['A'])
        mix.inputs['B'].default_value = (1.0, 0.78, 0.36, 1)
        nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
        nt.links.new(th.outputs[0], b.inputs['Metallic'])
    return m


def lapis(name='lapis'):
    m = noisy(name, (0.010, 0.026, 0.15), (0.040, 0.085, 0.30), scale=5.0, rough=0.36, bump=0.05, coat=0.06, metal_flecks=48.0)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexCoord'][0]
    mix = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeMix'][0]
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 2.4; wv.inputs['Distortion'].default_value = 14.0; wv.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    vr = nt.nodes.new('ShaderNodeValToRGB'); vr.color_ramp.elements[0].position = 0.0; vr.color_ramp.elements[0].color = (1, 1, 1, 1)
    vr.color_ramp.elements[1].position = 0.007; vr.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(wv.outputs['Fac'], vr.inputs['Fac'])
    mx2 = nt.nodes.new('ShaderNodeMix'); mx2.data_type = 'RGBA'
    nt.links.new(vr.outputs['Color'], mx2.inputs['Factor']); nt.links.new(mix.outputs['Result'], mx2.inputs['A']); mx2.inputs['B'].default_value = (0.30, 0.36, 0.48, 1)
    nt.links.new(mx2.outputs['Result'], b.inputs['Base Color'])
    return m


def marble():
    return noisy('marble', (0.86, 0.84, 0.80), (0.96, 0.95, 0.92), scale=1.6, rough=0.3, bump=0.015, veins=True, coat=0.12)


def clay():
    return noisy('clay', (0.48, 0.27, 0.15), (0.66, 0.42, 0.25), scale=9.0, rough=0.82, bump=0.18)


def navy_enamel():
    return dielectric('navy enamel', (0.018, 0.045, 0.13), rough=0.12, coat=1.0)


def ivory():
    return dielectric('ivory', (0.93, 0.88, 0.77), rough=0.35, coat=0.2)


def glass(rgb=(1, 1, 1), rough=0.02, ior=1.5):
    m, nt, b = _bsdf('glass')
    _set(b, 'Base Color', (*rgb, 1)); _set(b, 'Roughness', rough); _set(b, 'IOR', ior)
    _set(b, 'Transmission Weight', 1.0)
    return m


def water():
    """clear water, a little blue where it is deep (light is taken from it as it goes through)"""
    m = glass((1.0, 1.0, 1.0), 0.0, 1.333); m.name = 'water'
    nt = m.node_tree; out = nt.nodes['Material Output']
    va = nt.nodes.new('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value = (0.55, 0.78, 0.95, 1); va.inputs['Density'].default_value = 1.6
    nt.links.new(va.outputs['Volume'], out.inputs['Volume'])
    return m


def emit(rgb, strength):
    m = bpy.data.materials.new('light')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1); e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs['Emission'], o.inputs['Surface'])
    return m


def image_material(name, path, rough=0.6, bump_path=None, bump=0.4, metallic=0.0, base_mult=None):
    m, nt, b = _bsdf(name)
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path)
    nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    _set(b, 'Roughness', rough); _set(b, 'Metallic', metallic)
    if bump_path:
        hi = nt.nodes.new('ShaderNodeTexImage'); hi.image = bpy.data.images.load(bump_path); hi.image.colorspace_settings.name = 'Non-Color'
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        nt.links.new(hi.outputs['Color'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def give(ob, mat):
    ob.data.materials.clear(); ob.data.materials.append(mat)
    return ob


# ---------- shapes ----------
def smooth(ob, bevel=0.0, segs=3, sub=0):
    for p in ob.data.polygons: p.use_smooth = True
    if bevel:
        md = ob.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = segs; md.limit_method = 'ANGLE'
    if sub:
        md = ob.modifiers.new('sub', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    return ob


def lathe(name, profile, segs=96, mat=None):
    """a turned shape: profile = ((radius, height), ...) from the axis outward and up"""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for k in range(segs):
        A, B = rings[k], rings[(k + 1) % segs]
        for j in range(len(profile) - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    if mat: give(ob, mat)
    return ob


def ring(name, r, w, t, segs=160, mat=None):
    """a flat band bent into a circle: radius r (to its middle), width w (radial), thickness t; its edges a little rounded"""
    e = min(w, t) * 0.22
    prof = [(r - w / 2 + e, -t / 2), (r + w / 2 - e, -t / 2), (r + w / 2, -t / 2 + e), (r + w / 2, t / 2 - e), (r + w / 2 - e, t / 2), (r - w / 2 + e, t / 2), (r - w / 2, t / 2 - e), (r - w / 2, -t / 2 + e), (r - w / 2 + e, -t / 2)]
    return lathe(name, prof, segs, mat)


def torus(name, R, r, mat=None, major=160, minor=24, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=major, minor_segments=minor, location=loc, rotation=rot)
    ob = bpy.context.active_object; ob.name = name
    for p in ob.data.polygons: p.use_smooth = True
    if mat: give(ob, mat)
    return ob


def cyl(name, r, h, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), verts=96, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot)
    ob = bpy.context.active_object; ob.name = name
    smooth(ob, bevel=bevel)
    if mat: give(ob, mat)
    return ob


def box(name, size, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.active_object; ob.name = name; ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    smooth(ob, bevel=bevel)
    if mat: give(ob, mat)
    return ob


def sphere(name, r, mat=None, loc=(0, 0, 0), segs=96):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=segs, ring_count=segs // 2, location=loc)
    ob = bpy.context.active_object; ob.name = name
    for p in ob.data.polygons: p.use_smooth = True
    if mat: give(ob, mat)
    return ob


def tube(name, pts, r, mat=None, closed=False, res=4):
    """a curve through points, given a round section: wire, chain, a lyre's arm"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.resolution_u = 24
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_endpoint_u = True; sp.order_u = min(4, len(pts)); sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob)
    if mat: ob.data.materials.append(mat)
    return ob


def join(name, obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name
    return ob


def parent(child, par):
    child.parent = par
    return child


# ---------- the light: Day and Night, as the heads show them ----------
def world_day(s):
    w = bpy.data.worlds.new('day'); s.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']
    sky = nt.nodes.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(210); sky.altitude = 200
    except Exception:
        pass
    nt.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.24
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(2.5); sun.color = (1.0, 0.97, 0.92)
    o = bpy.data.objects.new('sun', sun); s.collection.objects.link(o); o.rotation_euler = (math.radians(50), math.radians(-28), math.radians(32))
    # a soft fill from the open sky behind the viewer, so that the metal has a pale sky to mirror
    fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 120; fill.size = 6; fill.color = (0.86, 0.92, 1.0)
    f = bpy.data.objects.new('fill', fill); s.collection.objects.link(f); f.location = (0, -6, 2.5); f.rotation_euler = (math.radians(70), 0, 0)


def world_night(s):
    w = bpy.data.worlds.new('night'); s.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; bg.inputs['Color'].default_value = (0.010, 0.018, 0.045, 1); bg.inputs['Strength'].default_value = 1.0
    key = bpy.data.lights.new('lamp', 'AREA'); key.energy = 320; key.size = 3.2; key.color = (1.0, 0.70, 0.40)       # the town's warm lamps, below and left
    k = bpy.data.objects.new('lamp', key); s.collection.objects.link(k); k.location = (-3.2, -3.4, 0.6); k.rotation_euler = (math.radians(82), 0, math.radians(-42))
    moon = bpy.data.lights.new('moon', 'AREA'); moon.energy = 230; moon.size = 5.0; moon.color = (0.70, 0.80, 1.0)    # the moon, high on the right
    m = bpy.data.objects.new('moon', moon); s.collection.objects.link(m); m.location = (3.4, -1.6, 4.2); m.rotation_euler = (math.radians(38), math.radians(28), math.radians(60))
    rim = bpy.data.lights.new('rim', 'AREA'); rim.energy = 120; rim.size = 4.0; rim.color = (0.55, 0.68, 1.0)
    r = bpy.data.objects.new('rim', rim); s.collection.objects.link(r); r.location = (0.5, 4.0, 2.4); r.rotation_euler = (math.radians(-60), 0, math.radians(180))


def camera(s, target=(0, 0, 0), dist=6.0, el=12.0, az=-18.0, lens=70, ortho=None):
    cam = bpy.data.cameras.new('cam'); cam.lens = lens
    if ortho: cam.type = 'ORTHO'; cam.ortho_scale = ortho
    o = bpy.data.objects.new('cam', cam); s.collection.objects.link(o); s.camera = o
    t = Vector(target); e, a = math.radians(el), math.radians(az)
    o.location = t + Vector((dist * math.cos(e) * math.sin(a), -dist * math.cos(e) * math.cos(a), dist * math.sin(e)))
    d = t - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def fit(s, cam, margin=1.10):
    """the camera brought to the distance at which the whole object fills the frame"""
    import bpy_extras
    bpy.context.view_layer.update()
    pts = []
    for ob in s.objects:
        if ob.type in ('MESH', 'CURVE') and not ob.hide_render:
            for c in ob.bound_box: pts.append(ob.matrix_world @ Vector(c))
    if not pts: return
    lo, hi = Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
    mid = (lo + hi) / 2
    bpy.context.view_layer.update()
    fwd = (mid - cam.location).normalized()
    cam.rotation_euler = fwd.to_track_quat('-Z', 'Y').to_euler()
    for _ in range(12):
        bpy.context.view_layer.update()
        cs = [bpy_extras.object_utils.world_to_camera_view(s, cam, p) for p in pts]
        if min(c.z for c in cs) <= 0:            # a point behind the camera: step back first
            cam.location = mid - fwd * (cam.location - mid).length * 1.6; continue
        ext = max(max(abs(c.x - 0.5), abs(c.y - 0.5)) for c in cs) * 2
        dist = (cam.location - mid).length
        cam.location = mid - fwd * dist * max(0.5, min(2.0, ext * margin))
        if os.environ.get('IPV_DEBUG'): print('fit', round(ext, 3), round(dist, 3))
    return mid


def render(s, out, look, size=900, samples=96):
    s.render.engine = 'CYCLES'
    try: s.cycles.device = 'CPU'
    except Exception: pass
    s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02
    try: s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    s.cycles.max_bounces = 10; s.cycles.transmission_bounces = 10; s.cycles.glossy_bounces = 6
    s.render.film_transparent = True
    try: s.cycles.film_transparent_glass = True
    except Exception: pass
    s.render.resolution_x = s.render.resolution_y = size; s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    try: s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'
    except Exception:
        try: s.view_settings.view_transform = 'Filmic'
        except Exception: pass
    s.render.filepath = out
    bpy.ops.render.render(write_still=True)


def main(build, name, cam_kw=None, margin=1.08):
    """build(s, look) makes the object; it is rendered by Day and by Night into OUT_DIR/<name>_<look>.png"""
    out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else sys.argv[1]
    rest = sys.argv[sys.argv.index('--') + 2:] if '--' in sys.argv else sys.argv[2:]
    looks = ['day', 'night'] if not rest or rest[0] == 'both' else [rest[0]]
    size = int(rest[1]) if len(rest) > 1 else 900
    os.makedirs(out, exist_ok=True)
    for look in looks:
        s = reset()
        build(s, look)
        (world_day if look == 'day' else world_night)(s)
        cam = camera(s, **(cam_kw or {}))
        s.render.resolution_x = s.render.resolution_y = size      # square before it is framed
        fit(s, cam, margin)
        render(s, os.path.join(out, '%s_%s.png' % (name, look)), look, size)
        print('rendered', name, look)
