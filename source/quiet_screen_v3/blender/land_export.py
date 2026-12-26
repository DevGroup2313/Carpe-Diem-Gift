"""The landscape as the Quiet Screen carries it: from a render's channels (the whole band), four pictures and a note.

python land_export.py OUT_DIR/channels.npz DEST_PREFIX [az=40] [el_top=14] [km=0.03] [kg=4] [ke=1.25] [dome=1] [expo=1]
                      [haze_km=...] [q=86] [land_top=...] [preview=elven|starlit] (and land_look.py's colour options: wb, mwb, sat)

  DEST_PREFIX_land.jpg    the land in the moon's light, through the film's curve (no sky, no haze, no lamps), at the
                          render's own size, from the highest land down to the band's foot (the rows the land is in)
  DEST_PREFIX_lights.jpg  what the lamps add over the land, through the same curve: their light on it, the lamps and the
                          lit windows themselves, a small halo round each, the glow of the city in the air (same size)
  DEST_PREFIX_mask.png    red: how much of each point is land (the rest is sky); green: how far the air hides it; blue: how
                          much of it is falling water, where the render marked it (the hidden valley) (same size)
  DEST_PREFIX_glow.jpg    the lights again, over the whole height (up to el_top), small (1024 x 256): their glow over the
                          sky, and the lights for the water to mirror
  DEST_PREFIX.json        where each picture lies (azimuth and elevation at its edges), the skyline, the brightest lights
                          near the water (each: azimuth, elevation, brightness, colour) and how it was made; and the
                          waterfalls, where the render wrote falls.json beside its channels (the elven valley)

png=1: the land and the lights are also written without loss (.png), for land_falls.py to lay real waterfalls into.

draft=1: a half-size render may be exported too (for a quick look in the Quiet Screen; never for the apps).

day=1: the same city rendered by day (land_real, LAND_DAY=1): writes only DEST_PREFIX_day_land.jpg (the land in the
sun and the sky's light, through the same curve; the same size and place as the night's land, whose mask serves for both)
and DEST_PREFIX_day.json (where it lies, and where the sun stood); km is then 1.5 unless given.

az: the half width kept (degrees either side of the middle; the band is 45). The Quiet Screen lays these over its own
sky: sky x (1 - red) + (the land, mixed towards its own haze colour as far as green says) + the lights (each flickering
a little). preview=WORLD also writes DEST_PREFIX_preview.png: the pictures laid over land_look's sky in that way.
"""
import sys, os, json, glob
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter
import land_tone as T

args = [a for a in sys.argv[1:] if '=' not in a]
opts = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
src, dest = args[0], args[1]
az_half = float(opts.get('az', 40.0))
el_top = float(opts.get('el_top', 14.0))
quality = int(opts.get('q', 86))
here = os.path.dirname(os.path.abspath(src))
haze_km = 9.0
render_moon = T.RENDER_MOON
for mp in glob.glob(os.path.join(here, '*_meta.json')) + glob.glob(os.path.join(here, 'info.json')):
    info = json.load(open(mp))
    haze_km = float(info.get('haze_km', haze_km))
    render_moon = tuple(info.get('moon_colour', render_moon))[:3]
haze_km = float(opts.get('haze_km', haze_km))

DAY = opts.get('day', '0') not in ('', '0')
if DAY:
    # by day, brighter, and a little richer in colour than the render's own
    opts.setdefault('km', '1.5')
    opts.setdefault('sat', '1.10')
d = {k: v.astype(np.float32) for k, v in np.load(src).items()}
H, W = d['A'].shape
if W != 4 * H or (W != 4096 and not DAY and opts.get('draft', '0') in ('', '0')):
    sys.exit('the band must be whole (4096 x 1024), not %d x %d: render it without LAND_CROP' % (W, H))
P = T.parts(d, opts, haze_km, render_moon=render_moon)              # the land, the lights, the haze, the cover, all as land_look.py sums them
A, f = P['A'], P['f']
P_land = T.tone(P['land'], P['expo'])
P_lights = np.clip(T.tone(P['land'] + P['lights'], P['expo']) - P_land, 0, 1)

# the part kept: az_half either side; from el_top or the highest land, whichever is higher (the glow), or from the highest
# land (the rest), down to the foot
c0 = int(round((45.0 - az_half) / 90.0 * W))
c1 = W - c0
row = lambda el: int(round((21.75 - el) / 22.5 * H))
cover = A[:, c0:c1] > 0.004
rows = np.nonzero(cover.any(1))[0]
r_land = max(0, int(rows[0]) - 6) if len(rows) else max(0, row(el_top))
if 'land_top' in opts:
    # a top of the band's own choosing (degrees), so that the night's pictures and the day's keep the same rows whichever is made first
    r_land = min(r_land, max(0, row(float(opts['land_top']))))
if DAY and os.path.exists(dest + '.json') and json.load(open(dest + '.json'))['size'][0] == c1 - c0:
    # by day, the very rows the night's pictures keep, so that the day's land lies exactly on the night's mask
    r_land = H - int(json.load(open(dest + '.json'))['size'][1])
r_top = max(0, min(row(el_top), r_land))            # the glow reaches at least as high as the land
el_of = lambda r: 21.75 - r / H * 22.5
to8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
sl = (slice(r_land, H), slice(c0, c1))
if DAY:
    # by day: the land alone, and its note (the night's mask, lights and glow serve, or are not shown). The curve is taken
    # on the land's own colour, then laid on by its share of each point (so there is no pale rim round the land). Then it
    # is sharpened, for definition (fine detail, sharp=0.45 over a pixel or so), and given clarity, for depth (the contrast
    # between neighbouring parts, clarity=0.16 over clarity_px), both on the land's own colour: the sky is left out of
    # every average (normalised by the land's share of each point), so that the skyline gets no halo
    w = A[sl]
    keep = T.tone(P['land'][sl] / np.maximum(w[..., None], 1e-3), P['expo'])
    P_land = P_land.copy()
    P_land[sl] = keep * w[..., None]
    def mean(px):
        m = gaussian_filter(w, px, mode='nearest')
        return np.stack([gaussian_filter(P_land[sl][..., i], px, mode='nearest') for i in range(3)], -1) / np.maximum(m[..., None], 1e-3)
    sharp, clar, cpx = float(opts.get('sharp', 0.45)), float(opts.get('clarity', 0.16)), float(opts.get('clarity_px', 22.0))
    out = keep + sharp * (keep - mean(1.0)) + clar * (keep - mean(cpx))
    out = np.clip(out, 0.0, 1.0) * w[..., None]
    out = np.where(w[..., None] > 0.002, out, 0.0)
    quality = int(opts.get('q', 90))
    Image.fromarray(to8(out)).save(dest + '_day_land.jpg', quality=quality, optimize=True, subsampling=0)
    if opts.get('png', '0') not in ('', '0'):
        Image.fromarray(to8(out)).save(dest + '_day_land.png')
    P_land[sl] = out
    dj = os.path.join(here, 'day.json')
    sun = json.load(open(dj)) if os.path.exists(dj) else {}
    meta = dict(az=[-az_half, az_half], el=[round(el_of(r_land), 4), -0.75], size=[c1 - c0, H - r_land], sun=sun.get('sun'),
                made=dict((k, opts[k]) for k in sorted(opts) if k != 'preview'), curve='hable(x * 2.6 * expo) / hable(11.2), then ** (1 / 2.2)')
    json.dump(meta, open(dest + '_day.json', 'w'), separators=(',', ':'))
    print('wrote', dest + '_day_land.jpg', os.path.getsize(dest + '_day_land.jpg'), 'land', meta['size'], 'el %.2f to -0.75' % meta['el'][0])
    if 'preview' in opts:
        # over a plain day sky (pale at the horizon, blue above), the far land into a pale blue haze
        el = el_of(np.arange(r_land, H) + 0.5)
        t = np.clip(el / 20.0, 0, 1)[:, None, None] ** 0.7
        hz = np.array([0.74, 0.80, 0.86])
        sky = (hz * (1 - t) + np.array([0.36, 0.53, 0.76]) * t) * np.ones((1, c1 - c0, 1))
        Am, fm = A[sl][..., None], f[sl][..., None]
        out = sky * (1 - Am) + P_land[sl] * (1 - fm) + hz * Am * fm
        Image.fromarray(to8(out)).save(dest + '_day_preview.png')
        print('wrote', dest + '_day_preview.png')
    sys.exit(0)
Image.fromarray(to8(P_land[sl])).save(dest + '_land.jpg', quality=quality, optimize=True, subsampling=0)
Image.fromarray(to8(P_lights[sl] * (A[sl][..., None] > 0.004))).save(dest + '_lights.jpg', quality=quality, optimize=True, subsampling=0)
if opts.get('png', '0') not in ('', '0'):
    # (for land_falls.py: the same two pictures without loss)
    Image.fromarray(to8(P_land[sl])).save(dest + '_land.png')
    Image.fromarray(to8(P_lights[sl] * (A[sl][..., None] > 0.004))).save(dest + '_lights.png')
W_ = d['W'] if 'W' in d else np.zeros(A.shape, np.float32)
mask = np.stack([to8(A[sl]), to8(f[sl]), to8(W_[sl])], -1)
Image.fromarray(mask).save(dest + '_mask.png', optimize=True)
# the glow: the lights over the whole height, made small by averaging (each point of it the mean of those it covers)
gl = P_lights[r_top:, c0:c1]
gim = Image.fromarray(to8(gl)).resize((1024, 256), Image.BOX)
gim.save(dest + '_glow.jpg', quality=90, optimize=True, subsampling=0)

# the skyline: for each of 512 strips of azimuth, the highest elevation where the land covers more than half a point
cov = A[:, c0:c1] > 0.5
top_row = np.where(cov.any(0), cov.argmax(0), H - 1)
nb = 512
edges = np.linspace(0, c1 - c0, nb + 1).astype(int)
sky_el = [round(float(el_of(top_row[edges[i]:edges[i + 1]].min())), 3) for i in range(nb)]

# the brightest lights near the water (their light mirrored in it as a long glint): peaks of the lamps and lit windows
# seen by the eye, no more than 2 degrees up, at least 10 points apart
E = P['E'].sum(-1)
lo = row(2.0)
Eb = gaussian_filter(E, 1.0)
pk = (Eb == maximum_filter(Eb, size=21)) & (Eb > 0)
pk[:lo] = False
pk[:, :c0] = False
pk[:, c1:] = False
ys, xs = np.nonzero(pk)
order = np.argsort(-Eb[ys, xs])[:90]
glints = []
if len(order):
    ref = float(Eb[ys[order[0]], xs[order[0]]])
    for i in order:
        y, x = int(ys[i]), int(xs[i])
        cc = P['E'][max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3).sum(0)
        cc = cc / max(float(cc.max()), 1e-9)
        glints.append([round(-45.0 + (x + 0.5) / W * 90.0, 3), round(float(el_of(y + 0.5)), 3), round(float(Eb[y, x]) / ref, 3),
                       round(float(cc[0]), 3), round(float(cc[1]), 3), round(float(cc[2]), 3)])

meta = dict(az=[-az_half, az_half], el=[round(el_of(r_land), 4), -0.75], size=[c1 - c0, H - r_land],
            glow=dict(el=[round(el_of(r_top), 4), -0.75], size=[1024, 256]), skyline=sky_el, glints=glints, haze_km=haze_km,
            made=dict((k, opts[k]) for k in sorted(opts) if k != 'preview'),
            curve='hable(x * 2.6 * expo) / hable(11.2), then ** (1 / 2.2)',
            lay='sky * (1 - mask.r) + mix(land, haze_colour * mask.r, mask.g) + lights')
if 'W' in d:
    # the falling water is marked in the mask (blue): the Quiet Screen sets it moving there, wherever it is
    meta['flow'] = 1
elif os.path.exists(os.path.join(here, 'falls.json')):
    # the waterfalls (the elven valley): where each is seen (azimuth, the top and foot of its fall, its width at each,
    # in degrees), for the Quiet Screen to set their water moving
    meta['falls'] = json.load(open(os.path.join(here, 'falls.json')))['falls']
json.dump(meta, open(dest + '.json', 'w'), separators=(',', ':'))
sizes = {k: os.path.getsize(dest + k) for k in ('_land.jpg', '_lights.jpg', '_mask.png', '_glow.jpg', '.json')}
print('wrote', dest + '_*', sizes, 'land', meta['size'], 'el %.2f to -0.75' % meta['el'][0], 'glints', len(glints))

if 'preview' in opts:
    # the Quiet Screen's way, roughly (its sky here is land_look's, without the stars)
    hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    if opts['preview'] == 'elven':
        zen, mid, hz = hexc('#060d16'), hexc('#0f2233'), hexc('#1e3a4c')
    else:
        zen, mid, hz = hexc('#0a0820'), hexc('#1d1546'), hexc('#2e2459')
    el = el_of(np.arange(r_top, H) + 0.5)
    t = np.clip(el / 20.0, 0, 1)[:, None, None] ** 0.62
    sky = (mid * (1 - t) + zen * t) * np.ones((1, c1 - c0, 1))
    sky = sky + (hz - sky) * np.exp(-np.maximum(el, 0) * 0.75)[:, None, None] * 0.45
    Am = A[r_top:, c0:c1, None]
    fm = f[r_top:, c0:c1, None]
    out = sky * (1 - Am) + (P_land[r_top:, c0:c1] * (1 - fm) + hz * 0.75 * Am * fm) + P_lights[r_top:, c0:c1]
    Image.fromarray(to8(out)).save(dest + '_preview.png')
    print('wrote', dest + '_preview.png')
