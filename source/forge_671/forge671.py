"""Pass 671 of the Forge: the 669 page with the Quiet Screen 5.0, as Ingenium 8.92, Phaistos 3.86, Clavis 212 and Carpe Diem 1116 carry
it. The owner's words (26 December 2026): "The waterfalls are all still weirdly placed and also look really fake." Of the previews:
"Release all four". Pass 670 is kept for the doors' work in progress in another session (source/door_v3_1115), not in this pass.
What it does, each change found exactly once or the pass stops:
  1. the build stamp: 671, 9t03;
  2. the shared module, version 5.0 (source/quiet_screen_v3/quiet_screen.html, Ingenium's thoughts/quiet_screen.html for 8.92): the falls
     of the elven valley and of Velaris are real, filmed water, each where such a fall would stand, and the film carried since 4.4 is
     gone; four quiet scenes (the Moonlit lake, the Moon in mist, Dusk, the Lantern) on one lake; Velaris's starlit sky and moon; a
     truer mirror in every place. It replaces 4.10 from its style block (qsc-css) to the note that closed its last block
     (<!-- /qsc-falls-data -->); the flowers and boats stay as 4.10 carried them;
  3. the wiring (forge-quiet-644-js): its list of places written again (fourteen: the ten cities, then the four scenes, in English, the
     Forge's language); the screen's own English words name the scenes (the list's heading, the place key's name, what it does);
  4. the places' blocks: eleven, the ten cities and the lake (the elven valley's and Velaris's made anew);
  5. the library takes the places' blocks of the Forge's own copy from the page itself (biHost): with the lands of 5.0, the full page
     would pass GitHub's limit for one file (106,808,285 bytes), because its own copy carried every land a second time. That copy is
     the same build as the page, so its eleven places' blocks are left empty in it (data-from-host), named in its record (host), and
     put back from the page when the library keeps it; its size and fingerprint are those of the whole lean page, checked after;
  6. the loading bar's map of the page's scripts made again (as pass 643);
  7. the full page: the apps it carries, as 669 carried them (each checked against the size and fingerprint the 669 page names),
     and its own new lean page.

usage:
  forge671.py THE_FORGE_669.html OUT_DIR
THE_FORGE_669.html is the 669 page as released (Forge-windows, branch claude/tender-fermat-3f415n, the_forge.html)."""
import base64, gzip, hashlib, io, json, os, re, sys

STAMP, PASS, DATE = "9t03", "671", "2026-12-26"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t01", "669", "2026-12-25"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 669 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 668 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 669 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 669 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 669 page")


def rep(a, b, count=1):
    global s
    n = s.count(a)
    if n != count:
        raise SystemExit("expected %d, found %d: %r" % (count, n, a[:120]))
    s = s.replace(a, b)


# 1. THE BUILD STAMP
rep('window.CD_BUILD={date:"%s",pass:"%s",stamp:"%s"};' % (PREV_DATE, PREV_PASS, PREV_STAMP),
    'window.CD_BUILD={date:"%s",pass:"%s",stamp:"%s"};' % (DATE, PASS, STAMP))
rep('<span class="build">Build %s · %s</span>' % (PREV_PASS, PREV_STAMP), '<span class="build">Build %s · %s</span>' % (PASS, STAMP), 2)
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 669 page carries is not among the owner's apps it names")

# 2. THE SHARED MODULE, VERSION 5.0
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
sys.path.insert(0, QS3)
import places as PL
LANDS = os.environ.get("INGENIUM_LANDS") or "/home/user/Ingenium-Mac-Mini/source/build/thoughts/quiet_v3/lands"
OLD_END = "<!-- /qsc-falls-data -->"
NEW_END = '<script type="application/json" id="qsc-ob3-data">{}</script>'
CITIES = ["alexandria", "thebes", "babylon", "tenochtitlan", "minoan", "angkor", "citadelle", "vale", "isle", "city"]
SCENES = ["moonlake", "mistlake", "dusklake", "lanternlake"]
mod = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
if not (mod.startswith('<style id="qsc-css">') and mod.endswith(NEW_END) and mod.count('<script id="qsc-js">') == 1):
    raise SystemExit("quiet_screen.html is not the blocks expected")
for need in ('id="ing-scene-qsc-flowers"', '"mship4":', 'id="qsc-moon-data"', "placesS", "qsc-land", "LD.img.cut"):
    if need not in mod:
        raise SystemExit("quiet_screen.html is not version 5.0 (%s is missing)" % need)
if 'id="qsc-falls-data"' in mod:
    raise SystemExit("quiet_screen.html still carries the film of 4.4")
a = s.find('<style id="qsc-css">')
if a < 0 or s.count('<style id="qsc-css">') != 1:
    raise SystemExit("the module's style block was not found once")
b = s.find(OLD_END, a)
if b < 0:
    raise SystemExit("the end of the module's last block (version 4.10) was not found")
b += len(OLD_END)
old = s[a:b]
if 'id="qsc-falls-data"' not in old or '"mship4":' not in old:
    raise SystemExit("the 669 page does not carry version 4.10")
s = s[:a] + mod + s[b:]


def block(bid):
    ms = list(re.finditer(r'<(script|style)\b[^>]*\sid="%s"[^>]*>' % re.escape(bid), s))
    if len(ms) != 1:
        raise SystemExit("block %s found %d times" % (bid, len(ms)))
    m = ms[0]
    end = s.find("</%s>" % m.group(1), m.end())
    return m.start(), end + len("</%s>" % m.group(1))


# 3. THE WIRING: the list of places written again
w0, w1 = block("forge-quiet-644-js")
w = s[w0:w1]
i = w.find("  /* the cities for the far shore (Quiet Screen 3.1")
j = w.find("\nvar QS=QuietScreen.create(")
if i < 0 or j < i or "function places() { var f = false;" not in w[i:j]:
    raise SystemExit("the wiring's list of places was not where expected")
w = w[:i] + PL.js("forge-quiet", "false", LANDS) + w[j:]
s = s[:w0] + w + s[w1:]

# 4. THE PLACES' BLOCKS: the ten written again, and the lake
ids = re.findall(r'<script[^>]*\sid="forge-quiet-place-([a-z]+)"', s)
if sorted(ids) != sorted(CITIES):
    raise SystemExit("the blocks found are %s, not the ten cities" % ids)
for pid in ids:
    a, b = block("forge-quiet-place-" + pid)
    if s[a - 1:a] == "\n":
        a -= 1
    s = s[:a] + s[b:]
ready = [x["id"] for x in PL.ready(LANDS)]
if ready != CITIES + SCENES:
    raise SystemExit("the places ready are %s, not the ten cities and the four scenes" % ", ".join(ready))
w0, w1 = block("forge-quiet-644-js")
s = s[:w1] + "\n" + PL.blocks("forge-quiet", LANDS) + s[w1:]
got = re.findall(r'<script[^>]*\sid="forge-quiet-place-([a-z]+)"', s)
if sorted(got) != sorted(CITIES + ["lake"]):
    raise SystemExit("the places' blocks written are %s" % got)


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


# 5. THE LIBRARY PUTS BACK THE OWN COPY'S PLACES FROM THE PAGE ITSELF
rep("""  return new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer().then(function(b){ return new Uint8Array(b); }, function(e){ throw err('broken',x.key,e); }); }""",
    """  return new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer().then(function(b){ return biHost(x, new Uint8Array(b)); }, function(e){ throw err('broken',x.key,e); }); }
/* 671: the Forge's own copy leaves its places' blocks empty (data-from-host), and they are put back here from this very page, the same
   build: the full page would pass GitHub's limit for one file with every land in it twice. The copy's size and fingerprint, checked
   next, are those of the whole page */
function biHost(x, u){ if(!x || !x.host || !x.host.length) return u; var t=new TextDecoder().decode(u);
  x.host.forEach(function(id){ var h=el(id), a='<script type="application/json" id="'+id+'" data-from-host="1"><\\/script>';
    if(h && t.indexOf(a)>=0) t=t.replace(a, function(){ return '<script type="application/json" id="'+id+'">'+h.textContent+'<\\/script>'; }); });
  return new TextEncoder().encode(t); }""")


# 6. THE LOADING BAR'S MAP
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())

# 7. THE FULL PAGE: the apps it carries
blocks_out, metas = [], []


def carry(meta, raw, block_id, self_copy=False, stored=None, host=None):
    b = raw.encode("utf-8")
    z = bytearray(gzip.compress((stored if stored is not None else raw).encode("utf-8"), 9, mtime=0))
    meta = dict(meta, id=block_id, size=len(b), sha256=hashlib.sha256(b).hexdigest(), gz=len(z))
    if self_copy:
        meta["self"] = True
    if host:
        meta["host"] = host
    metas.append(meta)
    blocks_out.append('<script type="forge/b64" id="%s">%s</script>' % (block_id, base64.b64encode(bytes(z)).decode("ascii")))


keep = lambda mt: {k: mt[k] for k in ("key", "title", "version", "build", "date", "name")}
carry(keep(ing_m), ing_t, "forge-bi-ingenium")
carry(keep(cd_m), cd_t, "forge-bi-cd")
carry(keep(ink_m), ink_t, "forge-bi-inkwell")
# the own copy without its places' blocks, which the library puts back from the page (5. above); each is put back exactly, or the copy
# would not be its own fingerprint, and this pass checks that before writing anything
HOST = re.findall(r'<script type="application/json" id="(forge-quiet-place-[a-z]+)">', lean)
if sorted(HOST) != sorted("forge-quiet-place-" + x for x in CITIES + ["lake"]):
    raise SystemExit("the places' blocks of the lean page are %s" % HOST)
bare = lean
for hid in HOST:
    bare, n = re.subn(r'<script type="application/json" id="%s">[^<]*</script>' % re.escape(hid), '<script type="application/json" id="%s" data-from-host="1"></script>' % hid, bare)
    if n != 1:
        raise SystemExit(hid + ": not found once in the lean page")
back = bare
for hid in HOST:
    txt = re.search(r'<script type="application/json" id="%s">([^<]*)</script>' % re.escape(hid), lean).group(1)
    back = back.replace('<script type="application/json" id="%s" data-from-host="1"></script>' % hid, '<script type="application/json" id="%s">%s</script>' % (hid, txt), 1)
if back != lean:
    raise SystemExit("the own copy would not be made whole again exactly")
carry({"key": "forge", "title": "The Forge", "version": PASS, "build": STAMP, "date": DATE, "name": "the_forge.html"}, lean, "forge-bi-self", True, stored=bare, host=HOST)
sig = hashlib.sha256((STAMP + "|" + "|".join(x["sha256"] for x in metas)).encode()).hexdigest()[:24]
meta_block = '<script type="application/json" id="forge-bi-meta">%s</script>' % json.dumps(
    {"format": "forge-builtin", "stamp": STAMP, "sig": sig, "apps": metas}, separators=(",", ":")).replace("</", "<\\/")
k = lean.rfind("</body>")
full = boot_map(lean[:k] + "\n<!-- PASS " + PASS + " · the apps the Forge carries (lean copies), and its own page -->\n" + meta_block + "\n" + "\n".join(blocks_out) + "\n" + lean[k:])
open(os.path.join(out_dir, "the_forge.html"), "w", encoding="utf-8").write(full)
print("full", len(full.encode("utf-8")), hashlib.sha256(full.encode("utf-8")).hexdigest())
for x in metas:
    print("  carries", x["title"], x["version"], x["size"], "bytes,", x["gz"], "compressed")
