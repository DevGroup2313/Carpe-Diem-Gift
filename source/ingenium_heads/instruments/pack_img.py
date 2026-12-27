"""pack_img.py LAYERS_DIR OUT.js [names...] : the approved instruments' layers (ing_layers.py) packed for the page (27 December 2026).

Each picture as WebP (its colour lossy at a high quality, its outline lossless), each press map as PNG (exact), every moving layer cut to
what it covers; with each instrument, per look, its camera, its layers' places, pivots and axes, its parts and its rooms' band:
window.ING_INST_IMG = { name: { day: {...}, night: {...} } }."""
import base64, io, json, os, sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; names = sys.argv[3:] or sorted(d for d in os.listdir(src) if os.path.exists(os.path.join(src, d, "layers.json")))
Q = int(os.environ.get("ING_WEBP_Q", "86"))   # (the whole picture, shown only while the layers are made ready and as the sheen's outline, at half size)
# (27 December 2026) a turning layer whose part casts its shadow on the parts beneath it that do not turn (the bookwheel's wheel on its
# stand): the shadow would turn with it, in streaks; such a layer is kept to its part's own outline (its press map, a little widened)
CLEAN = {("bookwheel", "wheel")}
def outline(img, ids_path, grow=7):
    from PIL import ImageFilter
    import numpy as np
    ids = np.array(Image.open(ids_path).convert("RGB").resize(img.size, Image.NEAREST))
    m = Image.fromarray(((ids.max(axis=2) > 0) * 255).astype("uint8")).filter(ImageFilter.MaxFilter(2 * grow + 1)).filter(ImageFilter.GaussianBlur(1.2))
    r, g, b, a = img.split(); return Image.merge("RGBA", (r, g, b, Image.fromarray(np.minimum(np.array(a), np.array(m)))))
def solid(img, grow=1):
    """a sprite carried round (the bookwheel's books) without the shadows it cast on the parts it passes (they would travel with it): a
    cast shadow is drawn pure black, the book itself in its colours (of a book's pixels, under 3 in 100 are dark and coloured)"""
    from PIL import ImageFilter
    import numpy as np
    A = np.array(img); a = A[..., 3]; keep = (a > 8) & (A[..., :3].max(axis=2) >= 25)
    m = Image.fromarray((keep * 255).astype("uint8")).filter(ImageFilter.MaxFilter(2 * grow + 1)).filter(ImageFilter.GaussianBlur(0.6))
    r, g, b, _ = img.split(); return Image.merge("RGBA", (r, g, b, Image.fromarray(np.minimum(a, np.array(m)))))
def webp(path, box=None, scale=1.0, mask=None):
    im = Image.open(path).convert("RGBA")
    if mask == "solid": im = solid(im)
    elif mask: im = outline(im, mask)
    if box: im = im.crop(tuple(box))
    if scale != 1.0: im = im.resize((max(1, round(im.size[0] * scale)), max(1, round(im.size[1] * scale))), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "WEBP", quality=Q, method=6, alpha_quality=100); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
def png(path):
    im = Image.open(path).convert("RGBA"); b = io.BytesIO(); im.save(b, "PNG", optimize=True); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
def alpha_box(path):
    im = Image.open(path); b = im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox(); return list(b) if b else [0, 0, 1, 1]
ALL = {}; total = 0
for n in names:
    meta = json.load(open(os.path.join(src, n, "layers.json"))); ALL[n] = {}
    for look, lm in meta["looks"].items():
        d = os.path.join(src, n, look); fs = lm.get("full_scale", 1.0); fb = alpha_box(os.path.join(d, "full.png"))
        o = {"size": meta["size"], "P": lm["P"], "parts": lm["parts"], "full": webp(os.path.join(d, "full.png"), None, 0.5 / fs), "box": [round(v / fs) for v in fb], "layers": []}
        for k, Ly in enumerate(lm["layers"]):
            e = {"name": Ly["name"], "kind": Ly["kind"], "depth": 22 * k}
            for key in ("pivot", "axis", "centre", "stars", "lines", "on", "upright"):
                if key in Ly: e[key] = Ly[key]
            if Ly.get("file"):
                bx = Ly.get("box") or alpha_box(os.path.join(d, Ly["file"]))
                if bx[2] <= bx[0]: continue
                mk_ = os.path.join(d, Ly["ids"]) if ((n, Ly["name"]) in CLEAN and Ly.get("ids")) else None
                e["src"] = webp(os.path.join(d, Ly["file"]), bx, 1.0, mk_); e["box"] = bx
            if Ly.get("ids"): e["ids"] = png(os.path.join(d, Ly["ids"]))
            if Ly.get("files") and Ly["kind"] == "swap": e["srcs"] = [webp(os.path.join(d, f), b) for f, b in zip(Ly["files"], Ly["boxes"])]; e["boxes"] = Ly["boxes"]
            if Ly.get("orbits"):
                e["orbits"] = []
                for ob in Ly["orbits"]:
                    q = dict(ob); q["src"] = webp(os.path.join(d, ob["file"]), ob["box"], 1.0, "solid" if Ly.get("upright") else None); q.pop("file", None); e["orbits"].append(q)
            o["layers"].append(e)
        if lm.get("lamps"):
            lp = lm["lamps"]; bx = alpha_box(os.path.join(d, lp["file"])); o["lamps"] = {"src": webp(os.path.join(d, lp["file"]), bx), "box": bx}
            if lp.get("boxes"): o["lamps"]["boxes"] = lp["boxes"]   # (the valves: each lit piece's own box)
            else: o["lamps"]["at"] = lp["at"]; o["lamps"]["r"] = lp["r"]   # (the panel: each lamp's place)
        if lm.get("band"): o["band"] = lm["band"]
        for key in ("fx", "card", "exact", "lift"):   # (the alembic's bubbles and drop; the harmonograph's card; Adamas's holders: laid on the scene's frame, the stone raised)
            if lm.get(key): o[key] = lm[key]
        ALL[n][look] = o; sz = len(json.dumps(o)); total += sz; print("%s %s: %d KB" % (n, look, sz // 1024))
js = json.dumps(ALL, separators=(",", ":")) if out.endswith(".json") else "window.ING_INST_IMG=" + json.dumps(ALL, separators=(",", ":")) + ";"   # (.json: for Ingenium's build, its page's own block)
open(out, "w").write(js); print("pack_img.py: %s, %.1f MB" % (out, len(js) / 1e6))
