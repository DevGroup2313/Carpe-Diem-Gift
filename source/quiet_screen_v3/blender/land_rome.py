"""land_rome.py: the Roman Forum across the water (26 December 2026), for the page head of Concordia in Phaistos and, later, a place of the Quiet Screen.

The owner's words: "finally upgrade Phaistos' 3D headers with their proper landscapes"; "I want them to be navigable and interactive."

The Forum as it may have looked in the fourth century, seen from its open end toward the Capitol: in the middle the speakers' platform with its five columns, the
Temple of Concord before the long wall of the Record House, the Temple of the deified Vespasian and the Temple of Saturn to its left, the Arch of Septimius
Severus and the Senate House to its right; down the two sides the Basilica Julia and the Basilica Aemilia; nearer, the Temple of Castor on the left, the round
Temple of Vesta, and on the right the Temple of Antoninus and Faustina; over all, Jupiter's great temple and Juno's on the two heights of the Capitol, the palaces
of the Palatine, Trajan's Column. The buildings stand as they stood to one another, but drawn a little together, and the water before the square is imagined: the
Forum had no quay. The measures are round figures; every shape is made here."""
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
from classic_scene import S, say
from elven_kit import At

ST = CS.Stage('rome', seed=753, sun=(233.0, 34.0, (1.0, 0.87, 0.70)), moon=(224.0, 34.0))
H, HM, rnd = ST.H, ST.HM, ST.rnd
B, BM = H.B, HM.B
nz = L.Noise(41)
PALE, TRAV, HON = CK.PALE, CK.TRAV, CK.HONEY_M
GRANITE = (0.62, 0.60, 0.60)
QY = 100.0                                                     # the quay
QZ = 2.0


# ---------------------------------------------------------------------------------------------------------------------
# the land
def land(X, Y):
    z = QZ + 3.2 * S(104.0, 216.0, Y) + 2.4 * S(214.0, 252.0, Y)
    w = 2.0 * (nz.fbm(X / 70.0 + 3.0, Y / 70.0, 4) - 0.5)
    # the Capitol: two heights and the saddle between them
    top = 27.0 + 14.0 * np.exp(-((X + 128.0) / 62.0) ** 2) + 14.0 * np.exp(-((X - 96.0) / 46.0) ** 2) + 2.0 * w
    side = S(-252.0, -206.0, X) * (1.0 - S(140.0, 196.0, X))
    e = np.where(X < -60.0, 300.0 + 10.0 * w, np.where(X > 44.0, 286.0 + 8.0 * w, 296.0))
    z = z + side * (top - z) * S(0.0, np.where(X < -60.0, 26.0, 40.0), Y - e)
    # the Palatine, on the left: terraces and gardens
    pal = 40.0 + 3.0 * w
    a = S(-345.0, -318.0, X)                                    # where the brick arches hold the hill, it rises behind them
    yp = np.where(X < -165.0, 212.0 + 0.30 * (X + 300.0), 252.0 + 0.85 * (X + 165.0))
    p = (1.0 - S(-150.0, -128.0, X + 4.0 * w)) * ((1.0 - a) * S(158.0, 236.0, Y + 0.10 * np.maximum(-X - 200.0, 0.0) + 8.0 * w) + a * S(4.0, 18.0, Y - yp))
    z = z + p * np.maximum(pal - z, 0.0)
    # beyond the Forum on the right: the Quirinal and the Viminal
    q = S(236.0, 380.0, X + 10.0 * w) * S(225.0, 400.0, Y + 16.0 * w)
    z = z + q * np.maximum(34.0 + 4.0 * w - z, 0.0)
    # far down both banks the ground keeps low
    return z + 0.7 * w * S(130.0, 180.0, Y) * (1.0 - S(-70.0, -60.0, X) * (1.0 - S(60.0, 70.0, X)))


# where the great buildings stand ------------------------------------------------------------------------------------
A_CONCORD = At(3.0, 252.0, 11.4, 0.0)
A_VESP = At(-34.5, 259.0, 11.6, 0.05)
A_SATURN = At(-48.0, 239.0, 12.6, math.radians(58.0))
A_SEVER = At(36.5, 222.0, 5.6, -0.14)
A_CURIA = At(57.0, 240.0, 6.0, math.radians(-38.0))
A_CASTOR = At(-61.0, 131.0, 9.4, math.radians(90.0))
A_JULIA = At(-56.5, 156.0, 4.4, math.radians(90.0))
A_AEMILIA = At(54.0, 208.0, 4.6, math.radians(-90.0))
A_VESTA = At(-133.0, 125.0, 5.0, 0.0)
A_ANTON = At(121.0, 139.0, 7.8, math.radians(-24.0))
A_JOVE = At(-124.0, 404.0, 46.0, math.radians(14.0))
A_JUNO = At(92.0, 372.0, 43.0, math.radians(-12.0))
A_TRAJAN = At(171.0, 286.0, 5.0, math.radians(-30.0))
A_VESTALS = At(-226.0, 148.0, 3.4, math.radians(9.0))
A_MAX = At(226.0, 196.0, 5.4, math.radians(-46.0))
ST.pad(At(0, 0, 0), -50.0, 50.0, 242.0, 292.0, 7.0, 10.0)
for at, a0, a1, d0, d1, z, m in ((A_CASTOR, -19, 19, -16, 46, 2.9, 5), (A_JULIA, -3, 75, -3, 44, 3.8, 5), (A_AEMILIA, -3, 88, -3, 40, 4.0, 5), (A_SATURN, -14, 14, -14, 44, 5.2, 5), (A_CURIA, -11, 11, -8, 32, 5.4, 5),
                                 (A_ANTON, -15, 15, -18, 38, 3.0, 6), (A_JOVE, -36, 36, -22, 66, 41.0, 12), (A_JUNO, -16, 16, -14, 40, 39.0, 10), (A_TRAJAN, -30, 30, -16, 60, 5.0, 8), (A_VESTALS, -4, 72, -4, 40, 3.2, 8), (A_MAX, -46, 46, -6, 66, 5.0, 8)):
    ST.pad(at, a0, a1, d0, d1, z, m)
    ST.keep_off(at, a0, a1, d0, d1, 1.5)
# the brick arches that carry the palaces over the Forum: level ground before them, the hill behind
TIERS = ((At(-300.0, 206.0, 9.0, math.radians(16.0)), 14, 8.2, [(10.5, 'tuscan'), (9.5, 'tuscan'), (8.5, 'tuscan')], 8.0), (At(-176.0, 214.0, 9.0, math.radians(40.0)), 7, 8.0, [(10.5, 'tuscan'), (9.5, 'tuscan'), (8.5, 'tuscan')], 8.0),
         (At(-430.0, 246.0, 12.0, math.radians(12.0)), 12, 9.0, [(11.0, 'tuscan'), (10.0, 'tuscan')], 8.0))
for (at, n, bay, st_, dp) in TIERS:
    ST.pad(at, -6, n * bay + 6, -22, 3, at.z - 0.4, 7.0)
    ST.keep_off(at, -2, n * bay + 2, -5, dp + 25)
ST.keep_off(A_VESTA, -11, 11, -11, 11, 0)
# open terraces before the two temples on the heights, so that they are seen
ST.keep_off(A_JOVE, -62, 62, -120, 70, 0)
ST.keep_off(A_JUNO, -42, 42, -95, 44, 0)
ST.keep_off(At(0, 0, 0), -54.0, 54.0, 96.0, 300.0, 0)
land_h = ST.flat(land)


def square(X, Y):
    """where the ground is paved"""
    f = S(-55.0, -53.0, X) * (1.0 - S(53.0, 55.0, X)) * (1.0 - S(244.0, 250.0, Y))
    prom = np.maximum(1.0 - S(113.0, 116.0, Y), S(-108.0, -104.0, X) * (1.0 - S(158.0, 162.0, X)) * (1.0 - S(134.0, 140.0, Y)))
    road = np.exp(-((X + 62.0 - 0.10 * (Y - 250.0)) / 5.0) ** 4) * S(230.0, 240.0, Y) * (1.0 - S(296.0, 300.0, Y))
    return np.clip(np.maximum(np.maximum(f, prom), road), 0.0, 1.0)


M_LAND = LR.ground('rome', (0.30, 0.235, 0.155), soil=('dry_ground_01',), rock=('rock_face', 'cliff_side'), rock_col=(0.34, 0.265, 0.185), grass=('forest_ground_04',), grass_col=(0.118, 0.122, 0.050), grass_share=0.62,
                   slope=(0.58, 0.82), rock_scale=7.0, macro=0.32, blend=('paved', (0.50, 0.435, 0.345), ('stone_pavers',)), slabs=(2.6, 1.3, 0.16, 15.0, (0.80, 0.74, 0.64)), relief=(5.0, 0.4), rock_var=(24.0, 0.28, 0.40))
M_FAR = LR.ground('romefar', (0.20, 0.18, 0.11), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.30, 0.26, 0.20), grass=('aerial_grass_rock',), grass_col=(0.105, 0.120, 0.052), grass_share=0.85, slope=(0.45, 0.70), rock_scale=14.0, macro=0.34)
ST.ground('land', -640.0, 640.0, QY + 0.4, 700.0, 2.0 if ST.mode != 'look' else 3.2, M_LAND, dict(paved=square), cut=lambda X, Y: (np.hypot(X, Y) < 760.0) & ~((np.abs(X) < 20.5) & (Y < QY + 3.0)))


def far_h(X, Y):
    r = np.hypot(X, Y)
    n = nz.fbm(X / 900.0, Y / 900.0 + 5.0, 5)
    return 6.0 + 150.0 * S(700.0, 3400.0, r) * (0.30 + 0.9 * n) + 10.0 * nz.fbm(X / 160.0, Y / 160.0, 4)


L.polar_terrain('far', -math.radians(84.0), math.radians(84.0), 620, 690.0, 7000.0, 110, far_h, M_FAR, rpow=1.6)
say('the land')

# ---------------------------------------------------------------------------------------------------------------------
# the water's edge
stair_w = 40.0
QL = [(-640.0, QY), (-420.0, QY), (-300.0, QY), (-210.0, QY), (-140.0, QY), (-90.0, QY), (-54.0, QY), (-stair_w / 2 - 2.0, QY)]
QR = [(stair_w / 2 + 2.0, QY), (54.0, QY), (90.0, QY), (140.0, QY), (210.0, QY), (300.0, QY), (420.0, QY), (640.0, QY)]
for P in (QL, QR):
    CK.quay(HM, P, QZ + 0.12, 0.0, 0.2, TRAV, 0.60)
CK.stairs(BM, At(0.0, QY + 3.2, -0.55), stair_w, QZ + 0.62, 13, 0.42, 0.22, CK.MARBLE, TRAV, 2.0, QZ + 0.62)
for sg in (-1, 1):
    q = At(sg * (stair_w / 2 + 1.0), QY + 0.9, QZ + 0.10, 0.0)
    CK.pedestal(BM, q, 1.7, 1.5, 0.3, None, PALE, 2.4)
    CK.brazier(HM, q.sub(0, 0, 1.5), 1.1, 1.5, 'fire')
for sg in (-1, 1):
    for i, x in enumerate((29.0, 40.0, 51.0)):
        CK.lampstand(HM, At(sg * x, QY + 2.0, QZ + 0.1), 3.4)

# ---------------------------------------------------------------------------------------------------------------------
# the great buildings
mr = HM.rnd
CK.temple(HM, A_CONCORD, 6, 5.35, 'corinthian', 13.8, 19.2, None, 3, (44.0, 22.0, 12.8), 4.4, stair=(23.0, 2.2), pitch=0.44, field=CK.S(0.50, 0.25, 0.19), figures=4, fig_col=PALE, akro=LR.GILT, akro_k=1.15, wide=6.2, shaft=(1.0, 0.98, 0.95), paint=0.5,
          roof=CK.S(0.65, 0.48, 0.38), ribs=1.0, frieze='CONCORDIAE')
for sg in (-1, 1):                                              # its windows, either side of the porch, and the two statues on its stair
    f = A_CONCORD.sub(sg * 18.4 - 1.5, 12.8 - 0.05)
    T.facade(BM, f, 3.0, 4.2, 10.4, [T.op(0.35, 2.65, 5.0, 9.4, 0.0, 0.9, E.HONEY, (3, 4), 0.32)], 0.4, CK.MARBLE, PALE, 0.3, PALE, 2)
    CK.statue(HM, A_CONCORD.sub(sg * 13.6, -8.2, -0.05), 3.4, (1.7, 1.0), 7 if sg < 0 else 1, CK.BRONZE)
CK.temple(HM, A_VESP, 6, 4.05, 'corinthian', 13.2, 18.6, None, 2, (21.0, 17.0, 7.6), 4.4, stair=(16.0, 1.5), field=CK.S(0.31, 0.39, 0.44), figures=2, akro='palm', akro_k=0.9, paint=0.5, frieze='DIVO VESPASIANO AVGVSTO SPQR', wide=4.6)
CK.temple(HM, A_SATURN, 6, 3.85, 'ionic', 11.2, 16.0, None, 3, (19.8, 26.0, 9.2), 6.6, stair=(13.0, 2.6), shaft=GRANITE, flutes=0, field=CK.S(0.53, 0.29, 0.21), figures=2, akro=CK.MARBLE, akro_k=0.95, roof=CK.S(0.66, 0.47, 0.36), wide=4.2, paint=0.3)
CK.temple(HM, A_CASTOR, 8, 3.95, 'corinthian', 14.6, 19.6, 11, 2, (17.6, 28.0, 7.4), 6.5, stair=(18.0, 4.0), field=CK.S(0.31, 0.38, 0.43), figures=3, akro=LR.GILT, akro_k=1.1, roof=CK.S(0.65, 0.46, 0.35), paint=0.4)
CK.temple(HM, A_ANTON, 6, 4.35, 'corinthian', 16.2, 21.5, None, 3, (21.4, 26.0, 11.4), 4.8, stair=(17.0, 2.0), shaft=(0.72, 0.76, 0.72), flutes=0, field=CK.S(0.51, 0.26, 0.20), figures=3, akro=CK.MARBLE, akro_k=1.0, wall_col=CK.S(0.72, 0.63, 0.50), frieze='DIVO ANTONINO ET DIVAE FAVSTINAE EX S C', paint=0.3)
CK.temple(HM, A_JOVE, 6, 9.6, 'corinthian', 19.5, 18.5, None, 3, (50.0, 38.0, 25.0), 4.6, stair=(44.0, 3.0), field=CK.S(0.29, 0.38, 0.45), figures=5, fig_col=(1.0, 0.86, 0.55), akro=LR.GILT, akro_k=2.0, roof=(0.92, 0.66, 0.26), ribs=1.7, roof_kind=LR.TILES, paint=0.5, pitch=0.40, wide=11.0)
CK.temple(HM, A_JUNO, 6, 4.0, 'corinthian', 12.0, 18.5, None, 2, (19.0, 24.0, 7.6), 4.0, field=CK.S(0.50, 0.26, 0.19), figures=2, akro='palm', akro_k=0.95, roof=CK.S(0.63, 0.45, 0.35))
say('the temples')

CK.triumphal(HM, A_SEVER, ['IMP CAES LVCIO SEPTIMIO M FIL SEVERO PIO PERTINACI AVG PATRI PATRIAE', 'ET IMP CAES M AVRELIO L FIL ANTONINO AVG PIO FELICI', 'OB REM PVBLICAM RESTITVTAM IMPERIVMQVE POPVLI ROMANI PROPAGATVM', 'S P Q R'], horses=ST.horses)

# the speakers' platform: its beaks of bronze, its rail, the five columns
R0 = At(-3.0, 207.0, ST.z1(-3.0, 205.0), 0.0)
rh, rw, rd = 3.1, 25.0, 10.5
CK.mould(BM, [R0.p(a, d)[:2] for a, d in ((-rw / 2, 0), (rw / 2, 0), (rw / 2, rd), (-rw / 2, rd))], [(0.24, -2.0), (0.24, 0.30), (0.12, 0.42), (0.0, 0.50), (0.0, rh - 0.42), (0.10, rh - 0.36), (0.30, rh - 0.20), (0.30, rh), (-1.0, rh)], True, R0.z, 0.27, CK.MARBLE, PALE)
E.slab(BM, R0, -rw / 2, rw / 2, 0.0, rd, rh - 0.05, rh, 0.27, CK.MARBLE, PALE)
for j in range(2):
    for i in range(9 if j == 0 else 8):                         # the rams of captured ships
        a = (i - (4 if j == 0 else 3.5)) * 2.65
        for (w_, z_) in ((0.20, 0.0), (0.15, 0.22), (0.15, -0.22)):
            E.bars(BM, [(R0.p(a, 0.1, 0.95 + 1.05 * j + z_), R0.p(a, -1.0 if z_ == 0 else -0.78, 0.95 + 1.05 * j + z_))], w_, 0.1, CK.BRONZE, tuple(c * 1.5 for c in CK.DARKB))
E.balustrade(BM, [R0.p(-rw / 2 + 0.2, 0.25, rh), R0.p(-3.2, 0.25, rh)], 1.0, 0.5, 5.0, 0.3, CK.MARBLE, PALE)
E.balustrade(BM, [R0.p(3.2, 0.25, rh), R0.p(rw / 2 - 0.2, 0.25, rh)], 1.0, 0.5, 5.0, 0.3, CK.MARBLE, PALE)
for i in range(5):
    a = (i - 2) * 5.6
    q = R0.sub(a, rd - 2.0, rh)
    CK.pedestal(BM, q, 1.7, 2.1, 0.3, None, PALE)
    hh = 10.2 if i == 2 else 9.0
    CK.column(BM, q.sub(0, 0, 2.1), 0.50, hh, 'corinthian', PALE, 0, True, 0.3, (0.86, 0.68, 0.60) if i % 2 == 0 else GRANITE)
    CK.statue(HM, q.sub(0, 0, 2.1 + hh), 3.0 if i == 2 else 2.7, None, 1 if i == 2 else 3, LR.GILT if i == 2 else CK.BRONZE)
for sg in (-1, 1):
    CK.lampstand(HM, R0.sub(sg * 11.6, 1.4, rh), 3.0)
# the golden milestone
q = At(-21.0, 214.0, ST.z1(-21.0, 214.0))
CK.pedestal(BM, q, 1.5, 0.9, 0.3)
CK.column(BM, q.sub(0, 0, 0.9), 0.42, 3.4, 'tuscan', PALE, 0, True, 0.3, (1.0, 0.72, 0.30))

# the Senate House
f = A_CURIA.sub(-9.0, 0.0)
sr = CK.S(0.84, 0.78, 0.67)
gh, gp = 20.0, 6.4
T.facade(BM, f, 18.0, -4.0, gh, [T.op(7.1, 10.9, 0.0, 6.6, 0.0, 0.0, E.HONEY, (2, 3), 0.42, sill=False, door=True, joinery=CK.DARKB)] + [T.op(a - 1.25, a + 1.25, 10.6, 15.2, 0.6, 0.95, E.HONEY, (3, 5), 0.24) for a in (4.2, 9.0, 13.8)], 0.44, LR.STONE, sr, 0.5, PALE, 2, None, [(0.0, gh), (9.0, gh + gp), (18.0, gh)])
E.slab(BM, f, -0.06, 18.06, -0.09, 0.0, -4.0, 5.2, 0.44, CK.MARBLE, PALE)
for g_, ln in ((A_CURIA.sub(9.0, 0.0, 0.0, math.pi / 2), 27.0), (A_CURIA.sub(-9.0, 27.0, 0.0, -math.pi / 2), 27.0)):
    T.facade(BM, g_, ln, -4.0, gh, [T.op(a - 1.1, a + 1.1, 11.0, 15.0, 0.5, 0.8, E.HONEY, (3, 4), 0.2) for a in (5.0, 13.5, 22.0)], 0.44, LR.STONE, sr, 0.5, PALE, 1)
rc = CK.S(0.65, 0.47, 0.36)
e = 0.9
hp = gp * (9.0 + e) / 9.0
CK.tiles(BM, [f.p(-e, 27.5, gh + 0.1), f.p(-e, -e, gh + 0.1), f.p(9.0, -e, gh + 0.1 + hp), f.p(9.0, 27.5, gh + 0.1 + hp)], 0.2, 0.44, rc, 0.8, (0.24, 0.12))
CK.tiles(BM, [f.p(18.0 + e, -e, gh + 0.1), f.p(18.0 + e, 27.5, gh + 0.1), f.p(9.0, 27.5, gh + 0.1 + hp), f.p(9.0, -e, gh + 0.1 + hp)], 0.2, 0.44, rc, 0.8, (0.24, 0.12))
CK.rake(BM, A_CURIA.sub(0, 0, gh - 0.3), 9.0 + e, hp, [(0.0, 0.0), (0.30, 0.05), (0.75, 0.20), (0.85, 0.45), (0.0, 0.5)], 0.44, CK.MARBLE, PALE)
CK.along(BM, [f.p(0, 0)[:2], f.p(18.0, 0)[:2]], 0.8, 0.30, 0.0, 0.55, f.z + gh - 0.75, f.z + gh - 0.35, False, 0.44, CK.MARBLE, PALE)
T.boxes(BM, f, [(-0.5, 18.5, -0.75, 0.1, gh - 0.36, gh - 0.05)], 0.44, CK.MARBLE, PALE)
CK.stoa(HM, A_CURIA.sub(-11.2, -5.0, -0.4), 9, 2.8, 4.6, 'ionic', 14.0, 5.0, 1, 3, PALE, wall=(CK.MARBLE, PALE), roof=rc, kd_=True, doors=0.0, pitch=0.30)
CK.statue(HM, A_CURIA.sub(0.0, 0.3, gh + hp + 0.3), 3.2, None, 4, LR.GILT)

# the two long halls down the sides
for (at, n, bay, st_, hall, seat) in ((A_JULIA, 13, 5.55, [(8.6, 'tuscan'), (7.4, 'ionic')], (17.0, 60.0, 8.4), 0.35), (A_AEMILIA, 15, 5.6, [(8.2, 'tuscan'), (7.4, 'ionic')], (18.0, 72.0, 8.8), 0.30)):
    h_ = CK.arcade(HM, at, n, bay, st_, 7.4, CK.MARBLE, HON if at is A_JULIA else PALE, PALE, statues=seat, steps=4 if at is A_JULIA else 3, lit=0.6)
    CK.clerestory(HM, at.sub(7.4 + 2.0 + hall[0] / 2 + (3.0 if at is A_JULIA else 0.0), 9.0, h_ - 1.6, 0.0), 1, 1, 1) if False else None
    c_ = at.sub(n * bay / 2 - hall[1] / 2, 9.6 + hall[0] / 2, h_ - 2.0, -math.pi / 2)       # the hall's own front looks down the square, its length along it
    CK.clerestory(HM, At(*at.p(n * bay / 2 - hall[1] / 2 if at is A_JULIA else n * bay / 2 + hall[1] / 2, 9.6 + hall[0] / 2, h_ - 2.0), at.yaw - math.pi / 2 if at is A_JULIA else at.yaw + math.pi / 2), hall[0], hall[1], hall[2], 0.36, CK.MARBLE, PALE, sink=6.0, lit=0.75)
    E.slab(BM, at, 0.3, n * bay - 0.3, 7.0, 10.0 + hall[0] + 1.0, h_ - 2.6, h_ - 2.1, 0.3, CK.PAVE, TRAV)
# the Aemilia's short side, toward the water
g_ = At(54.0 + 0.4, 208.0 - 15 * 5.6 - 0.1, A_AEMILIA.z, 0.0)
CK.arcade(HM, g_, 6, 5.9, [(8.2, 'tuscan'), (7.4, 'ionic')], 7.0, CK.MARBLE, PALE, PALE, statues=0.4, steps=3, ends=(False, True), lit=0.6)
E.slab(BM, A_AEMILIA, 0.3, 83.7, 29.0, 35.6, -3.0, 13.0, 0.3, LR.STONE, TRAV)
# the Julia's short side
g_ = At(-56.5 - 5 * 5.9, 156.0 - 0.1, A_JULIA.z, 0.0)
CK.arcade(HM, g_, 5, 5.9, [(8.6, 'tuscan'), (7.4, 'ionic')], 7.0, CK.MARBLE, HON, PALE, statues=0.4, steps=4, ends=(True, False), lit=0.6)
E.slab(BM, A_JULIA, 0.3, 71.8, 27.0, 30.0, -3.0, 13.6, 0.3, LR.STONE, TRAV)
say('the arch, the platform, the Senate House, the halls')

# the Record House, over the temples: a wall of brown stone, a gallery of arches, a second row of columns
TB = At(-37.0, 291.0, 6.0, 0.0)
T.facade(BM, TB, 74.0, -3.0, 16.6, [T.op(a - 0.55, a + 0.55, 9.6, 12.0, 0.0, 0.5, E.HONEY, (1, 1), 0.0, False) for a in np.arange(5.0, 72.0, 7.1)], 0.61, LR.STONE, CK.TUFA, 0.9, CK.TUFA, 1)
T.courses(BM, TB, 0.0, 74.0, 1.0, 16.5, 0.62, mr, 0.61, CK.TUFA, -0.04)
T.boxes(BM, TB, [(-0.3, 74.3, -0.45, 0.4, 16.4, 17.0)], 0.61, LR.STONE, TRAV)
CK.arcade(HM, TB.sub(0.0, 0.2, 17.0), 11, 74.0 / 11, [(8.0, 'doric')], 6.0, LR.STONE, CK.S(0.72, 0.62, 0.48), TRAV, parapet=0.0, roof=False, lit=0.5, r=0.48)
CK.stoa(HM, TB.sub(1.2, 0.8, 25.2), 21, 3.58, 5.4, 'corinthian', 17.0, 7.0, 1, 1, PALE, doors=0.6, sink=0.4, kd_=True)
E.slab(BM, TB, 0.0, 74.0, 6.0, 26.0, -3.0, 25.0, 0.6, LR.STONE, CK.TUFA)

# the round temple of Vesta and its fire
x, y, z = A_VESTA.x, A_VESTA.y, A_VESTA.z
BM.cur.update(kind=CK.MARBLE, col=PALE, open=None)
K.lathe(BM, x, y, [(8.2, z - 7.0), (8.2, z - 2.2), (7.9, z - 2.0), (7.5, z - 1.8), (7.5, z - 0.4), (7.9, z - 0.2), (7.9, z)], seg=40, bid=0.52)
K.lathe(BM, x, y, [(4.9, z), (4.9, z + 8.4)], seg=32, bid=0.52, cap=False)
for i in range(18):
    a = 2 * math.pi * i / 18
    CK.column(BM, At(x + 6.9 * math.cos(a), y + 6.9 * math.sin(a), z, a + math.pi / 2), 0.36, 7.4, 'corinthian', PALE, None, True, 0.52)
ring = [(x + 7.2 * math.cos(2 * math.pi * i / 36), y + 7.2 * math.sin(2 * math.pi * i / 36)) for i in range(36)]
CK.entablature(BM, ring, z + 7.4, 1.6, 'corinthian', True, 0.52, PALE, 2.2, 0.4)
rk = 26
for i in range(rk):                                             # its cone of bronze tiles, open at the top for the smoke
    a0, a1 = 2 * math.pi * i / rk, 2 * math.pi * (i + 1) / rk
    P = [(x + 8.0 * math.cos(q), y + 8.0 * math.sin(q), z + 9.0) for q in (a0, a1)] + [(x + 1.3 * math.cos(q), y + 1.3 * math.sin(q), z + 12.6) for q in (a1, a0)]
    CK.tiles(BM, P, 0.14, 0.52, CK.S(0.70, 0.45, 0.32), 1.0, (0.24, 0.12))
K.lathe(BM, x, y, [(1.2, z + 12.4), (1.2, z + 13.4), (1.7, z + 13.5), (1.6, z + 13.8), (0.9, z + 14.2)], seg=18, bid=0.52)
T.boxes(BM, A_VESTA, [(-1.2, 1.2, -5.0, -4.7, 0.0, 5.2)], 0.52, CK.BRONZE, CK.DARKB)
CK.stairs(BM, A_VESTA.sub(0, -7.7, -2.6), 4.0, 2.6, 12, 0.32, 0.52, CK.MARBLE, PALE, 0.8)
for a in (-2.4, -0.7, 0.9, 2.5):
    p = (x + 5.9 * math.sin(a), y - 5.9 * math.cos(a), z + 2.2)
    HM.lamp(p[0], p[1], p[2], 'porch', K.FIRE)
HM.lamp(x, y - 6.0, z + 4.4, 'cella', K.FIRE)
# the house of her priestesses, long and low, and the palaces on the hill over it
CK.arcade(HM, A_VESTALS, 13, 5.2, [(6.2, 'tuscan'), (5.2, 'ionic')], 5.0, LR.PLASTER, CK.S(0.84, 0.70, 0.50), PALE, parapet=0.0, statues=0.0, lit=0.6, r=0.34)
CK.tiles(BM, [A_VESTALS.p(-0.7, -0.8, 11.5), A_VESTALS.p(68.3, -0.8, 11.5), A_VESTALS.p(68.3, 7.0, 14.0), A_VESTALS.p(-0.7, 7.0, 14.0)], 0.18, 0.3, CK.TERRA[1], 0.62, (0.2, 0.1))
CK.tiles(BM, [A_VESTALS.p(68.3, 14.8, 11.5), A_VESTALS.p(-0.7, 14.8, 11.5), A_VESTALS.p(-0.7, 7.0, 14.0), A_VESTALS.p(68.3, 7.0, 14.0)], 0.18, 0.3, CK.TERRA[1], 0.62, (0.2, 0.1))
E.slab(BM, A_VESTALS, 0.0, 67.6, 5.0, 14.2, 0.0, 11.4, 0.3, LR.PLASTER, CK.S(0.80, 0.66, 0.47))
for a in (0.0, 67.6):                                           # its two gables, with a door and windows in the end the eye sees
    BM.add([A_VESTALS.p(a, 0.0, 11.4), A_VESTALS.p(a, 14.2, 11.4), A_VESTALS.p(a, 7.0, 13.9)], [[0, 1, 2]], None, 0.3, kind=LR.PLASTER, col=CK.S(0.80, 0.66, 0.47), top=0.0)
T.facade(BM, A_VESTALS.sub(67.66, 5.0, 0.0, math.pi / 2), 9.2, 0.0, 11.3, [T.op(3.6, 5.6, 0.0, 3.2, 0.0, 0.7, E.HONEY, (1, 1), 0.2, sill=False, door=True)] + [T.op(a - 0.6, a + 0.6, 7.2, 9.0, 0.0, 0.7, E.HONEY, (2, 1), 0.12) for a in (2.0, 4.6, 7.2)], 0.3, LR.PLASTER, CK.S(0.80, 0.66, 0.47), 0.4, PALE, 1)
brick = CK.S(0.70, 0.55, 0.45)
for (at, n, bay, st_, dp) in TIERS:
    CK.arcade(HM, at, n, bay, st_, dp, CK.BRICK, brick, CK.S(0.78, 0.71, 0.60), parapet=1.3, lit=0.45, r=0.40)
    E.slab(BM, at, 0.0, n * bay, dp, dp + 24.0, -6.0, sum(q[0] for q in st_), 0.7, CK.BRICK, brick)
for (x, y, z, yw, w, l_, h_) in ((-232.0, 262.0, 41.0, 0.32, 20.0, 34.0, 13.0), (-284.0, 286.0, 41.0, 0.32, 15.0, 30.0, 10.0), (-190.0, 270.0, 41.0, 0.75, 14.0, 28.0, 11.0)):
    CK.clerestory(HM, At(x, y, z, yw), w, l_, h_, 0.38, CK.BRICK, brick, sink=5.0)
    CK.stoa(HM, At(x, y, z, yw).sub(-w / 2 - 6.0, -9.0, 0.0), int((w + 12) / 3.2) + 1, 3.2, 5.4, 'corinthian', 17.0, 6.0, 1, 2, PALE, wall=(LR.PLASTER, CK.S(0.66, 0.30, 0.22)), kd_=True)
    ST.keep_off(At(x, y, z, yw), -w / 2 - 8, w / 2 + 8, -12, l_ + 3)

# Trajan's Column, and the halls about it
q = A_TRAJAN
CK.pedestal(BM, q, 5.6, 6.0, 0.35, None, PALE)
BM.cur.update(kind=CK.MARBLE, col=PALE)
K.lathe(BM, q.x, q.y, [(2.7, q.z + 6.0), (2.8, q.z + 6.6), (2.5, q.z + 7.2), (2.05, q.z + 7.5), (1.95, q.z + 14.0), (1.90, q.z + 24.0), (1.80, q.z + 33.0), (1.80, q.z + 33.4), (2.5, q.z + 34.2), (2.5, q.z + 34.4)], seg=36, bid=0.35)
E.slab(BM, q, -2.7, 2.7, -2.7, 2.7, 34.4, 35.4, 0.35, CK.MARBLE, PALE)
K.lathe(BM, q.x, q.y, [(1.3, q.z + 35.4), (1.3, q.z + 37.6), (0.9, q.z + 38.4)], seg=16, bid=0.35)
CK.statue(HM, q.sub(0, 0, 38.4), 4.6, None, 1, LR.GILT)
hel = lambda t: (q.x + (2.02 - 0.17 * t) * math.cos(2 * math.pi * 22 * t), q.y + (2.02 - 0.17 * t) * math.sin(2 * math.pi * 22 * t), q.z + 7.6 + 25.4 * t)
nh = 22 * 26
E.bars(BM, [(hel(i / nh), hel((i + 1) / nh)) for i in range(nh)], 0.13, 0.35, CK.MARBLE, tuple(c * 0.92 for c in PALE))
fr = random.Random(113)
for i in range(22 * 15):                                        # its winding band of figures
    t = (i + fr.uniform(-0.2, 0.2)) / (22 * 15)
    p, a = hel(t), 2 * math.pi * 22 * t
    if math.cos(a - math.radians(212.0)) > -0.35:
        CK.stamp(BM, CK.figure(fr.randrange(8), False), At(p[0], p[1], p[2] + 0.08, a + math.pi / 2), 0.86, 0.35, PALE, kd=0.34)
for (dx, dy, yw, w, l_, h_) in ((-30.0, -34.0, 0.0, 22.0, 34.0, 17.0), (36.0, -26.0, 0.0, 20.0, 46.0, 16.0), (0.0, 30.0, math.pi / 2, 24.0, 60.0, 18.0)):
    g_ = q.sub(dx if yw == 0 else -30.0, dy, 0.0, yw if yw == 0 else -math.pi / 2)
    CK.clerestory(HM, g_, w, l_, h_, 0.36, CK.MARBLE if yw else LR.STONE, PALE if yw else TRAV, CK.S(0.62, 0.44, 0.34), sink=4.0)

# the great vaulted hall (the Basilica of Maxentius)
at = A_MAX
mc = CK.S(0.62, 0.53, 0.44)
f = at.sub(-42.0, 0.0)
ops = [T.op(14.0 + 28.0 * i - 10.6, 14.0 + 28.0 * i + 10.6, 0.02, 21.5, 10.6, open_=True, frame=0.8, sill=False) for i in range(3)]
T.facade(BM, f, 84.0, -4.0, 25.5, ops, 0.58, CK.BRICK, mc, 15.0, CK.S(0.80, 0.70, 0.58), 1)
g_ = f.sub(0.0, 15.0)
T.facade(BM, g_, 84.0, -4.0, 25.5, [T.op(14.0 + 28.0 * i + k * 6.2 - 1.9, 14.0 + 28.0 * i + k * 6.2 + 1.9, z0, z0 + 6.4, 1.9, 0.75, E.HONEY, (3, 4), 0.2) for i in range(3) for k in (-1, 0, 1) for z0 in (2.2, 10.4)], 0.58, CK.BRICK, mc, 0.6, None, 2)
for i in range(3):                                              # the coffers of each vault
    m = 14.0 + 28.0 * i
    for ai in range(1, 12):
        a = math.pi * ai / 12
        T.boxes(BM, f, [(m - 10.55 * math.cos(a) - 0.22, m - 10.55 * math.cos(a) + 0.22, d_, d_ + 0.5, 10.9 + 10.55 * math.sin(a) - 0.25, 10.9 + 10.55 * math.sin(a) + 0.15) for d_ in np.arange(0.8, 14.5, 2.2)], 0.58, CK.MARBLE, PALE)
    HM.lamp(*f.p(m, 7.5, 6.0), 'great', E.HONEY)
CK.entablature(BM, [f.p(-0.5, 20.0)[:2], f.p(-0.5, -0.2)[:2], f.p(84.5, -0.2)[:2], f.p(84.5, 20.0)[:2]], at.z + 25.5, 1.6, 'corinthian', False, 0.58, TRAV, 1.0, 0.0, 1)
for i in range(4):                                              # the piers between the vaults: tall flat columns, a niche with a figure between each pair
    c_ = min(max(28.0 * i, 1.7), 82.3)
    for q in ((-1.15, 1.15) if 0 < i < 3 else (0.0,)):
        CK.pilaster(BM, f.sub(c_ + q * 1.05, 0.0, 0.0), 1.1, 25.4, 'corinthian', 0.45, TRAV, True, 0.58)
T.boxes(BM, f, [(28.0 * i + (0.3 if i == 0 else 3.5) , 28.0 * i + (0.3 if i == 0 else 3.5) + 0.01, -0.02, 0.0, 0.0, 0.01) for i in range(3)], 0.58, CK.MARBLE, PALE)
T.boxes(BM, f, [(0.0, 3.3, -0.14, 0.02, 10.7, 11.1), (24.7, 31.3, -0.14, 0.02, 10.7, 11.1), (52.7, 59.3, -0.14, 0.02, 10.7, 11.1), (80.7, 84.0, -0.14, 0.02, 10.7, 11.1)], 0.58, CK.MARBLE, TRAV)
for i in range(3):                                              # the high middle hall: three gables across, a wide window in each
    m = 14.0 + 28.0 * i
    g_ = f.sub(m - 14.0, 16.5, 26.4)
    T.facade(BM, g_, 28.0, -1.0, 9.0, [T.op(14.0 - 6.4, 14.0 + 6.4, 1.2, 7.8, 5.6, 0.7, E.HONEY, (5, 3), 0.4)], 0.58, CK.BRICK, mc, 0.8, None, 2, None, [(0.0, 9.0), (14.0, 13.6), (28.0, 9.0)])
    CK.tiles(BM, [g_.p(0.0, 26.0, 9.1), g_.p(0.0, -0.8, 9.1), g_.p(14.0, -0.8, 13.9), g_.p(14.0, 26.0, 13.9)], 0.2, 0.5, (0.72, 0.52, 0.26), 1.3, (0.36, 0.18))
    CK.tiles(BM, [g_.p(28.0, -0.8, 9.1), g_.p(28.0, 26.0, 9.1), g_.p(14.0, 26.0, 13.9), g_.p(14.0, -0.8, 13.9)], 0.2, 0.5, (0.72, 0.52, 0.26), 1.3, (0.36, 0.18))
say('the Record House, Vesta, the palaces, the column, the vaults')

# ---------------------------------------------------------------------------------------------------------------------
# in the square: seven columns down its left side, statues, the fig, the olive and the vine, an altar
sq = random.Random(3)
for i in range(7):
    x, y = -44.0 + 0.4 * i, 150.0 + 9.6 * i
    q = At(x, y, ST.z1(x, y))
    CK.pedestal(BM, q, 2.6, 3.0, 0.3 + 0.05 * i, CK.BRICK if i % 2 else None, brick if i % 2 else PALE)
    CK.column(BM, q.sub(0, 0, 3.0), 0.62, 11.2, 'corinthian', PALE, 0, True, 0.4, ((0.86, 0.68, 0.60), GRANITE, (0.95, 0.88, 0.70))[i % 3])
    CK.statue(HM, q.sub(0, 0, 14.2), 3.0, None, None, (LR.GILT, CK.BRONZE)[i % 2])
for (x, y, h_, p, yw) in ((-26.0, 122.0, 2.7, (1.4, 2.0), 0.2), (24.0, 121.0, 2.7, (1.4, 2.0), -0.2), (-31.0, 170.0, 2.6, (1.4, 1.8), 0.6), (36.0, 186.0, 2.6, (1.4, 1.8), -0.5), (38.0, 160.0, 2.6, (1.4, 1.8), -0.6), (39.0, 134.0, 2.6, (1.4, 1.8), -0.6), (-34.0, 136.0, 2.6, (1.4, 1.8), 0.4),
                          (14.0, 197.0, 2.7, (1.4, 2.0), -0.1), (-20.0, 196.0, 2.7, (1.4, 2.0), 0.1)):
    CK.statue(HM, At(x, y, ST.z1(x, y), yw), h_, p)
for (x, y, s_) in ((-11.0, 148.0, 1.0), (17.0, 162.0, 1.0)):    # two bronze horses, rearing
    q = At(x, y, ST.z1(x, y), -0.5 if x < 0 else -2.4)
    CK.pedestal(BM, q, 2.4, 2.6, 0.36, None, PALE, 1.5)
    CK.stamp(ST.F, ST.horses.shape(), q.sub(0, 0, 2.6), 4.0, 0.3, CK.DARKB, kind=CK.BRONZE)
g_ = At(5.0, 178.0, ST.z1(5.0, 178.0))
T.boxes(BM, g_, [(-5.0, 5.0, -2.6, -2.4, -0.3, 0.85), (-5.0, 5.0, 2.4, 2.6, -0.3, 0.85), (-5.0, -4.8, -2.4, 2.4, -0.3, 0.84), (4.8, 5.0, -2.4, 2.4, -0.3, 0.84)], 0.3, CK.MARBLE, PALE)
for (x, w, h_) in ((-3.2, 'broad', 6.0), (0.4, 'olive', 5.2), (3.4, 'bush', 2.6)):
    ST.grove.tree(ST.rnd, w, g_.x + x, g_.y, g_.z, h_)
for (x, y) in ((-30.0, 150.0), (-30.0, 186.0), (32.0, 148.0), (33.0, 174.0), (-8.0, 124.0), (9.0, 124.0), (-14.0, 170.0), (24.0, 200.0), (-34.0, 206.0)):
    CK.lampstand(HM, At(x, y, ST.z1(x, y)), 3.4)
q = At(-2.0, 138.0, ST.z1(-2.0, 138.0))                         # an altar with its fire
CK.pedestal(BM, q, 2.2, 1.7, 0.3, None, PALE, 1.6)
HM.lamp(q.x, q.y, q.z + 2.1, 'altar', K.FIRE)
CK.crowd(HM, [(0.0, 118.0, 18.0, 16), (-24.0, 145.0, 12.0, 12), (22.0, 145.0, 13.0, 14), (0.0, 160.0, 16.0, 12), (-2.0, 192.0, 16.0, 26), (30.0, 205.0, 9.0, 9), (-40.0, 112.0, 10.0, 8), (44.0, 112.0, 10.0, 8), (80.0, 109.0, 16.0, 9), (-90.0, 108.0, 16.0, 9), (130.0, 108.0, 22.0, 9), (-150.0, 108.0, 24.0, 9)], ST.z1)
r0 = random.Random(9)
for i in range(9):                                              # on the stairs of the temples and the platform
    at, a, d, z = r0.choice(((A_CONCORD, r0.uniform(-9, 9), -1.0, 0.0), (R0, r0.uniform(-10, 10), r0.uniform(1.5, 6.5), rh), (A_CASTOR, r0.uniform(-9, 9), 1.6, 0.0), (A_VESP, r0.uniform(-6, 6), 1.4, 0.0)))
    CK.person(HM, at.sub(a, d, z, r0.uniform(-0.8, 0.8)))

# ---------------------------------------------------------------------------------------------------------------------
# the town: rows of houses up the slopes and down both banks
tr = random.Random(29)
count = 0
RECT = []


def lot(x, y, w, l, floors, yaw, **kw):
    """a house, if there is room and the ground allows it"""
    global count
    q = At(x, y, 0.0, yaw)
    cor = [q.p(a, d)[:2] for a, d in ((-w / 2, 0), (w / 2, 0), (w / 2, l), (-w / 2, l), (0, l / 2))]
    if any(not ST.free(a, b, 0.5) for a, b in cor):
        return False
    zz = [ST.z1(a, b) for a, b in cor]
    if max(zz) - min(zz) > 9.0:
        return False
    cx, cy = q.p(0, l / 2)[:2]
    rr = math.hypot(w, l) / 2
    if any((cx - a) ** 2 + (cy - b) ** 2 < ((rr + c) * 0.86) ** 2 for a, b, c in RECT):
        return False
    RECT.append((cx, cy, rr))
    CK.block(H, At(x, y, max(zz[0], zz[1]) + 0.1, yaw), w, l, floors, sink=10.0, **kw)
    count += 1
    return True


def rows(x0, x1, y0, y1, dy, floors=(2, 4), dens=0.9, turn=0.0, hmax=99.0, ww=(9.0, 15.0)):
    y = y0
    while y < y1:
        x = x0 + tr.uniform(0, 8)
        while x < x1:
            w = tr.uniform(*ww)
            xx, yy = x + w / 2, y + tr.uniform(-2.0, 2.0)
            if tr.random() < dens and ST.z1(xx, yy) < hmax and math.hypot(xx, yy) < 690.0:
                az = math.atan2(xx, yy)
                lot(xx, yy, w, tr.uniform(9.0, 13.0), tr.randint(*floors), -az * 0.45 + turn + tr.gauss(0, 0.10), roof=tr.choice(('hip', 'hip', 'gable', 'shed')), detail=1)
            x += w + tr.choice((0.4, 0.4, 0.8, 3.5))
        y += dy * tr.uniform(0.9, 1.1)


rows(-600.0, -212.0, 116.0, 160.0, 20.0, (2, 4), 0.92)
rows(152.0, 262.0, 120.0, 150.0, 19.0, (1, 2), 0.80)
rows(262.0, 610.0, 116.0, 190.0, 19.0, (2, 5), 0.92)
rows(98.0, 150.0, 182.0, 262.0, 18.0, (3, 4), 0.9)
rows(250.0, 610.0, 190.0, 470.0, 21.0, (2, 5), 0.86)
rows(60.0, 210.0, 292.0, 470.0, 21.0, (2, 4), 0.80)
rows(-230.0, 58.0, 330.0, 480.0, 22.0, (2, 4), 0.72)
rows(-620.0, -300.0, 200.0, 420.0, 23.0, (1, 3), 0.55)
rows(-120.0, -96.0, 176.0, 290.0, 17.0, (3, 4), 0.9)
say('the town: %d houses' % count)

# ---------------------------------------------------------------------------------------------------------------------
# trees
gr = random.Random(17)
if os.environ.get('TREES', '1') == '1':
    for x in np.arange(-620.0, 620.0, 9.5):                     # along the quay
        if abs(x) < 58.0 or gr.random() < 0.25:
            continue
        ST.tree(gr.choice(('broad', 'broad', 'olive', 'pine', 'cypress')), x + gr.uniform(-2, 2), 111.0 + gr.uniform(-1.5, 2.5), gr.uniform(6.0, 9.5) if abs(x) < 400 else gr.uniform(8, 13))
    for (x, y, k, h_) in ((-86.0, 112.0, 'cypress', 12.0), (-119.0, 118.0, 'cypress', 13.5), (-122.5, 121.0, 'cypress', 11.0), (-116.0, 138.0, 'pine', 16.0), (-126.0, 134.0, 'pine', 15.0), (-88.0, 145.0, 'cypress', 12.0), (98.0, 116.0, 'pine', 15.0), (104.0, 118.0, 'cypress', 12.0), (142.0, 118.0, 'cypress', 13.0),
                          (147.0, 122.0, 'pine', 16.0), (-66.0, 268.0, 'pine', 14.0), (-74.0, 274.0, 'cypress', 13.0), (62.0, 276.0, 'pine', 15.0), (70.0, 268.0, 'cypress', 12.0), (58.0, 288.0, 'cypress', 12.0), (-60.0, 288.0, 'broad', 8.0)):
        ST.tree(k, x, y, h_)
    for i in range(1500):                                       # the hills: pines on their tops, cypresses, bushes on the cliffs
        x, y = gr.uniform(-630.0, 630.0), gr.uniform(150.0, 690.0)
        if math.hypot(x, y) > 740.0:
            continue
        z = ST.z1(x, y)
        if z < 9.0:
            continue
        st = max(abs(ST.z1(x + 2.5, y) - z), abs(ST.z1(x, y + 2.5) - z)) / 2.5
        if any((x - a) ** 2 + (y - b) ** 2 < (c * 0.75) ** 2 for a, b, c in RECT):
            continue
        if st > 0.75:
            ST.tree('bush', x, y, gr.uniform(1.4, 3.2), z, 0.1, 1.3, 0.0)
        else:
            k = gr.choices(('pine', 'cypress', 'olive', 'broad', 'bush'), (4, 3, 2, 2, 3))[0]
            ST.tree(k, x, y, dict(pine=gr.uniform(12, 19), cypress=gr.uniform(9, 15), olive=gr.uniform(4.5, 7), broad=gr.uniform(6, 10), bush=gr.uniform(1.5, 3.0))[k], z)
    for i in range(1400):                                       # the far hills
        a, r_ = math.radians(gr.uniform(-82.0, 82.0)), gr.uniform(760.0, 2600.0)
        x, y = r_ * math.sin(a), r_ * math.cos(a)
        ST.grove.tree(ST.rnd, gr.choice(('pine', 'pine', 'broad', 'cypress', 'broad')), x, y, float(far_h(np.array(x), np.array(y))) - 0.5, gr.uniform(12.0, 22.0), 0.03, 1.3)
say('the trees')
for (x, y, ln, yw) in ((-29.0, 95.0, 8.0, 0.12), (30.0, 95.5, 7.5, 0.08), (47.0, 95.0, 8.0, -0.06), (-84.0, 96.0, 7.0, 0.0), (-110.0, 95.0, 7.0, 0.1), (118.0, 95.5, 8.0, -0.06), (146.0, 96.0, 7.0, 0.0), (-190.0, 96.0, 8.0, 0.05), (232.0, 96.0, 8.0, 0.0)):
    T.boat(HM, x, y, 0.02, ln, yw)
# ships from Ostia, and a warship of the fleet
CK.merchantman(HM, -58.0, 88.0, math.radians(6.0), 24.0, 'furled', brace=0.25)
CK.merchantman(HM, 92.0, 87.0, math.radians(174.0), 25.0, 'furled', brace=0.3)
CK.galley(HM, -150.0, 88.0, math.radians(3.0), 33.0, True)
CK.merchantman(HM, 188.0, 88.0, math.radians(-5.0), 26.0, 'set', brace=0.45)
CK.merchantman(HM, -262.0, 90.0, math.radians(175.0), 25.0, 'furled', brace=0.2)
ST.finish()
