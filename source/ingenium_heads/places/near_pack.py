"""near_pack.py OUT.json : the near pictures, graded as the shore is, packed once by Day and in violet; the page itself works out the Night
(the same moonlight as the shore's, and the brazier's own rendered light laid over it) and the natural sand (hour.js). Env: SC the size kept
(1 = two picture points to a card point), MOM moments of the sand, FSC the turn's size, QB QSA QF qualities, METALS."""
import base64, io, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'; NR = S + 'nr/'; OUT = sys.argv[1]; E = os.environ.get
src = open(S + 'look_temple.py').read(); exec(src[src.index('def grade'):src.index('bgc = ')])
EX = float(E('NEX', '4.3')); SC, MOM, FSC = float(E('SC', '0.8')), int(E('MOM', '12')), float(E('FSC', '0.6')); METALS = E('METALS', 'gold').split(','); QB, QS, QF = int(E('QB', '80')), int(E('QSA', '76')), int(E('QF', '66')); B, COUNT, IDN = 0, {}, 0
def ld(m, p, t): a = np.load(NR + '%s_%s/%s.npy' % (m, p, t)).astype(np.float32); al = np.clip(a[..., 3], 0, 1); return np.maximum(a[..., :3], 0) / np.maximum(al, 2e-3)[..., None], al
def day(m, t): d, a = ld(m, 'day', t); return grade(d, EX=EX), a
def enc(rgb, a, x, y, q, sc, kind, unit=1.0, aq=82):
    """cut to what shows; x, y, w, h where it lies in the near frame's points; unit: near-frame points to one of this picture's"""
    global B, IDN
    im = np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)]); ys, xs = np.where(im[..., 3] > 0.008); y0, y1, x0, x1 = max(0, ys.min() - 2), min(im.shape[0], ys.max() + 3), max(0, xs.min() - 2), min(im.shape[1], xs.max() + 3); c = im[y0:y1, x0:x1]; hh, ww = c.shape[:2]; pm = np.dstack([c[..., :3] * c[..., 3:], c[..., 3]]); W, H = max(1, round(ww * unit * sc)), max(1, round(hh * unit * sc))
    r = np.stack([np.asarray(Image.fromarray(pm[..., k].astype(np.float32)).resize((W, H), Image.LANCZOS)) for k in range(4)], -1); al = np.clip(r[..., 3], 0, 1); st = np.clip(r[..., :3] / np.maximum(al, 0.01)[..., None], 0, 1); b = io.BytesIO(); Image.fromarray((np.dstack([st, al]) * 255 + 0.5).astype(np.uint8), 'RGBA').save(b, 'WEBP', quality=q, method=6, alpha_quality=aq); v = b.getvalue(); B += len(v); COUNT[kind] = COUNT.get(kind, 0) + len(v); IDN += 1
    return {'id': kind + str(IDN), 'src': 'data:image/webp;base64,' + base64.b64encode(v).decode(), 'x': round(x + x0 * unit, 1), 'y': round(y + y0 * unit, 1), 'w': round(ww * unit, 1), 'h': round(hh * unit, 1)}
def warm(m, t, x, y, kind):
    """the brazier's own light upon it, its square root, at half the size"""
    global B
    f = NR + '%s_warm/%s.npy' % (m, t)
    if not os.path.exists(f): return None
    a = np.load(f).astype(np.float32); w = np.maximum(a[..., :3], 0); hh, ww = w.shape[:2]; w = np.stack([np.asarray(Image.fromarray(w[..., k]).resize((round(ww * SC * 0.6), round(hh * SC * 0.6)), Image.BOX)) for k in range(3)], -1); b = io.BytesIO(); Image.fromarray((np.sqrt(np.clip(w / 1.0, 0, 1)) * 255 + 0.5).astype(np.uint8)).save(b, 'WEBP', quality=78, method=6); v = b.getvalue(); B += len(v); COUNT[kind] = COUNT.get(kind, 0) + len(v)
    return {'src': 'data:image/webp;base64,' + base64.b64encode(v).decode(), 'x': x, 'y': y, 'w': ww, 'h': hh}
MS = json.load(open(NR + 'gold_day/meta_states.json')); MF = json.load(open(NR + 'gold_day/meta_flip.json')); GB, HB, (FW, FH) = MS['glass'], MS['hour'], MS['size']; u = FW / MF['size'][0]; A = {'solo': {}, 'flip': {}, 'sand': [], 'mask': []}
# the parapet and its periwinkle: its sunlit leaves a living green, not yellow
sd, sa = day('gold', 'slab'); L = sd ** 2.2; leaf = np.clip((0.62 - L[..., 2] / np.maximum(L[..., 1], 1e-4)) / 0.25, 0, 1) * np.clip((L[..., 1] - L[..., 2]) / 0.05, 0, 1); R_ = np.minimum(L[..., 0], L[..., 1] * 0.66); L[..., 0] = L[..., 0] * (1 - leaf) + R_ * leaf; L[..., 1] *= 1 - 0.10 * leaf; sd = L ** (1 / 2.2); A['slab'] = enc(sd, sa, 0, 0, QB, SC, 'slab'); A['slab']['warm'] = warm('gold', 'slab', 0, 0, 'slab_warm')
sx, sy = max(0, HB[0] - 6), max(0, HB[1] - 6)
for m in METALS: d, a = day(m, 'solo'); A['solo'][m] = enc(d, a, sx, sy, QB, SC, 'solo'); A['solo'][m]['warm'] = warm(m, 'solo', sx, sy, 'solo_warm')
# its shadow on the stone: how much darker the stone is with it there; close to its foot, as dark as the nearest stone that is seen
bd, ba = ld('gold', 'day', 'base'); bs, _ = ld('gold', 'day', 'slab'); W3 = np.array([0.3, 0.55, 0.15], np.float32); ratio = np.clip((bd @ W3) / np.maximum(bs @ W3, 1e-3), 0, 1); so = np.zeros(sa.shape, np.float32); sl = ld('gold', 'day', 'solo')[1]; so[sy:sy + sl.shape[0], sx:sx + sl.shape[1]] = sl
ok = (sa > 0.98) & (ndi.maximum_filter(so, 7) < 0.02); sh = ndi.gaussian_filter(np.where(ok, 1 - ratio, 0), 1.2) / np.maximum(ndi.gaussian_filter(ok.astype(np.float32), 1.2), 1e-3); idx = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); near_ = sh[idx[0], idx[1]]; near_ = ndi.gaussian_filter(near_, 16); wk = np.clip(ndi.distance_transform_edt(~ok) / 14, 0, 1); near_ = near_ * wk + sh[idx[0], idx[1]] * (1 - wk); yy = np.arange(FH)[:, None]; sh = np.where(ok, sh, near_)
for r_ in range(int(MS['foot'][1]) + 10, FH):                     # before the foot: from the stone seen at its left to that at its right
    o_ = np.where(ok[r_])[0]; c_ = np.arange(FW); inner = ~ok[r_] & (c_ > MS['foot'][0] - 260) & (c_ < MS['foot'][0] + 260)
    if len(o_) > 20: v_ = np.interp(c_, o_, ndi.uniform_filter1d(sh[r_][o_], 15)); sh[r_] = np.where(inner, v_, sh[r_])
sh = sh * (sa > 0.5)
fx, fy = MS['foot']; xx = np.arange(FW)[None]; rad = np.sqrt(((xx - fx) / 232.0) ** 2 + ((yy - fy - 4) / 62.0) ** 2); sh = np.maximum(sh, 0.62 * np.clip((1.10 - rad) / 0.10, 0, 1) * (sa > 0.5)); sh = ndi.gaussian_filter(sh, 3.0); sh[sh < 0.03] = 0; sh[:int(fy - 150)] = 0; low = np.arange(FH)[:, None] > fy + 40; sm = ndi.gaussian_filter(sh, (5, 34)); kk = np.clip(ndi.distance_transform_edt(~ok) / 5, 0, 1) * low; sh = sh * (1 - kk) + sm * kk; sh = np.pad(sh, ((0, 18), (0, 0)), mode='edge'); tail = ndi.gaussian_filter1d(sh, 30, axis=1); wt = np.clip((np.arange(sh.shape[0])[:, None] - (FH - 26)) / 20.0, 0, 1); sh = sh * (1 - wt) + tail * wt; A['shadow'] = enc(np.zeros(sh.shape + (3,), np.float32) + np.array([0.05, 0.05, 0.09]), sh, 0, 0, 60, SC * 0.5, 'shadow')
# the sand: where each moment differs from the empty glass
ed, ea = day('gold', 'empty'); fd, fa = day('gold', 'full'); NS = len(MS['states']); PICK = sorted(set(round(j * (NS - 1) / (MOM - 1)) for j in range(MOM))); core = (fd[fa > 0.99] + 0.055) / 1.055; P = np.median(core ** 2.4, 0); P = P / P.max()
for i in PICK:
    d, a = day('gold', 's%02d' % i); dif = np.maximum(np.abs(d * a[..., None] - ed * ea[..., None]).max(-1), np.abs(a - ea)); k = np.clip((dif - 0.035) / 0.04, 0, 1); k = k * k * (3 - 2 * k); k = ndi.gaussian_filter(ndi.maximum_filter(k, 3), 0.7); A['sand'].append(enc(d, a * k, GB[0], GB[1], QS, SC, 'sand'))
A['full'] = enc(fd, fa, GB[0], GB[1], 70, SC * 0.8, 'full'); bx = MF['box']
for m in METALS[:1]: A['flip'][m] = [enc(*day('gold', 'f%02d' % i), bx[0] * u, bx[1] * u, QF, FSC, 'flip', u) for i in range(1, 10)]
for i in range(11): mk = np.clip(np.load(NR + 'gold_day/m%02d.npy' % i).astype(np.float32)[..., 3], 0, 1); A['mask'].append(enc(np.ones(mk.shape + (3,), np.float32), mk, bx[0] * u, bx[1] * u, 10, 0.36, 'mask', u, aq=45))
# the glass's inside, for the sand that tumbles
H = open('/home/user/ingenium-mac-mini/source/ingenium_heads/lands/vesta/hourglass_real.py').read(); G = {'np': np, 'math': __import__('math')}; exec(H[H.index('def catmull'):H.index('# ---------------------------------------------------------------- the model')], G)
zs = np.linspace(G['Z0'] + 0.008, G['ZN'], 34); rs = G['Ri'](zs); ZN = G['ZN']; vol = float(np.trapezoid(np.pi * G['Ri'](np.linspace(G['Z0'], ZN, 400)) ** 2, np.linspace(G['Z0'], ZN, 400))); s0 = MF['flip'][0]; SZ = (s0['bot'][1] - s0['top'][1]) * u / (G['Z1'] - G['Z0']); SXx = abs(s0['lo'][0][0] - s0['lo'][1][0]) * u / (2 * 0.311)
M = {'size': [FW, FH], 'hour': HB, 'neck': MS['neck'], 'neck_top': MS['neck_top'], 'foot': MS['foot'], 'zn': ZN, 'cam': [1.108, 3.9], 'pz': [round(float(z), 4) for z in zs], 'pr': [round(float(r), 4) for r in rs], 'scale': [round(SXx, 2), round(SZ, 2)], 'fill': round(G['V0'] / vol, 4), 'violet': [round(float(v), 4) for v in P], 'states': [{'apex': MS['states'][i]['apex'], 'f': MS['states'][i]['f']} for i in PICK], 'flip': [{'neck': [round(f['neck'][0] * u, 2), round(f['neck'][1] * u, 2)]} for f in MF['flip']]}
json.dump({'A': A, 'M': M}, open(OUT, 'w')); print({k: '%d KB' % (v // 1024) for k, v in COUNT.items()}, 'in all %d KB' % (B // 1024), 'violet', M['violet'], 'moments', [round(s['f'], 2) for s in M['states']])
