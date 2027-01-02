"""near_pack2.py OUT.json : the pictures of the hourglass in its ring, graded as the shore is, and the measures the live part needs (near.js).
Env: SC (2 = every rendered point), FSC the turn's size, QB QF qualities, METALS gold,silver, FK the fire's strength, NEX the exposure."""
import base64, io, json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'; OUT = sys.argv[1]; E = os.environ.get
src = open(S + 'look_temple.py').read(); exec(src[src.index('def grade'):src.index('bgc = ')])
EX, FK, SC, FSC = float(E('NEX', '4.3')), float(E('FK', '1.7')), float(E('SC', '0.90')), float(E('FSC', '1.0')); QB, QF = int(E('QB', '80')), int(E('QF', '62')); METALS = E('METALS', 'gold').split(','); STEPS = int(E('STEPS', '10')); B, COUNT = 0, {}; FMAX = 1.6
WB = np.array([0.92, 1.37, 1.90], np.float32)
lin = lambda c: c * c * (0.305306 * c + 0.682171) + 0.012522 * c
def ld(f): a = np.load(S + 'nr/' + f).astype(np.float32); al = np.clip(a[..., 3], 0, 1); return np.maximum(a[..., :3], 0) / np.maximum(al, 2e-3)[..., None], al
def put(im, kind, q, **k):
    global B
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, **k); v = b.getvalue(); B += len(v); COUNT[kind] = COUNT.get(kind, 0) + len(v); return 'data:image/webp;base64,' + base64.b64encode(v).decode()
def size(a, w, h, how=Image.LANCZOS): return np.stack([np.asarray(Image.fromarray(a[..., k].astype(np.float32)).resize((w, h), how)) for k in range(a.shape[-1])], -1)
def picture(rgb, al, x, y, unit, sc, q, kind, aq=85):
    """a graded picture, cut to what shows; x, y, w, h in the near frame's points (657 x 470); unit: points to one of this picture's"""
    ys, xs = np.where(al > 0.008); y0, y1, x0, x1 = max(0, ys.min() - 2), min(al.shape[0], ys.max() + 3), max(0, xs.min() - 2), min(al.shape[1], xs.max() + 3); c, a = rgb[y0:y1, x0:x1], al[y0:y1, x0:x1]
    idx = ndi.distance_transform_edt(a < 0.02, return_distances=False, return_indices=True); c = c[idx[0], idx[1]]                       # colour carried past the edge, so that no dark line shows there
    w, h = max(1, round(c.shape[1] * sc)), max(1, round(c.shape[0] * sc)); pm = size(np.dstack([c * a[..., None], a]), w, h); ar = np.clip(pm[..., 3], 0, 1); cr = size(c, w, h); st = np.where(ar[..., None] > 0.05, pm[..., :3] / np.maximum(ar, 0.05)[..., None], cr); st = np.clip(st, 0, 1)
    if kind != 'step': g = st; d = np.clip(g - np.stack([ndi.gaussian_filter(g[..., k], 0.9) for k in range(3)], -1), -0.06, 0.06); st = np.clip(g + 0.35 * d, 0, 1)
    return {'src': put(Image.fromarray((np.dstack([st, ar]) * 255 + .5).astype(np.uint8), 'RGBA'), kind, q, alpha_quality=aq, exact=True), 'x': round(x + x0 * unit, 2), 'y': round(y + y0 * unit, 2), 'w': round(c.shape[1] * unit, 2), 'h': round(c.shape[0] * unit, 2)}
def firelight(f, x, y, unit, kind):
    """the fire's own light upon it, as a square root, at a little under half the size"""
    c, a = ld(f); c = c * WB; idx = ndi.distance_transform_edt(a < 0.05, return_distances=False, return_indices=True); c = c[idx[0], idx[1]]; w, h = round(c.shape[1] * 0.46), round(c.shape[0] * 0.46); r = size(c, w, h, Image.BOX)
    return {'src': put(Image.fromarray((np.sqrt(np.clip(r / FMAX, 0, 1)) * 255 + .5).astype(np.uint8)), kind, 78), 'x': x, 'y': y, 'w': c.shape[1] * unit, 'h': c.shape[0] * unit}
def leaves(sd):
    """the periwinkle's sunlit leaves a living green, not yellow"""
    L = sd ** 2.2; leaf = np.clip((0.62 - L[..., 2] / np.maximum(L[..., 1], 1e-4)) / 0.25, 0, 1) * np.clip((L[..., 1] - L[..., 2]) / 0.05, 0, 1); yy, xx = np.mgrid[0:L.shape[0], 0:L.shape[1]]; leaf = leaf * (xx < L.shape[1] * 0.36) * np.clip((L[..., 1] - L[..., 0] * 0.80) / 0.03, 0, 1)
    leaf = ndi.gaussian_filter(leaf, 0.6); r = np.minimum(L[..., 0], L[..., 1] * 0.60); L[..., 0] = L[..., 0] * (1 - leaf) + r * leaf; L[..., 1] *= 1 - 0.16 * leaf; return L ** (1 / 2.2)
def unshade(g, al, cx, cy, pu):
    """the arc of the ring that lay inside the cradle is dark: it is given the ring's own look from a little further round, its rope's strands
    brought into step, so that nothing dark rolls out of the cradle. cx, cy the centre, pu this picture's points to a unit"""
    H, W = al.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx, dy = xx - cx, yy - cy; r = np.hypot(dx, dy) / pu; an = np.degrees(np.arctan2(dx, dy))                     # 0 at the foot, to the right positive
    ring = (r > np.interp(np.abs(an), [30, 36], [0.852, 0.8285])) & (r < 0.874); out = np.dstack([g, al]).copy(); src = np.dstack([g, al])
    def at(rr, aa): q = np.radians(aa); return np.stack([ndi.map_coordinates(src[..., k], [cy + rr * pu * np.cos(q), cx + rr * pu * np.sin(q)], order=1) for k in range(4)], -1)
    for sg in (-1, 1):
        A, B_ = np.meshgrid(np.linspace(46, 54, 160), np.linspace(0.835, 0.862, 9)); best = min(np.arange(18.0, 26.0, 0.1), key=lambda d: float(np.abs(at(B_, sg * A)[..., :3].mean(-1) - at(B_, sg * (A + d))[..., :3].mean(-1)).mean()))
        m = ring & (an * sg > 12) & (an * sg < 47); aa = an[m] * sg; far = at(r[m], sg * (aa + best)); two = at(r[m], sg * (aa + 2 * best)); far = np.where((aa + best < 46)[:, None], two, far); w = np.clip((47 - aa) / 4.0, 0, 1)[:, None]; out[m] = src[m] * (1 - w) + far * w
    return out[..., :3], out[..., 3]
MR = json.load(open(S + 'nr/wg/meta_rest.json')); bx = MR['box']; U = 657.0 / MR['size'][0]; P = {'base': {}, 'wheel': {}}
for m in METALS:
    d = {'gold': 'wg/', 'silver': 'ws/'}[m]
    if not os.path.exists(S + 'nr/' + d + 'base.npy'): continue
    c, a = ld(d + 'base.npy')
    if m == 'silver' and 'gold' in P['base']:
        g0, a0 = ld('wg/base.npy'); k = np.abs(grade(c, EX=EX) - grade(g0, EX=EX)).max(-1); k[:, :int(MR['hour'][0]) - 10] = 0; k[:, int(MR['hour'][2]) + 30:] = 0; k[:int(MR['centre'][1]) + 120] = 0; k = ndi.gaussian_filter(ndi.maximum_filter(np.clip((k - 0.05) / 0.05, 0, 1), 5), 1.2); k = np.clip(k * 1.15, 0, 1) * a; P['base'][m] = {'day': picture(grade(c, EX=EX), k, 0, 0, U, SC, QB, 'base'), 'over': 1}
    else: P['base'][m] = {'day': picture(leaves(grade(c, EX=EX)), a, 0, 0, U, SC, QB, 'base')}
    if os.path.exists(S + 'nr/' + d + 'fire/base.npy'): P['base'][m]['fire'] = firelight(d + 'fire/base.npy', 0, 0, U, 'base_fire')
    c, a = ld(d + 't00.npy'); g, a = unshade(grade(c, EX=EX), a, MR['centre'][0] - bx[0], MR['centre'][1] - bx[1], 217.3 / U); W = P['wheel'][m] = {'rest': picture(g, a, bx[0] * U, bx[1] * U, U, SC, QB, 'wheel'), 'steps': []}
    if os.path.exists(S + 'nr/' + d + 'fire/t00.npy'):
        W['fire'] = firelight(d + 'fire/t00.npy', bx[0] * U, bx[1] * U, U, 'wheel_fire'); f, fa = ld(d + 'fire/t00.npy'); f = f * WB; dl = lin(g); q = dl * 0.75 + (dl @ np.array([.3, .5, .2], np.float32))[..., None] * 0.25; wgt = fa[..., None]; bl = lambda z: np.stack([ndi.gaussian_filter(z[..., k], 26) for k in range(z.shape[-1])], -1); r = bl(np.minimum(f, 2.5) * wgt) / np.maximum(bl(q * wgt), 2e-3)
        W['warm'] = {'src': put(Image.fromarray((np.sqrt(np.clip(size(r, r.shape[1] // 16, r.shape[0] // 16, Image.BOX) * FK / 4.0, 0, 1)) * 255 + .5).astype(np.uint8)), 'warm', 80), 'x': bx[0] * U, 'y': bx[1] * U, 'w': r.shape[1] * U, 'h': r.shape[0] * U}
    have = [i for i in range(1, 20) if os.path.exists(S + 'nr/' + d + 't%02d.npy' % i)]
    if len(have) == 19 and (m == 'gold' or E('SSTEPS') == '1'):
        mt = json.load(open(S + 'nr/' + d + 'meta_turn.json')); b2, u2 = mt['box'], 657.0 / mt['size'][0]
        for i in range(20 // STEPS, 20, 20 // STEPS): c, a = ld(d + 't%02d.npy' % i); gg, a = unshade(grade(c, EX=EX), a, mt['centre'][0] - b2[0], mt['centre'][1] - b2[1], 217.3 / u2); W['steps'].append(picture(gg, a, b2[0] * u2, b2[1] * u2, u2, FSC * 657.0 / mt['size'][0] * 1.0, QF, 'step', 62))
# what stands before the wheel, and where the glass's inside shows
def cover(f, x, y, unit, sc, kind, grow=0):
    a = np.clip(np.load(S + 'nr/wg/' + f).astype(np.float32)[..., 3], 0, 1); ys, xs = np.where(a > 0.02); y0, y1, x0, x1 = max(0, ys.min() - 2), min(a.shape[0], ys.max() + 3), max(0, xs.min() - 2), min(a.shape[1], xs.max() + 3); c = a[y0:y1, x0:x1]; w, h = round(c.shape[1] * sc), round(c.shape[0] * sc)
    return {'src': put(Image.fromarray((np.asarray(Image.fromarray(c).resize((w, h), Image.LANCZOS)).clip(0, 1) * 255 + .5).astype(np.uint8)), kind, 72), 'x': round(x + x0 * unit, 2), 'y': round(y + y0 * unit, 2), 'w': round(c.shape[1] * unit, 2), 'h': round(c.shape[0] * unit, 2)}
P['front'] = cover('front.npy', 0, 0, U, 0.9, 'front'); mm = json.load(open(S + 'nr/wg/meta_mask.json')); um = 657.0 / mm['size'][0]; P['mask'] = cover('m00.npy', mm['box'][0] * um, mm['box'][1] * um, um, 1.0, 'mask')
# the glass's inside and the sand's volume
src = open(S + 'near2.py').read(); G = {'np': np, 'math': math}; exec(src[src.index('def catmull'):src.index('# ---------------------------------------------------------------- the materials')], G)
ZN, Z0, ZFL = G['ZN'], G['Z0'], G['ZFL']; ZL = ZN - Z0; zz = ZN - np.linspace(0, 1, 64) * ZL; prof = np.maximum(G['R'](zz) - G['WALL'] - 0.004, 0.0); zi = np.linspace(ZFL, ZN, 600); vb = float(np.trapezoid(np.pi * G['Ri'](zi) ** 2, zi)); L = json.load(open(S + 'light_radkow.json')); P['env'] = {'src': L['env']}
X0, X1 = -0.3140, 0.4614; half = (X1 - X0) / 2; pit = math.radians(2.7); K = 0.90; eye = [-0.295, -3.898, 1.108]; mid = [-0.055, 0.0, 0.940]; fpos = [-2.7, -1.9, 0.85]
M = {'size': [657, 470], 'centre': [round(v * U, 2) for v in MR['centre']], 'k': K, 'zl': ZL, 'zf': round(ZN - ZFL, 4), 'prof': [round(float(v), 5) for v in prof], 'restB': math.radians(32), 'restT': math.radians(30), 'fill': round(G['V0'] / vb, 4), 'sun': L['sun'], 'E': L['E'], 'shf': [v for q in L['sh'] for v in q], 'eye': eye, 'cam': [math.cos(pit), math.sin(pit), half, (X0 + X1) / 2 / half], 'mid': mid, 'ex': EX, 'pxu': round(657 / ((X1 - X0) * 3.9016), 2), 'fk': round(FMAX * FK, 3), 'fire': fpos + [round(34 / math.pi * FK, 3)], 'fc': [round(float(v), 3) for v in np.array([1.0, 0.56, 0.24]) * WB], 'hour': [round(v * U, 1) for v in MR['hour']]}
json.dump({'P': P, 'M': M}, open(OUT, 'w')); print({k: '%d KB' % (v // 1024) for k, v in COUNT.items()}, 'in all %d KB' % (B // 1024), 'fill', M['fill'], 'centre', M['centre'], 'metals', list(P['wheel']), 'steps', [len(P['wheel'][m]['steps']) for m in P['wheel']])
