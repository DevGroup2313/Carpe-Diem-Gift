"""port.py POOL_NEW.js OUT_DIR : Phaistos's heads with their cities (pool.js as pool_cities.py makes it, city_ui.js, cities.css) made
Ingenium's own: ing_pool.js, ing_city_ui.js, ing_cities.css (in preparation, 26 December 2026).

The owner's words (26 December 2026): "I want for Ingenium's 3D headers to have their redesigned landscape 3D backgrounds as well. I made
this requests MANY TIMES and you keep on ignoring it." So Ingenium's Mentes and Concordia, and its Guide and Settings in heads of their own,
stand before the same four cities as Phaistos's (parity, the owner's rule: "You redesign one, you redesign them all"): Babylon, the Roman
Forum, Alexandria and Athens. Their sky is Vesta's own (modules/r291.js, the pool these heads came from): by day lavender overhead and
pearl at the horizon, by night deep violet, clear and full of stars. Every name is Ingenium's (IngHeadPool, IngCityUI, ihx- classes),
so nothing here meets what Phaistos's own runtime does to its page.
"""
import os
import re
import sys

src, out = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "..", "phaistos_heads", "page")
os.makedirs(out, exist_ok=True)


def once(s, a, b, n=1):
    if s.count(a) != n:
        sys.exit("port.py: found %d times, not %d: %r" % (s.count(a), n, a[:120]))
    return s.replace(a, b)


def names(s):
    for a, b in (("PhxPool", "IngHeadPool"), ("PhxCityUI", "IngCityUI"), ("PHX_CITIES", "ING_HX_CITIES"), ("PHX_CITY", "ING_HX_CITY"),
                 ("PHX_HEIGHTS", "ING_HX_HEIGHTS"), ("PHX_POOL_STILLS", "ING_HX_STILLS"), ("__phxCity", "__ihxCity"), ("__phx", "__ihx")):
        s = s.replace(a, b)
    return re.sub(r"(?<![A-Za-z0-9_])phx-", "ihx-", s)


# ---------- the pool ----------
s = open(src, encoding="utf-8").read()
s = once(s, 'function pal() { return D.documentElement.getAttribute("data-phx-pal") === "blush" ? "blush" : "sky"; }', 'function pal() { return "ing"; }')
s = once(s, "  var LOOKS = {\n", """  var LOOKS = {
    /* Ingenium's own: Vesta's sky (modules/r291.js), by day lavender overhead and pearl at the horizon, by night deep violet */
    ing_day: { skyA: [1.0, 0.975, 1.0], skyB: [0.50, 0.58, 1.0], glow: [1.0, 0.86, 0.95], hillA: [0.70, 0.70, 0.95], hillN: [0.60, 0.58, 0.86],
      deep: [0.50, 0.48, 0.76], mist: [0.98, 0.96, 1.0], stone: [0.94, 0.91, 0.97], amb: [0.48, 0.46, 0.58], sun: [1.0, 0.97, 0.98], rim: [0.95, 0.92, 1.0],
      snow: [1.0, 1.0, 1.0], star: [1.0, 1.0, 1.0], way: [0.86, 0.82, 0.98], cloudA: [0.95, 0.93, 1.0], cloudB: [1.0, 1.0, 1.0] },
    ing_night: { skyA: [0.22, 0.13, 0.44], skyB: [0.03, 0.02, 0.09], glow: [0.36, 0.18, 0.62], hillA: [0.17, 0.10, 0.33], hillN: [0.11, 0.07, 0.23],
      deep: [0.03, 0.025, 0.08], mist: [0.36, 0.24, 0.58], stone: [0.74, 0.70, 0.86], amb: [0.16, 0.12, 0.28], sun: [0.86, 0.80, 1.0], rim: [0.70, 0.55, 1.0],
      snow: [0.70, 0.64, 0.90], star: [0.97, 0.95, 1.0], way: [0.72, 0.62, 0.98], cloudA: [0.12, 0.08, 0.24], cloudB: [0.32, 0.22, 0.52] },
""")
# the head's instrument: Ingenium's own (the turret, the movement, or a head's stage) where Phaistos had its medallion
s = once(s, 'var art = host.querySelector(".phx-pl-art"), ab = art ? art.getBoundingClientRect() : null;',
         'var art = host.querySelector(".phx-pl-art,.tr-scene,.bx-move,.skh-obj"), ab = art ? art.getBoundingClientRect() : null;')
# what gives way when the city is come nearer to: Ingenium's own words and keys too
s = once(s, '[".phx-eyebrow,.phx-title,.page-title", ".lede,.phx-lede", ".phx-hint,.rm-hint,.bx-hint,.rm-bar>p,.rm-bar>small", ".bx-count"].concat(all ? [".tr-keys,.rm-bar,.phx-pl-keys", ".tr-now", ".phx-pl-art"] : [])',
         '[".phx-eyebrow,.phx-title,.page-title,.tr-eyebrow,.bx-eyebrow,.skh-eyebrow,.skh-title", ".lede,.phx-lede,.skh-lede,.tr-how", ".phx-hint,.rm-hint,.bx-hint,.rm-bar>p,.rm-bar>small,.skh-says", ".bx-count,.skh-hint"].concat(all ? [".tr-keys,.rm-bar,.phx-pl-keys,.skh-keys", ".tr-now", ".phx-pl-art,.tr-scene,.bx-move,.skh-obj"] : [])')
s = once(s, 'var wd = t.closest(".phx-pl-words"); return !!(wd && t !== wd); }', 'var wd = t.closest(".phx-pl-words,.tr-words,.bx-words,.skh-words"); return !!(wd && t !== wd); }')
s = once(s, 'var wd = host.querySelector(".phx-pl-words,.tr-words,.bx-words");', 'var wd = host.querySelector(".phx-pl-words,.tr-words,.bx-words,.skh-words");')
# Phaistos's own guard against purple, the last thing its shader does to each point, is not Ingenium's: Ingenium's sky is violet. And the
# northern lights keep a lilac edge, as Ingenium's Build page's have (Phaistos's are mint, for the same reason)
s = once(s, "col=noPurple(tm(col));", "col=tm(col);")
s = once(s, 'look = (pal === "blush" ? "blush" : "sky") + (night ? "_night" : "_day");', 'look = (LOOKS[pal + "_day"] ? pal : "sky") + (night ? "_night" : "_day");')
s = once(s, "vec3 eg=uCZ.w>0.5?vec3(0.46,1.0,0.80):vec3(1.0,0.54,0.61);", "vec3 eg=vec3(0.86,0.58,1.0);")
s = names(s)
if re.search(r"Phaistos|PHX_|Phx[A-Z]", re.sub(r"/\*.*?\*/", "", s, flags=re.S)):
    m = re.search(r"Phaistos|PHX_|Phx[A-Z]", re.sub(r"/\*.*?\*/", "", s, flags=re.S))
    sys.exit("port.py: the pool's code still names Phaistos: %r" % m.group(0))
s = "/* INGENIUM \u00b7 THE HEADS' CITIES (made by source/ingenium_heads/port.py from Phaistos's pool.js, 3.87; see port.py for the owner's words) */\n" + s
open(os.path.join(out, "ing_pool.js"), "w", encoding="utf-8").write(s)

# ---------- the keys, the plate, the names, the whole window ----------
u = open(os.path.join(PH, "city_ui.js"), encoding="utf-8").read()
u = u.replace("Back to Phaistos", "Back to Ingenium").replace("Retour \\u00e0 Phaistos", "Retour \\u00e0 Ingenium")
u = re.sub(r'(home: ")([^"]*)Phaistos([^"]*")', r"\1\2Ingenium\3", u)
u = names(u)
if re.search(r"Phaistos|PHX_|Phx[A-Z]", re.sub(r"/\*.*?\*/", "", u, flags=re.S)):
    sys.exit("port.py: the city's keys still name Phaistos: %r" % re.search(r".{40}(?:Phaistos|PHX_|Phx[A-Z]).{20}", re.sub(r"/\*.*?\*/", "", u, flags=re.S)).group(0))
open(os.path.join(out, "ing_city_ui.js"), "w", encoding="utf-8").write(u)

# ---------- their look, in Ingenium's colours: Phaistos's golds made lilac and silver, its navies deep violet ----------
c = open(os.path.join(PH, "cities.css"), encoding="utf-8").read()
c = re.sub(r"/\*.*?\*/", "", c, flags=re.S)
COL = {"#e8c479": "#c9b4f0", "#f3dc9c": "#ddd0f6", "#d9b766": "#b49be6", "#c9a456": "#a585dc", "#c99a33": "#8f6ad0", "#b88d3e": "#8a66c8",
       "#8a6a2a": "#5e3fa0", "#6b4f1d": "#47307a", "#f6e7bf": "#ece4fb", "#f3dfae": "#e6dcf8", "#fff3d6": "#f7f2ff", "#17436c": "#4a2f86",
       "#14233f": "#241a37", "#0d1b33": "#171025", "#0b1730": "#120c20", "#f8fbfe": "#fcfaff", "#f4f8fc": "#f6f2fc",
       "#0a1426": "#0f0a1c", "#6f5216": "#4b3282", "#9a7428": "#6c4bb0", "#dbe8f6": "#e8e0f6"}
for a, b in COL.items():
    c = re.sub(re.escape(a) + r"\b", b, c, flags=re.I)
for a, b in (("rgba(8,18,34,", "rgba(16,10,30,"), ("rgba(2,8,18,", "rgba(8,4,18,"), ("rgba(2,8,20,", "rgba(8,4,18,"), ("rgba(2,8,22,", "rgba(8,4,18,"),
             ("rgba(40,60,90,", "rgba(60,40,100,"), ("rgba(30,50,90,", "rgba(50,32,92,"), ("rgba(30,50,80,", "rgba(50,32,92,"), ("rgba(156,195,230,", "rgba(196,176,240,")):
    c = c.replace(a, b)
left = sorted(set(m.lower() for m in re.findall(r"#[0-9a-fA-F]{6}\b", c)) - set(COL.values()) - {"#ffffff", "#000000"})
c = names(c)
c = "/* INGENIUM \u00b7 THE HEADS' CITIES: their keys and plates (port.py, from Phaistos's cities.css, in Ingenium's lilac, silver and violet) */\n" + c
open(os.path.join(out, "ing_cities.css"), "w", encoding="utf-8").write(c)
print("port.py: ing_pool.js %d, ing_city_ui.js %d, ing_cities.css %d bytes; colours kept as they were: %s" % (len(s), len(u), len(c), left))
