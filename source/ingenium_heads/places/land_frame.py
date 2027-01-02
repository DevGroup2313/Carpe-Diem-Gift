"""land_frame.py OUT.npy ROT SCALE [PW TY0 TY1] : the photographed shore in the pool's frame, drawn SCALE times its size about the horizon
(as a wider lens would), from TY0 to TY1 up; linear light"""
import sys
import numpy as np
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/'
out, ROT, SC = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); PW = int(sys.argv[4]) if len(sys.argv) > 4 else 4096; T0, T1 = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (-0.10, 0.17)
W, R0 = 16384, 2600; R = np.memmap(S + 'dl_hdri/radkow_rows.rgbe', np.uint8, 'r').reshape(-1, W, 4); H = W // 2; X0, X1 = -1.25, 0.60; PH = int(round(PW * (T1 - T0) / (X1 - X0)))
TX, TY = np.meshgrid((X0 + (np.arange(PW) + 0.5) / PW * (X1 - X0)) / SC, (T1 - (np.arange(PH) + 0.5) / PH * (T1 - T0)) / SC)
az = np.degrees(np.arctan(TX)) + ROT; el = np.degrees(np.arctan2(TY, np.hypot(1.0, TX))); px = (az / 360.0 * W - 0.5) % W; py = np.clip((90.0 - el) / 180.0 * H - 0.5 - R0, 1, R.shape[0] - 3)
def texel(iy, ix): t = R[iy, ix % W]; return t[..., :3].astype(np.float32) * np.exp2(t[..., 3].astype(np.float32) - 136.0)[..., None]
x0, y0 = np.floor(px).astype(int), np.floor(py).astype(int); fx, fy = (px - x0).astype(np.float32)[..., None], (py - y0).astype(np.float32)[..., None]
def cub(f): return (-0.5 * f + f ** 2 - 0.5 * f ** 3, 1 - 2.5 * f ** 2 + 1.5 * f ** 3, 0.5 * f + 2 * f ** 2 - 1.5 * f ** 3, -0.5 * f ** 2 + 0.5 * f ** 3)
cx, cy = cub(fx), cub(fy); o = 0.0
for j in range(4): o = o + cy[j] * sum(cx[i] * np.log2(texel(y0 + j - 1, x0 + i - 1) + 1e-4) for i in range(4))
o = np.exp2(o) - 1e-4; np.save(out, o.astype(np.float16)); print('land frame', o.shape)
