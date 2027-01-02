import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'; W, H = 2818, 1176; EX = float(os.environ.get('GEX', '1.95'))
def grade(c, EX=EX, SAT=1.16): c = np.maximum(c, 0) * EX; g = c @ np.array([0.2126, 0.7152, 0.0722], np.float32); c = np.maximum(g[..., None] + (c - g[..., None]) * SAT, 0) * np.array([1.03, 1.0, 0.97], np.float32); o = np.clip(c * (1 + c / 7.0) / (1 + c), 0, 1) ** (1 / 2.2); return np.clip(o + 0.14 * (o - 0.45) * (1 - np.abs(2 * o - 1)), 0, 1)
def rock_line(pl, x0, x1, y0=640, y1=1000):
    """where the great rock's own edge runs, column by column: below it is rock (warm, as red as it is green); above, the far green shore, the sea or cloud"""
    c = ndi.gaussian_filter(pl[y0:y1, x0:x1], (1.5, 1.5, 0)); rg, rb = c[..., 0] / c[..., 1], c[..., 0] / c[..., 2]; rock = np.clip((rg - 0.985) / 0.06, 0, 1) * np.clip((rb - 1.06) / 0.10, 0, 1); rock = ndi.gaussian_filter(rock, (3, 2)); n = y1 - y0; cs = np.cumsum(rock - 0.45, 0); tot = cs[-1]; gain = tot[None] - cs; cost = -gain; D = cost[:, 0].copy(); P = np.zeros(cost.shape, np.int32)
    for i in range(1, x1 - x0):
        best = D.copy(); arg = np.arange(n)
        for d in (-3, -2, -1, 1, 2, 3): q = np.roll(D, d) + 1.4 * abs(d); q[:3] = np.maximum(q[:3], 1e6); q[-3:] = np.maximum(q[-3:], 1e6); m = q < best; best = np.where(m, q, best); arg = np.where(m, arg * 0 + (np.arange(n) - d), arg)
        D = best + cost[:, i]; P[:, i] = arg
    y = int(np.argmin(D)); L = [y]
    for i in range(x1 - x0 - 1, 0, -1): y = int(np.clip(P[y, i], 0, n - 1)); L.append(y)
    return np.array(L[::-1]) + y0
if __name__ == '__main__':
    pl = np.load(S + 'guide/plate.npy').astype(np.float32); bg = grade(pl); t = np.load(S + sys.argv[1]).astype(np.float32); x0, x1, y0, y1 = [int(v) for v in os.environ.get('BOX', '380,1180,420,900').split(',')]; t = t[:y1 - y0, :x1 - x0]; ln = rock_line(pl, x0, x1); np.save(S + 'guide/line.npy', ln)
    yy = np.arange(y0, y1)[:, None]; front = np.clip((yy - ln[None]) / 2.0 + 0.5, 0, 1); a = np.clip(t[..., 3], 0, 1) * (1 - front); o = grade(t[..., :3] / np.maximum(t[..., 3:], 1e-3) + np.array([0.006, 0.008, 0.011])) * a[..., None] + bg[y0:y1, x0:x1] * (1 - a[..., None]); bg[y0:y1, x0:x1] = o
    im = Image.fromarray((bg * 255).astype(np.uint8)); im.save(S + 'guide/comp.png'); im.resize((1127, 470), Image.LANCZOS).save(S + 'guide/.comp.jpg', quality=90); im.crop((380, 420, 1380, 1000)).save(S + 'guide/.z.jpg', quality=90); print('line', ln.min(), ln.max())
