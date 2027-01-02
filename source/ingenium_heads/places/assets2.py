"""assets.py : the card's pictures from their sources: the shore with its temple (its own outline, cut at the water's edge), the temple's
fires, and the sky's strip with its clouds as its outline"""
import base64, io, json, math, os, sys
import numpy as np
from PIL import Image
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'; LW, QL, QS, QK = int(os.environ.get('LW', '3200')), int(os.environ.get('QL', '78')), int(os.environ.get('QS', '78')), int(os.environ.get('QK', '80'))
sys.argv = ['x', 'none', 'none']; src = open(S + 'look_temple.py').read(); exec(src[src.index('def grade'):src.index('bgc = ')])
z = np.load(S + 'shore_rgba.npz'); rgb, al = z['rgb'].astype(np.float32) / 255, z['a'].astype(np.float32) / 255; t = np.load(S + os.environ.get('TEMPLE', 'temple_day3.npy')).astype(np.float32); x0, x1, y0, y1 = 1900, 2720, 10 + 199, 404 + 199
a = np.clip(t[..., 3], 0, 1); haze = np.array([0.0035, 0.0042, 0.0050], np.float32); tc = grade(t[..., :3] / np.maximum(a, 1e-3)[..., None] + haze, EX=float(os.environ.get('TEX', '6.0')))
R0 = rgb[y0:y1, x0:x1]; A0 = al[y0:y1, x0:x1]; A = a + A0 * (1 - a); rgb[y0:y1, x0:x1] = (tc * a[..., None] + R0 * (A0 * (1 - a))[..., None]) / np.maximum(A, 1e-3)[..., None]; al[y0:y1, x0:x1] = A
ROWS = 397 + 199; rgb, al = rgb[:ROWS], al[:ROWS]; land = Image.fromarray((np.clip(np.dstack([rgb, al]), 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
# colour carried a little past the ridge, so that no pale line shows round it once it is made smaller
from scipy import ndimage as ndi
idx = ndi.distance_transform_edt(al < 0.5, return_distances=False, return_indices=True); ex = rgb[idx[0], idx[1]]; m = (al < 0.5)[..., None]; rgb2 = np.where(m, ex, rgb); pm = np.dstack([rgb2, al]); H2 = int(round(ROWS * LW / 4096))
ch = [np.asarray(Image.fromarray(pm[..., k]).resize((LW, H2), Image.LANCZOS)) for k in range(4)]; L = np.clip(np.stack(ch, -1), 0, 1)
g = L[..., :3]; bl = np.stack([ndi.gaussian_filter(g[..., k], 0.8) for k in range(3)], -1); d = np.clip(g - bl, -0.05, 0.05); L[..., :3] = np.clip(g + 0.45 * d, 0, 1); land = Image.fromarray((L * 255 + 0.5).astype(np.uint8), 'RGBA')
def b64(im, q, **k): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, **k); return b.getvalue()
T1 = 0.17 + 199 * 1.85 / 4096; bot = T1 - ROWS * 1.85 / 4096
out = {'land': b64(land, QL, alpha_quality=80, exact=True)}
# the night's fires, each alone: the one within (above), the two by the water (below), each with the little glow damp air gives it
def fire(f, k): return np.maximum(np.load(S + f).astype(np.float32)[..., :3], 0) * k
def air(f): c = np.minimum(f, 6.0); return sum(w * np.stack([ndi.gaussian_filter(c[..., q], r) for q in range(3)], -1) for w, r in ((0.10, 3.0), (0.055, 11.0), (0.022, 34.0)))
LK = float(os.environ.get('LAMPK', '5.0')); pk = [q + air(q) for q in (fire('temple_hearth.npy', float(os.environ.get('KH', '0.75'))), fire('temple_braziers.npy', float(os.environ.get('KB', '0.95'))))]; st = np.sqrt(np.clip(np.concatenate(pk, 0) / LK, 0, 1)); out['lamps'] = b64(Image.fromarray((st * 255 + .5).astype(np.uint8)), 84)
k = np.load(S + 'sky_kl.npz'); sk = k['rgb'].astype(np.float32) / 255; SWX = float(os.environ.get('SKYSAT', '0.90')); gy = sk.mean(-1, keepdims=True); sk = np.clip((gy + (sk - gy) * SWX) * np.array([1.0, 1.005, 0.985], np.float32), 0, 1); W3 = int(os.environ.get('SW', '3400'))
sky = Image.fromarray((sk * 255).astype(np.uint8)).resize((W3, int(round(sk.shape[0] * W3 / sk.shape[1]))), Image.LANCZOS); out['sky'] = b64(sky, QK); out['cloud'] = b64(Image.fromarray(k['cloud']).resize((1700, 248), Image.LANCZOS), 62)
kx = 1.85 / 4096; meta = {'lb': [-1.25 + 1900 * kx, -1.25 + 2720 * kx, 0.17 - 404 * kx, 0.17 - 10 * kx], 'lamp': LK, 'land': [-1.25, 0.60, bot, T1], 'sky': {'left': math.radians(float(k['A0']) - float(k['FW'])), 'drift': math.radians(80), 'e0': math.radians(float(k['E0'])), 'span': math.radians(float(k['SPAN']))}}
json.dump({'pics': {n: 'data:image/webp;base64,' + base64.b64encode(v).decode() for n, v in out.items()}, 'meta': meta}, open(S + 'assets2.json', 'w')); print({n: '%d KB' % (len(v) // 1024) for n, v in out.items()}, land.size, sky.size, meta)
