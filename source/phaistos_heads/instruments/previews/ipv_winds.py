"""Settings, option 1: the Tower of the Winds. A small copy of Athens's eight-sided marble tower on its steps: a frieze of wind under the
roof (flowing lines, no figures), sundial lines cut in each face, a roof of eight marble slopes, and a gold vane on its top. Seven of its faces
are the rooms of Settings, the eighth its door. Live: the tower turns to bring the room pressed to the front, and the vane swings round to point.
    blender python: python ipv_winds.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C
from PIL import Image, ImageDraw, ImageFilter


def faces_tex(path):
    """the tower's face, unrolled over its eight sides: a frieze of wind at the top, sundial lines below; white stands high"""
    W, H = 4096, 1024; im = Image.new('L', (W, H), 128); d = ImageDraw.Draw(im); fw = W / 8
    for k in range(8):
        x0 = k * fw
        # the frieze: long flowing strokes, each face's wind its own way
        for j in range(7):
            y = 40 + j * 22; pts = [(x0 + 20 + i * (fw - 40) / 40, y + 18 * math.sin(i * 0.45 + k + j * 0.7)) for i in range(41)]
            d.line(pts, fill=230, width=7)
        d.rectangle([x0, 210, x0 + fw, 222], fill=200)
        # the sundial: hour lines from one point, under the frieze
        cx, cy = x0 + fw / 2, 300
        for h in range(-5, 6):
            a = math.radians(90 + h * 14); d.line([(cx, cy), (cx + 360 * math.cos(a), cy + 360 * math.sin(a))], fill=70, width=5)
        for r in (180, 300):
            d.arc([cx - r, cy - r, cx + r, cy + r], 20, 160, fill=70, width=4)
        if k == 0:                                            # the door
            d.rectangle([x0 + fw * 0.3, 640, x0 + fw * 0.7, H], fill=20)
        d.line([(x0, 0), (x0, H)], fill=150, width=6)
    im = im.filter(ImageFilter.GaussianBlur(2.0)); im.save(path)


def build(s, look):
    work = os.environ.get('IPV_WORK', '/tmp'); fp = os.path.join(work, 'winds_faces.png')
    if not os.path.exists(fp): faces_tex(fp)
    g, mb = C.gold(0.2), C.marble()
    # the steps
    for k, (r, z) in enumerate(((0.86, -1.26), (0.76, -1.14), (0.66, -1.02))):
        C.cyl('step', r, 0.12, mb, loc=(0, 0, z), verts=8, bevel=0.01).rotation_euler = (0, 0, math.pi / 8)
    # the tower: its faces carry the frieze and the sundials as relief
    m2 = C.marble(); nt = m2.node_tree; b = nt.nodes['Principled BSDF']
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = C.bpy.data.images.load(fp); im.image.colorspace_settings.name = 'Non-Color'
    uv = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(uv.outputs['UV'], im.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.7; bp.inputs['Distance'].default_value = 0.012
    nt.links.new(im.outputs['Color'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    # gold where the texture is light (the wind's strokes) or dark (the sundial's lines and the door): an inlay in the marble
    lo = nt.nodes.new('ShaderNodeMath'); lo.operation = 'LESS_THAN'; lo.inputs[1].default_value = 0.40; nt.links.new(im.outputs['Color'], lo.inputs[0])
    hi = nt.nodes.new('ShaderNodeMath'); hi.operation = 'GREATER_THAN'; hi.inputs[1].default_value = 0.70; nt.links.new(im.outputs['Color'], hi.inputs[0])
    gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MAXIMUM'; nt.links.new(lo.outputs[0], gm.inputs[0]); nt.links.new(hi.outputs[0], gm.inputs[1])
    ramp = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeValToRGB'][0]
    # the frieze's ground: navy enamel, in the band at the top of each face
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'], sep.inputs['Vector'])
    band = nt.nodes.new('ShaderNodeMath'); band.operation = 'GREATER_THAN'; band.inputs[1].default_value = 0.79; nt.links.new(sep.outputs['Y'], band.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(band.outputs[0], mx.inputs['Factor']); nt.links.new(ramp.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (0.02, 0.05, 0.14, 1)
    mg = nt.nodes.new('ShaderNodeMix'); mg.data_type = 'RGBA'; nt.links.new(gm.outputs[0], mg.inputs['Factor']); nt.links.new(mx.outputs['Result'], mg.inputs['A']); mg.inputs['B'].default_value = (1.0, 0.70, 0.27, 1)
    nt.links.new(mg.outputs['Result'], b.inputs['Base Color']); nt.links.new(gm.outputs[0], b.inputs['Metallic'])
    tw = C.cyl('tower', 0.58, 1.70, m2, loc=(0, 0, -0.11), verts=8); tw.rotation_euler = (0, 0, math.pi / 8)
    # its faces each given the whole height of the texture, one eighth of its width (so that the frieze sits at the top of every face)
    me = tw.data; uvl = me.uv_layers.active
    for poly in me.polygons:
        if abs(poly.normal.z) > 0.5: continue
        cx, cy = poly.center.x, poly.center.y; k = int(round(((math.atan2(cy, cx) - math.pi / 8) % (2 * math.pi)) / (2 * math.pi / 8))) % 8
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            a = (math.atan2(v.y, v.x) - math.atan2(cy, cx)); a = (a + math.pi) % (2 * math.pi) - math.pi
            uvl.data[li].uv = ((k + 0.5 + (0.5 if a > 0 else -0.5)) / 8.0, (v.z + 0.85) / 1.70)
    for p in tw.data.polygons: p.use_smooth = False
    C.cyl('cornice', 0.64, 0.08, mb, loc=(0, 0, 0.78), verts=8, bevel=0.01).rotation_euler = (0, 0, math.pi / 8)
    C.cyl('gold band', 0.605, 0.025, g, loc=(0, 0, 0.72), verts=8).rotation_euler = (0, 0, math.pi / 8)
    C.cyl('gold foot', 0.605, 0.025, g, loc=(0, 0, -0.95), verts=8).rotation_euler = (0, 0, math.pi / 8)
    # the roof: eight sloping marble faces, gold at their ridges, a gold capital at the top
    roof = C.lathe('roof', [(0.0, 0.82), (0.66, 0.82), (0.50, 0.96), (0.30, 1.08), (0.10, 1.16), (0.0, 1.18)], segs=8, mat=mb); roof.rotation_euler = (0, 0, math.pi / 8)
    for p in roof.data.polygons: p.use_smooth = False
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        C.tube('ridge', [(0.66 * math.cos(a), 0.66 * math.sin(a), 0.825), (0.50 * math.cos(a), 0.50 * math.sin(a), 0.965), (0.30 * math.cos(a), 0.30 * math.sin(a), 1.085), (0.10 * math.cos(a), 0.10 * math.sin(a), 1.165)], 0.012, g)
    C.lathe('capital', [(0.0, 1.16), (0.08, 1.16), (0.10, 1.22), (0.05, 1.26), (0.0, 1.27)], segs=32, mat=g)
    # the vane: a gold rod, an arrow and a crescent, as a wind vane points
    C.cyl('rod', 0.012, 0.42, g, loc=(0, 0, 1.47), verts=16)
    C.box('arrow', (0.56, 0.012, 0.03), g, loc=(0.08, 0, 1.56), bevel=0.004).rotation_euler = (0, 0, math.radians(-20))
    head = C.lathe('arrow head', [(0.0, 0.0), (0.05, 0.0), (0.0, 0.12)], segs=4, mat=g); head.rotation_euler = (0, math.pi / 2, math.radians(-20)); head.location = (0.08 + 0.28 * math.cos(math.radians(-20)), 0.28 * math.sin(math.radians(-20)), 1.56)
    C.torus('crescent', 0.07, 0.012, g, loc=(0, 0, 1.70), rot=(math.pi / 2, 0, 0), major=48, minor=8)
    C.sphere('ball', 0.03, g, loc=(0, 0, 1.30), segs=16)


if __name__ == '__main__':
    os.environ.setdefault('IPV_WORK', sys.argv[1] if len(sys.argv) > 1 else '/tmp')
    C.main(build, 'settings_winds', dict(el=12, az=-24, lens=80))
