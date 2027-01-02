"""retouch.py : the photographed shore made timeless: its houses, railing, boats, lamp posts and piers replaced by trees and bank taken from
elsewhere on the same shore (so light, haze and grain agree), joined band by band of detail (a pyramid); then its sky cut out along the
ridge; then a clear-morning grade. Writes shore_rgba.npz (the land alone) and a picture to look at"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'
OY = 199; a = np.load(S + 'shore2.npy').astype(np.float32); H, W = a.shape[:2]; L = np.log2(np.maximum(a, 1e-4))          # worked on in stops of light
def up(x, sh): r = np.repeat(np.repeat(x, 2, 0), 2, 1)[:sh[0], :sh[1]]; return ndi.gaussian_filter(r, (1, 1, 0) if r.ndim == 3 else (1, 1))
def dn(x): return ndi.gaussian_filter(x, (1, 1, 0) if x.ndim == 3 else (1, 1))[::2, ::2]
def blend(A, B, M, n=5):                                                # A under B by the mask M, each band of detail joined over its own width
    ga, gb, gm = [A], [B], [M]
    for i in range(n): ga.append(dn(ga[-1])); gb.append(dn(gb[-1])); gm.append(dn(gm[-1]))
    o = ga[-1] * (1 - gm[-1][..., None]) + gb[-1] * gm[-1][..., None]
    for i in range(n - 1, -1, -1): la, lb = ga[i] - up(ga[i + 1], ga[i].shape), gb[i] - up(gb[i + 1], gb[i].shape); o = up(o, ga[i].shape) + la * (1 - gm[i][..., None]) + lb * gm[i][..., None]
    return o
rs = np.random.RandomState(4)
def wob(n, sc): g = rs.rand(int(n / sc) + 4); return np.interp(np.arange(n) / sc, np.arange(len(g)), g) - 0.5
def clone(src, dst, flip=False, edge=10, top=6, rough=34, tone=True):
    """the piece at src (x0, x1, y0, y1) laid at dst (x0, y0), its sides and top wandering"""
    global L
    x0, x1, y0, y1 = src; y0 += OY; y1 += OY; dst = (dst[0], dst[1] + OY); w, h = x1 - x0, y1 - y0; p = SRC[y0:y1, x0:x1]; p = p[:, ::-1] if flip else p; dx, dy = dst; cx0, cx1 = max(0, dx), min(W, dx + w); cy1 = min(H, dy + h)
    p = p[:cy1 - dy, cx0 - dx:cx1 - dx]; hh, ww = p.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); lf = edge + rough * (wob(hh, 23) + 0.5); rt = edge + rough * (wob(hh, 19) + 0.5); tp = top + rough * (wob(ww, 27) + 0.5)
    m = np.clip((xx - lf[:, None]) / 4 + 0.5, 0, 1) if dx > 0 else np.ones((hh, ww), np.float32); m = m * (np.clip((ww - 1 - rt[:, None] - xx) / 4 + 0.5, 0, 1) if dx + w < W else 1.0); m = m * np.clip((yy - tp[None]) / 4 + 0.5, 0, 1)
    pad = 48; Y0, Y1, X0_, X1_ = max(0, dy - pad), min(H, cy1 + pad), max(0, cx0 - pad), min(W, cx1 + pad); A = L[Y0:Y1, X0_:X1_].copy(); B = A.copy(); M = np.zeros(A.shape[:2], np.float32); B[dy - Y0:cy1 - Y0, cx0 - X0_:cx1 - X0_] = p; M[dy - Y0:cy1 - Y0, cx0 - X0_:cx1 - X0_] = m
    if tone:                                                            # the piece's general light brought to its new neighbours'
        ring = (ndi.binary_dilation(M > 0.5, iterations=16) & (M < 0.05)); 
        if ring.any(): B[dy - Y0:cy1 - Y0, cx0 - X0_:cx1 - X0_] += np.clip(np.median(A[ring], 0) - np.median(p[m > 0.5][::7], 0), -0.45, 0.45) * 0.55
    L[Y0:Y1, X0_:X1_] = blend(A, B, M, 4)
def shade(x0, x1, y0, y1):
    y0 += OY; y1 += OY; R_ = L[y0:y1, x0:x1]; g_ = R_[..., 1]; red = np.clip((R_[..., 0] - g_ - 0.10) / 0.25, 0, 1); R_[..., 0] -= red * (R_[..., 0] - g_ + 0.10) * 0.95; R_[..., 2] = np.where(red > 0, np.minimum(R_[..., 2], g_ - 0.15 * red), R_[..., 2])
    med = np.percentile(g_, 42); hi = np.clip((g_ - med - 0.9) / 0.5, 0, 1) * np.clip((R_[..., 2] - g_ + 0.42) / 0.25, 0, 1); hi = ndi.gaussian_filter(ndi.maximum_filter(hi, 3), 1.0)
    for k, d_ in enumerate((-0.12, 0.0, -0.45)): R_[..., k] = R_[..., k] * (1 - hi) + (med - 0.15 + d_ + 0.25 * (ndi.gaussian_filter(rs.rand(*g_.shape), 1.1) - 0.5) * 6) * hi
shade(2590, 3420, 296, 374); shade(1229, 1540, 320, 378)
SRC = L.copy()
# thin things first: lamp posts and poles, covered from a little beside
for x, y0, y1, w, sh in ((447, 228, 340, 17, 40), (612, 205, 340, 15, 36), (831, 250, 340, 16, -40), (8, 250, 340, 18, 44)): clone((max(0, x - w + sh), x + w + sh, y0, y1), (max(0, x - w), y0), edge=2, top=2, rough=4, tone=False)
SRC2 = L.copy(); SRC = SRC2
clone((3050, 3405, 196, 398), (1520, 196))                              # the red-roofed house: under the second group of trees
clone((1795, 1972, 236, 398), (1950, 236), flip=True); clone((1790, 1900, 300, 392), (2068, 300), flip=True, rough=12); clone((1800, 1870, 320, 380), (1942, 322), rough=10)                   # the low hut and the fence: a bush and a willow
clone((2660, 3110, 128, 398), (2090, 128), flip=True)                   # the large modern house: a wood of larches
clone((2760, 3060, 300, 398), (2474, 300))                              # the pier and the playground: bank and undergrowth
SRC = L.copy()
clone((2705, 3400, 312, 398), (610, 312), flip=True, rough=22); clone((2800, 3400, 312, 398), (-20, 312), rough=22)   # the railing and its stone slope: bank
clone((2705, 2960, 306, 398), (1230, 306), flip=True, rough=18); clone((2790, 3130, 292, 398), (505, 292), flip=True, rough=18); clone((2840, 3040, 288, 340), (740, 300), rough=12)
clone((2760, 3260, 318, 404), (3470, 318), rough=22); clone((2900, 3390, 316, 404), (3770, 316), flip=True, rough=22); clone((2800, 2960, 352, 404), (3400, 352), rough=10)   # the huts and floats on the right
# the sky cut out along the ridge
lum = L @ np.array([0.25, 0.6, 0.15], np.float32); bl = L[..., 2] - L[..., 0]; sky0 = np.median(lum[OY:OY + 22, 2000:2080]); print('sky %.2f stops' % sky0)
ref = np.median(lum[:30], 0); ref = ndi.gaussian_filter1d(ref, 80, mode='nearest')[None]; hard = ndi.gaussian_filter(lum, 1.0) > (ref - 0.95); lab, n = ndi.label(hard); keep = np.unique(lab[0][lab[0] > 0]); skym = np.isin(lab, keep); skym &= np.arange(H)[:, None] < 210 + OY
d_in = ndi.gaussian_filter(skym.astype(np.float32), 9); Ls = ndi.gaussian_filter(np.where(skym, lum, 0), 7) / np.maximum(ndi.gaussian_filter(skym.astype(np.float32), 7), 1e-3)
land0 = ~ndi.binary_dilation(skym, iterations=7); Lf = ndi.gaussian_filter(np.where(land0, lum, 0), 12) / np.maximum(ndi.gaussian_filter(land0.astype(np.float32), 12), 1e-3)
al = np.clip((Ls - lum) / np.maximum(Ls - Lf, 0.25), 0, 1); near = ndi.binary_dilation(skym, iterations=6) & ndi.binary_dilation(land0, iterations=9); alpha = np.where(near, np.clip((al - 0.10) / 0.72, 0, 1), np.where(skym, 0.0, 1.0)).astype(np.float32)
cl = np.stack([ndi.gaussian_filter(np.where(land0, L[..., k], 0), 5) / np.maximum(ndi.gaussian_filter(land0.astype(np.float32), 5), 1e-3) for k in range(3)], -1); mix = (near & (alpha < 0.98))[..., None]; L = np.where(mix, np.minimum(L, cl + 0.25), L)
crest = np.where(alpha > 0.5, 1, 0).argmax(0); print('ridge from row %d to %d' % (crest.min(), crest.max()))
# the grade: the haze thinned where it lies thickest (the far forest), a little more light and shade, natural greens
y = np.arange(H)[:, None]; gr = np.clip((L[..., 0] - L[..., 1] + 0.16) / 0.20, 0, 1) * np.clip((300 + OY - y) / 80.0, 0, 1); L[..., 0] -= 0.20 * gr; L[..., 1] += 0.10 * gr; L[..., 2] -= 0.10 * gr
c = np.exp2(L); far = np.clip((lum - (-3.1)) / 1.2, 0, 1)
haze = np.array([0.030, 0.036, 0.043], np.float32) * float(os.environ.get('DEHAZE', '0.52')); c = np.maximum(c - haze * np.clip(1.15 - (y - OY - 60) / 420.0, 0.35, 1.15)[..., None], 0.0015)
c = c * float(os.environ.get('EX', '6.6')); g = c @ np.array([0.2126, 0.7152, 0.0722], np.float32); c = np.maximum(g[..., None] + (c - g[..., None]) * float(os.environ.get('SAT', '1.12')), 0); c = c * np.array([1.045, 1.0, 0.93], np.float32)
o = c * (1 + c / 7.0) / (1 + c); o = np.clip(o, 0, 1) ** (1 / 2.2); o = np.clip(o + 0.10 * (o - 0.42) * (1 - np.abs(2 * o - 1)), 0, 1)
np.savez(S + 'shore_rgba.npz', rgb=(o * 255 + 0.5).astype(np.uint8), a=(alpha * 255 + 0.5).astype(np.uint8)); sky = np.array([142, 178, 214], np.float32) / 255; v = o * alpha[..., None] + sky * (1 - alpha[..., None]); im = Image.fromarray((v * 255).astype(np.uint8)); im.save(S + 'shore_look.png'); im.crop((600, OY, 3520, OY + 410)).resize((1500, int(1500 * 410 / 2920)), Image.LANCZOS).save(S + '.shore_mid.jpg', quality=90)
im = im.crop((0, OY, W, H)); Wd = Image.new('RGB', (1500, 3 * 400))
for i in range(3): Wd.paste(im.crop((int(W * i * 0.30), 10, int(W * i * 0.30) + 1500, 410)), (0, i * 400))
Wd.save(S + '.shore3b.jpg', quality=88)
