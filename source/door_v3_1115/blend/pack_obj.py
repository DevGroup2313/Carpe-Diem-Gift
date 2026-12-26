"""the small objects of the bars: each trimmed to what is drawn, at most 150 px high (three times its size on the door), as WebP in objects.json"""
import base64, io, json, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); out = {}; tot = 0
MAXH = {'medal': 144, 'mark': 150, 'lis': 150}
for f in sorted(os.listdir(H + '/fin')):
    if not f.endswith('.png'): continue
    im = Image.open(H + '/fin/' + f).convert('RGBA')
    a = im.getchannel('A').point(lambda v: 255 if v > 10 else 0); im = im.crop(a.getbbox())
    m = MAXH.get(f.rsplit('_', 1)[0], 156); k = min(1.0, m / max(im.size))
    if k < 1: im = im.convert('RGBa').resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert('RGBA')
    b = io.BytesIO(); im.save(b, 'WEBP', quality=88, alpha_quality=92, method=6)
    out['ob_' + f[:-4]] = base64.b64encode(b.getvalue()).decode('ascii'); tot += len(b.getvalue()); print(f[:-4], im.size, len(b.getvalue()), end=' | ')
json.dump(out, open(H + '/../src/objects.json', 'w'), indent=0, sort_keys=True); print('\nall', tot)
