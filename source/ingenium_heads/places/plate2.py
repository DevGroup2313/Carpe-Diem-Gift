"""plate2.py ROWS W R0 FW X0 X1 Y0 Y1 PW SC DEL OUT : a photographed panorama's rows drawn as a level eye sees them, tangents X0..X1, Y0..Y1,
facing azimuth FW; SC the land's size (1 as it is); DEL degrees added to the height looked at; linear light"""
import sys
import numpy as np
rows, W, R0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); FW, X0, X1, Y0, Y1 = map(float, sys.argv[4:9]); PW, SC, DEL, out = int(sys.argv[9]), float(sys.argv[10]), float(sys.argv[11]), sys.argv[12]; PH = int(round(PW * (Y1 - Y0) / (X1 - X0))); R = np.memmap(rows, np.uint8, 'r').reshape(-1, W, 4); H = W // 2
TX, TY = np.meshgrid((X0 + (np.arange(PW) + .5) / PW * (X1 - X0)) / SC, (Y1 - (np.arange(PH) + .5) / PH * (Y1 - Y0)) / SC); az = np.degrees(np.arctan(TX)) + FW; el = np.degrees(np.arctan2(TY, np.hypot(1, TX))) + DEL; px = (az / 360 * W - .5) % W; py = np.clip((90 - el) / 180 * H - .5 - R0, 1, R.shape[0] - 3)
def texel(iy, ix): t = R[iy, ix % W]; return t[..., :3].astype(np.float32) * np.exp2(t[..., 3].astype(np.float32) - 136)[..., None]
x0, y0 = np.floor(px).astype(int), np.floor(py).astype(int); fx, fy = (px - x0).astype(np.float32)[..., None], (py - y0).astype(np.float32)[..., None]; cub = lambda f: (-.5 * f + f ** 2 - .5 * f ** 3, 1 - 2.5 * f ** 2 + 1.5 * f ** 3, .5 * f + 2 * f ** 2 - 1.5 * f ** 3, -.5 * f ** 2 + .5 * f ** 3); cx, cy = cub(fx), cub(fy); o = 0.
for j in range(4): o = o + cy[j] * sum(cx[i] * np.log2(texel(y0 + j - 1, x0 + i - 1) + 1e-4) for i in range(4))
o = np.exp2(o) - 1e-4; np.save(out, o.astype(np.float16)); print('plate', o.shape, 'median', np.median(o, (0, 1)).round(3))
