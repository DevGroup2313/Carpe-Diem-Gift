"""Pass 659 of the Forge: the 658 page with the Quiet Screen of version 3, as Carpe Diem 1096 has it.

The Forge carried the shared Quiet Screen of version 2 (pass 644: a breathing circle on a still page). Version 3
(source/quiet_screen_v3) is a scene drawn by the graphics chip: a paper lantern afloat on dark water under the elven
night, its light breathing (in for four seconds, out for six), the same in every app that has the screen. On the far shore
stands a landscape rendered in 3D in Blender (source/quiet_screen_v3/blender): an imagined ancient city by night, its lamps
lit and mirrored in the water, a speculative reconstruction. A "Soft sound" key is new; the words, the one way back, the
thoughts key, the side key with the dove and the keys at Focus are as before.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 659, 9s91;
  2. the shared module: version 2's two blocks (qsc-css, qsc-js) give way to version 3's;
  3. the wiring (forge-quiet-644-js): the Forge's colours for version 3 (palettes.js: forge), its night (elven) and its
     landscape, which travels in the page as one block (forge-quiet-land) read only when the screen first opens;
  4. the Guide's entry for the screen says what it is now, and names the dove (658 left the leaf's name in it);
  5. the loading bar's map of the page's scripts made again (as pass 643);
  6. the full page: the apps it carries, as 658 carried them (Ingenium 6.8.12, Carpe Diem 1058, Inkwell 7.52, each checked
     against the size and fingerprint the 658 page names), and its own new lean page.
Everything else is 658's.

usage:
  forge659.py THE_FORGE_658.html OUT_DIR LAND_PREFIX
THE_FORGE_658.html is the 658 page as released (Forge-windows, branch claude/carpe-diem-design-overhaul-qv7o4q); LAND_PREFIX a
landscape as source/quiet_screen_v3/blender/land_export.py writes it (LAND_PREFIX_land.jpg and the others)."""
import base64, gzip, hashlib, json, os, re, sys

STAMP, PASS, DATE = "9s91", "659", "2026-12-04"
PREV_STAMP, PREV_PASS, PREV_DATE = "9s90", "658", "2026-12-03"
HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
if len(sys.argv) != 4:
    sys.exit(__doc__)
src, out_dir, land_prefix = sys.argv[1:4]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 658 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 658 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 658 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 658 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 658 page")


def rep(a, b, count=1):
    global s
    n = s.count(a)
    if n != count:
        raise SystemExit("expected %d, found %d: %r" % (count, n, a[:120]))
    s = s.replace(a, b)


def block(bid):
    ms = list(re.finditer(r'<(script|style)\b[^>]*\sid="%s"[^>]*>' % re.escape(bid), s))
    if len(ms) != 1:
        raise SystemExit("block %s found %d times" % (bid, len(ms)))
    m = ms[0]
    end = s.find("</%s>" % m.group(1), m.end())
    return m.start(), end + len("</%s>" % m.group(1))


# 1. THE BUILD STAMP
rep('window.CD_BUILD={date:"%s",pass:"%s",stamp:"%s"};' % (PREV_DATE, PREV_PASS, PREV_STAMP),
    'window.CD_BUILD={date:"%s",pass:"%s",stamp:"%s"};' % (DATE, PASS, STAMP))
rep('<span class="build">Build %s · %s</span>' % (PREV_PASS, PREV_STAMP), '<span class="build">Build %s · %s</span>' % (PASS, STAMP), 2)

# 2. THE SHARED MODULE, VERSION 3
mod = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
if not (mod.startswith('<style id="qsc-css">') and mod.endswith("</script>") and "v:3" in mod):
    raise SystemExit("quiet_screen.html is not version 3's two blocks")
a, a1 = block("qsc-css")
b0, b = block("qsc-js")
if s[a1:b0].strip():
    raise SystemExit("something stands between the module's two blocks")
s = s[:a] + mod + s[b:]

# 3. THE WIRING: the Forge's colours for version 3, its night and its landscape
ORDER = ["bg", "ink", "keyInk", "keyFace", "keyFace2", "keyEdge", "keyShade", "glow", "skyHi", "skyLo", "haze", "hill", "water",
         "light", "lightRim", "mist", "star", "auroraA", "auroraB", "city", "wisp"]
pal = open(os.path.join(QS3, "palettes.js"), encoding="utf-8").read()
pm = re.search(r"\n  forge: \{\n(.*?)\n  /\* Phaistos", pal, re.S)
if not pm:
    raise SystemExit("palettes.js has no forge look")
look = {}
for when in ("night", "day"):
    vals = re.findall(r'"([^"]+)"', re.search(when + r": qscLook\(\[(.*?)\]\)", pm.group(1), re.S).group(1))
    if len(vals) != len(ORDER):
        raise SystemExit("forge %s: %d colours" % (when, len(vals)))
    look[when] = "{" + ",".join('%s:"%s"' % (k, v) for k, v in zip(ORDER, vals)) + "}"
w0, w1 = block("forge-quiet-644-js")
w = s[w0:w1]
i = w.find("var LOOK={\n  day:{bg:")
j = w.find("var QS=QuietScreen.create(")
if i < 0 or j < i:
    raise SystemExit("the wiring's colours were not where expected")
w = (w[:i] + "/* the Forge's colours for the Quiet Screen's scene (version 3): the elven night in deep teal and ember gold; by day the\n"
     "   same night at the blue hour */\n"
     "var LOOK={\n  night:" + look["night"] + ",\n  day:" + look["day"] + "};\n"
     "/* the landscape on the far shore (rendered in 3D), read from its block the first time the screen opens */\n"
     "var LAND;\n"
     "function land(world){if(world!==\"elven\")return null;if(LAND===undefined){LAND=null;try{var n=$(\"forge-quiet-land\");if(n)LAND=JSON.parse(n.textContent);}catch(e){LAND=null;}}return LAND;}\n\n"
     + w[j:])
old = 'var QS=QuietScreen.create({id:"forge-quiet",look:LOOK,night:night,'
if w.count(old) != 1:
    raise SystemExit("the wiring's create was not found once")
w = w.replace(old, 'var QS=QuietScreen.create({id:"forge-quiet",look:LOOK,world:"elven",land:land,night:night,')

# 4. THE GUIDE'S ENTRY
old = ('b:"Ringed at the side is the leaf, just under the bell. When the page is too much, press it and the Forge steps back: the screen '
       'goes still and dim, with one line of words and a slow circle to breathe with. Reminders and the thought bubble wait while it is open. '
       'Press I am ready to come back, or Esc, and everything is as you left it. Focus has the same way in, beside the clock of Now.",')
new = ('b:"At the side, just under the bell, is the dove. When the page is too much, press it and the Forge steps back: a lantern floats '
       'on dark water under a quiet night, its light growing as you breathe in and fading as you breathe out, and on the far shore an '
       'ancient city keeps its lamps lit. Reminders and the thought bubble wait while it is open. Soft sound, if you want it, plays the '
       'water and a slow chord. Press I am ready to come back, or Esc, and everything is as you left it. Focus has the same way in, '
       'beside the clock of Now.",')
if w.count(old) != 1:
    raise SystemExit("the Guide's entry was not found once")
w = w.replace(old, new)
s = s[:w0] + w + s[w1:]


def land_block(pre):
    def data(suffix, kind):
        return "data:%s;base64,%s" % (kind, base64.b64encode(open(pre + suffix, "rb").read()).decode("ascii"))
    meta = json.load(open(pre + ".json", encoding="utf-8"))
    for k in ("az", "el", "glow", "skyline", "size"):
        if k not in meta:
            raise SystemExit("the landscape's measures have no " + k)
    js = json.dumps(dict(land=data("_land.jpg", "image/jpeg"), lights=data("_lights.jpg", "image/jpeg"), mask=data("_mask.png", "image/png"),
                         glow=data("_glow.jpg", "image/jpeg"), meta=meta), separators=(",", ":"))
    if "</" in js:
        raise SystemExit("the landscape's block would close itself")
    return '<script type="application/json" id="forge-quiet-land">' + js + "</script>"


if 'id="forge-quiet-land"' in s:
    raise SystemExit("the page already has a landscape block")
w0, w1 = block("forge-quiet-644-js")
s = s[:w1] + "\n" + land_block(land_prefix) + s[w1:]

# the owner's apps this build is made with, by their fingerprints: the same apps as 658, so already named
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 658 page carries is not among the owner's apps it names")


def boot_map(t):
    """The loading page's bar: where each of the page's scripts begins, in thousandths of the page (as pass 643)."""
    mark = "/*FORGE_BOOT_MAP*/"
    i = t.find(mark)
    if i < 0:
        return t
    j = t.index("]", i) + 1
    t = t[:i] + mark + "[]" + t[j:]
    marks, pos, low = [], 0, t.lower()
    while True:
        a = low.find("<script", pos)
        if a < 0:
            break
        marks.append(a)
        z = low.find("</script", a + 7)
        if z < 0:
            break
        pos = z + 8
    mm = [min(999, int(x * 1000 / len(t))) for x in marks]
    return t.replace(mark + "[]", mark + json.dumps(mm, separators=(",", ":")), 1)


# 5. THE LOADING BAR'S MAP
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())

# 6. THE FULL PAGE: the apps it carries
blocks_out, metas = [], []


def carry(meta, raw, block_id, self_copy=False):
    b = raw.encode("utf-8")
    z = bytearray(gzip.compress(b, 9, mtime=0))
    meta = dict(meta, id=block_id, size=len(b), sha256=hashlib.sha256(b).hexdigest(), gz=len(z))
    if self_copy:
        meta["self"] = True
    metas.append(meta)
    blocks_out.append('<script type="forge/b64" id="%s">%s</script>' % (block_id, base64.b64encode(bytes(z)).decode("ascii")))


keep = lambda mt: {k: mt[k] for k in ("key", "title", "version", "build", "date", "name")}
carry(keep(ing_m), ing_t, "forge-bi-ingenium")
carry(keep(cd_m), cd_t, "forge-bi-cd")
carry(keep(ink_m), ink_t, "forge-bi-inkwell")
carry({"key": "forge", "title": "The Forge", "version": PASS, "build": STAMP, "date": DATE, "name": "the_forge.html"}, lean, "forge-bi-self", True)
sig = hashlib.sha256((STAMP + "|" + "|".join(x["sha256"] for x in metas)).encode()).hexdigest()[:24]
meta_block = '<script type="application/json" id="forge-bi-meta">%s</script>' % json.dumps(
    {"format": "forge-builtin", "stamp": STAMP, "sig": sig, "apps": metas}, separators=(",", ":")).replace("</", "<\\/")
k = lean.rfind("</body>")
full = boot_map(lean[:k] + "\n<!-- PASS " + PASS + " · the apps the Forge carries (lean copies), and its own page -->\n" + meta_block + "\n" + "\n".join(blocks_out) + "\n" + lean[k:])
open(os.path.join(out_dir, "the_forge.html"), "w", encoding="utf-8").write(full)
print("full", len(full.encode("utf-8")), hashlib.sha256(full.encode("utf-8")).hexdigest())
for x in metas:
    print("  carries", x["title"], x["version"], x["size"], "bytes,", x["gz"], "compressed")
