# Trim the door renders to their object (one box for all of an app's pictures, so Day, Night and the layers line up),
# scale to 2x their shown size, and write them as WebP with alpha, base64, into one JSON for the door's stylesheet.
# usage: python3 -I pack.py OUT.json [app ...]   the apps named only (cd, forge, ink), the others in OUT.json left as they are;
#        DOOR_PICS=folder of the renders, if not this one. Carpe Diem's are rendered at 1,200 pixels since 1114 (render_cd114.sh).
import sys, os, json, base64, io
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
ONLY = sys.argv[2:]
PICS = os.environ.get('DOOR_PICS') or HERE
APPS = {
    'cd': ['cd_books_day', 'cd_books_night', 'cd_glass_day_down', 'cd_glass_night_down', 'cd_glass_day_up', 'cd_glass_night_up'],
    'forge': ['forge_day', 'forge_night'],
    'ink': ['ink_day', 'ink_night'],
}
MAXSIDE = 1120         # shown at up to ~420 CSS px, in a window that may be drawn larger, on a Retina screen
res = json.load(open(OUT)) if ONLY else {}
for app, names in APPS.items():
    if ONLY and app not in ONLY:
        continue
    ims = {n: Image.open(os.path.join(PICS, n + '.png')).convert('RGBA') for n in names}
    W, H = next(iter(ims.values())).size
    # the object itself (alpha over 80: the books, the metal, the dark of the shadows), the same box for every picture
    core = None
    for n, im in ims.items():
        b = im.getchannel('A').point(lambda v: 255 if v > 80 else 0).getbbox()
        if b is None:
            continue
        core = b if core is None else (min(core[0], b[0]), min(core[1], b[1]), max(core[2], b[2]), max(core[3], b[3]))
    m = int(0.06 * max(core[2] - core[0], core[3] - core[1]))
    box = (max(0, core[0] - m), max(0, core[1] - m), min(W, core[2] + m), min(H, core[3] + m))
    # the faint shadow beyond the object fades out before the edge of the box (never a hard line); the object is never touched
    fe = [0.9 * (core[0] - box[0]), 0.9 * (core[1] - box[1]), 0.9 * (box[2] - core[2]), 0.9 * (box[3] - core[3])]
    bw, bh = box[2] - box[0], box[3] - box[1]
    def ramp(d, f):
        if f <= 0.5:
            return 1.0
        t = max(0.0, min(1.0, d / f))
        return t * t * (3 - 2 * t)
    fx = [min(ramp(x + 0.5, fe[0]), ramp(bw - x - 0.5, fe[2])) for x in range(bw)]
    fy = [min(ramp(y + 0.5, fe[1]), ramp(bh - y - 0.5, fe[3])) for y in range(bh)]
    fade = Image.new('L', (bw, bh))
    fade.putdata([int(round(255 * fx[x] * fy[y])) for y in range(bh) for x in range(bw)])
    k = min(1.0, MAXSIDE / max(bw, bh))
    size = (max(1, round(bw * k)), max(1, round(bh * k)))
    out = {'box': box, 'core': core, 'size': size, 'ar': round(bw / bh, 4), 'img': {}}
    for n, im in ims.items():
        c = im.crop(box)
        r_, g_, b_, a_ = c.split()
        a_ = ImageChops.multiply(a_, fade)
        c = Image.merge('RGBA', (r_, g_, b_, a_))
        if size != c.size:
            c = c.resize(size, Image.LANCZOS)
        buf = io.BytesIO()
        c.save(buf, 'WEBP', quality=86, method=6, alpha_quality=90)
        out['img'][n] = base64.b64encode(buf.getvalue()).decode('ascii')
        print(app, n, size, len(buf.getvalue()) // 1024, 'KB')
    # where things sit inside the trimmed box, as fractions (for the spark origin and the turn's pivot)
    def frac(px, py):
        return [round((px - box[0]) / bw, 4), round((py - box[1]) / bh, 4)]
    if app == 'forge':
        out['spark'] = frac(0.442 * W, 0.398 * H)
    if app == 'cd':
        g = ims['cd_glass_day_down'].getchannel('A').point(lambda v: 255 if v > 30 else 0).getbbox()
        out['pivot'] = frac((g[0] + g[2]) / 2, (g[1] + g[3]) / 2)
        out['glassbox'] = [frac(g[0], g[1]), frac(g[2], g[3])]
    res[app] = out
json.dump(res, open(OUT, 'w'))
print('written', OUT)
