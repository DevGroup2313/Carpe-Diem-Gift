"""The sums shared by land_look.py (the picture) and land_export.py (what the Quiet Screen carries): from a render's
channels to the land in the moon's light, the lamps' light, the haze and the cover; and the film's curve.

Options (each name=value on the command line of either):
  km=0.03       the brightest moonlit faces (the 99.5th part in a hundred of the land's brightness) are set to this
  kg=4          the lamps' light on everything, times this
  ke=1.25       the lamps and lit windows themselves, as the eye sees them, times this
  dome=1        the glow of the city's lights in the air, times this
  expo=1        the exposure, before the film's curve
  moon=r,g,b    the moon's light re-tinted to this colour (the render's own tint is in info.json, or a pale blue)
  sat=1         the saturation of the land's own colours in the moon's light (1: as rendered)
  wb=r,g,b      the white balance of the lamps' light (each colour times these; 1,1,1: as rendered)
  far=1         the moon's light on what lies beyond far_km (a snowy peak in the clear air above a dark town), times this
  far_km=2.6    where that begins (in full 0.6 km further on)
  foot=k,a,b    mist at the foot of the far land: at the elevation a (degrees) it hides k of it, at b none
"""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt

RENDER_MOON = (0.75, 0.82, 1.0)


def triple(s, dflt):
    if s is None:
        return np.array(dflt, np.float32)
    v = [float(x) for x in str(s).split(',')]
    return np.array(v if len(v) == 3 else v * 3, np.float32)


def lum(c):
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def parts(d, opts, haze_km, s=None, render_moon=RENDER_MOON):
    """d: the channels (Mr, Mg, Mb or S; Gr, Gg, Gb; Er, Eg, Eb; A; D). s: the blur scale (the band's width over 4096)"""
    km = float(opts.get('km', 0.030))
    kg = float(opts.get('kg', 4.0))
    ke = float(opts.get('ke', 1.25))
    dome = float(opts.get('dome', 1.0))
    expo = float(opts.get('expo', 1.0))
    sat = float(opts.get('sat', 1.0))
    wb = triple(opts.get('wb'), (1.0, 1.0, 1.0))
    A, D = d['A'], d['D']
    # a point the land just touches may have been given no distance (the far value, 60 km): it takes that of the nearest point that
    # has one, or it would be drawn as if behind sixty kilometres of haze (pale specks along the tree tops)
    bad = D > 59.0
    if bad.any() and not bad.all():
        at = distance_transform_edt(bad, return_distances=False, return_indices=True)
        D = np.where(A > 0.0, D[at[0], at[1]], D)
    if s is None:
        s = A.shape[1] / 4096.0
    # the land in the moon's light, in colour, its brightest faces at km
    if 'Mr' in d:
        M = np.stack([d['Mr'], d['Mg'], d['Mb']], -1)
    else:
        M = d['S'][..., None] * np.array([0.70, 0.70, 1.0], np.float32)
    if 'moon' in opts:
        k = triple(opts['moon'], render_moon) / np.array(render_moon, np.float32)
        M = M * (k / lum(k[None])[0])
    if sat != 1.0:
        L = lum(M)[..., None]
        M = np.maximum(L + (M - L) * sat, 0.0)
    cover = A > 0.5
    p99 = float(np.percentile(lum(M)[cover], 99.5)) if cover.any() else 1.0
    if 'p99k' in d:
        # water and mist were laid over the render (land_water.py): the land keeps the light it had before them
        p99 /= float(d['p99k'])
    if 'p99a' in d:
        # the very measure another picture of the same land was made with
        p99 = float(d['p99a'])
    M = M / p99 * km
    beyond = np.clip((D - float(opts.get('far_km', 2.6))) / 0.6, 0.0, 1.0) * (D < 59.0)
    if 'far' in opts:
        M = M * (1.0 + (float(opts['far']) - 1.0) * beyond)[..., None]
    # the lights, dimmed a little with distance; the air over the land
    att = np.where(A > 0.02, np.exp(-np.minimum(D, 60.0) / 28.0), 1.0)[..., None]
    f = 1 - np.exp(-np.minimum(D, 60.0) / haze_km)
    if 'foot' in opts:
        k, a, b = [float(x) for x in opts['foot'].split(',')]
        el = 21.75 - (np.arange(A.shape[0]) + 0.5) / A.shape[0] * 22.5
        t = np.clip((b - el) / (b - a), 0.0, 1.0)
        f = 1 - (1 - f) * (1 - k * (t * t * (3 - 2 * t))[:, None] * beyond)
    wbn = wb / lum(wb[None])[0]
    G = np.stack([d['Gr'], d['Gg'], d['Gb']], -1) * kg * att * (1 - 0.6 * f[..., None]) * wbn
    E = np.stack([d['Er'], d['Eg'], d['Eb']], -1) * ke * att * wbn
    # the city's glow in the air; a halo round each bright light
    Ls = G + E
    glow = np.zeros_like(Ls)
    for (sg, k) in ((40.0, 0.050), (140.0, 0.030)):
        for i in range(3):
            glow[..., i] += k * gaussian_filter(Ls[..., i], sg * s, mode='nearest')
    halo = np.zeros_like(E)
    for (sg, k) in ((1.1, 0.16), (3.5, 0.040), (12.0, 0.012)):
        for i in range(3):
            halo[..., i] += k * gaussian_filter(E[..., i], sg * s, mode='nearest')
    # f: how far the air hides each point of the land (0 where there is no land)
    return dict(land=M, G=G, E=E, halo=halo, glow=glow, lights=G + E + halo + glow * dome, A=A, f=f * (A > 0.02), expo=expo,
                p99=p99)


def hable(x):
    a, b, c_, d_, e, f_ = 0.15, 0.50, 0.10, 0.20, 0.02, 0.30
    return (x * (a * x + c_ * b) + d_ * e) / (x * (a * x + b) + d_ * f_) - e / f_


def tone(x, expo=1.0):
    """the film's curve: a soft toe in the dark, bright light rolling off; then to the screen's values"""
    return np.clip(hable(x * 2.6 * expo) / hable(11.2), 0, 1) ** (1 / 2.2)
