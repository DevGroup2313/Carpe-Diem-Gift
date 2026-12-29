# usage: python3 -I prep7.py FOLDER_OF_RENDERS OUT_FOLDER
#   FOLDER_OF_RENDERS holds the renders of fleur_scene3.py by Day and by Night: <look>_base, _book0..4, _up0..4, _lift0..4, _rays (.png).
# Packs Carpe Diem's door pictures (pass 1120), all cut to the one square of 1119 (the shelf and the books, 6 per cent to spare):
#   base     the shelf alone, its shadow on the wall kept soft and close (as soften.py does);
#   b0..b4   each book whole, at rest;
#   u0..u4   each book whole, lifted: it fades in over the book at rest as the book rises, so the light on it moves as it should;
#   p0..p4   what changes round a book when it is lifted: the shelf under it lit, its gleam on the gilt moved, and the shadow it casts
#            on the wall raised (the darker part; the part that grows lighter lies behind the book and the shelf), each cut to its box;
#   rays     the rays, on a square 1.35 times the shelf's, about the same centre.
# Writes <look>_<name>.webp and shelf.json: the pointer boxes (the part of each book that is seen; a book lies in front of the one on
# its right), each patch's box, each book's lift as a share of the square, the rays' scale and the books' centre.
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

D = sys.argv[1].rstrip('/') + '/'
O = sys.argv[2].rstrip('/') + '/'
os.makedirs(O, exist_ok=True)
LOOKS = tuple(os.environ.get('PREP_LOOKS', 'day,night').split(','))
K = {'day': 0.42, 'night': 0.25}


def load(name):
    im = Image.open(D + name + '.png')
    return np.asarray(im if im.mode == 'RGBA' else im.convert('RGBA')).astype(np.float64)


def weights(a):
    """soften.py's weights, from the shelf at rest: o, the shelf itself; w, how near a pixel of the wall lies to it."""
    W = a.shape[1]
    obj = Image.fromarray(((a > 0.97) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    near = obj.filter(ImageFilter.MaxFilter(int(W * 0.03) | 1)).filter(ImageFilter.GaussianBlur(W * 0.035))
    return np.asarray(obj).astype(np.float64) / 255, np.asarray(near).astype(np.float64) / 255


def soft(a, o, w, k):
    return np.where(o > 0.5, a, a * k * np.clip(w * 1.6, 0, 1))


# 1. the square
box_all = None; cache = {}
for M in LOOKS:
    base = load(M + '_base'); o, w = weights(base[..., 3] / 255); cache[M] = (base, o, w)
    sa = soft(base[..., 3] / 255, o, w, K[M]) * 255
    ys, xs = np.nonzero(sa > 6); bb = [xs.min(), ys.min(), xs.max(), ys.max()]
    for i in range(5):
        b = load('%s_book%d' % (M, i))[..., 3]; ys, xs = np.nonzero(b > 6)
        bb = [min(bb[0], xs.min()), min(bb[1], ys.min()), max(bb[2], xs.max()), max(bb[3], ys.max())]
    box_all = bb if box_all is None else [min(box_all[0], bb[0]), min(box_all[1], bb[1]), max(box_all[2], bb[2]), max(box_all[3], bb[3])]
x0, y0, x1, y1 = box_all; side = int(max(x1 - x0, y1 - y0) * 1.06); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
X0, Y0 = int(cx - side / 2), int(cy - side / 2)


def crop(arr):
    """the square out of a whole render (array H x W x 4), transparent beyond the render"""
    out = np.zeros((side, side, 4), np.float64)
    sx0, sy0 = max(0, X0), max(0, Y0); sx1, sy1 = min(arr.shape[1], X0 + side), min(arr.shape[0], Y0 + side)
    out[sy0 - Y0:sy1 - Y0, sx0 - X0:sx1 - X0] = arr[sy0:sy1, sx0:sx1]
    return out


def save(arr, name, q=90):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA').save(O + name + '.webp', 'WEBP', quality=q, method=6)
    return os.path.getsize(O + name + '.webp')


def clean(arr):
    arr = arr.copy(); arr[..., 3] = np.where(arr[..., 3] < 24, 0, arr[..., 3]); return arr   # no faint specks round a book


def centroid(a):
    ys, xs = np.nonzero(a > 0); wt = a[ys, xs]
    return (xs * wt).sum() / wt.sum(), (ys * wt).sum() / wt.sum()


sizes = {}; lifts = None; vis = None; full_p = {}; pbox = [None] * 5
for M in LOOKS:
    base, o, w = cache[M]
    ba = base[..., 3] / 255; sa = soft(ba, o, w, K[M])
    sb = base.copy(); sb[..., 3] = sa * 255
    sizes[M + '_base'] = save(crop(sb), M + '_base')
    rest_a = []; lv = []
    for i in range(5):
        b = clean(crop(load('%s_book%d' % (M, i)))); u = clean(crop(load('%s_up%d' % (M, i))))
        if (u[0, :, 3] > 0).any() or (u[:, 0, 3] > 0).any() or (u[:, -1, 3] > 0).any() or (u[-1, :, 3] > 0).any():
            raise SystemExit('%s up%d does not fit the square' % (M, i))
        sizes['%s_b%d' % (M, i)] = save(b, '%s_b%d' % (M, i)); sizes['%s_u%d' % (M, i)] = save(u, '%s_u%d' % (M, i))
        rest_a.append(b[..., 3])
        (bx, by), (ux, uy) = centroid(b[..., 3]), centroid(u[..., 3]); lv.append([(ux - bx) / side, (uy - by) / side])
    if lifts is None:
        lifts = lv
    else:
        for i in range(5):
            if abs(lv[i][1] - lifts[i][1]) * side > 0.6:
                raise SystemExit('book%d lifts %.2f px by Day and %.2f px by Night' % (i, lifts[i][1] * side, lv[i][1] * side))
    # 3. what changes round each book when it is lifted
    for i in range(5):
        lf = load('%s_lift%d' % (M, i)); la = lf[..., 3] / 255
        ys, xs = np.nonzero(la > 0); inside = np.zeros(la.shape, bool); inside[ys.min() + 3:ys.max() - 2, xs.min() + 3:xs.max() - 2] = True
        r = load('%s_book%d' % (M, i))[..., 3]; rys, rxs = np.nonzero(r > 60)
        bw, bh = rxs.max() - rxs.min(), rys.max() - rys.min()
        near = np.zeros(la.shape, bool)
        near[max(0, rys.min() - 45):rys.max() + int(bh * 0.3), max(0, rxs.min() - int(bw * 0.7)):rxs.max() + int(bw * 0.7)] = True
        zone = inside & near
        solid = (ba > 0.97) & (la > 0.97) & zone
        diff = np.abs(lf[..., :3] - base[..., :3]).max(axis=2)
        m = Image.fromarray((((diff > 4) & solid) * 255).astype(np.uint8))
        m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))          # no specks along the edges
        m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2.0))      # a soft seam
        ms = np.asarray(m).astype(np.float64) / 255 * solid
        sl = soft(la, o, w, K[M])
        dw = np.clip(sl - sa, 0, 1) * (zone & (o < 0.5) & (la > 0))                      # the shadow on the wall that grows darker
        dw = np.where(dw > 3 / 255, np.clip(dw / np.clip(1 - sa, 1e-3, 1), 0, 1), 0)
        p = np.zeros(lf.shape, np.float64)
        p[..., :3] = np.where(ms[..., None] > 0, lf[..., :3], 0)
        p[..., 3] = np.maximum(ms, dw) * 255
        pc = crop(p); full_p[(M, i)] = pc
        ys, xs = np.nonzero(pc[..., 3] > 1)
        if len(xs) == 0:
            raise SystemExit('%s lift%d: nothing changes' % (M, i))
        bx = [max(0, xs.min() - 2), max(0, ys.min() - 2), min(side, xs.max() + 3), min(side, ys.max() + 3)]
        pbox[i] = bx if pbox[i] is None else [min(pbox[i][0], bx[0]), min(pbox[i][1], bx[1]), max(pbox[i][2], bx[2]), max(pbox[i][3], bx[3])]
    if vis is None:
        # the part of each book that is seen: its outline less the books on its left, which stand in front of it
        al = [a > 60 for a in rest_a]; front = np.zeros_like(al[0]); vb = []
        for i in range(5):
            v = al[i] & ~front; ys, xs = np.nonzero(v); yt, yb = ys.min(), ys.max()
            low = v[int(yt + (yb - yt) * 0.45):yb + 1]; lys, lxs = np.nonzero(low)
            vb.append([lxs.min() / side, yt / side, (lxs.max() + 1) / side, (yb + 1) / side]); front |= al[i]
        for i in range(4):
            if vb[i][2] > vb[i + 1][0]:
                mid = (vb[i][2] + vb[i + 1][0]) / 2; vb[i][2] = mid; vb[i + 1][0] = mid
        vis = [[round(float(v), 4) for v in bx] for bx in vb]
for (M, i), pc in full_p.items():
    a, b, c, d = pbox[i]
    sizes['%s_p%d' % (M, i)] = save(pc[b:d, a:c], '%s_p%d' % (M, i), 92)
RS = 1.35
for M in LOOKS:
    r = load(M + '_rays'); ra = r[..., 3] / 255
    ro, rw = weights(ra); r[..., 3] = soft(ra, ro, rw, K[M]) * 255
    off = (r.shape[1] - 1100) / 2.0
    rside = int(round(side * RS)); rx0 = int(round(X0 + off + side / 2 - rside / 2)); ry0 = int(round(Y0 + off + side / 2 - rside / 2))
    out = np.zeros((rside, rside, 4)); sx0, sy0 = max(0, rx0), max(0, ry0); sx1, sy1 = min(r.shape[1], rx0 + rside), min(r.shape[0], ry0 + rside)
    out[sy0 - ry0:sy1 - ry0, sx0 - rx0:sx1 - rx0] = r[sy0:sy1, sx0:sx1]
    sizes[M + '_rays'] = save(out, M + '_rays')
u = [min(b[0] for b in vis), min(b[1] for b in vis), max(b[2] for b in vis), max(b[3] for b in vis)]
meta = {'square': [int(X0), int(Y0), int(side)], 'boxes': vis,
        'lift': [[round(float(v), 5) for v in l] for l in lifts],
        'patch': [[round(float(v) / side, 5) for v in pbox[i]] for i in range(5)], 'raysScale': RS,
        'centre': [round(float((u[0] + u[2]) / 2), 4), round(float(u[1] + (u[3] - u[1]) * 0.42), 4)]}
json.dump(meta, open(O + 'shelf.json', 'w'), indent=1)
print(json.dumps(meta))
print('lift in pixels of the square', [[round(v * side, 2) for v in l] for l in lifts])
print('sizes KB', {k: v // 1024 for k, v in sorted(sizes.items())}, 'total KB', sum(sizes.values()) // 1024)
