"""clonekit.py : pieces of a photograph laid over others of the same photograph, joined band by band of detail, in stops of light"""
import numpy as np
from scipy import ndimage as ndi
def up(x, sh): r = np.repeat(np.repeat(x, 2, 0), 2, 1)[:sh[0], :sh[1]]; return ndi.gaussian_filter(r, (1, 1, 0) if r.ndim == 3 else (1, 1))
def dn(x): return ndi.gaussian_filter(x, (1, 1, 0) if x.ndim == 3 else (1, 1))[::2, ::2]
def blend(A, B, M, n=5):
    ga, gb, gm = [A], [B], [M]
    for i in range(n): ga.append(dn(ga[-1])); gb.append(dn(gb[-1])); gm.append(dn(gm[-1]))
    o = ga[-1] * (1 - gm[-1][..., None]) + gb[-1] * gm[-1][..., None]
    for i in range(n - 1, -1, -1): la, lb = ga[i] - up(ga[i + 1], ga[i].shape), gb[i] - up(gb[i + 1], gb[i].shape); o = up(o, ga[i].shape) + la * (1 - gm[i][..., None]) + lb * gm[i][..., None]
    return o
class Cloner:
    def __init__(s, lin, seed=4): s.L = np.log2(np.maximum(lin, 1e-4)).astype(np.float32); s.rs = np.random.RandomState(seed); s.H, s.W = s.L.shape[:2]; s.keep()
    def keep(s): s.SRC = s.L.copy()
    def wob(s, n, sc): g = s.rs.rand(int(n / sc) + 4); return np.interp(np.arange(n) / sc, np.arange(len(g)), g)
    def clone(s, src, dst, flip=False, edge=8, rough=20, tone=0.55, mask=None, bottom=True, levels=4):
        """src (x0, x1, y0, y1) laid at dst (x0, y0); its edges wander; mask: how much of each point of the piece is laid (an outline)"""
        x0, x1, y0, y1 = src; w, h = x1 - x0, y1 - y0; p = s.SRC[y0:y1, x0:x1]; mk = mask
        if flip: p = p[:, ::-1]; mk = None if mk is None else mk[:, ::-1]
        dx, dy = dst; cx0, cx1, cy0, cy1 = max(0, dx), min(s.W, dx + w), max(0, dy), min(s.H, dy + h); p = p[cy0 - dy:cy1 - dy, cx0 - dx:cx1 - dx]; hh, ww = p.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
        m = np.ones((hh, ww), np.float32); f = lambda d: np.clip(d / 4 + 0.5, 0, 1)
        if dx > 0: m *= f(xx - (edge + rough * s.wob(hh, 21))[:, None])
        if dx + w < s.W: m *= f(ww - 1 - xx - (edge + rough * s.wob(hh, 19))[:, None])
        m *= f(yy - (edge + rough * s.wob(ww, 23))[None])
        if bottom: m *= f(hh - 1 - yy - (edge + rough * s.wob(ww, 17))[None])
        if mk is not None: m *= mk[cy0 - dy:cy1 - dy, cx0 - dx:cx1 - dx]
        pad = 48; Y0, Y1, X0, X1 = max(0, cy0 - pad), min(s.H, cy1 + pad), max(0, cx0 - pad), min(s.W, cx1 + pad); A = s.L[Y0:Y1, X0:X1].copy(); B = A.copy(); M = np.zeros(A.shape[:2], np.float32); B[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0] = p; M[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0] = m
        ring = ndi.binary_dilation(M > 0.5, iterations=16) & (M < 0.05)
        if tone and ring.any() and (m > 0.5).any(): B[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0] += np.clip(np.median(A[ring], 0) - np.median(p[m > 0.5][::7], 0), -0.45, 0.45) * tone
        s.L[Y0:Y1, X0:X1] = blend(A, B, M, levels)
    def out(s): return np.exp2(s.L) - 1e-4
