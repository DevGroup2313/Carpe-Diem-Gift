"""Puts the floating things' pictures into the Quiet Screen (its block "qsc-ob-data"). 18 December 2026.

    python3 -I embed_objects.py <render_dir> <qs.html> [lily,float,boat]
    python3 -I embed_objects.py quiet_v3/objects <qs.html>      (the pictures kept here, as the screen carries them)

For each thing: its pictures by day and by night as WebP with their transparency (the reflections turned over first, as the
screen lays them), and what the screen needs to lay and move them: each picture's size in metres, where its waterline's middle
is, its front waterline (64 heights), and the thing's own measures: how many metres one lantern's radius is (s), how much it
rocks (rock), how far it dips when pressed (dip, metres) and sinks under the pointer (hov), how high the water laps at it
(lap), how much of the lantern's ring of ripples it keeps (rp), and how bright it is drawn by day, by night and at the blue
hour (dayL, nightL, hourL)."""
import base64, io, json, os, sys
from PIL import Image

D, QS = sys.argv[1], sys.argv[2]
IDS = sys.argv[3].split(",") if len(sys.argv) > 3 else ["lily", "float", "boat"]
SRC = sys.argv[4] if len(sys.argv) > 4 else None   # 4.7: the kept pictures of the first three, from their own folder
OWN = {"lily": dict(s=0.115, rock=0.0, dip=0.0, hov=0.0, lap=0.0, rp=0.3, dayL=1.0, nightL=1.4, hourL=1.9),
       "float": dict(s=0.080, rock=1.0, dip=0.010, hov=0.003, lap=0.0012, rp=0.7, dayL=1.0, nightL=1.35, hourL=1.9),
       "boat": dict(s=0.070, rock=1.0, dip=0.006, hov=0.002, lap=0.0008, rp=0.6, dayL=1.0, nightL=0.95, hourL=1.4),
       # 4.7: each place's own thing (those with a flame are drawn a little less lifted by night: they light themselves)
       "quffa": dict(s=0.105, rock=0.8, dip=0.008, hov=0.003, lap=0.0012, rp=0.6, dayL=1.0, nightL=1.05, hourL=1.5),
       "glasslamp": dict(s=0.062, rock=0.7, dip=0.007, hov=0.002, lap=0.0010, rp=0.6, dayL=1.0, nightL=1.0, hourL=1.4),
       "bluelotus": dict(s=0.120, rock=0.0, dip=0.0, hov=0.0, lap=0.0, rp=0.3, dayL=1.0, nightL=1.4, hourL=1.9),
       "marigolds": dict(s=0.085, rock=0.9, dip=0.006, hov=0.002, lap=0.0010, rp=0.6, dayL=1.0, nightL=1.35, hourL=1.8),
       "minoan": dict(s=0.052, rock=0.7, dip=0.006, hov=0.002, lap=0.0010, rp=0.6, dayL=1.0, nightL=1.0, hourL=1.4),
       "lotusfloat": dict(s=0.078, rock=0.8, dip=0.006, hov=0.002, lap=0.0010, rp=0.6, dayL=1.0, nightL=1.05, hourL=1.5),
       "kannot": dict(s=0.130, rock=1.0, dip=0.008, hov=0.003, lap=0.0012, rp=0.6, dayL=1.0, nightL=1.0, hourL=1.4),
       "starorb": dict(s=0.060, rock=0.6, dip=0.008, hov=0.003, lap=0.0010, rp=0.6, dayL=1.0, nightL=1.0, hourL=1.3),
       "leafboat": dict(s=0.150, rock=1.0, dip=0.007, hov=0.002, lap=0.0010, rp=0.6, dayL=1.0, nightL=1.1, hourL=1.5),
       "ship": dict(s=0.120, rock=1.0, dip=0.008, hov=0.003, lap=0.0012, rp=0.6, dayL=1.0, nightL=1.0, hourL=1.4)}


def webp(path, flip, q):
    im = Image.open(path).convert("RGBA")
    if flip:
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, alpha_quality=92, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode("ascii"), len(b.getvalue())


out, total = {}, 0
for oid in IDS:
    if SRC and os.path.exists(os.path.join(SRC, oid + "_d.webp")):
        rec = {"m": json.load(open(os.path.join(SRC, oid + ".json")))}
        for key in ("d", "n", "dr", "nr"):
            b = open(os.path.join(SRC, "%s_%s.webp" % (oid, key)), "rb").read(); total += len(b)
            rec[key] = "data:image/webp;base64," + base64.b64encode(b).decode("ascii")
        out[oid] = rec
        continue
    if os.path.exists(os.path.join(D, oid + "_d.webp")):
        # the pictures kept beside this script: WebP as the screen carries them (the reflections already turned over), and
        # the thing's measures as the screen reads them
        rec = {"m": json.load(open(os.path.join(D, oid + ".json")))}
        for key in ("d", "n", "dr", "nr"):
            b = open(os.path.join(D, "%s_%s.webp" % (oid, key)), "rb").read(); total += len(b)
            rec[key] = "data:image/webp;base64," + base64.b64encode(b).decode("ascii")
        out[oid] = rec
        continue
    meta = json.load(open(os.path.join(D, oid + ".json")))
    m = dict(OWN[oid]); m["slab"] = meta.get("slab", 0)
    for k in ("day", "day_r", "night", "night_r"):
        i = meta[k]; m[k] = {"w": round(i["w"], 5), "h": round(i["h"], 5), "ax": round(i["ax"], 5), "ay": round(i["ay"], 5),
                             "wl": [round(v, 4) for v in i["wl"]]}
    rec = {"m": m}
    for key, name, flip, q in (("d", "day", False, 86), ("n", "night", False, 86), ("dr", "day_r", True, 80), ("nr", "night_r", True, 80)):
        rec[key], n = webp(os.path.join(D, "%s_%s.png" % (oid, name)), flip, q); total += n
        print(oid, name, n // 1024, "KB")
    out[oid] = rec
blob = json.dumps(out, separators=(",", ":"))
html = open(QS, encoding="utf-8").read()
block = ('<!-- qsc-ob-data: the floating things\' pictures (quiet_v3/objects/embed_objects.py) -->\n'
         '<script type="application/json" id="qsc-ob-data">' + blob + '</script>\n<!-- /qsc-ob-data -->')
a, b = html.find("<!-- qsc-ob-data:"), html.find("<!-- /qsc-ob-data -->")
if a >= 0 and b > a:
    html = html[:a] + block + html[b + len("<!-- /qsc-ob-data -->"):]
else:
    e = html.find("<!-- /qsc-bird-data -->")
    if e < 0:
        raise SystemExit("no bird block to put it after")
    e += len("<!-- /qsc-bird-data -->")
    html = html[:e] + "\n" + block + html[e:]
open(QS, "w", encoding="utf-8").write(html)
print("pictures %d KB, block %d KB" % (total // 1024, len(block) // 1024))
