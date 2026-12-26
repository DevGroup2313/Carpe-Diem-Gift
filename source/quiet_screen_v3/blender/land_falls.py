#!/usr/bin/env python3
"""land_falls.py : real, filmed waterfalls in the Quiet Screen's landscapes, as film makers lay them into a painted view.

The owner's words (26 December 2026): "The waterfalls are all still weirdly placed and also look really fake." Until then the water was computed
(land_water.py). Now it is filmed: each fall comes from a film of a real one, with the rock it falls over, and stands where such falls stand: at the
head of a valley, down a high cliff; none comes out from under a building.

  python land_falls.py cut NAME            a film -> CUTS/NAME.npz: how much water there is at each point, frame by frame (a loop), and the bare rock
  python land_falls.py see NAME            a sheet of it, to look at (CUTS/NAME.jpg)
  python land_falls.py still NAME          the film's picture without its movement and without its water (CUTS/NAME_still.npz), for its cliff
  python land_falls.py set PLACE NIGHT_DIR DAY_DIR PREFIX     the falls of a place (SETS below) laid into its exported pictures (PREFIX_land.png and
                                           the rest, land_export.py png=1), written as the page carries them; the moving water in PREFIX_falls.webp

FALLS_FILMS: where the films lie; FALLS_CUTS: where the cuts are kept. The films, their makers and their licences: FILMS below and README.md.

How the water is lifted off the rock. A point of a film of falling water shows rock and water together: its light is Y = rock * (1 - a) + white * a,
with a the share of it that water and spray cover. The rock is what the point shows when the least water is before it (its darkest moments); where
water always is, the rock is brought in from beside it. White is the fall's own brightest water. a is then the same whatever the light: the page
lays white water over the land's rock in the light of its own hour."""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

FILMS_AT = os.environ.get('FALLS_FILMS', '.')
CUTS_AT = os.environ.get('FALLS_CUTS', '.')

# file; who made it and under what licence; t0, t1: the seconds used (steady); step: every how many-th frame is kept; n: how many frames the loop has;
# fade: over how many of them its end is laid into its beginning; take: every how many-th
# frame is read at all (fps: how many a second are then left); box: x, y, w, h in the film's own points, around the water (soft edges inside it);
# s: the size it is kept at (points of the landscape a point of the film; the landscape has 45.5 to the degree); lip: where the water leaves the
# rock; rock: patches (x, y, w) where only still rock is seen, by which the film is held steady;
# rim: the line, traced by hand, above which nothing of the film's cliff is kept (farther mountains, not its sky, stand behind it);
# floor: the line of the ledge or the trees the water falls behind (nothing below it moves); white: the light of the fall's whitest water; shade: where a
# film shows part of its water in the shade and part in the sun, white by height ((y, white), ...)
FILMS = dict(
    yosemite=dict(file='yosemite.webm', by='G. Edward Johnson', title='Yosemite Upper Falls high flow (2023)', licence='CC BY 4.0', t0=1.2, t1=21.6, step=3, n=138, fade=22,
                  box=(1020, 596, 850, 1090), s=0.335, lip=(1808, 625), rock=((1980, 700, 420), (1430, 640, 260)), white=0.86, still=(860, 0, 2050, 1760), still_s=0.5,
                  floor=((1020, 1690), (1200, 1684), (1318, 1626), (1408, 1588), (1497, 1566), (1542, 1553), (1676, 1545), (1740, 1530), (1800, 1545), (1870, 1560))),
    bridalveil=dict(file='bridalveil.webm', by='G. Edward Johnson', title='Bridalveil Falls from Valley View (2023)', licence='CC BY 4.0', t0=1.0, t1=26.4, step=2, n=180, fade=26,
                    box=(2540, 1062, 180, 392), s=0.95, lip=(2668, 1082), rock=((2060, 960, 440), (2760, 960, 260)), white=0.90, moves=0.030, wide=6, still=(1900, 640, 1560, 1120), still_s=1.0,
                    rim=((1900, 1420), (1950, 1405), (1970, 1290), (1990, 1150), (2010, 1000), (2040, 945), (2105, 925), (2135, 820), (2168, 742), (2200, 730), (2470, 762), (2488, 812), (2520, 833),
                         (2560, 846), (2600, 863), (2630, 881), (2650, 893), (2690, 904), (2760, 907), (2800, 901), (2850, 899), (2880, 893), (2905, 878), (2940, 841), (2962, 820), (2990, 811),
                         (3050, 799), (3100, 789), (3130, 775), (3160, 760), (3200, 735), (3230, 700), (3260, 672), (3290, 650), (3460, 560)),
                    floor=((2540, 1440), (2585, 1436), (2600, 1430), (2612, 1438), (2622, 1420), (2628, 1388), (2640, 1384), (2650, 1395), (2665, 1378), (2720, 1380)),
                    grain=((60, 0), (90, 6), (-60, 0), (-80, -7), (110, 0), (-110, 5), (75, 40), (-70, -40))),
    deer=dict(file='straight.mp4', by='National Park Service (Blum, Wells and Wang)', title='Deer Creek Falls: Falls Straight On', licence='public domain', t0=1.2, t1=9.9, fps=24.0,
              step=1, n=170, fade=36, box=(815, 40, 230, 950), s=0.36, lip=(905, 75), rock=((560, 60, 260), (1000, 40, 330)), white=0.50, moves=0.018, wide=3,
              floor=((815, 985), (1045, 975)), grain=((34, 0), (-30, 0), (44, 9), (-40, 14), (52, -20), (-46, -24))),
)


def frames(film, t0, t1, box, take=1):
    """the film's frames between two moments (every take-th one), the box alone, as they are (8 bits, red green blue)"""
    x, y, w, h = [int(v) for v in box]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.3f' % t0, '-i', os.path.join(FILMS_AT, film), '-t', '%.3f' % (t1 - t0),
                          '-vf', 'framestep=%d,crop=%d:%d:%d:%d' % (take, w, h, x, y), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def shift_of(a, b, most=14):
    """how far b has moved against a, to a fraction of a point, and how sure that is (phase correlation of what is neither very fine nor very broad)"""
    w = np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1])[None]
    A, B = (np.fft.rfft2((k - k.mean()) * w) for k in (a, b))
    r = np.hypot(np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None])
    c = B * np.conj(A)
    c = np.fft.irfft2(c / np.maximum(np.abs(c), 1e-6) * np.exp(-(r / 0.13) ** 2) * (1 - np.exp(-(r / 0.012) ** 2)), a.shape)
    c = np.roll(c, (most, most), (0, 1))[:2 * most + 1, :2 * most + 1]
    y, x = np.unravel_index(np.argmax(c), c.shape)
    fit = lambda l, m, r: 0.0 if abs(l - 2 * m + r) < 1e-9 else float(np.clip(0.5 * (l - r) / (l - 2 * m + r), -0.5, 0.5))
    dy = y + (fit(c[y - 1, x], c[y, x], c[y + 1, x]) if 0 < y < 2 * most else 0)
    dx = x + (fit(c[y, x - 1], c[y, x], c[y, x + 1]) if 0 < x < 2 * most else 0)
    return dx - most, dy - most, float(c[y, x] / (c.std() + 1e-9))


def steady(f):
    """the film's own movement, frame by frame, measured on still rock"""
    boxes = f['rock']
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[0] + b[2] for b in boxes), max(b[1] + b[2] for b in boxes)
    ref, out = None, []
    for fr in frames(f['file'], f['t0'], f['t1'], (x0, y0, x1 - x0, y1 - y0), f.get('take', 1)):
        g = fr[..., 1].astype(np.float32)
        ps = [g[b[1] - y0:b[1] - y0 + b[2], b[0] - x0:b[0] - x0 + b[2]] for b in boxes]
        if ref is None:
            ref = ps
        m = np.array([shift_of(a, b) for a, b in zip(ref, ps)])
        out.append((m[:, :2] * m[:, 2:] ** 2).sum(0) / (m[:, 2] ** 2).sum())
    out = np.array(out)
    return np.stack([ndi.gaussian_filter1d(ndi.median_filter(out[:, i], 7, mode='nearest'), 2.0, mode='nearest') for i in (0, 1)], 1)


def fill_in(v, hole, reach=(1.5, 3, 6, 12, 24, 48)):
    """what lies round a hole brought into it: from close by at its edge, from farther off in its middle"""
    v, k = v.copy(), (~hole).astype(np.float32)
    done = ~hole
    for r in reach:
        m = ndi.gaussian_filter(k, r)
        q = np.stack([ndi.gaussian_filter(v[..., i] * k, r) for i in range(v.shape[2])], -1) / np.maximum(m[..., None], 1e-6)
        new = ~done & (m > 0.06)
        v[new] = q[new]
        done |= new
    # (its steps smoothed away)
    m = ndi.gaussian_filter(np.stack([v[..., i] for i in range(v.shape[2])], -1), (5, 5, 0))
    t = np.clip(ndi.distance_transform_edt(hole) / 5.0, 0, 1)[..., None]
    return v * (1 - t) + m * t


def grain_in(v, hole, src):
    """the rock's own grain laid over what was brought into a hole: taken from the rock beside it (src: how far off, in points, to each side), so
    that no smooth patch is left there"""
    ok = ndi.gaussian_filter((~hole).astype(np.float32), 9)
    base = np.stack([ndi.gaussian_filter(v[..., i] * ~hole, 9) for i in range(v.shape[2])], -1) / np.maximum(ok[..., None], 1e-3)
    grain = np.where(hole[..., None], 1.0, np.clip(v / np.maximum(base, 1e-3), 0.45, 2.2))
    good = ndi.binary_erosion(~hole, iterations=3)
    out, got = np.ones_like(v), np.zeros(hole.shape, bool)
    yy, xx = np.mgrid[0:hole.shape[0], 0:hole.shape[1]]
    for dx, dy in src:
        x, y = xx + dx, yy + dy
        inside = (x >= 0) & (x < hole.shape[1]) & (y >= 0) & (y < hole.shape[0])
        x, y = np.clip(x, 0, hole.shape[1] - 1), np.clip(y, 0, hole.shape[0] - 1)
        take = inside & good[y, x] & ~got
        out[take] = grain[y[take], x[take]]
        got |= take
    t = np.clip(ndi.distance_transform_edt(hole) / 3.0, 0, 1)[..., None]
    return v * (1 - t) + v * out * t


LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)


def taken(name):
    """a film's frames around the fall, steady, at the landscape's own scale, in linear light (kept beside the cuts, to work on again)"""
    f = FILMS[name]
    s, (bx, by, bw, bh) = f['s'], f['box']
    at = os.path.join(CUTS_AT, name + '_v.npy')
    if os.path.exists(at) and json.load(open(at[:-4] + '.json')).get('from') == repr((f['file'], f['t0'], f['t1'], f['box'], s, f.get('take', 1), f['rock'])):
        return np.load(at, mmap_mode='r'), np.array(json.load(open(at[:-4] + '.json'))['mv'])
    mv = steady(f)
    print(name, 'the camera moves by at most', np.abs(mv).max(0).round(2), 'points over', len(mv), 'frames')
    pad = int(np.ceil(np.abs(mv).max())) + 3
    w, h = int(round(bw * s)), int(round(bh * s))
    got = []
    for i, fr in enumerate(frames(f['file'], f['t0'], f['t1'], (bx - pad, by - pad, bw + 2 * pad, bh + 2 * pad), f.get('take', 1))):
        dx, dy = mv[min(i, len(mv) - 1)]
        # (each colour made linear first, so that the light is averaged as light)
        lin = (np.asarray(fr, np.float32) / 255.0) ** 2.2
        b = (pad + dx, pad + dy, pad + dx + bw, pad + dy + bh)
        got.append(np.clip(np.stack([np.asarray(Image.fromarray(lin[..., k]).resize((w, h), Image.LANCZOS, box=b)) for k in range(3)], -1), 0, 1).astype(np.float16))
    np.save(at, np.stack(got))
    json.dump({'from': repr((f['file'], f['t0'], f['t1'], f['box'], s, f.get('take', 1), f['rock'])), 'mv': mv.round(3).tolist()}, open(at[:-4] + '.json', 'w'))
    return np.load(at, mmap_mode='r'), mv


def under(line, box, s, w, h):
    """which points lie below a line given in the film's own points"""
    xs = box[0] + (np.arange(w) + 0.5) / s
    y = np.interp(xs, [p[0] for p in line], [p[1] for p in line])
    return (box[1] + (np.arange(h) + 0.5) / s)[:, None] > y[None]


def cut(name):
    f = FILMS[name]
    v, mv = taken(name)
    T, h, w, _ = v.shape
    L = np.stack([np.asarray(q, np.float32) @ LUM for q in v])
    some = np.asarray(v[::max(1, T // 150)], np.float32)
    dark, mid = np.percentile(some, 3, axis=0).astype(np.float32), np.median(some, axis=0).astype(np.float32)
    sd = ndi.gaussian_filter(L.std(0), 1.0)
    low = under(f['floor'], f['box'], f['s'], w, h) if 'floor' in f else np.zeros((h, w), bool)
    # where the water is: what moves, together with what is always white, in one piece with the fall's middle
    hot = ((sd > f.get('moves', 0.022)) | (mid @ LUM > 0.62 * f['white'])) & ~low      # (moves, wide: how much a point must change to be water; how far round it is looked for)
    lab, k = ndi.label(ndi.binary_closing(hot, iterations=2))
    core = lab[(mid @ LUM > 0.5 * f['white']) & ~low]
    on = lab == np.bincount(core[core > 0]).argmax()
    on = ndi.binary_fill_holes(ndi.binary_dilation(on, iterations=int(f.get('wide', 5))))
    # the rock behind it: its darkest moments; where they are lighter than the rock round about, there is always water: the rock is brought in
    round_ = grain_in(fill_in(dark, on), on, f.get('grain', ((-60, 0), (-90, 7), (60, 0), (90, -9), (-120, 0), (120, 5), (-150, 12), (150, 0), (-190, 0), (190, 0))))
    dl, rl = dark @ LUM, round_ @ LUM
    t = np.clip((dl / np.maximum(rl, 1e-3) - 1.0) / 0.35, 0, 1) * on
    t = ndi.gaussian_filter(t, 1.0)[..., None]
    rock = dark * (1 - t) + round_ * t
    rl = rock @ LUM
    soft = np.clip(ndi.gaussian_filter(on.astype(np.float32), 2.0) * 2.0 - 0.6, 0, 1)
    if low.any():
        soft = soft * np.clip(1.0 - ndi.gaussian_filter(low.astype(np.float32), 0.8) * 1.0, 0, 1)
    n0 = f.get('floor_noise', 0.012)
    white = np.full((h, 1), f['white'], np.float32)
    if 'shade' in f:
        white = np.interp(f['box'][1] + (np.arange(h) + 0.5) / f['s'], [q[0] for q in f['shade']], [q[1] for q in f['shade']]).astype(np.float32)[:, None]
    a = np.clip((L - rl) / np.maximum(white - rl, 0.05), 0, 1.0)
    a = np.clip(a - n0, 0, 1) / (1 - n0) * soft
    # (the thinnest veils a little smoothed: a film's own noise is as strong as they are)
    thin = ndi.gaussian_filter(a, (0.8, 1.0, 1.0))
    t = np.clip(thin / 0.10, 0, 1)
    a = thin * (1 - t) + a * t
    b = np.sqrt(a).astype(np.float32)
    # the loop: n frames, every step-th one; the last ones run on into the first, each keeping its own movement (what differs from the mean
    # is mixed by sine and cosine, so that the water does not grow dull there); begun where its shape comes back closest
    n, st, fd = f['n'], f['step'], f['fade']
    need = (n + fd) * st
    if need > T:
        sys.exit('%s: %d frames wanted, the film has %d' % (name, need, T))
    small = ndi.zoom(ndi.gaussian_filter1d(b, 5, axis=0)[::st], (1, 0.25, 0.25), order=1)
    starts = range(0, T - need + 1, st)
    d = [float(np.mean([np.abs(small[i // st + k] - small[i // st + n + k]).mean() for k in range(0, fd, 2)])) for i in starts]
    s0 = list(starts)[int(np.argmin(d))]
    q = b[s0:s0 + need:st]
    mu = b.mean(0)
    out = q[:n].copy()
    for k in range(fd):
        th = (k + 0.5) / fd * np.pi / 2
        out[k] = mu + (q[k] - mu) * np.sin(th) + (q[n + k] - mu) * np.cos(th)
    out = np.clip(out, 0, 1)
    print('  %s: loop of %d frames from frame %d (return %.4f; others %.4f to %.4f)' % (name, n, s0, min(d), min(d), max(d)))
    np.savez_compressed(os.path.join(CUTS_AT, name + '.npz'), b=np.uint8(out * 255 + 0.5), rock=rock.astype(np.float16), mid=mid.astype(np.float16),
                        on=on, mean=mu.astype(np.float16), fps=np.float32(f.get('fps', 30.0) / st), s=np.float32(f['s']), box=np.array(f['box'], np.float32))
    see(name)


def see(name):
    z = np.load(os.path.join(CUTS_AT, name + '.npz'))
    b, rock = z['b'].astype(np.float32) / 255.0, z['rock'].astype(np.float32)
    g = lambda q: np.uint8(255 * np.clip(q, 0, 1) ** (1 / 2.2) + 0.5)
    k = [0, len(b) // 3, 2 * len(b) // 3]
    rows = [g(rock), g(z['mid'].astype(np.float32))] + [g(rock * (1 - b[i][..., None] ** 2) + 0.86 * b[i][..., None] ** 2) for i in k] + [np.repeat(np.uint8(b[k[0]] * 255)[..., None], 3, 2)]
    Image.fromarray(np.concatenate(rows, 1)).save(os.path.join(CUTS_AT, name + '.jpg'), quality=92)


def still(name):
    """the film's picture without its movement: the middle value of some thirty of its frames, steady, in linear light; its water taken out"""
    f = FILMS[name]
    (x, y, w, h), k = f['still'], f['still_s']
    v, mv = taken(name)
    pad = int(np.ceil(np.abs(mv).max())) + 3
    W, H = int(round(w * k)), int(round(h * k))
    every = max(1, len(mv) // 30)
    got = []
    for i, fr in enumerate(frames(f['file'], f['t0'], f['t1'], (x - pad, y - pad, w + 2 * pad, h + 2 * pad), f.get('take', 1))):
        if i % every or len(got) >= 31:
            continue
        dx, dy = mv[min(i, len(mv) - 1)]
        lin = (np.asarray(fr, np.float32) / 255.0) ** 2.2
        b = (pad + dx, pad + dy, pad + dx + w, pad + dy + h)
        got.append(np.stack([np.asarray(Image.fromarray(lin[..., q]).resize((W, H), Image.LANCZOS, box=b)) for q in range(3)], -1).astype(np.float16))
    m = np.clip(np.median(np.stack(got).astype(np.float32), 0), 0, 1)
    z = np.load(os.path.join(CUTS_AT, name + '.npz'))
    # the water's place, with the rock the cut found behind it
    bx, by, bw, bh = f['box']
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, t = ((xx + 0.5) / k + x - bx) * f['s'] - 0.5, ((yy + 0.5) / k + y - by) * f['s'] - 0.5
    on = ndi.gaussian_filter(ndi.binary_dilation(z['on'], iterations=2).astype(np.float32), 1.5)
    on = ndi.map_coordinates(on, [t, u], order=1, mode='constant')[..., None]
    r = np.stack([ndi.map_coordinates(z['rock'][..., q].astype(np.float32), [t, u], order=1, mode='nearest') for q in range(3)], -1)
    m = m * (1 - on) + r * on
    # its sky: what is as blue as the sky at the top and joined to it; at the edge a point's share of sky is what blue it has beyond grey
    A = np.ones((H, W), np.float32)
    if f.get('sky', True):
        e = m[..., 2] - 0.5 * (m[..., 0] + m[..., 1])
        g = m ** (1 / 2.2)
        blue = (g[..., 2] > 1.5 * g[..., 0]) & (g[..., 2] > 0.28)
        lab, n = ndi.label(blue)
        top = np.unique(lab[0][lab[0] > 0])
        sky = np.isin(lab, top)
        if sky.any():
            es = float(np.median(e[sky]))
            near = ndi.binary_dilation(sky, iterations=5)
            A = np.where(near, 1 - np.clip(e / es, 0, 1), 1.0)
            A = np.where(sky & ~ndi.binary_dilation(~sky, iterations=3), 0.0, A).astype(np.float32)
            c = np.median(m[sky], 0)
            m = np.clip((m - (1 - A[..., None]) * c) / np.maximum(A[..., None], 0.25), 0, 1)
            full = fill_in(m, A < 0.6, (1, 2, 4, 8))
            t = np.clip((A - 0.3) / 0.6, 0, 1)[..., None]
            m = full * (1 - t) + m * t
    if 'rim' in f:
        line = np.interp(x + (np.arange(W) + 0.5) / k, [p[0] for p in f['rim']], [p[1] for p in f['rim']])
        line = line + 2.2 * noise((1, W), 5, 3)[0] + 1.2 * noise((1, W), 1.6, 4)[0]
        A = A * np.clip((y + (np.arange(H) + 0.5) / k)[:, None] - line[None] + 0.5, 0, 1).astype(np.float32)
    np.savez_compressed(os.path.join(CUTS_AT, name + '_still.npz'), rgb=m.astype(np.float16), A=A.astype(np.float16), at=np.array([x, y, k], np.float32))
    g = np.uint8(255 * np.clip(m, 0, 1) ** (1 / 2.2) * (0.25 + 0.75 * A[..., None]) + 0.5)
    Image.fromarray(g).save(os.path.join(CUTS_AT, name + '_still.jpg'), quality=92)
    print('  ', name, 'still', m.shape)


# The falls of each place. film: whose water; az, el: where its lip stands in the view (degrees); s: its size there (points of the landscape a point
# of the film); mirror: turned round, left for right (so that its light comes from the side the landscape's comes from, and no two are alike);
# play: how many of its frames a second (a fall shown smaller than it is must run faster by the square root of that, or it looks like slow smoke); v: how far its water moves from one frame to the next, at the lip and at the foot (points of the tile,
# across and down; land_falls.py's own measure), by which two frames are laid into one another without a double; day, night: the light on its white
# water (as the screen shows it, at the lip and at the foot).
# size: its frames kept this much smaller than the cut (a fall shown small needs no more); lean: a fall that drifts to one side in its film comes down
#   straighter: at each height the film is taken this much farther along (points across a point down);
# wall: the film's own cliff stands behind the place, in the gaps ((outline, how far in km), ...), where the render has nothing nearer than that:
#   keep: farther mountains of the render show above its rim; tone: its colour against the film's, by day and by night (linear); air: how much of it the air hides; lower: its rim brought down on one side
#   ((film x, how high above the lip the rim may stand), ...), the rock under it pressed together down to the height `still` (film y), so that its cracks
#   keep level; x: the film's own points it is taken from
# inside: the outline (azimuth, elevation) within which a fall and its rock are seen: the edge of the cliff above, the roofs before it below;
# before: and what is nearer than that (km), trees and bushes, stays before it (the trees planted for it do so by themselves)
# patch: the film's wet rock about the fall laid into the render's cliff: wide: how far (degrees, across, and above and below); dark: how light a
#   point of the film may be to be taken (the wet rock is dark); tone: as above, but against the render's own rock there; wet: the render's rock
#   darkened about the fall by so much
SETS = dict(
    vale=[
        # the head of the valley: a mighty fall over the far cliff, seen above the bridge and through its arch
        dict(film='yosemite', az=-0.35, el=7.15, s=0.335, mirror=True, play=17, v=(0.7, 1.0, 0.7, 1.5), day=((1.0, 0.985, 0.95), (0.97, 0.965, 0.95)), night=((0.52, 0.59, 0.70), (0.46, 0.53, 0.64)), gain=1.12,
             wall=dict(gap=((((-10.5, 15.6), (12.5, 15.6), (12.5, -0.8), (-10.5, -0.8)), 0.50),), x=(880, 2850), air=0.15, day=(1.27, 1.09, 0.84), night=(0.0150, 0.0205, 0.0300), still=1480, even=0.78,
                       lower=((1808, 75), (1900, 95), (2000, 108), (2200, 135), (2480, 158), (2600, 140), (2700, 92), (2780, 28), (2840, -30), (2910, -60)))),
        # on the right a brook comes out of the wood over the cliff's level edge and falls beside the great hall, clear of its roof, into the trees
        dict(film='bridalveil', az=27.60, el=13.20, s=0.87, size=0.66, mirror=True, lean=-0.10, play=27, before=0.3112, v=(0.06, 0.9, 0.03, 0.9), day=((0.80, 0.83, 0.86), (0.72, 0.76, 0.80)), night=((0.42, 0.49, 0.60), (0.36, 0.43, 0.54)),
             inside=((26.1, 12.60), (26.55, 12.88), (27.0, 13.06), (27.25, 13.14), (27.45, 13.26), (27.95, 13.30), (28.1, 13.42), (28.4, 13.56), (28.75, 13.60), (29.15, 13.55), (29.3, 14.0), (30.6, 14.3), (30.6, 5.6), (27.6, 5.6),
                     (27.05, 6.6), (26.98, 8.25), (26.0, 8.2), (25.9, 9.5), (25.95, 11.5)),
             patch=dict(wide=(1.75, 0.4, 7.2), dark=(0.17, 0.36), day=1.0, night=1.0, wet=0.25)),
        # over the wooded edge on the left, down into the wood behind the long hall
        dict(film='deer', az=-25.90, el=13.94, s=0.31, size=0.80, mirror=True, play=22, v=(0.0, 4.0, 0.0, 8.0), day=((1.0, 0.985, 0.95), (0.96, 0.955, 0.94)), night=((0.48, 0.55, 0.66), (0.42, 0.49, 0.60)), gain=1.20,
             inside=((-27.6, 14.25), (-26.5, 13.95), (-26.0, 13.78), (-25.5, 13.5), (-25.3, 13.0), (-25.35, 11.0), (-25.2, 9.07), (-27.55, 9.14)),
             patch=dict(wide=(0.85, 0.3, 6.0), dark=None, wet=0.55)),
    ],
    city=[
        # the head of the town's valley: the granite cliff under the snowy peak, whose snow feeds the fall; a forest at its foot, behind the river's bridge
        dict(film='bridalveil', az=0.10, el=6.95, s=0.66, size=0.80, play=28, v=(-0.15, 0.9, -0.1, 0.9), day=((1.0, 0.985, 0.95), (0.97, 0.965, 0.95)), night=((0.52, 0.60, 0.74), (0.46, 0.54, 0.68)),
             wall=dict(gap=((((-14, 15.6), (13, 15.6), (13, 4.6), (3.05, 4.6), (3.05, 4.9), (-4.4, 4.9), (-14, 4.6)), 0.80),
                            (((-2.5, 1.3), (-2.5, 3.5), (-3.2, 3.95), (-4.38, 4.1), (-4.42, 5.4), (3.05, 5.4), (2.95, 4.3), (2.72, 3.4), (2.72, 1.3)), 0.50),
                            (((-2.05, -0.62), (-2.05, 1.6), (2.45, 1.6), (2.45, -0.62)), 0.40)),
                       x=(1900, 3420), keep=True, air=0.12, day=(1.22, 1.04, 0.83), night=(0.0170, 0.0265, 0.0440), green=(0.80, 0.80), dim=(2.3, 1.0, 0.45),
                       mend=(((6.17, 4.17), (6.98, 4.17), (6.98, 3.60), (6.17, 3.50)), ((8.05, 5.13), (9.16, 5.13), (9.16, 4.94), (8.40, 4.80), (8.30, 4.45), (8.12, 4.45))), lamps=((0.2, 0.8), 0.13),
                       still=((1900, 1400), (2450, 1400), (2560, 1150), (2620, 1064), (2720, 1064), (2800, 1200), (2900, 1400), (3460, 1400)),
                       lower=((1900, 60), (2020, 110), (2100, 140), (2190, 152), (2300, 150), (2450, 135), (2560, 118), (2650, 104), (2760, 102), (2860, 108), (2960, 122), (3100, 118), (3200, 90), (3300, 40),
                              (3400, 0), (3460, -30)))),
        # The owner's words (26 December 2026): "that one lone waterfall ... looks HORRIBLE. Why is there only one???" So Velaris's head
        # fall has company, each where water would come down: out of the woods over the cliffs on either side of the town, and from the
        # snow of the two far peaks, faint in the air.
        # on the far left, over the dark cliff above the high houses: a brook leaves the wood at the ledge and falls behind their roofs
        dict(film='deer', az=-38.2, el=12.55, s=0.165, size=0.6, mirror=True, play=22, before=0.485, v=(0.0, 4.0, 0.0, 8.0),
             day=((1.0, 0.985, 0.95), (0.96, 0.955, 0.94)), night=((0.48, 0.55, 0.66), (0.42, 0.49, 0.60)), gain=1.15,
             inside=((-39.1, 12.75), (-37.3, 12.75), (-37.25, 9.2), (-39.15, 9.2)),
             patch=dict(wide=(0.55, 0.25, 3.6), dark=None, wet=0.45)),
        # left of the domed house: down the pale rock face, between the tall house and the trees
        dict(film='bridalveil', az=-26.0, el=11.9, s=0.34, size=0.5, mirror=True, play=27, before=0.372, v=(0.06, 0.9, 0.03, 0.9),
             day=((0.92, 0.93, 0.95), (0.84, 0.86, 0.89)), night=((0.44, 0.51, 0.62), (0.38, 0.45, 0.56)),
             inside=((-26.85, 12.05), (-25.25, 12.05), (-25.25, 9.3), (-26.85, 9.3)),
             patch=dict(wide=(0.7, 0.3, 3.0), dark=(0.17, 0.36), day=1.0, night=1.0, wet=0.25)),
        # right of the castle's hill: out of the trees over the outcrop's edge, down between the stone house and the tall yellow one
        dict(film='bridalveil', az=25.0, el=12.1, s=0.40, size=0.5, play=26, before=0.383, v=(0.06, 0.9, 0.03, 0.9),
             day=((0.92, 0.93, 0.95), (0.84, 0.86, 0.89)), night=((0.44, 0.51, 0.62), (0.38, 0.45, 0.56)),
             inside=((24.4, 12.3), (25.6, 12.3), (25.6, 8.95), (24.45, 8.95)),
             patch=dict(wide=(0.7, 0.3, 3.4), dark=(0.17, 0.36), day=1.0, night=1.0, wet=0.25)),
        # far right, seen on a wide screen: over the ledges below the wood, behind the last houses
        dict(film='deer', az=38.0, el=13.6, s=0.12, size=0.5, mirror=True, play=22, before=0.485, v=(0.0, 4.0, 0.0, 8.0),
             day=((1.0, 0.985, 0.95), (0.96, 0.955, 0.94)), night=((0.48, 0.55, 0.66), (0.42, 0.49, 0.60)), gain=1.1,
             inside=((37.3, 13.8), (38.7, 13.8), (38.7, 10.4), (37.3, 10.4)),
             patch=dict(wide=(0.45, 0.25, 3.0), dark=None, wet=0.4)),
    ],
)
SHEET_W = 4096


def within(outline, a0, e1, K, W, H):
    """how much of each point lies within an outline (azimuth, elevation): drawn four times finer and made small again (soft, exact edges)"""
    big = Image.new('L', (W * 4, H * 4))
    ImageDraw.Draw(big).polygon([((x - a0) * K * 4, (e1 - y) * K * 4) for x, y in outline], fill=255)
    return np.asarray(big.resize((W, H), Image.BOX), np.float32) / 255.0


def even_out(col, al, px, much, near):
    """a cliff's own broad shadows made lighter (much: 0 to 1), its cracks and edges kept: beside a fall the film shows a dark band of wet rock that never
    moves, and on a screen it reads as a stain. px: how wide a neighbourhood gives the brightness to come near to; near: where (0 to 1)"""
    l = np.log(np.maximum(col @ LUM, 0.004))
    a = (al > 0.5).astype(np.float32)
    box = lambda q, r: ndi.uniform_filter(q * a, r) / np.maximum(ndi.uniform_filter(a, r), 1e-3)
    m = box(l, 25)                                                       # the broad light, its edges kept (a guided filter)
    c = np.maximum(box(l * l, 25) - m * m, 0)
    c = c / (c + 0.10)
    broad = box(c, 25) * l + box(m * (1 - c), 25)
    aim = l * a + (1 - a) * m
    aim = ndi.percentile_filter(aim[::4, ::4], 66, size=(13, px // 4)).repeat(4, 0).repeat(4, 1)[:l.shape[0], :l.shape[1]]
    aim = ndi.gaussian_filter(aim, 14)
    return col * np.exp(np.clip(aim - broad, 0, 1.6) * much * near)[..., None]


def light_on(c, w):
    """the light of white water where it covers a point by w: white at its heart, a little blue and deeper where it is thin (as the page's own falls())"""
    y = (c * np.array([0.30, 0.50, 0.20], np.float32)).sum(-1, keepdims=True)
    t = np.clip((w - 0.30) / 0.70, 0, 1)[..., None]
    t = t * t * (3 - 2 * t)
    return np.clip(c * np.array([0.80, 0.87, 0.96], np.float32) * (1 - t) + (c * 0.55 + y * 0.45) * 1.16 * t, 0, 1)


def noise(shape, px, seed):
    n = ndi.gaussian_filter(np.random.default_rng(seed).normal(size=shape).astype(np.float32), px)
    return n / n.std()


def place_falls(place, night, day, pre):
    """see the top of this file: the falls of a place laid into its pictures"""
    meta = json.load(open(pre + '.json'))
    a0, a1, e1, e0 = meta['az'][0], meta['az'][1], meta['el'][0], meta['el'][1]
    W, H = meta['size']
    K = W / (a1 - a0)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    az, el = a0 + (xx + 0.5) / K, e1 - (yy + 0.5) / K
    pic = {'night': np.asarray(Image.open(pre + '_land.png').convert('RGB'), np.float32) / 255.0,
           'day': np.asarray(Image.open(pre + '_day_land.png').convert('RGB'), np.float32) / 255.0}
    lit = np.asarray(Image.open(pre + '_lights.png').convert('RGB'), np.float32) / 255.0
    mask = np.asarray(Image.open(pre + '_mask.png').convert('RGB'), np.float32) / 255.0
    A, air = mask[..., 0].copy(), mask[..., 1].copy()
    # the last rows: the render's own water lies there, seen edge on, as pale as the sky; it showed as short white dashes all along the shore, and the
    # lake the page draws begins below it. The rock just above is turned over into them, darker toward the water, as wet stone is
    last = H - 6
    for r in range(last, H):
        for q, wet in ((pic['night'], 0.93), (pic['day'], 0.93), (lit, 0.93), (air, 1.0), (A, 1.0)):
            q[r] = q[2 * last - 1 - r] * wet ** (r - last + 1)
    z = np.load(os.path.join(night, 'clean.npz' if os.path.exists(os.path.join(night, 'clean.npz')) else 'dry.npz'))
    D = z['D'].astype(np.float32)
    k = D.shape[1] / 90.0
    c0, r0 = int(round((a0 + 45.0) * k)), D.shape[0] - H
    D = D[r0:r0 + H, c0:c0 + W]
    new = z['N'].astype(np.float32)[r0:r0 + H, c0:c0 + W] if 'N' in z.files else np.zeros((H, W), np.float32)      # (the trees planted before the falls)
    code, lin = (lambda q: np.clip(q, 0, 1) ** (1 / 2.2)), (lambda q: np.clip(q, 0, 1) ** 2.2)
    cuts, tiles = [], []
    for i, q in enumerate(SETS[place]):
        f = FILMS[q['film']]
        z = np.load(os.path.join(CUTS_AT, q['film'] + '.npz'))
        side = -1.0 if q.get('mirror') else 1.0
        # the landscape's points in the film's own
        fy = f['lip'][1] + (q['el'] - el) * K / q['s']
        lean = q.get('lean', 0.0)
        fx = f['lip'][0] + side * (az - q['az']) * K / q['s'] + lean * np.maximum(fy - f['lip'][1], 0)
        if 'wall' in q or 'patch' in q and q['patch'].get('dark'):
            t = np.load(os.path.join(CUTS_AT, q['film'] + '_still.npz'))
            rgb, sa, (sx, sy, sk) = t['rgb'].astype(np.float32), t['A'].astype(np.float32), t['at']
            blur = max(0.0, 0.42 * sk / q['s'] - 0.35)
            rgb, sa = ndi.gaussian_filter(rgb, (blur, blur, 0)), ndi.gaussian_filter(sa, blur)
        if 'wall' in q:
            w = q['wall']
            # the rim of the film's cliff, column by column, and how far each column slides down
            fc = np.arange(rgb.shape[1], dtype=np.float32)
            rim = np.argmax(sa > 0.6, axis=0) / sk + sy
            rim = ndi.gaussian_filter1d(ndi.median_filter(rim, 41, mode='nearest'), 14, mode='nearest')
            cx = (fc + 0.5) / sk + sx
            may = f['lip'][1] - np.interp(cx, [p[0] for p in w['lower']], [p[1] for p in w['lower']])
            down = np.where(cx >= w['lower'][0][0], np.maximum(may - rim, 0), 0)
            down = ndi.gaussian_filter1d(down, 6, mode='nearest')
            rs = rim + down                                              # where the rim stands now
            r0_, r1_ = (np.interp(fx.ravel(), cx, k_).reshape(fx.shape) for k_ in (rim, rs))
            yb = w['still'] if np.isscalar(w['still']) else np.interp(fx.ravel(), [p[0] for p in w['still']], [p[1] for p in w['still']]).reshape(fx.shape)
            gy = np.where(fy < yb, yb - (yb - fy) * (yb - r0_) / np.maximum(yb - r1_, 1), fy)
            gy = np.where(fy < r1_ - 60, r0_ - 60 + (fy - (r1_ - 60)), gy)          # (above the rim: its trees, as they are)
            u, v = (fx - sx) * sk - 0.5, (gy - sy) * sk - 0.5
            col = np.stack([ndi.map_coordinates(rgb[..., c], [v, u], order=1, mode='nearest') for c in range(3)], -1)
            al = ndi.map_coordinates(sa, [v, u], order=1, mode='nearest') * (gy > sy + 1)
            al = al * np.clip((fx - w['x'][0]) / 40, 0, 1) * np.clip((w['x'][1] - fx) / 60, 0, 1)
            if w.get('even'):
                path = side * np.interp(np.clip(fy, f['lip'][1], None).ravel(), *axis_of(z, f, lean)).reshape(fy.shape) * q['s'] / K + q['az']
                r_ = np.clip((np.abs(az - path) - 1.6) / 2.2, 0, 1)
                col = even_out(col, al, 260, w['even'], 1 - r_ * r_ * (3 - 2 * r_))
            far = np.zeros((H, W), np.float32)
            for outline, behind in w['gap']:
                far = np.maximum(far, ndi.gaussian_filter((D > behind).astype(np.float32), 0.55) * within(outline, a0, e1, K, W, H))
            if w.get('green'):                                      # its green, less bright: a film's young leaves beside a render's
                g_ = np.clip((col[..., 1] / np.maximum(np.maximum(col[..., 0], col[..., 2]), 1e-3) - 1.0) / 0.25, 0, 1)[..., None]
                col = col * (1 - g_) + ((col @ LUM)[..., None] * (1 - w['green'][0]) + col * w['green'][0]) * w['green'][1] * g_
            # what is nearer stays before it; what is farther goes (or, with keep, shows above its rim)
            n = 1.0 - far * (al if w.get('keep') else 1.0)
            for d_ in ('day', 'night'):
                g = col * np.array(w[d_], np.float32) if d_ == 'day' else (0.45 * col + 0.55 * (col @ LUM)[..., None]) * np.array(w[d_], np.float32) * 5.2
                if d_ == 'night':
                    if w.get('dim'):                                # by night the foot of the valley lies in the shadow of its sides
                        t = np.clip((el - w['dim'][1]) / (w['dim'][0] - w['dim'][1]), 0, 1)
                        g = g * (w['dim'][2] + (1 - w['dim'][2]) * t * t * (3 - 2 * t))[..., None]
                    if w.get('lamps'):                              # the town's lamps on what stands just behind it
                        (l0, l1), much = w['lamps']
                        g = g + (0.35 * col + 0.65 * (col @ LUM)[..., None]) * np.array([1.0, 0.62, 0.27], np.float32) * (much * np.exp(-np.maximum(el - l0, 0) / l1))[..., None]
                    g = np.clip(g, 0, 1)
                pic[d_] = pic[d_] * n[..., None] + code(g) * (al * (1 - n * A))[..., None]
            air = np.where(far > 0.01, (air * A * n + w['air'] * al * (1 - n * A)) / np.maximum(A * n + al * (1 - n * A), 1e-3), air)
            for outline in w.get('mend', ()):                       # a terrace's side on which the ground had been drawn out into green stripes: stone again
                P = pic['day']
                L = P @ LUM
                pick = ndi.gaussian_filter(np.clip((L - 0.34) / 0.08, 0, 1), 0.4) * within(outline, a0, e1, K, W, H)      # (the trees before it are darker)
                core = pick > 0.8
                t = col @ LUM
                t = np.clip(t / np.maximum(ndi.gaussian_filter(t, 7), 1e-3), 0.5, 1.5) ** 0.45
                for d_ in ('day', 'night'):
                    stone = (pic[d_][core] @ LUM).mean() * (np.array([1.12, 0.98, 0.80]) if d_ == 'day' else np.array([0.88, 1.0, 1.13]))
                    pic[d_] = pic[d_] * (1 - pick[..., None]) + np.clip(stone * 0.88 * t[..., None], 0, 1) * pick[..., None]
            lit_ = lit
            lit = lit * n[..., None]
            # (the small picture of their glow, over the whole height, loses what they lose)
            g_ = np.asarray(Image.open(pre + '_glow.jpg').convert('RGB'), np.float32)
            top_ = np.zeros((int(round((meta['glow']['el'][0] - e1) * K)), W), np.float32)
            small = lambda q: np.asarray(Image.fromarray(np.concatenate([top_, q])).resize((g_.shape[1], g_.shape[0]), Image.BOX))
            g_ = g_ * ((small(lit.sum(-1)) + 0.002) / (small(lit_.sum(-1)) + 0.002))[..., None]
            Image.fromarray(np.uint8(np.clip(g_, 0, 255) + 0.5)).save(pre + '_glow.jpg', quality=90, optimize=True, subsampling=0)
            A = A * n + al * (1 - n * A)
            seen = np.clip(1 - n * mask[..., 0], 0, 1)
        else:
            w = q['patch']
            seen = within(q['inside'], a0, e1, K, W, H) * (1 - new)
            if 'before' in q:                                       # what is nearer than that (km) stays before the fall
                seen = seen * ndi.gaussian_filter(np.clip((D - q['before'] + 0.0012) / 0.0024, 0, 1), 0.45)
            path = side * np.interp(np.clip(fy, f['lip'][1], None).ravel(), *axis_of(z, f, lean)).reshape(fy.shape) * q['s'] / K + q['az']        # the fall's own middle, by height
            wa, up, dn = w['wide']
            m = np.exp(-np.abs((az - path) / wa) ** 3) * np.clip((q['el'] + up - el) / 0.5, 0, 1) * np.clip((el - (q['el'] - dn)) / 1.2, 0, 1)
            if w.get('dark'):
                u, v = (fx - sx) * sk - 0.5, (fy - sy) * sk - 0.5
                col = np.stack([ndi.map_coordinates(rgb[..., c], [v, u], order=1, mode='nearest') for c in range(3)], -1)
                L = ndi.gaussian_filter(col @ LUM, 2.0)
                dk = np.clip((w['dark'][1] - L) / (w['dark'][1] - w['dark'][0]), 0, 1)
                mm = np.clip(m * 1.5 * dk + 0.10 * noise((H, W), 5, 7 + i) * m, 0, 1) * seen
                near = (np.abs(az - path) < 2.6 * wa) & (el < q['el'] - 0.5) & (el > q['el'] - dn) & (seen > 0.5)
                for d_ in ('day', 'night'):
                    here = lin(pic[d_])
                    base = here[near].mean(0)
                    g = col / col[near & (dk > 0.5)].mean(0) * base * w[d_]
                    pic[d_] = code(here * (1 - mm[..., None]) + g * mm[..., None])
            wetness = np.clip(m * 1.2 + 0.18 * noise((H, W), 7, 17 + i) * m, 0, 1) * seen * w.get('wet', 0)
            for d_ in ('day', 'night'):
                pic[d_] = pic[d_] * (1 - 0.5 * wetness[..., None])
        # the water: its tile, with what stands before it left out, cut down to where there is water
        b = z['b'].astype(np.float32) / 255.0
        ts = q['s'] / float(z['s'])                                   # the landscape's points a point of the cut
        th, tw = b.shape[1:]
        if lean:
            y_ = f['box'][1] + (np.arange(th) + 0.5) / float(z['s'])
            off = lean * np.maximum(y_ - f['lip'][1], 0) * float(z['s'])
            row, x_ = np.arange(th, dtype=np.float32), np.arange(tw, dtype=np.float32)
            at = [np.repeat(row[:, None], tw, 1), x_[None] + off[:, None].astype(np.float32)]
            b = np.sqrt(np.clip(np.stack([ndi.map_coordinates(f_ ** 2, at, order=1, mode='constant') for f_ in b]), 0, 1))
        if side < 0:
            b = b[:, :, ::-1]
        bx, by, bw, bh = f['box']
        left = q['az'] + (side * ((bx if side > 0 else bx + bw) - f['lip'][0])) * q['s'] / K
        top = q['el'] - (by - f['lip'][1]) * q['s'] / K
        px, py = (left - a0) * K + (np.arange(tw) + 0.5) * ts - 0.5, (e1 - top) * K + (np.arange(th) + 0.5) * ts - 0.5
        vis = ndi.map_coordinates(seen, np.meshgrid(py, px, indexing='ij'), order=1, mode='constant')
        if 'foot' in q:
            ee = top - (np.arange(th) + 0.5) * ts / K
            vis = vis * np.clip((ee - q['foot'][0]) / (q['foot'][1] - q['foot'][0]), 0, 1)[:, None]
        b = np.minimum(b * q.get('gain', 1.0) ** 0.5, 1.0) * np.sqrt(vis)[None]
        use = b.max(0) > 0.035
        ys, xs = np.nonzero(use.any(1))[0], np.nonzero(use.any(0))[0]
        y0, y1, x0, x1 = max(0, ys[0] - 2), min(th, ys[-1] + 3), max(0, xs[0] - 2), min(tw, xs[-1] + 3)
        b = b[:, y0:y1, x0:x1]
        v = q['v']
        if q.get('size', 1.0) != 1.0:
            n_, h_, w_ = b.shape
            tw_, th_ = max(8, int(round(w_ * q['size']))), max(8, int(round(h_ * q['size'])))
            b = np.sqrt(np.clip(np.stack([np.asarray(Image.fromarray(f_ ** 2).resize((tw_, th_), Image.LANCZOS)) for f_ in b]), 0, 1))
            v = (v[0] * tw_ / w_, v[1] * th_ / h_, v[2] * tw_ / w_, v[3] * th_ / h_)
        tiles.append(np.uint8(b * 255 + 0.5))
        cuts.append(dict(r=[round(left + x0 * ts / K, 4), round(top - y0 * ts / K, 4), round((x1 - x0) * ts / K, 4), round((y1 - y0) * ts / K, 4)],
                         n=int(b.shape[0]), fps=q['play'], v=[round(float(c), 3) for c in v], day=q['day'], night=q['night']))
    # the sheet: each fall's frames in rows
    y, rows = 0, []
    for c, t in zip(cuts, tiles):
        n, h, w = t.shape
        cols = SHEET_W // w
        r = int(np.ceil(n / cols))
        block = np.zeros((r * h, SHEET_W), np.uint8)
        for j in range(n):
            block[(j // cols) * h:(j // cols) * h + h, (j % cols) * w:(j % cols) * w + w] = t[j]
        c['t'] = [0, y, w, h, cols]
        rows.append(block)
        y += r * h
    sheet = np.concatenate(rows, 0)
    if y > 4096:
        sys.exit('the sheet is %d points high; 4096 at most: %s' % (y, [(t.shape, c['t']) for c, t in zip(cuts, tiles)]))
    Image.fromarray(sheet).save(pre + '_falls.webp', 'WEBP', quality=int(os.environ.get('FALLS_Q', 72)), method=6)
    # written as the page carries them
    b8 = lambda q: (np.clip(q, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(b8(pic['night'])).save(pre + '_land.jpg', quality=88, optimize=True, subsampling=0)
    Image.fromarray(b8(pic['day'])).save(pre + '_day_land.jpg', quality=90, optimize=True, subsampling=0)
    Image.fromarray(b8(lit)).save(pre + '_lights.jpg', quality=86, optimize=True, subsampling=0)
    Image.fromarray(np.stack([b8(A), b8(air), np.zeros((H, W), np.uint8)], -1)).save(pre + '_mask.png', optimize=True)
    # with the water of one moment: for the lake's mirror, and for a screen that cannot draw it moving
    for d_, name in (('night', '_still'), ('day', '_day_still')):
        o = pic[d_].copy()
        for c, t in zip(cuts, tiles):
            m = np.zeros((H, W), np.float32)
            l, tp, ww, hh = c['r']
            u, v = (az - l) / ww * t.shape[2] - 0.5, (tp - el) / hh * t.shape[1] - 0.5
            inside = (u > -0.5) & (u < t.shape[2] - 0.5) & (v > -0.5) & (v < t.shape[1] - 0.5)
            m[inside] = ndi.map_coordinates(t[len(t) // 2].astype(np.float32) / 255.0, [v[inside], u[inside]], order=1, mode='nearest') ** 2
            h_ = np.clip((tp - el) / hh, 0, 1)[..., None]
            wc = np.array(c[d_][0], np.float32) * (1 - h_) + np.array(c[d_][1], np.float32) * h_
            o = np.sqrt(o ** 2 * (1 - m[..., None]) + light_on(wc, m) ** 2 * m[..., None])
        Image.fromarray(b8(o)).save(pre + name + '_full.jpg', quality=92, subsampling=0)
        Image.fromarray(b8(o)).resize((1024, 256), Image.LANCZOS).save(pre + name + '.jpg', quality=88, subsampling=0)
    # the skyline again
    cov = A > 0.5
    first = np.where(cov.any(0), cov.argmax(0), H - 1)
    ed = np.linspace(0, W, 513).astype(int)
    meta['skyline'] = [round(float(e1 - first[ed[j]:ed[j + 1]].min() / K), 3) for j in range(512)]
    for dead in ('water', 'falls', 'flow'):
        meta.pop(dead, None)
    meta['cuts'] = cuts
    meta['sheet'] = [SHEET_W, int(sheet.shape[0])]
    json.dump(meta, open(pre + '.json', 'w'), separators=(',', ':'))
    for x in ('_falls.webp', '_land.jpg', '_day_land.jpg', '_mask.png', '_lights.jpg', '_still.jpg', '_day_still.jpg'):
        print('  wrote', os.path.basename(pre + x), os.path.getsize(pre + x), Image.open(pre + x).size)
    print('  ', [(c['t'], c['n'], c['r']) for c in cuts])


def axis_of(z, f, lean=0.0):
    """the middle of a fall at each height, in the film's points: (heights, how far from the lip across; lean: as it is set in the landscape)"""
    mu = z['mean'].astype(np.float32) ** 2
    s, (bx, by, bw, bh) = float(z['s']), f['box']
    x = bx + (np.arange(mu.shape[1]) + 0.5) / s - f['lip'][0]
    w = mu.sum(1)
    c = (mu * x).sum(1) / np.maximum(w, 1e-6)
    ok = w > 0.05 * w.max()
    y = by + (np.arange(mu.shape[0]) + 0.5) / s
    return y[ok], ndi.gaussian_filter1d(c[ok] - lean * np.maximum(y[ok] - f['lip'][1], 0), 6, mode='nearest')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'cut':
        for n in a[1:]:
            cut(n)
    elif a[0] == 'set':
        place_falls(*a[1:5])
    elif a[0] == 'still':
        for n in a[1:]:
            still(n)
    elif a[0] == 'see':
        for n in a[1:]:
            see(n)
