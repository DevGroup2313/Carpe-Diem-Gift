"""Mentes, option 2: a water clock, after the old inflow clocks: water runs in a fine stream from a gold cup into a tapering glass vessel
set in a gold frame on a lapis foot; a gold float rides the water and its pointer climbs a scale of twelve marks. Its height shows how much of
this device a model would fill. Live: the water rises and falls with the model chosen; press the vessel and the stream runs.
    blender python: python ipv_waterclock.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C


def build(s, look):
    g, gp, lp = C.gold(0.2), C.pale_gold(0.26), C.lapis()
    gl = C.glass((0.97, 0.99, 1.0), 0.01, 1.5)
    wa = C.water()
    # the vessel: wide at its lip, narrowing to its foot, as the old clocks were made so that their water fell evenly
    out = [(0.30, 0.0), (0.34, 0.25), (0.42, 0.70), (0.50, 1.15), (0.55, 1.42)]
    C.lathe('vessel', [(0.0, 0.0)] + out + [(r - 0.022, z) for r, z in reversed(out)][:-1] + [(0.278, 0.022), (0.0, 0.022)], mat=gl)
    lvl = 0.96
    C.lathe('water', [(0.0, 0.024), (0.276, 0.024), (0.316, 0.25), (0.396, 0.70), (0.30 + (lvl - 0.0) / 1.42 * 0.228, lvl), (0.0, lvl)], mat=wa)
    C.torus('lip', 0.552, 0.026, g, loc=(0, 0, 1.425), minor=18)
    for k in range(48):
        a = 2 * math.pi * k / 48; C.sphere('bead', 0.012, g, loc=(0.575 * math.cos(a), 0.575 * math.sin(a), 1.425), segs=10)
    # the frame: four slender gold columns from the foot to a ring above the lip
    for k in range(4):
        a = math.radians(45 + 90 * k); x, y = 0.66 * math.cos(a), 0.66 * math.sin(a)
        C.cyl('column', 0.024, 1.62, g, loc=(x, y, 0.71), verts=24)
        C.sphere('knop', 0.04, g, loc=(x, y, 1.54), segs=24)
    C.torus('crown', 0.66, 0.02, g, loc=(0, 0, 1.52), minor=14)
    # the scale up the front, and the float with its pointer at the water
    C.box('scale', (0.05, 0.016, 1.2), gp, loc=(0.0, -0.70, 0.78), bevel=0.005)
    for k in range(13):
        C.box('mark', (0.11 if k % 6 == 0 else 0.07, 0.016, 0.011), g, loc=(0.0, -0.712, 0.22 + k * 1.1 / 12), bevel=0.003)
    C.cyl('float', 0.12, 0.05, g, loc=(0, 0, lvl + 0.012), verts=48, bevel=0.01)
    C.tube('rod', [(0.0, -0.08, lvl + 0.03), (0.0, -0.40, lvl + 0.04), (0.0, -0.69, lvl + 0.02)], 0.009, g)
    C.lathe('tip', [(0.0, 0.0), (0.022, 0.0), (0.0, 0.05)], mat=g).location = (0, -0.70, lvl + 0.02)
    # the cup above that feeds it, and its stream
    C.lathe('cup', [(0.0, 1.90), (0.06, 1.90), (0.20, 1.96), (0.26, 2.06), (0.25, 2.07), (0.19, 1.98), (0.0, 1.93)], mat=g).location = (0.32, 0.0, 0.0)
    C.tube('cup arm', [(0.62, 0.0, 1.52), (0.62, 0.0, 1.80), (0.55, 0.0, 1.92), (0.50, 0.0, 1.95)], 0.02, g)
    C.tube('stream', [(0.33, 0.0, 1.89), (0.335, 0.0, 1.60), (0.34, 0.0, 1.30), (0.345, 0.0, lvl + 0.01)], 0.008, wa)
    # the lapis foot on its gold plinth
    C.lathe('foot', [(0.0, -0.26), (0.82, -0.26), (0.84, -0.22), (0.80, -0.12), (0.72, -0.04), (0.70, 0.0), (0.0, 0.0)], mat=lp)
    C.lathe('plinth', [(0.0, -0.42), (0.96, -0.42), (0.98, -0.38), (0.90, -0.30), (0.84, -0.26), (0.0, -0.26)], mat=g)


if __name__ == '__main__':
    C.main(build, 'mentes_waterclock', dict(el=12, az=-26, lens=80))
