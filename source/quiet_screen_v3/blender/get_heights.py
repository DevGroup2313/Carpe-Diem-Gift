"""get_heights.py LAT LON HALF_KM ZOOM OUT.npz : the measured heights of the ground round a place, from the public terrain tiles on AWS
(elevation-tiles-prod, terrarium format). For places in the United States these are the U.S. Geological Survey's 3D Elevation Program, which is
in the public domain. land_starlight.py's snowy peak: 43.7411 -110.8024 11 13 ASSETS/dem/horn.npz (seen from the north east, mirrored, scaled)."""
import sys, math, io, subprocess, os, tempfile
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
lat, lon, half, z, out = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]) * 1000, int(sys.argv[4]), sys.argv[5]
n = 2 ** z
X = (lon + 180) / 360 * n; Y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
m = 40075016.686 * math.cos(math.radians(lat)) / n / 256            # metres a point
k = half / (m * 256)
x0, x1, y0, y1 = int(X - k), int(X + k), int(Y - k), int(Y + k)
def get(t):
    x, y = t
    for _ in range(3):
        q = subprocess.run(['curl', '-sS', '-m', '40', 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png' % (z, x, y)], capture_output=True)
        if q.returncode == 0 and q.stdout[:4] == b'\x89PNG':
            a = np.asarray(Image.open(io.BytesIO(q.stdout)).convert('RGB')).astype(np.float32)
            return t, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return t, None
T = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
A = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
with ThreadPoolExecutor(8) as ex:
    for (x, y), a in ex.map(get, T):
        if a is None: print('missing', x, y); continue
        A[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a
np.savez_compressed(out, h=A, m=m, cx=(X - x0) * 256, cy=(Y - y0) * 256); print(out, A.shape, 'm a point %.2f' % m, 'from', A.min(), 'to', A.max(), 'tiles', len(T))
