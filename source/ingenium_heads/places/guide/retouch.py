"""the cape without its modern things: a fence and its rails, a roof, a town's houses on the far coast (each covered from this same photograph)"""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal')
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from clonekit import Cloner
V = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/guide/'; p = np.load(V + 'plate.npy').astype(np.float32)
# the town: the far hillside's own darker green where a house stands bright upon it
y0, y1, x0 = 660, 701, 1470; b = p[y0:y1, x0:]; L = b.mean(-1); low = ndi.percentile_filter(L, 30, size=(5, 17)); low = ndi.gaussian_filter(low, (0.7, 2.0)); top = np.array([np.argmax(ndi.gaussian_filter1d(c, 1.0) < 0.80 * np.median(c[:4])) if (ndi.gaussian_filter1d(c, 1.0) < 0.80 * np.median(c[:4])).any() else 12 for c in L.T]); top = ndi.median_filter(top, 61); yy = np.arange(y1 - y0)[:, None]; inb = np.clip((yy - top[None] - 3) / 2.0, 0, 1) * np.clip((y1 - y0 - 1 - yy) / 2.0, 0, 1)
rs = np.random.RandomState(5); grain = 1 + 0.055 * ndi.gaussian_filter(rs.randn(*L.shape), (0.6, 0.9)) * 2; hue = np.stack([ndi.median_filter(b[..., k], size=(7, 31)) for k in range(3)], -1); hue /= np.maximum(hue.mean(-1, keepdims=True), 1e-4); new = (low * grain)[..., None] * hue; w = (inb * np.clip((L / np.maximum(low, 1e-4) - 1.03) / 0.05, 0, 1))[..., None]; w = ndi.gaussian_filter(w, (0.6, 0.8, 0)); w = np.maximum(w, 0); p[y0:y1, x0:] = b * (1 - w) + new * w
K = Cloner(p)
def poly(src, pts, off, s=2.0): x0_, x1_, y0_, y1_ = src; m = Image.new('L', (x1_ - x0_, y1_ - y0_)); ImageDraw.Draw(m).polygon([(a - off[0], c - off[1]) for a, c in pts], fill=255); return ndi.gaussian_filter(np.asarray(m, np.float32) / 255, s)
s1, d1 = (14, 190, 640, 722), (50, 746); K.clone(s1, d1, edge=0, rough=0, tone=0.8, mask=poly(s1, [(70, 757), (118, 755), (132, 752), (214, 768), (214, 827), (196, 826), (160, 815), (118, 804), (70, 804)], d1))
s2, d2 = (230, 412, 752, 786), (200, 787); K.clone(s2, d2, edge=0, rough=0, tone=0.8, mask=poly(s2, [(203, 793), (398, 797), (398, 813), (330, 819), (203, 818)], d2, 1.5))
s3, d3 = (44, 100, 738, 768), (-6, 748); K.clone(s3, d3, edge=0, rough=0, tone=0.8, mask=poly(s3, [(-6, 753), (40, 754), (42, 766), (-6, 767)], d3, 1.5))
o = K.out(); np.save(V + 'plate_r.npy', o.astype(np.float16)); ns = {'__name__': 'k'}; exec(open(V + 'compose.py').read(), ns); g = ns['grade'](o)
A = Image.fromarray((np.clip(g[690:850, 0:560], 0, 1) * 255).astype(np.uint8)).resize((1680, 480), Image.LANCZOS); C = Image.fromarray((np.clip(g[655:712, 1480:2040], 0, 1) * 255).astype(np.uint8)).resize((1680, 171), Image.LANCZOS); W = Image.new('RGB', (1680, 660)); W.paste(A, (0, 0)); W.paste(C, (0, 486)); W.save(V + '../.g.jpg', quality=90); print('retouched')
