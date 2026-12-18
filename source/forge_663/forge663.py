"""Pass 663 of the Forge: the 662 page with the Quiet Screen 4.5, as Carpe Diem 1100, Clavis 204, Ingenium and Phaistos have it.

The owner's words (17 and 18 December 2026): "finally committing and pushing the Haitian 3D landscapes for the Quiet Screen
pages of all of my apps"; "I would like to see another object instead of the lantern in the middle of the water, I even want
to see it without anything in the middle as well on the Quiet Screen page"; and, of the previews, "I approve of the previews,
please commit and push it everywhere". The Forge 662 carried version 4.1 of the shared screen (pass 661: explored by drag and
zoom, its panel of light, view, city, sky and screen). Version 4.5 (source/quiet_screen_v3/quiet_screen.html, the same file
as Ingenium's thoughts/quiet_screen.html of 18 December 2026) brings:

* 4.4: the sky moves (the northern lights rise and fall and their rays shimmer; by day the clouds drift and change their
  shape); the six falls of the elven valley are filmed water (a film by David Nind, public domain); the day's birds are gulls
  drawn from a real gull model ("Seagull" by Dayvable, CC BY 4.0); a land may sway in the wind.
* 4.5: the Citadelle, on the real ground of its mountain in the north of Haiti, by Day and by Night, its forest moving in the
  wind; and in the panel, a new part, Water, for what floats in the middle: the lantern, a water lily, a glass float, a paper
  boat, or nothing. Without the lantern a ring spreads over the water at each breath out, and the breathing words follow it.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 663, 9s95;
  2. the shared module: version 4.1's two blocks (qsc-css, qsc-js) give way to version 4.5's two and its three blocks of
     pictures (qsc-bird-data, qsc-falls-data, qsc-ob-data);
  3. the wiring (forge-quiet-644-js): its list of cities written again (places.py: ten, each with its line by day), and the
     ring's breathing words with the Forge's own last words added to its words (the Forge speaks English; the Water part's
     other English words are the module's own); its colours, its night, its hooks and its side key are 662's;
  4. the Guide's entry for the screen says what it is now (ten places, the Citadelle among them, and the Water part);
  5. the nine cities' blocks give way to the ten (forge-quiet-place-ID);
  6. the loading bar's map of the page's scripts made again (as pass 643);
  7. the full page: the apps it carries, as 662 carried them (Ingenium 6.8.12, Carpe Diem 1058, Inkwell 7.52, each checked
     against the size and fingerprint the 662 page names), and its own new lean page.
Everything else is 662's.

usage:
  forge663.py THE_FORGE_662.html OUT_DIR LAND_DIR
THE_FORGE_662.html is the 662 page as released (Forge-windows, branch claude/tender-fermat-3f415n); LAND_DIR the cities as
Ingenium carries them (its source/build/thoughts/quiet_v3/lands)."""
import base64, gzip, hashlib, json, os, re, sys

STAMP, PASS, DATE = "9s95", "663", "2026-12-18"
PREV_STAMP, PREV_PASS, PREV_DATE = "9s94", "662", "2026-12-18"
LAST = "The fire is banked, and your work will keep."      # the Forge's own last words, as its "stay"
HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
sys.path.insert(0, QS3)
import places as PL  # noqa: E402
if len(sys.argv) != 4:
    sys.exit(__doc__)
src, out_dir, land_dir = sys.argv[1:4]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 662 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 662 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 662 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 662 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 662 page")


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

# 2. THE SHARED MODULE, VERSION 4.5
mod = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
# 4.4 and 4.5 close each block of pictures with a note of its name (<!-- /qsc-falls-data -->), so the file ends with one
if not (mod.startswith('<style id="qsc-css">') and re.sub(r"(\s*<!--[^>]*-->)+$", "", mod).endswith("</script>")
        and mod.count('<script id="qsc-js">') == 1):
    raise SystemExit("quiet_screen.html is not the blocks expected")
for need in ("v:3,rev:3", "qsc-ctl", 'id="qsc-bird-data"', 'id="qsc-falls-data"', 'id="qsc-ob-data"', "breatheNone"):
    if need not in mod:
        raise SystemExit("quiet_screen.html is not version 4.5 (%s is missing)" % need)
a, a1 = block("qsc-css")
b0, b = block("qsc-js")
if s[a1:b0].strip():
    raise SystemExit("something stands between the module's two blocks")
old = s[a:b]
if "v:3,rev:3" not in old or "qsc-ctl" not in old or "function hourLight" not in old:
    raise SystemExit("the 662 page does not carry version 4.1")
if 'id="qsc-ob-data"' in s or 'id="qsc-bird-data"' in s or 'id="qsc-falls-data"' in s:
    raise SystemExit("the 662 page carries version 4.4 or 4.5 already")
s = s[:a] + mod + s[b:]

# 3. THE WIRING: its list of cities written again (ten, each with its line by day), and the ring's breathing words
w0, w1 = block("forge-quiet-644-js")
w = s[w0:w1]
i = w.find("  /* the cities for the far shore (Quiet Screen 3.1")
j = w.find("var QS=QuietScreen.create(")
if i < 0 or j < i:
    raise SystemExit("the wiring's list of cities was not where expected")
w = w[:i] + PL.js("forge-quiet", "false", land_dir) + "\n" + w[j:]
fw = PL.words("forge")["en"]
if fw["stay"] != LAST or not fw["breatheNone"].endswith(" " + LAST):
    raise SystemExit("places.py: the Forge's last words are not its own")
mark = "/* the Forge's own words (English): the lantern, and the fire banked */\n"
if w.count(mark) != 1 or w.count('"stay": "%s"' % LAST) != 1:
    raise SystemExit("the wiring's words were not where expected")
k = w.index("\n", w.index(mark) + len(mark)) + 1
add = ("/* 663: the Quiet Screen 4.5's breathing words for the ring that spreads over the water when the lantern is not there, with\n"
       "   the Forge's own last words; the Water part's other words are the module's own English ones */\n"
       "(function(W,o){for(var k in o)W[k]=o[k];})(QuietScreen.words," + json.dumps({"breatheNone": fw["breatheNone"]}, ensure_ascii=False) + ");\n")
w = w[:k] + add + w[k:]

# 4. THE GUIDE'S ENTRY
old = ("ancient city keeps its lamps lit: Babylon first, or another of nine (the key with the city's name lists them; each is imagined, "
       "not an exact likeness).")
new = ("ancient city keeps its lamps lit: Babylon first, or another of ten, among them the Citadelle, the great fortress of northern "
       "Haiti, on the real shape of its mountain (the key with the city's name lists them; each is imagined, not an exact likeness).")
if w.count(old) != 1:
    raise SystemExit("the Guide's entry (the cities) was not found once")
w = w.replace(old, new)
old = "the view, the city, the clouds, birds or falling stars, the words, the motion and the sound's volume; your choices are kept."
new = ("the view, the city, what floats in the middle of the water (the lantern, a water lily, a glass float, a paper boat, or "
       "nothing; without the lantern a ring spreads over the water each time you breathe out), the clouds, birds or falling stars, "
       "the words, the motion and the sound's volume; your choices are kept.")
if w.count(old) != 1:
    raise SystemExit("the Guide's entry (the panel) was not found once")
w = w.replace(old, new)
s = s[:w0] + w + s[w1:]

# 5. THE CITIES' BLOCKS: the nine give way to the ten
ids = re.findall(r'<script[^>]*\sid="forge-quiet-place-([a-z]+)"', s)
if len(ids) != 9:
    raise SystemExit("%d city blocks found, 9 expected" % len(ids))
for pid in ids:
    a, b = block("forge-quiet-place-" + pid)
    if s[a - 1:a] == "\n":
        a -= 1
    s = s[:a] + s[b:]
ready = [x["id"] for x in PL.ready(land_dir)]
if len(ready) != 10 or "babylon" not in ready or "citadelle" not in ready:
    raise SystemExit("%d cities ready (%s), ten expected with Babylon and the Citadelle among them" % (len(ready), ", ".join(ready)))
if 'id="forge-quiet-place-' in s:
    raise SystemExit("an old city block is left")
w0, w1 = block("forge-quiet-644-js")
s = s[:w1] + "\n" + PL.blocks("forge-quiet", land_dir) + s[w1:]
if s.count('id="forge-quiet-place-') != 10:
    raise SystemExit("the ten cities' blocks are not all there")

# the owner's apps this build is made with, by their fingerprints: the same apps as 662, so already named
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 662 page carries is not among the owner's apps it names")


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
