"""land_pharos.py: Alexandria and its lighthouse, from the water of the Great Harbour (26 December 2026), for the page head of the Guide in Phaistos and,
later, in place of the first Alexandria of the Quiet Screen (land_ancient.py), whose houses were plain blocks.

The view looks down the harbour toward the mole, as it may have been about the time of the Roman emperors: on the right the island with the great lighthouse in
its court, its fire burning; far off in the middle the mole of seven stades with its arches; down the left bank the quays: the palaces on their point with
gardens, the Library and the Museum, the temple of the Caesars with its two obelisks, warehouses, the hill of Pan with its winding way, the
stepped tomb of Alexander, the temple of Serapis on its height. Little of this city is left: the places follow the ancient descriptions in broad lines and are
drawn closer together; the shapes are imagined. Every shape is made here."""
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
import land_crag as C
from classic_scene import S, say, loc, poly_dist
from elven_kit import At

ST = CS.Stage('pharos', seed=331, sun=(236.0, 32.0, (1.0, 0.87, 0.69)), moon=(150.0, 34.0))
H, HM, rnd = ST.H, ST.HM, ST.rnd
B, BM = H.B, HM.B
nz = L.Noise(19)
PALE, TRAV, HON = CK.PALE, CK.TRAV, CK.HONEY_M
SAND_S = CK.S(0.82, 0.73, 0.57)                                # the yellow limestone of the coast
GRAN = (0.80, 0.55, 0.47)                                      # red granite, for columns
QZ = 2.0

# the shore, as the eye sees it from left to right: near on the left, going away into the harbour
SHORE = [(-700, 190), (-520, 140), (-400, 112), (-300, 100), (-205, 103), (-132, 128), (-101, 168), (-90, 226), (-66, 300), (-44, 390), (-26, 490), (-8, 600), (4, 712)]
MAIN = SHORE + [(-20, 800), (-60, 1100), (-900, 1100), (-900, 260)]
ISLE = [(70, 470), (100, 455), (170, 455), (214, 476), (262, 500), (330, 505), (420, 482), (520, 452), (600, 440), (690, 452), (720, 520), (640, 590), (520, 625), (400, 650), (300, 668), (215, 655), (140, 610), (84, 560)]
MOLE = [(290, 285), (360, 262), (470, 244), (620, 236), (640, 262), (480, 270), (372, 288), (300, 306)]
P_PH = At(136.0, 528.0, 9.0, math.radians(-12.0))


def land(X, Y):
    w = 2.0 * (nz.fbm(X / 90.0 + 1.0, Y / 90.0 + 4.0, 4) - 0.5)
    f = 2.0 * (nz.fbm(X / 14.0 + 9.0, Y / 14.0, 4) - 0.5)
    d = -poly_dist(MAIN, X, Y)
    z = np.where(d > 0.0, QZ + 1.2 * S(12.0, 40.0, d) + 6.0 * S(40.0, 260.0, d) + 1.6 * w * S(40.0, 90.0, d), -4.0)
    # the hill of Pan: a cone, a way winding round it
    r = np.hypot(X + 296.0, Y - 412.0)
    a = np.arctan2(Y - 412.0, X + 296.0)
    t = np.clip(1.0 - (r - 7.0) / 43.0, 0.0, 1.0)
    turn = np.mod(t * 3.2 - a / (2 * math.pi), 1.0)
    cone = 38.0 * (t + 0.055 * (S(0.0, 0.55, turn) - S(0.55, 1.0, turn)) * (t > 0) * (t < 1)) + 0.8 * f
    z = np.where(r < 52.0, np.maximum(z, 6.0 + cone), z)
    # the height of Serapis
    m = np.hypot((X + 205.0) / 1.5, (Y - 660.0)) + 8.0 * w
    z = z + S(110.0, 46.0, m) * np.maximum(30.0 - z, 0.0) * (d > 0)
    # the island: low rock and sand; the breakwater
    e = -poly_dist(ISLE, X, Y) + 5.0 * f
    z = np.where(e > -4.0, np.maximum(z, -1.5 + 6.5 * S(-4.0, 9.0, e) + 3.0 * S(9.0, 60.0, e) + 1.2 * f), z)
    e = -poly_dist(MOLE, X, Y) + 3.0 * f
    z = np.where(e > -4.0, np.maximum(z, -1.5 + 4.6 * S(-4.0, 5.0, e) + 0.8 * f), z)
    return z


# where the great buildings stand -------------------------------------------------------------------------------------
P_CAES = At(-122.0, 236.0, 8.6, math.radians(46.0))            # it looks down the harbour, to the right and to the eye
P_LIB = At(-262.0, 176.0, 7.0, math.radians(30.0))
P_PAL = At(-392.0, 168.0, 7.0, math.radians(34.0))
P_SEMA = At(-262.0, 296.0, 9.0, math.radians(38.0))
P_SER = At(-178.0, 618.0, 37.0, math.radians(18.0))
P_EMP = At(-128.0, 320.0, 3.6, math.radians(71.0))
for at, a0, a1, d0, d1, z, m in ((P_CAES, -24, 24, -34, 50, 3.4, 6), (P_LIB, -44, 44, -16, 64, 4.4, 8), (P_PAL, -60, 52, -16, 56, 4.2, 8), (P_SEMA, -19, 19, -19, 19, 6.0, 7), (P_SER, -36, 36, -34, 62, 29.0, 10), (P_PH, -52, 52, -52, 52, 7.0, 6)):
    ST.pad(at, a0, a1, d0, d1, z, m)
    ST.keep_off(at, a0, a1, d0, d1, 1.5)
ST.keep_off(At(-296.0, 412.0, 0, 0), -54, 54, -54, 54, 0)
# open gardens between the water and the Library, the palaces, the tomb
ST.keep_off(P_LIB, -46, 46, -80, 0, 0)
ST.keep_off(P_PAL, -62, 54, -70, 0, 0)
ST.keep_off(P_SEMA, -24, 24, -60, 0, 0)
g = ST.flat(land)
z_flat = g


def with_water(X, Y):                                          # the pads never lift the sea bed
    return np.where(land(X, Y) < 0.2, np.minimum(z_flat(X, Y), land(X, Y)), z_flat(X, Y))


ST.z = with_water


def paved(X, Y):
    d = -poly_dist(MAIN, X, Y)
    q = S(0.0, 1.0, d) * S(26.0, 20.0, d)
    r = np.hypot(X + 296.0, Y - 412.0)
    a = np.arctan2(Y - 412.0, X + 296.0)
    t = np.clip(1.0 - (r - 7.0) / 43.0, 0.0, 1.0)
    turn = np.mod(t * 3.2 - a / (2 * math.pi), 1.0)
    way = np.where((r < 51.0) & (t > 0.02), S(0.40, 0.55, turn) * S(1.0, 0.85, turn), 0.0)
    for (at, a0, a1, d0, d1) in ((P_CAES, -24, 24, -60, 4), (P_LIB, -40, 40, -14, 2)):
        u, v = loc(at, X, Y)
        q = np.maximum(q, S(a0 - 2, a0, u) * S(a1 + 2, a1, u) * S(d0 - 2, d0, v) * S(d1 + 2, d1, v))
    return np.clip(np.maximum(q, way), 0.0, 1.0)


M_LAND = LR.ground('egypt', (0.44, 0.345, 0.215), soil=('dry_ground_01',), rock=('rock_face',), rock_col=(0.46, 0.38, 0.27), grass=('forest_ground_04',), grass_col=(0.150, 0.150, 0.062), grass_share=0.42, slope=(0.58, 0.82), rock_scale=6.0, macro=0.28,
                   blend=('paved', (0.52, 0.44, 0.325), ('stone_pavers',)), slabs=(2.0, 1.1, 0.16), relief=(4.0, 0.4), rock_var=(20.0, 0.26, 0.34))
M_FAR = LR.ground('desert', (0.46, 0.37, 0.25), soil=('dry_ground_01',), rock=None, grass=('forest_ground_04',), grass_col=(0.15, 0.15, 0.07), grass_share=0.50, macro=0.25)
step = 2.4 if ST.mode != 'look' else 3.6
ST.ground('land', -760.0, 40.0, 92.0, 1100.0, step, M_LAND, dict(paved=paved), cut=lambda X, Y: poly_dist(MAIN, X, Y) < -0.6)
ST.ground('isle', 56.0, 740.0, 430.0, 690.0, step * 0.8, M_LAND, dict(paved=paved), cut=lambda X, Y: poly_dist(ISLE, X, Y) < 9.0)
ST.ground('mole', 270.0, 660.0, 226.0, 316.0, step * 0.7, M_LAND, dict(paved=paved), cut=lambda X, Y: poly_dist(MOLE, X, Y) < 7.0)


def far_h(X, Y):
    n = nz.fbm(X / 900.0, Y / 900.0 + 5.0, 5)
    a = np.degrees(np.arctan2(X, Y))
    return -3.0 + (6.0 + 26.0 * n * S(1100.0, 3600.0, np.hypot(X, Y))) * S(27.0, 17.0, a)           # low land west and south; the open sea beyond the island


L.polar_terrain('far', -math.radians(84.0), math.radians(30.0), 460, 1080.0, 9000.0, 90, far_h, M_FAR, rpow=1.8)
say('the land')

# ---------------------------------------------------------------------------------------------------------------------
# the quays
CK.quay(HM, SHORE, QZ + 0.12, 0.0, 0.2, SAND_S, 0.62)
sg = [(math.hypot(q[0] - p[0], q[1] - p[1]), p, q) for p, q in zip(SHORE[:-1], SHORE[1:])]
for (ln, p, q) in sg[2:]:                                       # lamps, stairs to the water
    f = At(p[0], p[1], QZ + 0.1, math.atan2(q[1] - p[1], q[0] - p[0]))
    for i in range(max(1, int(ln / 24.0))):
        CK.lampstand(HM, f.sub(ln * (i + 0.5) / max(1, int(ln / 24.0)), 2.0), 3.6)
ln, p, q = sg[5]
f = At(p[0], p[1], 0.0, math.atan2(q[1] - p[1], q[0] - p[0]))
CK.stairs(BM, f.sub(ln / 2, 0.6, -0.55), 24.0, QZ + 0.62, 13, 0.40, 0.22, CK.MARBLE, HON, 1.8, QZ + 0.62)

# the mole of seven stades, two bridges in it
CK.causeway(HM, [(-6.0, 716.0), (70.0, 724.0), (150.0, 716.0), (232.0, 668.0)], 14.0, 5.2, [(0.10, 0.30, 5), (0.70, 0.90, 5)], SAND_S)

# ---------------------------------------------------------------------------------------------------------------------
# the lighthouse: its court on a high platform, stoas round it, two colossal figures before its foot
c = P_PH
CK.mould(BM, [c.p(a, d)[:2] for a, d in ((-46, -46), (46, -46), (46, 46), (-46, 46))], [(1.6, -9.0), (0.5, -1.6), (0.9, -1.3), (0.9, -0.4), (0.0, 0.0), (-1.0, 0.0)], True, c.z, 0.3, CK.MARBLE, SAND_S)
E.slab(BM, c, -46.0, 46.0, -46.0, 46.0, -0.4, 0.0, 0.3, CK.PAVE, TRAV)
for (k, gate) in ((0, True), (1, False), (2, False), (3, False)):
    g = c.sub(0, 0, 0, k * math.pi / 2).sub(-44.0, -44.0)
    if g.faces_eye(-0.4):
        n = 26
        for a0, a1 in (((6.0, 36.0), (52.0, 82.0)) if gate else ((6.0, 82.0),)):
            T.facade(BM, g.sub(a0, 0.0), a1 - a0, -0.5, 7.6, [T.op(a - 0.5, a + 0.5, 3.4, 5.4, 0.5, 0.6 if rnd.random() < 0.6 else 0.0, E.GOLD, (1, 1), 0.2) for a in np.arange(3.0, a1 - a0 - 1.5, 5.0)], 0.32, CK.MARBLE, SAND_S, 0.6, PALE, 1)
            T.boxes(BM, g.sub(a0, 0.0), [(0.0, a1 - a0, -0.35, 1.0, 7.4, 8.0), (0.0, a1 - a0, 0.0, 0.5, 8.0, 8.9)], 0.32, CK.MARBLE, PALE)
        if gate:
            CK.temple(HM, g.sub(44.0, -3.2, 0.2), 4, 3.5, 'corinthian', 7.4, 18.0, None, 2, (14.0, 4.0, 5.0), 0.8, 3, figures=2, col=PALE, field=CK.S(0.27, 0.36, 0.45), roof=CK.TERRA[2], sink=4.0)
for sx in (-1, 1):                                              # the court's corner towers
    for sy in (-1, 1):
        q = c.sub(sx * 41.0, sy * 41.0)
        g = q.sub(-6.0, -6.0)
        for k in range(4):
            g = q.sub(0, 0, 0, k * math.pi / 2).sub(-6.0, -6.0)
            T.facade(BM, g, 12.0, -6.0, 14.0, [T.op(a - 0.6, a + 0.6, z, z + 2.2, 0.6, 0.7, E.GOLD, (1, 1), 0.2) for a in (3.0, 6.0, 9.0) for z in (4.0, 9.4)], 0.34, CK.MARBLE, SAND_S, 0.6, PALE, 1)
        CK.entablature(BM, [q.p(a, d)[:2] for a, d in ((-6, -6), (6, -6), (6, 6), (-6, 6))], q.z + 14.0, 1.6, 'doric', True, 0.34, PALE, 1.0, 0.0, 1)
        E.slab(BM, q, -6.4, 6.4, -6.4, 6.4, 15.4, 15.7, 0.34, CK.MARBLE, PALE)
        T.boxes(BM, q, [(a - 0.55, a + 0.55, -6.3, -5.6, 15.7, 16.9) for a in np.arange(-5.5, 6.0, 2.2)] + [(-6.3, -5.6, a - 0.55, a + 0.55, 15.7, 16.9) for a in np.arange(-5.5, 6.0, 2.2)] + [(5.6, 6.3, a - 0.55, a + 0.55, 15.7, 16.9) for a in np.arange(-5.5, 6.0, 2.2)], 0.34, CK.MARBLE, PALE)
hl = CK.lighthouse(HM, c.sub(0, 0, 0.0), CK.S(0.90, 0.85, 0.75))
for sx in (-1, 1):
    CK.statue(HM, c.sub(sx * 9.5, -21.5), 11.5, (4.6, 3.0), 1 if sx < 0 else 5, CK.MARBLE, GRAN, PALE)
CK.stairs(BM, c.sub(0.0, -46.4, -6.6), 12.0, 6.6, 26, 0.42, 0.3, CK.MARBLE, PALE, 1.4, 6.6)
CK.quay(HM, [c.p(-26.0, -60.0)[:2], c.p(26.0, -60.0)[:2]], QZ + 0.2, 0.0, 0.2, SAND_S, 0.62)
E.slab(BM, c, -26.0, 26.0, -59.6, -46.0, -12.0, -6.6, 0.2, CK.PAVE, TRAV)
say('the lighthouse: %.0f m' % hl)
# the temple of Isis on the island, its palms and houses follow with the town
CK.temple(HM, At(318.0, 540.0, 10.4, math.radians(-22.0)), 6, 3.2, 'corinthian', 9.0, 18.4, None, 3, (16.0, 18.0, 8.4), 3.0, stair=(13.0, 1.4), shaft=GRAN, flutes=0, figures=3, field=CK.S(0.50, 0.28, 0.21), akro=LR.GILT, akro_k=0.9, col=PALE, roof=CK.TERRA[0])
ST.keep_off(At(318.0, 540.0, 0, math.radians(-22.0)), -14, 14, -12, 32, 0)
# the breakwater's end: a small tower with its light
q = At(303.0, 292.0, 3.0, math.radians(-40.0))
for k in range(4):
    T.facade(BM, q.sub(0, 0, 0, k * math.pi / 2).sub(-3.2, -3.2), 6.4, -3.0, 9.5, [T.op(2.6, 3.8, z, z + 1.8, 0.6, 0.7, E.GOLD, (1, 1), 0.2) for z in (1.2, 5.6)], 0.3, CK.MARBLE, SAND_S, 0.5, PALE, 1)
CK.entablature(BM, [q.p(a, d)[:2] for a, d in ((-3.2, -3.2), (3.2, -3.2), (3.2, 3.2), (-3.2, 3.2))], q.z + 9.5, 1.0, 'doric', True, 0.3, PALE, 0.8, 0.0, 1)
E.slab(BM, q, -3.4, 3.4, -3.4, 3.4, 10.3, 10.5, 0.3, CK.MARBLE, PALE)
CK.brazier(HM, q.sub(0, 0, 10.5), 1.8, 2.2, 'fire')
say('the island')

# ---------------------------------------------------------------------------------------------------------------------
# the temple of the Caesars and its obelisks
CK.temple(HM, P_CAES, 8, 3.9, 'corinthian', 14.2, 19.0, None, 3, (24.0, 24.0, 10.4), 5.0, stair=(24.0, 2.2), field=CK.S(0.27, 0.36, 0.45), figures=4, akro=LR.GILT, akro_k=1.4, col=PALE, roof=CK.TERRA[2], paint=0.5, wide=5.0, frieze='CAESARI EMBATERIO')
for sx in (-1, 1):
    CK.obelisk(BM, P_CAES.sub(sx * 15.0, -26.0, -5.0), 21.0, 2.5, seed=3 + sx)
for (a, d, k_, m_) in ((-8.0, -20.0, 1, 1), (8.0, -20.0, 4, 0), (-20.0, -14.0, 6, 0), (20.0, -14.0, 3, 1)):
    CK.statue(HM, P_CAES.sub(a, d, -5.0), 3.0, (1.6, 2.2), k_, CK.BRONZE if m_ else CK.MARBLE, CK.DARKB if m_ else PALE)
# the Library and the Museum: a wide columned front, a high hall with its windows behind, wings, a garden before them with a basin
L_ = P_LIB
CK.temple(HM, L_, 10, 4.1, 'ionic', 10.4, 17.6, None, 3, (52.0, 26.0, 11.8), 2.6, stair=(34.0, 2.0), field=CK.S(0.50, 0.28, 0.21), figures=5, akro='palm', akro_k=1.3, col=PALE, roof=CK.TERRA[0], paint=0.6, wide=4.9)
CK.clerestory(HM, L_.sub(0.0, 40.0, 0.0), 26.0, 26.0, 17.0, 0.40, CK.MARBLE, PALE, CK.TERRA[2], lit=0.85, sink=4.0)
for sx in (-1, 1):
    CK.stoa(HM, L_.sub(-38.5 if sx < 0 else 27.5, 9.0, -1.4), 4, 3.7, 6.4, 'ionic', 16.5, 8.0, 2, 3, PALE, wall=(LR.PLASTER, CK.S(0.72, 0.42, 0.31)), roof=CK.TERRA[1], kd_=True)
    CK.statue(HM, L_.sub(sx * 21.5, -6.0, -2.6), 3.2, (1.7, 2.2), 2 if sx < 0 else 5, CK.BRONZE)
# the palaces on their point: a terrace on arches over the water, porticoes one above another
p_ = P_PAL
CK.arcade(HM, p_.sub(-54.0, -6.0, -2.6), 17, 6.0, [(6.4, 'tuscan')], 7.0, CK.MARBLE, SAND_S, PALE, parapet=1.1, statues=0.35, lit=0.6)
E.slab(BM, p_, -54.0, 48.0, 1.0, 40.0, -5.0, 3.7, 0.3, CK.MARBLE, SAND_S)
CK.stoa(HM, p_.sub(-46.0, 10.0, 3.9), 24, 3.7, 6.8, 'corinthian', 17.5, 8.0, 2, 3, PALE, wall=(LR.PLASTER, CK.S(0.70, 0.38, 0.28)), roof=CK.TERRA[2], kd_=True)
CK.temple(HM, p_.sub(-3.0, 6.4, 4.2), 6, 4.0, 'corinthian', 9.6, 18.0, None, 1, (22.0, 24.0, 4.0), 0.4, 1, field=CK.S(0.27, 0.36, 0.45), figures=3, akro=LR.GILT, akro_k=1.2, col=PALE, roof=CK.TERRA[2], gilt_caps=True, shaft=GRAN, flutes=0)
CK.clerestory(HM, p_.sub(-3.0, 24.0, 4.0), 24.0, 24.0, 18.0, 0.40, CK.MARBLE, PALE, CK.TERRA[0], lit=0.85, sink=4.0)
# the tomb of Alexander: a high base, a ring of columns, a stepped pyramid, the king in gold
t = P_SEMA
CK.mould(BM, [t.p(a, d)[:2] for a, d in ((-13, -13), (13, -13), (13, 13), (-13, 13))], [(1.6, -6.0), (1.6, 0.8), (0.8, 1.6), (0.0, 1.9), (0.0, 13.0), (0.5, 13.3), (1.1, 14.2), (0.0, 14.4), (-3.0, 14.4)], True, t.z, 0.5, CK.MARBLE, PALE)
for k in range(4):
    g = t.sub(0, 0, 0, k * math.pi / 2)
    if g.faces_eye(0.0):
        CK.relief(HM, g.sub(-10.5, -13.05, 5.0), 21.0, 5.0, 2, bid=0.5)
        if k == 0:
            T.boxes(BM, g, [(-1.8, 1.8, -13.2, -12.9, 0.0, 4.6)], 0.5, CK.BRONZE, CK.DARKB)
cs = [(-10.5 + 3.5 * i, -10.5) for i in range(7)] + [(10.5, -10.5 + 3.5 * i) for i in range(1, 7)] + [(-10.5 + 3.5 * i, 10.5) for i in range(6)] + [(-10.5, -10.5 + 3.5 * i) for i in range(1, 6)]
for (a, d) in cs:
    CK.column(BM, t.sub(a, d, 14.4), 0.50, 9.4, 'ionic', PALE, None, True, 0.5)
E.slab(BM, t, -7.4, 7.4, -7.4, 7.4, 14.4, 23.8, 0.5, CK.MARBLE, CK.S(0.80, 0.70, 0.55))
CK.entablature(BM, [t.p(a, d)[:2] for a, d in ((-11, -11), (11, -11), (11, 11), (-11, 11))], t.z + 23.8, 2.0, 'ionic', True, 0.5, PALE, 1.0, 0.5)
T.boxes(BM, t, [(-11.0 + 0.62 * i, 11.0 - 0.62 * i, -11.0 + 0.62 * i, 11.0 - 0.62 * i, 25.6 + 0.62 * i, 26.3 + 0.62 * i) for i in range(15)], 0.5, CK.MARBLE, PALE)
CK.statue(HM, t.sub(0.0, 0.0, 35.4), 5.4, (2.6, 1.4), 3, LR.GILT)
for (a, d) in ((-6.0, -8.9), (0.0, -8.9), (6.0, -8.9), (8.9, -5.0), (8.9, 3.0)):
    HM.lamp(*t.p(a, d, 17.0), 'porch', E.GOLD)
# Serapis on his height, the great column beside him
CK.temple(HM, P_SER, 6, 4.6, 'corinthian', 14.6, 18.6, 11, 2, (15.0, 30.0, 8.0), 6.0, stair=(18.0, 2.4), field=CK.S(0.50, 0.28, 0.21), figures=4, akro=LR.GILT, akro_k=1.6, col=PALE, roof=CK.TERRA[0])
q = P_SER.sub(0.0, 0.0, -8.0)
CK.mould(BM, [q.p(a, d)[:2] for a, d in ((-34, -30), (34, -30), (34, 60), (-34, 60))], [(1.8, -10.0), (0.6, -0.6), (1.0, -0.2), (0.0, 0.0), (-1.0, 0.0)], True, q.z, 0.4, CK.MARBLE, SAND_S)
CK.stoa(HM, q.sub(-32.0, -27.0, 0.4), 6, 3.6, 5.6, 'corinthian', 17.0, 6.0, 1, 2, PALE, roof=CK.TERRA[3], kd_=True, fine=False)
CK.stoa(HM, q.sub(14.0, -27.0, 0.4), 6, 3.6, 5.6, 'corinthian', 17.0, 6.0, 1, 2, PALE, roof=CK.TERRA[3], kd_=True, fine=False)
q = P_SER.sub(46.0, -10.0, 0.0)
q.z = ST.z1(q.x, q.y)
CK.pedestal(BM, q, 5.0, 6.0, 0.3, None, PALE)
CK.column(BM, q.sub(0, 0, 6.0), 1.45, 23.0, 'corinthian', PALE, 0, True, 0.3, GRAN)
CK.statue(HM, q.sub(0, 0, 29.0), 4.6, None, 1, LR.GILT)
# Pan's shrine on his hill
CK.monopteros(HM, At(-296.0, 412.0, 45.0, 0.0), 10, 4.2, 6.2, 'ionic', PALE, CK.TERRA[2], 0.4, 6)
# Antony's retreat at the end of its own small mole
CK.causeway(HM, [(-98.0, 190.0), (-60.0, 186.0)], 6.0, 2.6, [], SAND_S)
q = At(-50.0, 190.0, 3.2, 0.0)
BM.cur.update(kind=CK.MARBLE, col=SAND_S, open=None)
K.lathe(BM, q.x, q.y, [(13.0, -3.0), (12.6, 1.9), (13.1, 2.0), (13.1, 2.5), (0.5, 2.6)], seg=44, bid=0.3)
CK.monopteros(HM, q, 10, 5.0, 6.4, 'corinthian', PALE, CK.TERRA[0], 0.35, 5)
for a in (-2.6, -1.9, -1.2, -0.5):
    CK.lampstand(HM, At(q.x + 11.6 * math.cos(a), q.y + 11.6 * math.sin(a), 2.6), 3.0)
ST.keep_off(q, -14, 14, -14, 14, 0)
say('the great buildings')

# the merchants' quays: long halls of arches one after another down the bank
for (i, (ln, p, q)) in enumerate(sg):
    if i < 7:
        continue
    f = At(p[0], p[1], 3.2, math.atan2(q[1] - p[1], q[0] - p[0]))
    g = f.sub(8.0, 24.0)
    n = int((ln - 14.0) / 6.2)
    if i % 2:
        CK.arcade(HM, g, n, 6.2, [(6.6, 'tuscan'), (5.4, 'tuscan')], 6.0, LR.PLASTER, CK.S(0.84, 0.74, 0.56), PALE, parapet=0.9, lit=0.6, fine=False, steps=2)
        E.slab(BM, g, 0.0, n * 6.2, 6.0, 18.0, -2.0, 11.6, 0.3, LR.PLASTER, CK.S(0.80, 0.70, 0.53))
    else:
        CK.stoa(HM, g, int((ln - 14.0) / 3.9), 3.9, 5.6, 'doric', 11.0, 8.0, 2, 2, PALE, wall=(LR.PLASTER, CK.S(0.72, 0.42, 0.31)), roof=CK.TERRA[i % 5], kd_=True, fine=False)
    ST.keep_off(g, -3, ln - 8, -26, 20, 0)
say('the quays')

# ---------------------------------------------------------------------------------------------------------------------
# the town: Greek roofs and Egyptian terraces side by side
tr = random.Random(37)
WALLS = [(LR.PLASTER, CK.S(0.88, 0.83, 0.72), 6), (LR.PLASTER, CK.S(0.85, 0.75, 0.57), 5), (LR.PLASTER, CK.S(0.80, 0.67, 0.49), 3), (LR.PLASTER, CK.S(0.90, 0.87, 0.80), 5), (LR.STONE, CK.S(0.82, 0.73, 0.57), 4), (LR.PLASTER, CK.S(0.72, 0.52, 0.41), 0.8)]
RECT = []
count = 0


def lot(x, y, w, l, floors, yaw, **kw):
    global count
    q = At(x, y, 0.0, yaw)
    cor = [q.p(a, d)[:2] for a, d in ((-w / 2, 0), (w / 2, 0), (w / 2, l), (-w / 2, l), (0, l / 2))]
    if any(not ST.free(a, b, 0.5) for a, b in cor):
        return False
    zz = [ST.z1(a, b) for a, b in cor]
    if max(zz) - min(zz) > 6.0 or min(zz) < 1.6:
        return False
    cx, cy = q.p(0, l / 2)[:2]
    rr = math.hypot(w, l) / 2
    if any((cx - a) ** 2 + (cy - b) ** 2 < ((rr + c) * 0.84) ** 2 for a, b, c in RECT):
        return False
    RECT.append((cx, cy, rr))
    CK.block(H, At(x, y, max(zz[0], zz[1]) + 0.1, yaw), w, l, floors, sink=8.0, walls=WALLS, fh=3.0, win=(0.75, 1.15), balcony=0.15, awning=0.3, **kw)
    count += 1
    return True


SD = lambda x, y: float(-poly_dist(MAIN, np.array(float(x)), np.array(float(y))))
yy = 128.0
while yy < 1000.0:
    xx = -720.0 + tr.uniform(0, 8)
    while xx < 0.0:
        w = tr.uniform(8.0, 14.0)
        d = SD(xx, yy)
        if d > (13.0 if yy > 150 else 11.0) and tr.random() < 0.90 and not (yy < 210.0 and xx > -350.0 and tr.random() < 0.55):
            far = math.hypot(xx, yy) > 560.0
            lot(xx + w / 2, yy + tr.uniform(-2, 2), w, tr.uniform(8.0, 12.0), tr.randint(1, 3 if d > 60 else 2), 0.5 + tr.gauss(0, 0.06), roof=tr.choice(('flat', 'flat', 'hip', 'gable', 'shed')), detail=0 if far else 1, shops=tr.random() < 0.35)
        xx += w + tr.choice((0.4, 0.6, 1.2, 3.0))
    yy += 17.0 * tr.uniform(0.9, 1.1)
for (x0, x1, y0, y1) in ((200.0, 300.0, 505.0, 620.0), (350.0, 690.0, 470.0, 590.0)):       # the fishermen's town on the island
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            w = tr.uniform(7.0, 11.0)
            if float(-poly_dist(ISLE, np.array(x), np.array(y))) > 16.0 and tr.random() < 0.7:
                lot(x, y, w, tr.uniform(7.0, 10.0), tr.randint(1, 2), -0.35 + tr.gauss(0, 0.1), roof=tr.choice(('flat', 'flat', 'gable', 'shed')), detail=1, shops=False)
            x += w + tr.choice((0.6, 1.5, 6.0))
        y += 17.0
say('the town: %d houses' % count)

# ---------------------------------------------------------------------------------------------------------------------
# palms, gardens, trees
gr = random.Random(29)
PM = LR.Palms(ST.sc, 9)
palm = lambda x, y, h_, z=None: PM.palm(ST.rnd, x, y, (ST.z1(x, y) if z is None else z) - 0.1, h_)
n_p = 0
if os.environ.get('TREES', '1') == '1':
    for (ln, p, q) in sg:                                       # along the quays
        for i in range(int(ln / 13.0)):
            if gr.random() < 0.30:
                continue
            t_ = (i + gr.uniform(0.2, 0.8)) / int(ln / 13.0)
            f = At(p[0], p[1], 0.0, math.atan2(q[1] - p[1], q[0] - p[0]))
            x, y, _ = f.p(ln * t_, gr.uniform(10.0, 13.5))
            if ST.free(x, y, 0.5) or True:
                palm(x, y, gr.uniform(9.0, 14.5))
                n_p += 1
    for i in range(80):                                         # the gardens of the Museum and of the palaces
        at = gr.choice((P_LIB, P_LIB, P_PAL))
        a, d = gr.uniform(-46.0, 46.0), gr.uniform(-34.0, -13.0)
        x, y, _ = at.p(a, d)
        if SD(x, y) < 9.0 or abs(a) < 7.0:
            continue
        k = gr.choice(('palm', 'palm', 'cypress', 'broad', 'olive', 'bush', 'small'))
        if k == 'palm':
            palm(x, y, gr.uniform(8.0, 13.0))
            n_p += 1
        else:
            ST.grove.tree(ST.rnd, k, x, y, ST.z1(x, y) - 0.1, dict(cypress=gr.uniform(8, 12), broad=gr.uniform(5, 8), olive=gr.uniform(4, 6), bush=gr.uniform(1.4, 2.6), small=gr.uniform(4, 6))[k])
    for i in range(150):                                        # on the hill of Pan
        a, r_ = gr.uniform(-math.pi, math.pi), gr.uniform(10.0, 50.0)
        x, y = -296.0 + r_ * math.cos(a), 412.0 + r_ * math.sin(a)
        ST.grove.tree(ST.rnd, gr.choice(('bush', 'bush', 'cypress', 'small', 'olive')), x, y, ST.z1(x, y) - 0.2, gr.uniform(1.6, 6.5))
    for i in range(1300):
        x, y = gr.uniform(-720.0, 0.0), gr.uniform(120.0, 1000.0)
        if SD(x, y) < 14.0 or not ST.free(x, y, 1.0) or any((x - a) ** 2 + (y - b) ** 2 < (c_ * 0.75) ** 2 for a, b, c_ in RECT):
            continue
        k = gr.choice(('palm', 'palm', 'palm', 'broad', 'olive', 'cypress', 'bush'))
        if k == 'palm':
            palm(x, y, gr.uniform(9.0, 16.0))
            n_p += 1
        else:
            ST.grove.tree(ST.rnd, k, x, y, ST.z1(x, y) - 0.1, dict(cypress=gr.uniform(9, 13), broad=gr.uniform(6, 9), olive=gr.uniform(4.5, 7), bush=gr.uniform(1.4, 2.6))[k])
    for i in range(170):                                        # the island and the breakwater
        if i < 140:
            x, y = gr.uniform(75.0, 700.0), gr.uniform(450.0, 650.0)
            ok = float(-poly_dist(ISLE, np.array(x), np.array(y))) > 12.0
        else:
            x, y = gr.uniform(320.0, 620.0), gr.uniform(240.0, 290.0)
            ok = float(-poly_dist(MOLE, np.array(x), np.array(y))) > 4.0
        if not ok or not ST.free(x, y, 1.0) or any((x - a) ** 2 + (y - b) ** 2 < (c_ * 0.75) ** 2 for a, b, c_ in RECT):
            continue
        if gr.random() < 0.7:
            palm(x, y, gr.uniform(8.0, 14.0))
            n_p += 1
        else:
            ST.grove.tree(ST.rnd, 'bush', x, y, ST.z1(x, y) - 0.1, gr.uniform(1.2, 2.4))
    for sx in (-1, 1):                                          # before the obelisks and in the lighthouse's court
        for d in (-12.0, -20.0):
            x, y, _ = P_CAES.p(sx * 25.5, d)
            palm(x, y, gr.uniform(9.0, 12.0))
say('the trees; palms %d' % n_p)
# rocks at the island's edge and round the breakwater
RK = C.Rocks(ST.sc, 5)
C.Rocks.TINT.update(round1=((1.55, 1.38, 1.10), 0.45), round2=((1.55, 1.38, 1.10), 0.45), boulder=((1.55, 1.38, 1.12), 0.45), face1=((1.50, 1.34, 1.08), 0.45))
for P in (ISLE, MOLE):
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        for j in range(max(1, int(ln / 9.0))):
            t_ = (j + gr.uniform(0.1, 0.9)) / max(1, int(ln / 9.0))
            x, y = p[0] + (q[0] - p[0]) * t_ + gr.uniform(-2, 2), p[1] + (q[1] - p[1]) * t_ + gr.uniform(-2, 2)
            u, v = loc(P_PH, x, y)
            if P is ISLE and abs(u) < 30.0 and v < -40.0:
                continue
            k = gr.choice(('round1', 'round1', 'face1', 'boulder'))
            RK.place(k, x, y, -1.2, *(gr.uniform(0.6, 1.3) * (2.2 if k == 'boulder' else 1.0),) * 3, turn=gr.uniform(-2.0, 2.0))
CK.crowd(HM, [(-160.0, 124.0, 12.0, 14), (-108.0, 186.0, 6.0, 12), (-98.0, 206.0, 5.0, 10), (-240.0, 112.0, 16.0, 12), (-330.0, 112.0, 16.0, 8), (-84.0, 262.0, 7.0, 9), (-62.0, 340.0, 8.0, 9), (-46.0, 420.0, 9.0, 8)], ST.z1)
for (at, z) in ((P_CAES, -5.0), (P_LIB, -2.6)):
    for i in range(16):
        CK.person(HM, at.sub(rnd.uniform(-14, 14), rnd.uniform(-22.0, -9.0), z, rnd.uniform(-3, 3)))
for i in range(12):
    CK.person(HM, P_PH.sub(rnd.uniform(-22, 22), rnd.uniform(-58.0, -48.0), -6.6, rnd.uniform(-3, 3)))

# ---------------------------------------------------------------------------------------------------------------------
# ships: the grain ship for Rome under sail, a warship going out, the royal barge, others at the quays
W1 = CK.S(0.86, 0.80, 0.68)
CK.merchantman(HM, 6.0, 208.0, math.radians(14.0), 38.0, 'set', brace=0.35, col=CK.S(0.44, 0.31, 0.21))
CK.galley(HM, 96.0, 330.0, math.radians(200.0), 37.0, True, sail=None)
CK.galley(HM, 196.0, 236.0, math.radians(172.0), 42.0, True, col=CK.S(0.62, 0.44, 0.22), band=CK.S(0.76, 0.56, 0.24), sail=True, brace=-0.4, stripes=[CK.S(0.62, 0.24, 0.17), CK.S(0.62, 0.24, 0.17), CK.S(0.80, 0.62, 0.32)])
CK.merchantman(HM, -58.0, 246.0, math.radians(70.0), 26.0, 'furled', brace=0.3)
CK.merchantman(HM, -34.0, 316.0, math.radians(72.0), 27.0, 'furled', brace=0.2)
CK.merchantman(HM, -12.0, 408.0, math.radians(76.0), 26.0, 'furled', brace=0.3)
CK.merchantman(HM, 60.0, 600.0, math.radians(120.0), 26.0, 'set', brace=0.4)
CK.merchantman(HM, 6.0, 512.0, math.radians(80.0), 26.0, 'furled', brace=0.3)
CK.merchantman(HM, -196.0, 91.0, math.radians(4.0), 25.0, 'furled', brace=0.3)
CK.galley(HM, -330.0, 94.0, math.radians(172.0), 35.0, False, band=CK.S(0.26, 0.36, 0.42))
CK.merchantman(HM, 420.0, 330.0, math.radians(15.0), 28.0, 'set', brace=0.3, stripes=[W1, W1, CK.S(0.60, 0.30, 0.22)])
for (x, y, ln_, yw) in ((-20.0, 150.0, 8.0, 0.6), (74.0, 176.0, 7.5, -0.4), (-120.0, 108.0, 7.0, 0.3), (-256.0, 95.0, 7.0, 0.0), (140.0, 400.0, 9.0, 0.2), (250.0, 330.0, 9.0, 0.5), (12.0, 280.0, 8.0, -0.7), (330.0, 210.0, 8.0, 0.2), (-78.0, 160.0, 7.0, 0.9)):
    T.boat(HM, x, y, 0.02, ln_, yw)
ST.finish()
