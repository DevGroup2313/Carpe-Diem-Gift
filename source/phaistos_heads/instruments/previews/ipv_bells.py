"""Concordia, option 3: bronze bells. Five bells of graded sizes, one for each model asked, hang from a gold beam carried on two small
marble columns; each has its clapper. Live: a bell pressed swings and rings softly; when the blended answer comes, the chosen bells chime
together, the largest last.
    blender python: python ipv_bells.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C


def bell(name, h, mat, loc, swing=0.0):
    """a bell's profile, as founders draw it: shoulder, waist, sound bow and lip"""
    P = [(0.0, 1.0), (0.18, 1.0), (0.30, 0.97), (0.36, 0.90), (0.38, 0.75), (0.40, 0.55), (0.45, 0.35), (0.53, 0.18), (0.60, 0.05), (0.62, 0.0),
         (0.58, 0.0), (0.52, 0.10), (0.44, 0.30), (0.38, 0.52), (0.35, 0.74), (0.33, 0.88), (0.27, 0.94), (0.0, 0.95)]
    ob = C.lathe(name, [(r * h, z * h - h) for r, z in P], mat=mat)
    ob.location = loc; ob.rotation_euler = (0, swing, 0)
    clap = C.sphere(name + ' clapper', 0.09 * h, C.bronze(0.5), loc=(0, 0, -0.80 * h), segs=24); clap.parent = ob; clap.location = (0, 0, -0.8 * h)
    rod = C.cyl(name + ' rod', 0.012 * h, 0.7 * h, C.bronze(0.5), loc=(0, 0, -0.42 * h), verts=12); rod.parent = ob; rod.location = (0, 0, -0.42 * h)
    crown = C.torus(name + ' crown', 0.07 * h, 0.025 * h, mat, major=24, minor=10, rot=(math.pi / 2, 0, 0)); crown.parent = ob; crown.location = (0, 0, 0.05 * h)
    return ob


def build(s, look):
    g, mb, br = C.gold(0.18), C.marble(), C.bronze(0.30)
    for sx in (1, -1):
        C.lathe('base', [(0.0, -1.30), (0.22, -1.30), (0.22, -1.24), (0.17, -1.22), (0.0, -1.22)], mat=mb).location = (1.30 * sx, 0, 0)
        C.cyl('column', 0.09, 2.10, mb, loc=(1.30 * sx, 0, -0.17), verts=48)
        C.lathe('capital', [(0.0, 0.88), (0.10, 0.88), (0.15, 0.94), (0.17, 1.0), (0.0, 1.0)], mat=g).location = (1.30 * sx, 0, 0)
    C.box('beam', (2.86, 0.16, 0.12), g, loc=(0, 0, 1.06), bevel=0.02)
    C.box('beam top', (2.70, 0.12, 0.04), g, loc=(0, 0, 1.14), bevel=0.01)
    for k, (x, h, sw) in enumerate(((-0.92, 0.42, 0.10), (-0.48, 0.50, 0.0), (0.0, 0.60, -0.16), (0.50, 0.50, 0.0), (0.93, 0.42, 0.05))):
        C.cyl('hanger', 0.012, 0.16, g, loc=(x, 0, 0.95), verts=12)
        bell('bell%d' % k, h, br, (x, 0, 0.88), sw)
    C.box('ground', (3.0, 0.5, 0.06), mb, loc=(0, 0, -1.33), bevel=0.02)


if __name__ == '__main__':
    C.main(build, 'concordia_bells', dict(el=8, az=-18, lens=80))
