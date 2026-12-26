"""Settings, option 2: a Greek sundial. A block of marble hollowed into a bowl, as the old dials of Athens were (a hemicycle), its hour lines
and the three day curves inlaid in gold, a gold gnomon reaching over the bowl; it stands on a short fluted pillar. The shadow of the gnomon
points at the room open. Live: drag the sun across the sky and the shadow moves from room to room; the room it rests on opens.
    blender python: python ipv_sundial.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C
from mathutils import Vector


def build(s, look):
    g, mb = C.gold(0.2), C.marble()
    R = 0.62                                                # the bowl's radius
    blk = C.box('block', (1.56, 1.0, 0.96), mb, loc=(0, 0, 0.0))
    cut = C.sphere('hollow', R, None, loc=(0, -0.50, 0.48), segs=128)
    bo = blk.modifiers.new('bowl', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
    C.bpy.context.view_layer.objects.active = blk; C.bpy.ops.object.modifier_apply(modifier='bowl')
    C.bpy.data.objects.remove(cut)
    for p in blk.data.polygons: p.use_smooth = False
    bv = blk.modifiers.new('bevel', 'BEVEL'); bv.width = 0.012; bv.segments = 3; bv.limit_method = 'ANGLE'
    ws = blk.modifiers.new('normals', 'WEIGHTED_NORMAL')
    # its hour lines: eleven, from the gnomon's foot down the bowl; and three day curves across them (the solstices and the equinox)
    c = Vector((0, -0.50, 0.48)); r = R - 0.004
    for h in range(11):
        a = math.radians(-75 + h * 15)                     # each hour line in a plane through the bowl's axis
        pts = []
        for j in range(16):
            e = math.radians(5 + j * 5.2)
            d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e) * 0.0 + math.cos(e) * 0.0, 0)) if False else Vector((math.sin(a) * math.sin(e), math.cos(e) * 0.0 + math.sin(e) * math.cos(a) * 0.0, 0))
            p = c + Vector((math.sin(a) * math.sin(e), math.cos(e), -math.cos(a) * math.sin(e))) * r
            if p.y > -0.50 + 0.0 and p.z < 0.48: pts.append(tuple(p))
        if len(pts) > 3: C.tube('hour', pts, 0.0045, g)
    for k, e0 in enumerate((24, 47, 70)):
        pts = []
        for h in range(-75, 76, 5):
            a = math.radians(h); e = math.radians(e0)
            p = c + Vector((math.sin(a) * math.sin(e), math.cos(e), -math.cos(a) * math.sin(e))) * r
            pts.append(tuple(p))
        C.tube('day curve', pts, 0.0045, g)
    # the gnomon: a gold rod from the bowl's back edge out over it, with a small sphere at its tip
    C.tube('gnomon', [(0, 0.12, 0.48), (0, -0.10, 0.50), (0, -0.36, 0.52)], 0.012, g)
    C.sphere('tip', 0.02, g, loc=(0, -0.37, 0.52), segs=16)
    # a gold edge along the bowl's lip, and the pillar under it
    C.box('lip', (1.58, 0.03, 0.02), g, loc=(0, -0.51, 0.49), bevel=0.004)
    C.box('cap', (1.66, 1.10, 0.06), mb, loc=(0, 0, -0.51), bevel=0.01)
    C.cyl('pillar', 0.36, 0.80, mb, loc=(0, 0, -0.94), verts=64)
    for k in range(16):
        a = 2 * math.pi * k / 16; C.cyl('flute', 0.03, 0.74, C.dielectric('groove', (0.6, 0.58, 0.55), 0.5), loc=(0.36 * math.cos(a), 0.36 * math.sin(a), -0.94), verts=10)
    C.box('base', (1.0, 0.9, 0.10), mb, loc=(0, 0, -1.38), bevel=0.012)
    C.box('gold base', (1.02, 0.92, 0.02), g, loc=(0, 0, -1.325), bevel=0.004)


if __name__ == '__main__':
    C.main(build, 'settings_sundial', dict(el=26, az=-22, lens=80))
