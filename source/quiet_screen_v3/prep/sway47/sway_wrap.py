"""A land's sway map (Quiet Screen 4.7: wind in every place's trees), from the very scene that made its released picture.

python3 -I sway_wrap.py SCRIPT ARGS_JSON OUT_PREFIX LANDS_DIR PLACE_ID

SCRIPT is a land script of the version that rendered the place's picture (land_ancient.py, land_city.py or land_vale.py);
ARGS_JSON its arguments, with its mode 'check' (it builds the scene and stops before rendering). Then every plant (an object
the realism kit placed as a tree, a bush, a shrub, a fir or a palm) is given its height in metres as its pass index, every
material is replaced by one that shines with how far up its plant each point is (0 at the foot, 1 at the top, eased so that the
crown moves more than the trunk; 0 for all that is not a plant) and with how far the point is from the eye, and the band is
rendered once at half size. Written, as La Citadelle's (quiet_v3/haiti/export_band.py) was:
  OUT_PREFIX_sway.png   the released picture's crop at half size, grey: the sway, less the farther it is (all of it at 300
                        metres, a tenth at 3 km), spread a few points round each plant and softened
  OUT_PREFIX_check.json how well the render's outline lies on the released picture's mask (it must, or the map is wrong)"""
import os, sys, json, runpy, math
os.environ['LAND_RES'] = '0.5'
script, args_json, out_prefix, lands_dir, pid = sys.argv[1:6]
sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
sys.argv = [script] + json.loads(args_json)
try:
    runpy.run_path(script, run_name='__main__')
except SystemExit:
    pass
import bpy
import numpy as np
from PIL import Image, ImageFilter

sc = bpy.context.scene
PLANTS = ('tree', 'bush', 'shrub', 'fir', 'palm')
n_pl = 0
kinds = {}
for o in sc.objects:
    if o.type != 'MESH':
        continue
    base = o.name.split('.')[0].split('@')[0].lower()
    if base.startswith(PLANTS):
        o.pass_index = max(1, int(round(o.dimensions.z)))
        n_pl += 1
        kinds[base] = kinds.get(base, 0) + 1
    else:
        o.pass_index = 0
print('sway: %d plants %s' % (n_pl, kinds), flush=True)

m = bpy.data.materials.new('sway')
m.use_nodes = True
nt = m.node_tree
N, Lk = nt.nodes, nt.links
N.clear()
oi = N.new('ShaderNodeObjectInfo')
geo = N.new('ShaderNodeNewGeometry')
sp = N.new('ShaderNodeSeparateXYZ'); Lk.new(geo.outputs['Position'], sp.inputs[0])
sl = N.new('ShaderNodeSeparateXYZ'); Lk.new(oi.outputs['Location'], sl.inputs[0])


def math_node(op, a, b, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = float(x)
        else:
            Lk.new(x, n.inputs[i])
    return n.outputs[0]


dz = math_node('SUBTRACT', sp.outputs['Z'], sl.outputs['Z'])
hh = math_node('MAXIMUM', oi.outputs['Object Index'], 1.0)
fr = math_node('DIVIDE', dz, hh, clamp=True)
pw = math_node('POWER', fr, 1.3)
isp = math_node('GREATER_THAN', oi.outputs['Object Index'], 0.5)
w = math_node('MULTIPLY', pw, isp)
dv = N.new('ShaderNodeVectorMath'); dv.operation = 'DISTANCE'
Lk.new(geo.outputs['Position'], dv.inputs[0]); dv.inputs[1].default_value = (0.0, 0.0, 0.42)
km = math_node('DIVIDE', dv.outputs['Value'], 1000.0)
cc = N.new('ShaderNodeCombineXYZ'); Lk.new(w, cc.inputs['X']); Lk.new(km, cc.inputs['Y'])
em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0; Lk.new(cc.outputs[0], em.inputs['Color'])
out = N.new('ShaderNodeOutputMaterial'); Lk.new(em.outputs[0], out.inputs['Surface'])

import land_lib as L
L.render_settings(sc)
sc.view_layers[0].material_override = m
c = sc.cycles
c.samples = 8
c.use_adaptive_sampling = False
c.use_denoising = False
c.max_bounces = 0
c.transparent_max_bounces = 0
sc.view_settings.view_transform = 'Standard'
exr = out_prefix + '_sway.exr'
sc.render.filepath = exr
print('sway: render %dx%d' % (sc.render.resolution_x, sc.render.resolution_y), flush=True)
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(exr)
Wd, Hd = im.size
px = np.empty(Wd * Hd * 4, dtype=np.float32)
im.pixels.foreach_get(px)
px = px.reshape(Hd, Wd, 4)[::-1]                       # rows from the top
a = np.clip(px[..., 3], 0, 1)
sv = np.where(a > 0.02, px[..., 0] / np.maximum(a, 1e-3), 0.0)
dist_km = np.where(a > 0.02, px[..., 1] / np.maximum(a, 1e-3), 30.0)
sv = np.clip(sv, 0, 1) * np.clip(0.3 / np.maximum(dist_km, 1e-3), 0, 1)

# the released picture's crop, at half size: columns c0..c1 of the band, from its land's top row to its foot
meta = json.load(open(os.path.join(lands_dir, pid + '.json')))
Wf, Hf = 4096, 1024
c0 = int(round((45.0 - 40.0) / 90.0 * Wf)); c1 = Wf - c0
r_land = Hf - int(meta['size'][1])
h0, h1 = r_land // 2, Hd
w0, w1 = c0 // 2, c1 // 2
crop = sv[h0:h1, w0:w1]
cov = a[h0:h1, w0:w1]
tw, th = int(meta['size'][0]) // 2, (int(meta['size'][1]) + 1) // 2
crop = crop[-th:, :tw]
cov = cov[-th:, :tw]
g = np.asarray(Image.fromarray(np.round(crop * 255).astype(np.uint8), 'L').filter(ImageFilter.MaxFilter(5)))
g = np.asarray(Image.fromarray(g, 'L').filter(ImageFilter.GaussianBlur(1.2)))
Image.fromarray(g, 'L').save(out_prefix + '_sway.png', optimize=True)

# the check: the render's cover against the released mask's (its red), both at half size
mk = np.asarray(Image.open(os.path.join(lands_dir, pid + '_mask.png')).convert('RGB'), np.float32)[..., 0] / 255.0
mk2 = np.asarray(Image.fromarray(np.round(mk * 255).astype(np.uint8), 'L').resize((tw, th), Image.BILINEAR), np.float32) / 255.0
A1, A2 = cov > 0.5, mk2 > 0.5
iou = float((A1 & A2).sum()) / max(1, float((A1 | A2).sum()))
rep = dict(place=pid, plants=n_pl, kinds=kinds, size=[tw, th], iou=round(iou, 4),
           mad=round(float(np.abs(cov - mk2).mean()), 4), sway_share=round(float((g > 2).mean()), 3))
json.dump(rep, open(out_prefix + '_check.json', 'w'))
print('sway:', json.dumps(rep), flush=True)
