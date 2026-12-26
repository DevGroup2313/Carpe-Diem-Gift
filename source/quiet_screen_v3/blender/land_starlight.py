"""land_starlight.py: the city of starlight, built anew (26 December 2026).

The owner's words (21 December 2026): "I want you to use these pictures as inspiration for Velaris/ The Starlit City." The city before it
(land_velaris.py) was, in the owner's words, "a lot of purple hues and lights over a very basic city". From the pictures only qualities are
taken: a river between steep terraces of tall houses with gold windows, stone bridges one behind the other, falls, one great snowy peak over
blue hills, a deep blue night. The shapes are this scene's own; no picture and no model is copied.

What stands here, from the eye outward: the lake; quays on both sides of a river's mouth, with arcades, lamps, trees and boats; a stone bridge
of three arches; terraces of town houses up both sides, each house its own; a palace of spires on its crag to the right, a domed house for
watching the stars on the height to the left; between them the great falls, a bridge along their brim; hills, and the peak.

usage: land_starlight.py OUT look|draft|test|final|check (LAND_DAY=1 for the day; LAND_RES for the size). The falling water and the mist are not in
the scene: land_water.py lays them over the finished render, from what land_springs.py measures here."""
import json, math, os, random, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
import land_lib as L
import land_kit as K
import land_real as LR
import elven_kit as E
import town_kit as T
import land_crag as C
import land_springs
from elven_kit import At

LR.TEX.update(roof_slates_02=3.0, mossy_rock=3.0, forest_ground_04=3.2)
LR.install()
LR.SUN_EL, LR.SUN_COL, LR.SUN_AZ = 25.0, (1.0, 0.82, 0.60), 217.0          # by day: a warm sun of the late afternoon, from behind the eye on the left
LR.CLEAR = 56
MOON_AT = (227.0, 32.0)                                        # by night: a moon behind the eye, on the left
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_star'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'final'
DAY = os.environ.get('LAND_DAY') == '1'
TREES = os.environ.get('TREES', '1') == '1'
SPP = dict(draft=dict(moon=24, glow=48, emit=8, depth=2), test=dict(moon=48, glow=96, emit=16, depth=4), quick=dict(moon=8, glow=14, emit=4, depth=1),
           final=dict(moon=128, glow=224, emit=32, depth=8)).get(MODE, dict(moon=16, glow=32, emit=8, depth=2))
os.makedirs(OUT, exist_ok=True)
rnd = random.Random(1226)
nz, nz2 = L.Noise(83), L.Noise(1409)
S = L.smooth
T0 = time.time()


def say(*a):
    print('  %5.0f s' % (time.time() - T0), *a, flush=True)


# ---------------------------------------------------------------------------------------------------------------------
# the land
LAKE = -3.31                                                   # the lake's level where it meets the city
QUAY = 1.4
# the water's edge: from far left along the lake to the river's mouth, up the river to the falls; the same on the right
LEFT = np.array([(-420.0, 60.0), (-300.0, 118.0), (-236.0, 168.0), (-192.0, 207.0), (-168.0, 226.0), (-146.0, 241.0), (-118.0, 260.0), (-92.0, 275.0), (-72.0, 285.0), (-60.0, 293.0), (-53.0, 306.0),
                 (-48.0, 330.0), (-43.0, 360.0), (-38.0, 392.0), (-33.0, 424.0), (-29.0, 452.0), (-29.0, 480.0), (-33.0, 510.0), (-38.0, 538.0), (-39.0, 560.0), (-34.0, 580.0)])
RIGHT = np.array([(420.0, 60.0), (300.0, 118.0), (238.0, 166.0), (196.0, 204.0), (170.0, 225.0), (150.0, 239.0), (124.0, 259.0), (98.0, 275.0), (78.0, 287.0), (65.0, 296.0), (58.0, 309.0),
                  (53.0, 332.0), (48.0, 362.0), (42.0, 398.0), (36.0, 428.0), (32.0, 454.0), (32.0, 482.0), (36.0, 512.0), (41.0, 540.0), (42.0, 562.0), (37.0, 582.0)])


def chaikin(P, n=3):
    P = np.asarray(P, float)
    for _ in range(n):
        a, b = P[:-1] * 0.75 + P[1:] * 0.25, P[:-1] * 0.25 + P[1:] * 0.75
        q = np.empty((2 * len(a), P.shape[1]))
        q[0::2], q[1::2] = a, b
        P = np.vstack([P[:1], q, P[-1:]])
    return P


BANK_L, BANK_R = chaikin(LEFT), chaikin(RIGHT)
FALL_Z = 37.0                                                  # the height of the great falls' brim
# how high the skyline stands behind the city: (bearing, degrees up); low in the middle, where the words are
TOP = np.array([(-46.0, 14.8), (-38.0, 14.4), (-33.0, 13.9), (-30.0, 13.3), (-27.6, 12.4), (-25.4, 11.7), (-23.6, 9.9), (-21.0, 9.4), (-17.6, 8.8), (-15.6, 7.7), (-13.6, 6.7), (-11.0, 5.4), (-9.0, 4.4),
                (9.0, 4.4), (11.0, 5.4), (13.4, 6.8), (15.4, 7.6), (18.4, 8.1), (21.4, 8.8), (23.2, 10.6), (25.0, 11.9), (28.0, 12.9), (32.0, 13.8), (37.0, 14.5), (46.0, 14.9)])
WALL_R = 488.0
DS, S1 = 19.0, 17.0                                            # each terrace's depth; how far behind the water the first one begins
# wedges in the town, where streams come down among rocks and trees: (bearing, half width in degrees)
WEDGE = ((-26.1, 1.25), (24.4, 1.25), (-34.4, 1.3), (34.0, 1.3))
INLET = 9.0
PAL = At(400.0 * math.sin(math.radians(18.2)), 400.0 * math.cos(math.radians(18.2)), 62.0, -math.radians(18.2) + 0.10)
STARS = At(424.0 * math.sin(math.radians(-20.4)), 424.0 * math.cos(math.radians(-20.4)), 70.0, math.radians(20.4) - 0.10)
KEEP = []                                                      # (x, y, radius): nothing else here


def wall_z(az):
    return L.CAM_H + WALL_R * np.tan(np.radians(np.interp(az, TOP[:, 0], TOP[:, 1])))


def wedge(X, Y):
    a = np.degrees(np.arctan2(X, Y))
    r = np.hypot(X, Y)
    m = np.zeros_like(a)
    for (a0, w) in WEDGE:
        m = np.maximum(m, np.exp(-np.abs((a - a0 - 0.45 * np.sin(r / 15.0 + a0)) / w) ** 3))
    return m


def rim_y(X):
    """the brim of the great falls: a horseshoe, open to the eye"""
    u = np.abs(X - 1.5)
    return 584.0 - 0.0115 * np.minimum(u, 62.0) ** 2 - 0.25 * np.maximum(u - 62.0, 0.0)


class Field:
    """something known on a net of 1 m, read anywhere"""
    x0, x1, y0, y1 = -430, 430, 40, 1000

    def __init__(self, a):
        self.a = a

    def __call__(self, x, y):
        return map_coordinates(self.a, [np.atleast_1d(np.asarray(y, float)) - self.y0, np.atleast_1d(np.asarray(x, float)) - self.x0], order=1, mode='nearest').reshape(np.shape(x))


XX, YY = np.meshgrid(np.arange(Field.x0, Field.x1 + 1.0), np.arange(Field.y0, Field.y1 + 1.0))


def far_from(P):
    best = np.full(XX.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((XX - x0) * dx + (YY - y0) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, (XX - x0 - t * dx) ** 2 + (YY - y0 - t * dy) ** 2)
    return np.sqrt(best)


im = Image.new('L', (XX.shape[1], XX.shape[0]), 0)
pg = [tuple(p) for p in BANK_L] + [tuple(p) for p in BANK_R[::-1]] + [(420.0, 40.0), (-420.0, 40.0)]
ImageDraw.Draw(im).polygon([(x - Field.x0, y - Field.y0) for x, y in pg], fill=1)
WET = np.asarray(im) > 0
inland = np.minimum(far_from(BANK_L), far_from(BANK_R))
inland = gaussian_filter(np.where(WET, -inland, inland), 4.0)
# the terraces never run quite parallel to the water
inland = inland + (9.0 * (nz.fbm(XX / 52.0 + 5.0, YY / 52.0, 3) - 0.5) + 4.0 * (nz2.fbm(XX / 19.0, YY / 19.0 + 3.0, 2) - 0.5)) * S(13.0, 40.0, inland)
IN = Field(inland)
gy_, gx_ = np.gradient(gaussian_filter(inland, 2.0))
INX, INY = Field(gx_), Field(gy_)


def base_z(Y):
    """the lowest street's height, up the river"""
    return QUAY + 7.1 * S(446.0, 486.0, Y)


def step_z(Y):
    return 10.0 + 2.4 * S(446.0, 500.0, Y)


def rows_at(az, Y):
    """how many terraces the slope has here"""
    a = np.abs(az)
    n = 7.0 - 4.0 * S(33.0, 40.0, a)
    return np.where(Y > 500.0, np.minimum(n, 3.0), n)


def terrace(X, Y, back=0.0):
    """the terrace a place stands on (0: the quay), and its height; back: how far behind each wall the land itself steps up"""
    q = IN(X, Y)
    az = np.degrees(np.arctan2(X, Y))
    n = np.clip(np.floor((q - S1 - back) / DS) + 1.0, 0.0, np.floor(rows_at(az, Y)))
    return n, base_z(Y) + step_z(Y) * n


def plateau(X, Y):
    """the ground above the falls, on both sides of the river's bed"""
    u = np.abs(X - 1.5)
    n = np.clip(np.floor((u - 74.0) / 24.0) + 1.0, 0.0, 3.0)
    return FALL_Z - 1.2 + 4.6 * S(25.0, 32.0, u) + 9.0 * n + 0.045 * np.maximum(Y - 590.0, 0.0)


def land_h(X, Y):
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    r = np.hypot(X, Y)
    az = np.degrees(np.arctan2(X, Y))
    q = IN(X, Y)
    n2 = nz.fbm(X / 18.0, Y / 18.0, 4) - 0.5
    n3 = nz2.ridged(X / 60.0, Y / 60.0, 5) - 0.45
    h = terrace(X, Y, 1.7)[1]
    wd = wedge(X, Y) * S(8.0, 24.0, q)
    h = h - wd * (3.5 + 5.0 * n2)
    # behind the town, the ground its cliffs hold up
    wz = np.maximum(wall_z(az) - 7.0 + 5.0 * n2, 0.0) * S(WALL_R - 7.0, WALL_R + 8.0, r) * S(8.0, 9.6, np.abs(az))
    h = np.maximum(h, wz + 6.0 * n3 * S(30.0, 60.0, wz))
    # the falls' brim, and the ground above it
    h = np.where((Y > rim_y(X) + 1.0) & (np.abs(X) < 190.0), np.maximum(plateau(X, Y), np.where(np.abs(X) < 60.0, 0.0, h)), h)
    # what stands on heights of its own
    for (P, rd, top) in ((PAL, 13.0, 51.0), (STARS, 12.0, 60.5)):
        c = P.p(0.0, 14.0)
        h = np.maximum(h, top - 1.9 * np.maximum(np.hypot((X - c[0]) * 0.62, Y - c[1]) - rd, 0.0) - 200.0 * (np.hypot(X - c[0], Y - c[1]) > rd + 26.0))
    # beyond: the upper valley and its woods
    u = np.abs(X - 1.5 - 26.0 * np.sin((Y - 600.0) / 330.0))
    val = FALL_Z + 1.5 + 0.035 * (Y - 600.0) + (0.10 + 0.13 * S(8.0, 14.0, np.abs(az)) + 0.05 * (nz.fbm(X / 240.0, Y / 240.0 + 2.0, 4) - 0.5) * 2.0) * np.maximum(u - 44.0, 0.0) * (1.0 + 0.5 * n3)
    val = np.minimum(val, 60.0 + 0.105 * Y + 26.0 * n3)
    h = np.where(Y > 628.0, np.maximum(h * S(700.0, 640.0, Y), val), h)
    inlet = 2.3 + (INLET - 1.9) * S(0.35, 0.60, wedge(X, Y))       # (the land begins behind the quay's wall: nearer, the net's teeth stood out of it; where a stream comes down, the lake reaches in under the quay's small bridge)
    return np.where((q < inlet) & (Y < rim_y(X)), LAKE - 2.0 + 7.6 * S(468.0, 474.0, Y), h)


def far_h(X, Y):
    """the hills beyond, in the haze: long wooded ridges that come down to the river from both sides, one behind the other"""
    r, th = np.hypot(X, Y), np.arctan2(X, Y)
    a = np.degrees(th)
    h = 46.0 + 0.028 * (r - 985.0)                             # (its near edge lies under the upper valley's floor: a higher one stood up as a dark wall behind the falls' bridge)
    for (r0, w, el0, lo, seed) in ((1250.0, 260.0, 6.4, 4.25, 1.0), (1800.0, 330.0, 6.7, 4.45, 2.0), (2500.0, 420.0, 7.0, 4.70, 3.0)):
        e = lo + (el0 - lo) * S(2.0, 15.0, np.abs(a - 1.2 * math.sin(seed * 2.3))) + 0.9 * (nz.fbm(a / 3.2 + 7.0 * seed, r / 900.0 + seed, 5) - 0.5) * (0.6 + 0.4 * S(3.0, 9.0, np.abs(a)))
        ridge = r0 * np.tan(np.radians(e))
        h = np.maximum(h, ridge * np.exp(-np.abs((r - r0 - 90.0 * np.sin(a / 2.1 + seed)) / w) ** 1.6) * (0.93 + 0.14 * nz2.ridged(X / 150.0, Y / 150.0 + seed, 5)))
    return h


# the snowy peak: the ground of a real massif, measured (get_heights.py: U.S. Geological Survey, public domain), seen from an unusual side, mirrored
# and scaled, so that it is no known place but has a real mountain's ridges, faces and gullies
class Horn:
    def __init__(self, side=62.0, mirrored=True, k=0.50, up=1.0, az=1.0, dist=4100.0, el=8.2):
        """side: from which side it is seen; k: metres here to a metre there; up: how much steeper; az, dist, el: where its summit stands"""
        self.BRG, self.UP, self.hand = math.radians(side), up, 1.0 if mirrored else -1.0
        q = np.load(os.path.join(LR.ASSETS, 'dem', 'horn.npz'))
        a, self.m = q['h'].astype(np.float32), float(q['m'])
        cx, cy, R = int(q['cx']), int(q['cy']), int(700.0 / self.m)
        j, i = np.unravel_index(a[cy - R:cy + R, cx - R:cx + R].argmax(), (2 * R, 2 * R))
        self.cy, self.cx = cy - R + j, cx - R + i
        self.top = float(a[self.cy, self.cx])
        self.a, self.k = a, k
        self.hollow = gaussian_filter(a, 5.0) - a              # (positive in the gullies)
        self.x, self.y = dist * math.sin(math.radians(az)), dist * math.cos(math.radians(az))
        self.z = L.CAM_H + dist * math.tan(math.radians(el))

    def read(self, a, X, Y):
        dx, dy = (X - self.x) / self.k, (Y - self.y) / self.k
        fx, fy = -math.sin(self.BRG), -math.cos(self.BRG)
        rx, ry = -fy * self.hand, fx * self.hand               # (mirrored: its right hand is our left)
        ex, ey = dx * rx + dy * fx, dx * ry + dy * fy
        return map_coordinates(a, [self.cy - ey / self.m, self.cx + ex / self.m], order=1, mode='nearest')

    def lay(self, x0, x1, y0, y1, step, seed):
        """on a net over the side the eye sees (metres from the summit): ribs and gullies that follow the fall of the ground, in three widths, and
        ledges that follow its height; from these how the steep faces stand out and in, and how readily snow lies there"""
        X, Y = np.meshgrid(self.x + np.arange(x0, x1 + step, step), self.y + np.arange(y0, y1 + step, step))
        h = self.read(self.a, X, Y)
        z = gaussian_filter(h, 6.0 * self.k / step) * self.k * self.UP
        gy, gx = np.gradient(z, step)
        up = 1.0 / np.sqrt(1.0 + gx * gx + gy * gy)
        ux, uy = gaussian_filter(gx, 14.0 * self.k / step), gaussian_filter(gy, 14.0 * self.k / step)
        q = np.hypot(ux, uy) + 1e-6
        ux, uy = ux / q, uy / q
        r = np.random.default_rng(seed)
        out = []
        for wide, long_ in ((0.75, 12), (2.0, 26), (5.0, 48)):                     # (in cells of the net: half their width, and how far they run each way)
            hop = max(1.0, long_ / 26.0)
            w = gaussian_filter(r.standard_normal(X.shape).astype(np.float32), wide)
            acc, tot = w.copy(), 1.0
            for hand in (hop, -hop):
                pi, pj = np.mgrid[0:X.shape[0], 0:X.shape[1]].astype(np.float32)
                for t in range(int(long_ / hop)):
                    ii, jj = np.rint(pi).astype(int).clip(0, X.shape[0] - 1), np.rint(pj).astype(int).clip(0, X.shape[1] - 1)
                    pi, pj = pi + hand * uy[ii, jj], pj + hand * ux[ii, jj]
                    e = 0.5 + 0.5 * math.cos(math.pi * (t + 1) * hop / (long_ + 1))
                    acc += e * map_coordinates(w, [pi, pj], order=1, mode='nearest')
                    tot += e
            out.append(np.clip((acc - acc.mean()) / acc.std(), -2.4, 2.4))
        wob = nz.fbm(X / 95.0 + seed, Y / 95.0, 5) - 0.5
        k = self.k
        led = [2.6 * (n_.fbm((X + s_ * Y) / (wd * k) + seed, (z + 60.0 * k * wob) / (hg * k), 3) - 0.5) for n_, s_, wd, hg in ((nz2, 1.0, 170.0, 26.0), (nz, -1.0, 90.0, 9.0))]
        hollow = np.clip(self.read(self.hollow, X, Y) / 26.0, -0.8, 1.2)
        steep = 1.0 - S(0.62, 0.92, up)
        relief = steep * k * (1.1 * out[0] + 3.4 * out[1] + 8.0 * out[2] * (0.6 + wob) + 9.0 * led[0] + 3.0 * led[1])
        lie = up + (0.30 + 0.70 * steep) * (-0.045 * out[0] - 0.080 * out[1] - 0.075 * out[2]) + steep * (0.20 * led[0] + 0.16 * led[1]) + 0.12 * hollow + 0.14 * wob + 0.05 * S(self.top - 1700.0, self.top - 300.0, h)
        lie -= 1.2 * (1.0 - S(self.top - 1900.0, self.top - 1250.0, h + 420.0 * wob))
        self.net = dict(x=self.x + x0, y=self.y + y0, step=step, lie=lie.astype(np.float32), relief=relief.astype(np.float32))
        return self

    def at(self, what, X, Y):
        N = self.net
        return map_coordinates(N[what], [(Y - N['y']) / N['step'], (X - N['x']) / N['step']], order=1, mode='nearest')

    def height(self, X, Y):
        h = self.read(self.a, X, Y)
        low = S(self.top - 1900.0, self.top - 900.0, h) * S(0.0, 60.0, self.top - h)
        return self.z - (self.top - h) * self.k * self.UP + self.at('relief', X, Y) * low

    def snow(self, X, Y):
        return self.at('lie', X, Y)


HORN = Horn().lay(-930.0, 960.0, -960.0, 520.0, 1.3, 5)                                  # the great peak
RANGE = Horn(170.0, False, 0.85, 1.0, 2.0, 8200.0, 7.35).lay(-3400.0, 3100.0, -1900.0, 1500.0, 3.6, 6)      # its range, twice as far, paler, running off to the left


say('the land laid out')
sc = L.reset()
cam = L.setup_camera(sc)
MATS = LR.materials(stone=('white_sandstone_blocks_02', 'large_sandstone_blocks_01'), tiles=('roof_slates_02',), stone_detail=0.55, stone_patch=0.12, macro=0.16)
MATS[LR.TILES] = LR.surface('tiles', ('roof_slates_02',), detail=1.35, rough=0.9, bump=0.55, grime=0.0, patch=0.22, macro=0.22)
MATS[LR.OPENING] = C.pane_mat(E0=0.62)
M_LAND = LR.ground('slopes', (0.13, 0.115, 0.080), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.165, 0.158, 0.148), grass=('aerial_grass_rock',), grass_col=(0.075, 0.105, 0.040),
                   grass_share=0.75, slope=(0.55, 0.80), rock_scale=9.0, macro=0.30, relief=(5.0, 0.5), rock_var=(30.0, 0.30, 0.45))
M_HILL = LR.ground('hills', (0.050, 0.064, 0.034), soil=('forest_ground_04',), rock=('rock_face',), rock_col=(0.20, 0.19, 0.18), grass=('aerial_grass_rock',), grass_col=(0.045, 0.070, 0.030),
                   grass_share=0.8, slope=(0.45, 0.70), rock_scale=16.0, macro=0.30, relief=(12.0, 0.6))
M_PEAK = C.peak_mat(snow='snow', rock_=((0.058, 0.061, 0.070), (0.190, 0.188, 0.192)))

# ---------------------------------------------------------------------------------------------------------------------
# lamps, and the hands that build
LAMP = dict(arcade=(200.0, 0.0, 0.0), wall=(50.0, 0.12, 30.0), bridge=(150.0, 0.19, 36.0), boat=(26.0, 0.13, 36.0), street=(120.0, 0.17, 34.0), belfry=(300.0, 0.26, 30.0), porch=(130.0, 0.10, 14.0),
            small=(40.0, 0.12, 30.0), rotunda=(320.0, 0.24, 30.0), lantern=(70.0, 0.15, 38.0), terrace=(110.0, 0.16, 34.0), tree=(26.0, 0.13, 38.0), path=(70.0, 0.14, 34.0), far=(420.0, 0.30, 26.0), quay=(46.0, 0.15, 40.0), foot=(84.0, 0.12, 26.0))
LA = L.Lamps()


def lamp(x, y, z, kind, colour):
    w, br, be = LAMP[kind]
    LA.add(x, y, z, w * rnd.uniform(0.85, 1.15), colour, bulb_r=br, bulb_e=be, soft=0.15)


B, B2, B3 = LR.Builder(seed=21), LR.Builder(seed=22), LR.Builder(seed=23)          # the houses; the quays, walls and bridges; the landmarks
H, HB, HM = E.Hands(B, lamp, 31, 0.74), E.Hands(B2, lamp, 32, 0.74), E.Hands(B3, lamp, 33, 0.86)
hr = random.Random(515)


def trace(level, side, step=2.0, y_end=560.0):
    """the line along the slope that lies level metres behind the water, from the far side of the picture to the falls: its points, and which way
    is uphill at each"""
    a = math.radians(47.0 * side)
    r = 200.0
    while float(IN(r * math.sin(a), r * math.cos(a))) < level and r < 520.0:
        r += 0.5
    x, y = r * math.sin(a), r * math.cos(a)
    P, N = [], []
    for _ in range(900):
        for _k in range(3):
            gx, gy = float(INX(x, y)), float(INY(x, y))
            g = max(math.hypot(gx, gy), 0.25)
            d = float(np.clip((level - float(IN(x, y))) / g, -3.0, 3.0))
            x, y = x + d * gx / g, y + d * gy / g
        gx, gy = float(INX(x, y)), float(INY(x, y))
        g = max(math.hypot(gx, gy), 1e-6)
        nx, ny = gx / g, gy / g
        P.append((x, y))
        N.append((nx, ny))
        tx, ty = (ny, -nx) if side < 0 else (-ny, nx)
        x, y = x + tx * step, y + ty * step
        if y > y_end or math.hypot(x, y) > WALL_R + 60.0 or (len(P) > 20 and abs(math.degrees(math.atan2(x, y))) > 48.0):
            break
    return np.array(P), np.array(N)


class Line:
    """a traced line, read by its length"""
    def __init__(self, P, N):
        self.P, self.N = P, N
        self.u = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        self.ln = float(self.u[-1])

    def at(self, u):
        p = [float(np.interp(u, self.u, self.P[:, i])) for i in (0, 1)]
        n = [float(np.interp(u, self.u, self.N[:, i])) for i in (0, 1)]
        g = max(math.hypot(*n), 1e-6)
        return p[0], p[1], n[0] / g, n[1] / g


def free(x, y, r):
    return all(math.hypot(x - a, y - b) > c + r for a, b, c in KEEP)


# ---------- the landmarks ----------
st_p = dict(kind=LR.STONE, col=LR.srgb(0.84, 0.77, 0.64), trim=LR.srgb(0.88, 0.83, 0.74), slate=LR.srgb(0.27, 0.34, 0.44), shut=T.SHUT[0], joinery=T.JOINERY[0], base=LR.srgb(0.70, 0.66, 0.58))
top_p = T.palace(HM, PAL, st_p)
top_s = T.star_house(HM, STARS, dict(st_p, col=LR.srgb(0.87, 0.84, 0.77), trim=LR.srgb(0.90, 0.87, 0.80)))
for (P, h_, nm) in ((PAL, top_p, 'the palace'), (STARS, top_s, 'the house of stars')):
    c = P.p(0.0, 13.0)
    KEEP += [(P.p(a, d)[0], P.p(a, d)[1], 13.0) for a in (-18.0, 0.0, 18.0) for d in (3.0, 16.0)]
    say(nm, 'from %.1f to %.1f degrees up' % tuple(math.degrees(math.atan2(z - L.CAM_H, math.hypot(c[0], c[1]))) for z in (P.z, P.z + h_)))
for (P, wd_, zf) in ((PAL, 52.0, -9.6), (STARS, 50.0, -7.0)):     # lamps on the piers of both terraces' eleven arches: their light runs up and down the stone
    for k in range(0, 12, 2):
        p = P.p(-wd_ / 2.0 + wd_ * k / 11.0, -1.0, zf)
        lamp(p[0], p[1], p[2], 'foot', E.GOLD if k % 4 else E.CANDLE)
st_b = dict(st_p, col=LR.srgb(0.80, 0.72, 0.58))
for (az, r, w, h, sp, dz) in ((-15.4, 352.0, 5.0, 23.0, 11.0, 0.0), (11.6, 372.0, 4.4, 20.0, 10.0, 0.0), (28.6, 356.0, 4.8, 22.0, 10.0, 0.0), (-30.4, 372.0, 4.4, 19.0, 10.0, 0.0)):
    x, y = r * math.sin(math.radians(az)), r * math.cos(math.radians(az))
    z = float(terrace(np.array(x), np.array(y))[1])
    t_ = T.bell_tower(HM, At(x, y, z + dz, -math.atan2(x, y) + 0.15), w, h, sp, st_b)
    KEEP.append((x, y + 2.0, 5.5))
    say('a bell tower at %.1f, its tip %.1f degrees up' % (az, math.degrees(math.atan2(z + t_, r))))

MARKS = tuple(KEEP)                                            # (the landmarks' own ground)

# ---------- the quays ----------
GAPS = []                                                      # where a stream runs out through the quay: (x, y)
for (P, sg) in ((BANK_L, -1.0), (BANK_R, 1.0)):
    q = Line(np.array(P), np.zeros_like(P))
    US = np.arange(0.0, q.ln, 0.5)
    at_ = np.array([q.at(u)[:2] for u in US])
    az_, rr_ = np.degrees(np.arctan2(at_[:, 0], at_[:, 1])), np.hypot(at_[:, 0], at_[:, 1])
    cuts = [float(US[np.argmin(np.abs(az_ - a0 - 0.45 * np.sin(rr_ / 15.0 + a0)))]) for (a0, _) in WEDGE if a0 * sg > 0]
    HALF = 7.4
    runs, run = [], []
    for u in sorted([v for v in np.arange(0.0, q.ln, 9.0) if all(abs(v - c) > HALF + 2.5 for c in cuts)] + [c + d for c in cuts for d in (-HALF, HALF)]):
        if run and any(run[-1] < c < u for c in cuts):
            runs.append(run)
            run = []
        run.append(u)
    runs.append(run)
    for run in runs:
        pts = [q.at(u)[:2] for u in run]
        ends = [any(abs(run[0] - c - HALF) < 0.1 for c in cuts), any(abs(run[-1] - c + HALF) < 0.1 for c in cuts)]
        ok = [p[1] < 470.0 and abs(math.degrees(math.atan2(*p))) < 41.5 for p in pts]
        pts, ends = [p for p, o in zip(pts, ok) if o], [ends[0] and ok[0], ends[1] and ok[-1]]
        if len(pts) < 2:
            continue
        # (at a stream the wall turns the corner and follows it inland)
        inl = lambda p, d: (p[0] + d * float(INX(*p)) / max(math.hypot(float(INX(*p)), float(INY(*p))), 0.2), p[1] + d * float(INY(*p)) / max(math.hypot(float(INX(*p)), float(INY(*p))), 0.2))
        pts = ([inl(pts[0], INLET + 1.5)] if ends[0] else []) + pts + ([inl(pts[-1], INLET + 1.5)] if ends[1] else [])
        T.quay(HB, pts[::-1] if sg > 0 else pts, QUAY, LAKE, rail=False, col=LR.srgb(0.55, 0.52, 0.46), blocks=0.58, lantern=0.62)
    for c in cuts:                                             # a small bridge carries the quay over it
        a, b, m = q.at(c - HALF - 1.6)[:2], q.at(c + HALF + 1.6)[:2], q.at(c)[:2]
        if sg > 0:
            a, b = b, a
        gx, gy = float(INX(*m)), float(INY(*m))
        g_ = max(math.hypot(gx, gy), 0.2)
        gx, gy = gx / g_, gy / g_
        T.stone_bridge(HB, (a[0] + 2.1 * gx, a[1] + 2.1 * gy, QUAY + 0.30), (b[0] + 2.1 * gx, b[1] + 2.1 * gy, QUAY + 0.30), 4.0, 1.5, [(0.11, 0.89, -1.7, 3.9)], LAKE, n=40, bid=0.63, ring=0.42, pier=0.0,
                       col=LR.srgb(0.62, 0.58, 0.50))
        for e in (a, b):
            T.lamp_post(HB, e[0] + 0.5 * gx, e[1] + 0.5 * gy, QUAY + 0.40, 3.6, hr.choice((E.CANDLE, E.GOLD)))
        GAPS.append((m[0], m[1]))
        KEEP.append((m[0] + 4.0 * gx, m[1] + 4.0 * gy, 7.0))
    up = [q.at(u)[:2] for u in np.arange(0.0, q.ln, 9.0)]
    up = [p for p in up if 470.0 <= p[1] < 562.0]
    if sg > 0:
        up = up[::-1]
    T.quay(HB, up, QUAY + 7.1, 4.0, arches=0.0, steps=False, col=LR.srgb(0.55, 0.52, 0.46), blocks=0.70)

# ---------- the bridges ----------
T.stone_bridge(HB, (-47.0, 392.0, 4.2), (51.0, 401.0, 4.2), 7.4, 7.4, [(0.055, 0.305, -0.6, 6.7), (0.350, 0.650, 0.2, 9.7), (0.695, 0.945, -0.6, 6.7)], LAKE, lamps=11.0, bid=0.61, colour=E.CANDLE, col=LR.srgb(0.66, 0.61, 0.52), ring=0.95, blocks=0.62)
for t in (0.3275, 0.6725):                                     # a slender lantern tower on each of the two piers in the water, on the lake's side
    x, y = -47.0 + 98.0 * t, 392.0 + 9.0 * t - 3.9
    T.round_tower(HB, At(x, y, 9.6, 0.0), 1.55, 8.2, 5.6, dict(st_p, col=LR.srgb(0.64, 0.60, 0.52), trim=LR.srgb(0.70, 0.66, 0.57)), 10, sink=13.0, lamp=True)
KEEP += [(-47.0 + 98.0 * t, 392.0 + 9.0 * t, 7.0) for t in np.arange(-0.05, 1.06, 0.1)]
T.stone_bridge(HB, (-53.0, 592.0, 45.2), (56.0, 596.0, 45.2), 6.0, 3.4, [(0.02 + 0.196 * k, 0.176 + 0.196 * k, FALL_Z + 2.5 + 0.9 * math.sin(math.pi * (k + 0.5) / 5), 6.6) for k in range(5)], FALL_Z - 1.0,
               lamps=13.0, bid=0.63, colour=E.CANDLE, col=LR.srgb(0.68, 0.63, 0.54), ring=0.95, blocks=0.80)

# ---------- the town ----------
say('the town')
N_H, ROWS = 0, []
GROUND = []                                                    # (x, y, z): places beside houses, for trees
for side in (-1.0, 1.0):
    for k in range(0, 8):
        s_k = S1 + DS * (k - 1) if k else 0.0
        front = Line(*trace(s_k + (4.6 if k else 8.6), side, y_end=556.0))
        if k:
            wl = Line(*trace(s_k, side, y_end=556.0))
            seg = []
            for u in np.arange(0.0, wl.ln, 4.2):
                x, y, nx, ny = wl.at(u)
                az = math.degrees(math.atan2(x, y))
                n_, z = terrace(np.array(x), np.array(y + 0.0), -0.6)
                ok = int(n_) >= k and math.hypot(x, y) < WALL_R - 9.0 and float(wedge(np.array(x), np.array(y))) < 0.35 and abs(az) < 41.0 and y < float(rim_y(np.array(x))) - 4.0
                ok = ok and all(math.hypot(x - a, y - b) > c - 6.0 for a, b, c in MARKS)
                if ok:
                    seg.append((x, y, float(base_z(y) + step_z(y) * k), nx, ny))
                if (not ok or u + 4.2 >= wl.ln) and seg:
                    if len(seg) > 2:
                        a_ = seg if side < 0 else seg[::-1]
                        T.wall_line(HB, [(p[0], p[1], p[2]) for p in a_], float(step_z(a_[0][1])) + 0.6, 1.0, rail=False)
                        # its parapet, and the street behind it
                        E.bars(B2, [((p[0], p[1], p[2] + 0.55), (q[0], q[1], q[2] + 0.55)) for p, q in zip(a_[:-1], a_[1:])], 0.34, 0.4, LR.STONE, LR.srgb(0.70, 0.67, 0.60), 0.80)
                        E.strip(B2, [(p[0], p[1], p[2] + 0.04) for p in a_], [(p[0] + 5.4 * p[3], p[1] + 5.4 * p[4], p[2] + 0.04) for p in a_], 0.2, LR.STONE, LR.srgb(0.56, 0.54, 0.49))
                    seg = []
            ROWS.append((k, side, wl))
        u = hr.uniform(0.0, 6.0)
        last = False
        while u < front.ln - 4.0:
            w = hr.choice((hr.uniform(5.6, 7.6), hr.uniform(7.0, 9.6), hr.uniform(9.5, 13.5))) if k else hr.choices((hr.uniform(6.0, 8.2), hr.uniform(7.8, 9.6), hr.uniform(10.0, 13.5)), (0.50, 0.34, 0.16))[0]
            x, y, nx, ny = front.at(u + w / 2.0)
            az, r = math.degrees(math.atan2(x, y)), math.hypot(x, y)
            l_ = hr.uniform(8.6, 10.8)
            n_, z = terrace(np.array(x + 1.5 * nx), np.array(y + 1.5 * ny), 0.0)
            z = float(z)
            bad = int(n_) != k or r > WALL_R - 12.0 or abs(az) > 40.5 or float(wedge(np.array(x), np.array(y))) > 0.22 or y > float(rim_y(np.array(x))) - 13.0
            bad = bad or not free(x + nx * l_ / 2, y + ny * l_ / 2, 0.30 * min(w, 8.0))
            bad = bad or hr.random() < (0.03 if k == 0 else 0.05 + 0.50 * float(S(31.0, 39.5, abs(az))))
            if bad:
                GROUND.append((x + nx * hr.uniform(1.0, 6.0), y + ny * hr.uniform(1.0, 6.0), z, k))
                u += hr.uniform(3.0, 6.5)
                last = False
                continue
            fl = hr.choices((3, 4, 5), (0.36, 0.42, 0.22))[0] if k == 0 else hr.choices((2, 3, 4), (0.34, 0.46, 0.20))[0]
            el = math.degrees(math.atan2(z + 3.2 * fl + 5.0, r))
            if abs(az) < 13.5 and el > 7.6:
                fl = 2
            hid = False
            for (P, wd_) in ((PAL, 4.4), (STARS, 4.2)):
                pz = math.degrees(math.atan2(P.x, P.y))
                if abs(az - pz) < wd_ + 0.6 and r < math.hypot(P.x, P.y) + 4.0:
                    while fl > 1 and z + 3.2 * fl + 6.0 > (P.z - 1.0) * r / math.hypot(P.x, P.y):
                        fl -= 1
                    hid = z + 3.2 * fl + 6.0 > (P.z + 1.0) * r / math.hypot(P.x, P.y)
            if hid:
                GROUND.append((x + nx * 3.0, y + ny * 3.0, z, k))
                u += w
                last = False
                continue
            rf = hr.choices(('gable', 'eaves', 'hip'), (0.46, 0.36, 0.18) if k else (0.64, 0.20, 0.16))[0] if w < 9.7 else hr.choices(('eaves', 'hip'), (0.6, 0.4))[0]
            gb = hr.choices(('plain', 'curve', 'step'), (0.62, 0.22, 0.16))[0]
            yaw = math.atan2(-nx, ny) + hr.uniform(-0.05, 0.05)
            near = k == 0 or r < 352.0
            # a quarter where the walls are painted, on the right bank
            stone = None if k or hr.random() < 0.6 else hr.random() < 0.5
            st = T.style(hr, stone)
            tall = T.house(H, At(x + nx * hr.uniform(-0.3, 0.7), y + ny * hr.uniform(-0.3, 0.7), z, yaw), w, l_, fl, rf, st, sink=2.2, detail=2 if near else 1, arcade=(k == 0 and hr.random() < 0.62),
                           gable=gb, turret=hr.choice((-1, 1)) if hr.random() < 0.09 else 0, balcony=0.25 if near else 0.0, sides=(1, -1), lamp=hr.random() < (0.35 if k else 0.5))
            KEEP.append((x + nx * l_ / 2, y + ny * l_ / 2, min(0.5 * math.hypot(w, l_) * 0.86, 5.4)))
            N_H += 1
            u += w + (hr.choice((0.0, 0.0, 0.0, 0.05, 0.1)) if hr.random() < 0.80 else hr.uniform(1.6, 4.5))
# along the falls' brim, on both sides of the bridge: a row that looks out over the whole city, and shorter ones behind it
for side in (-1.0, 1.0):
    for (row, x0, x1, back) in ((0, 36.0, 112.0, 7.0), (1, 98.0, 146.0, 31.0)):
        x_ = x0 + hr.uniform(0, 4)
        while x_ < x1:
            w = hr.uniform(6.4, 9.6)
            x = 1.5 + side * (x_ + w / 2)
            y = float(rim_y(np.array(x))) + back + hr.uniform(-0.5, 0.8)
            z = float(plateau(np.array(x), np.array(y + 3.0)))
            if free(x, y + 5.0, 0.4 * w) and hr.random() < 0.90:
                st = T.style(hr)
                T.house(H, At(x, y, z, -math.atan2(x, y) * 0.55 + side * -0.05), w, hr.uniform(8.6, 10.4), 2, hr.choice(('gable', 'eaves', 'eaves')), st, sink=6.0, detail=1,
                        balcony=0.0, gable=hr.choice(('plain', 'plain', 'curve')), lamp=hr.random() < 0.5)
                KEEP.append((x, y + 5.0, 5.6))
                N_H += 1
            x_ += w + (0.0 if hr.random() < 0.7 else hr.uniform(1.5, 5.0))
say('houses', N_H, 'faces', len(B.f))

# ---------- the lamps of the streets, the boats ----------
q = {}
for side in (-1.0, 1.0):
    ln = Line(*trace(3.0, side, y_end=452.0))
    for u in np.arange(6.0, ln.ln, 14.5):
        x, y, nx, ny = ln.at(u + hr.uniform(-1.0, 1.0))
        if abs(math.degrees(math.atan2(x, y))) < 40.0 and all(math.hypot(x - a, y - b) > 11.0 for (a, b) in GAPS):
            T.lamp_post(HB, x, y, QUAY + 0.25, 3.8, hr.choice((E.CANDLE, E.CANDLE, E.GOLD)))
            KEEP.append((x, y, 0.8))
for (k, side, wl) in ROWS:
    for u in np.arange(hr.uniform(3.0, 16.0), wl.ln, 25.0):
        x, y, nx, ny = wl.at(u + hr.uniform(-4.0, 4.0))
        n_, z = terrace(np.array(x + nx), np.array(y + ny), -0.6)
        if int(n_) == k and abs(math.degrees(math.atan2(x, y))) < 39.0 and float(wedge(np.array(x), np.array(y))) < 0.3 and math.hypot(x, y) < WALL_R - 12.0 and y < float(rim_y(np.array(x))) - 6.0:
            T.lamp_post(HB, x + 0.9 * nx, y + 0.9 * ny, float(z), 3.4, hr.choice((E.CANDLE, E.GOLD, E.GOLD, E.HONEY)), 'path')
for side in (-1.0, 1.0):                                       # boats at their moorings
    ln = Line(*trace(-2.6, side, y_end=440.0))
    u = hr.uniform(4.0, 20.0)
    while u < ln.ln:
        x, y, nx, ny = ln.at(u)
        if abs(math.degrees(math.atan2(x, y))) < 39.0 and not 380.0 < y < 414.0 and all(math.hypot(x - a, y - b) > 13.0 for (a, b) in GAPS):
            T.boat(HB, x, y, LAKE - 0.10, hr.uniform(5.5, 8.0), math.atan2(-nx, ny) + hr.uniform(-0.12, 0.12) + (math.pi if hr.random() < 0.5 else 0.0), lantern=hr.random() < 0.55)
        u += hr.uniform(9.0, 34.0)
for (az, r, yw) in ((-7.6, 262.0, 0.5), (9.4, 236.0, 2.7), (-19.5, 236.0, 0.2), (24.0, 246.0, 3.0)):          # and a few out on the water
    x, y = r * math.sin(math.radians(az)), r * math.cos(math.radians(az))
    T.boat(HB, x, y, L.CAM_H - r * math.tan(math.radians(0.75)) - 0.05, 7.4, yw)
say('lamps', len(LA.items))

# ---------------------------------------------------------------------------------------------------------------------
# the land's meshes
st_ = 1.5 if L.RES < 0.8 else 1.2
xs, ys = np.arange(-345.0, 345.1, st_), np.arange(96.0, 640.0, st_)
MX, MY = np.meshgrid(xs, ys)
MZ = land_h(MX, MY)
F = L.grid_faces(len(ys), len(xs))
F = F[(MZ > LAKE - 1.0).reshape(-1)[F].any(1)]
L.mesh_object('ledges', np.stack([MX, MY, MZ], -1).reshape(-1, 3), F, M_LAND, smooth_shade=True)
hth = np.linspace(-math.radians(50.0), math.radians(50.0), 900)
L.polar_terrain('hills', 0, 0, 0, 0, 0, 0, lambda X, Y: np.where((np.abs(X) < 342.0) & (Y < 636.0), -30.0, np.where(np.hypot(X, Y) < 1010.0, land_h(np.clip(X, -429, 429), np.clip(Y, 41, 1500)), 0.0)) - 0.4, M_HILL,
                ths=hth, rs=np.linspace(500.0, 1010.0, 170))
L.polar_terrain('ridges', 0, 0, 0, 0, 0, 0, far_h, M_HILL, ths=hth, rs=np.concatenate([np.linspace(985.0, 1700.0, 200), np.linspace(1706.0, 3300.0, 200)]))
L.polar_terrain('peaks', 0, 0, 0, 0, 0, 0, lambda X, Y: HORN.height(X, Y) - np.hypot(X, Y) ** 2 / (2 * 6371000.0) - 420.0 * S(3760.0, 3150.0, np.hypot(X, Y)), M_PEAK, attrs=dict(snow=HORN.snow),
                ths=np.linspace(-math.radians(12.5), math.radians(13.0), 1500), rs=np.concatenate([np.linspace(3150.0, 4330.0, 900), np.linspace(4336.0, 4700.0, 60)]))
L.polar_terrain('range', 0, 0, 0, 0, 0, 0, lambda X, Y: RANGE.height(X, Y) - np.hypot(X, Y) ** 2 / (2 * 6371000.0) - 700.0 * S(7300.0, 6300.0, np.hypot(X, Y)), M_PEAK, attrs=dict(snow=RANGE.snow),
                ths=np.linspace(-math.radians(24.0), math.radians(24.0), 1100), rs=np.concatenate([np.linspace(6300.0, 8600.0, 360), np.linspace(8608.0, 10400.0, 120)]))
say('the land')

# ---------- the rocks ----------
RK = C.Rocks(sc, 61)
rr = RK.rnd
# the cliffs behind the city, in two tiers
for tier in (0, 1):
    az = -45.0
    while az < 45.0:
        if -9.4 < az < 9.4:
            az = 9.4
        tz = float(np.interp(az, TOP[:, 0], TOP[:, 1])) + (rr.uniform(-0.9, 0.35) if tier else 0.0)
        r_ = WALL_R + (12.0 if tier else -4.0) + rr.uniform(-7.0, 7.0)
        zt = L.CAM_H + r_ * math.tan(math.radians(tz))
        z0 = 34.0 if tier == 0 else max(34.0, zt - 52.0)
        z1 = min(zt - 3.0, z0 + rr.uniform(38.0, 50.0)) if tier == 0 else zt
        if z1 - z0 > 8.0:
            t = math.radians(az)
            RK.crag(r_ * math.sin(t), r_ * math.cos(t), -t + rr.uniform(-0.35, 0.35), rr.choice(('mount', 'mount', 'mount', 'face2')) if z1 - z0 < 40 else 'mount', z0, z1, rr.uniform(0.80, 1.15), 0.75)
        az += rr.uniform(2.0, 3.6)
# the great falls' horseshoe
x = -78.0
while x < 80.0:
    y = float(rim_y(np.array(x)))
    sl = -0.023 * (x - 1.5)
    mid = abs(x - 1.5) < 27.0
    zt = (FALL_Z + rr.uniform(-1.2, 0.2)) if mid else FALL_Z + rr.uniform(0.5, 3.6)
    RK.crag(x, y - (0.0 if mid else 1.5), math.atan(sl) + rr.uniform(-0.22, 0.22), rr.choice(('mount', 'mount', 'face2')), 2.0, zt, rr.uniform(0.42, 0.62) if mid else rr.uniform(0.55, 0.85), 0.55)
    x += rr.uniform(5.0, 9.0) if mid else rr.uniform(9.0, 14.0)
for (x, zt, w_) in ((-31.0, FALL_Z + 5.5, 0.7), (34.0, FALL_Z + 5.0, 0.7), (-9.4, FALL_Z + 2.4, 0.21), (13.2, FALL_Z + 2.0, 0.19)):          # shoulders on both sides, two heads of rock that part the water
    RK.crag(x, float(rim_y(np.array(x))) - 2.4, rr.uniform(-0.2, 0.2), 'mount', 2.0, zt, w_, 0.55)
for k in range(26):                                            # what has fallen, in the basin
    x, y = rr.uniform(-34.0, 38.0), rr.uniform(556.0, 578.0)
    q_ = rr.uniform(1.6, 5.4)
    RK.place('boulder', x, y, 4.0 - 0.35 * q_, q_ * rr.uniform(0.9, 1.4), q_ * rr.uniform(0.9, 1.3), q_ * rr.uniform(0.7, 1.2), turn=rr.uniform(0, 6.28))
for k in range(11):                                            # the low sill at the river's head, under the first bridge's arches
    x = -29.0 + 6.0 * k + rr.uniform(-1.2, 1.2)
    RK.crag(x, 471.0 + rr.uniform(-2.0, 2.0), rr.uniform(-0.3, 0.3), rr.choice(('face1', 'face2', 'round1')), LAKE - 1.0, 4.0 + rr.uniform(-1.0, 1.2), rr.uniform(0.9, 1.5), 0.7)
# the heights under the palace and the house of stars
for (P, z0, hw, foot_) in ((PAL, 28.0, 29.0, -15.0), (STARS, 36.0, 28.0, -11.0)):
    for tier, (d_, dz0, dz1) in enumerate(((-1.6, 0.0, foot_ + 1.0), (-7.0, -4.0, -20.0), (-3.4, 0.0, foot_ + 3.4))):
        a_ = -hw
        while a_ <= hw:
            p = P.p(a_, d_ + rr.uniform(-1.2, 1.2) + (0.010 if tier < 2 else 0.003) * a_ * a_)          # (the third row keeps to the terrace's front up to its corners)
            RK.crag(p[0], p[1], P.yaw + 0.020 * a_ + rr.uniform(-0.3, 0.3), rr.choice(('mount', 'mount', 'face2', 'face1')), z0 + dz0, P.z + dz1 + rr.uniform(-1.5, 1.0) + (0.8 if tier == 0 else rr.uniform(-6.0, 3.0) if tier == 1 else rr.uniform(-0.6, 1.8)),
                    rr.uniform(0.6, 0.95), 0.55)
            a_ += rr.uniform(6.0, 10.0)
# in the wedges: a step of rock at every terrace, for the streams
STEPS = []
HIGH = {-26.1: (2, 5), 24.4: (1, 4), -34.4: (1, 4), 34.0: (2, 5)}          # (two terraces high: one long fall there instead of two)
for (a0, hw) in WEDGE:
    side = -1.0 if a0 < 0 else 1.0
    for k in range(0, 8):
        s_k = S1 + DS * (k - 1) if k else INLET + 1.2
        r_ = 250.0
        a_ = math.radians(a0)
        while float(IN(r_ * math.sin(a_), r_ * math.cos(a_))) < s_k and r_ < 520.0:
            r_ += 0.5
        a_ = math.radians(a0 + 0.45 * math.sin(r_ / 15.0 + a0))
        x, y = r_ * math.sin(a_), r_ * math.cos(a_)
        if r_ > WALL_R - 8.0 or int(rows_at(a0, y)) < k:
            continue
        z1, z0 = QUAY + 10.0 * k, (QUAY + 10.0 * (k - 1) if k else LAKE)
        high = k in HIGH[a0] and k < 7
        z1 += (10.0 if high else 0.0) + rr.uniform(-1.4, 1.2)
        if k - 1 not in HIGH[a0]:
            STEPS.append((a0, k, x, y, z1, z0))
        for j in range(4):
            u = (j - 1.5) * 4.6 + rr.uniform(-0.9, 0.9)
            RK.crag(x + u * math.cos(a_), y - u * math.sin(a_) + abs(j - 1.5) * -0.8, -a_ + rr.uniform(-0.35, 0.35), rr.choice(('mount', 'face2', 'face1', 'face1')), z0 - 2.0, z1 + rr.uniform(-1.6, 0.4) + 0.9 * abs(j - 1.5),
                    rr.uniform(0.8, 1.2) * (0.6 if high else 1.0), 0.6 * (0.6 if high else 1.0))
        for j in range(4):
            q_ = rr.uniform(1.0, 2.6)
            RK.place('boulder', x + rr.uniform(-9, 9), y - rr.uniform(3.0, 8.0), z0 - 0.3 * q_, q_ * 1.2, q_ * 1.1, q_ * 0.8, turn=rr.uniform(0, 6.28))
# the wild shores at both ends of the city
for sg in (-1.0, 1.0):
    az = 40.6
    while az < 47.0:
        t = math.radians(sg * az)
        r_ = 292.0 + rr.uniform(-3.0, 4.0)
        RK.crag(r_ * math.sin(t), r_ * math.cos(t), -t + rr.uniform(-0.4, 0.4), rr.choice(('mount', 'face2')), LAKE - 0.5, rr.uniform(14.0, 30.0), rr.uniform(0.7, 1.0), 0.8)
        az += rr.uniform(1.6, 2.6)
for rd in range(6):
    bpy.context.view_layer.update()
    dg_ = bpy.context.evaluated_depsgraph_get()
    spots = []
    for el in np.arange(0.4, 14.8, 0.5):
        for az in np.arange(-43.0, 43.1, 0.5):
            a_, e_ = math.radians(az + rr.uniform(-0.2, 0.2)), math.radians(el + rr.uniform(-0.2, 0.2))
            ok, p, nr, _, ob, _ = sc.ray_cast(dg_, (0.0, 0.0, L.CAM_H), (math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)))
            if ok and ob.name == 'ledges' and nr[2] < 0.60 and math.hypot(p[0], p[1]) < 640.0 and (rd < 3 or math.hypot(p[0], p[1]) > 452.0 or (abs(az - 0.2) < 6.0 and p[1] > 405.0)):
                spots.append((math.degrees(a_), math.degrees(e_), tuple(p), tuple(nr)))
    rr.shuffle(spots)
    new = []
    for (az, el, p, nr) in spots:
        r_ = math.hypot(p[0], p[1])
        q_ = float(IN(p[0], p[1]))
        n_ = float(terrace(np.array(p[0]), np.array(p[1]), 1.7)[1])
        town_ = r_ < WALL_R - 10.0 and float(wedge(np.array(p[0]), np.array(p[1]))) < 0.3 and p[2] < n_ + 1.0 and p[1] < float(rim_y(np.array(p[0]))) - 3.0
        if town_ and not (abs(az - 0.2) < 6.0 and p[1] > 405.0):                                              # (a terrace's own step: its wall stands before it)
            continue
        if p[2] < 24.0 and not free(p[0], p[1], -1.6):                                                        # (a house stands there: the rock would show in its arcade)
            continue
        hz = rr.uniform(9.0, 20.0) * (1.0 - 0.22 * min(rd, 2)) * min(r_ / 300.0, 1.5)
        g = math.degrees(hz / r_)
        if any(abs(az - a) < 0.50 * (g + q) and abs(el - e) < 0.46 * (g + q) for (a, e, q) in new):
            continue
        ln = math.hypot(nr[0], nr[1])
        if ln < 0.2 or nr[1] > 0.25:
            continue
        z0, z1 = p[2] - 0.52 * hz, p[2] + 0.48 * hz
        for (P, h_) in ((PAL, 0.0), (STARS, 0.0)):
            c = P.p(0.0, 10.0)
            if math.hypot(p[0] - c[0], p[1] - c[1]) < 36.0:
                z1 = min(z1, P.z - 10.0)
        if p[1] > float(rim_y(np.array(p[0]))) - 6.0 and abs(p[0]) < 170.0:
            z1 = min(z1, float(plateau(np.array(p[0]), np.array(p[1] + 8.0))) + 0.5)
        if z1 - z0 < 3.5:
            continue
        ux, uy = nr[0] / ln, nr[1] / ln
        RK.crag(p[0] + ux * 0.06 * hz, p[1] + uy * 0.06 * hz, math.atan2(ux, -uy) + rr.uniform(-0.45, 0.45), rr.choices(('mount', 'face2', 'face1', 'round1'), (0.44, 0.24, 0.20, 0.12))[0], z0, z1,
                rr.uniform(0.9, 1.45), 0.62, lean=-0.7 * math.asin(max(-1.0, min(1.0, nr[2]))))
        new.append((az, el, g))
    print('  bare faces', len(spots), 'rocks set', len(new), flush=True)
say('rocks', RK.n)

# ---------- the waters ----------
# (measured on the bare rock, before any tree stands on it; land_water.py lets them fall over the finished render)
SP = land_springs.Springs(sc, L.CAM_H, el_low=-0.75, far=1000.0, step=0.09 if MODE == 'look' else 0.045)


def lead(kind, az, half, near, far, w, q, v0, foot, seed, hi=15.2, lo=0.4):
    """a stream that leaves by the lowest notch of the rock that stands between near and far, about this bearing"""
    e = SP.notch(lambda a: SP.rim(a, near, far, hi, lo), az, half)
    if e is None or L.CAM_H + e[2] * math.tan(math.radians(e[1])) < foot + 3.5:
        print('   no rock for a stream at %.1f' % az, flush=True)
        return None
    SP.spring(kind, e[0], e[1], e[2], w, q, v0, foot, seed)
    return e


# the great falls, in three strands between their two heads of rock; and the river's low sill below them
for k, (az, hf, w, q_) in enumerate(((-1.75, 0.45, 13.0, 1.1), (0.18, 0.45, 17.0, 1.3), (1.55, 0.22, 7.0, 0.95), (2.38, 0.22, 6.0, 0.9))):
    lead('r', az, hf, 535.0, 612.0, w, q_, 2.4, 3.6, 110 + k, hi=4.7, lo=2.0)
for k, (az, hf, w, q_) in enumerate(((-2.45, 0.35, 6.0, 1.1), (-0.40, 0.40, 8.5, 1.5), (1.95, 0.40, 7.0, 1.2))):
    lead('r', az, hf, 452.0, 492.0, w, q_, 1.7, LAKE, 130 + k, hi=1.6, lo=-0.2)
# down the wedges: over the cliff behind the city, then from terrace to terrace, and out under the quay; no two of its falls as wide, here and
# there in two strands
wr = random.Random(33)
for n_, (a0, hw) in enumerate(WEDGE):
    st_k = [t for t in STEPS if t[0] == a0]
    big = abs(a0) < 30.0
    top_ = max(st_k, key=lambda t: t[1])
    lead('p', a0, 0.9, 466.0, 560.0, 3.6 if big else 2.8, 1.2 if big else 1.0, 2.2, top_[4] + 0.4, 50 + n_, lo=math.degrees(math.atan2(top_[4] + 6.0, WALL_R)))
    for (_, k, x, y, z1, z0) in st_k:
        r_ = math.hypot(x, y)
        w = wr.uniform(2.4, 4.8) * (1.0 if big else 0.8)
        e_ = lead('e', math.degrees(math.atan2(x, y)) + wr.uniform(-0.3, 0.3), 0.45, r_ - 9.0, r_ + (10.0 if k else 3.4), w, (0.75 + 0.1 * w) * (1.0 if big else 0.85), 1.8, z0 + 0.4 if k else LAKE, 70 + 10 * n_ + k, lo=-0.3)
        if e_ and w < 3.7:                                     # a narrow one has a thinner thread beside it
            d_ = (w / 2.0 + wr.uniform(1.6, 3.0)) / r_ * 57.3 * wr.choice((-1.0, 1.0))
            lead('e', e_[0] + d_, 0.12, r_ - 9.0, r_ + 10.0, wr.uniform(0.9, 1.5), 0.55, 1.5, z0 + 0.4 if k else LAKE, 170 + 10 * n_ + k, lo=-0.3)
for w in SP.waters:
    print('   %s az %6.2f el %5.2f r %4.0f z %5.1f to %5.1f w %.1f' % (w['kind'], w['az'], w['el'], w['r'], w['z'], w['foot'], w['w']), flush=True)
say('streams', len(SP.waters))
az_, el_ = (LR.SUN_AZ, LR.SUN_EL) if DAY else MOON_AT
if MODE not in ('look', 'check'):
    SP.light(az_, el_, np.arange(-320.0, 320.1, 8.0), np.arange(180.0, 761.0, 10.0), np.array([-2.0, 0.6, 3.0, 7.0, 12.0, 18.0, 26.0, 36.0, 48.0, 62.0, 80.0, 104.0]))
# banks of mist: bearing, how far, the height of their foot, half width, half depth, how high, how thick (1/m), their billows' size (m), how worn
BANKS = (
    # beyond the falls, up the valley to the foot of the peak
    (0.0, 860.0, 42.0, 120.0, 100.0, 26.0, 0.006, 60.0, 0.85), (-2.5, 1450.0, 72.0, 260.0, 200.0, 60.0, 0.0028, 110.0, 0.78), (3.0, 2150.0, 110.0, 420.0, 260.0, 90.0, 0.0022, 150.0, 0.75),
    # in the basin, and down the river
    (0.0, 545.0, 2.0, 36.0, 26.0, 14.0, 0.010, 20.0, 0.92), (1.0, 500.0, 1.0, 34.0, 26.0, 8.0, 0.009, 14.0, 1.00), (0.5, 436.0, -3.0, 30.0, 26.0, 5.0, 0.008, 9.0, 1.15),
    # behind the upper town, before its cliffs
    (-28.5, 478.0, 72.0, 46.0, 14.0, 22.0, 0.013, 22.0, 0.95), (-23.4, 474.0, 66.0, 30.0, 14.0, 18.0, 0.012, 20.0, 0.95),
    (24.6, 474.0, 68.0, 32.0, 14.0, 20.0, 0.012, 20.0, 0.95), (30.0, 478.0, 74.0, 46.0, 14.0, 22.0, 0.013, 22.0, 0.95),
    # over the lake: thin, low, torn
    (-36.0, 262.0, -0.5, 30.0, 12.0, 4.5, 0.010, 8.0, 1.28), (36.0, 262.0, -0.5, 30.0, 12.0, 4.5, 0.010, 8.0, 1.28), (-17.5, 256.0, -0.5, 26.0, 9.0, 2.6, 0.006, 6.0, 1.32), (15.5, 259.0, -0.5, 26.0, 9.0, 2.6, 0.006, 6.0, 1.32),
)


def save_water():
    """what land_water.py needs of the scene (net: where the lamps' light is measured, in steps of 4 m)"""
    SP.save(OUT, LA.items, BANKS, DAY, bed=LAKE, net=(150, 112, 28, -300.0, 200.0, -4.0, 4.0), near=dict(r=430.0), thin=0.45)


def veils(x, y, z, h, wide=0.30):
    """whether what stands here, h high, would hide a stream from the eye, or stand in it"""
    r, az = math.hypot(x, y), math.degrees(math.atan2(x, y))
    for w in SP.waters:
        if abs(az - w['az']) * r / 57.3 > 0.55 * w['w'] + wide * h:
            continue
        if r > w['r'] + 3.0:
            continue
        lo, hi = max(w['foot'], LAKE) - L.CAM_H, w['z'] - L.CAM_H
        if (z + h - L.CAM_H) * w['r'] / r > lo + 0.22 * (hi - lo) and (z - L.CAM_H) * w['r'] / r < hi + 0.5:
            return True
    return False


if MODE == 'check':
    B.obj('houses', MATS)
    B2.obj('walls', MATS)
    B3.obj('landmarks', MATS)
    sys.exit(0)
# ---------------------------------------------------------------------------------------------------------------------
# the trees
bpy.context.view_layer.update()
DG = bpy.context.evaluated_depsgraph_get()                     # (the land and the rocks alone: no house stands yet)


def seen(az, el):
    """what the eye sees of the land and the rocks at (az, el) (degrees): how far (over the ground), how high, how it faces up; or None"""
    a_, e_ = math.radians(az), math.radians(el)
    ok, p, nr, _, ob, _ = sc.ray_cast(DG, (0.0, 0.0, L.CAM_H), (math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)))
    return (math.hypot(p[0], p[1]), p[2], nr[2]) if ok else None


def ground_at(x, y, top_=260.0):
    ok, p_, _, _, _, _ = sc.ray_cast(DG, (x, y, top_), (0.0, 0.0, -1.0))
    return p_[2] if ok else None


tr = random.Random(909)
n_t = dict(fir=0, broad=0, bush=0, far=0)
HUNG = []
if TREES:
    say('the trees')
    TP = C.Trees(sc)

    def broad():
        """a broad tree and its colours: greens, from deep to silver; a few already turning"""
        k = tr.choice(('jac', 'tree1', 'tree2', 'tree3', 'jac'))
        if tr.random() < 0.10:
            return k, (tr.uniform(0.42, 0.45), 1.05, 1.45)
        return k, (tr.uniform(0.485, 0.535), tr.uniform(0.70, 0.95), tr.uniform(0.85, 1.35))

    def fir(light=0.3):
        return 'fir', (tr.uniform(0.48, 0.51), 0.95, tr.uniform(1.6, 2.1) if tr.random() < light else tr.uniform(1.05, 1.5))

    def room_at(x, y, z, hi=15.0, lo=7.7):
        """how tall a tree may stand here: under the picture's top, and out of the words' part of the sky"""
        az = abs(math.degrees(math.atan2(x, y)))
        return math.hypot(x, y) * math.tan(math.radians(lo + (hi - lo) * float(S(12.8, 15.6, az)))) - z

    def before(x, y, z, h):
        """whether a tree here would hide the palace or the house of stars"""
        r, az = math.hypot(x, y), math.degrees(math.atan2(x, y))
        for (P, wd_) in ((PAL, 4.2), (STARS, 4.0)):
            rp = math.hypot(P.x, P.y)
            if abs(az - math.degrees(math.atan2(P.x, P.y))) < wd_ and r < rp + 3.0 and z + h > (P.z + 1.0) * r / rp:
                return True
        return False

    def plant(kt, x, y, z, h, lean=0.05, squash=1.0, what='broad'):
        h = min(h, room_at(x, y, z))
        if h < 2.6 or before(x, y, z, h) or veils(x, y, z, h):
            return False
        TP.place(kt, x, y, z - 0.3, h, tr.uniform(0, 6.28), tr.uniform(0.0, lean), squash=squash)
        n_t[what] += 1
        return True

    def bush(x, y, z, h):
        if veils(x, y, z, h, 0.6):
            return
        TP.place(tr.choice(('bush1', 'bush2', 'bush3')), x, y, z - 0.2, h, tr.uniform(0, 6.28), tr.uniform(0.0, 0.2), squash=tr.uniform(1.0, 1.5), tint=(tr.uniform(0.48, 0.52), tr.uniform(0.7, 1.0), tr.uniform(0.8, 1.2)))
        n_t['bush'] += 1
    HITS = []
    for k in range(3400):
        az = tr.choice((-1, 1)) * tr.uniform(4.0, 44.0)
        h_ = seen(az, tr.uniform(0.6, 14.6))
        if h_ is not None and h_[0] < 700.0 and h_[2] > 0.10:
            HITS.append((az, h_))
    w_ = np.random.RandomState(7)
    tth = w_.uniform(-math.radians(47.0), math.radians(47.0), 7000)
    trr = np.concatenate([w_.uniform(WALL_R - 44.0, WALL_R + 26.0, 5200), w_.uniform(500.0, 640.0, 1800)])
    TOPZ = [ground_at(r * math.sin(t), r * math.cos(t)) for t, r in zip(tth, trr)]
    # along the quays, between the lamps
    for side in (-1.0, 1.0):
        ln = Line(*trace(4.4, side, y_end=452.0))
        for u in np.arange(13.2, ln.ln, 14.5):
            x, y, nx, ny = ln.at(u + tr.uniform(-1.6, 1.6))
            if tr.random() < 0.62 and abs(math.degrees(math.atan2(x, y))) < 41.0:
                plant(broad(), x, y, QUAY, tr.uniform(4.6, 7.4), 0.04)
    # on the terraces: at the walls' edges, in the gaps between the houses, behind them
    for (k, side, wl) in ROWS:
        for u in np.arange(tr.uniform(0.0, 9.0), wl.ln, 8.0):
            x, y, nx, ny = wl.at(u + tr.uniform(-3.0, 3.0))
            n_, z = terrace(np.array(x + nx), np.array(y + ny), -0.6)
            if int(n_) != k or math.hypot(x, y) > WALL_R - 6.0 or float(wedge(np.array(x), np.array(y))) > 0.5 or y > float(rim_y(np.array(x))) - 5.0:
                continue
            q_ = tr.random()
            if q_ < 0.24:
                plant(broad(), x + 1.5 * nx, y + 1.5 * ny, float(z), tr.uniform(4.2, 7.6), 0.05)
            elif q_ < 0.62:
                bush(x + 0.5 * nx, y + 0.5 * ny, float(z) + 0.5, tr.uniform(0.9, 2.0))
            # behind the houses of the row below, against this wall
            if tr.random() < 0.30:
                plant(broad() if tr.random() < 0.8 else fir(), x - 2.6 * nx, y - 2.6 * ny, float(z) - 10.0, tr.uniform(8.5, 13.5), 0.04)
    for (x, y, z, k) in GROUND:
        if math.hypot(x, y) > WALL_R + 4.0:
            continue
        zz = ground_at(x, y)
        if zz is None or zz < 0.5:
            continue
        for j in range(tr.choice((1, 1, 2))):
            dx, dy = tr.uniform(-3.0, 3.0), tr.uniform(-2.5, 4.0)
            if tr.random() < 0.68:
                if plant(broad(), x + dx, y + dy, zz, tr.uniform(5.5, 11.0), 0.05):
                    HUNG.append((x + dx, y + dy, zz, 6.0))
            else:
                plant(fir(), x + dx, y + dy, zz, tr.uniform(8.0, 14.0), 0.02, tr.uniform(0.6, 0.9), 'fir')
        bush(x + tr.uniform(-4, 4), y + tr.uniform(-3, 3), zz, tr.uniform(1.0, 2.4))
    # on every rock the eye sees: what can hold there
    for (az, h_) in HITS:
        t = math.radians(az)
        x, y = (h_[0] - 0.3) * math.sin(t), (h_[0] - 0.3) * math.cos(t)
        wd = float(wedge(np.array(x), np.array(y))) if y < 640 else 0.0
        if wd > 0.75 or not free(x, y, -1.5):
            continue
        if h_[2] > 0.66 and tr.random() < 0.55:
            plant(fir() if tr.random() < 0.55 else broad(), x, y, h_[1], tr.uniform(5.0, 11.0), 0.04, tr.uniform(0.7, 1.0), 'far')
        elif tr.random() < 0.75:
            bush(x, y, h_[1], tr.uniform(0.9, 2.6))
    # at the foot of the palace's and the star house's terraces: bushes, and here and there a tree, so that the stone grows out of the hill
    for (P, foot_, hw) in ((PAL, -15.0, 27.0), (STARS, -11.0, 26.0)):
        for a_ in np.arange(-hw, hw + 0.1, 1.9):
            q_ = P.p(a_ + tr.uniform(-0.7, 0.7), -2.2 - tr.uniform(0.0, 2.6))
            zz = ground_at(q_[0], q_[1])
            if zz is None:
                continue
            zz = min(max(zz, P.z + foot_ - 2.6), P.z + foot_ + 2.2)
            TP.place(tr.choice(('bush1', 'bush2', 'bush3')), q_[0], q_[1], zz - 0.4, tr.uniform(2.0, 3.8), tr.uniform(0, 6.28), tr.uniform(0.0, 0.15), squash=tr.uniform(1.0, 1.5), tint=(tr.uniform(0.48, 0.52), tr.uniform(0.7, 1.0), tr.uniform(0.8, 1.2)))
            n_t['bush'] += 1
    # above the town, along the cliffs' tops and shelves, round the brim of the falls
    for t, r, zt_ in zip(tth, trr, TOPZ):
        x, y = r * math.sin(t), r * math.cos(t)
        if zt_ is None or zt_ < 8.0 or not free(x, y, 0.6) or (abs(x - 1.5) < 26.0 and y > 540.0) or float(wedge(np.array(x), np.array(y))) > 0.6:
            continue
        if tr.random() < 0.62:
            plant(fir(), x, y, zt_, tr.uniform(7.0, 15.0), 0.03, tr.uniform(0.65, 0.95), 'far')
        else:
            plant(broad(), x, y, zt_, tr.uniform(6.0, 11.0), 0.05, 1.0, 'far')
    # the upper valley and the ridges beyond
    frs = np.random.RandomState(12)
    hr_, ht_ = np.concatenate([frs.uniform(640.0, 1010.0, 3200), frs.uniform(1010.0, 2700.0, 11000)]), frs.uniform(-math.radians(15.0), math.radians(15.0), 14200)
    HX, HY = hr_ * np.sin(ht_), hr_ * np.cos(ht_)
    HZ = np.where(hr_ < 1005.0, land_h(np.clip(HX, -429, 429), HY), far_h(HX, HY))
    for x, y, z, r in zip(HX, HY, HZ, hr_):
        if r < 1005.0 and abs(x - 1.5) < 30.0:
            continue
        TP.place(fir(0.1), x, y, z - 1.0, min(tr.uniform(8.0, 15.0) * (1.0 + 0.9 * float(S(1000.0, 2400.0, r))), max(room_at(x, y, z, 15.0, 5.0), 4.0)), tr.uniform(0, 6.28), 0.0, squash=tr.uniform(0.9, 1.4))
        n_t['far'] += 1
    # a few lanterns hung in the gardens' trees
    k_l = 0
    for (x, y, z, h_) in HUNG:
        if tr.random() < 0.34:
            r = math.hypot(x, y)
            lamp(x - x / r * 2.2 + tr.uniform(-1, 1), y - y / r * 2.2, z + tr.uniform(2.0, 3.6), 'tree', tr.choice((E.GOLD, E.CANDLE, E.HONEY)))
            k_l += 1
    say('trees', n_t, 'placed', TP.n, 'lanterns in them', k_l)
B.obj('houses', MATS)
B2.obj('walls', MATS)
B3.obj('landmarks', MATS)
LA.build(sc)
say('built: lamps', len(LA.items))

# ---------------------------------------------------------------------------------------------------------------------
# the light
moon = L.sun(sc, MOON_AT[0], MOON_AT[1], 0.0, colour=(0.72, 0.81, 1.0, 1.0), angle_deg=0.55)
moon['on'] = 1.35
bg = L.setup_world(sc, (0.012, 0.018, 0.038, 1.0), 1.0)
nfc = sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH' and o.data.users == 1)
print('  own meshes: %d faces; lamps %d' % (nfc, len(LA.items)), flush=True)
json.dump(dict(scene='starlight', haze_km=6.0, moon_colour=(0.72, 0.81, 1.0)), open(os.path.join(OUT, 'info.json'), 'w'))
if MODE == 'look':
    from mathutils import Vector
    L.render_settings(sc)
    c = sc.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 4, 2, 1, 14
    az_, el_ = (LR.SUN_AZ, LR.SUN_EL) if DAY else MOON_AT
    ob = [o for o in bpy.data.objects if o.data == moon][0]
    ob.rotation_euler = Vector((math.sin(math.radians(az_)) * math.cos(math.radians(el_)), math.cos(math.radians(az_)) * math.cos(math.radians(el_)), math.sin(math.radians(el_)))).to_track_quat('Z', 'Y').to_euler()
    moon.energy = 4.2 if DAY else 0.16
    moon.color = LR.SUN_COL if DAY else (0.70, 0.80, 1.0)
    bg.inputs['Color'].default_value = (0.42, 0.56, 0.86, 1.0) if DAY else (0.020, 0.030, 0.062, 1.0)
    bg.inputs['Strength'].default_value = 0.62 if DAY else 0.75
    L.set_switches(0.0 if DAY else 1.0, 0.0 if DAY else 1.0)
    LR.set_spill(not DAY)
    LA.set(not DAY)
    if not DAY:
        for ld in LA.data.values():
            ld.energy = ld['on'] * 0.30
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '8'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    L.render_to(sc, os.path.join(OUT, 'look_%s.png' % ('day' if DAY else 'night')), int(os.environ.get('LOOK_SPP', '12')), True)
    sys.exit(0)
save_water()
if MODE == 'measure':
    sys.exit(0)
LR.render_all(sc, OUT, moon, bg, 0.9, LA, SPP)
