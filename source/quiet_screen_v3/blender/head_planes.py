"""head_planes.py: a city of the page heads, from its two renders to the light planes the page carries (26 December 2026).

    python3 head_planes.py DAY_DIR NIGHT_DIR OUT_DIR [centre=-7] [width=4096] [lat=-4.4,13] [q=86] [name=value ...]

DAY_DIR and NIGHT_DIR hold channels.npz and info.json (classic_scene.py: a band 160 degrees across, seen from a few metres over the water). The colours are
taken through the same film's curve as the Quiet Screen's lands (land_tone.py), then stored as grey pictures: the brightness (Y) and two colour differences
(C, at half size, one above the other) by Day and by Night, the city's cover (A) and its nearness (D: the eye's height over the horizontal distance, at half
size), so that a page can tint, haze and mirror the city itself. Any colour between blue and rose (hues 228 to 336 degrees) is first moved to the nearer
edge of that range. No haze is laid in: the page adds its own.

  centre  the bearing (degrees, to the right of the scene's own middle) that stands in the middle of the page's card at rest
  d.NAME / n.NAME  an option of land_tone.py for the Day or the Night (d.km=1.5 the light, d.sat=1.1 the colour, n.km=0.04 the moonlight, n.kg, n.ke the lamps)
"""
import io, json, math, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_tone as T

LO, HI = 228.0, 336.0


def hue_clamp(rgb):
    """colours whose hue lies between LO and HI, moved to the nearer edge; their lightness and strength kept"""
    mx, mn = rgb.max(-1), rgb.min(-1)
    c = mx - mn
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    safe = np.where(c > 1e-9, c, 1)
    h = np.where(mx == r, ((g - b) / safe) % 6, np.where(mx == g, (b - r) / safe + 2, (r - g) / safe + 4)) * 60
    bad = (c * 255 >= 1.5) & (h >= LO) & (h <= HI)
    out = rgb.copy()
    lo = bad & (h < (LO + HI) / 2)
    hi = bad & ~lo
    out[lo] = np.stack([mn[lo], mn[lo] + c[lo] * (240 - LO + 2) / 60.0, mx[lo]], -1)
    out[hi] = np.stack([mx[hi], mn[hi], mn[hi] + c[hi] * (360 - HI - 2) / 60.0], -1)
    return out, int(bad.sum())


def grey_webp(a, lossless, q):
    buf = io.BytesIO()
    im = Image.fromarray(a, 'L').convert('RGB')
    im.save(buf, 'WEBP', lossless=True, quality=100, method=6) if lossless else im.save(buf, 'WEBP', quality=q, method=6)
    raw = buf.getvalue()
    back = np.asarray(Image.open(io.BytesIO(raw)).convert('RGB')).astype(int)
    if (back.max(-1) - back.min(-1)).max() >= 2:
        sys.exit('a grey plane came back with colour in it')
    return raw


def graded(folder, opts, day):
    info = json.load(open(os.path.join(folder, 'info.json')))
    d = {k: v.astype(np.float32) for k, v in np.load(os.path.join(folder, 'channels.npz')).items()}
    s = d['A'].shape[1] / (info['lon'] * 2.0) / (4096.0 / 90.0)          # points for each degree, against the Quiet Screen's band
    P = T.parts(d, opts, float(info['haze_km']), s=s)
    A = P['A']
    w = np.maximum(A[..., None], 1e-3)
    c = T.tone((P['land'] if day else P['land'] + (P['lights']) * 1.0) / w, P['expo'])
    sharp, clar, cpx = float(opts.get('sharp', 0.40 if day else 0.25)), float(opts.get('clarity', 0.16 if day else 0.08)), float(opts.get('clarity_px', 22.0)) * s

    def mean(px):
        m = gaussian_filter(A, px, mode='nearest')
        return np.stack([gaussian_filter(c[..., i] * A, px, mode='nearest') for i in range(3)], -1) / np.maximum(m[..., None], 1e-3)
    out = np.clip(c + sharp * (c - mean(1.0 * s + 0.3)) + clar * (c - mean(cpx)), 0.0, 1.0)
    out = np.where(A[..., None] > 0.004, out, 0.0)
    return out, A, d['D'], info


def main():
    args = [a for a in sys.argv[1:] if '=' not in a]
    op = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    day_p, night_p, out = args[:3]
    os.makedirs(out, exist_ok=True)
    od = dict(dict(km='1.5', sat='1.10'), **{k[2:]: v for k, v in op.items() if k.startswith('d.')})
    on = dict(dict(km='0.040', sat='0.90', kg='4.0', ke='1.25', dome='0.6'), **{k[2:]: v for k, v in op.items() if k.startswith('n.')})
    q = int(op.get('q', 86))
    day, A, D, info = graded(day_p, od, True)
    if night_p != '-':
        night, An, Dn, _ = graded(night_p, on, False)
        off = float(np.abs(An - A).mean())
        print('the two renders differ in cover by %.5f' % off)
        if off > 0.01:
            sys.exit('the Day and the Night do not lie on each other')
    else:
        night = day * 0.2
    H0, W0 = A.shape
    l0, l1, lon, H = info['latMin'], info['latMax'], info['lon'], info['eye']
    lat = [float(x) for x in op['lat'].split(',')] if 'lat' in op else None
    if lat is None:
        rows = np.nonzero((A > 0.02).any(1))[0]
        lat = [l0, min(l1, l1 - (rows[0] - 3) / H0 * (l1 - l0))]
    r0, r1 = int(round((l1 - lat[1]) / (l1 - l0) * H0)), int(round((l1 - lat[0]) / (l1 - l0) * H0))
    r0, r1 = max(r0, 0), min(r1, H0)
    top, foot = l1 - r0 / H0 * (l1 - l0), l1 - r1 / H0 * (l1 - l0)
    cut = lambda a: a[r0:r1]
    day, night, A, D = cut(day), cut(night), cut(A), cut(D)
    W = int(op.get('width', W0))
    hh = int(round((r1 - r0) * W / W0 / 4.0)) * 4
    if (W, hh) != (W0, r1 - r0):
        def rs(x):                                                # made smaller on the colour times its cover, so that no dark rim is drawn in
            return np.asarray(Image.fromarray(x.astype(np.float32), 'F').resize((W, hh), Image.LANCZOS)).astype(np.float64)
        a2 = np.clip(rs(A), 0.0, 1.0)
        f = lambda c: np.clip(np.stack([rs(c[..., i] * A) for i in range(3)], -1) / np.maximum(a2[..., None], 1e-3), 0.0, 1.0) * (a2[..., None] > 0.004)
        day, night = f(day), f(night)
        yi, xi = (np.arange(hh) * (r1 - r0) // hh)[:, None], (np.arange(W) * W0 // W)[None, :]
        D = D[yi, xi]
        A = a2
    planes = {}
    for tag, rgb in (('day', day), ('night', night)):
        rgb, moved = hue_clamp(rgb.astype(np.float64)) if op.get('hue', 'clamp') != 'keep' else (rgb.astype(np.float64), 0)   # hue=keep: Ingenium's (its violets are its own)
        pm = rgb * A[..., None]
        R, G, B = pm[..., 0], pm[..., 1], pm[..., 2]
        Y = 0.299 * R + 0.587 * G + 0.114 * B
        Cb, Cr = 0.5 - 0.168736 * R - 0.331264 * G + 0.5 * B, 0.5 + 0.5 * R - 0.418688 * G - 0.081312 * B
        half = lambda x: x.reshape(hh // 2, 2, W // 2, 2).mean((1, 3))
        planes['Y_' + tag] = Y
        planes['C_' + tag] = np.concatenate([half(Cb), half(Cr)], 0)
        print('%s: %d points moved out of the range between blue and rose' % (tag, moved))
    planes['A'] = A
    el = np.radians(top - (np.arange(hh) + 0.5) / hh * (top - foot))[:, None]
    cov = (A > 0.02) & (D < 59.0)
    disp = np.where(cov, H / np.maximum(D * 1000.0 * np.cos(el), 1.0), 0.0)
    for _ in range(4):                                            # carried a few points out past the edges, so that no edge reads as far away
        acc, n = np.zeros_like(disp), np.zeros_like(disp)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                c = np.roll(np.roll(cov, dy, 0), dx, 1)
                acc += np.where(c, np.roll(np.roll(disp, dy, 0), dx, 1), 0)
                n += c
        fill = (~cov) & (n > 0)
        disp = np.where(fill, acc / np.maximum(n, 1), disp)
        cov = cov | fill
    Dh = disp.reshape(hh // 2, 2, W // 2, 2).max((1, 3))
    scale = float(np.ceil(Dh.max() * 1000.0) / 1000.0)
    planes['D'] = Dh / scale
    total = 0
    for k, a in planes.items():
        raw = grey_webp(np.clip(np.round(a * 255), 0, 255).astype(np.uint8), k in ('A', 'D'), q + 2 if k.startswith('C') else q)
        open(os.path.join(out, 'city_%s.webp' % k), 'wb').write(raw)
        total += len(raw)
        print('%-8s %5d x %-4d %7d bytes' % (k, a.shape[1], a.shape[0], len(raw)))
    cen = float(op.get('centre', 0.0))
    # the shore at the card's middle: the lowest land there
    c0 = int((cen + lon) / (2 * lon) * W)
    shore = float(np.median([disp[np.nonzero(cov[:, c])[0][-1], c] for c in range(c0 - W // 60, c0 + W // 60) if cov[:, c].any()]))
    dj = os.path.join(day_p, 'day.json')
    sun = json.load(open(dj))['sun']
    m = dict(id=info['scene'], lon=lon, latMin=round(foot, 4), latMax=round(top, 4), H=H, disp=scale, shore=round(shore, 5), centre=cen,
             sun=[round(((cen - sun[0]) + 180.0) % 360.0 - 180.0, 2), sun[1]], size=[W, hh], haze=info['haze_km'] * 1000.0, places=info.get('places', []))
    json.dump(m, open(os.path.join(out, 'city.json'), 'w'), separators=(',', ':'))
    for tag, rgb in (('day', day), ('night', night)):
        Image.fromarray((np.clip(rgb * A[..., None] + np.array((0.72, 0.81, 0.93) if tag == 'day' else (0.05, 0.085, 0.17)) * (1 - A[..., None]), 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'look_%s.png' % tag))
    print('in all %d KB' % (total // 1024), json.dumps(m)[:400])


if __name__ == '__main__':
    main()
