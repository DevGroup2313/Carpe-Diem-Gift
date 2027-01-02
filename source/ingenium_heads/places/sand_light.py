"""sand_light.py NAME FW OUT.json [SUNMIN] : a panorama's own light, for what is drawn live beside its renders: nine numbers a colour for its sky
(spherical harmonics, the sun left out), its sun (direction, strength), and a very small picture of it for what glass and metal mirror.
Directions: x to the right of the view, y ahead, z up, as in the renders."""
import base64, io, json, sys, os
import numpy as np
from PIL import Image
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/'
src = open(S + 'vreal/suns.py').read(); ns = {'np': np}; exec(src[src.index('def read_hdr'):src.index('for nm, fw in')], ns); nm, fw, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
b = np.fromfile(S + 'dl_hdri/%s_4k.hdr' % nm, np.uint8).tobytes()
def read_fast(b):
    """run-length rows, read with slices"""
    p = b.index(b'\n\n') + 2; q = b.index(b'\n', p); _, h, _, w = b[p:q].split(); h, w = int(h), int(w); p = q + 1; out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0; row = bytearray(w)
            while x < w:
                n = b[p]; p += 1
                if n > 128: n -= 128; row[x:x + n] = b[p:p + 1] * n; p += 1
                else: row[x:x + n] = b[p:p + n]; p += n
                x += n
            out[y, :, c] = np.frombuffer(bytes(row), np.uint8)
    return out
a = read_fast(b); L = a[..., :3].astype(np.float32) * np.exp2(a[..., 3:].astype(np.float32) - 136.0); H, W = L.shape[:2]
k = 4; L4 = L.reshape(H // k, k, W // k, k, 3).mean((1, 3)); h, w = L4.shape[:2]; el = np.radians(90 - (np.arange(h) + .5) / h * 180)[:, None]; az = np.radians((np.arange(w) + .5) / w * 360 - fw)[None]; D = np.stack([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.broadcast_to(np.sin(el), (h, w))], -1); dw = (np.cos(el) * (np.pi / h) * (2 * np.pi / w))[..., None] * np.ones((h, w, 1))
lum = L4 @ np.array([.25, .6, .15], np.float32); sm = (lum > max(18.0, lum.max() * 0.012)) & (el > 0); E = (L4 * dw * sm[..., None]).sum((0, 1)); d = (D * (lum * dw[..., 0] * sm)[..., None]).sum((0, 1)); d /= np.linalg.norm(d); cap = np.percentile(lum[~sm & (el[:, :1] > 0).repeat(w, 1)], 99.5); sky = np.where(sm[..., None], np.minimum(L4, cap * 1.2), L4)
x, y, z = D[..., 0], D[..., 1], D[..., 2]; Y = [0.282095 * np.ones_like(x), 0.488603 * y, 0.488603 * z, 0.488603 * x, 1.092548 * x * y, 1.092548 * y * z, 0.315392 * (3 * z * z - 1), 1.092548 * x * z, 0.546274 * (x * x - y * y)]; A = [np.pi] + [2 * np.pi / 3] * 3 + [np.pi / 4] * 5
SH = [[float(v) for v in (sky * (q * 1.0)[..., None] * dw).sum((0, 1)) * A[i]] for i, q in enumerate(Y)]
# what glass mirrors: 192 x 96, its left edge straight behind the viewer, darker and brighter kept by a square root
roll = int(round(((fw + 180) % 360) / 360 * w)); R = np.roll(sky, -roll, 1); W2, H2 = 192, 96; im = np.stack([np.asarray(Image.fromarray(R[..., c].astype(np.float32)).resize((W2, H2), Image.BOX)) for c in range(3)], -1); enc = np.sqrt(np.clip(im / 6.0, 0, 1)); bb = io.BytesIO(); Image.fromarray((enc * 255 + .5).astype(np.uint8)).save(bb, 'WEBP', quality=86, method=6)
json.dump({'sun': [round(float(v), 4) for v in d], 'E': [round(float(v), 3) for v in E], 'sh': [[round(v, 4) for v in q] for q in SH], 'env': 'data:image/webp;base64,' + base64.b64encode(bb.getvalue()).decode(), 'envk': 6.0}, open(out, 'w'))
irr = lambda n: sum(np.array(SH[i]) * f for i, f in enumerate([0.282095, 0.488603 * n[1], 0.488603 * n[2], 0.488603 * n[0], 1.092548 * n[0] * n[1], 1.092548 * n[1] * n[2], 0.315392 * (3 * n[2] ** 2 - 1), 1.092548 * n[0] * n[2], 0.546274 * (n[0] ** 2 - n[1] ** 2)]))
print(nm, 'sun', d.round(3), 'its light', E.round(2), 'sky light from above', irr((0, 0, 1)).round(2), 'toward the viewer', irr((0, -1, 0)).round(2), 'left', irr((-1, 0, 0)).round(2), 'right', irr((1, 0, 0)).round(2), 'small picture %d bytes' % len(bb.getvalue()))
