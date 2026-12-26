"""Mentes, option 3: an armillary sphere. Gold rings round a lapis globe, its pole raised to the height of Babylon's sky (about 32.5 degrees);
the horizon and the meridian stand still; within them the turning rings (the equator, the wide band of the sun's path with its twelve studs, the
two colures, the tropics and the polar circles) are each a model kept. Live: the rings turn slowly; a ring pressed comes to the front.
    blender python: python ipv_armillary.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C
from mathutils import Matrix, Vector

LAT = math.radians(32.5)        # Babylon
TURN = math.radians(35)         # how far the inner sphere stands turned


def orient(ob, axis, spin=0.0):
    """a ring made about Z set about the given axis, turned about it by spin"""
    z = Vector((0, 0, 1)); a = Vector(axis).normalized()
    q = z.rotation_difference(a)
    ob.matrix_world = Matrix.Rotation(spin, 4, a) @ q.to_matrix().to_4x4() @ ob.matrix_world
    return ob


def build(s, look):
    g, gp, lp = C.gold(0.18), C.pale_gold(0.24), C.lapis()
    p = Vector((math.cos(LAT), 0, math.sin(LAT)))           # the pole, in the meridian's plane (facing us)
    y = Vector((0, 1, 0))
    rot = Matrix.Rotation(TURN, 4, p)                         # the inner sphere, turned about the pole
    # the meridian: still, facing the viewer; the horizon: still, level
    m = C.ring('meridian', 1.0, 0.085, 0.036, mat=g); orient(m, (0, 1, 0))
    for k in range(36):                                       # its degrees, as small notches of a paler gold
        a = 2 * math.pi * k / 36
        n = C.box('tick%d' % k, (0.012, 0.04, 0.03 if k % 3 else 0.06), gp, loc=(math.cos(a) * 1.0, -0.02, math.sin(a) * 1.0))
        n.rotation_euler = (0, -a, 0)
    h = C.ring('horizon', 1.12, 0.15, 0.03, mat=g)
    for k in range(48):
        a = 2 * math.pi * k / 48
        C.box('hz%d' % k, (0.05 if k % 4 else 0.09, 0.008, 0.01), gp, loc=(math.cos(a) * 1.12, math.sin(a) * 1.12, 0.017)).rotation_euler = (0, 0, a)
    # the inner sphere: the equator, the sun's path, the colures, the tropics and the polar circles
    eq = C.ring('equator', 0.90, 0.07, 0.028, mat=g); orient(eq, p)
    eb = Matrix.Rotation(math.radians(23.44), 4, rot @ y) @ (rot @ p)
    ec = C.ring('ecliptic', 0.90, 0.15, 0.024, mat=gp); orient(ec, eb)
    for k in range(12):                                       # the twelve stations of the sun's path, as gold studs
        a = 2 * math.pi * k / 12
        st = C.sphere('stud%d' % k, 0.024, g, loc=(0.9 * math.cos(a), 0.9 * math.sin(a), 0.016), segs=24)
        orient(st, eb)
    c1 = C.ring('colure1', 0.84, 0.055, 0.026, mat=g); orient(c1, rot @ Vector((0, 1, 0)))
    c2 = C.ring('colure2', 0.84, 0.055, 0.026, mat=g); orient(c2, rot @ p.cross(Vector((0, 1, 0))))
    for sgn in (1, -1):
        t = C.ring('tropic', 0.90 * math.cos(math.radians(23.44)), 0.04, 0.022, mat=g); orient(t, p); t.location = p * (0.90 * math.sin(math.radians(23.44)) * sgn)
        pc = C.ring('polar', 0.90 * math.sin(math.radians(23.44)), 0.035, 0.02, mat=g); orient(pc, p); pc.location = p * (0.90 * math.cos(math.radians(23.44)) * sgn)
    # the lapis world at the heart, on its gold axis
    C.sphere('globe', 0.27, lp)
    ax = C.cyl('axis', 0.013, 2.16, g); orient(ax, p)
    for sgn in (1, -1):
        C.sphere('pole', 0.034, g, loc=tuple(p * 1.09 * sgn), segs=32)
    # the stand: two arms carry the horizon from a turned stem on a lapis plinth
    for sx in (1, -1):
        C.tube('arm', [(0.10 * sx, 0, -1.16), (0.52 * sx, 0, -1.10), (0.98 * sx, 0, -0.62), (1.13 * sx, 0, -0.18), (1.12 * sx, 0, -0.02)], 0.03, g)
    C.lathe('stem', [(0.0, -1.58), (0.08, -1.58), (0.09, -1.50), (0.055, -1.42), (0.11, -1.34), (0.05, -1.26), (0.06, -1.18), (0.12, -1.14), (0.0, -1.12)], mat=g)
    C.lathe('plinth', [(0.0, -1.86), (0.66, -1.86), (0.68, -1.82), (0.62, -1.76), (0.56, -1.70), (0.50, -1.62), (0.20, -1.58), (0.0, -1.58)], mat=lp)
    C.lathe('plinth rim', [(0.69, -1.84), (0.71, -1.82), (0.70, -1.78), (0.66, -1.77)], mat=g)


if __name__ == '__main__':
    C.main(build, 'mentes_armillary', dict(el=10, az=-24, lens=80))
