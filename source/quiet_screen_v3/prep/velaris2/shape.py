"""The new Velaris's land seen from the eye, by arithmetic alone (no render): each bearing's visible slopes, shaded as the moon would
light them, the river in blue, the city's ground in gold, thin lines every 3 degrees of height. A look at the composition."""
import sys, os, math, random, numpy as np
sys.path.insert(0, os.getcwd())
import land_lib as L
from PIL import Image
src = open(sys.argv[1], encoding='utf-8').read()
a = src.index("rnd = random.Random(1789)"); b = src.index('# ---------- materials: surfaces')
code = src[a:b].replace('sc = L.reset()\nL.setup_camera(sc)\n', '')
G = dict(L=L, np=np, math=math, random=random)
exec(code, G)
W, H, E0, E1 = 1000, 236, -0.75, 16.0
az = np.radians(np.linspace(-40, 40, W))
r = np.geomspace(700.0, 21000.0, 1900)
img = np.zeros((H, W, 3), np.float32); img[:] = (0.05, 0.07, 0.14)
sky = np.full(W, -9.0)
m = (math.sin(math.radians(112)) * math.cos(math.radians(28)), math.cos(math.radians(112)) * math.cos(math.radians(28)), math.sin(math.radians(28)))
for c0 in range(0, W, 100):
    th = az[c0:c0 + 100][:, None]
    X, Y = r[None] * np.sin(th), r[None] * np.cos(th)
    def h(X, Y):
        z = np.full(X.shape, -30.0); rr = np.hypot(X, Y)
        n = rr < 6000; f = rr > 4300
        z[n] = G['land_h'](X[n], Y[n]); z[f] = np.maximum(z[f], G['mount_h'](X[f], Y[f])); return z
    Z = h(X, Y); e = 6.0; rv = (np.abs(X - G['river_x'](Y)) < G['river_w'](Y)) & (r[None] < 5400); Z = np.where(rv, G['water'](np.hypot(X, Y)), Z)
    gx, gy = (h(X + e, Y) - Z) / e, (h(X, Y + e) - Z) / e
    sh = np.clip((-gx * m[0] - gy * m[1] + m[2]) / np.sqrt(gx * gx + gy * gy + 1), 0, 1)
    el = np.degrees(np.arctan2(Z - 0.42, r[None]))
    D = G['city_field'](X, Y)[0] * (r[None] < 4300)
    riv = (np.abs(X - G['river_x'](Y)) < G['river_w'](Y)) & (r[None] < 5400) & (r[None] > 1300)
    snow = np.clip((Z - 430) / 200, 0, 1) * np.clip(1.7 - np.hypot(gx, gy), 0, 1)
    for i in range(th.shape[0]):
        top = -0.75; ei = el[i]
        run = np.maximum.accumulate(ei)
        vis = np.nonzero(ei >= run - 1e-9)[0]
        for k in vis:
            if ei[k] <= top: continue
            y0, y1 = int((E1 - ei[k]) / (E1 - E0) * H), int(math.ceil((E1 - top) / (E1 - E0) * H))
            haze = 1 - math.exp(-r[k] / 9000.0)
            col = np.array((0.20, 0.20, 0.21)) * (0.12 + sh[i, k]) + np.array((0.55, 0.58, 0.66)) * snow[i, k] * (0.15 + sh[i, k])
            col = col * (1 - 0.6 * haze) + np.array((0.10, 0.13, 0.22)) * 0.6 * haze
            col = col + np.array((0.75, 0.48, 0.20)) * D[i, k] * 0.75
            if riv[i, k] and True: col = np.array((0.20, 0.45, 0.80))
            img[max(y0, 0):y1, c0 + i] = col; top = ei[k]
        sky[c0 + i] = top
for d in (3, 6, 9, 12): img[int((E1 - d) / (E1 - E0) * H), ::6] = (0.5, 0.2, 0.2)
Image.fromarray((np.clip(img, 0, 1) ** 0.6 * 255).astype(np.uint8)).save(sys.argv[2])
for d in (-30, -20, -14, -10, -5, 0, 3, 5, 10, 14, 20, 30): print(d, round(float(sky[int((d + 40) / 80 * (W - 1))]), 1), end=' | ')
print()
