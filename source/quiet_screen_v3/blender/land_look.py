"""The landscape as the Quiet Screen will show it at night (version 5: the moon's light in colour).

python land_look.py OUT_DIR/channels.npz out.png [world=starlit|elven] [km=0.03] [kg=4] [ke=1.25] [dome=1] [expo=1]
                    [haze_km=...] [crop=x0,x1,y0,y1] [stars=1] [grain=1] [cut=1]

writes out.png (the band, its empty top cut unless cut=0) and out_1to1.png (the middle, one point of the render to one point of the
picture). crop: the part of the band a test render covered (LAND_CROP's numbers; read from LAND_CROP when not given).

The sums, in order (the Quiet Screen does the same):
  1. the night sky behind the land: from the colour overhead to the colour of the air low down; faint stars
  2. the land in the moon's light, in colour, set so its brightest moonlit faces stand at km
  3. the lamps' light on everything (times kg), and the lamps and lit windows themselves (times ke)
  4. the air: with distance the land fades towards the colour of the air low down (haze_km: the distance at which it
     has faded by 1 - 1/e), and the lights dim a little
  5. the glow of the city's lights in the night air: their light spread wide over the sky and the land near them
  6. a small soft halo round each bright light (as the eye and a lens see one)
  7. a film's curve (a soft toe in the dark, bright lights rolling off without a hard edge) and a faint grain
"""
import sys, os, json, glob
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

args = [a for a in sys.argv[1:] if '=' not in a]
opts = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
src, out = args[0], args[1]
world = opts.get('world', 'starlit')
km = float(opts.get('km', 0.030))
kg = float(opts.get('kg', 4.0))
ke = float(opts.get('ke', 1.25))
dome = float(opts.get('dome', 1.0))
expo = float(opts.get('expo', 1.0))
if 'crop' in opts:
    crop = [float(v) for v in opts['crop'].split(',')]
elif os.environ.get('LAND_CROP'):
    crop = [float(v) for v in os.environ['LAND_CROP'].split(',')]
else:
    crop = [0.0, 1.0, 0.0, 1.0]
haze_km = 9.0
here = os.path.dirname(os.path.abspath(src))
for mp in glob.glob(os.path.join(here, '*_meta.json')) + glob.glob(os.path.join(here, 'info.json')):
    haze_km = float(json.load(open(mp)).get('haze_km', haze_km))
haze_km = float(opts.get('haze_km', haze_km))

d = {k: v.astype(np.float32) for k, v in np.load(src).items()}
A, D = d['A'], d['D']
H, W = A.shape
Wfull = W / (crop[1] - crop[0])
s = Wfull / 4096.0                                   # blur widths are given for a band 4096 points across
c = lambda h: np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]) ** 2.2
if world == 'elven':
    zen, mid, hz = c('#060d16'), c('#0f2233'), c('#1e3a4c')
else:
    zen, mid, hz = c('#0a0820'), c('#1d1546'), c('#2e2459')
el = 21.75 - (crop[2] + (np.arange(H) + 0.5) / H * (crop[3] - crop[2])) * 22.5
EL = el[:, None] * np.ones((1, W))

# 1: the sky
t = np.clip(EL / 20.0, 0, 1)[..., None] ** 0.62
sky = mid * (1 - t) + zen * t
sky = sky + (hz - sky) * np.exp(-np.maximum(EL, 0) * 0.75)[..., None] * 0.45
if opts.get('stars', '1') == '1':
    rs = np.random.RandomState(7)
    n = int(W * H * 0.0016)
    ys, xs = rs.randint(0, H, n), rs.randint(0, W, n)
    b = rs.exponential(1.0, n) ** 1.6 * 0.004
    st = np.zeros((H, W), np.float32)
    np.add.at(st, (ys, xs), b)
    st = gaussian_filter(st, 0.55) * 3.0
    st *= np.clip(EL / 8.0, 0, 1) ** 1.5
    sky = sky + st[..., None] * np.array([0.92, 0.95, 1.0])

# 2: the land in the moon's light, in colour
if 'Mr' in d:
    M = np.stack([d['Mr'], d['Mg'], d['Mb']], -1)
else:
    M = d['S'][..., None] * np.array([0.70, 0.70, 1.0])
lum = 0.2126 * M[..., 0] + 0.7152 * M[..., 1] + 0.0722 * M[..., 2]
p99 = np.percentile(lum[A > 0.5], 99.5) if (A > 0.5).any() else 1.0
land = M / p99 * km

# 3, 4: the lights, dimmed a little with distance; the air over the land
att = np.where(A > 0.02, np.exp(-np.minimum(D, 60.0) / 28.0), 1.0)[..., None]
G = np.stack([d['Gr'], d['Gg'], d['Gb']], -1) * kg * att
E = np.stack([d['Er'], d['Eg'], d['Eb']], -1) * ke * att
f = (1 - np.exp(-np.minimum(D, 60.0) / haze_km))[..., None]
land = land * (1 - f) + hz * 0.95 * f * A[..., None]
G = G * (1 - 0.6 * f)

# 5: the city's glow in the air; 6: halos round the bright lights
Ls = G + E
glow = np.zeros_like(Ls)
for (sg, k) in ((40.0, 0.050), (140.0, 0.030)):
    for i in range(3):
        glow[..., i] += k * gaussian_filter(Ls[..., i], sg * s, mode='nearest')
halo = np.zeros_like(E)
for (sg, k) in ((1.1, 0.16), (3.5, 0.040), (12.0, 0.012)):
    for i in range(3):
        halo[..., i] += k * gaussian_filter(E[..., i], sg * s, mode='nearest')
img = sky * (1 - A[..., None]) + land + G + E + halo + glow * dome

# 7: the film's curve and grain
def hable(x):
    a, b, c_, d_, e, f_ = 0.15, 0.50, 0.10, 0.20, 0.02, 0.30
    return (x * (a * x + c_ * b) + d_ * e) / (x * (a * x + b) + d_ * f_) - e / f_
y = hable(img * 2.6 * expo) / hable(11.2)
y = np.clip(y, 0, 1) ** (1 / 2.2)
if opts.get('grain', '1') == '1':
    g = np.random.RandomState(11).normal(0.0, 0.0045, (H, W))[..., None]
    y = y + g
im = Image.fromarray((np.clip(y, 0, 1) * 255 + 0.5).astype(np.uint8))
full = crop == [0.0, 1.0, 0.0, 1.0]
top = int(H * 0.36) if (full and H > 600 and opts.get('cut', '1') == '1') else 0
im.crop((0, top, W, H)).save(out)
cw = min(W, 2000)
im.crop(((W - cw) // 2, top, (W + cw) // 2, H)).save(out.replace('.png', '_1to1.png'))
print('moon p99.5 %.4f' % p99, 'lights p99 %.3f' % np.percentile((G + E)[A > 0.5], 99), 'size', W, H, 'haze_km', haze_km)
