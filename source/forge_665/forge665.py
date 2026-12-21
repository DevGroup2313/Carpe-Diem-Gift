"""Pass 665 of the Forge: the 664 page with the Quiet Screen 4.10, as Carpe Diem 1102, Clavis 206, Ingenium 8.64 and Phaistos 3.58
have it. The owner's words (21 December 2026), of the boats' previews: "I approve of the previews, please build them into the app,
commit and push them everywhere and continue working on my list of requests." Version 4.10 (source/quiet_screen_v3/quiet_screen.html,
the same file as Ingenium's thoughts/quiet_screen.html of 21 December 2026) is 4.9's code with three boats in its block of pictures:
the Minoan ship (the Minoan town's second choice), the reed boat (Babylon's third) and the white sailing ship (Numenor's own), made by
following the light as the flowers were, by Night lit by the moon and their lanterns; the panel's Water part offers each where its
place does. (Two changes for pages that keep those pictures in files beside them do nothing here: the Forge carries them inside.)
What it does, each change found exactly once or the pass stops:
  1. the build stamp: 665, 9s97;
  2. the shared module: version 4.9's blocks give way to version 4.10's;
  3. the Guide's entry for the screen names the boats beside the flowers;
  4. the loading bar's map of the page's scripts made again (as pass 643);
  5. the full page: the apps it carries, as 664 carried them (each checked against the size and fingerprint the 664 page
     names), and its own new lean page.
The wiring keeps 664's words (the boats' names were added then) and the ten cities' blocks are 664's.

usage:
  forge665.py THE_FORGE_664.html OUT_DIR
THE_FORGE_664.html is the 664 page as released (forge-windows, branch claude/tender-fermat-3f415n, the_forge.html)."""
import base64, gzip, hashlib, json, os, re, sys

STAMP, PASS, DATE = "9s97", "665", "2026-12-21"
PREV_STAMP, PREV_PASS, PREV_DATE = "9s96", "664", "2026-12-20"
LAST = "The fire is banked, and your work will keep."      # the Forge's own last words, as its "stay"
HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 664 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 664 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 664 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 664 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 664 page")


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

# 2. THE SHARED MODULE, VERSION 4.10
END = "<!-- /qsc-falls-data -->"
mod = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
if not (mod.startswith('<style id="qsc-css">') and mod.endswith(END) and mod.count('<script id="qsc-js">') == 1):
    raise SystemExit("quiet_screen.html is not the blocks expected")
for need in ('id="ing-scene-qsc-flowers"', '"mship4":', '"reedboat4":', '"whiteship4":', "function o4Wait", "PLACE3X"):
    if need not in mod:
        raise SystemExit("quiet_screen.html is not version 4.10 (%s is missing)" % need)
a = s.find('<style id="qsc-css">')
if a < 0 or s.count('<style id="qsc-css">') != 1:
    raise SystemExit("the module's style block was not found once")
b = s.find(END, a)
if b < 0:
    raise SystemExit("the end of the module's last block was not found")
b += len(END)
old = s[a:b]
if 'id="ing-scene-qsc-flowers"' not in old or '"mship4":' in old:
    raise SystemExit("the 664 page does not carry version 4.9")
s = s[:a] + mod + s[b:]

# 3. THE GUIDE'S ENTRY: the boats beside the flowers (the wiring's words are 664's: the boats were named then)
w0, w1 = block("forge-quiet-644-js")
w = s[w0:w1]
for k in ("thMship", "thReedboat", "thWhiteship"):
    if k not in w:
        raise SystemExit("the wiring does not name " + k)
old = ("what floats in the middle of the water (each place's own flower, made by following the light and glowing by night, which "
       "sinks a little when you press it and answers as the stones on Vesta's water do;")
new = ("what floats in the middle of the water (each place's own flower or boat, made by following the light, the flowers glowing by "
       "night and the boats lit by their lanterns, which sinks a little when you press it and answers as the stones on Vesta's water do; "
       "the Minoan town offers a Minoan ship, Babylon a reed boat and Numenor a white sailing ship;")
if w.count(old) != 1:
    raise SystemExit("the Guide's entry (the panel) was not found once")
w = w.replace(old, new)
s = s[:w0] + w + s[w1:]

# the owner's apps this build is made with, by their fingerprints: the same apps as 664, so already named
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 664 page carries is not among the owner's apps it names")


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


# 4. THE LOADING BAR'S MAP
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())

# 5. THE FULL PAGE: the apps it carries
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
