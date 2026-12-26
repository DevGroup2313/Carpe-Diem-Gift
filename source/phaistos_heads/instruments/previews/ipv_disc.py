"""The Guide, option 3: the Phaistos Disc, which gives the app its name. A disc of fired clay set in a thin gold rim on a gold stand; a spiral
of stamped signs runs from its edge to its heart, parted into fields as the old disc's are (the signs are drawn here, in that manner, after no
one sign of it), and six gold studs along the spiral mark the guide's six rooms. Live: the disc turns to the room pressed; it rests at an angle,
catching the light, and sways a little when touched.
    blender python: python ipv_disc.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C
from PIL import Image, ImageDraw, ImageFilter


def sign(d, kind, x, y, s, a):
    """one stamp, centred at x, y, about s across, turned by a (white stands high: here, the stamp's floor lies deep)"""
    ca, sa = math.cos(a), math.sin(a)
    P = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    if kind == 0:   # a head with a crest
        d.ellipse([P(-0.25, -0.25)[0], P(-0.25, -0.25)[1], P(0.25, 0.25)[0], P(0.25, 0.25)[1]], fill=255) if abs(a) < 1e-6 else d.polygon([P(math.cos(t) * 0.24, math.sin(t) * 0.24) for t in [i * 0.5 for i in range(13)]], fill=255)
        for k in range(5): d.line([P(-0.2 + k * 0.1, -0.22), P(-0.24 + k * 0.12, -0.48)], fill=255, width=max(2, int(s * 0.06)))
    elif kind == 1:   # a walking figure
        d.polygon([P(0, -0.45), P(0.08, -0.32), P(0, -0.2), P(-0.08, -0.32)], fill=255)
        d.line([P(0, -0.2), P(0, 0.12)], fill=255, width=max(2, int(s * 0.09)))
        d.line([P(0, 0.12), P(-0.16, 0.45)], fill=255, width=max(2, int(s * 0.08))); d.line([P(0, 0.12), P(0.18, 0.43)], fill=255, width=max(2, int(s * 0.08)))
        d.line([P(-0.2, -0.05), P(0.2, -0.12)], fill=255, width=max(2, int(s * 0.07)))
    elif kind == 2:   # a fish
        d.polygon([P(-0.4, 0), P(-0.1, -0.18), P(0.25, -0.08), P(0.42, -0.2), P(0.38, 0), P(0.42, 0.2), P(0.25, 0.08), P(-0.1, 0.18)], fill=255)
    elif kind == 3:   # a bird
        d.polygon([P(-0.4, -0.05), P(-0.1, -0.2), P(0.2, -0.1), P(0.42, -0.32), P(0.32, 0.0), P(0.1, 0.12), P(-0.2, 0.1)], fill=255)
    elif kind == 4:   # a rosette
        for k in range(8):
            t = k * math.pi / 4; d.polygon([P(0, 0), P(0.42 * math.cos(t - 0.25), 0.42 * math.sin(t - 0.25)), P(0.42 * math.cos(t + 0.25), 0.42 * math.sin(t + 0.25))], fill=255)
    elif kind == 5:   # a ship
        d.polygon([P(-0.42, 0.1), P(0.42, 0.1), P(0.3, 0.3), P(-0.34, 0.3)], fill=255)
        d.line([P(-0.05, 0.1), P(-0.05, -0.42)], fill=255, width=max(2, int(s * 0.06)))
        d.polygon([P(-0.02, -0.38), P(0.32, -0.02), P(-0.02, -0.02)], fill=255)
    elif kind == 6:   # a shield with seven dots
        d.polygon([P(math.cos(t) * 0.36, math.sin(t) * 0.36) for t in [i * 0.4 for i in range(16)]], fill=255)
        for k in range(7):
            t = k * 2 * math.pi / 7; c = P(0.2 * math.cos(t), 0.2 * math.sin(t)); d.ellipse([c[0] - s * 0.05, c[1] - s * 0.05, c[0] + s * 0.05, c[1] + s * 0.05], fill=90)
    elif kind == 7:   # a branch
        d.line([P(0, 0.45), P(0, -0.45)], fill=255, width=max(2, int(s * 0.07)))
        for k in range(4):
            v = -0.3 + k * 0.2; d.line([P(0, v), P(-0.25, v - 0.15)], fill=255, width=max(2, int(s * 0.06))); d.line([P(0, v), P(0.25, v - 0.15)], fill=255, width=max(2, int(s * 0.06)))


def face(path, N=2048):
    """the disc's face: a spiral band of fields, each with two to five stamps, the fields parted by short lines"""
    rnd = random.Random(11); im = Image.new('L', (N, N), 0); d = ImageDraw.Draw(im); c = N / 2
    R0, R1, turns = N * 0.46, N * 0.09, 4.2
    def at(t):           # the spiral's middle at t (0 at the rim, 1 at the heart)
        r = R0 + (R1 - R0) * t; a = -math.pi / 2 + t * turns * 2 * math.pi; return r, a
    band = (R0 - R1) / turns
    # the spiral's own line, cut in
    pts = []
    for i in range(1201):
        t = i / 1200; r, a = at(t); rr = r + band / 2; pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.line(pts, fill=255, width=7)
    t = 0.0
    while t < 0.985:
        r, a = at(t); field = (2.2 + rnd.random() * 1.5) * band * 0.55 / max(r, 1)
        n = rnd.randint(2, 4)
        for j in range(n):
            tt = t + (j + 0.5) / n * field / (turns * 2 * math.pi)
            rj, aj = at(tt); sign(d, rnd.randint(0, 7), c + rj * math.cos(aj), c + rj * math.sin(aj), band * 0.62, aj + math.pi / 2)
        t2 = t + field / (turns * 2 * math.pi); r2, a2 = at(t2)
        d.line([(c + (r2 - band * 0.46) * math.cos(a2), c + (r2 - band * 0.46) * math.sin(a2)), (c + (r2 + band * 0.46) * math.cos(a2), c + (r2 + band * 0.46) * math.sin(a2))], fill=255, width=6)
        t = t2
    d.ellipse([c - R1 * 0.7, c - R1 * 0.7, c + R1 * 0.7, c + R1 * 0.7], outline=255, width=6)
    sign(d, 4, c, c, R1 * 0.9, 0.0)
    im = im.filter(ImageFilter.GaussianBlur(2.4)); im = Image.eval(im, lambda v: 255 - v)       # the stamps pressed in
    im.save(path)


def build(s, look):
    work = os.environ.get('IPV_WORK', '/tmp'); fp = os.path.join(work, 'disc_face.png')
    if not os.path.exists(fp): face(fp)
    g = C.gold(0.2)
    cl = C.noisy('fired clay', (0.34, 0.16, 0.075), (0.50, 0.27, 0.14), scale=6.0, rough=0.86, bump=0.25)
    nt = cl.node_tree; b = nt.nodes['Principled BSDF']
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = C.bpy.data.images.load(fp); im.image.colorspace_settings.name = 'Non-Color'
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.5, 0.5, 1); mp.inputs['Location'].default_value = (0.5, 0.5, 0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], im.inputs['Vector']); im.extension = 'CLIP'
    old = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeBump'][0]
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.025
    nt.links.new(im.outputs['Color'], bp.inputs['Height']); nt.links.new(old.outputs['Normal'], bp.inputs['Normal']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    # the deep stamps a little darker, as dust and shadow keep them
    dk = nt.nodes.new('ShaderNodeMix'); dk.data_type = 'RGBA'; ramp = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeValToRGB'][0]
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(im.outputs['Color'], inv.inputs[1])
    nt.links.new(inv.outputs[0], dk.inputs['Factor']); nt.links.new(ramp.outputs['Color'], dk.inputs['A']); dk.inputs['B'].default_value = (0.24, 0.13, 0.07, 1)
    nt.links.new(dk.outputs['Result'], b.inputs['Base Color'])
    disc = C.cyl('disc', 1.0, 0.14, cl, verts=192, bevel=0.03)
    disc.rotation_euler = (math.radians(72), 0, math.radians(8))
    rim = C.torus('rim', 1.005, 0.035, g, minor=18); rim.rotation_euler = disc.rotation_euler
    # six gold studs on the spiral, the guide's rooms
    import mathutils
    R0, R1, turns = 0.92, 0.18, 4.2
    M = disc.rotation_euler.to_matrix()
    for k in range(6):
        t = 0.04 + k * 0.17; r = R0 + (R1 - R0) * t; a = -math.pi / 2 + t * turns * 2 * math.pi
        p = M @ mathutils.Vector((r * math.cos(a), -r * math.sin(a), 0.075))
        C.sphere('stud', 0.035, g, loc=tuple(p), segs=24)
    # the gold stand: a cradle under the disc's foot and a ring foot
    C.tube('cradle', [(-0.62, 0.30, -0.80), (-0.35, 0.05, -1.02), (0.0, 0.0, -1.06), (0.35, 0.05, -1.02), (0.62, 0.30, -0.80)], 0.03, g)
    C.cyl('stem', 0.03, 0.22, g, loc=(0, 0.05, -1.16), verts=24)
    C.lathe('foot', [(0.0, -1.36), (0.42, -1.36), (0.44, -1.33), (0.36, -1.29), (0.10, -1.27), (0.0, -1.27)], mat=g)


if __name__ == '__main__':
    os.environ.setdefault('IPV_WORK', sys.argv[1] if len(sys.argv) > 1 else '/tmp')
    C.main(build, 'guide_disc', dict(el=10, az=-14, lens=80))
