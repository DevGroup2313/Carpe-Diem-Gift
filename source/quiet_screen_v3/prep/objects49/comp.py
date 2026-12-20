"""A quick look at a rendered flower as the screen will lay it: its leaves, then its reflection, then itself, at one scale, over
a plain water colour.   python3 -I comp.py DIR id look OUT [ppm] [bg]"""
import json, sys
from PIL import Image, ImageFilter, ImageEnhance

D, oid, look, out = sys.argv[1:5]
ppm = float(sys.argv[5]) if len(sys.argv) > 5 else 2000.0
bg = tuple(int(v) for v in sys.argv[6].split(",")) if len(sys.argv) > 6 else ((96, 112, 122) if look == "day" else (14, 18, 30))
m = json.load(open("%s/%s.json" % (D, oid)))


def lay(key, fn, flip=False):
    i = m.get(key)
    if not i:
        return None
    im = Image.open("%s/%s" % (D, fn)).convert("RGBA")
    if flip:
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    w, h = max(1, round(i["w"] * ppm)), max(1, round(i["h"] * ppm))
    im = im.resize((w, h), Image.LANCZOS)
    # where the world's middle (on the water) falls in it, from its top-left
    return im, i["ax"] * w, (1 - i["ay"]) * h


L = [lay("p" + look, "%s_p%s.png" % (oid, look)), lay(look + "_r", "%s_%s_r.png" % (oid, look), True), lay(look, "%s_%s.png" % (oid, look))]
L = [x for x in L if x]
x0 = min(-ax for im, ax, ay in L); x1 = max(im.width - ax for im, ax, ay in L)
y0 = min(-ay for im, ax, ay in L); y1 = max(im.height - ay for im, ax, ay in L)
pad = 30
C = Image.new("RGBA", (int(x1 - x0) + 2 * pad, int(y1 - y0) + 2 * pad), bg + (255,))
for k, (im, ax, ay) in enumerate(L):
    if k == 1 and len(L) == 3:                         # the reflection: dimmer, a little blurred
        im = im.filter(ImageFilter.GaussianBlur(1.2))
        r, g, b, a = im.split(); a = a.point(lambda v: int(v * 0.55)); im = Image.merge("RGBA", (r, g, b, a))
    C.alpha_composite(im, (int(round(pad - x0 - ax)), int(round(pad - y0 - ay))))
C.convert("RGB").save(out)
print(out, C.size)
