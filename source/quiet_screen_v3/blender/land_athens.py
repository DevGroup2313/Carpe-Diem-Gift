"""land_athens.py: Athens under its rock, across the water (26 December 2026), for the page head of Settings in Phaistos and, later, a place of the Quiet Screen.

The Acropolis from the south-west, as it may have stood about the year 170: on the rock the Propylaea with the little temple of Victory on its bastion, the
bronze Athena, the Erechtheion with its maidens, the Parthenon; under its south wall the Odeon of Herodes, the long stoa of Eumenes, the theatre of Dionysus;
to the left the temple of Hephaistos on its low hill and the bare rock of the Areopagus; to the right the arch of Hadrian and the great temple of Olympian
Zeus; behind, Lykabettos, Hymettos and the other mountains. The buildings stand as they stood to one another, drawn closer together, and the sea before the
city is imagined: Athens lies inland, and its harbour was the Piraeus. Measures from memory, in round figures; every shape is made here."""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_lib as L
import land_kit as K
import land_real as LR
import elven_kit as E
import town_kit as T
import classic_kit as CK
import land_crag as C
import classic_scene as CS
from classic_scene import S, say, loc, poly_dist
from elven_kit import At

ST = CS.Stage('athens', seed=490, sun=(236.0, 33.0, (1.0, 0.86, 0.68)), moon=(226.0, 34.0))
H, HM, rnd = ST.H, ST.HM, ST.rnd
B, BM = H.B, HM.B
nz = L.Noise(77)
PENT = CK.S(0.92, 0.87, 0.77)                                  # the marble of Pentelikon, honey in the sun
PALE, TRAV, HON = CK.PALE, CK.TRAV, CK.HONEY_M
POROS = CK.S(0.76, 0.67, 0.52)
QY, QZ = 100.0, 2.0
AC = At(12.0, 418.0, 0.0, math.radians(35.0))                  # the rock's middle: a to the east, d to the north
TOP = 55.0                                                     # the wall's walk; the ground within rises by UP toward the Parthenon
UP = 7.0

# the rock's outline (east, north), its wall's line
ROCK = [(-139, -10), (-131, -31), (-112, -37), (-88, -52), (-52, -60), (0, -64), (52, -63), (104, -55), (124, -36), (127, 2), (112, 38), (78, 51), (36, 58), (-8, 60), (-46, 52), (-84, 36), (-118, 24), (-137, 12)]


TH = AC.sub(97.0, -126.0, 13.0, math.radians(0.0))            # the theatre: the middle of its orchestra
TH_R0, TH_R1, TH_ROWS, TH_UP = 11.5, 50.0, 46, 0.44


def land(X, Y):
    w = 2.0 * (nz.fbm(X / 80.0 + 1.0, Y / 80.0 + 4.0, 4) - 0.5)
    f = 2.0 * (nz.fbm(X / 17.0 + 9.0, Y / 17.0, 4) - 0.5)
    g = 2.0 * (nz.fbm(X / 5.5, Y / 5.5 + 3.0, 3) - 0.5)
    z = QZ + 1.4 * S(107.0, 132.0, Y) + 7.5 * S(122.0, 270.0, Y) + 5.0 * S(260.0, 420.0, Y) + 1.2 * w * S(130.0, 200.0, Y)
    a, d = loc(AC, X, Y)
    r = poly_dist(ROCK, a, d)
    # the long slope up to the rock's foot, then the cliffs in steps
    slope = 27.0 + 2.5 * w
    z = np.maximum(z, z + (slope - z) * S(82.0, 3.0, r + 7.0 * f))
    q = r + 5.0 * f + 2.2 * g
    t = S(5.0, -7.0, q)
    t = np.clip(t + 0.055 * np.sin(2 * math.pi * 2.6 * t + 1.5 * f) * (t * (1 - t) * 4.0), 0.0, 1.0)
    z = np.where(r < 14.0, z + (TOP - z) * t, z)
    z = np.where(r < -3.0, np.maximum(z, TOP - 0.6 + 0.8 * f + UP * S(-5.0, -24.0, r) * S(-122.0, -84.0, a) + 4.5 * S(-22.0, -58.0, r) * S(-112.0, -80.0, a) * S(2.0, -12.0, a)), z)
    # the way up at its west end
    ramp = S(-212.0, -148.0, a) * (1.0 - S(-139.0, -134.0, a)) * S(27.0, 15.0, np.abs(d + 2.0))
    z = z + ramp * np.maximum(20.0 + (TOP - 5.0 - 20.0) * S(-212.0, -140.0, a) - z, 0.0)
    # the Areopagus, bare rock; the low hill of Hephaistos; the hill of the Nymphs far to the left
    m = np.hypot((X + 128.0) / 1.30, (Y - 318.0) / 0.80) + 6.0 * f + 2.0 * g
    z = z + S(38.0, 20.0, m) * np.maximum(33.0 + 2.0 * f - z, 0.0)
    m = np.hypot((X + 214.0) / 1.5, (Y - 282.0)) + 5.0 * f
    z = z + S(62.0, 24.0, m) * np.maximum(23.0 - z, 0.0)
    m = np.hypot((X + 420.0) / 1.6, (Y - 330.0)) + 14.0 * w
    z = z + S(120.0, 24.0, m) * np.maximum(38.0 + 3.0 * w - z, 0.0)
    # the theatre's hollow in the slope
    a, d = loc(TH, X, Y)
    rr, an = np.hypot(a, d), np.degrees(np.arctan2(d, a))
    k = S(TH_R1 + 9.0, TH_R1 + 3.0, rr) * S(-12.0, -4.0, np.where(an < -90, 180 + (an + 180), an)) * S(192.0, 184.0, np.where(an < -90, 180 + (an + 180), an))
    zc = TH.z - 1.0 + np.maximum(rr - TH_R0, 0.0) * TH_ROWS * TH_UP / (TH_R1 - TH_R0) * 0.98
    z = z * (1 - k) + np.minimum(z, zc) * k + k * np.maximum(zc - z, 0.0)
    return z


# where the great buildings stand -------------------------------------------------------------------------------------
W_ = math.radians(-90.0)                                       # a front that looks to the west
P_PARTH = AC.sub(6.0, -25.0, TOP + UP + 1.7, W_)
P_PROP = AC.sub(-127.0, 1.0, TOP - 1.2, W_)
P_EUM = AC.sub(-63.0, -111.0, 13.5, 0.0)
P_ODE = At(-46.0, 246.0, 12.0, math.radians(8.0))
P_HEPH = At(-204.0, 262.0, 25.0, math.radians(-48.0))
P_OLYM = At(300.0, 246.0, 13.0, math.radians(-46.0))
P_HADR = At(214.0, 206.0, 8.6, math.radians(-34.0))
for at, a0, a1, d0, d1, z, m in ((P_EUM, -3, 154, -8, 12, 13.0, 7), (P_ODE, -36, 36, -6, 44, 11.7, 8), (P_HEPH, -11, 11, -8, 38, 23.2, 7), (P_OLYM, -34, 34, -14, 118, 10.4, 10), (P_HADR, -11, 11, -6, 10, 8.4, 6), (TH, -28, 28, -26, -9, 12.6, 5), (At(44.0, 124.0, 0, math.radians(3.0)), -3, 73, -4, 12, 3.2, 5), (At(-78.0, 124.0, 0, math.radians(24.0)), -11, 11, -6, 34, 3.1, 5)):
    ST.pad(at, a0, a1, d0, d1, z, m)
    ST.keep_off(at, a0, a1, d0, d1, 1.5)
ST.keep_off(TH, -56, 56, -12, 58, 0)
ST.keep_off(At(0, 0, 0), -44.0, 40.0, 96.0, 150.0, 0)
ST.keep_off(At(-20.0, 0, 0), -9.0, 9.0, 140.0, 236.0, 0)
ST.flat(land)


def paved(X, Y):
    a, d = loc(AC, X, Y)
    top = np.where(poly_dist(ROCK, a, d) < -6.0, 0.62 * S(0.42, 0.60, nz.fbm(X / 9.0, Y / 9.0, 3)), 0.0)
    f = S(-126.0, -122.0, X) * (1.0 - S(170.0, 174.0, X)) * (1.0 - S(138.0, 143.0, Y))
    q = (1.0 - S(112.0, 115.0, Y))
    road = np.exp(-((X + 20.0) / 5.5) ** 4) * S(136.0, 140.0, Y) * (1.0 - S(236.0, 240.0, Y))
    return np.clip(np.maximum(np.maximum(np.maximum(f, q), road), top), 0.0, 1.0)


M_LAND = LR.ground('attica', (0.34, 0.265, 0.170), soil=('dry_ground_01',), rock=('rock_face',), rock_col=(0.40, 0.345, 0.275), grass=('forest_ground_04',), grass_col=(0.150, 0.142, 0.062), grass_share=0.55, slope=(0.60, 0.84), rock_scale=6.0, macro=0.32,
                   blend=('paved', (0.44, 0.375, 0.285), ('stone_pavers',)), slabs=(1.9, 1.1, 0.16), relief=(4.0, 0.45), rock_var=(22.0, 0.30, 0.42), tint=[((0.44, 0.31, 0.20), 14.0, 0.50, 0.66), ((0.30, 0.29, 0.28), 9.0, 0.56, 0.70)])
M_FAR = LR.ground('attfar', (0.165, 0.150, 0.095), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.215, 0.188, 0.150), grass=('forest_ground_04',), grass_col=(0.066, 0.072, 0.038), grass_share=0.95, slope=(0.72, 0.93), rock_scale=70.0, macro=0.40, relief=(70.0, 0.9), rock_var=(400.0, 0.35, 0.35), streaks=(60.0, 900.0, 0.50, 0.66))
step = 2.0 if ST.mode != 'look' else 3.0
near = lambda X, Y: poly_dist([(p[0] * 1.13, p[1] * 1.28) for p in ROCK], *loc(AC, X, Y))
ST.ground('land', -660.0, 660.0, QY + 0.4, 720.0, step, M_LAND, dict(paved=paved), cut=lambda X, Y: (np.hypot(X, Y) < 780.0) & (near(X, Y) > -step * 1.5))
fine = 0.9 if ST.mode != 'look' else 1.4
ST.ground('rock', -170.0, 200.0, 250.0, 590.0, fine, M_LAND, dict(paved=paved), cut=lambda X, Y: near(X, Y) < 0.5)


def ridge_(X, Y, cx, cy, rx, ry, turn, h, p=1.6, k=0.35, sc=900.0):
    c, s_ = math.cos(turn), math.sin(turn)
    u, v = ((X - cx) * c + (Y - cy) * s_) / rx, (-(X - cx) * s_ + (Y - cy) * c) / ry
    n = nz.fbm(X / sc + 3.0, Y / sc, 6)
    e = np.maximum(1.0 - np.hypot(u, v) * (1.0 + 0.5 * (n - 0.5)), 0.0) ** p
    rg = 1.0 - np.abs(2.0 * nz.fbm(X / (sc * 0.55) + 7.0, Y / (sc * 0.55) + 2.0, 6) - 1.0) * 2.2            # spurs, and the gullies between them
    return h * e * (1.0 - k + 2.0 * k * n) * (0.80 + 0.28 * rg)


def far_h(X, Y):
    r = np.hypot(X, Y)
    n = nz.fbm(X / 1100.0, Y / 1100.0 + 5.0, 5)
    z = 8.0 + 34.0 * S(700.0, 2600.0, r) * (0.3 + n) + 90.0 * S(4000.0, 14000.0, r) * (0.3 + n)
    z = np.maximum(z, 0.0) + ridge_(X, Y, 640.0, 1900.0, 520.0, 430.0, 0.5, 260.0, 1.15, 0.25, 260.0)                   # Lykabettos
    z = z + ridge_(X, Y, 9500.0, 5200.0, 7600.0, 3300.0, -1.05, 1080.0, 1.2, 0.30, 1900.0)                                # Hymettos
    z = z + ridge_(X, Y, 5400.0, 15500.0, 6400.0, 3300.0, -0.25, 1250.0, 1.1, 0.30, 2100.0)                               # Pentelikon
    z = z + ridge_(X, Y, -9000.0, 17000.0, 11500.0, 4300.0, 0.18, 1500.0, 1.2, 0.34, 2400.0)                              # Parnes
    z = z + ridge_(X, Y, -9500.0, 5200.0, 6200.0, 2300.0, 0.95, 560.0, 1.2, 0.32, 1500.0)                                 # Aigaleos
    return z


L.polar_terrain('far', -math.radians(84.0), math.radians(84.0), 900, 700.0, 21000.0, 260, far_h, M_FAR, rpow=2.4)
say('the land')

# ---------------------------------------------------------------------------------------------------------------------
# the harbour's edge
xs = [-660.0, -430.0, -300.0, -210.0, -140.0, -90.0, -44.0, -17.0]
QL = [(x, QY) for x in xs]
QR = [(-x, QY) for x in xs[::-1]]
for P in (QL, QR):
    CK.quay(HM, P, QZ + 0.12, 0.0, 0.2, POROS, 0.60)
CK.stairs(BM, At(0.0, QY + 3.2, -0.55), 30.0, QZ + 0.62, 13, 0.42, 0.22, CK.MARBLE, HON, 2.0, QZ + 0.62)
E.slab(BM, At(0, 0, 0), -15.0, 15.0, QY + 3.0, QY + 6.0, 1.0, QZ + 0.07, 0.22, CK.MARBLE, HON)
for sg in (-1, 1):                                              # a marble lion at each side of the harbour's stairs stands for the Lion of the Piraeus: here two crowned columns
    q = At(sg * 17.4, QY + 1.6, QZ + 0.1)
    CK.pedestal(BM, q, 1.9, 1.8, 0.3, None, PENT)
    CK.column(BM, q.sub(0, 0, 1.8), 0.44, 6.6, 'ionic', PENT, None, True, 0.3)
    CK.statue(HM, q.sub(0, 0, 8.4), 2.3, None, 3, LR.GILT)
for x in (-100.0, -74.0, -40.0, -28.0, 28.0, 40.0, 66.0, 92.0, 118.0):
    CK.lampstand(HM, At(x, QY + 2.0, QZ + 0.1), 3.4)
for x in (-9.0, 9.0):
    CK.brazier(HM, At(x, 112.0, ST.z1(x, 112.0)), 1.3, 1.4, 'fire')

# ---------------------------------------------------------------------------------------------------------------------
# on the rock: its wall, the Parthenon, the Erechtheion, Athena, the Propylaea, Victory
out = [AC.p(a, d)[:2] for a, d in ROCK]
wr = random.Random(12)
WALL_C = (CK.S(0.78, 0.70, 0.56), CK.S(0.72, 0.63, 0.49), CK.S(0.80, 0.73, 0.60), CK.S(0.70, 0.62, 0.50))
for i in range(len(out)):                                       # in lengths, each with its own top and its own stone, as many hands built it
    p, q = out[i], out[(i + 1) % len(out)]
    ln = math.hypot(q[0] - p[0], q[1] - p[1])
    n = max(1, int(ln / 17.0))
    for j in range(n):
        a, b = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in (j / n, (j + 1) / n)]
        up = wr.choice((-0.9, 0.0, 0.0, 0.5, 0.9))
        c = wr.choice(WALL_C)
        CK.mould(BM, [a, b], [(-1.7, TOP - 14.0), (-3.0, TOP - 0.6 + up), (-2.85, TOP - 0.6 + up), (-2.85, TOP - 0.15 + up), (-4.6, TOP - 0.15 + up), (-4.6, TOP - 3.0)], False, 0.0, 0.62 + 0.03 * j, CK.MARBLE, c)
for (a, d) in ((-22.0, -60.2), (6.0, -61.4), (30.0, -61.2), (56.0, -60.0), (82.0, -56.2)):
    T.boxes(BM, AC.sub(a, d), [(-1.7, 1.7, -1.3, 1.6, TOP - 15.0, TOP - 4.0)], 0.6, CK.MARBLE, tuple(c * 0.94 for c in POROS))
    BM.add([AC.sub(a, d).p(*q) for q in ((-1.7, -1.3, TOP - 4.0), (1.7, -1.3, TOP - 4.0), (1.7, 1.2, TOP - 1.8), (-1.7, 1.2, TOP - 1.8))], [[0, 1, 2, 3]], None, 0.6, kind=CK.MARBLE, col=POROS, top=0.0)
tile = CK.S(0.86, 0.80, 0.68)                                  # roofs of marble tiles
CK.temple(HM, P_PARTH, 8, 4.29, 'doric', 10.43, 10.95, 17, 2, (21.4, 59.0, 4.8), 1.7, 3, field=CK.S(0.27, 0.36, 0.45), figures=5, fig_col=PENT, akro='palm', akro_k=1.35, akro_kind=None, col=PENT, roof=tile, roof_kind=CK.MARBLE, ribs=0.8, pitch=0.245, paint=0.62, door=(4.9, 9.4))
T.boxes(BM, P_PARTH, [(-20.0, 20.0, -7.0, 76.0, -8.0, -1.72)], 0.6, LR.STONE, POROS)
f = P_PARTH.sub(-15.0 - 0.95, 0.0, 10.43 + 0.35)               # gilded shields on its beam
for i in range(8):
    a = 4.29 * i + 0.95
    CK.mould(BM, [P_PARTH.sub(-15.0 + 4.29 * i, -0.98, 11.35).p(0.55 * math.cos(t), 0.0, 0.0)[:2] for t in (0.0, 1.0)], [(0, 0), (0.02, 0.02)], False, 0.0) if False else None
# the Erechtheion: its long wall and west end look this way, the maidens' porch before them
er = AC.sub(-37.0, -2.0, TOP + UP + 4.6, 0.0)
E.slab(BM, er, 0.0, 20.5, 0.0, 11.6, -1.0, 7.4, 0.4, CK.MARBLE, PENT)
lp = [er.p(a, d)[:2] for a, d in ((-0.1, -0.1), (20.6, -0.1), (20.6, 11.7), (-0.1, 11.7))]
CK.entablature(BM, lp, er.z + 7.4, 1.6, 'ionic', True, 0.4, PENT, 1.0, 0.5)
for sg in (0, 1):
    e = 0.75
    q = (lambda a, d, z: er.p(a, d if sg == 0 else 11.6 - d, z))
    P = [q(-e, -e, 9.0), q(21.2, -e, 9.0), q(21.2, 5.8, 10.95), q(-e, 5.8, 10.95)]
    CK.tiles(BM, P if sg == 0 else [P[1], P[0], P[3], P[2]], 0.12, 0.4, tile, 0.6, (0.2, 0.1), CK.MARBLE)
g = er.sub(0.0, 11.6, 0.0, W_)                                  # the west end: half columns over a high wall, windows between
CK.pediment(HM, er.sub(0.0, 5.8, 9.0, W_), 11.8, 2.2, 1.6, 0.4, PENT, CK.S(0.27, 0.36, 0.45), 0, 'ionic', 0.4, akro='palm', akro_k=0.6, rich=1)
for i in range(6):
    CK.column(BM, g.sub(0.4 + 2.16 * i, -0.05, 2.9), 0.29, 4.5, 'ionic', PENT, None, True, 0.4)
T.boxes(BM, g, [(0.0, 11.6, -0.22, 0.02, 2.55, 2.9)], 0.4, CK.MARBLE, PENT)
E.slab(BM, er, 0.4, 5.9, -3.4, 0.0, -1.0, 1.75, 0.4, CK.MARBLE, PENT)
T.boxes(BM, er, [(0.2, 6.1, -3.6, 0.0, 1.65, 1.95), (0.2, 6.1, -3.6, 0.0, 4.35, 5.15), (0.0, 6.3, -3.8, 0.0, 5.0, 5.2)], 0.4, CK.MARBLE, PENT)
for (a, d) in ((0.9, -3.0), (2.4, -3.0), (3.9, -3.0), (5.4, -3.0), (0.9, -1.4), (5.4, -1.4)):
    CK.stamp(ST.F, CK.figure(1, True), er.sub(a, d, 1.95), 2.42, 0.4, PENT, kind=CK.MARBLE)
nb = er.sub(-1.5, 14.0, -0.6, 0.0)                              # the north porch beyond its corner
for (a, d) in ((-1.6, 0.0), (1.4, 0.0), (-1.6, 5.4), (1.4, 5.4)):
    CK.column(BM, nb.sub(a, d), 0.40, 7.0, 'ionic', PENT, None, True, 0.4)
E.slab(BM, nb, -2.2, 6.0, -0.6, 6.0, 7.0, 8.1, 0.4, CK.MARBLE, PENT)
HM.lamp(*er.p(3.0, -4.6, 3.4), 'porch', E.HONEY)
HM.lamp(*g.p(5.8, -4.0, 3.0), 'stoa', E.GOLD)
# the bronze Athena
q = AC.sub(-68.0, -8.0, 0.0, math.radians(-62.0))
q.z = ST.z1(q.x, q.y) - 0.3
CK.statue(HM, q, 10.5, (4.0, 4.2), 3, CK.BRONZE, tuple(c * 1.8 for c in CK.DARKB), PENT)
q = AC.sub(-78.0, -14.0)
q.z = ST.z1(q.x, q.y)
CK.brazier(HM, q, 1.8, 2.0, 'fire')
# the altar's fire, and votives about the Parthenon
for (a, d, k_, h_) in ((-30.0, -34.0, 2, 3.0), (-14.0, -46.0, 5, 3.0), (-46.0, -28.0, 7, 3.0), (-56.0, -30.0, 4, 3.0), (-84.0, -12.0, 0, 2.8), (-92.0, -22.0, 6, 2.8), (-6.0, -44.0, 1, 3.0), (-38.0, -40.0, 3, 3.0)):
    q = AC.sub(a, d, 0.0, math.radians(-60.0))
    q.z = ST.z1(q.x, q.y)
    CK.statue(HM, q, h_, (1.4, 2.2), k_, CK.BRONZE if (int(a) % 4) else LR.GILT, CK.DARKB if (int(a) % 4) else (1, 1, 1), PENT)
# the Propylaea: the great gate, its two wings, the picture room; the bastion of Victory
CK.temple(HM, P_PROP, 6, 3.62, 'doric', 8.8, 11.2, None, 3, (20.4, 12.6, 11.0), 1.3, 4, field=CK.S(0.27, 0.36, 0.45), figures=0, akro='palm', akro_k=1.0, col=PENT, roof=tile, roof_kind=CK.MARBLE, ribs=0.8, pitch=0.25, paint=0.5, wide=5.4, door=(4.2, 7.4))
nw = AC.sub(-139.0, 15.5, TOP - 1.4, 0.0)
CK.stoa(HM, nw.sub(0.0, 0.0), 4, 3.1, 5.8, 'doric', 11.0, 9.6, 1, 4, PENT, wall=(CK.MARBLE, PENT), roof=tile, kd_=True, doors=1.0, sink=9.0)
E.slab(BM, nw, -0.6, 9.9, 0.4, 9.6, -12.0, 0.0, 0.4, LR.STONE, POROS)
sw_ = AC.sub(-129.4, -14.0, TOP - 1.4, math.pi)
CK.stoa(HM, sw_, 4, 3.1, 5.8, 'doric', 11.0, 6.0, 1, 4, PENT, wall=(CK.MARBLE, PENT), roof=tile, kd_=True, doors=0.0, sink=9.0)
bn = AC.sub(-141.0, -25.0, 0.0, 0.0)                            # the bastion: a tower of squared stone, its crown a parapet of carved marble
E.slab(BM, bn, -7.5, 8.0, -9.0, 5.0, 22.0, TOP - 1.8, 0.5, CK.MARBLE, CK.S(0.80, 0.72, 0.58))
T.boxes(BM, bn, [(-7.9, 8.4, -9.4, 5.4, TOP - 2.2, TOP - 1.8), (-7.7, 8.2, -9.2, -8.9, TOP - 1.8, TOP - 0.7), (-7.7, -7.4, -9.2, 5.2, TOP - 1.8, TOP - 0.7)], 0.5, CK.MARBLE, PENT)
CK.temple(HM, bn.sub(-3.9, -2.4, TOP - 1.0, W_), 4, 1.62, 'ionic', 4.05, 15.6, None, 1, (5.0, 5.4, 1.5), 0.8, 3, field=CK.S(0.27, 0.36, 0.45), figures=1, akro=LR.GILT, akro_k=0.55, col=PENT, roof=tile, roof_kind=CK.MARBLE, ribs=0.6, pitch=0.27, paint=0.5, frieze=None)
# the stairs up to the gate, and Agrippa's tall base with its four horses
it = []
for i in range(110):                                            # laid on the slope itself
    a = -205.0 + 0.64 * i
    it.append((a, a + 0.66, -9.5, 9.5, ST.z1(*AC.p(a, 0.0)[:2]) - 2.0, ST.z1(*AC.p(a, 0.0)[:2]) + 0.35))
T.boxes(BM, AC, it, 0.4, CK.MARBLE, PENT)
for sg in (-1, 1):
    zs = [(AC.p(-205.0 + 7.0 * i, sg * 10.1)[:2] + (ST.z1(*AC.p(-205.0 + 7.0 * i, 0.0)[:2]) + 0.4,)) for i in range(11)]
    CK.mould(BM, zs if sg < 0 else zs[::-1], [(0.5, -3.0), (0.5, 0.75), (0.62, 0.80), (0.62, 1.0), (-0.62, 1.0), (-0.62, 0.8), (-0.5, 0.75), (-0.5, -3.0)], False, 0.0, 0.4, CK.MARBLE, PENT)
q = AC.sub(-150.0, 14.5, 0.0, W_)
CK.pedestal(BM, At(q.x, q.y, 34.0, q.yaw), 4.6, 24.0, 0.3, None, PENT)
for i in range(4):
    CK.stamp(ST.F, ST.horses.shape(), At(q.x, q.y, 58.0, q.yaw).sub(-2.4 + 1.6 * i, 0.0, 0.0, 0.1 * (i - 1.5)), 2.8, 0.3, CK.DARKB, kind=CK.BRONZE)
say('the Acropolis')

# ---------------------------------------------------------------------------------------------------------------------
# the rock itself: scanned cliffs all round what the eye sees of it, a second row of broken rock at their foot; the Areopagus too
RK = C.Rocks(ST.sc, 5)
C.Rocks.TINT.update(mount=((2.25, 2.02, 1.72), 0.40), face1=((1.62, 1.46, 1.25), 0.45), face2=((1.90, 1.70, 1.45), 0.45), round1=((1.40, 1.30, 1.15), 0.35))
cr = random.Random(41)
for i in range(len(ROCK)):
    p, q = ROCK[i], ROCK[(i + 1) % len(ROCK)]
    ln = math.hypot(q[0] - p[0], q[1] - p[1])
    nx, ny = (q[1] - p[1]) / ln, -(q[0] - p[0]) / ln           # outward (the outline goes left about)
    n = max(1, int(round(ln / 8.5)))
    for j in range(n):
        t = (j + cr.uniform(0.25, 0.75)) / n
        for tier in (0, 0, 1):
            o = (1.6 if tier == 0 else 6.5) + cr.uniform(-1.2, 1.2)
            t_ = t + cr.uniform(-0.3, 0.3) / n
            x, y, _ = AC.p(p[0] + (q[0] - p[0]) * t_ + nx * o, p[1] + (q[1] - p[1]) * t_ + ny * o)
            wx, wy = nx * AC.c - ny * AC.s, nx * AC.s + ny * AC.c
            if wy > 0.45:                                       # turned away
                continue
            a_, d_ = loc(AC, x, y)
            if a_ < -131.0 and -22.0 < d_ < 14.0:               # the way up stays free
                continue
            foot = 20.0
            z1 = TOP - (cr.uniform(1.5, 9.0) if tier == 0 else cr.uniform(15.0, 23.0))
            RK.crag(x, y, math.atan2(wx, -wy) + cr.uniform(-0.40, 0.40), cr.choice(('mount', 'mount', 'face2') if tier == 0 else ('mount', 'face1', 'face2')), foot, z1, cr.uniform(0.42, 0.70), 0.55)
for i in range(13):
    t = math.radians(-172.0 + 164.0 * (i + cr.uniform(-0.2, 0.2)) / 12)
    x, y = -128.0 + 34.0 * math.cos(t), 318.0 + 19.0 * math.sin(t)
    RK.crag(x, y, math.atan2(math.cos(t), -math.sin(t)) + cr.uniform(-0.4, 0.4), cr.choice(('mount', 'face1', 'face2')), 8.0, cr.uniform(24.0, 33.0), cr.uniform(0.55, 0.85), 0.6)
say('the rock: %d scanned cliffs' % RK.n)

# ---------------------------------------------------------------------------------------------------------------------
# below it: the Odeon, the long stoa, the theatre
f = P_ODE
CK.arcade(HM, f.sub(-24.5, 0.0), 9, 49.0 / 9, [(7.6, 'tuscan'), (6.6, 'tuscan')], 7.0, LR.STONE, POROS, HON, parapet=0.0, roof=False, lit=0.6, statues=0.0, steps=3)
T.facade(BM, f.sub(-24.5, 6.0, 14.2), 49.0, -1.0, 5.6, [T.op(49.0 / 9 * (i + 0.5) - 1.35, 49.0 / 9 * (i + 0.5) + 1.35, 0.7, 4.6, 1.35, 0.7, E.HONEY, (3, 3), 0.24) for i in range(9)], 0.36, LR.STONE, POROS, 0.8, HON, 2)
T.boxes(BM, f.sub(-24.5, 6.0, 14.2), [(-0.4, 49.4, -0.5, 0.9, 5.5, 6.1)], 0.36, CK.MARBLE, HON)
E.slab(BM, f, -24.5, 24.5, 6.6, 12.0, 0.0, 19.8, 0.36, LR.STONE, POROS)
for sg in (-1, 1):                                              # its lower wings
    CK.arcade(HM, f.sub(-24.6 - 2 * 5.5 if sg < 0 else 24.6, 1.6), 2, 5.5, [(7.6, 'tuscan'), (6.2, 'tuscan')], 6.0, LR.STONE, POROS, HON, parapet=0.9, ends=(sg < 0, sg > 0), lit=0.6, steps=3)
R_ = 37.0                                                       # the wide round of its seats under a roof of cedar and tiles
n = 30
for i in range(n):
    a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
    g = f.sub(0.0, 11.0, 0.0)
    P = [g.p((R_ + 1.0) * math.cos(a1), (R_ + 1.0) * math.sin(a1), 13.6), g.p((R_ + 1.0) * math.cos(a0), (R_ + 1.0) * math.sin(a0), 13.6), g.p(4.0 * math.cos(a0), 4.0 * math.sin(a0), 23.0), g.p(4.0 * math.cos(a1), 4.0 * math.sin(a1), 23.0)]
    CK.tiles(BM, P, 0.2, 0.36, CK.TERRA[0], 0.9, (0.27, 0.13))
    p, q = g.p(R_ * math.cos(a0), R_ * math.sin(a0)), g.p(R_ * math.cos(a1), R_ * math.sin(a1))
    fr = At(q[0], q[1], f.z, math.atan2(p[1] - q[1], p[0] - q[0]))
    ln = math.hypot(p[0] - q[0], p[1] - q[1])
    T.facade(BM, fr, ln, -2.0, 13.6, [T.op(ln / 2 - 0.9, ln / 2 + 0.9, 8.0, 11.6, 0.9, 0.5, E.HONEY, (2, 2), 0.2)] if i % 2 else [], 0.36, LR.STONE, POROS, 0.6, HON, 1)
BM.add([f.p(-R_ - 0.6, 11.0, 13.6), f.p(R_ + 0.6, 11.0, 13.6), f.p(4.0, 11.0, 23.0), f.p(-4.0, 11.0, 23.0)], [[0, 1, 2, 3]], None, 0.36, kind=LR.STONE, col=POROS, top=0.0)       # the roof's straight front, closed
CK.stoa(HM, P_EUM, 60, 2.55, 5.0, 'doric', 11.4, 9.0, 2, 3, PENT, wall=(LR.PLASTER, CK.S(0.74, 0.42, 0.31)), roof=CK.TERRA[2], fine=False, kd_=True, sink=6.0)
top = CK.cavea(HM, TH, TH_R0, TH_R1, TH_ROWS, TH_UP, -3.0, 183.0, 13, 0.3, PENT)
g = TH.sub(0.0, -10.5, 0.0, 0.0)                                # its stage: two storeys of columns; from here its back is seen
for (x0, w_, h_, s_) in ((-22.0, 44.0, 5.0, 1),):
    CK.stoa(HM, g.sub(-22.0, -11.0, -0.2), 15, 44.0 / 14, 4.6, 'doric', 11.0, 5.0, 1, 2, PENT, wall=(LR.STONE, POROS), roof=CK.TERRA[1], fine=False, kd_=True)
    T.facade(BM, g.sub(-20.0, -5.6), 40.0, -3.0, 9.4, [T.op(a - 0.8, a + 0.8, 6.3, 8.3, 0.0, 0.7, E.HONEY, (2, 1), 0.16) for a in np.arange(3.0, 39.0, 4.25)], 0.3, LR.STONE, POROS, 0.5, PENT, 1)
    E.slab(BM, g, -20.0, 20.0, -5.4, -0.5, -3.0, 9.3, 0.3, LR.STONE, POROS)
    CK.tiles(BM, [g.p(-20.6, -6.2, 9.4), g.p(20.6, -6.2, 9.4), g.p(20.6, -2.9, 10.8), g.p(-20.6, -2.9, 10.8)], 0.16, 0.3, CK.TERRA[1], 0.6, (0.2, 0.1))
for i in range(9):
    a = math.radians(8.0 + 164.0 * i / 8)
    HM.lamp(*TH.p(30.0 * math.cos(a), 30.0 * math.sin(a), 13.5), 'stoa', E.GOLD)
small = AC.sub(4.0, -84.0, 0.0, 0.0)                            # the shrine of the healer on the slope
small.z = ST.z1(small.x, small.y) + 1.0
CK.stoa(HM, small.sub(0.0, 4.0), 13, 2.9, 4.2, 'doric', 11.0, 7.0, 1, 3, PENT, roof=CK.TERRA[3], fine=False, sink=8.0, kd_=True)
CK.temple(HM, small.sub(-13.0, -2.0, 0.4, W_), 4, 2.0, 'doric', 4.4, 10.8, None, 1, (6.0, 8.0, 1.8), 0.9, 3, figures=0, col=PENT, roof=CK.TERRA[4], sink=8.0)
say('the Odeon, the stoa, the theatre')

# ---------------------------------------------------------------------------------------------------------------------
# to the left: Hephaistos on his hill, the Areopagus; to the right: Hadrian's arch, Olympian Zeus
CK.temple(HM, P_HEPH, 6, 2.62, 'doric', 5.9, 11.4, 13, 2, (8.2, 23.4, 3.9), 1.1, 3, field=CK.S(0.27, 0.36, 0.45), figures=4, fig_col=PENT, akro='palm', akro_k=0.85, col=PENT, roof=CK.S(0.72, 0.58, 0.44), ribs=0.62, pitch=0.26, paint=0.5)
CK.temple(HM, P_OLYM, 8, 5.5, 'corinthian', 17.0, 18.6, 20, 2, (23.0, 76.0, 13.0), 2.4, 4, field=CK.S(0.27, 0.36, 0.45), figures=4, fig_col=PENT, akro=LR.GILT, akro_k=1.8, col=PENT, roof=tile, roof_kind=CK.MARBLE, ribs=1.1, pitch=0.27, paint=0.4)
g = P_OLYM.sub(-31.0, -13.0, -2.4)                              # its court's wall with a gate
for i in range(12):
    T.boxes(BM, g, [(-0.0 + 5.2 * i, 5.2 * i + 5.2, 0.0, 0.8, -4.0, 3.4), (5.2 * i - 0.5, 5.2 * i + 0.5, -0.5, 0.9, -4.0, 3.9), (5.2 * i - 0.0, 5.2 * i + 5.2, -0.2, 1.0, 3.4, 3.7)] if i not in (5, 6) else [(5.2 * i - 0.5, 5.2 * i + 0.5, -0.5, 0.9, -4.0, 3.9)], 0.45, LR.STONE, POROS)
CK.temple(HM, g.sub(31.2, -2.2, 0.2), 4, 3.0, 'corinthian', 5.2, 18.0, None, 2, (9.0, 3.0, 4.0), 0.6, 2, figures=0, col=PENT, roof=CK.TERRA[2], lamps=True)
# Hadrian's arch: one way below, a second storey of columns and a little gable over it
at = P_HADR
T.facade(BM, at.sub(-6.7, 0.0), 13.4, -0.5, 8.9, [T.op(6.7 - 3.05, 6.7 + 3.05, 0.0, 6.5, 3.05, open_=True, frame=0.45, sill=False)], 0.5, CK.MARBLE, PENT, 2.4, PENT, 2)
T.facade(BM, at.sub(6.7, 2.4, 0.0, math.pi), 13.4, -0.5, 8.9, [T.op(6.7 - 3.05, 6.7 + 3.05, 0.0, 6.5, 3.05, open_=True, frame=0.45, sill=False)], 0.5, CK.MARBLE, PENT, 2.4, PENT, 1)
for sg in (-1, 1):
    E.slab(BM, at, sg * 6.7 - (0.02 if sg > 0 else 0.0), sg * 6.7 + (0.02 if sg < 0 else 0.0), 0.0, 2.4, -0.5, 8.9, 0.5, CK.MARBLE, PENT)
    CK.pilaster(BM, at.sub(sg * 6.0, 0.0), 1.2, 7.6, 'corinthian', 0.25, PENT, True, 0.5)
    CK.column(BM, at.sub(sg * 4.4, -0.95, 1.2), 0.36, 6.4, 'corinthian', PENT, None, True, 0.5)
    CK.pedestal(BM, at.sub(sg * 4.4, -0.95), 1.2, 1.2, 0.5, None, PENT)
CK.entablature(BM, [at.p(a, d)[:2] for a, d in ((-6.8, -0.1), (6.8, -0.1), (6.8, 2.5), (-6.8, 2.5))], at.z + 7.6, 1.5, 'corinthian', True, 0.5, PENT, 2.6, 0.2)
E.slab(BM, at, -6.8, 6.8, -0.1, 2.5, 9.0, 9.2, 0.5, CK.MARBLE, PENT)
for a in (-6.0, -2.1, 2.1, 6.0):
    CK.column(BM, at.sub(a, 1.2, 9.2), 0.40, 5.6, 'corinthian', PENT, None, True, 0.5)
CK.entablature(BM, [at.p(a, d)[:2] for a, d in ((-6.6, 0.7), (6.6, 0.7), (6.6, 1.7), (-6.6, 1.7))], at.z + 14.8, 1.2, 'corinthian', True, 0.5, PENT, 1.0, 0.2)
CK.pediment(HM, at.sub(0.0, 0.7, 16.0), 5.8, 1.5, 1.2, 0.5, PENT, PENT, 0, 'corinthian', 1.0, akro=None)
say('the temples of the town')

# ---------------------------------------------------------------------------------------------------------------------
# by the harbour: a long stoa of two storeys, the temple of Aphrodite of the fair voyage, statues, an altar
CK.stoa(HM, At(44.0, 124.0, 4.0, math.radians(3.0)), 17, 4.3, 5.6, 'doric', 11.0, 9.0, 2, 3, PENT, wall=(LR.PLASTER, CK.S(0.72, 0.38, 0.28)), roof=CK.TERRA[0], kd_=True, paint=0.6)
ST.keep_off(At(44.0, 124.0, 4.0, 0.05), -3, 73, -3, 12)
q = At(-78.0, 124.0, 4.4, math.radians(24.0))
CK.temple(HM, q, 6, 2.75, 'doric', 6.2, 11.2, 11, 2, (8.6, 20.0, 3.6), 1.3, 3, field=CK.S(0.50, 0.28, 0.21), figures=3, fig_col=PENT, akro='palm', akro_k=0.9, col=PENT, roof=CK.TERRA[2], ribs=0.62, pitch=0.27, paint=0.6)
ST.keep_off(q, -11, 11, -6, 34)
q = At(-22.0, 132.0, ST.z1(-22.0, 132.0), 0.0)                  # the street's gate toward the rock
CK.pedestal(BM, At(0.0, 124.0, ST.z1(0.0, 124.0)), 2.6, 1.6, 0.3, None, PENT, 1.9)
HM.lamp(0.0, 124.0, ST.z1(0.0, 124.0) + 2.0, 'altar', K.FIRE)
for (x, y, h_, p, yw, k_) in ((-31.0, 116.0, 2.6, (1.4, 1.9), 0.3, 1), (31.0, 115.0, 2.6, (1.4, 1.9), -0.3, 6), (-36.0, 131.0, 2.6, (1.4, 1.9), 0.4, 3), (-8.0, 136.0, 2.5, (1.3, 1.7), 0.1, 2), (14.0, 135.0, 2.5, (1.3, 1.7), -0.2, 5), (26.0, 130.0, 2.6, (1.4, 1.9), -0.3, 0), (-46.0, 113.0, 2.6, (1.4, 1.9), 0.3, 4)):
    b_ = rnd.random() < 0.6
    CK.statue(HM, At(x, y, ST.z1(x, y), yw), h_, p, k_, CK.BRONZE if b_ else CK.MARBLE, CK.DARKB if b_ else PENT, PENT)
q = At(36.0, 108.0, ST.z1(36.0, 108.0), -1.9)
CK.pedestal(BM, q, 2.3, 2.6, 0.36, None, PENT, 1.5)
CK.stamp(ST.F, ST.horses.shape(), q.sub(0, 0, 2.6), 3.6, 0.3, CK.DARKB, kind=CK.BRONZE)
CK.crowd(HM, [(0.0, 116.0, 14.0, 16), (-26.0, 122.0, 9.0, 10), (24.0, 121.0, 9.0, 10), (-20.0, 160.0, 5.0, 7), (-20.0, 200.0, 5.0, 6), (60.0, 112.0, 16.0, 13), (100.0, 113.0, 20.0, 12), (-64.0, 110.0, 12.0, 9), (-120.0, 108.0, 16.0, 7), (190.0, 107.0, 25.0, 7)], ST.z1)
r0 = random.Random(5)
for i in range(16):                                             # on the rock and on its stairs
    a, d = r0.uniform(-100.0, 4.0), r0.uniform(-30.0, 26.0)
    q = AC.sub(a, d, 0.0, r0.uniform(-3, 3))
    q.z = ST.z1(q.x, q.y)
    CK.person(HM, q)

# ---------------------------------------------------------------------------------------------------------------------
# the town
tr = random.Random(23)
WALLS = [(LR.PLASTER, CK.S(0.86, 0.80, 0.69), 6), (LR.PLASTER, CK.S(0.82, 0.72, 0.56), 5), (LR.PLASTER, CK.S(0.78, 0.64, 0.48), 3), (LR.PLASTER, CK.S(0.88, 0.85, 0.77), 4), (LR.STONE, CK.S(0.76, 0.68, 0.55), 3), (LR.PLASTER, CK.S(0.72, 0.52, 0.41), 1.0)]
RECT = []
count = 0


def lot(x, y, w, l, floors, yaw, **kw):
    global count
    q = At(x, y, 0.0, yaw)
    cor = [q.p(a, d)[:2] for a, d in ((-w / 2, 0), (w / 2, 0), (w / 2, l), (-w / 2, l), (0, l / 2))]
    if any(not ST.free(a, b, 0.5) for a, b in cor):
        return False
    zz = [ST.z1(a, b) for a, b in cor]
    if max(zz) - min(zz) > 6.5:
        return False
    cx, cy = q.p(0, l / 2)[:2]
    rr = math.hypot(w, l) / 2
    if any((cx - a) ** 2 + (cy - b) ** 2 < ((rr + c) * 0.84) ** 2 for a, b, c in RECT):
        return False
    a, d = loc(AC, cx, cy)
    if poly_dist(ROCK, a, d) < 26.0 or math.hypot((cx + 128.0) / 1.3, (cy - 318.0) / 0.8) < 38.0:
        return False
    RECT.append((cx, cy, rr))
    CK.block(H, At(x, y, max(zz[0], zz[1]) + 0.1, yaw), w, l, floors, sink=8.0, walls=WALLS, fh=2.9, win=(0.75, 1.10), balcony=0.12, awning=0.2, **kw)
    count += 1
    return True


def rows(x0, x1, y0, y1, dy, floors=(1, 2), dens=0.9, turn=0.0, ww=(8.0, 14.0)):
    y = y0
    while y < y1:
        x = x0 + tr.uniform(0, 8)
        while x < x1:
            w = tr.uniform(*ww)
            xx, yy = x + w / 2, y + tr.uniform(-2.0, 2.0)
            if tr.random() < dens and math.hypot(xx, yy) < 710.0:
                az = math.atan2(xx, yy)
                lot(xx, yy, w, tr.uniform(8.0, 12.0), tr.randint(*floors), -az * 0.45 + turn + tr.gauss(0, 0.13), roof=tr.choice(('hip', 'gable', 'gable', 'shed')), detail=1, shops=tr.random() < 0.35)
            x += w + tr.choice((0.4, 0.6, 1.5, 4.0))
        y += dy * tr.uniform(0.9, 1.1)


rows(-620.0, -112.0, 114.0, 250.0, 17.5, (1, 2), 0.90)
rows(-112.0, -32.0, 152.0, 236.0, 17.0, (1, 2), 0.86)
rows(-8.0, 122.0, 142.0, 280.0, 17.0, (1, 2), 0.86)
rows(122.0, 620.0, 116.0, 250.0, 17.5, (1, 2), 0.90)
rows(-620.0, -250.0, 250.0, 460.0, 20.0, (1, 2), 0.62)
rows(260.0, 640.0, 250.0, 480.0, 20.0, (1, 2), 0.72)
rows(-330.0, -90.0, 350.0, 520.0, 21.0, (1, 2), 0.70)
say('the town: %d houses' % count)

# ---------------------------------------------------------------------------------------------------------------------
# trees: olives above all, cypresses, pines
gr = random.Random(19)
if os.environ.get('TREES', '1') == '1':
    for x in np.arange(-620.0, 640.0, 11.0):
        if -52.0 < x < 122.0 or gr.random() < 0.3:
            continue
        ST.tree(gr.choice(('olive', 'olive', 'broad', 'pine', 'cypress')), x + gr.uniform(-2, 2), 110.0 + gr.uniform(-1.5, 2.0), gr.uniform(5.0, 8.0) if abs(x) < 380 else gr.uniform(7, 11))
    for (x, y, k, h_) in ((-100.0, 116.0, 'cypress', 11.0), (-104.0, 121.0, 'cypress', 12.5), (-52.0, 120.0, 'olive', 6.0), (-49.0, 134.0, 'olive', 6.5), (38.0, 122.0, 'olive', 6.0), (122.0, 116.0, 'pine', 14.0), (128.0, 121.0, 'cypress', 12.0), (-10.0, 146.0, 'olive', 6.0), (-31.0, 146.0, 'olive', 6.5),
                          (-31.0, 168.0, 'cypress', 10.0), (-8.5, 172.0, 'cypress', 10.0), (-31.0, 190.0, 'olive', 6.0), (-8.5, 196.0, 'olive', 6.0), (-31.0, 214.0, 'cypress', 11.0), (-8.5, 218.0, 'cypress', 11.0)):
        ST.grove.tree(ST.rnd, k, x, y, ST.z1(x, y) - 0.1, h_)
    for i in range(3400):
        x, y = gr.uniform(-640.0, 640.0), gr.uniform(140.0, 700.0)
        if math.hypot(x, y) > 760.0:
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < (c * 0.72) ** 2 for a, b, c in RECT):
            continue
        a, d = loc(AC, x, y)
        rr = float(poly_dist(ROCK, a, d))
        if rr < 2.0:
            continue
        z = ST.z1(x, y)
        st = max(abs(ST.z1(x + 2.5, y) - z), abs(ST.z1(x, y + 2.5) - z)) / 2.5
        if st > 0.8:
            if gr.random() < 0.30:
                ST.tree('bush', x, y, gr.uniform(1.0, 2.2), z, 0.1, 1.3, 0.0)
        elif rr < 85.0 and d < 30.0:                            # the slope under the rock: scrub, olives, a few pines and cypresses
            if gr.random() < 0.75:
                k = gr.choices(('bush', 'olive', 'cypress', 'pine'), (5, 3, 1.6, 0.25))[0]
                ST.tree(k, x, y, dict(pine=gr.uniform(9, 14), cypress=gr.uniform(8, 12), olive=gr.uniform(4.0, 6.0), bush=gr.uniform(1.2, 2.6))[k], z)
        elif gr.random() < 0.62:
            k = gr.choices(('olive', 'cypress', 'pine', 'broad', 'bush'), (5, 2.4, 0.7, 1.4, 2))[0]
            ST.tree(k, x, y, dict(pine=gr.uniform(11, 16), cypress=gr.uniform(9, 14), olive=gr.uniform(4.5, 7), broad=gr.uniform(6, 9), bush=gr.uniform(1.4, 2.6))[k], z)
    for i in range(1500):                                       # groves on the plain and the feet of the hills
        a, r_ = math.radians(gr.uniform(-82.0, 82.0)), 790.0 + 2000.0 * gr.random() ** 1.5
        x, y = r_ * math.sin(a), r_ * math.cos(a)
        ST.grove.tree(ST.rnd, gr.choice(('olive', 'broad', 'pine', 'olive', 'cypress')), x, y, float(far_h(np.array(x), np.array(y))) - 0.5, gr.uniform(8.0, 15.0), 0.03, 1.4)
say('the trees')

# ---------------------------------------------------------------------------------------------------------------------
# ships
CK.galley(HM, -47.0, 88.0, math.radians(172.0), 35.0, True)
CK.galley(HM, 62.0, 90.0, math.radians(5.0), 35.0, False, band=CK.S(0.26, 0.36, 0.42))
CK.merchantman(HM, 104.0, 88.5, math.radians(176.0), 25.0, 'furled', brace=0.25)
CK.merchantman(HM, -108.0, 86.0, math.radians(-8.0), 24.0, 'set', brace=0.5, stripes=[CK.S(0.86, 0.80, 0.68), CK.S(0.86, 0.80, 0.68), CK.S(0.60, 0.30, 0.22)])
CK.merchantman(HM, -205.0, 90.0, math.radians(6.0), 26.0, 'furled', brace=0.2)
CK.merchantman(HM, 196.0, 91.0, math.radians(172.0), 27.0, 'furled', brace=0.3)
CK.galley(HM, 285.0, 92.0, math.radians(4.0), 33.0, False)
for (x, y, ln, yw) in ((-27.0, 95.0, 6.5, 0.1), (22.0, 94.0, 7.0, -0.2), (30.0, 96.5, 6.0, 0.05), (138.0, 95.5, 7.0, 0.0), (-150.0, 96.0, 7.0, 0.05), (240.0, 96.0, 7.0, 0.0)):
    T.boat(HM, x, y, 0.02, ln, yw)
ST.finish()
