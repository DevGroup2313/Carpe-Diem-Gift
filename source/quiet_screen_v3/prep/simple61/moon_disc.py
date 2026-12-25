"""moon_disc.py MAP.jpg OUT.jpg [size] (python3 -I): the full Moon as it is seen from the Earth, from NASA's map of its colours
(Scientific Visualization Studio 4720, the CGI Moon Kit; Lunar Reconnaissance Orbiter's camera; public domain). An orthographic view
of the near side, north up; the map's own middle is the near side's middle (longitude 0). A full Moon is lit from behind the eye and
is almost as bright at its edge as in its middle; its seas and rays are kept, a little stronger"""
import sys
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 256
m = np.asarray(Image.open(src).convert('RGB'), np.float32) / 255.0
H, W = m.shape[:2]
ss = 3
N = n * ss
R = N * 0.5 * 0.985
y, x = np.mgrid[0:N, 0:N].astype(np.float32)
u, v = (x + 0.5 - N / 2) / R, (N / 2 - y - 0.5) / R
r2 = u * u + v * v
zz = np.sqrt(np.clip(1.0 - r2, 0.0, 1.0))
s = np.sqrt(np.maximum(r2, 1.0))                                   # past the edge: the edge's own colour (the screen cuts the disc itself)
lat, lon = np.arcsin(np.clip(v / s, -1, 1)), np.arctan2(u / s, np.maximum(zz, 1e-4))
fx, fy = (lon / (2 * np.pi) + 0.5) * W - 0.5, (0.5 - lat / np.pi) * H - 0.5
x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
tx, ty = (fx - x0)[..., None], (fy - y0)[..., None]
g = lambda i, j: m[np.clip(j, 0, H - 1), i % W]
c = (g(x0, y0) * (1 - tx) + g(x0 + 1, y0) * tx) * (1 - ty) + (g(x0, y0 + 1) * (1 - tx) + g(x0 + 1, y0 + 1) * tx) * ty
inside = r2 < 0.98
lum = c @ np.array([0.2126, 0.7152, 0.0722])
mid = np.median(lum[inside])
c = c / mid                                                        # its middle brightness at one
c = np.sign(c) * np.abs(c) ** 1.12                                  # the seas a little deeper
limb = 0.80 + 0.20 * zz[..., None] ** 0.55
c = c * limb * 0.60
c = c.reshape(n, ss, n, ss, 3).mean((1, 3))
im = Image.fromarray((np.clip(c, 0, 1) ** (1 / 1.0) * 255 + 0.5).astype(np.uint8))
im.save(out, quality=88)
l2 = np.asarray(im.convert('L'), np.float32)
print(out, im.size, 'mean', round(float(l2.mean()), 1), 'max', l2.max())
