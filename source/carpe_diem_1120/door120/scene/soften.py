# Keeps the render's shadow on the wall soft and close: a quiet shade near the object, fading to nothing.
import sys, numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]; k = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
im = Image.open(src).convert('RGBA'); a = np.asarray(im.split()[3]).astype(np.float64) / 255
W = im.size[0]
obj = Image.fromarray(((a > 0.97) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
near = obj.filter(ImageFilter.MaxFilter(int(W * 0.03) | 1)).filter(ImageFilter.GaussianBlur(W * 0.035))
w = np.asarray(near).astype(np.float64) / 255; o = np.asarray(obj).astype(np.float64) / 255
na = np.where(o > 0.5, a, a * k * np.clip(w * 1.6, 0, 1))
arr = np.asarray(im).copy(); arr[..., 3] = (np.clip(na, 0, 1) * 255).astype(np.uint8)
Image.fromarray(arr, 'RGBA').save(out); print('softened', out)
