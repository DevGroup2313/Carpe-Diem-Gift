"""land_ishtar.py: Babylon at its Ishtar Gate, from the water (26 December 2026), for the page head of Mentes in Phaistos and, later, a place of the Quiet
Screen.

The city of Nebuchadnezzar, as it may have stood about 570 BC. In the middle the Ishtar Gate, blue, with its bulls and dragons, the higher gate behind the lower;
the Processional Way comes from it down to the water between two walls of striding lions (here they open like two arms, so that both are seen; at Babylon they ran
side by side). To the left the king's palace and the terraces of the hanging gardens; to the right the temple of Ninmah, the houses of the town on their
rise, and over them Etemenanki, the stepped tower; far to the right the river, its bridge and the palm groves. The places are drawn closer together and the
basin before the gate is imagined; nobody knows where the hanging gardens stood, or whether they stood in Babylon at all. Measures in round figures; every
shape is made here."""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L
import land_kit as K
import land_real as LR
import elven_kit as E
import town_kit as T
import classic_kit as CK
import classic_scene as CS
import babylon_kit as BK
from classic_scene import S, say, loc, poly_dist
from elven_kit import At

CS.LAMP.update(lion=(520.0, 0.0, 0.0), blue=(1900.0, 0.0, 0.0), bowl=(1700.0, 0.42, 60.0), lantern=(300.0, 0.17, 30.0))
ST = CS.Stage('ishtar', seed=605, sun=(207.0, 33.0, (1.0, 0.87, 0.68)), moon=(204.0, 34.0))
BK.materials(ST.M)
H, HM, rnd = ST.H, ST.HM, ST.rnd
B, BM = H.B, HM.B
nz = L.Noise(23)
QZ = 2.0
BAKED, LIME = BK.BAKED, BK.LIME
FLOOR = 2.6                                                    # the Way's floor at the gate

# the bank, from left to right; to the right the river goes away
SHORE = [(-1500, 340), (-1000, 226), (-760, 176), (-520, 138), (-330, 114), (-190, 100), (-90, 96), (-15, 95), (15, 95), (70, 96), (130, 101), (190, 114), (236, 138), (268, 178), (296, 244), (330, 340), (372, 480), (420, 660), (470, 900)]
MAIN = SHORE + [(500, 1200), (-1500, 1200)]
WEST = [(470, 250), (560, 236), (760, 240), (1000, 280), (1000, 1200), (760, 1200), (640, 900), (560, 640), (500, 430), (468, 320)]

GATE = At(0.0, 148.0, FLOOR, 0.0)                              # the lower gate's front, its towers' foot
REAR = At(0.0, 173.0, FLOOR, 0.0)
PLAZA = [(-17.0, 150.0), (-52.0, 107.0), (-44.0, 95.0), (44.0, 95.0), (52.0, 107.0), (17.0, 150.0)]
GARD = At(-94.0, 146.0, FLOOR + 0.6, math.radians(4.0))
PALAC = At(-214.0, 168.0, FLOOR + 1.0, math.radians(13.0))
NINM = At(86.0, 150.0, FLOOR + 1.6, math.radians(-16.0))
ZIG = At(118.0, 372.0, 9.0, math.radians(-24.0))
ZK = 0.86


def land(X, Y):
    w = 2.0 * (nz.fbm(X / 90.0 + 1.0, Y / 90.0 + 4.0, 4) - 0.5)
    f = 2.0 * (nz.fbm(X / 13.0 + 9.0, Y / 13.0, 4) - 0.5)
    d = -poly_dist(MAIN, X, Y)
    z = np.where(d > 0.0, QZ + 0.7 * S(2.0, 20.0, d) + 1.0 * S(20.0, 60.0, d) + 5.5 * S(60.0, 220.0, d) + 1.3 * w * S(30.0, 90.0, d), -4.0)
    # the town's rise, on the ruins of older houses
    z = z + 6.0 * S(95.0, 30.0, np.hypot((X - 170.0) / 1.5, Y - 262.0)) * (d > 0)
    # beyond the quay, left and right, the bank is earth and reeds
    e = -poly_dist(WEST, X, Y) + 7.0 * f
    z = np.where(e > -5.0, np.maximum(z, -1.4 + 3.2 * S(-5.0, 9.0, e) + 1.6 * S(9.0, 80.0, e) + 0.5 * f), z)
    return z


for at, a0, a1, d0, d1, z, m in ((GATE, -62, 62, -37, 60, FLOOR - 0.02, 11), (GARD, -48, 46, -8, 92, FLOOR + 0.6, 8), (PALAC, -74, 72, -10, 110, FLOOR + 1.0, 10), (NINM, -26, 26, -16, 40, FLOOR + 1.6, 8), (ZIG, -52, 52, -52, 84, 9.0, 16)):
    ST.pad(at, a0, a1, d0, d1, z, m)
for at, a0, a1, d0, d1 in ((At(0, 0, 0), -58, 58, 90, 206), (GARD, -50, 48, -16, 96), (PALAC, -78, 76, -20, 116), (NINM, -28, 28, -30, 42), (At(0, 0, 0), 56, 116, 92, 160), (ZIG, -52, 52, -52, 82)):
    ST.keep_off(at, a0, a1, d0, d1, 1.0)
z_flat = ST.flat(land)
ST.z = lambda X, Y: np.where(land(X, Y) < 0.2, np.minimum(z_flat(X, Y), land(X, Y)), z_flat(X, Y))


def paved(X, Y):
    d = -poly_dist(MAIN, X, Y)
    q = S(0.0, 1.0, d) * S(13.0, 11.5, d) * S(-250.0, -240.0, X) * S(232.0, 222.0, X)
    return np.clip(np.maximum(q, S(0.6, -0.6, poly_dist(PLAZA, X, Y))), 0.0, 1.0)


M_LAND = LR.ground('babylon', (0.45, 0.345, 0.215), soil=('dry_ground_01',), rock=('rock_face',), rock_col=(0.44, 0.35, 0.24), grass=('forest_ground_04',), grass_col=(0.150, 0.165, 0.060), grass_share=0.46, slope=(0.55, 0.80), rock_scale=5.0, macro=0.28,
                   blend=('paved', (0.56, 0.485, 0.375), ('stone_pavers',)), slabs=(1.6, 1.05, 0.13), relief=(4.0, 0.4))
M_FAR = LR.ground('plain', (0.42, 0.35, 0.22), soil=('dry_ground_01',), rock=None, grass=('forest_ground_04',), grass_col=(0.12, 0.15, 0.06), grass_share=0.80, macro=0.30)
step = 2.0 if ST.mode != 'look' else 3.2
ST.ground('land', -780.0, 520.0, 92.0, 1150.0, step, M_LAND, dict(paved=paved), cut=lambda X, Y: poly_dist(MAIN, X, Y) < -0.6)
ST.ground('left', -1500.0, -779.0, 150.0, 1150.0, step * 2.5, M_LAND, dict(paved=paved), cut=lambda X, Y: poly_dist(MAIN, X, Y) < -0.6)
ST.ground('west', 440.0, 1000.0, 220.0, 1150.0, step * 1.5, M_LAND, dict(paved=lambda X, Y: X * 0.0), cut=lambda X, Y: poly_dist(WEST, X, Y) < 9.0)
far_h = lambda X, Y: -2.0 + (3.0 + 6.0 * nz.fbm(X / 700.0, Y / 700.0 + 5.0, 4)) * S(1120.0, 1360.0, np.hypot(X, Y) + 90.0 * (nz.fbm(X / 160.0, Y / 160.0, 4) - 0.5))
L.polar_terrain('far', -math.radians(84.0), math.radians(84.0), 700, 1100.0, 9000.0, 130, far_h, M_FAR, rpow=2.2)
say('the land')

# ---------------------------------------------------------------------------------------------------------------------
# the quay and the landing
CK.quay(HM, SHORE[0:14], QZ + 0.12, 0.0, 0.2, LR.srgb(0.77, 0.64, 0.48), 0.42)
CK.stairs(BM, At(0.0, 98.2, -0.6), 34.0, QZ + 0.66, 14, 0.40, 0.21, LR.STONE, LR.srgb(0.84, 0.76, 0.62), 2.4, QZ + 0.70)
E.slab(BM, At(0, 0, 0), -19.4, 19.4, 97.8, 101.0, 1.0, QZ + 0.075, 0.21, LR.STONE, LR.srgb(0.84, 0.76, 0.62))
for sg in (-1, 1):
    CK.brazier(HM, At(sg * 18.2, 97.0, QZ + 0.14), 1.7, 1.7, 'bowl')
for i in range(9):                                              # lamps along the quay
    for sg in (-1, 1):
        x = sg * (62.0 + 17.0 * i)
        y = float(np.interp(x, [p[0] for p in SHORE], [p[1] for p in SHORE])) + 2.4
        CK.lampstand(HM, At(x, y, QZ + 0.1), 3.4)

# ---------------------------------------------------------------------------------------------------------------------
# the gate: the lower before the higher
ROW2 = ('bull', 'dragon', 'bull', 'dragon')
ROW3 = ('bull', 'dragon', 'bull', 'dragon', 'bull', 'dragon')
for sg in (-1, 1):
    BK.gate_tower(HM, GATE.sub(sg * 12.4, 0.0), 9.6, 11.0, 19.5, ROW2, -sg, 0.31, 1.32, 3.0)
    BK.gate_tower(HM, REAR.sub(sg * 16.2, 0.0), 12.4, 13.0, 29.5, ROW3, -sg, 0.33, 1.42, 3.0)
AW, AH = 2.9, 10.4
for (at, w, h, rows, bid, k) in ((GATE.sub(0.0, 4.4), 15.2, 16.0, ('dragon',), 0.31, 1.24), (REAR.sub(0.0, 5.0), 20.0, 24.6, ('bull', 'dragon', 'bull', 'dragon'), 0.33, 1.3)):
    f = at.sub(-w / 2, 0.0)
    m = w / 2
    BK.panel(HM, f, w, 0.0, h, (), 1, bid, 1.0, 1.3, 3.0, ops=[T.op(m - AW, m + AW, 0.02, AH, AW, open_=True, frame=0.0, sill=False)])
    # the arch's ring: rosettes and two bands of yellow
    for (r0, r1, c, pr) in ((AW + 0.02, AW + 0.20, BK.GOLDEN, 0.12), (AW + 1.02, AW + 1.20, BK.GOLDEN, 0.10), (AW + 0.20, AW + 1.02, BK.LAPIS, 0.05)):
        V, F = [], []
        n = 30
        for i in range(n + 1):
            a = math.pi * i / n
            for r in (r0, r1):
                V.append(f.p(m - r * math.cos(a), -pr, AH - AW + r * math.sin(a)))
        F = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)]
        BM.add(V, F, None, bid, kind=BK.GLZ, col=c, top=0.0)
        T.boxes(BM, f, [(m + s_ * r0 if s_ > 0 else m - r1, m + r1 if s_ > 0 else m - r0, -pr, 0.02, 0.0, AH - AW) for s_ in (-1, 1)], bid, BK.GLZ, c)
    for i in range(11):
        a = math.pi * (i + 0.5) / 11
        CK.stamp(BM, BK.rosette(), f.sub(m - (AW + 0.61) * math.cos(a), -0.06, AH - AW + (AW + 0.61) * math.sin(a)), 0.60, bid)
    for i in range(8):
        for s_ in (-1, 1):
            CK.stamp(BM, BK.rosette(), f.sub(m + s_ * (AW + 0.61), -0.06, 0.7 + i * 0.90), 0.60, bid)
    # the animals over it
    n = len(rows)
    lo, hi = AH + 1.6, h - 1.5
    for i, kd in enumerate(rows):
        rh = (hi - lo) / n
        z_ = lo + rh * i
        h_ = dict(bull=1.76, dragon=1.98)[kd]
        kk = min(k, rh * 0.92 / h_)
        for j in range(int(w / (2.5 * kk))):
            n_ = int(w / (2.5 * kk))
            a = w * (j + 0.5) / n_
            CK.stamp(BM, BK.beast(kd if a < m else kd + '-'), f.sub(a, -0.01, z_ + (rh - h_ * kk) * 0.4), kk, bid, (rnd.uniform(0.92, 1.08),) * 3)
    BK.crown(BM, f, w, h, bid)
    # the passage behind the arch, its two leaves of cedar and bronze standing open
    E.slab(BM, f, m - AW - 0.4, m - AW, 0.8, 14.0, -1.0, AH, bid, BK.GLZ, BK.DEEPB)
    E.slab(BM, f, m + AW, m + AW + 0.4, 0.8, 14.0, -1.0, AH, bid, BK.GLZ, BK.DEEPB)
    E.slab(BM, f, m - AW - 0.4, m + AW + 0.4, 0.8, 14.0, AH - 0.4, AH + 0.2, bid, BK.GLZ, BK.DEEPB)
    E.slab(BM, f, 0.0, w, 0.8, 6.0, AH + 0.2, h, bid, BK.GLZ, BK.DEEPB)
    for s_ in (-1, 1):
        g = f.sub(m + s_ * (AW - 0.10), 1.2, 0.0, math.pi / 2)
        E.slab(BM, g, 0.0, AW * 0.95, -0.10, 0.10, 0.05, AH - 1.4, bid, LR.WOOD, (0.17, 0.095, 0.05))
        T.boxes(BM, g, [(0.0, AW * 0.95, -0.14, 0.14, z_, z_ + 0.32) for z_ in np.arange(0.4, AH - 1.6, 1.25)], bid, CK.BRONZE, (0.30, 0.20, 0.09))
    p = f.p(m, 5.0, 6.2)
    HM.lamp(p[0], p[1], p[2], 'great', E.GOLD)
# the walls between the two gates, and the wings that join them to the city's wall
for sg in (-1, 1):
    g = GATE.sub(sg * 17.2, 10.0, 0.0, 0.0)
    E.slab(BM, g, min(0.0, sg * 5.0), max(0.0, sg * 5.0), 0.0, 18.0, -3.0, 17.0, 0.31, BK.GLZ, BK.LAPIS)
    BK.merlons(BM, g.sub(-5.0 if sg < 0 else 0.0, 0.0), 5.0, 17.0, bid=0.31, edge=BK.IVORY)
# the Way's two walls of lions
for sg in (-1, 1):
    p, q = ((-51.0, 108.5), (-17.4, 149.0)) if sg < 0 else ((17.4, 149.0), (51.0, 108.5))
    ln = math.hypot(q[0] - p[0], q[1] - p[1])
    f = At(p[0], p[1], FLOOR, math.atan2(q[1] - p[1], q[0] - p[0]))
    n = 5
    b = ln / n
    for i in range(n):
        far = (n - 1 - i) if sg < 0 else i                          # 0: beside the gate
        up = far % 2 == 1                                          # every other stretch a tower, standing out and higher
        g = f.sub(b * i, -1.3 if up else 0.0)
        hh = 11.4 if up else 9.4
        look = 1 if sg < 0 else -1
        BK.panel(HM, g, b, 0.0, hh, ('lion',), look, 0.35, 1.62, 1.5, 3.0, seed=i + 11 * sg, step=3.35 if up else 3.35)
        BK.crown(BM, g, b, hh, 0.35)
        if up:
            for (a, turn) in ((b, math.pi / 2), (0.0, -math.pi / 2)):
                e_ = g.sub(a, 0.0 if turn > 0 else 1.3, 0.0, turn)
                BM.add([e_.p(0, 0, -3), e_.p(1.3, 0, -3), e_.p(1.3, 0, hh), e_.p(0, 0, hh)], [[0, 1, 2, 3]], None, 0.35, kind=BK.GLZ, col=BK.LAPIS, top=0.0)
        E.slab(BM, g, 0.06, b - 0.06, 0.06, 4.2, -3.0, hh - 0.1, 0.35, BK.BRICK, BAKED)
        for a in (0.25, 0.75):
            pp = g.p(b * a, -3.6, 0.8)
            HM.lamp(pp[0], pp[1], pp[2], 'lion', E.GOLD)
    e_ = (f.sub(0.0, 0.0) if sg < 0 else f.sub(ln, 0.0))
    BK.gate_tower(HM, At(sg * 55.6, 104.0, FLOOR, 0.0), 8.6, 8.6, 13.6, ('bull', 'dragon'), -sg, 0.35, 1.30, 3.0)
    BK.standard(HM, At(sg * 55.6, 107.6, FLOOR + 13.6), 7.5, 'sun' if sg < 0 else 'moon')
    CK.brazier(HM, At(sg * 55.6, 105.4, FLOOR + 13.6), 1.4, 1.5, 'bowl')
    BK.guardian(HM, At(sg * 12.0, 139.0, FLOOR, 0.0), 'bull' if sg < 0 else 'bull-', 1.75, (4.0, 1.6, 1.9))
    for y in (112.0, 122.0, 132.0):
        CK.brazier(HM, At(sg * (11.5 + (150.0 - y) * 0.36), y, FLOOR), 1.5, 1.3, 'fire')
    for (x, y, z, k) in ((12.4, 153.0, 19.5, 1.5), (16.2, 178.0, 29.5, 1.9)):
        CK.brazier(HM, At(sg * x, y, FLOOR + z + 0.1), 1.3, k, 'bowl')
    BK.standard(HM, At(sg * 21.0, 176.0, FLOOR + 29.5), 7.0, 'star' if sg < 0 else 'spade')
    for (x, y, z) in ((12.4, 141.5, 1.0), (4.6, 146.0, 0.8), (17.5, 163.0, 18.4)):       # lamps at the walls' feet, so that the blue is seen by night
        HM.lamp(sg * x, y, FLOOR + z, 'blue', E.GOLD)
E.slab(BM, At(0, 0, 0), -6.6, 6.6, 111.0, 158.0, 1.0, FLOOR + 0.06, 0.6, LR.STONE, LR.srgb(0.87, 0.80, 0.67))      # the Way's middle of white limestone, its edges red
for sg in (-1, 1):
    E.slab(BM, At(0, 0, 0), min(sg * 6.6, sg * 9.0), max(sg * 6.6, sg * 9.0), 111.0, 156.0, 1.0, FLOOR + 0.05, 0.62, LR.STONE, LR.srgb(0.66, 0.42, 0.33))
ys = np.linspace(100.6, 111.0, 9)                                  # it slopes down to the landing
for (x0, x1, c, dz) in ((-6.6, 6.6, LR.srgb(0.87, 0.80, 0.67), 0.06), (-9.0, -6.6, LR.srgb(0.66, 0.42, 0.33), 0.05), (6.6, 9.0, LR.srgb(0.66, 0.42, 0.33), 0.05)):
    zs = [ST.z1(0.0, y) + dz for y in ys]
    zs[-1] = FLOOR + dz
    BM.add([(x, y, z) for y, z in zip(ys, zs) for x in (x0, x1)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(ys) - 1)], None, 0.6, kind=LR.STONE, col=c, top=0.0)
say('the gate')

# ---------------------------------------------------------------------------------------------------------------------
# the city's wall behind the gate
WZ = lambda x, y: FLOOR
BK.city_wall(HM, [(-140.0, 204.0), (-22.4, 180.0)], 17.0, WZ, last=False, first=False)
BK.city_wall(HM, [(22.4, 180.0), (66.0, 186.0)], 9.0, WZ, tower=(7.0, 7.0, 1.2), first=False)
say('the wall')

# ---------------------------------------------------------------------------------------------------------------------
# plants
gr = random.Random(47)
TREES = os.environ.get('TREES', '1') == '1'
PM = LR.Palms(ST.sc, 9)
n_t = dict(palm=0, other=0)


def palm(x, y, h_, z=None):
    PM.palm(ST.rnd, x, y, (ST.z1(x, y) if z is None else z) - 0.1, h_)
    n_t['palm'] += 1


def plant(what, x, y, z, h, r):
    if not TREES:
        return
    if what == 'palm':
        PM.palm(ST.rnd, x, y, z - 0.1, h)
        n_t['palm'] += 1
        return
    if what == 'trail':
        ST.grove.place(r.choice(('bush1', 'bush2', 'bush3')), x, y, z - 0.35 * h, h, r.uniform(0, 6.28), 0.0, r.uniform(0.75, 1.05), (r.uniform(0.49, 0.525), r.uniform(0.80, 1.05), r.uniform(1.15, 1.8)))
    elif what == 'bush' and r.random() < 0.16:                    # roses among the green
        ST.grove.place(r.choice(('bush1', 'bush2', 'bush3')), x, y, z, h * 0.9, r.uniform(0, 6.28), 0.0, r.uniform(1.0, 1.3), (r.choice((0.27, 0.30, 0.33)), r.uniform(0.9, 1.2), r.uniform(1.7, 2.4)))
    elif what == 'bush':
        ST.grove.place(r.choice(('bush1', 'bush2', 'bush3')), x, y, z - 0.1, h, r.uniform(0, 6.28), 0.0, r.uniform(1.0, 1.4), (r.uniform(0.49, 0.525), r.uniform(0.75, 1.0), r.uniform(1.05, 1.7)))
    else:
        ST.grove.tree(r, what, x, y, z - 0.1, h)
    n_t['other'] += 1


# ---------------------------------------------------------------------------------------------------------------------
# the hanging gardens, the palace
BK.gardens(HM, ST, GARD, 84.0, 5, 6.2, 11.0, plant=plant)
say('the gardens')
hp = 15.0
for (ax, dx, turn, ln) in ((-72.0, 0.0, 0.0, 144.0), (72.0, 0.0, math.pi / 2, 100.0), (-72.0, 100.0, -math.pi / 2, 100.0)):
    f = PALAC.sub(ax, dx, 0.0, turn)
    if f.faces_eye(-0.02):
        BK.buttressed(HM, f, ln, hp, 0.27, BK.BAKED, 5.0, 6.2, 0.7, lit=0.5)
E.slab(BM, PALAC, -72.0, 72.0, 0.4, 100.0, -5.0, hp, 0.27, BK.BRICK, BAKED)
for a in (-72.0, -38.0, 38.0, 72.0):
    BK.brick_tower(HM, PALAC.sub(a, -3.4), 11.0, 11.0, 21.0, 0.27, BAKED, 6.0, lit=0.4)
for sg in (-1, 1):                                                # its gate: two towers of blue, a tall arch
    BK.gate_tower(HM, PALAC.sub(sg * 9.6, -5.0), 7.6, 9.0, 22.0, ('lion', 'dragon', 'lion', 'dragon', 'lion'), -sg, 0.29, 1.15, 5.0)
    CK.brazier(HM, PALAC.sub(sg * 9.6, -1.0, 22.1), 1.3, 1.5, 'bowl')
f = PALAC.sub(-5.8, -1.0)
BK.panel(HM, f, 11.6, 0.0, 18.0, (), 1, 0.29, 1.0, 1.2, 4.0, ops=[T.op(5.8 - 2.5, 5.8 + 2.5, 0.02, 9.6, 2.5, 1.3, E.GOLD, (2, 4), 0.35, False, door=True)])
BK.crown(BM, f, 11.6, 18.0, 0.29)
for i in range(4):
    CK.stamp(BM, BK.beast('lion' if i < 2 else 'lion-'), f.sub(1.5 + 2.86 * i, -0.02, 11.4), 1.05, 0.29)
for (a, d, w, l, h_, gl) in ((-34.0, 34.0, 52.0, 30.0, 23.0, True), (32.0, 40.0, 46.0, 34.0, 27.0, True), (0.0, 72.0, 64.0, 24.0, 31.0, True)):      # its halls, higher, behind
    q = PALAC.sub(a, d)
    for (ax, dx, turn, ln) in ((-w / 2, 0.0, 0.0, w), (w / 2, 0.0, math.pi / 2, l), (-w / 2, l, -math.pi / 2, l)):
        f = q.sub(ax, dx, 0.0, turn)
        if f.faces_eye(-0.02):
            BK.buttressed(HM, f, ln, h_, 0.27, LR.srgb(0.800, 0.670, 0.500), 0.0, 5.2, 0.5, lit=0.8, zlit=h_ - 5.4)
    E.slab(BM, q, -w / 2, w / 2, 0.4, l, 0.0, h_, 0.27, BK.BRICK, BAKED)
if TREES:
    for i in range(26):                                           # palms in its courts, over the walls
        x, y, _ = PALAC.p(gr.uniform(-66.0, 66.0), gr.uniform(12.0, 32.0))
        palm(x, y, gr.uniform(8.0, 13.0), FLOOR + hp - 1.0)
for a in np.arange(-66.0, 67.0, 12.0):                            # fires along its foot
    if abs(a) > 14.0:
        CK.brazier(HM, PALAC.sub(a, -7.5), 1.5, 1.2, 'fire')
for i in range(5):                                                # and before the gardens
    CK.brazier(HM, GARD.sub(-36.0 + 17.0 * i, -5.0), 1.5, 1.2, 'fire')
say('the palace')

# ---------------------------------------------------------------------------------------------------------------------
# the temple of Ninmah: lime-washed, its door between two towers
W2 = LR.srgb(0.905, 0.865, 0.780)
for (ax, dx, turn, ln) in ((-22.0, 0.0, 0.0, 44.0), (22.0, 0.0, math.pi / 2, 32.0), (-22.0, 32.0, -math.pi / 2, 32.0)):
    f = NINM.sub(ax, dx, 0.0, turn)
    if f.faces_eye(-0.02):
        BK.buttressed(HM, f, ln, 10.5, 0.52, W2, 4.0, 4.9, 0.55, kind=LR.PLASTER, glazed=False, mcol=W2)
        T.boxes(BM, f, [(0.0, ln, -0.62, 0.0, -4.0, 1.1)], 0.52, LR.PLASTER, LR.srgb(0.25, 0.22, 0.20))       # its foot black with bitumen
E.slab(BM, NINM, -22.0, 22.0, 0.4, 32.0, -4.0, 10.4, 0.52, LR.PLASTER, W2)
for sg in (-1, 1):
    BK.brick_tower(HM, NINM.sub(sg * 6.6, -2.6), 6.0, 6.5, 14.5, 0.52, W2, 5.0, glazed=False, kind=LR.PLASTER, mcol=W2)
    BK.standard(HM, NINM.sub(sg * 10.8, -3.6), 13.0, 'star' if sg < 0 else 'moon')
    CK.brazier(HM, NINM.sub(sg * 3.4, -5.4), 1.5, 1.1, 'fire')
f = NINM.sub(-3.6, -0.6)
T.facade(BM, f, 7.2, 0.0, 12.2, [T.op(3.6 - 1.7, 3.6 + 1.7, 0.02, 6.4, 1.7, 1.3, E.GOLD, (2, 3), 0.4, False, door=True)], 0.52, LR.PLASTER, W2, 0.7, LR.srgb(0.62, 0.40, 0.30), 2)
BK.merlons(BM, f, 7.2, 12.2, 1.3, 1.3, 0.6, 0.52, LR.PLASTER, W2)

# the stepped tower and the wall of its court
ztop = BK.ziggurat(HM, ZIG, ZK)
for (p, q) in (((40.0, 330.0), (112.0, 312.0)), ((112.0, 312.0), (212.0, 356.0))):
    BK.city_wall(HM, [p, q], 9.0, lambda x, y: ST.z1(x, y), 4.0, 25.0, (7.0, 6.0, 1.35), 0.25, LR.srgb(0.79, 0.655, 0.485), last=False)
for i in range(4):                                                # lamps on its terraces
    for a in (-0.42, 0.0, 0.42):
        w = (76.0, 60.0, 50.0, 41.0)[i] * ZK
        z = (29.0, 44.0, 50.5, 57.0)[i] * ZK
        p = ZIG.p(a * w, (45.0 * ZK - w / 2) - 1.6, z + 1.5)
        HM.lamp(p[0], p[1], p[2], 'altar', E.GOLD)
say('the stepped tower: %.0f m' % ztop)

# ---------------------------------------------------------------------------------------------------------------------
# the town
tr = random.Random(61)
RECT = []
count = 0


def lot(x, y, w, l, floors, yaw, **kw):
    global count
    q = At(x, y, 0.0, yaw)
    cor = [q.p(a, d)[:2] for a, d in ((-w / 2, 0), (w / 2, 0), (w / 2, l), (-w / 2, l), (0, l / 2))]
    if any(not ST.free(a, b, 0.5) for a, b in cor):
        return False
    zz = [ST.z1(a, b) for a, b in cor]
    if max(zz) - min(zz) > 6.0 or min(zz) < 1.4:
        return False
    cx, cy = q.p(0, l / 2)[:2]
    rr = math.hypot(w, l) / 2
    if any((cx - a) ** 2 + (cy - b) ** 2 < ((rr + c) * 0.84) ** 2 for a, b, c in RECT):
        return False
    RECT.append((cx, cy, rr))
    BK.house(H, At(x, y, max(zz[0], zz[1]) + 0.1, yaw), w, l, floors, **kw)
    count += 1
    return True


SD = lambda x, y: float(-poly_dist(MAIN, np.array(float(x)), np.array(float(y))))
yy = 112.0
while yy < 900.0:
    xx = 40.0 + tr.uniform(0, 8)
    while xx < 470.0:
        w = tr.uniform(7.5, 13.0)
        if SD(xx, yy) > 12.5 and tr.random() < 0.93:
            far = math.hypot(xx, yy) > 480.0
            yaw = -0.30 - 0.5 * float(S(190.0, 300.0, np.array(xx))) + tr.gauss(0, 0.07)
            lot(xx + w / 2, yy + tr.uniform(-2, 2), w, tr.uniform(8.0, 12.0), tr.choice((1, 2, 2, 3) if yy > 130 else (1, 1, 2)), yaw, detail=0 if far else 1, shops=yy < 128 and tr.random() < 0.5)
        xx += w + tr.choice((0.3, 0.5, 0.9, 2.4))
    yy += 14.5 * tr.uniform(0.92, 1.08)
yy = 150.0
while yy < 800.0:                                                 # to the left, beyond the palace: fewer, among palms
    xx = -1080.0 + tr.uniform(0, 10)
    while xx < -300.0:
        w = tr.uniform(8.0, 13.0)
        if SD(xx, yy) > 14.0 and tr.random() < 0.46:
            lot(xx + w / 2, yy, w, tr.uniform(8.0, 11.0), tr.randint(1, 2), 0.45 + tr.gauss(0, 0.1), detail=0 if math.hypot(xx, yy) > 480 else 1)
        xx += w + tr.uniform(1.0, 12.0)
    yy += 19.0
yy = 262.0
while yy < 700.0:                                                 # the western town over the river
    xx = 490.0
    while xx < 960.0:
        w = tr.uniform(8.0, 13.0)
        if float(-poly_dist(WEST, np.array(xx), np.array(yy))) > 16.0 and tr.random() < 0.42:
            lot(xx, yy, w, tr.uniform(8.0, 11.0), tr.randint(1, 2), -0.9 + tr.gauss(0, 0.1), detail=0)
        xx += w + tr.uniform(1.0, 14.0)
    yy += 19.0
say('the town: %d houses' % count)

# the bridge: seven piers like boats, a road of timber
P0, P1 = (318.0, 300.0), (476.0, 372.0)
ln = math.hypot(P1[0] - P0[0], P1[1] - P0[1])
f = At(P0[0], P0[1], 0.0, math.atan2(P1[1] - P0[1], P1[0] - P0[0]))
for i in range(8):
    a = ln * (i + 0.5) / 8
    q = f.sub(a, 0.0)
    BM.add([q.p(-2.2, -6.5, -2), q.p(0.0, -10.5, -2), q.p(2.2, -6.5, -2), q.p(2.2, 7.0, -2), q.p(-2.2, 7.0, -2), q.p(-2.0, -6.2, 6.2), q.p(0.0, -9.6, 6.2), q.p(2.0, -6.2, 6.2), q.p(2.0, 6.6, 6.2), q.p(-2.0, 6.6, 6.2)],
           [[0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9], [5, 6, 7, 8, 9]], None, 0.3, kind=LR.STONE, col=LR.srgb(0.78, 0.68, 0.54), top=0.0)
E.slab(BM, f, -8.0, ln + 8.0, -4.2, 4.2, 6.2, 6.9, 0.3, LR.WOOD, (0.26, 0.17, 0.10))
T.boxes(BM, f, [(-8.0, ln + 8.0, sg * 4.1 - 0.08, sg * 4.1 + 0.08, 7.7, 7.85) for sg in (-1, 1)] + [(a - 0.09, a + 0.09, sg * 4.1 - 0.09, sg * 4.1 + 0.09, 6.9, 7.8) for sg in (-1, 1) for a in np.arange(-6.0, ln + 6.0, 3.0)], 0.3, LR.WOOD, (0.24, 0.16, 0.10))
for i in range(6):
    CK.lampstand(HM, f.sub(ln * (i + 0.5) / 6, -3.8, 6.9), 3.0)

# ---------------------------------------------------------------------------------------------------------------------
# palms along the bank and in the fields; trees among the houses
if TREES:
    for i in range(46):
        sg = 1 if i % 2 else -1
        x = sg * gr.uniform(64.0, 235.0)
        y = float(np.interp(x, [p[0] for p in SHORE], [p[1] for p in SHORE])) + gr.uniform(6.0, 13.0)
        if ST.free(x, y, 1.0) or sg < 0:
            palm(x, y, gr.uniform(8.5, 14.5))
    for i in range(16):                                           # before the gardens' foot
        x, y, _ = GARD.p(gr.uniform(-46.0, 34.0), gr.uniform(-34.0, -7.0))
        plant(gr.choice(('olive', 'bush', 'small', 'bush')), x, y, ST.z1(x, y), gr.uniform(1.6, 4.6), gr)
    for i in range(1500):
        x, y = gr.uniform(-780.0, 480.0), gr.uniform(112.0, 1000.0)
        if SD(x, y) < 13.0 or not ST.free(x, y, 1.0) or any((x - a) ** 2 + (y - b) ** 2 < (c_ * 0.72) ** 2 for a, b, c_ in RECT):
            continue
        if x > 30.0 and gr.random() < 0.35:
            continue
        k = gr.choices(('palm', 'broad', 'olive', 'bush', 'small'), (7.0, 1.2, 0.8, 1.2, 0.8))[0]
        if k == 'palm':
            palm(x, y, gr.uniform(9.0, 16.0))
        else:
            plant(k, x, y, ST.z1(x, y), dict(broad=gr.uniform(6, 9), olive=gr.uniform(4.0, 6.0), bush=gr.uniform(1.4, 2.6), small=gr.uniform(4, 6))[k], gr)
    for i in range(420):                                          # the groves beyond the river
        x, y = gr.uniform(470.0, 990.0), gr.uniform(240.0, 1000.0)
        if float(-poly_dist(WEST, np.array(x), np.array(y))) < 8.0 or any((x - a) ** 2 + (y - b) ** 2 < (c_ * 0.72) ** 2 for a, b, c_ in RECT):
            continue
        palm(x, y, gr.uniform(9.0, 16.0))
    for i in range(150):                                          # and far away, on the other bank
        t = math.radians(gr.choice((-1, 1)) * gr.uniform(68.0, 83.5))
        q = gr.uniform(1190.0, 1650.0)
        x, y = q * math.sin(t), q * math.cos(t)
        z = float(far_h(np.array(x), np.array(y)))
        if z > 0.3 and not (x < 0 and float(-poly_dist(MAIN, np.array(x), np.array(y))) > 0):
            palm(x, y, gr.uniform(10.0, 17.0), z)
say('the trees', n_t)

# ---------------------------------------------------------------------------------------------------------------------
# people and boats
CK.crowd(HM, [(0.0, 118.0, 8.0, 16), (-6.0, 134.0, 7.0, 12), (8.0, 128.0, 6.0, 10), (-26.0, 111.0, 9.0, 9), (27.0, 111.0, 9.0, 9), (0.0, 104.5, 11.0, 12), (-120.0, 104.0, 12.0, 8), (92.0, 105.0, 14.0, 14), (160.0, 113.0, 12.0, 9), (86.0, 138.0, 9.0, 9)], ST.z1)
CK.galley(HM, -33.0, 86.0, math.radians(3.0), 25.0, False, col=LR.srgb(0.72, 0.52, 0.24), band=LR.srgb(0.10, 0.32, 0.54), sail=None)
CK.merchantman(HM, 74.0, 85.5, math.radians(-3.0), 21.0, 'furled', brace=0.3, col=LR.srgb(0.40, 0.28, 0.18))
CK.merchantman(HM, 176.0, 101.0, math.radians(24.0), 20.0, 'furled', brace=0.3)
CK.merchantman(HM, 292.0, 150.0, math.radians(38.0), 22.0, 'set', brace=0.4, cloth=LR.srgb(0.84, 0.76, 0.60))
CK.merchantman(HM, -196.0, 91.0, math.radians(-6.0), 20.0, 'furled', brace=0.3, col=LR.srgb(0.36, 0.25, 0.17))
CK.merchantman(HM, 410.0, 246.0, math.radians(20.0), 22.0, 'set', brace=0.35, stripes=[LR.srgb(0.86, 0.80, 0.68), LR.srgb(0.86, 0.80, 0.68), LR.srgb(0.20, 0.40, 0.56)])
for (x, y, r) in ((30.0, 88.0, 1.7), (37.0, 90.0, 1.5), (-64.0, 89.5, 1.7), (104.0, 88.0, 1.8), (128.0, 92.0, 1.6), (-120.0, 91.0, 1.7), (214.0, 112.0, 1.7)):
    BK.coracle(HM, x, y, r)
for (x, y, l_, yw) in ((52.0, 90.0, 7.0, 0.1), (-90.0, 91.0, 7.5, 0.05), (148.0, 96.0, 7.0, 0.2), (252.0, 132.0, 7.0, 0.7), (350.0, 236.0, 8.0, 0.3)):
    T.boat(HM, x, y, 0.02, l_, yw)
ST.finish()
