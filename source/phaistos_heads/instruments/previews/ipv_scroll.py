"""The Guide, option 2: a scroll from the Library of Alexandria. A papyrus sheet held open between two rollers of dark wood capped in gold,
written in six columns, one for each of the guide's rooms (the marks are drawn, not words), a red title tag hanging from its roller. Live:
drag to roll it on; a column pressed opens its room.
    blender python: python ipv_scroll.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C
from PIL import Image, ImageDraw, ImageFilter

NAMES = ['Start here', 'Chat and Code', 'Models and devices', 'Making and study', 'Around the app', 'More']


def papyrus(path):
    """the sheet: papyrus fibres crossing, six columns of writing marks, each under its room's name"""
    W, H = 3072, 1024; rnd = random.Random(3)
    im = Image.new('RGB', (W, H), (214, 186, 132)); d = ImageDraw.Draw(im)
    for y in range(0, H, 3):                                 # the fibres, across and along
        c = rnd.randint(-14, 10); d.line([(0, y), (W, y)], fill=(214 + c, 186 + c, 132 + c // 2), width=2)
    for x in range(0, W, 5):
        if rnd.random() < 0.35: c = rnd.randint(-12, 6); d.line([(x, 0), (x, H)], fill=(205 + c, 176 + c, 124 + c // 2), width=1)
    for k in range(6):
        x0 = 120 + k * 480
        try:
            from PIL import ImageFont
            f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 66)
        except Exception:
            f = None
        d.text((x0, 70), NAMES[k], fill=(120, 34, 22), font=f)
        for row in range(17):
            y = 170 + row * 46; x = x0
            while x < x0 + 380 - 20:
                w = rnd.choice((10, 14, 18, 22, 26)); h = rnd.choice((14, 18, 22))
                kind = rnd.random()
                if kind < 0.5: d.line([(x, y + 22), (x + w * 0.4, y + 22 - h), (x + w, y + 22)], fill=(52, 34, 22), width=4)
                elif kind < 0.8: d.ellipse([x, y + 22 - h, x + w, y + 22], outline=(52, 34, 22), width=4)
                else: d.line([(x + w / 2, y + 22 - h), (x + w / 2, y + 22)], fill=(52, 34, 22), width=4)
                x += w + rnd.choice((4, 6, 8)) + (14 if rnd.random() < 0.15 else 0)
    im = im.filter(ImageFilter.GaussianBlur(0.8)); im.save(path)


def build(s, look):
    work = os.environ.get('IPV_WORK', '/tmp'); tp = os.path.join(work, 'papyrus.png')
    if not os.path.exists(tp): papyrus(tp)
    g, wood = C.gold(0.2), C.dielectric('wood', (0.10, 0.05, 0.025), 0.45, coat=0.4)
    pap = C.image_material('papyrus', tp, rough=0.75)
    pap.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.08 if 'Subsurface Weight' in pap.node_tree.nodes['Principled BSDF'].inputs else 0
    # the open sheet: a strip bent into a gentle trough, made of many rows so that it bends smoothly
    import bmesh
    me = C.bpy.data.meshes.new('sheet'); bm = bmesh.new(); NX, NY = 120, 20; L, Hh = 2.6, 0.86
    vs = [[bm.verts.new(((i / NX - 0.5) * L, -0.10 * math.cos((i / NX - 0.5) * math.pi) ** 2 + 0.06 * math.sin(j / NY * math.pi) * 0.0, (j / NY - 0.5) * Hh)) for j in range(NY + 1)] for i in range(NX + 1)]
    uv = bm.loops.layers.uv.new()
    for i in range(NX):
        for j in range(NY):
            f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uv].uv = (a / NX, b / NY)
    bm.to_mesh(me); bm.free()
    sh = C.bpy.data.objects.new('sheet', me); C.bpy.context.collection.objects.link(sh); C.give(sh, pap)
    for p in me.polygons: p.use_smooth = True
    sd = sh.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.006
    # the two rollers, each with the sheet wound round it, gold-capped
    wound = C.noisy('wound papyrus', (0.50, 0.37, 0.20), (0.62, 0.48, 0.28), scale=30, rough=0.8, bump=0.1)
    for sx in (1, -1):
        X = 1.38 * sx
        C.cyl('wound', 0.13 + (0.05 if sx > 0 else 0.0), 0.88, wound, loc=(X, 0.02, 0), verts=64)
        C.cyl('roller', 0.035, 1.16, wood, loc=(X, 0.02, 0), verts=24)
        for sz in (1, -1):
            C.lathe('knob', [(0.0, 0.0), (0.06, 0.0), (0.075, 0.03), (0.05, 0.07), (0.06, 0.10), (0.0, 0.12)], segs=32, mat=g).location = (X, 0.02, 0.58 * sz) if sz > 0 else (X, 0.02, -0.58)
            if sz < 0: C.bpy.context.active_object.rotation_euler = (math.pi, 0, 0)
    # the red title tag on its cord
    C.tube('cord', [(1.38, -0.06, 0.40), (1.46, -0.16, 0.20), (1.50, -0.18, 0.02)], 0.006, C.dielectric('cord', (0.5, 0.36, 0.2), 0.7))
    C.box('tag', (0.16, 0.01, 0.26), C.dielectric('red tag', (0.42, 0.05, 0.04), 0.55), loc=(1.52, -0.19, -0.12), bevel=0.01)


if __name__ == '__main__':
    os.environ.setdefault('IPV_WORK', sys.argv[1] if len(sys.argv) > 1 else '/tmp')
    C.main(build, 'guide_scroll', dict(el=14, az=-12, lens=80))
