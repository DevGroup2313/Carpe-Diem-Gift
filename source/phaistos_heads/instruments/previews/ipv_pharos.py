"""The Guide, option 1: the lantern of Alexandria's lighthouse. An eight-sided gold lantern on a stepped marble drum; within its columns a
drum of glass rings (a lens of many prisms) turns about a flame, and a soft beam leaves it; a small gold statue stands on its domed roof. Each
of the guide's six rooms is a panel of the lens. Live: the lens turns slowly; a panel pressed swings the beam to it, and its room opens.
    blender python: python ipv_pharos.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C


def build(s, look):
    g, gp, mb = C.gold(0.2), C.pale_gold(0.26), C.marble()
    gl = C.glass((0.97, 0.99, 1.0), 0.0, 1.52)
    # the stepped marble drum it stands on
    C.lathe('drum', [(0.0, -1.30), (0.86, -1.30), (0.86, -1.18), (0.78, -1.16), (0.78, -1.02), (0.70, -1.00), (0.70, -0.70), (0.76, -0.68), (0.76, -0.60), (0.0, -0.60)], mat=mb)
    C.torus('drum band', 0.765, 0.022, g, loc=(0, 0, -0.64), minor=14)
    # the gallery: a gold rail on balusters
    C.torus('rail', 0.74, 0.016, g, loc=(0, 0, -0.38), minor=12)
    for k in range(24):
        a = 2 * math.pi * k / 24; C.cyl('baluster', 0.012, 0.22, g, loc=(0.74 * math.cos(a), 0.74 * math.sin(a), -0.49), verts=12)
    C.lathe('floor', [(0.0, -0.60), (0.62, -0.60), (0.62, -0.56), (0.0, -0.56)], mat=g)
    # the eight columns of the lantern and its two rings
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8; x, y = 0.58 * math.cos(a), 0.58 * math.sin(a)
        C.cyl('column', 0.03, 1.20, g, loc=(x, y, 0.04), verts=24)
        C.lathe('cap', [(0.0, 0.0), (0.045, 0.0), (0.06, 0.04), (0.0, 0.05)], segs=24, mat=g).location = (x, y, 0.64)
    for z in (-0.56, 0.66):
        C.torus('ring', 0.58, 0.03, g, loc=(0, 0, z), minor=14)
    # the lens: a drum of glass rings, prism over prism, about the flame
    for k in range(-5, 6):
        z = k * 0.085
        r = 0.36 + 0.012 * (5 - abs(k))
        C.lathe('prism', [(r - 0.05, z - 0.034), (r + 0.006, z - 0.03), (r + 0.012, z), (r + 0.006, z + 0.03), (r - 0.05, z + 0.034)], segs=72, mat=gl)
    for k in range(6):                                          # its six panels' gold frames, one for each room
        a = 2 * math.pi * k / 6; C.box('mullion', (0.018, 0.018, 0.98), g, loc=(0.40 * math.cos(a), 0.40 * math.sin(a), 0.0)).rotation_euler = (0, 0, a)
    C.torus('lens top', 0.39, 0.02, g, loc=(0, 0, 0.49), minor=12); C.torus('lens foot', 0.39, 0.02, g, loc=(0, 0, -0.49), minor=12)
    flame = C.sphere('flame', 0.10, C.emit((1.0, 0.72, 0.35), 40.0 if look == 'night' else 8.0), loc=(0, 0, 0.0), segs=32); flame.scale = (0.8, 0.8, 1.3)
    if look == 'night':
        lamp = C.bpy.data.lights.new('flame', 'POINT'); lamp.energy = 240; lamp.color = (1.0, 0.70, 0.36); lamp.shadow_soft_size = 0.08
        o = C.bpy.data.objects.new('flame', lamp); s.collection.objects.link(o)
    # the domed roof and the statue on it
    C.lathe('roof', [(0.0, 0.66), (0.66, 0.66), (0.66, 0.70), (0.56, 0.74), (0.46, 0.86), (0.30, 0.98), (0.14, 1.04), (0.0, 1.06)], mat=g)
    C.lathe('plinth', [(0.0, 1.04), (0.09, 1.04), (0.09, 1.14), (0.0, 1.14)], segs=32, mat=gp)
    # the figure: a robed figure holding up a torch, simply made
    C.lathe('figure', [(0.0, 1.14), (0.07, 1.14), (0.06, 1.24), (0.05, 1.36), (0.045, 1.40), (0.0, 1.41)], segs=32, mat=g)
    C.sphere('head', 0.035, g, loc=(0, 0, 1.45), segs=24)
    C.tube('arm', [(0.03, 0, 1.36), (0.07, 0, 1.44), (0.08, 0, 1.52)], 0.012, g)
    C.sphere('torch', 0.022, C.emit((1.0, 0.78, 0.4), 12.0), loc=(0.08, 0, 1.55), segs=16)


if __name__ == '__main__':
    C.main(build, 'guide_pharos', dict(el=10, az=-20, lens=80))
