"""sample.py band.png out_prefix
A whole band from land_look.py (cut=0: el -0.75..21.75 deg, az -45..45 deg) as a 16:9 screen shows it, 1920 x 1080: az
-31.5..31.5, the horizon 39% down, el 14.7 deg at the top. Below the horizon a stand-in for the live water: the band
mirrored, darker, its rows shifted a little by ripples, the bright lights drawn down into streaks as on water. Writes
out_prefix_screen.png, and out_prefix_detail.png (the middle of the city at one point of the render to one point)."""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

src, pre = sys.argv[1], sys.argv[2]
TW, TH = 1920, 1080
HOR = int(TH * 0.39)
im = Image.open(src).convert('RGB')
W, H = im.size
row = lambda el: int(round((21.75 - el) / 22.5 * H))
c0, c1 = int(0.15 * W), int(0.85 * W)
sky = im.crop((c0, row(14.7), c1, row(0.0))).resize((TW, HOR), Image.LANCZOS)
a = (np.asarray(sky).astype(np.float32) / 255.0) ** 2.2
m = a[::-1].copy()
rows = TH - HOR
refl = np.zeros((rows, TW, 3), np.float32)
n = min(rows, m.shape[0])
refl[:n] = m[:n]
# ripples: each row shifted a little, more with depth below the horizon (nearer water)
rs = np.random.RandomState(3)
ph = rs.uniform(0, 2 * np.pi, 3)
for i in range(rows):
    t = i / rows
    sh = int(round((0.6 + 5.0 * t) * (np.sin(i * 0.83 + ph[0]) * 0.6 + np.sin(i * 0.31 + ph[1]) * 0.4)))
    refl[i] = np.roll(refl[i], sh, axis=0)
# the lights drawn down into streaks
lum = refl.max(-1)
bright = np.clip(lum - 0.06, 0, None)[..., None] * (refl / np.maximum(lum[..., None], 1e-6))
streak = gaussian_filter1d(bright, 9.0, axis=0) * 2.2 + gaussian_filter1d(bright, 26.0, axis=0) * 1.2
fade = np.exp(-np.arange(rows) / (rows * 0.55))[:, None, None]
deep = np.array([0.0012, 0.0016, 0.0035])
water = refl * 0.30 * fade + streak * 0.55 * fade + deep
out = np.concatenate([a, water], 0)
img = Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))
img.save(pre + '_screen.png')
# the detail: 1600 x 560 points round the middle of the band, just over the horizon
x0 = W // 2 - 800
y1 = row(-0.2)
im.crop((x0, y1 - 560, x0 + 1600, y1)).save(pre + '_detail.png')
print('wrote', pre + '_screen.png', pre + '_detail.png')
