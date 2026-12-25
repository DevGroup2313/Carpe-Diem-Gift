"""Pass 668 of the Forge: the 667 page with the approved introduction door (door_v3) and its build at 668, for the programs of
668 (the Mac's gives itself its round seal as its icon whenever the seal is not really in place, forge_icon_668.py). The owner's
words (25 December 2026): "I really like the new previews for all the apps' introduction door. Please build them into Carpe Diem,
the Forge and Inkwell", and "The Forge and Clavis's apps logos are still shrunken and have the white greyish sqaure around them
on my mac's desktop and dock, please remove it".
What it does, each change found exactly once or the pass stops:
  1. the build stamp: 668, 9t00 (the stamps ran 9s61 to 9s99);
  2. the door: door_v3/door.py's edits to the page and its blocks, put before the page's last </body>, as the approved preview
     (forge_preview3.html) was made;
  3. the loading bar's map of the page's scripts made again (as pass 643);
  4. the full page: the apps it carries, as 667 carried them (each checked against the size and fingerprint the 667 page
     names), and its own new lean page.

usage:
  forge668.py THE_FORGE_667.html OUT_DIR
THE_FORGE_667.html is the 667 page as released (forge-windows, branch claude/tender-fermat-3f415n, the_forge.html)."""
import base64, gzip, hashlib, json, os, re, sys

STAMP, PASS, DATE = "9t00", "668", "2026-12-25"
PREV_STAMP, PREV_PASS, PREV_DATE = "9s99", "667", "2026-12-24"
LAST = "The fire is banked, and your work will keep."      # the Forge's own last words, as its "stay"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 667 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 667 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 667 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 667 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 667 page")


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

# the owner's apps this build is made with, by their fingerprints: the same apps as 667, so already named
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 667 page carries is not among the owner's apps it names")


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


# 2. THE DOOR (door_v3, approved on 25 December 2026), put in as its preview was made
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "door_v3"))
import door
s, door_blocks = door.cd_blocks("forge", s)
k = s.rfind("</body>")
if k < 0 or s[k + 7:].strip() not in ("</html>", ""):
    raise SystemExit("the page's own </body> was not found at its end")
s = s[:k] + door_blocks + s[k:]

# 3. THE LOADING BAR'S MAP
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())

# 4. THE FULL PAGE: the apps it carries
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
