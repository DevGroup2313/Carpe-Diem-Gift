"""A look at a landscape as the Quiet Screen will show it at night (close to the live picture, not the same):
python land_preview.py OUT_DIR/channels.npz out.png [world] [glow] [emit]

writes out.png (the whole band, the sky's top cut) and out_1to1.png (the middle, one point of the render to one point of
the picture, as a computer screen shows it). world: starlit (the default) or elven, for the sky's colours.
"""
import sys, math
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])

src, out = sys.argv[1], sys.argv[2]
world = sys.argv[3] if len(sys.argv) > 3 else 'starlit'
kg = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
ke = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
km = float(sys.argv[6]) if len(sys.argv) > 6 else 0.075
d = dict(np.load(src))
# how far the air hides the land: the scene's own distance (km) if its meta gives one (far mountains), else 9 km
import glob, json, os
haze_km = 9.0
for mp in glob.glob(os.path.join(os.path.dirname(os.path.abspath(src)), '*_meta.json')):
    haze_km = float(json.load(open(mp)).get('haze_km', haze_km))
A, S, D = d['A'], d['S'], d['D']
H, W = A.shape
c = lambda h: np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]) ** 2.2
if world == 'elven':
    zen, mid, hz, tint = c('#060d16'), c('#0f2233'), c('#1e3a4c'), np.array([0.70, 0.84, 1.0])
else:
    zen, mid, hz, tint = c('#0a0820'), c('#1d1546'), c('#2e2459'), np.array([0.70, 0.70, 1.0])
# the elevation of each row (the band may be a crop: then assume its rows from the meta of a full render are unknown,
# and spread the sky over the rows we have)
el = (21.75 - (np.arange(H) + 0.5) / H * 22.5)[:, None] * np.ones((1, W))
t = np.clip(el / 20.0, 0, 1)[..., None] ** 0.62
sky = mid * (1 - t) + zen * t
sky = sky + (hz - sky) * np.exp(-np.maximum(el, 0) * 0.75)[..., None] * 0.45
# the land in the moon's light, tinted; the haze by distance; the lights and their halos
p99 = np.percentile(S[A > 0.5], 99.5) if (A > 0.5).any() else 1.0
land = tint * (S / p99 * km)[..., None]
f = (1 - np.exp(-np.minimum(D, 60.0) / haze_km))[..., None]
land = land * (1 - f) + hz * 0.95 * f * A[..., None]
from scipy.ndimage import gaussian_filter
att = np.where(A > 0.02, np.exp(-np.minimum(D, 60.0) / 28.0), 1.0)
scale = W / 4096.0
Lc = []
for ch in 'rgb':
    G = d['G' + ch] * att * kg
    E = d['E' + ch] * att * ke
    b = np.zeros_like(G)
    for (sg, k) in ((1.1, 0.22), (3.5, 0.060), (12.0, 0.018), (44.0, 0.006)):
        b += k * gaussian_filter(E, sg * scale, mode='nearest')
    Lc.append(G + E + b)
Lc = np.stack(Lc, -1)
img = sky * (1 - A[..., None]) + land + Lc
img = img / (1.0 + img)
img = np.clip(img, 0, 1) ** (1 / 2.2)
im = Image.fromarray((img * 255 + 0.5).astype(np.uint8))
top = int(H * 0.36) if H > 600 else 0
im.crop((0, top, W, H)).save(out)
cw = min(W, 2000)
im.crop(((W - cw) // 2, top, (W + cw) // 2, H)).save(out.replace('.png', '_1to1.png'))
print('S p99.5 %.4f' % p99, 'lights p99 %.3f' % np.percentile(Lc[A > 0.5], 99), 'size', W, H)
