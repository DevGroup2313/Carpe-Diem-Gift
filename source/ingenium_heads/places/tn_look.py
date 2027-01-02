"""tn_look.py OUT KH KB [HEARTH BRAZIERS] : the temple's night worked out as the scene does it: the moonlit shore, the fires, a little of their glow in the air"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'; out, KH, KB = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); fh, fb = (sys.argv[4:6] if len(sys.argv) > 5 else ('.tn_h.npy', '.tn_b.npy'))
src = open(S + 'look_temple.py').read(); exec(src[src.index('def grade'):src.index('bgc = ')])
lin = lambda c: c * c * (0.305306 * c + 0.682171) + 0.012522 * c; enc = lambda c: np.where(c <= .0031308, 12.92 * c, 1.055 * np.power(np.maximum(c, 1e-9), .41667) - .055)
def nightL(d): g = (d @ np.array([.25, .60, .15], np.float32))[..., None]; c = (g + (d - g) * .42) * np.array([.58, .72, 1.12], np.float32); return c * (.085 + .10 * g) + np.array([.0006, .0008, .0020], np.float32)
film = lambda n: n * (1 + n / 6) / (1 + n) * 1.06
z = np.load(S + 'shore_rgba.npz'); rgb, al = z['rgb'].astype(np.float32) / 255, z['a'].astype(np.float32)[..., None] / 255; x0, x1, y0, y1 = 1900, 2720, 10 + 199, 404 + 199; R0, A0 = rgb[y0:y1, x0:x1], al[y0:y1, x0:x1]
t = np.load(S + 'temple_day3.npy').astype(np.float32); tb = [1900, 2720, 10, 404]; a = np.clip(t[..., 3:], 0, 1); tc = grade(t[..., :3] / np.maximum(a, 1e-3) + np.array([.0035, .0042, .0050], np.float32), EX=6.0); D = tc * a + R0 * (1 - a)
def fire(f): q = np.load(S + f).astype(np.float32); return np.maximum(q[..., :3], 0)
F = fire(fh) * KH + fire(fb) * KB
def air(f):                                                                   # the glow round a flame in damp night air
    c = np.minimum(f, 6.0); return sum(k * np.stack([ndi.gaussian_filter(c[..., q], s) for q in range(3)], -1) for k, s in ((0.10, 3.0), (0.055, 11.0), (0.022, 34.0)))
sky = np.array([.012, .0125, .034], np.float32); n = nightL(lin(D)) * A0 + sky * (1 - A0) if True else 0; n = np.where((a > 0.5), nightL(lin(D)), n); o = enc(film(n + F + air(F))); im = Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)); im = im.crop((60, 20, 760, 394)); im = im.resize((int(im.size[0] * 1.6), int(im.size[1] * 1.6)), Image.LANCZOS); im.save(S + out, quality=92); print(im.size, 'fire max', F.max().round(1))
