# usage: python3 prep6.py FOLDER_OF_RENDERS   (the renders of fleur_scene2.py: day_base.png, day_book0..4.png, day_rays.png, and Night's)
# Packs the Carpe Diem door pictures: the shelf (its shadow kept soft and close) and each book on its own layer, all cropped
# to the same square, with each book's box and the books' centre, as WebP pictures for the door (Day and Night).
import json, base64, io, os, subprocess, sys
import numpy as np
from PIL import Image
D = (sys.argv[1].rstrip('/') + '/') if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'final') + '/'
def load(p):
    im = Image.open(p)
    if im.mode not in ('RGBA',): im = im.convert('RGBA')
    return im
out = {}; box_all = None
for M in ('day', 'night'):
    subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soften.py'), D + M + '_base.png', D + M + '_base_s.png', '0.42' if M == 'day' else '0.25'], check=True, stdout=subprocess.DEVNULL)
    a = np.asarray(load(D + M + '_base_s.png'))[..., 3]
    ys, xs = np.nonzero(a > 6); bb = [xs.min(), ys.min(), xs.max(), ys.max()]
    for i in range(5):
        b = np.asarray(load(D + '%s_book%d.png' % (M, i)))[..., 3]; ys, xs = np.nonzero(b > 6)
        bb = [min(bb[0], xs.min()), min(bb[1], ys.min()), max(bb[2], xs.max()), max(bb[3], ys.max())]
    box_all = bb if box_all is None else [min(box_all[0], bb[0]), min(box_all[1], bb[1]), max(box_all[2], bb[2]), max(box_all[3], bb[3])]
x0, y0, x1, y1 = box_all; side = int(max(x1 - x0, y1 - y0) * 1.06); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
X0, Y0 = int(cx - side / 2), int(cy - side / 2)
def crop(im):
    o = Image.new('RGBA', (side, side), (0, 0, 0, 0)); o.paste(im.crop((X0, Y0, X0 + side, Y0 + side)), (0, 0)); return o
def webp(im, q=90):
    buf = io.BytesIO(); im.save(buf, 'WEBP', quality=q, method=6); return buf.getvalue()
boxes = None
for M in ('day', 'night'):
    res = {}
    res['base'] = crop(load(D + M + '_base_s.png'))
    bxs = []
    for i in range(5):
        im = crop(load(D + '%s_book%d.png' % (M, i)))
        arr = np.asarray(im).copy(); arr[..., 3] = np.where(arr[..., 3] < 24, 0, arr[..., 3]); im = Image.fromarray(arr, 'RGBA')   # no faint specks round a book
        res['b%d' % i] = im
        a = np.asarray(im)[..., 3]; ys, xs = np.nonzero(a > 40)
        bxs.append([round(xs.min() / side, 4), round(ys.min() / side, 4), round(xs.max() / side, 4), round(ys.max() / side, 4)])
    if boxes is None: boxes = bxs
    out[M] = {}
    for k, im in res.items():
        b = webp(im); open(D + 'w_%s_%s.webp' % (M, k), 'wb').write(b)
        out[M][k] = 'data:image/webp;base64,' + base64.b64encode(b).decode(); print(M, k, im.size, len(b) // 1024, 'KB')
# each book answers the pointer over its own spine: the box of its lower half, where nothing of its neighbour shows
sb = []
for i in range(5):
    a = np.asarray(Image.open(D + 'w_day_b%d.webp' % i).convert('RGBA'))[..., 3]; sd = a.shape[0]
    ys, xs = np.nonzero(a > 60); y0, y1 = ys.min(), ys.max()
    low = a[int(y0 + (y1 - y0) * 0.45):y1, :]; lys, lxs = np.nonzero(low > 60)
    sb.append([round(lxs.min() / sd, 4), round(y0 / sd, 4), round(lxs.max() / sd, 4), round(y1 / sd, 4)])
for i in range(4):
    if sb[i][2] > sb[i + 1][0]: m = round((sb[i][2] + sb[i + 1][0]) / 2, 4); sb[i][2] = m; sb[i + 1][0] = m
boxes = sb
boxes = [[float(v) for v in bx] for bx in boxes]
u = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
out['boxes'] = boxes; out['centre'] = [float(round((u[0] + u[2]) / 2, 4)), float(round(u[1] + (u[3] - u[1]) * 0.42, 4))]
# the rays: rendered on a canvas 1.35 times as wide at the same scale; cut to a square 1.35 times the shelf's, about the same centre
try:
    RS = 1.35
    for M in ('day', 'night'):
        subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soften.py'), D + M + '_rays.png', D + M + '_rays_s.png', '0.42' if M == 'day' else '0.25'], check=True, stdout=subprocess.DEVNULL)
        r = load(D + M + '_rays_s.png'); off = (r.size[0] - 1100) / 2.0
        rside = int(round(side * RS)); rx0 = int(round(X0 + off + side / 2 - rside / 2)); ry0 = int(round(Y0 + off + side / 2 - rside / 2))
        o = Image.new('RGBA', (rside, rside), (0, 0, 0, 0)); o.paste(r.crop((rx0, ry0, rx0 + rside, ry0 + rside)), (0, 0))
        b = webp(o); open(D + 'w_%s_rays.webp' % M, 'wb').write(b); out[M]['rays'] = 'data:image/webp;base64,' + base64.b64encode(b).decode(); print(M, 'rays', o.size, len(b) // 1024, 'KB')
    out['raysScale'] = RS
except FileNotFoundError as e:
    print('no rays yet', e)
json.dump(out, open(D + 'shelf_pics.json', 'w')); print('boxes', boxes, 'centre', out['centre'], 'side', side)
