# the contrast of each line of words with the picture behind it (WCAG 2's formula), the value 95 points in 100 reach
import sys, json, re
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('RGB'), float) / 255
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def lum(c): c = lin(c); return c[..., 0] * .2126 + c[..., 1] * .7152 + c[..., 2] * .0722
out = []
for t in json.load(sys.stdin):
    m = [float(v) for v in re.findall(r'[\d.]+', t['ink'])]; ink = np.array(m[:3]) / 255; al = (m[3] if len(m) > 3 else 1) * t.get('op', 1); V = []
    for x, y, w, h in t['q']:
        q = im[int(max(0, y)):int(y + h), int(max(0, x)):int(x + w)]
        if not q.size: continue
        L = lum(q); I = lum(ink * al + q * (1 - al)); V.append(((np.maximum(L, I) + .05) / (np.minimum(L, I) + .05)).ravel())
    if V: out.append(dict(n=t['n'], ink=t['ink'], px=t['px'], c=float(np.percentile(np.concatenate(V), 5))))
print(json.dumps(out))
