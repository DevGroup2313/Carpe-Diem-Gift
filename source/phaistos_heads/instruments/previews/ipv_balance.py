"""Settings, option 3: a balance wheel in a case of its own. A small temple of gold (four columns, a pediment) holds a navy dial behind
glass; on the dial a gold balance wheel with its timing screws swings on a blue hairspring under its bridge, and the regulator's index points
to one of seven gold marks on an arc, the seven rooms of Settings. Live: the wheel swings; press a mark and the index moves to it.
    blender python: python ipv_balance.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C


def build(s, look):
    g, gp, ne = C.gold(0.2), C.pale_gold(0.26), C.navy_enamel()
    steel = C.metal('blued steel', (0.14, 0.28, 0.62), 0.22)
    gl = C.glass((1, 1, 1), 0.0, 1.5)
    # the temple: a stepped base, four columns, an architrave and a pediment, all gold
    C.box('base', (1.90, 0.62, 0.10), g, loc=(0, 0, -1.10), bevel=0.012)
    C.box('step', (1.76, 0.54, 0.08), g, loc=(0, 0, -1.01), bevel=0.01)
    for x in (-0.78, -0.48, 0.48, 0.78):
        C.cyl('column', 0.055, 1.50, g, loc=(x, -0.18, -0.22), verts=32)
        C.lathe('capital', [(0.0, 0.0), (0.07, 0.0), (0.09, 0.04), (0.0, 0.05)], segs=32, mat=g).location = (x, -0.18, 0.53)
    C.box('architrave', (1.84, 0.56, 0.10), g, loc=(0, 0, 0.62), bevel=0.01)
    import bmesh
    def prism(name, w, h, d, z, y, mat):
        me = C.bpy.data.meshes.new(name); bm = bmesh.new()
        f = [bm.verts.new((-w, y - d, z)), bm.verts.new((w, y - d, z)), bm.verts.new((0, y - d, z + h))]
        k = [bm.verts.new((-w, y + d, z)), bm.verts.new((w, y + d, z)), bm.verts.new((0, y + d, z + h))]
        bm.faces.new(f); bm.faces.new(k[::-1])
        for i in range(3): bm.faces.new((f[i], f[(i + 1) % 3], k[(i + 1) % 3], k[i]))
        bm.to_mesh(me); bm.free(); ob = C.bpy.data.objects.new(name, me); C.bpy.context.collection.objects.link(ob); C.give(ob, mat); return ob
    prism('pediment', 0.98, 0.34, 0.28, 0.67, 0.0, g)
    prism('tympanum', 0.80, 0.24, 0.01, 0.71, -0.285, ne)
    # the dial: a navy plate behind glass, set between the inner columns
    C.cyl('dial', 0.40, 0.04, ne, loc=(0, -0.05, -0.18), rot=(math.pi / 2, 0, 0), verts=96)
    C.torus('bezel', 0.41, 0.022, g, loc=(0, -0.08, -0.18), rot=(math.pi / 2, 0, 0), minor=16)
    
    # the seven marks on an arc over the wheel, and the index pointing to the fourth
    for k in range(7):
        a = math.radians(150 - k * 20); C.sphere('mark', 0.022, g, loc=(0.33 * math.cos(a), -0.075, -0.18 + 0.33 * math.sin(a)), segs=16)
    ai = math.radians(150 - 3 * 20)
    C.tube('index', [(0, -0.09, -0.18), (0.14 * math.cos(ai), -0.09, -0.18 + 0.14 * math.sin(ai)), (0.29 * math.cos(ai), -0.09, -0.18 + 0.29 * math.sin(ai))], 0.006, gp)
    # the balance wheel: a gold rim, three arms, twelve screws; the hairspring; the bridge with its jewel
    C.torus('wheel', 0.20, 0.012, g, loc=(0, -0.08, -0.24), rot=(math.pi / 2, 0, 0), minor=12)
    for k in range(3):
        a = math.radians(90 + k * 120); C.box('arm', (0.20, 0.008, 0.012), g, loc=(0.10 * math.cos(a), -0.08, -0.24 + 0.10 * math.sin(a)), bevel=0.002).rotation_euler = (0, -a, 0)
    for k in range(12):
        a = 2 * math.pi * k / 12; C.sphere('screw', 0.012, g, loc=(0.215 * math.cos(a), -0.082, -0.24 + 0.215 * math.sin(a)), segs=12)
    pts = []
    for i in range(400):
        f = i / 399; a = f * 9 * 2 * math.pi; r = 0.02 + 0.10 * f; pts.append((r * math.cos(a), -0.075, -0.24 + r * math.sin(a)))
    C.tube('hairspring', pts, 0.0022, steel, res=2)
    C.tube('bridge', [(-0.30, -0.095, -0.44), (-0.12, -0.095, -0.30), (0.0, -0.095, -0.24)], 0.02, g)
    C.sphere('jewel', 0.016, C.dielectric('sapphire', (0.05, 0.14, 0.55), 0.05, coat=1.0), loc=(0, -0.11, -0.24), segs=16)


if __name__ == '__main__':
    C.main(build, 'settings_balance', dict(el=6, az=-14, lens=80))
