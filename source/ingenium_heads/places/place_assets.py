"""place_assets.py PLACE : a head's photographed place made ready for place_scene.js: its land with its building, cut out along its own skyline;
its own sky as a strip that can pass (what stood before it filled in); its clouds' outline for the night; what the wind and the water move"""
import base64, io, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/'; V = S + 'vreal/'; W, H = 2818, 1176; who = sys.argv[1]; sys.path.insert(0, V)
P = {'opes': dict(rows='golden_rows.rgbe', r0=2000, fw=312.0, win=(-0.72, 0.72, -0.21, 0.391), a0=-100, saz=335, span=150, e1=34, drift=60, size=1.0, lift=0.0, flip=1, box=(1265, 1585, 240, 580), day='tower2_day.npy', lamps='tower2_lamps.npy', lamp=2.6, crest=(0.0, 0.40)),
     'guide': dict(rows='frans_rows.rgbe', r0=2400, fw=200.0, win=(-0.72, 0.72, -0.245, 0.356), a0=-74, span=150, e1=34, drift=30, size=1.0, lift=0.0, flip=0, box=(380, 1180, 420, 900), day='temple4_day.npy', lamps='temple4_lamps.npy', lamp=2.6, crest=(0.0, 0.64)),
     'adamas': dict(jpg='/home/user/tools/assets/skies/kloofendal_16k.jpg', jsun=230.0, rows='../dl_ice/lago_rows.rgbe', r0=2250, fw=252.0, win=(-0.72, 0.72, -0.235, 0.366), a0=-100, span=150, e1=34, drift=60, size=1.0, lift=0.0, flip=0, box=(1180, 1800, 440, 880), day='tr_day.npy', lamps='tr_lamps.npy', lamp=2.6, crest=(0.0, 0.56)),
     'settings': dict(rows='garden_rows.rgbe', r0=2400, fw=63.0, win=(-0.62, 0.62, -0.235, 0.282), a0=-84, span=150, e1=34, drift=48, size=1.0, lift=0.0, flip=0, nc=[0.34, 0.80], box=(640, 1510, 370, 880), day='ex3_day.npy', lamps='ex2_lamps.npy', lamp=2.6, crest=(0.0, 0.56))}[who]
ns = {'__name__': 'kit'}; exec(open(V + who + '/compose.py').read(), ns); grade = ns['grade']; D = V + who + '/'; QL, QS, LW = int(os.environ.get('QL', '74')), int(os.environ.get('QS', '78')), int(os.environ.get('LW', '2254'))
def b64(im, q, **k): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, **k); return b.getvalue()
def near_sky(lin):
    """how much each point looks like sky or cloud: bright, and at least as blue as it is green"""
    L = lin @ np.array([0.25, 0.55, 0.20], np.float32); g = np.maximum(lin[..., 1], 1e-4); return L, np.clip((lin[..., 2] / g - 0.80) / 0.14, 0, 1)
# ---- the land and its building
plate = np.load(D + ('plate_r.npy' if os.path.exists(D + 'plate_r.npy') else 'plate.npy')).astype(np.float32); x0, x1, y0, y1 = P['box']; H = plate.shape[0]
if who == 'opes': lin = ns['prepare'](plate)
else: lin = plate
L, blue = near_sky(lin); Ls = np.log2(np.maximum(L, 1e-4)); ys = np.arange(H)[:, None]
def skyline(skyness, y0_, y1_, step=3, turn=0.35):
    """the line that best parts sky (above) from land (below), column by column, never leaping (found whole, by dynamic programming)"""
    q = ndi.gaussian_filter(skyness[y0_:y1_], (1.2, 2.0)); n, w_ = q.shape; cs = np.vstack([np.zeros((1, w_)), np.cumsum(0.5 - q, 0)])[:-1]; D_ = cs[:, 0].copy(); P_ = np.zeros((n, w_), np.int16); base_ = np.arange(n)
    for i in range(1, w_):
        best, arg = D_.copy(), base_.copy()
        for d in range(1, step + 1):
            for sg in (-1, 1): r = np.full(n, 1e9); (r.__setitem__(slice(d, None), D_[:-d]) if sg > 0 else r.__setitem__(slice(None, -d), D_[d:])); r = r + turn * d; m = r < best; best[m] = r[m]; arg[m] = base_[m] - sg * d
        D_ = best + cs[:, i]; P_[:, i] = arg
    y = int(np.argmin(D_)); out_ = [y]
    for i in range(w_ - 1, 0, -1): y = int(P_[y, i]); out_.append(y)
    return ndi.gaussian_filter1d(np.array(out_[::-1], np.float32), 0.8) + y0_
bg_ = ndi.gaussian_filter(lin[..., 2], 1.0) / np.maximum(ndi.gaussian_filter(lin[..., 1], 1.0), 1e-4); l0, l1, b0, b1 = (-2.5, -2.05, 0.98, 1.08) if who != 'settings' else (-2.4, -1.9, 0.84, 0.97); sky_h = np.clip((ndi.gaussian_filter(Ls, 1.0) - l0) / (l1 - l0), 0, 1) * np.clip((bg_ - b0) / (b1 - b0), 0, 1); hz = 664      # sky is brighter than any land here, and bluer than it is green
if who == 'guide':
    head = skyline(np.where(lin[..., 1] > 1.04 * lin[..., 2], 0.0, 1.0).astype(np.float32), 540, 700); line = np.minimum(head, hz); line = np.where(np.arange(W) > 1230, hz, line)
elif who == 'settings': line = skyline(sky_h, 380, 640)
else: line = skyline(sky_h, 300, 760)
print('skyline rows %d to %d' % (line.min(), line.max())); below = np.clip(ys - line[None] + 0.5, 0, 1).astype(np.float32); inn = (ys < line[None] - 4); lnd = (ys > line[None] + 4); nrm = lambda m, s: np.maximum(ndi.gaussian_filter(m.astype(np.float32), s), 1e-3)
# in the narrow band on the line itself: how far each point's own light stands between the sky's and the land's
Sk = ndi.gaussian_filter(np.where(inn, Ls, 0), 7) / nrm(inn, 7); Ld = ndi.gaussian_filter(np.where(lnd, Ls, 0), 7) / nrm(lnd, 7); mid = np.clip(((Sk - Ls) / np.maximum(Sk - Ld, 0.25) - 0.15) / 0.6, 0, 1); trust = np.clip((Sk - Ld - 0.35) / 0.5, 0, 1); al = np.where(inn, 0.0, np.where(lnd, 1.0, mid * trust + below * (1 - trust))).astype(np.float32)
if who == 'settings':                                  # the hill's own line, seen between its trees; above it each tree by its leaves (darker than any cloud, or greener); everything else there is open sky
    isk = ndi.binary_opening(sky_h > 0.5, iterations=1); isk[640:] = False; last = np.where(isk.any(0), isk.shape[0] - 1 - isk[::-1].argmax(0), 0); last = np.where(last > line + 130, line, last); hill = ndi.grey_closing(last.astype(np.float32), size=75); hill = ndi.gaussian_filter1d(ndi.median_filter(hill, 9), 2.5); print('hill rows %d to %d' % (hill.min(), hill.max()))
    base_ = np.clip(ys - hill[None] + 0.5, 0, 1); leaf_ = np.maximum(np.clip((-2.30 - Ls) / 0.60, 0, 1), np.clip((0.92 - bg_) / 0.13, 0, 1) * np.clip((-0.9 - Ls) / 0.5, 0, 1)); lab, n = ndi.label(ndi.binary_dilation(leaf_ > 0.35, iterations=2) | (base_ > 0.5)); leaf_ = leaf_ * (lab == lab[H - 2, W // 2]); al = np.maximum(base_, leaf_).astype(np.float32); line = hill; gap_ = ndi.binary_opening((sky_h > 0.6) & (Ls > -1.9) & (ys < hill[None] + 150) & (np.arange(W)[None] > 2450), iterations=2); al = al * (1 - ndi.gaussian_filter(ndi.binary_dilation(gap_, iterations=2).astype(np.float32), 0.8))
idx = ndi.distance_transform_edt(al < 0.97, return_distances=False, return_indices=True); clean = lin[idx[0], idx[1]]; col = np.where((al < 0.97)[..., None], np.minimum(clean, lin * 1.0 + 1e3), lin)
base = {'opes': lambda: ns, 'guide': lambda: ns, 'settings': lambda: ns}[who](); g_land = grade(col if who != 'opes' else col)
bd = np.load(D + P['day']).astype(np.float32)[:y1 - y0, :x1 - x0]; ba = np.clip(bd[..., 3], 0, 1); bc = bd[..., :3] / np.maximum(bd[..., 3:], 1e-3)
if who == 'guide':
    ln = ns['rock_line'](plate, x0, x1); fr = np.clip((np.arange(y0, y1)[:, None] - ln[None]) / 2.0 + 0.5, 0, 1); ba = ba * (1 - fr); bcg = grade(bc * np.array([2.25, 2.02, 1.72]) + np.array([0.006, 0.007, 0.009]))     # the sun stands behind it: its shaded side also takes the warm light the rocks throw back, which the scene had no rocks for
elif who == 'opes':                                     # the hill's grass rises before the terrace's foot, its edge broken by the blades
    rs_ = np.random.RandomState(8); xs_ = np.arange(x0, x1); ln = line[x0:x1] + 7.0 + ndi.gaussian_filter1d(rs_.randn(x1 - x0), 1.1) * 2.6 + ndi.gaussian_filter1d(rs_.randn(x1 - x0), 9) * 7.0; fr = np.clip((np.arange(y0, y1)[:, None] - ln[None]) / 1.8 + 0.5, 0, 1); ba = ba * (1 - fr); air_ = np.median(lin[int(line.mean()) - 60:int(line.mean()) - 20, x0:x1], (0, 1)); bcg = grade(bc * 0.955 + air_ * 0.045)
elif who == 'settings': bcg = grade(bc * np.array([float(v) for v in os.environ.get('SMUL', '0.92,0.90,0.86').split(',')]))
else: bcg = grade(bc)
if who == 'opes': np.save(D + 'tmp_lin.npy', lin); import importlib
g2 = g_land.copy(); A0 = al[y0:y1, x0:x1]; A = ba + A0 * (1 - ba); g2[y0:y1, x0:x1] = (bcg * ba[..., None] + g2[y0:y1, x0:x1] * (A0 * (1 - ba))[..., None]) / np.maximum(A, 1e-3)[..., None]; al2 = al.copy(); al2[y0:y1, x0:x1] = A
rows = np.where(al2.max(1) > 0.01)[0]; r0 = max(0, rows.min() - 4); k = LW / W; hh = int(round((H - r0) * k)); cut = np.dstack([g2, al2])[r0:]; res = np.stack([np.asarray(Image.fromarray(cut[..., c].astype(np.float32)).resize((LW, hh), Image.LANCZOS)) for c in range(4)], -1); res = np.clip(res, 0, 1); rg = res[..., :3]; rg = np.clip(rg + 0.40 * np.clip(rg - ndi.gaussian_filter(rg, (0.8, 0.8, 0)), -0.05, 0.05), 0, 1); out = {'land': b64(Image.fromarray((np.dstack([rg, res[..., 3]]) * 255 + 0.5).astype(np.uint8), 'RGBA'), QL, alpha_quality=80, exact=True)}
win = P['win']; ty = lambda r: win[3] - r / H * (win[3] - win[2]); land_w = [win[0], win[1], win[2], ty(r0)]
# ---- what moves: leaves and grass (green, rough), and water
hsv_g = (lin[..., 1] - 0.5 * (lin[..., 0] + lin[..., 2])) / np.maximum(lin[..., 1], 1e-4); leaf = np.clip((hsv_g - 0.02) / 0.16, 0, 1); rough = ndi.gaussian_filter(np.abs(Ls - ndi.gaussian_filter(Ls, 3)), 8); leaf = leaf * np.clip(rough / 0.10, 0, 1) * (al > 0.5); wat = np.zeros((H, W), np.float32); dep = np.zeros((H, W), np.float32)
if who == 'guide':
    sea = (lin[..., 2] > lin[..., 0] * 1.12) & (ys > hz + 22) & (ys < 1000); sea = ndi.binary_opening(sea, iterations=2); lab, n = ndi.label(sea); cnt = np.bincount(lab.ravel()); sea = np.isin(lab, np.where(cnt > 6000)[0][1:]); wat = ndi.gaussian_filter(sea.astype(np.float32), 1.5); dep = np.clip((ys - hz - 22) / 260.0, 0, 1) * np.ones((1, W)); leaf *= (1 - wat)
bm = np.zeros((H, W), np.float32); bm[y0:y1, x0:x1] = ba; leaf *= 1 - ndi.maximum_filter(bm, 9); life = np.dstack([ndi.gaussian_filter(leaf, 3), wat, dep])[r0:]; out['life'] = b64(Image.fromarray((np.clip(life, 0, 1) * 255).astype(np.uint8)).resize((900, int(round(900 * life.shape[0] / W))), Image.LANCZOS), 70)
# ---- its fires
lp = D + P['lamps']; g = np.load(lp).astype(np.float32)[:y1 - y0, :x1 - x0, :3] if os.path.exists(lp) else np.zeros((y1 - y0, x1 - x0, 3), np.float32)
if who in ('guide', 'opes'): g = g * (1 - fr)[..., None]
g = g * float(os.environ.get('LEX', '1.0')); mx = g.max(-1, keepdims=True); g = g * np.where(mx > 1, (1 + 1.3 * (1 - np.exp(-(mx - 1) / 2))) / np.maximum(mx, 1e-4), 1); out['lamps'] = b64(Image.fromarray((np.sqrt(np.clip(g / 2.6, 0, 1)) * 255).astype(np.uint8)).resize(((x1 - x0) * LW // W, (y1 - y0) * LW // W), Image.LANCZOS), 82)
lb = [win[0] + x0 / W * (win[1] - win[0]), win[0] + x1 / W * (win[1] - win[0]), ty(y1), ty(y0)]
# ---- the sky's strip
SW, E0 = 3400, -0.5; SH = int(round(SW * (P['e1'] - E0) / P['span'])); R = np.memmap(S + 'dl_hdri/' + P['rows'], np.uint8, 'r').reshape(-1, 16384, 4); saz = P.get('saz', P['fw'] + P['a0']); az = saz + (np.arange(SW) + 0.5) / SW * P['span']; el = P['e1'] - (np.arange(SH) + 0.5) / SH * (P['e1'] - E0); ss = 2
px = ((az / 360 * 16384)[None] + np.linspace(-1, 1, 3)[:, None]).round().astype(int) % 16384; py = np.clip((((90 - el) / 180 * 8192)[None] + np.linspace(-1, 1, 3)[:, None]).round().astype(int) - P['r0'], 0, R.shape[0] - 1); acc = 0
for a in range(3):
    for b in range(3): t = R[py[a]][:, px[b]]; acc = acc + t[..., :3].astype(np.float32) * np.exp2(t[..., 3].astype(np.float32) - 136)[..., None]
sky = acc / 9; L, blue = near_sky(sky); Lg = np.log2(np.maximum(L, 1e-4)); tp = ndi.gaussian_filter1d(np.median(Lg[:SH // 3], 0), 60, mode='nearest')[None]; bg2 = ndi.gaussian_filter(sky[..., 2], 1.0) / np.maximum(ndi.gaussian_filter(sky[..., 1], 1.0), 1e-4); bad = np.clip((ndi.gaussian_filter(Lg, 1.0) - l0) / (l1 - l0), 0, 1) * np.clip((bg2 - b0) / (b1 - b0), 0, 1) < (0.75 if who != 'guide' else 0.5); bad[:SH // 4] = False
if who == 'guide': bad = (sky[..., 1] > 1.04 * sky[..., 2]) & (Lg < tp - 0.6); bad[:SH // 2] = False; bad[int(SH * 0.955):] = True
bad = ndi.binary_opening(bad, iterations=1); lab, n = ndi.label(ndi.binary_dilation(bad, iterations=2)); kp = np.unique(lab[int(SH * 0.965):]); tree = np.isin(lab, kp[kp > 0]); tree = ndi.binary_dilation(tree, iterations=12); tree = np.cumsum(tree, 0) > 0; first = np.where(tree.any(0), tree.argmax(0), SH)
lo = np.log(np.maximum(sky, 1e-4)); ok = (~tree).astype(np.float32); sm = np.stack([ndi.gaussian_filter(lo[..., c] * ok, (7, 40)) / np.maximum(ndi.gaussian_filter(ok, (7, 40)), 1e-3) for c in range(3)], -1); low = np.array([np.median(lo[int(SH * 0.80):int(SH * 0.93)][~tree[int(SH * 0.80):int(SH * 0.93)]], 0) if (~tree[int(SH * 0.80):int(SH * 0.93)]).any() else np.median(sm[int(SH * 0.7)], 0)]); yy = np.arange(SH)[:, None]; be = np.clip((yy - first[None]) / (SH * 0.16), 0, 1)[..., None]; fl = sm[np.clip(np.minimum(yy, first[None] - 4), 0, SH - 1), np.arange(SW)[None].repeat(SH, 0)] * (1 - be) + low[None] * be; m = ndi.gaussian_filter(tree.astype(np.float32), 2.5)[..., None]; sky = np.exp(lo * (1 - m) + fl * m)
if who in ('settings', 'opes'):                       # where trees and the hill stood before the clouds: the clouds of other parts of this same panorama
    import clonekit; from clonekit import Cloner
    FWD = int(round(SW * 360 / P['span'])); fa = (np.arange(FWD) + 0.5) / FWD * 360; acc = 0; fx_ = (fa / 360 * 16384).round().astype(int)
    for a in range(3):
        for b in (-1, 0, 1): t = R[py[a]][:, (fx_ + b) % 16384]; acc = acc + t[..., :3].astype(np.float32) * np.exp2(t[..., 3].astype(np.float32) - 136)[..., None]
    full = acc / 9; del acc; Lf = np.log2(np.maximum(full @ np.array([0.25, 0.55, 0.20], np.float32), 1e-4)); bgf = ndi.gaussian_filter(full[..., 2], 1.0) / np.maximum(ndi.gaussian_filter(full[..., 1], 1.0), 1e-4); bf = np.clip((ndi.gaussian_filter(Lf, 1.0) - l0) / (l1 - l0), 0, 1) * np.clip((bgf - b0) / (b1 - b0), 0, 1) < 0.75; bf[:SH // 5] = False; bf = ndi.binary_opening(bf, iterations=1); lab, n = ndi.label(ndi.binary_dilation(bf, iterations=2)); kp = np.unique(lab[int(SH * 0.965):]); tf = np.isin(lab, kp[kp > 0]); tf = ndi.binary_dilation(tf, iterations=14); tf = np.cumsum(tf, 0) > 0; ff = np.where(tf.any(0), tf.argmax(0), SH)
    row = lambda e: int((P['e1'] - e) / (P['e1'] - E0) * SH); X0 = int(round(saz / 360 * FWD)) % FWD; roll = lambda q: np.roll(q, -X0, axis=1 if q.ndim > 1 else 0); full, tf, ff = roll(full), roll(tf), roll(ff); K = Cloner(full); hr = row(8.0); cols = ff[:SW] < hr; lab, n = ndi.label(ndi.binary_closing(np.pad(cols, 20), iterations=12)[20:-20]); print('sky: %d tall places to fill, from the whole round' % n)
    for g_ in range(1, n + 1):
        xs_ = np.where(lab == g_)[0]; a_, b_ = max(0, xs_[0] - 60), min(SW + 200, xs_[-1] + 61); t_ = max(0, int(ff[xs_].min()) - 60); best = None
        for c0 in range(0, FWD - (b_ - a_), 20):
            if abs(c0 - a_) < (b_ - a_) * 0.6: continue
            f_ = tf[t_:hr + 30, c0:c0 + b_ - a_].mean(); q = np.abs(K.SRC[t_:t_ + 50, c0:c0 + b_ - a_:3] - K.SRC[t_:t_ + 50, a_:b_:3]).mean(); c_ = f_ * 8 + q
            if best is None or c_ < best[0]: best = (c_, c0, f_)
        mk = ndi.gaussian_filter(ndi.binary_dilation(tf[t_:hr + 60, a_:b_], iterations=8).astype(np.float32), 6); K.clone((best[1], best[1] + b_ - a_, t_, hr + 60), (a_, t_), edge=1, rough=3, tone=0.7, mask=mk, bottom=False, levels=6); print('  columns %d to %d from %d, unclean %.3f' % (a_, b_, best[1], best[2]))
    # the lowest sky: clouds seen far off lie flatter, so a higher band of this same sky, drawn down to the horizon, and the air before it
    er = np.arange(SH); best = None
    for eb in (8.6, 10.0, 11.5, 13.0, 15.0):
        for c0 in range(300, FWD - SW, 40): q = tf[row(eb + 10.4):row(eb), c0:c0 + SW].mean() + eb * 1e-4; best = (q, c0, eb) if best is None or q < best[0] - 1e-9 else best
        if best[0] < 0.0025: break
    es = np.clip(best[2] + (P['e1'] - (er + 0.5) / SH * (P['e1'] - E0) - E0) * 1.25, 0, 33); sr = np.clip((P['e1'] - es) / (P['e1'] - E0) * SH, 0, SH - 1)
    print('  low band from %d at %.1f degrees, unclean %.4f' % (best[1], best[2], best[0] - best[2] * 1e-4)); src_ = K.L[:, best[1]:best[1] + SW] if best[1] > SW else K.SRC[:, best[1]:best[1] + SW]; lo_i = np.floor(sr).astype(int); fr_ = (sr - lo_i)[:, None, None]; F = src_[lo_i] * (1 - fr_) + src_[np.minimum(lo_i + 1, SH - 1)] * fr_
    T_ = K.L[:, :SW].copy(); wl = K.wob(SW, 40); ln = np.minimum(np.where(ff[:SW] < hr, row(7.0), ff[:SW]), row(5.2)) - 26 + 18 * wl; ln = ndi.gaussian_filter1d(ndi.minimum_filter1d(ln, 41), 14); mk = np.clip((er[:, None] - ln[None]) / 20 + 0.5, 0, 1).astype(np.float32); bd_ = (np.abs(er[:, None] - ln[None]) < 30); d_ = np.median(T_[bd_ & (mk < 0.3)][::5], 0) - np.median(F[bd_ & (mk > 0.7)][::5], 0); G_ = clonekit.blend(T_, F + np.clip(d_.mean(), -0.5, 0.5) * 0.7, mk, 6); air = np.log2(np.array([0.30, 0.34, 0.40], np.float32) * 1.0); hz_ = np.median(G_[row(3.0):row(1.0)], (0, 1)); hzk = (0.42 * np.exp(-np.maximum(P['e1'] - (er + 0.5) / SH * (P['e1'] - E0) - E0, 0) / 3.2))[:, None, None]; G_ = G_ * (1 - hzk) + hz_[None, None] * hzk; sky = np.exp2(G_) - 1e-4
gs = grade(sky); out['sky'] = b64(Image.fromarray((np.clip(gs, 0, 1) * 255 + 0.5).astype(np.uint8)), QS); br = np.log(sky[..., 2] / np.maximum(sky[..., 0], 1e-4)); clr = np.array([np.percentile(br[max(0, j - 14):j + 15], 90) for j in range(0, SH, 8)]); clr = np.interp(np.arange(SH), np.arange(0, SH, 8), ndi.gaussian_filter1d(clr, 3))[:, None]; cl = np.clip((clr * 0.88 - br) / np.maximum(clr * 0.88 - 0.12, 0.10), 0, 1); cl = cl * cl * (3 - 2 * cl); out['cloud'] = b64(Image.fromarray((cl * 255).astype(np.uint8)).resize((1700, SH // 2), Image.LANCZOS), 60)
M = {'win': list(win), 'flip': P['flip'], 'lamp': P['lamp'], 'nc': P.get('nc', [0.20, 0.60]), 'land': land_w, 'lb': lb, 'skyk': 1.0, 'sky': {'left': math.radians(P['a0']), 'span': math.radians(P['span']), 'e0': math.radians(E0), 'espan': math.radians(P['e1'] - E0), 'speed': 0.0019, 'drift': math.radians(P['drift']), 'size': P['size'], 'lift': math.radians(P['lift'])}}
json.dump({'pics': {a: 'data:image/webp;base64,' + base64.b64encode(b).decode() for a, b in out.items()}, 'M': M}, open(D + 'assets.json', 'w')); print(who, {a: '%d KB' % (len(b) // 1024) for a, b in out.items()}, 'land from row', r0)
