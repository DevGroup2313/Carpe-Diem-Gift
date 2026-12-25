"""The Forge 669: the square shadow behind the anvil taken away.

The owner's words (25 December 2026): "Please remove the square box shadow that is on the Forge's logo and please make sure
that it kept its animated and clickable feel and effect."

The door's anvil is rendered over a floor that only catches shadow (door_v3/blend/forge_scene.py). That floor caught a faint
grey over the whole picture, up to the horizon, so a pale square stood behind the anvil by Day and a dark one by Night,
on the door and, smaller, at the head of the Guidebook and About. This keeps the anvil, the hammer and the sunburst exactly
as rendered, and keeps the floor's shadow only where the anvil and the hammer stand on it: a soft shadow under the feet and
under the hammer's head that fades to nothing well inside the picture. The press, the flare and the sparks are the door's
own code (door_full.js) and are not touched.

usage: python3 -I anvil_shadow.py FORGE_DAY.png FORGE_NIGHT.png PACK.json [SHEET.jpg]
  FORGE_*.png are the 840 x 840 renders of forge_scene.py; PACK.json is door_v3/pack.json, whose two Forge pictures are
  written again in place, cropped to the same box and faded at its edges as blend/pack.py does (nothing else in it changes).
  SHEET.jpg, if given, is a check: each picture before and after, on the Day and the Night ground.
"""
import sys, io, json, base64
from PIL import Image, ImageFilter, ImageChops

day_png, night_png, pack_path = sys.argv[1:4]
sheet = sys.argv[4] if len(sys.argv) > 4 else None
pack = json.load(open(pack_path))
F = pack["forge"]
box, core = F["box"], F["core"]


def smooth(e0, e1, v):
    t = max(0.0, min(1.0, (v - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def contact_only(im):
    """The render with its floor shadow kept only under the feet and the hammer's head."""
    im = im.convert("RGBA")
    W, H = im.size
    r, g, b, a = im.split()
    # the object: fully covered pixels, and a rim of 3 pixels round them (their soft edges and the touch of the floor)
    obj = a.point(lambda v: 255 if v >= 250 else 0)
    rim = obj.filter(ImageFilter.MaxFilter(7))
    # anything lit is the object too (the thin tips of the rays are never fully covered); the shadow is near black
    lum = Image.merge("RGB", (r, g, b)).convert("L").point(lambda v: 255 if v > 45 else 0)
    keep = ImageChops.lighter(rim, lum)
    # where the anvil and the hammer stand: the lowest 120 pixels of the object
    bb = obj.getbbox()
    yg = bb[3] - 120
    ground = Image.new("L", (W, H), 0)
    ground.paste(obj.crop((0, yg, W, bb[3])), (0, yg))
    # a soft pool round that footing, wider than tall as a shadow on a floor seen from above
    pool = ground.filter(ImageFilter.GaussianBlur((34, 14))).point(lambda v: min(255, int(v * 3.0)))
    # and none of it above the footing (the back of the floor, behind the horn and the rays, was the square)
    ramp = Image.new("L", (W, H))
    ramp.putdata([int(255 * smooth(yg - 30, yg + 10, y)) for y in range(H) for x in range(W)])
    shade = ImageChops.multiply(ImageChops.multiply(a, pool), ramp)
    a2 = Image.composite(a, shade, keep)
    return Image.merge("RGBA", (r, g, b, a2))


def fade_like_pack(c):
    """blend/pack.py's fade: the faint edges of the trimmed box go to nothing (never a hard line)."""
    fe = [0.9 * (core[0] - box[0]), 0.9 * (core[1] - box[1]), 0.9 * (box[2] - core[2]), 0.9 * (box[3] - core[3])]
    bw, bh = box[2] - box[0], box[3] - box[1]

    def ramp(d, f):
        if f <= 0.5:
            return 1.0
        t = max(0.0, min(1.0, d / f))
        return t * t * (3 - 2 * t)
    fx = [min(ramp(x + 0.5, fe[0]), ramp(bw - x - 0.5, fe[2])) for x in range(bw)]
    fy = [min(ramp(y + 0.5, fe[1]), ramp(bh - y - 0.5, fe[3])) for y in range(bh)]
    fade = Image.new("L", (bw, bh))
    fade.putdata([int(round(255 * fx[x] * fy[y])) for y in range(bh) for x in range(bw)])
    r_, g_, b_, a_ = c.split()
    return Image.merge("RGBA", (r_, g_, b_, ImageChops.multiply(a_, fade)))


before, after = {}, {}
for name, path in (("forge_day", day_png), ("forge_night", night_png)):
    before[name] = Image.open(io.BytesIO(base64.b64decode(F["img"][name]))).convert("RGBA")
    c = fade_like_pack(contact_only(Image.open(path)).crop(tuple(box)))
    if tuple(F["size"]) != c.size:
        c = c.resize(tuple(F["size"]), Image.LANCZOS)
    buf = io.BytesIO()
    c.save(buf, "WEBP", quality=86, method=6, alpha_quality=90)
    F["img"][name] = base64.b64encode(buf.getvalue()).decode("ascii")
    after[name] = Image.open(io.BytesIO(buf.getvalue())).convert("RGBA")
    print(name, c.size, len(buf.getvalue()) // 1024, "KB")

json.dump(pack, open(pack_path, "w"), separators=(",", ":"))

if sheet:
    w, h = F["size"]
    out = Image.new("RGB", (w * 4 + 30, h), (255, 0, 255))
    for i, (name, ground) in enumerate((("forge_day", (250, 247, 240)), ("forge_night", (29, 42, 58)))):
        for j, pic in enumerate((before[name], after[name])):
            bg = Image.new("RGBA", (w, h), ground + (255,))
            bg.alpha_composite(pic)
            out.paste(bg.convert("RGB"), ((i * 2 + j) * (w + 10), 0))
    out.resize((out.width // 2, out.height // 2), Image.LANCZOS).save(sheet, quality=88)
