"""Concordia, option 1: a Roman balance. A gold beam on a fluted marble column with a gold capital; from each arm three fine chains carry a
shallow gold pan, and in the pans lie navy enamel tokens, one for each model asked; a tongue above the pivot points to a small gold scale.
Live: the beam swings and settles as the answers are weighed, and the tongue marks the blend.
    blender python: python ipv_libra.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C

TILT = math.radians(6)       # the beam, caught a little out of level as it settles


def chain(name, a, b, links, r, mat):
    """a chain of small oval links from a to b, each turned a quarter from the last"""
    import mathutils
    A, B = mathutils.Vector(a), mathutils.Vector(b); d = (B - A); L = d.length; u = d.normalized()
    q = mathutils.Vector((0, 0, 1)).rotation_difference(u)
    for k in range(links):
        c = A + u * (L * (k + 0.5) / links)
        ob = C.torus(name, L / links * 0.62, r, mat, major=24, minor=8, loc=tuple(c))
        ob.scale = (0.55, 1.0, 1.0)
        ob.rotation_euler = (q @ mathutils.Quaternion((0, 0, 1), (k % 2) * math.pi / 2) @ mathutils.Quaternion((1, 0, 0), math.pi / 2)).to_euler()


def build(s, look):
    g, gp, mb, ne = C.gold(0.18), C.pale_gold(0.26), C.marble(), C.navy_enamel()
    # the column: a fluted marble shaft on a stepped base, a gold capital
    C.lathe('base', [(0.0, -1.60), (0.62, -1.60), (0.62, -1.52), (0.52, -1.50), (0.52, -1.42), (0.40, -1.40), (0.36, -1.32), (0.0, -1.32)], mat=mb)
    shaft = C.cyl('shaft', 0.20, 1.92, mb, loc=(0, 0, -0.36), verts=96)
    for k in range(20):                                      # its flutes, cut as narrow dark grooves
        a = 2 * math.pi * k / 20
        C.cyl('flute', 0.022, 1.80, C.dielectric('groove', (0.55, 0.53, 0.50), 0.5), loc=(0.196 * math.cos(a), 0.196 * math.sin(a), -0.36), verts=12)
    C.lathe('capital', [(0.0, 0.58), (0.22, 0.58), (0.30, 0.64), (0.34, 0.70), (0.30, 0.74), (0.24, 0.76), (0.0, 0.76)], mat=g)
    C.torus('astragal', 0.215, 0.022, g, loc=(0, 0, 0.56), minor=14)
    # the beam on its pivot, tilted a little; the tongue and its scale
    import mathutils
    piv = mathutils.Vector((0, 0, 1.02))
    rot = mathutils.Matrix.Rotation(TILT, 4, 'Y')
    C.lathe('post', [(0.0, 0.76), (0.07, 0.76), (0.05, 0.84), (0.05, 0.96), (0.08, 1.0), (0.0, 1.0)], mat=g)
    beam = C.lathe('beam', [(0.0, -1.30), (0.035, -1.30), (0.05, -1.24), (0.04, -1.0), (0.05, -0.20), (0.07, 0.0), (0.05, 0.20), (0.04, 1.0), (0.05, 1.24), (0.035, 1.30), (0.0, 1.30)], segs=48, mat=g)
    beam.matrix_world = mathutils.Matrix.Translation(piv) @ rot @ mathutils.Matrix.Rotation(math.pi / 2, 4, 'Y')
    for sx in (1, -1):
        e = piv + rot @ mathutils.Vector((1.30 * sx, 0, 0))
        C.sphere('end', 0.07, g, loc=tuple(e), segs=32)
    C.sphere('pivot', 0.09, g, loc=tuple(piv), segs=32)
    tongue = C.lathe('tongue', [(0.0, 0.0), (0.03, 0.0), (0.012, 0.42), (0.0, 0.46)], segs=24, mat=g)
    tongue.matrix_world = mathutils.Matrix.Translation(piv) @ rot
    C.tube('scale', [(piv.x + 0.44 * math.cos(math.radians(a_)), -0.01, piv.z + 0.44 * math.sin(math.radians(a_))) for a_ in range(62, 120, 4)], 0.011, gp)
    for k in range(-4, 5):
        a = math.radians(90 + k * 6.5); tk = C.box('tick', (0.008, 0.012, 0.06 if k else 0.10), g, loc=(piv.x + 0.47 * math.cos(a), -0.01, piv.z + 0.47 * math.sin(a)))
        tk.rotation_euler = (0, -(a - math.pi / 2), 0)
    for sx in (1, -1):                                       # the arc's two gold arms down to the post
        C.tube('arc arm', [(piv.x + 0.44 * math.cos(math.radians(90 + 28 * sx)), -0.01, piv.z + 0.44 * math.sin(math.radians(90 + 28 * sx))), (0.10 * sx, -0.01, piv.z + 0.12), (0.05 * sx, -0.01, 0.90)], 0.01, gp)
    # the pans on their chains, each with its tokens
    for sx, tokens in ((1, 2), (-1, 3)):
        e = piv + rot @ mathutils.Vector((1.24 * sx, 0, 0))
        pc = mathutils.Vector((e.x, 0, e.z - 1.02))
        for k in range(3):
            a = math.radians(90 + 120 * k); rim = pc + mathutils.Vector((0.40 * math.cos(a), 0.40 * math.sin(a), 0.05))
            chain('chain', tuple(e), tuple(rim), 14, 0.007, g)
        pan = C.lathe('pan', [(0.0, -0.06), (0.20, -0.055), (0.34, -0.02), (0.42, 0.04), (0.43, 0.05), (0.415, 0.05), (0.33, -0.005), (0.19, -0.04), (0.0, -0.045)], mat=g)
        pan.location = pc
        for j in range(tokens):
            a = 2 * math.pi * j / tokens + 0.4
            t = C.cyl('token', 0.09, 0.035, ne, loc=(pc.x + 0.13 * math.cos(a), 0.13 * math.sin(a), pc.z - 0.02 + 0.012 * j), verts=48, bevel=0.008)
            C.torus('token rim', 0.09, 0.007, g, loc=(pc.x + 0.13 * math.cos(a), 0.13 * math.sin(a), pc.z - 0.003 + 0.012 * j), minor=8)


if __name__ == '__main__':
    C.main(build, 'concordia_libra', dict(el=8, az=-14, lens=80))
