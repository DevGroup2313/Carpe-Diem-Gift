"""build_trial.py PAGE_DIR OUT_DIR : Ingenium's page with its heads' cities (a trial, in preparation, 26 December 2026).
PAGE_DIR holds Ingenium's built page (ingenium.html) with its carried files; OUT_DIR gets the trial page and links to those files."""
import base64, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "..", "phaistos_heads")
sys.path.insert(0, os.path.join(PH, "page"))
import captions   # noqa: E402  (the places' names and lines in the eight languages)
page, out = sys.argv[1:3]
OPTS = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
WITH_CITIES = OPTS.get("cities", "none") != "none"   # Phaistos's four cities are not Ingenium's (the owner's words of 26 December); none unless asked
os.makedirs(out, exist_ok=True)
POOL = "/home/user/ingenium-mac-mini/source/build/phaistos/pool.js"
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, os.path.join(PH, "page", "pool_cities.py"), POOL, tmp + "/pool_new.js"], check=True, capture_output=True)
    subprocess.run([sys.executable, os.path.join(HERE, "port.py"), tmp + "/pool_new.js", tmp + "/port"], check=True)
    pool = open(tmp + "/port/ing_pool.js", encoding="utf-8").read(); ui = open(tmp + "/port/ing_city_ui.js", encoding="utf-8").read()
    ccss = open(tmp + "/port/ing_cities.css", encoding="utf-8").read()
glue = open(os.path.join(HERE, "ing_heads.js"), encoding="utf-8").read(); hcss = open(os.path.join(HERE, "ing_heads.css"), encoding="utf-8").read()
with tempfile.TemporaryDirectory() as tmp2:
    subprocess.run([sys.executable, os.path.join(HERE, "instruments", "port_inst_img.py"), tmp2], check=True)
    ijs = open(tmp2 + "/ing_inst3d.js", encoding="utf-8").read(); icss = open(tmp2 + "/ing_inst3d.css", encoding="utf-8").read()
cities = {}
for kind, c in ((("summit", "babylon"), ("ridge2", "rome"), ("sea", "pharos"), ("ridge", "athens")) if WITH_CITIES else ()):
    d = os.path.join(PH, "planes", c); m = json.load(open(d + "/city.json")); words = json.load(open(os.path.join(PH, "page", c + ".json")))
    said, name, part = captions.words(words)
    m["places"] = [dict(id=p[0], az=round((p[1] + p[2]) / 2, 2), w=round((p[2] - p[1]) / 2, 2), el=round((p[3] + p[4]) / 2, 2), h=round((p[4] - p[3]) / 2, 2), n=said[p[0]]["n"], l=said[p[0]]["l"]) for p in words["places"]]
    planes = {k: "data:image/webp;base64," + base64.b64encode(open(d + "/city_%s.webp" % k, "rb").read()).decode() for k in ("Y_day", "C_day", "Y_night", "C_night", "A", "D")}
    cities[kind] = dict(id=words["id"], name=name, part=part, walk=words.get("walk", 0), meta=m, planes=planes)
# the approved instruments: their models (ing_export.py, compressed by gltfpack), and the loader and decoder of three r128 (MIT)
# 27 December 2026: the approved instruments as their own pictures, in layers (ing_layers.py, packed by instruments/pack_img.py)
IMG_JS = OPTS.get("img", "/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/lay/ing_inst_img.js")
glb = open(IMG_JS, encoding="utf-8").read() if os.path.exists(IMG_JS) else "window.ING_INST_IMG={};"
vend = ""
heights = "data:image/webp;base64," + base64.b64encode(open("/home/user/ingenium-mac-mini/source/build/phaistos/renders/land/heights.webp", "rb").read()).decode()
s = open(os.path.join(page, "ingenium.html"), encoding="utf-8", errors="surrogateescape").read()
# the heads' kit's colours, given to the Guide and Settings as to the four pages that share them (only the lists naming all four)
n = 0
KEY = "#page-fabrica.sk-on"
parts_out, pos, i = [], 0, s.find(KEY)
while i != -1:
    a = max(s.rfind("}", 0, i), s.rfind("{", 0, i), s.rfind(">", 0, i), s.rfind("*/", 0, i) + 1)
    b = s.find("{", i)
    sel = s[a + 1:b]
    if 0 < b - a < 6000 and all("#page-%s.sk-on" % p in sel for p in ("career", "lector", "focus", "fabrica")):
        ps = sel.split(",")
        add = [x.replace(KEY, "#page-guide.sk-on") for x in ps if KEY in x] + [x.replace(KEY, "#page-settings.sk-on") for x in ps if KEY in x]
        parts_out.append(s[pos:a + 1]); parts_out.append(",".join(ps + add)); pos = b; n += 1
    i = s.find(KEY, b if b > i else i + 1)
parts_out.append(s[pos:]); s = "".join(parts_out)
# Walk in Babylon opened from a head (as Phaistos's heads open it): over the whole window, then back to the page
for a, b in (('var root=$("ingQuiet");if(!root)return;opener=from||null;', 'var root=alone?D.body:$("ingQuiet");if(!root)return;opener=from||null;'),
             ('W.IngWalk={open:function(){open(null);}', 'W.IngWalk={open:function(from,where){alone=where||null;open(from||null);}'),
             ('back:t("back")', 'back:alone&&alone.back||t("back")'), ('back.textContent=t("back");', 'back.textContent=alone&&alone.back||t("back");'),
             ('var layer=null,frame=null,opener=null,watch=null;', 'var layer=null,frame=null,opener=null,watch=null,alone=null;')):
    if s.count(a) != 1: sys.exit("build_trial: the walk's line not found once (%d): %r" % (s.count(a), a[:60]))
    s = s.replace(a, b)
i = s.rindex("</body>")
js = ("window.ING_HX_HEIGHTS=" + json.dumps(heights) + ";\nwindow.ING_HX_CITIES=" + json.dumps(cities, separators=(",", ":"), ensure_ascii=False) + ";\n"
      + pool + "\n" + ui + "\n" + glue + "\n" + vend + "\n" + glb + "\n" + ijs).replace("</script", "<\\/script").replace("</", "<\\/")
s = s[:i] + '<style id="ihx-css">' + ccss + "\n" + hcss + "\n" + icss + "</style><script>" + js + "</script>" + s[i:]
open(os.path.join(out, "ingenium.html"), "w", encoding="utf-8", errors="surrogateescape").write(s)
for f in os.listdir(page):
    if f != "ingenium.html" and not os.path.exists(os.path.join(out, f)):
        os.symlink(os.path.abspath(os.path.join(page, f)), os.path.join(out, f))
print("trial", os.path.getsize(os.path.join(out, "ingenium.html")), "bytes; the kit's lists given to the Guide and Settings:", n)
