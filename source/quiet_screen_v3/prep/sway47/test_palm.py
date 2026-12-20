"""test_palm.py KIT_DIR OUT.png [distance_m]: a few date palms from the realism kit in KIT_DIR, in the morning sun under a clear
sky, seen from DISTANCE metres (a check of the palm model, not for any screen)."""
import os, sys, math, random
kit, out = sys.argv[1], sys.argv[2]
dist = float(sys.argv[3]) if len(sys.argv) > 3 else 28.0
sys.path.insert(0, kit)
import bpy
import land_lib as L
import land_real as R

L.reset() if hasattr(L, 'reset') else None
sc = bpy.context.scene
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = 'CYCLES'
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.film_transparent = False
# the ground: a plain sandy plane
me = bpy.data.meshes.new('ground')
S = 400.0
me.from_pydata([(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)], [], [(0, 1, 2, 3)])
g = bpy.data.objects.new('ground', me)
sc.collection.objects.link(g)
gm = bpy.data.materials.new('sand'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.36, 0.27, 1)
me.materials.append(gm)
P = R.Palms(sc, seed=7)
rnd = random.Random(3)
for x, y, hh in ((-7.0, 6.0, 13.0), (0.0, 0.0, 15.0), (8.0, 9.0, 11.0), (14.0, -2.0, 16.0)):
    P.palm(rnd, x, y, 0.0, hh, fronds=12)
# the sun and the sky
sd = bpy.data.lights.new('sun', 'SUN'); sd.energy = 2.2; sd.angle = math.radians(0.6)
sun = bpy.data.objects.new('sun', sd); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(55), 0, math.radians(35))
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
sk = nt.nodes.new('ShaderNodeTexSky')
try:
    sk.sky_type = 'NISHITA'; sk.sun_elevation = math.radians(35); sk.sun_rotation = math.radians(125); sk.sun_disc = False
except Exception:
    pass
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 0.18
o = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(sk.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])
cd = bpy.data.cameras.new('c'); cd.lens = 35
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 35 if dist < 100 else 35 * dist / 60.0
cam.location = (3.0, -dist, 6.0)
cam.rotation_euler = (math.radians(90) + math.atan2(8.5 - 6.0, dist), 0, 0)
sc.view_settings.view_transform = 'AgX' if 'AgX' in [x.identifier for x in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
sc.render.filepath = out
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('wrote', out)
