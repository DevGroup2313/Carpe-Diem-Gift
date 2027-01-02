"""comp_w.py OUT METAL EX FK : the near renders over the card's land, Day and Night, side by side (a working picture)"""
import sys, os, json, numpy as np
from PIL import Image
V = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'; out, metal, EX, FK = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); D = V + ('nr/wg/' if metal == 'gold' else 'nr/ws/')
src = open(V + 'look_temple.py').read(); exec(src[src.index('def grade'):src.index('bgc = ')])
lin = lambda c: c * c * (0.305306 * c + 0.682171) + 0.012522 * c
enc = lambda c: np.where(c <= .0031308, 12.92 * c, 1.055 * np.power(np.maximum(c, 1e-9), .41667) - .055)
def moon(L): g = (L @ np.array([.25, .60, .15], np.float32))[..., None]; c = (g + (L - g) * .50) * np.array([.60, .73, 1.10], np.float32); return c * (.090 + .11 * g) + np.array([.0006, .0008, .0020], np.float32)
film = lambda n: n * (1 + n / 6) / (1 + n) * 1.06
ld = lambda f: np.load(f).astype(np.float32)
B = json.load(open(D + 'meta_rest.json'))['box']
def pic(f, fire=None):
    a = ld(f); al = np.clip(a[..., 3:], 0, 1); d = lin(grade(np.maximum(a[..., :3], 0) / np.maximum(al, 2e-3), EX=EX)); n = None
    if fire and os.path.exists(fire): fa = ld(fire); n = film(moon(d) + np.maximum(fa[..., :3], 0) / np.maximum(np.clip(fa[..., 3:], 0, 1), 2e-3) * FK)
    return d, n, al
def over(bg, c, al, x, y): r = bg[y:y + c.shape[0], x:x + c.shape[1]]; r[:] = enc(c) * al + r * (1 - al)
L = [Image.open(V + f).convert('RGB') if os.path.exists(V + f) else None for f in ('.land_day.png', '.land_night.png')]; res = []
bd, bn, ba = pic(D + 'base.npy', D + 'fire/base.npy'); wd, wn, wa = pic(D + 't00.npy', D + 'fire/t00.npy'); fr = np.clip(ld(V + 'nr/wg/front.npy')[..., 3:], 0, 1)
for k, (b, w) in enumerate(((bd, wd), (bn, wn))):
    if b is None or w is None: continue
    bg = np.zeros((940, 1314, 3), np.float32) + .35
    if L[k] is not None: im = np.asarray(L[k].resize((2254, 940), Image.LANCZOS)).astype(np.float32) / 255; bg = np.ones((940, 1314, 3), np.float32) * .5; bg[:, :2254 - 1200] = im[:, 1200:]
    over(bg, b, ba, 0, 0); over(bg, w, wa, B[0], B[1]); over(bg, b, ba * fr, 0, 0); res.append(bg[:, :1054])
im = Image.fromarray((np.clip(np.concatenate(res, 1), 0, 1) * 255 + .5).astype(np.uint8)); im.save(V + out, quality=92); print(im.size)
