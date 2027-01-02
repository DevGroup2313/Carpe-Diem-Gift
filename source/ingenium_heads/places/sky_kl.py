"""sky_kl.py : Kloofendal's fair-weather sky (Poly Haven, CC0, 16K), the strip that turns slowly over the lake: SPAN degrees from A0, E0 to E1 up;
its clouds told from its clear blue, so that by Night the same clouds pass over the stars"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS = None; K = '/home/user/tools/assets/skies/kloofendal_16k.jpg'; S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'
im = Image.open(K); W, H = im.size; small = np.asarray(im.convert('L').reduce(16)).astype(float); y, x = np.unravel_index(np.argmax(ndi.gaussian_filter(small[:small.shape[0] // 2], 2)), (small.shape[0] // 2, small.shape[1]))
sun = x / small.shape[1] * 360; print(im.size, 'sun az %.1f el %.1f' % (sun, 90 - y / small.shape[0] * 180))
FW = sun + 108.6; SPAN, E0, E1 = 168.0, -0.5, 24.0; A0 = FW - 52 - 82; PW = 4096; PH = int(round(PW * (E1 - E0) / SPAN)); print('strip from %.1f to %.1f, forward %.1f, size %dx%d' % (A0, A0 + SPAN, FW, PW, PH))
px0, px1 = A0 / 360 * W, (A0 + SPAN) / 360 * W; y0, y1 = int((90 - E1) / 180 * H), int((90 - E0) / 180 * H); wide = Image.new('RGB', (int(px1 - px0), y1 - y0)); off = int(px0 % W)
n = wide.size[0]; first = min(n, W - off); wide.paste(im.crop((off, y0, off + first, y1)), (0, 0))
if first < n: wide.paste(im.crop((0, y0, n - first, y1)), (first, 0))
st = wide.resize((PW, PH), Image.LANCZOS); a = np.asarray(st).astype(np.float32) / 255; lin = a ** 2.2; br = np.log((lin[..., 2] + 0.01) / (lin[..., 0] + 0.01)); el = E1 - (np.arange(PH) + 0.5) / PH * (E1 - E0)
clear = np.array([np.percentile(ndi.gaussian_filter1d(br, 2, axis=1)[max(0, j - 12):j + 13], 93) for j in range(PH)]); clear = ndi.gaussian_filter1d(clear, 10)[:, None]
cl = np.clip((clear * 0.90 - br) / np.maximum(clear * 0.90 - 0.10, 0.10), 0, 1); cl = (cl * cl * (3 - 2 * cl)).astype(np.float32); print('cloud share %.2f; clear blue measure from %.2f to %.2f' % (cl.mean(), clear.min(), clear.max()))
np.savez(S + 'sky_kl.npz', rgb=(a * 255).astype(np.uint8), cloud=(cl * 255).astype(np.uint8), A0=A0, SPAN=SPAN, E0=E0, E1=E1, FW=FW); v = np.vstack([(a * 255).astype(np.uint8), np.repeat((cl * 255).astype(np.uint8)[..., None], 3, -1)])
Image.fromarray(v).resize((1500, int(1500 * v.shape[0] / PW)), Image.LANCZOS).save(S + '.skl.jpg', quality=88)
