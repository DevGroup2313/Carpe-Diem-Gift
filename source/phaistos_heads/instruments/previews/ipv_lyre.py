"""Concordia, option 2: a lyre. A sound box of dark tortoiseshell rimmed in gold, two gold arms rising in a curve to a crossbar of ivory with
gold pegs, and seven gold strings, one for each model asked (here five are taken up, as if five were chosen). Live: a string pressed sounds
softly and trembles; when the blended answer comes, all the chosen strings ring together.
    blender python: python ipv_lyre.py OUT_DIR [day|night|both] [SIZE]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipv_common as C


def build(s, look):
    g, gp, iv = C.gold(0.18), C.pale_gold(0.24), C.ivory()
    shell = C.noisy('tortoiseshell', (0.05, 0.025, 0.012), (0.40, 0.22, 0.07), scale=4.5, rough=0.18, bump=0.02, coat=1.0)
    # the sound box: a shell, rounded behind and flat in front, under a gold rim; its face of dark wood with a round sound hole
    box = C.sphere('box', 0.62, shell, loc=(0, 0.08, -0.62)); box.scale = (1.0, 0.42, 0.78)
    hide = C.noisy('hide', (0.62, 0.48, 0.30), (0.76, 0.62, 0.42), scale=12.0, rough=0.6, bump=0.08)
    face = C.cyl('face', 0.60, 0.03, hide, loc=(0, -0.095, -0.62), rot=(math.pi / 2, 0, 0)); face.scale = (1.0, 0.78, 1.0)
    C.torus('rim', 0.60, 0.026, g, loc=(0, -0.10, -0.62), rot=(math.pi / 2, 0, 0)).scale = (1.0, 0.78, 1.0)
    C.torus('hole', 0.13, 0.016, g, loc=(0, -0.112, -0.50), rot=(math.pi / 2, 0, 0))
    C.cyl('hole dark', 0.12, 0.01, C.dielectric('dark', (0.01, 0.005, 0.0), 0.8), loc=(0, -0.105, -0.50), rot=(math.pi / 2, 0, 0))
    # the arms: two gold curves, horns of a lyre, from the box's shoulders up and out, then in
    for sx in (1, -1):
        C.tube('arm', [(0.40 * sx, -0.06, -0.24), (0.62 * sx, -0.06, 0.10), (0.70 * sx, -0.06, 0.55), (0.58 * sx, -0.06, 0.92), (0.62 * sx, -0.06, 1.10), (0.78 * sx, -0.06, 1.18)], 0.045, g)
        C.sphere('horn tip', 0.06, g, loc=(0.80 * sx, -0.06, 1.19), segs=32)
    # the crossbar of ivory, gold-capped, with its pegs
    bar = C.cyl('yoke', 0.05, 1.30, iv, loc=(0, -0.06, 0.98), rot=(0, math.pi / 2, 0), verts=48)
    for sx in (1, -1): C.cyl('cap', 0.058, 0.06, g, loc=(0.66 * sx, -0.06, 0.98), rot=(0, math.pi / 2, 0), verts=48)
    xs = [-0.36 + 0.12 * k for k in range(7)]
    for x in xs:
        C.cyl('peg', 0.016, 0.16, g, loc=(x, -0.13, 1.02), rot=(math.pi / 2, 0, 0), verts=16)
        C.sphere('peg head', 0.026, g, loc=(x, -0.21, 1.02), segs=16)
    # the bridge and the tailpiece on the face, and the seven strings
    C.box('bridge', (0.86, 0.04, 0.05), iv, loc=(0, -0.13, -0.86), bevel=0.01)
    C.box('tail', (0.70, 0.05, 0.08), g, loc=(0, -0.12, -1.12), bevel=0.012)
    for k, x in enumerate(xs):
        xb = x * 1.12
        C.tube('string', [(xb, -0.135, -1.10), (xb, -0.15, -0.86), (x, -0.105, 0.94)], 0.0055 if k % 2 else 0.0065, gp)


if __name__ == '__main__':
    C.main(build, 'concordia_lyre', dict(el=8, az=-30, lens=80))
