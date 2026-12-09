"""Pass 660 of the Forge: the 659 page with the Quiet Screen 3.5, as Carpe Diem 1097, Ingenium, Phaistos and Clavis have it.

The owner's words (9 December 2026): "The Quiet Screen pages on all of the apps are still missing their day mode looks and
their screens are still NOT interactive". The Forge 659 carried version 3.1 of the shared screen: by day the same elven night
at the blue hour, and a scene that held still, and answered nothing, while motion was held still. Version 3.5
(source/quiet_screen_v3/quiet_screen.html) has its own Day look (the city in the sun under a blue sky with white clouds, the
keys and the list pale and lit, with dark words), answers every press even while motion is held still (rings on the water,
the lantern rocked, a few seconds of motion, then rest; the pointer's wake on the water), sends birds across the day's sky
and a falling star across the night's, and offers nine cities (Babylon still the first).

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 660, 9s92;
  2. the shared module: version 3.1's two blocks (qsc-css, qsc-js) give way to version 3.5's;
  3. the wiring (forge-quiet-644-js): its list of cities written again (places.py: nine, each with its line by day); its
     colours, its night, its words and its hooks are 659's;
  4. the Guide's entry for the screen says what it is now (nine cities, the Day look, every press answered);
  5. the seven cities' blocks give way to the nine (forge-quiet-place-ID);
  6. the loading bar's map of the page's scripts made again (as pass 643);
  7. the full page: the apps it carries, as 659 carried them (Ingenium 6.8.12, Carpe Diem 1058, Inkwell 7.52, each checked
     against the size and fingerprint the 659 page names), and its own new lean page.
Everything else is 659's.

usage:
  forge660.py THE_FORGE_659.html OUT_DIR LAND_DIR
THE_FORGE_659.html is the 659 page as released (Forge-windows, branch claude/carpe-diem-design-overhaul-qv7o4q); LAND_DIR the
cities as Ingenium carries them (its source/build/thoughts/quiet_v3/lands)."""
import base64, gzip, hashlib, json, os, re, sys

STAMP, PASS, DATE = "9s92", "660", "2026-12-09"
PREV_STAMP, PREV_PASS, PREV_DATE = "9s91", "659", "2026-12-04"
HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
sys.path.insert(0, QS3)
import places as PL  # noqa: E402
if len(sys.argv) != 4:
    sys.exit(__doc__)
src, out_dir, land_dir = sys.argv[1:4]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 659 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 659 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 659 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 659 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 659 page")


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

# 2. THE SHARED MODULE, VERSION 3.5
mod = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
if not (mod.startswith('<style id="qsc-css">') and mod.endswith("</script>") and "v:3,rev:3" in mod and "qsc-birds" in mod
        and "function daykeys" in mod and "if(still&&wasStill&&burstTo>0)" in mod):
    raise SystemExit("quiet_screen.html is not version 3.5's two blocks")
a, a1 = block("qsc-css")
b0, b = block("qsc-js")
if s[a1:b0].strip():
    raise SystemExit("something stands between the module's two blocks")
if "v:3,rev:1" not in s[a:b]:
    raise SystemExit("the 659 page does not carry version 3.1")
s = s[:a] + mod + s[b:]

# 3. THE WIRING: its list of cities written again (nine, each with its line by day)
w0, w1 = block("forge-quiet-644-js")
w = s[w0:w1]
i = w.find("  /* the cities for the far shore (Quiet Screen 3.1), each read from its own block only when it is chosen */\n")
j = w.find("var QS=QuietScreen.create(")
if i < 0 or j < i:
    raise SystemExit("the wiring's list of cities was not where expected")
w = w[:i] + PL.js("forge-quiet", "false", land_dir) + "\n" + w[j:]

# 4. THE GUIDE'S ENTRY
old = ("ancient city keeps its lamps lit: Babylon first, or another of seven (the key with the city's name lists them; each is imagined, "
       "not an exact likeness). Reminders and the thought bubble wait while it is open.")
new = ("ancient city keeps its lamps lit: Babylon first, or another of nine (the key with the city's name lists them; each is imagined, "
       "not an exact likeness). In the Day theme the city stands in the sun under a blue sky, and a press on the sky sends birds "
       "across it; at night it brings a falling star. A press on the water spreads rings and a press on the lantern rocks it, "
       "even when motion is held still. Reminders and the thought bubble wait while it is open.")
if w.count(old) != 1:
    raise SystemExit("the Guide's entry was not found once")
w = w.replace(old, new)
s = s[:w0] + w + s[w1:]

# 5. THE CITIES' BLOCKS: the seven give way to the nine
ids = re.findall(r'<script[^>]*\sid="forge-quiet-place-([a-z]+)"', s)
if len(ids) != 7:
    raise SystemExit("%d city blocks found, 7 expected" % len(ids))
for pid in ids:
    a, b = block("forge-quiet-place-" + pid)
    if s[a - 1:a] == "\n":
        a -= 1
    s = s[:a] + s[b:]
ready = [x["id"] for x in PL.ready(land_dir)]
if len(ready) != 9:
    raise SystemExit("%d cities ready, nine expected" % len(ready))
if 'id="forge-quiet-place-' in s:
    raise SystemExit("an old city block is left")
w0, w1 = block("forge-quiet-644-js")
s = s[:w1] + "\n" + PL.blocks("forge-quiet", land_dir) + s[w1:]

# the owner's apps this build is made with, by their fingerprints: the same apps as 659, so already named
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 659 page carries is not among the owner's apps it names")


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


# 6. THE LOADING BAR'S MAP
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())

# 7. THE FULL PAGE: the apps it carries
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
