"""The pictures of a visit (the Quiet Screen 4.6), as the screen carries them, from the two pictures of the place, by Day and by Night.

usage: python3 -I make_visit.py DAY NIGHT OUT_DIR [--id citadelle] [--quality 88] [--cy 0.5] [--sheet SHEET.png]

DAY and NIGHT: the two pictures of the place from the same point of view (the same size). Writes in OUT_DIR:
  ID_day.jpg, ID_night.jpg   each picture as a JPEG (its size kept; full colour, 4:4:4, so that no colour bleeds at the edges)
  ID_motion.png              the motion map, at half the size: red, how much the wind moves each point (the green of grass and
                             leaves, more in the foreground than far away, softened at its edges so that nothing tears); green,
                             the stars of the Night picture, which twinkle (points brighter than the sky round them, in the sky alone)
  ID.json                    {"w", "h", "cy"}: the picture's size, and where the view first looks (cy, 0 the top, 1 the foot)
  --sheet: a picture of the map over the Day and the Night picture, to check it by eye.
The sky is found in the Day picture: blue, or the white and grey of clouds, reached from the top edge without crossing anything
else; the same sky is the Night picture's, since both are seen from the same point."""
import argparse, json, os, sys
import numpy as np
from PIL import Image, ImageFilter


def blur(a, r):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im).astype(np.float64) / 255


def sky_of(day):
    rgb = day.astype(np.float64) / 255
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    blue = (b > g * 1.02) & (b > r * 1.12) & (b > 0.25)
    cloud = (mx > 0.70) & (sat < 0.22)
    cand = blue | cloud
    # what the sky touches from the top edge without crossing anything else: the parts of it joined to the top row
    from scipy import ndimage
    lab, n = ndimage.label(cand, structure=np.ones((3, 3), bool))
    top = np.unique(lab[0][lab[0] > 0])
    sky = np.isin(lab, top)
    # the small holes in it (a bird, a speck of haze) are sky too
    sky = ndimage.binary_closing(sky, structure=np.ones((3, 3), bool), iterations=2)
    sky = ndimage.binary_fill_holes(sky) if sky.any() else sky
    return sky


def wind_of(day, sky):
    rgb = day.astype(np.float64) / 255
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    green = (g > r * 1.04) & (g > b * 1.08) & (sat > 0.10) & (mx > 0.06) & ~sky
    # the yellow green of dry grass too
    straw = (r > b * 1.25) & (g > b * 1.25) & (np.abs(r - g) < 0.10) & (sat > 0.22) & (mx > 0.25) & ~sky
    veg = (green | straw).astype(np.float64)
    # an open area of plants, not a lone pixel: kept where most of its neighbourhood is plants
    dense = blur(veg, 2.0)
    veg = veg * np.clip((dense - 0.25) / 0.35, 0, 1)
    h = veg.shape[0]
    y = (np.arange(h)[:, None] + 0.5) / h
    near = 0.30 + 0.70 * np.clip((y - 0.25) / 0.75, 0, 1) ** 1.4
    m = blur(veg * near, 2.5)
    return np.clip(m * 1.15, 0, 1) * (1 - blur(sky.astype(np.float64), 2.0))


def stars_of(night, sky):
    rgb = night.astype(np.float64) / 255
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    bg = blur(lum, 3.0)
    d = lum - bg
    st = np.clip((d - 0.035) / 0.18, 0, 1)
    st = st * blur(sky.astype(np.float64), 1.0)
    # each star a little wider, so that the whole of it twinkles together
    st = np.asarray(Image.fromarray((st * 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(3))).astype(np.float64) / 255
    return st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("day"); ap.add_argument("night"); ap.add_argument("out")
    ap.add_argument("--id", default="citadelle"); ap.add_argument("--quality", type=int, default=88)
    ap.add_argument("--cy", type=float, default=0.5); ap.add_argument("--sheet")
    a = ap.parse_args()
    D = Image.open(a.day).convert("RGB"); N = Image.open(a.night).convert("RGB")
    if D.size != N.size:
        sys.exit("make_visit: the Day picture is %s and the Night picture %s: they must be seen from the same point, the same size" % (D.size, N.size))
    os.makedirs(a.out, exist_ok=True)
    day, night = np.asarray(D), np.asarray(N)
    sky = sky_of(day)
    wind = wind_of(day, sky)
    stars = stars_of(night, sky)
    # the map at half the picture's size (the wind is soft; each star is kept whole by taking the brightest of its four points),
    # the wind in 32 steps: about a fifth of the size, and the screen reads it the same (smoothly, between its points)
    h2, w2 = day.shape[0] // 2, day.shape[1] // 2
    wh = np.asarray(Image.fromarray(np.round(wind * 255).astype(np.uint8), "L").resize((w2, h2), Image.BILINEAR)).astype(np.float64) / 255
    sh = stars[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2).max(axis=(1, 3))
    mot = np.zeros((h2, w2, 3), np.uint8)
    mot[..., 0] = np.round(np.round(wh * 31) / 31 * 255).astype(np.uint8)
    mot[..., 1] = np.round(sh * 255).astype(np.uint8)
    pre = os.path.join(a.out, a.id)
    D.save(pre + "_day.jpg", "JPEG", quality=a.quality, subsampling=0, optimize=True, progressive=True)
    N.save(pre + "_night.jpg", "JPEG", quality=a.quality, subsampling=0, optimize=True, progressive=True)
    Image.fromarray(mot, "RGB").save(pre + "_motion.png", "PNG", optimize=True)
    json.dump(dict(w=D.size[0], h=D.size[1], cy=a.cy), open(pre + ".json", "w"), separators=(",", ":"))
    print("%s: %dx%d; sky %.1f%%, wind %.1f%% (mean %.2f where it blows), stars %d points; day %d KB, night %d KB, motion %d KB" % (
        a.id, D.size[0], D.size[1], sky.mean() * 100, (wind > 0.05).mean() * 100, wind[wind > 0.05].mean() if (wind > 0.05).any() else 0,
        int((stars > 0.5).sum()), os.path.getsize(pre + "_day.jpg") // 1024, os.path.getsize(pre + "_night.jpg") // 1024,
        os.path.getsize(pre + "_motion.png") // 1024))
    if a.sheet:
        w, h = D.size
        s = Image.new("RGB", (w, h * 2))
        dd = day.astype(np.float64) * 0.55
        dd[..., 0] = np.minimum(255, dd[..., 0] + wind * 200)
        dd[..., 2] = np.minimum(255, dd[..., 2] + sky * 70)
        nn = night.astype(np.float64)
        nn[..., 1] = np.minimum(255, nn[..., 1] + stars * 255)
        s.paste(Image.fromarray(dd.astype(np.uint8)), (0, 0)); s.paste(Image.fromarray(nn.astype(np.uint8)), (0, h))
        s.save(a.sheet)


if __name__ == "__main__":
    main()
