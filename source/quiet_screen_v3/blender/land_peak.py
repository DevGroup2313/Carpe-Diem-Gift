"""land_peak.py: the great snowy mountain behind the city of starlight (26 December 2026), rendered by itself.

In almost all the pictures the owner gave for this city one great peak towers over the valley and fills the sky between its slopes. It stands
here alone, seen by the same eye as the town, so that it can have the light that shows it best (a moon at its left, as the page's own moon hangs)
and so that no edge of a roof or a tree in the town's render is mixed with its snow. land_over.py lays it behind the town.

usage: land_peak.py OUT quick|draft|final (LAND_DAY=1 for the day; LAND_RES for the size)
For trials, by the environment: HORN="side,mirrored,k,up,az,dist,el"  LIE="from,to" (how readily snow lies)  LIGHT_AT="az,el" """
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from scipy.ndimage import gaussian_filter, map_coordinates
import land_lib as L
import land_real as LR
import land_crag as C

LR.install()
LR.SUN_COL = (1.0, 0.82, 0.60)                                 # by day: the town's own warm sun of the late afternoon
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_peak'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'final'
DAY = os.environ.get('LAND_DAY') == '1'
SPP = dict(quick=dict(moon=12, depth=2), draft=dict(moon=28, depth=2)).get(MODE, dict(moon=96, depth=6))
os.makedirs(OUT, exist_ok=True)
nz, nz2 = L.Noise(83), L.Noise(1409)
S = L.smooth
E_ = os.environ.get
nums = lambda s: [float(x) for x in s.split(',')]


# the ground of a real massif, measured (get_heights.py: U.S. Geological Survey, public domain), seen from an unusual side, mirrored and scaled,
# so that it is no known place but has a real mountain's ridges, faces and gullies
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


side, hand, k, up, az, dist, el = nums(E_('HORN', '118,1,0.70,1.28,0.5,5200,15.2'))
PEAK = Horn(side, hand > 0.5, k, up, az, dist, el).lay(-2100.0, 2100.0, -1900.0, 600.0, 2.0 if MODE != 'quick' else 2.8, 5)
sc = L.reset()
L.setup_camera(sc)
M_PEAK = C.peak_mat(lie_=tuple(nums(E_('LIE', '0.67,0.81'))), snow='snow', rock_=((0.050, 0.054, 0.064), (0.165, 0.165, 0.172)))
fine = 1.0 if MODE != 'quick' else 0.55
L.polar_terrain('peak', 0, 0, 0, 0, 0, 0, lambda X, Y: PEAK.height(X, Y) - np.hypot(X, Y) ** 2 / (2 * 6371000.0) - 700.0 * S(4300.0, 3350.0, np.hypot(X, Y)), M_PEAK, attrs=dict(snow=PEAK.snow),
                ths=np.linspace(-math.radians(24.0), math.radians(24.0), int(2300 * fine)), rs=np.concatenate([np.linspace(3350.0, 5500.0, int(1400 * fine)), np.linspace(5506.0, 6200.0, int(90 * fine))]))
LIGHT_AT = nums(E_('LIGHT_AT', '258,30' if DAY else '285,30'))
LR.SUN_AZ, LR.SUN_EL = LIGHT_AT
moon = L.sun(sc, LIGHT_AT[0], LIGHT_AT[1], 0.0, colour=(0.72, 0.81, 1.0, 1.0), angle_deg=0.55)
moon['on'] = 1.35
bg = L.setup_world(sc, (0.012, 0.018, 0.038, 1.0), 1.0)
json.dump(dict(scene='peak', haze_km=6.0, moon_colour=(0.72, 0.81, 1.0)), open(os.path.join(OUT, 'info.json'), 'w'))
LR.render_all(sc, OUT, moon, bg, 0.9, L.Lamps(), SPP)
