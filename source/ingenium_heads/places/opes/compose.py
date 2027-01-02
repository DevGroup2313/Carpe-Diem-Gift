import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'; W, H = 2818, 1176; EX = float(os.environ.get('OEX', '2.3'))
def grade(c, EX=EX, SAT=1.10): c = np.maximum(c, 0) * EX; g = c @ np.array([0.2126, 0.7152, 0.0722], np.float32); c = np.maximum(g[..., None] + (c - g[..., None]) * SAT, 0); o = np.clip(c * (1 + c / 7.0) / (1 + c), 0, 1) ** (1 / 2.2); return np.clip(o + 0.12 * (o - 0.45) * (1 - np.abs(2 * o - 1)), 0, 1)
def unpylon(pl):
    """a strip of sky and hill taken from just beside, joined softly (the pylon stands between 2640 and 2818)"""
    y0, y1, x0, x1 = 560, 760, 2560, 2818; A = pl[y0:y1, x0:x1].copy(); B = pl[y0:y1, x0 - 262:x1 - 262][:, ::-1].copy(); w = np.clip((np.arange(x1 - x0) - 18) / 60.0, 0, 1)[None, :, None]; lo = lambda q: ndi.gaussian_filter(q, (24, 24, 0)); B = B * (lo(A) / np.maximum(lo(B), 1e-4)); return A * (1 - w) + B * w
def prepare(pl):
    # (the tower stands on the crest, its shadow falling behind it)
    # the pylon and its wires at the far edge: sky and ridge from beside it
    pl = pl.copy(); pl[560:760, 2560:2818] = unpylon(pl)
    return pl
if __name__ == '__main__':
    pl = np.load(S + 'opes/plate.npy').astype(np.float32)
    pl = prepare(pl)
    bg = grade(pl); t = np.load(S + sys.argv[1]).astype(np.float32); x0, x1, y0, y1 = [int(v) for v in os.environ.get('BOX', '900,1800,300,1176').split(',')]; t = t[:y1 - y0, :x1 - x0]; a = np.clip(t[..., 3:], 0, 1); o = grade(t[..., :3] / np.maximum(a, 1e-3)) * a + bg[y0:y1, x0:x1] * (1 - a); bg[y0:y1, x0:x1] = o; im = Image.fromarray((bg * 255).astype(np.uint8)); im = im.transpose(Image.FLIP_LEFT_RIGHT); im.save(S + 'opes/comp.png'); im.resize((1127, 470), Image.LANCZOS).save(S + 'opes/.comp.jpg', quality=90); print(im.size)
