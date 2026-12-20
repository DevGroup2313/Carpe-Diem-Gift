"""The land of the Citadelle's view, on the real mountain (18 December 2026). Her words on the drawn mountain: "The citadelle
looks off and very fake". So the heights are no longer invented: they are NASA's SRTM survey at one second of arc (public
domain), the tile N19W073, read by real/dem.py, of Bonnet a l'Eveque and the hills about it.

What is real and what is brought together for the view:
* Real: every ridge, ravine and summit from the bay's far shore to the horizon, at their true heights and places. The
  Citadelle stands on the highest ground of the summit, at the northern end of the ridge, its prow turned along the ridge
  toward the north-north-east (the ridge runs on toward the south-south-west, as the survey shows).
* Brought together: the sea. The real coast lies about 20 km to the north. Here a bay is let into the foot of the hills in
  front of the eye, its beach where the real slopes come down to it over a wide, gentle foot; the eye stands over the water
  4.6 km north of the summit, looking south-south-west, the summit 14 degrees to the left of the screen's middle. The palace of
  Sans-Souci (at Milot, 5 km north of the summit in truth) stands on the bay's far shore below the mountain.

Band frame (land_common's camera): the eye at the origin, 0.42 m over the water; +y ahead, +x to the right; z up from the
water. Plain numpy: place_citadelle_real.py builds it in Blender."""
import math, os, sys
import numpy as np
import land_noise as N

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "real"))
import dem

smooth = N.smooth
SUMMIT_W = np.array([195.0, 75.0])        # the summit's highest ground, in dem's metres (x east, y north)
# where the eye stands, seen from the summit (bearing, degrees). 18 December, second test: due north (it was north-north-west),
# so that both faces of the prow are seen, the one in the morning sun and the one in shade, with its point between them; from
# the north-north-west only the shaded face showed, and the fortress read as a flat box
EYE_BRG = float(os.environ.get("CIT_EYE_BRG", "0"))
# 18 December, in the screen: from 3.2 km the summit stood 13.6 degrees up, in the screen's top corner, and the hills behind it
# rose under the words; from 4.6 km it stands 9.6 degrees up, beside the words, the land under them about 6 degrees high
EYE_DIST = float(os.environ.get("CIT_EYE_DIST", "4600"))
WL = float(os.environ.get("CIT_WL", "120"))   # the bay's level, in the survey's heights (20 December: a lake high on the mountain, at 600)
BAY = float(os.environ.get("CIT_BAY", "3000"))   # how far ahead of the eye the bay reaches (its shore 1.6 km from the summit)
PROW_BRG = 15.0
CLOSE = bool(os.environ.get("CIT_CLOSE"))                            # the prow's bearing (the ridge runs on at 195 degrees)
_e = math.radians(EYE_BRG)
EYE_W = SUMMIT_W + EYE_DIST * np.array([math.sin(_e), math.cos(_e)])
HEAD = math.degrees(math.atan2(SUMMIT_W[0] - EYE_W[0], SUMMIT_W[1] - EYE_W[1])) + float(os.environ.get("CIT_HOFF", "14"))
_h = math.radians(HEAD)
FW = np.array([math.sin(_h), math.cos(_h)])          # ahead, in the world
RW = np.array([math.cos(_h), -math.sin(_h)])         # to the right


def to_world(bx, by):
    return EYE_W[0] + bx * RW[0] + by * FW[0], EYE_W[1] + bx * RW[1] + by * FW[1]


def to_band(wx, wy):
    dx, dy = wx - EYE_W[0], wy - EYE_W[1]
    return dx * RW[0] + dy * RW[1], dx * FW[0] + dy * FW[1]


def band_dir(bearing):
    """a world bearing (degrees) as a direction in the band's frame"""
    b = math.radians(bearing); w = np.array([math.sin(b), math.cos(b)])
    return np.array([w @ RW, w @ FW])


PEAK = np.array(to_band(*SUMMIT_W))
_pd = band_dir(PROW_BRG)
FYAW = math.atan2(_pd[0], -_pd[1])                    # citadelle(): the prow along local -y, turned by FYAW
TOP = float(os.environ.get("CIT_TOP", "15.6"))        # the band's top, degrees


def _raw(x, y):
    wx, wy = to_world(np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64))
    return dem.height(wx, wy) - WL


def _bay(x, y):
    """1 inside the bay, 0 outside, a smooth edge; its outline wanders a little so that no part of the shore is a drawn curve"""
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    ang = np.arctan2(x, np.maximum(y, 1.0))
    wob = 1.0 + 0.12 * N.fbm(ang * 2.4, ang * 1.3 + 4.0, 3, 11) + 0.05 * N.fbm(x / 260, y / 260, 3, 12)
    u = np.where(y > 0, y / BAY, y / 1500.0)
    r = np.sqrt(u * u + (x / (BAY * 1.1)) ** 2) / wob
    m = np.clip((1.22 - r) / 0.22, 0, 1)
    return m * m * (3 - 2 * m)


def _carved(x, y):
    z = _raw(x, y)
    m = _bay(x, y)
    z = z + (np.minimum(z, -6.0) - z) * m
    # outside the bay no water: hollows below the bay's level become low ground
    return np.where(m < 0.02, np.maximum(z, 1.0 + 0.5 * N.fbm(np.asarray(x) / 90, np.asarray(y) / 90, 2, 5)), z)


# ---------------------------------------------------------------- the distance from the water (metres; below 0 in the water)
_DX0, _DX1, _DY0, _DY1, _DS = -5200.0, 5200.0, -400.0, BAY + 3600.0, 12.0
_DF = None


def _dist_field():
    global _DF
    if _DF is not None:
        return _DF
    xs = np.arange(_DX0, _DX1 + 1e-6, _DS); ys = np.arange(_DY0, _DY1 + 1e-6, _DS)
    X, Y = np.meshgrid(xs, ys)
    wet = _carved(X, Y) < 0
    edge = np.zeros_like(wet)
    edge[1:, :] |= wet[1:, :] != wet[:-1, :]; edge[:-1, :] |= wet[1:, :] != wet[:-1, :]
    edge[:, 1:] |= wet[:, 1:] != wet[:, :-1]; edge[:, :-1] |= wet[:, 1:] != wet[:, :-1]
    px, py = X[edge], Y[edge]
    D = np.full(X.size, 1e9)
    fx, fy = X.ravel(), Y.ravel()
    for i in range(0, fx.size, 4096):
        sx, sy = fx[i:i + 4096, None], fy[i:i + 4096, None]
        D[i:i + 4096] = np.sqrt(((sx - px[None]) ** 2 + (sy - py[None]) ** 2).min(1))
    D = D.reshape(X.shape)
    _DF = np.where(wet, -D, D)
    return _DF


def shore_dist(x, y):
    F = _dist_field()
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    gx = np.clip((x - _DX0) / _DS, 0, F.shape[1] - 1.001); gy = np.clip((y - _DY0) / _DS, 0, F.shape[0] - 1.001)
    i0 = np.floor(gx).astype(int); j0 = np.floor(gy).astype(int); fx = gx - i0; fy = gy - j0
    v = (F[j0, i0] * (1 - fx) * (1 - fy) + F[j0, i0 + 1] * fx * (1 - fy) + F[j0 + 1, i0] * (1 - fx) * fy + F[j0 + 1, i0 + 1] * fx * fy)
    out = (x < _DX0) | (x > _DX1) | (y < _DY0) | (y > _DY1)
    return np.where(out, 3000.0, v)


def natural(x, y):
    """the land before the fortress's summit and the palace's terrace are levelled; also the distance from the waterline"""
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    z = _carved(x, y)
    d = shore_dist(x, y)
    # the hills' foot (18 December, second test): let into the hills as it was, the bay had walls 40 to 50 degrees steep for
    # 300 m behind the beach, and they came out as grey rock. Now the ground comes down to the water over a wide, gentle foot
    # (as the hills meet the northern plain at Milot): low near the beach, the survey's own heights in full from 1.25 km back.
    # The summit, 1.33 km from the water, keeps its true height
    z = np.where(d > 0, z * (0.02 + 0.98 * smooth(30.0, float(os.environ.get("CIT_FOOT", "1250")), d)), z)
    # the survey's 30 m cells, given the small forms a slope has between them (more where it is steep, none on the beach)
    det = (5.0 * N.fbm(x / 140, y / 140, 4, 21) + 2.2 * N.ridged(x / 55, y / 55, 3, 23)) * smooth(30, 160, d)
    z = z + det
    # the beach: a gentle slope of sand from the water's edge, meeting the real ground behind it
    beach = 2.6 * (1 - np.exp(-np.clip(d, 0, None) / 15.0))
    k = smooth(26, 70, d)
    z = np.where(d > 0, beach + (np.maximum(z, beach) - beach) * k, np.minimum(z, -0.3 + 0.08 * d))
    return z, d


PEAK_Z = float(natural(np.array([PEAK[0]]), np.array([PEAK[1]]))[0][0])
# the fortress: its prow's point a little north of the summit's highest ground, its enclosure running back along the crest
# (local +y, toward the south-south-west), where the survey keeps the ground within 30 m of the summit for 250 m
FORT = PEAK + 30.0 * np.array([-math.sin(FYAW), math.cos(FYAW)])
# 20 December: the path up to the gate (seen near), shared by the plants (which keep off it) and the path itself
PATH = []
if CLOSE:
    _st = FORT + np.array([0.0, -700.0])
    for _i in range(70):
        _t = _i / 69.0
        PATH.append(_st + (FORT - _st) * _t + np.array([90.0 * math.sin(_t * math.pi * 4.5) * (1 - _t), 0.0]))
    PATH = np.array(PATH)


def path_dist(X, Y):
    """metres from the path (far when there is none)"""
    if len(PATH) < 2:
        return np.full(np.shape(X), 1e9)
    best = np.full(np.shape(X), 1e9)
    for a, b in zip(PATH[:-1], PATH[1:]):
        ab = b - a; L2 = float(ab @ ab) or 1.0
        t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / L2, 0, 1)
        dx = X - (a[0] + t * ab[0]); dy = Y - (a[1] + t * ab[1])
        best = np.minimum(best, np.sqrt(dx * dx + dy * dy))
    return best
FORT_Z = PEAK_Z - 6.0
# Sans-Souci: on the gentlest ground of the far shore below the mountain, some way up from the beach
def _find_ss():
    best = None
    for bx in np.arange(PEAK[0] - 900.0, PEAK[0] + 700.0, 40.0):
        for by in np.arange(BAY - 300.0, BAY + 1300.0, 40.0):
            z, d = natural(np.array([bx]), np.array([by])); z = float(z[0]); d = float(d[0])
            if not (160 < d < 650 and 22 < z < 80):                  # on a rise above the plain, as at Milot
                continue
            e = 25.0
            zz = natural(np.array([bx - e, bx + e, bx, bx]), np.array([by, by, by - e, by + e]))[0]
            s = math.hypot(zz[1] - zz[0], zz[3] - zz[2]) / (2 * e)
            score = s + 0.0005 * abs(bx - PEAK[0])                  # below the mountain, as Milot is
            if best is None or score < best[0]:
                best = (score, bx, by)
    if best is None:
        raise SystemExit("no gentle ground for Sans-Souci")
    return np.array(best[1:])


SS = _find_ss() if not os.environ.get("CIT_CLOSE") else PEAK + np.array([0.0, 9000.0]); SS_YAW = math.radians(-8.0)
SS_Z = float(natural(np.array([SS[0]]), np.array([SS[1]]))[0][0]) + 2.0


def height(x, y):
    """the land, with the fortress's summit and the palace's terrace levelled; also returns the distance from the waterline and
    the two levelled places' own measures (under 1 inside them)"""
    z, d = natural(x, y)
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    cf, sf = math.cos(-FYAW), math.sin(-FYAW)
    fx, fy = (x - FORT[0]) * cf - (y - FORT[1]) * sf, (x - FORT[0]) * sf + (y - FORT[1]) * cf
    pr = np.sqrt((fx / 50) ** 2 + ((fy - 23) / 92) ** 2)
    cap = FORT_Z - 55 * np.clip(pr - 1, 0, None) + 4 * N.fbm(x / 14, y / 14, 3, 19) * smooth(1.0, 1.15, pr)
    w = smooth(1.7, 1.1, pr)
    z = z * (1 - w) + np.clip(z, cap - 26, cap) * w
    z = np.where(pr < 1, FORT_Z + 0.6 * N.fbm(x / 20, y / 20, 2, 7), z)
    cs, ss = math.cos(-SS_YAW), math.sin(-SS_YAW)
    sx_, sy_ = (x - SS[0]) * cs - (y - SS[1]) * ss, (x - SS[0]) * ss + (y - SS[1]) * cs
    sd = np.sqrt((sx_ / 70) ** 2 + ((sy_ - 5) / 45) ** 2)
    z = np.where(sd < 1.7, z + (SS_Z - z) * smooth(1.7, 1.0, sd), z)
    return z, d, pr, sd


SAND = np.array([0.50, 0.44, 0.34]); WET = np.array([0.30, 0.27, 0.21])
# 18 December, third test: what shows between the trees is the shaded floor of the forest and its shrubs, dark and green, not
# a pale meadow (pale grass in the gaps drew the spurs as pale worms across the hills); the gardens a fresh green; the rock
# darker, as weathered limestone under a wet climate is; fourth test: darker again (the cliffs north of the summit drew pale
# streaks down the forest)
GRASS = np.array([0.050, 0.082, 0.026]); DRYGRASS = np.array([0.074, 0.092, 0.036]); FIELD = np.array([0.090, 0.130, 0.042])
FOREST = np.array([0.030, 0.050, 0.020])
ROCK = np.array([0.082, 0.078, 0.068]); EARTH = np.array([0.170, 0.110, 0.068])
# the levelled summit about the fortress (fourth test): grass over old stone, not a pale pavement (measured in the render, at
# 0.20 it shone brighter than the walls and drew a white plinth under them)
PAVED = np.array([0.075, 0.078, 0.055])


def _blur(a, r):
    """a box blur of r cells each way (twice, near a gaussian), for the curvature's broad view"""
    for _ in range(2):
        for ax in (0, 1):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(2)], mode="edge"), axis=ax)
            a = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a


def hollows(Z, step):
    """the ground's curvature over about 90 m: above 0 in ravines and hollows (where water gathers and the forest is thickest),
    below 0 on spurs and ridges (drier, the trees thinner, grass between them)"""
    r = max(1, int(round(45.0 / step)))
    B = _blur(Z, r)
    L = (np.roll(B, 1, 0) + np.roll(B, -1, 0) + np.roll(B, 1, 1) + np.roll(B, -1, 1) - 4 * B) / (step * step)
    L[0, :] = L[1, :]; L[-1, :] = L[-2, :]; L[:, 0] = L[:, 1]; L[:, -1] = L[:, -2]
    return np.clip(L * 2600.0, -1.5, 1.5)


def fields(X, Y, S, Z):
    """gardens and small fields on the gentle ground low on the hills (Milot's gardens; on the steep slopes higher up none)"""
    return (smooth(0.30, 0.42, N.fbm(X / 170, Y / 170, 3, 14)) * (1 - smooth(10, 17, S)) * (1 - smooth(120, 260, Z)))


def plants(X, Y, Z, S, d, pr, sd, seed, step=5.0):
    """where each kind of plant grows, 0 to 1. The forest is thickest in the ravines and hollows and thins on the spurs and
    ridges, where grass shows between the trees (the curvature of the real ground decides it); gardens on the low gentle ground
    about Milot; palms and sea grapes along the beach; near the summit the forest stands back from the fortress's walls"""
    view = smooth(0.95 * Y + 300, 0.84 * Y + 100, np.abs(X))
    hol = hollows(Z, step)
    rock = 1 - 0.55 * smooth(68, 84, S)          # 18 December, third test: shrubs and trees cling to the steep faces too;
    #                                              fourth test: more of them (the cliffs read as pale streaks)
    clear = smooth(1.0, 1.35, pr) * smooth(1.0, 1.6, sd)
    if CLOSE:
        # 20 December (seen near, as in her pictures): about the fortress a wide clearing of grass, bushes and rocks; the forest
        # stands back down the slopes, its edge ragged
        clear = smooth(1.0, 2.5 + 0.5 * N.fbm(X / 60, Y / 60, 3, seed + 21), pr) * smooth(1.0, 1.6, sd)
    town = 1 - 0.85 * np.exp(-((X - SS[0] - 120) / 520) ** 2 - ((Y - SS[1] + 60) / 300) ** 2)
    n1 = N.fbm(X / 300, Y / 300, 3, seed); n2 = N.fbm(X / 90, Y / 90, 3, seed + 5)
    # how closed the canopy is (18 December, second test: more closed than before, as the photographs of the mountain show it,
    # green to its ridges; grass only in clearings on the driest spurs and about the fortress)
    cover = np.clip(1.04 + 0.26 * hol + 0.20 * n1 + 0.08 * n2, 0, 1)      # (in the screen, the grass of every spur striped the hills;
    #                                                                       third test: closed but for the sharpest dry spurs)
    cover = cover * smooth(28, 110, d)
    moist = np.clip(0.45 + 0.6 * hol + 0.5 * N.fbm(X / 800, Y / 800, 3, seed + 7), 0, 1) * (1 - 0.6 * smooth(500, 760, Z))
    fl = fields(X, Y, S, Z)
    f = cover * rock * clear * town * view * (1 - 0.85 * fl)
    edge = smooth(40, 64, d) * (1 - smooth(200, 340, d)) * view
    palms = (smooth(30, 46, d) * (1 - smooth(100, 170, d)) * smooth(-0.15, 0.2, N.fbm(X / 70, Y / 70, 3, seed + 1))
             + 0.05 * smooth(150, 300, d) * (1 - smooth(120, 300, Z)) * np.clip(0.5 + N.fbm(X / 200, Y / 200, 3, seed + 2), 0, 1)
             + 0.08 * fl)
    sg = smooth(24, 34, d) * (1 - smooth(50, 66, d)) * np.clip(0.55 + 0.9 * N.fbm(X / 45, Y / 45, 3, seed + 4), 0, 1) * view
    scrub = (1 - cover) * smooth(70, 260, d) * rock * clear * view * 0.8
    if CLOSE:
        keep = smooth(7.0, 13.0, path_dist(X, Y))
        f = f * keep; edge = edge * keep; palms = palms * keep; scrub = scrub * keep
    else:
        keep = 1.0
    return {"forest": f * moist, "forest_dry": f * (1 - moist), "edge": edge * rock * clear, "palms": palms * rock * clear * view,
            "seagrape": sg, "scrub": scrub + keep * smooth(1.0, 1.06, pr) * (1 - smooth(1.5 if not CLOSE else 2.6, 2.2 if not CLOSE else 3.4, pr)) * (1 - smooth(70, 80, S))
                                       * (1.0 if not CLOSE else np.clip(0.35 + 0.9 * N.fbm(X / 25, Y / 25, 3, seed + 23), 0, 1)),
            "banana": 0.6 * fl * smooth(120, 200, d) * view, "under": np.clip(f * 0.8 + edge * 0.8, 0, 1)}


def colours(X, Y, Z, S, d, pr, cover=None, step=5.0):
    """the ground's own colour (under the plants): sand, wet sand, grass (green in the hollows, straw on the ridges), red earth
    where it is bare or steep, rock on the steepest, dark under the forest, the fortress's paved summit"""
    hol = hollows(Z, step)
    g = np.clip(0.5 + 0.5 * hol + 0.3 * N.fbm(X / 220, Y / 220, 3, 31), 0, 1)
    grass = DRYGRASS * (1 - g[..., None]) + GRASS * g[..., None]
    fl = fields(X, Y, S, Z)
    c = grass * (1 - fl[..., None]) + FIELD * fl[..., None]
    bare = smooth(0.35, 0.65, N.fbm(X / 120, Y / 120, 3, 33)) * smooth(30, 48, S) * 0.30
    c = c * (1 - bare[..., None]) + EARTH * bare[..., None]
    # the steepest faces (18 December, second test): rock, but never one flat grey; shrubs and dark crevices in patches of
    # about 30 m break it up, as on the mountain's real cliffs
    rk = smooth(68, 84, S)
    v = smooth(-0.15, 0.30, N.fbm(X / 30, Y / 30, 3, 37)) * 0.65
    rc = ROCK[None, None, :] * (1 - v[..., None]) + FOREST * v[..., None]
    c = c * (1 - rk[..., None]) + rc * rk[..., None]
    if cover is not None:
        k = np.clip(cover * 1.4, 0, 1)
        c = c * (1 - k[..., None]) + FOREST * k[..., None]
    sand = 1 - smooth(18, 34, d)
    wet = 1 - smooth(1.5, 6, d)
    c = c * (1 - sand[..., None]) + SAND * sand[..., None]
    c = c * (1 - wet[..., None]) + WET * wet[..., None]
    pv = 1 - smooth(0.98, 1.06, pr)
    c = c * (1 - pv[..., None]) + PAVED * pv[..., None]
    return c * (0.92 + 0.16 * N.fbm(X / 37, Y / 37, 3, 35))[..., None]
