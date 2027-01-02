import sys, numpy as np
from PIL import Image
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'
t = np.load(S + sys.argv[1]).astype(np.float32); z = np.load(S + 'shore_rgba.npz'); x0, x1, y0, y1 = [int(v) for v in sys.argv[3:7]] if len(sys.argv) > 6 else (1960, 2660, 40, 404)
def grade(c, EX=6.6, SAT=1.06):
    c = np.maximum(c, 0) * EX; g = c @ np.array([0.2126, 0.7152, 0.0722], np.float32); c = np.maximum(g[..., None] + (c - g[..., None]) * SAT, 0) * np.array([1.045, 1.0, 0.93], np.float32); o = np.clip(c * (1 + c / 7.0) / (1 + c), 0, 1) ** (1 / 2.2); return np.clip(o + 0.10 * (o - 0.42) * (1 - np.abs(2 * o - 1)), 0, 1)
bgc = z['rgb'][y0:y1, x0:x1].astype(np.float32) / 255; ba = z['a'][y0:y1, x0:x1].astype(np.float32)[..., None] / 255; bg = bgc * ba + np.array([142, 178, 214], np.float32) / 255 * (1 - ba)
a = t[..., 3:]; haze = np.array([0.0055, 0.0065, 0.0075], np.float32); o = grade(t[..., :3] / np.maximum(a, 1e-3) + haze) * a + bg * (1 - a); im = Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)); k = float(sys.argv[7]) if len(sys.argv) > 7 else 1.6; im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS).save(S + sys.argv[2], quality=90); print(im.size, 'temple mean', o[a[..., 0] > 0.9].mean().round(3))
