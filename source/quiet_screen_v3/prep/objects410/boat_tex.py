"""Pictures painted on the boats (made with numpy and PIL, read by fl_boats.py in Blender):
  spiral_band.png   a frieze of running spirals (an Aegean motif of the Bronze Age, drawn anew here), for the Minoan ship's upper strake
  hide.png          a dappled ox-hide, for the panels of the Minoan ship's stern cabin
  python3 boat_tex.py OUTDIR"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(5)

# ---- the frieze: one tile holds two spirals turning opposite ways, joined by a tangent; tiled along the hull
W, H, SS = 1024, 256, 3                       # drawn three times larger, then made smaller (smooth edges)
im = Image.new("RGB", (W * SS, H * SS), (226, 208, 168))
d = ImageDraw.Draw(im)
blue, red, line = (34, 52, 92), (150, 52, 34), (58, 38, 28)
# the border lines above and below
for y0, y1, c in ((0, 14, red), (14, 22, (226, 208, 168)), (22, 30, line), (H - 30, H - 22, line), (H - 22, H - 14, (226, 208, 168)), (H - 14, H, red)):
    d.rectangle([0, y0 * SS, W * SS, y1 * SS], fill=c)
cy = H / 2
R, NSP, LW = 74.0, 4, 11.0                     # each spiral's radius, spirals in a tile, the band's width (in the small picture's pixels)
def stamp(pts, col, w):
    r = w * SS / 2
    for x, y in pts:
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=col)
def dense(pts, step=0.6):
    pts = np.asarray(pts, float); seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s[-1], step); return np.stack([np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])], -1)
TH = 3.0 * math.pi
for i in range(-1, NSP + 1):
    cx = (i + 0.5) * W / NSP
    for start in (-math.pi / 2, math.pi / 2):  # two coils, both winding in: one leaves at the top, one comes in at the bottom
        th = np.linspace(0, TH, 900); r = R * (1 - 0.80 * th / TH); a = start - th
        stamp(dense(np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], -1)), blue, LW)
    # the S-band from this spiral's top to the next one's bottom, leaving and arriving level
    P0 = np.array([cx, cy - R]); P3 = np.array([cx + W / NSP, cy + R]); k = 0.62 * W / NSP
    P1 = P0 + [k, 0]; P2 = P3 - [k, 0]
    u = np.linspace(0, 1, 400)[:, None]
    stamp(dense((1 - u) ** 3 * P0 + 3 * (1 - u) ** 2 * u * P1 + 3 * (1 - u) * u ** 2 * P2 + u ** 3 * P3), blue, LW)
    d.ellipse([(cx - 9) * SS, (cy - 9) * SS, (cx + 9) * SS, (cy + 9) * SS], fill=red)
im = im.resize((W, H), Image.LANCZOS)
# the paint is old: a little uneven, rubbed in places
a = np.asarray(im).astype(np.float32)
n = np.asarray(Image.fromarray((rng.random((H // 4, W // 4)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
a *= (0.90 + 0.14 * n)[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(out, "spiral_band.png"))

# ---- the hide: cream, with dark brown patches of uneven edge
W2, H2 = 512, 512
f = np.zeros((H2, W2), np.float32)
for s, w in ((8, 1.0), (16, 0.5), (48, 0.22)):
    g = Image.fromarray((rng.random((s, s)) * 255).astype(np.uint8)).resize((W2, H2), Image.BICUBIC)
    f += w * np.asarray(g).astype(np.float32) / 255
f /= 1.72
m = np.clip((f - 0.56) / 0.04, 0, 1)
base = np.array([232, 220, 196], np.float32); spot = np.array([70, 44, 28], np.float32)
img = base * (1 - m[..., None]) + spot * m[..., None]
hair = np.asarray(Image.fromarray((rng.random((H2, W2)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
img *= (0.92 + 0.12 * hair)[..., None]
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(out, "hide.png"))
print("wrote", out)
