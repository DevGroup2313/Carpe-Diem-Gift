"""The Quiet Screen's clouds (4.7): the photographed clouds of Babylon's sky (Poly Haven, CC0; urbs/tools/sky/export_sky.py made
the dome pictures), made into the one strip of sky the Quiet Screen looks at: from 70 degrees left to 70 degrees right of the way it
faces, and from the horizon up to 45 degrees, with the photograph's sun behind the eye (so the clouds ahead are lit from behind, as
the screen's own sun lights its land).

python3 -I make_cloud_strip.py C_DOME.jpg A_DOME.jpg SKY.json OUT_PREFIX [PX_PER_DEG]

C_DOME, A_DOME: the dome as seen from below (an even fisheye: the zenith in the middle, the horizon the rim, north up, east right),
the clouds' own light stored as E = (x / (x + 1)) ^ (1 / 2.2) and their cover. SKY.json: the photograph's sun (sun_az, sun_el).
Writes OUT_PREFIX.webp (and .jpg to compare): the strip, in grey, its upper half the clouds' light (E of their luminance),
its lower half their cover; and OUT_PREFIX.json:
its bearings and heights. A column is a bearing, a row a height: rows run from the top (45 degrees) down to the horizon."""
import json, math, sys
import numpy as np
from PIL import Image

c_path, a_path, sky_path, out = sys.argv[1:5]
W, H = 2048, 1024                                # a power of two each way, so that it can be smoothed at every distance
AZ0, AZ1, EL0, EL1 = -84.0, 44.0, 0.4, 38.0      # the wind comes from the left: the clouds that drift into view lie to the left
POW = 0.8                                        # rows: g = (el - EL0) / (EL1 - EL0) at row r (0 at the top) is (1 - r) ** (1 / POW),
                                                 # so that the rows lie closer near the horizon, where the clouds are thin slivers
sky = json.load(open(sky_path))
B0 = sky["sun_az"] + 180.0                      # the photograph's bearing straight ahead: the sun behind the eye

C = np.asarray(Image.open(c_path).convert("RGB"), np.float32) / 255.0
A = np.asarray(Image.open(a_path).convert("L"), np.float32) / 255.0
N = C.shape[0]
PPD = W / (AZ1 - AZ0)
az = AZ0 + (np.arange(W) + 0.5) / W * (AZ1 - AZ0)
el = EL0 + (1.0 - (np.arange(H) + 0.5) / H) ** (1.0 / POW) * (EL1 - EL0)
AZ, EL = np.meshgrid(np.radians(az), np.radians(el))
STEP = np.abs(np.gradient(np.radians(el)))[:, None]
b = np.radians(B0) + AZ                           # bearing east of north, in the photograph's frame
r = (math.pi / 2 - EL) / math.pi                  # the fisheye's radius, 0.5 at the horizon
u = 0.5 + np.sin(b) * r
v = 0.5 + np.cos(b) * r                           # north up
px = u * N - 0.5
py = (1.0 - v) * N - 0.5


def bilinear(img, x, y):
    x0 = np.clip(np.floor(x).astype(int), 0, img.shape[1] - 2)
    y0 = np.clip(np.floor(y).astype(int), 0, img.shape[0] - 2)
    fx = np.clip(x - x0, 0, 1)
    fy = np.clip(y - y0, 0, 1)
    if img.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) +
            img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)


# a supersampled read (the dome is finer than the strip near the horizon): 3 x 3 points a strip pixel
acc_c = np.zeros((H, W, 3), np.float32)
acc_a = np.zeros((H, W), np.float32)
for dy in (-1 / 3, 0, 1 / 3):
    for dx in (-1 / 3, 0, 1 / 3):
        AZd = AZ + np.radians(dx / PPD)
        ELd = EL + dy * STEP                  # a row's own height (the rows lie closer near the horizon)
        bd = np.radians(B0) + AZd
        rd = (math.pi / 2 - ELd) / math.pi
        xd = (0.5 + np.sin(bd) * rd) * N - 0.5
        yd = (1.0 - (0.5 + np.cos(bd) * rd)) * N - 0.5
        acc_c += bilinear(C, xd, yd)
        acc_a += bilinear(A, xd, yd)
c = acc_c / 9.0
a = acc_a / 9.0
# grey: the screen takes only the clouds' brightness (their colours are each app's own), so the light is kept as one channel,
# E of the luminance, and the picture is all grey (half the size, a quarter of the graphics memory as one channel)
t = np.minimum(c ** 2.2, 0.995)
Y = ((t / (1.0 - t)) * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(axis=2)
EY = (Y / (Y + 1.0)) ** (1.0 / 2.2)
strip = np.concatenate([EY, a], axis=0)
im = Image.fromarray(np.clip(strip * 255.0 + 0.5, 0, 255).astype(np.uint8), "L")
im.save(out + ".jpg", quality=86, optimize=True, progressive=True)
im.save(out + ".webp", quality=86, method=6)
meta = dict(az=[AZ0, AZ1], el=[EL1, EL0], pow=POW, size=[W, H], b0=round(B0, 3),
            src="the photographed clouds of Babylon's sky (Poly Haven, CC0)")
json.dump(meta, open(out + ".json", "w"))
print("wrote", out + ".jpg", W, "x", 2 * H, "cover share %.3f" % float((a > 0.05).mean()))
