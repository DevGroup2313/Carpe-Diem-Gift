"""The landscape as the Quiet Screen carries it: from a render's channels (the whole band), three pictures and a note.

python land_export.py OUT_DIR/channels.npz DEST_PREFIX [km=0.03] [kg=4] [ke=1.25] [dome=1] [expo=1] [haze_km=...]
                      [el_top=14] [q=88] [preview=elven|starlit]

  DEST_PREFIX_land.jpg     the land in the moon's light, through the film's curve (no sky, no haze, no lamps)
  DEST_PREFIX_lights.jpg   what the lamps add, through the same curve: their light on the land, the lamps and the lit
                           windows themselves, a small halo round each, and the glow of the city in the air (over the sky
                           too)
  DEST_PREFIX_mask.png     red: how much of each point is land (the rest is sky); green: how far the air hides it
  DEST_PREFIX.json         the band's extent (its azimuth and elevation at the edges), its size, and how it was made

The Quiet Screen lays these over its own sky:  sky x (1 - land) + (land, mixed towards its own haze colour as far as the
green says) + lights (each light flickering a little). The sums are those of land_look.py, with the film's curve laid on
the land alone and on the land with its lights (their difference is the lights' picture), so that land + lights is what
land_look.py shows. preview=WORLD also writes DEST_PREFIX_preview.png: the pictures laid over land_look's sky as the
Quiet Screen will lay them.
"""
import sys, os, json, glob
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

args = [a for a in sys.argv[1:] if '=' not in a]
opts = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
src, dest = args[0], args[1]
km = float(opts.get('km', 0.030))
kg = float(opts.get('kg', 4.0))
ke = float(opts.get('ke', 1.25))
dome = float(opts.get('dome', 1.0))
expo = float(opts.get('expo', 1.0))
el_top = float(opts.get('el_top', 14.0))
quality = int(opts.get('q', 88))
here = os.path.dirname(os.path.abspath(src))
haze_km = 9.0
for mp in glob.glob(os.path.join(here, '*_meta.json')) + glob.glob(os.path.join(here, 'info.json')):
    haze_km = float(json.load(open(mp)).get('haze_km', haze_km))
haze_km = float(opts.get('haze_km', haze_km))

d = {k: v.astype(np.float32) for k, v in np.load(src).items()}
A, D = d['A'], d['D']
H, W = A.shape
if W != 4096:
    print('note: the band is %d points across, not 4096 (a crop?): its extent below assumes the whole band' % W)
s = W / 4096.0

# the land in the moon's light, in colour, its brightest faces at km
M = np.stack([d['Mr'], d['Mg'], d['Mb']], -1) if 'Mr' in d else d['S'][..., None] * np.array([0.70, 0.70, 1.0])
lum = 0.2126 * M[..., 0] + 0.7152 * M[..., 1] + 0.0722 * M[..., 2]
p99 = np.percentile(lum[A > 0.5], 99.5) if (A > 0.5).any() else 1.0
land = M / p99 * km

# the lights (dimmed a little with distance), their halos, the city's glow in the air
att = np.where(A > 0.02, np.exp(-np.minimum(D, 60.0) / 28.0), 1.0)[..., None]
f = (1 - np.exp(-np.minimum(D, 60.0) / haze_km)) * (A > 0.02)
G = np.stack([d['Gr'], d['Gg'], d['Gb']], -1) * kg * att * (1 - 0.6 * f[..., None])
E = np.stack([d['Er'], d['Eg'], d['Eb']], -1) * ke * att
Ls = G + E
glow = np.zeros_like(Ls)
for (sg, k) in ((40.0, 0.050), (140.0, 0.030)):
    for i in range(3):
        glow[..., i] += k * gaussian_filter(Ls[..., i], sg * s, mode='nearest')
halo = np.zeros_like(E)
for (sg, k) in ((1.1, 0.16), (3.5, 0.040), (12.0, 0.012)):
    for i in range(3):
        halo[..., i] += k * gaussian_filter(E[..., i], sg * s, mode='nearest')
lights = Ls + halo + glow * dome


def hable(x):
    a, b, c_, d_, e, f_ = 0.15, 0.50, 0.10, 0.20, 0.02, 0.30
    return (x * (a * x + c_ * b) + d_ * e) / (x * (a * x + b) + d_ * f_) - e / f_


def tone(x):
    return np.clip(hable(x * 2.6 * expo) / hable(11.2), 0, 1) ** (1 / 2.2)


P_land = tone(land)
P_lights = np.clip(tone(land + lights) - P_land, 0, 1)

# the rows the Quiet Screen needs: from el_top down to the band's foot
row = lambda el: int(round((21.75 - el) / 22.5 * H))
r0 = max(0, row(el_top))
to8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
Image.fromarray(to8(P_land[r0:])).save(dest + '_land.jpg', quality=quality, optimize=True, subsampling=0)
Image.fromarray(to8(P_lights[r0:])).save(dest + '_lights.jpg', quality=quality, optimize=True, subsampling=0)
mask = np.stack([to8(A[r0:]), to8(f[r0:]), np.zeros_like(to8(A[r0:]))], -1)
Image.fromarray(mask).save(dest + '_mask.png', optimize=True)
el0 = 21.75 - r0 / H * 22.5
meta = dict(w=W, h=H - r0, az=[-45.0, 45.0], el=[round(el0, 4), -0.75], haze_km=haze_km, km=km, kg=kg, ke=ke, dome=dome, expo=expo,
            curve='hable(x * 2.6 * expo) / hable(11.2), then ** (1 / 2.2)',
            lay='sky * (1 - mask.r) + mix(land, haze_colour * mask.r, mask.g) + lights')
json.dump(meta, open(dest + '.json', 'w'), indent=1)
sizes = {k: os.path.getsize(dest + k) for k in ('_land.jpg', '_lights.jpg', '_mask.png')}
print('wrote', dest + '_*', sizes, 'rows', H - r0, 'from el %.2f' % el0)

if 'preview' in opts:
    c = lambda h: np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    if opts['preview'] == 'elven':
        zen, mid, hz = c('#060d16'), c('#0f2233'), c('#1e3a4c')
    else:
        zen, mid, hz = c('#0a0820'), c('#1d1546'), c('#2e2459')
    el = el0 - (np.arange(H - r0) + 0.5) / (H - r0) * (el0 + 0.75)
    t = np.clip(el / 20.0, 0, 1)[:, None, None] ** 0.62
    sky = (mid * (1 - t) + zen * t) * np.ones((1, W, 1))
    sky = sky + (hz - sky) * np.exp(-np.maximum(el, 0) * 0.75)[:, None, None] * 0.45
    Am = A[r0:, :, None]
    fm = f[r0:, :, None]
    out = sky * (1 - Am) + (P_land[r0:] * (1 - fm) + hz * 0.75 * Am * fm) + P_lights[r0:]
    Image.fromarray(to8(out)).save(dest + '_preview.png')
    print('wrote', dest + '_preview.png')
