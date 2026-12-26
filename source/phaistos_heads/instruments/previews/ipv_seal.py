"""Mentes, option 1: a Babylonian cylinder seal. A lapis cylinder carved round with figures (each a model kept: a striding lion, a palm,
the star and the crescent, a figure with a staff, a band of wedge marks; drawn here, after no one seal), held on its gold pin in a gold bow,
rolling its picture out in soft clay. Live: drag to roll it, and the picture lengthens in the clay; press a figure to choose that model.
    blender python: python ipv_seal.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))


def frieze(path, inverse=False):
    """the seal's carving, unrolled: white stands high. 2048 x 768, one turn of the cylinder"""
    W, H = 2048, 768
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 46], fill=150); d.rectangle([0, H - 46, W, H], fill=150)          # the plain bands at the ends
    # a striding lion
    x0, y0 = 120, 250
    d.ellipse([x0, y0, x0 + 330, y0 + 150], fill=255)                                     # body
    d.ellipse([x0 + 280, y0 - 70, x0 + 420, y0 + 80], fill=255)                           # head and mane
    for k in range(9):
        a = -1.2 + k * 0.33; d.ellipse([x0 + 330 + 95 * math.cos(a) - 30, y0 + 5 + 95 * math.sin(a) - 30, x0 + 330 + 95 * math.cos(a) + 30, y0 + 5 + 95 * math.sin(a) + 30], fill=235)
    d.polygon([(x0 + 400, y0 + 10), (x0 + 470, y0 + 30), (x0 + 400, y0 + 60)], fill=255)  # jaw
    for lx, ly in ((x0 + 30, 0), (x0 + 95, 20), (x0 + 240, 0), (x0 + 300, 20)):
        d.polygon([(lx, y0 + 110), (lx + 46, y0 + 110), (lx + 40 + ly, y0 + 330), (lx + 8 + ly, y0 + 330)], fill=255)
    d.line([(x0, y0 + 60), (x0 - 70, y0 - 40), (x0 - 95, y0 - 20)], fill=255, width=22)   # tail
    # a palm
    px = 820
    d.polygon([(px - 18, 680), (px + 18, 680), (px + 10, 260), (px - 10, 260)], fill=255)
    for k in range(7):
        a = math.pi * (0.1 + k * 0.133); ex, ey = px + 210 * math.cos(a + math.pi), 260 - 150 * math.sin(a)
        d.line([(px, 260), ((px + ex) / 2, (260 + ey) / 2 - 40), (ex, ey)], fill=255, width=26)
    for k in range(5): d.ellipse([px - 60 + k * 24, 280, px - 36 + k * 24, 330], fill=230)
    # the star and the crescent above a figure with a staff
    sx, sy = 1180, 170
    for k in range(8):
        a = k * math.pi / 4; d.polygon([(sx, sy), (sx + 95 * math.cos(a - 0.12), sy + 95 * math.sin(a - 0.12)), (sx + 125 * math.cos(a), sy + 125 * math.sin(a)), (sx + 95 * math.cos(a + 0.12), sy + 95 * math.sin(a + 0.12))], fill=255)
    d.ellipse([sx - 38, sy - 38, sx + 38, sy + 38], fill=255)
    d.ellipse([1330, 90, 1470, 230], fill=255); d.ellipse([1360, 80, 1490, 210], fill=0)
    fx = 1300
    d.ellipse([fx - 45, 300, fx + 45, 390], fill=255)                                     # head
    d.polygon([(fx - 70, 395), (fx + 70, 395), (fx + 120, 690), (fx - 120, 690)], fill=255)   # robe
    for k in range(6): d.line([(fx - 95 + k * 38, 470 + k * 6), (fx - 80 + k * 38, 690)], fill=200, width=8)
    d.line([(fx + 95, 330), (fx + 150, 690)], fill=255, width=20)                         # staff
    # a band of wedge marks, in rows (no writing: marks only)
    import random
    rnd = random.Random(7)
    for row in range(5):
        x = 1560
        while x < 1990:
            w = rnd.choice((26, 34, 42)); y = 120 + row * 110
            d.polygon([(x, y), (x + w, y + 14), (x, y + 28)], fill=255)
            if rnd.random() < 0.5: d.line([(x + w * 0.5, y + 14), (x + w * 0.5, y + 70)], fill=255, width=9)
            x += w + rnd.choice((10, 16, 22))
    for k in (520, 1010, 1540): d.line([(k, 60), (k, H - 60)], fill=120, width=6)
    im = im.filter(ImageFilter.GaussianBlur(3.2))
    if inverse: im = Image.eval(im, lambda v: 255 - v)
    im.save(path)


def build(s, look):
    work = os.environ.get('IPV_WORK', '/tmp'); hp = os.path.join(work, 'seal_frieze.png'); hn = os.path.join(work, 'seal_frieze_in.png')
    if not os.path.exists(hp): frieze(hp); frieze(hn, True)
    g = C.gold(0.17)
    # the lapis: deep blue, clouded with paler blue and with white calcite, flecked with pyrite; its carving cut into the stone
    lap = C.lapis('lapis stone')
    seal = C.cyl('seal', 0.34, 1.12, lap, verts=256)
    seal.rotation_euler = (0, math.pi / 2, 0)
    C.bpy.context.view_layer.objects.active = seal
    # the carving: a true relief, the cylinder cut finely along its length first
    me = seal.data
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    side = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.5]
    bmesh.ops.subdivide_edges(bm, edges=side, cuts=95, use_grid_fill=False)
    bm.to_mesh(me); bm.free()
    tx = C.bpy.data.textures.new('frieze', 'IMAGE'); tx.image = C.bpy.data.images.load(hp); tx.extension = 'EXTEND'
    md = seal.modifiers.new('carve', 'DISPLACE'); md.texture = tx; md.texture_coords = 'UV'; md.strength = 0.022; md.mid_level = 1.0; md.direction = 'NORMAL'
    sub = seal.modifiers.new('fine', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 1
    seal.modifiers.move(1, 0)
    # the gold caps, beaded, and the pin
    for sx in (1, -1):
        cap = C.lathe('cap', [(0.0, 0.0), (0.352, 0.0), (0.362, 0.014), (0.356, 0.038), (0.30, 0.052), (0.11, 0.064), (0.0, 0.066)], mat=g)
        cap.rotation_euler = (0, math.pi / 2 * sx, 0); cap.location = (0.558 * sx, 0, 0)
        for k in range(44):
            a = 2 * math.pi * k / 44
            C.sphere('bead', 0.011, g, loc=(0.566 * sx, 0.357 * math.cos(a), 0.357 * math.sin(a)), segs=12)
    C.cyl('pin', 0.028, 1.56, g, rot=(0, math.pi / 2, 0))
    # two gold forks on the clay carry the pin's ends, so that it rolls as a roller does
    for sx in (1, -1):
        X = 0.74 * sx
        C.tube('fork', [(X, -0.16, -0.36), (X, -0.12, -0.12), (X, -0.05, -0.02), (X, 0.0, 0.05)], 0.022, g)
        C.tube('fork', [(X, 0.16, -0.36), (X, 0.12, -0.12), (X, 0.05, -0.02), (X, 0.0, 0.05)], 0.022, g)
        C.lathe('foot', [(0.0, -0.40), (0.13, -0.40), (0.12, -0.37), (0.06, -0.35), (0.0, -0.345)], mat=g).location = (X, 0, 0.0)
        C.sphere('end', 0.045, g, loc=(0.80 * sx, 0, 0), segs=32)
    # the clay: unbaked earth, its edges pressed by fingers, and the picture rolled out in it twice over, the carving's other side
    cl = C.noisy('clay', (0.33, 0.20, 0.12), (0.47, 0.32, 0.21), scale=7.0, rough=0.95, bump=0.3)
    nt = cl.node_tree; bd = nt.nodes['Principled BSDF']
    im2 = nt.nodes.new('ShaderNodeTexImage'); im2.image = C.bpy.data.images.load(hn); im2.image.colorspace_settings.name = 'Non-Color'; im2.extension = 'REPEAT'
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.47, 0.89, 1); mp.inputs['Location'].default_value = (0.0, 0.5, 0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], im2.inputs['Vector'])
    old = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeBump'][0]
    bp2 = nt.nodes.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = 1.0; bp2.inputs['Distance'].default_value = 0.03
    nt.links.new(im2.outputs['Color'], bp2.inputs['Height']); nt.links.new(old.outputs['Normal'], bp2.inputs['Normal']); nt.links.new(bp2.outputs['Normal'], bd.inputs['Normal'])
    slab = C.box('clay', (2.9, 1.1, 0.14), cl, loc=(-0.62, 0, -0.475), bevel=0.06)
    me = slab.data
    bm = bmesh.new(); bm.from_mesh(me)
    top = [f for f in bm.faces if f.normal.z > 0.9]
    bmesh.ops.subdivide_edges(bm, edges=list({e for f in top for e in f.edges}), cuts=220, use_grid_fill=True)
    bm.to_mesh(me); bm.free()
    tx2 = C.bpy.data.textures.new('rolled', 'IMAGE'); tx2.image = C.bpy.data.images.load(hn); tx2.extension = 'REPEAT'; tx2.repeat_x = 1
    em = C.bpy.data.objects.new('roll', None); C.bpy.context.collection.objects.link(em)
    em.location = (-0.62, 0.0, -0.40); em.scale = (2 * math.pi * 0.34 / 2.0, 1.12 / 2.0, 1)       # one turn of the seal along the clay
    md2 = slab.modifiers.new('rolled', 'DISPLACE'); md2.texture = tx2; md2.texture_coords = 'OBJECT'; md2.texture_coords_object = em
    md2.strength = 0.024; md2.mid_level = 1.0; md2.direction = 'Z'
    vg = slab.vertex_groups.new(name='strip')
    idx = [v.index for v in slab.data.vertices if v.co.z > 0.06 and abs(v.co.y) < 0.50 and v.co.x < 0.62]
    vg.add(idx, 1.0, 'REPLACE'); md2.vertex_group = 'strip'


if __name__ == '__main__':
    os.environ.setdefault('IPV_WORK', sys.argv[1] if len(sys.argv) > 1 else '/tmp')
    C.main(build, 'mentes_seal', dict(el=24, az=-28, lens=80))
