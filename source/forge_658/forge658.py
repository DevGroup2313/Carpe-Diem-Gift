"""Pass 658 of the Forge: the 657 page with its side bar flat at rest, as Ingenium's and Phaistos's, and the dove on its
Quiet Screen key.

The owner's words (3 December 2026): "Please also remove all of the raised popped out 3D button at rest look from Carpe Diem
and the Forge's side navigation bars to match Ingenium's and Phaistos displays better." and "I want the dove emoji to
replace the leaf emoji for the Quiet Screen button on the side emoji buttons".

Read in the 657 page itself (each rule that matches a side bar key, by day, by night, in Folio and in Folio by night): by
day the keys were flat at rest; by night each was a raised dark key (cd-chunk4-fixes, then the Forge's own identity layer,
cd-9s58-identity, with --fk-key), and in Folio a raised paper key (cd-chunk4-fixes and cd-9s58-folio, whose rule carries an
id's weight). Ingenium 8.30 and Phaistos draw their side bar as flat rows in every theme: at rest the word alone, under the
pointer a soft tint of the accent and a lift of one pixel with no shadow, the chosen row in the accent's colour and weight.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 658, 9s90;
  2. the side bar's keys flat at rest in every look, a soft tint and one pixel up under the pointer, settled when
     pressed, still under Minimal motion (rules with two ids' weight, over cd-9s58-identity and cd-9s58-folio). The apps'
     keys at the foot of the bar (Tabula, Abacus and the others) stay raised, as Ingenium's do;
  3. the dove for the leaf on the Quiet Screen key, on its "Quiet screen" and "I need quiet" keys and in the Guide's entry
     for it, and the dove's flat picture beside the others (Ingenium's own picture), where the side keys are pictures;
  4. the loading bar's map of the page's scripts made again (as pass 643);
  5. the full page: the apps it carries, as 657 carried them (Ingenium 6.8.12, Carpe Diem 1058, Inkwell 7.52, each checked
     against the size and fingerprint the 657 page names), and its own new lean page.
Everything else is 657's.

usage:
  forge658.py THE_FORGE_657.html OUT_DIR
THE_FORGE_657.html is the 657 page as released (Forge-windows, branch claude/festive-einstein-sjyhuk)."""
import base64, gzip, hashlib, json, os, re, sys

STAMP, PASS, DATE = "9s90", "658", "2026-12-03"
PREV_STAMP, PREV_PASS, PREV_DATE = "9s89", "657", "2026-11-28"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 657 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 657 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 657 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 657 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 657 page")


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

# 2. THE SIDE BAR FLAT AT REST
K = 'html body%s:not(#fnf58a):not(#fnf58b) .nav-bar .nav-inner .nav-btn.nav-btn:not(.forge-apps-key):not(.rail-stone)'
NAV = ("<style id=\"forge-658-navflat\">\n"
       "/* 658 · the side bar's keys lie flat at rest, as Ingenium's and Phaistos's rows do (her words, 3 December 2026) */\n"
       + K % "" + "{box-shadow:none !important;background:transparent !important;background-image:none !important;transform:none !important;"
       "transition:transform .14s cubic-bezier(.34,1.35,.64,1),background-color .14s ease,color .14s ease !important}\n"
       + K % "" + ":hover{background:rgba(23,87,122,.07) !important;background-image:none !important;box-shadow:none !important;transform:translateY(-1px) !important}\n"
       + K % '[data-theme="night"]' + ":hover{background:rgba(79,156,200,.08) !important}\n"
       + K % ".mode-folio" + ":hover{background:rgba(168,139,89,.09) !important}\n"
       + K % "" + ":active{transform:translateY(0) scale(.985) !important;box-shadow:none !important;transition-duration:.05s !important}\n"
       "@media (max-width:980px){\n"
       + K % ".nav-side" + ".active{background:rgba(23,87,122,.12) !important}\n"
       + K % '.nav-side[data-theme="night"]' + ".active{background:rgba(79,156,200,.14) !important}\n"
       + K % ".mode-folio.nav-side" + ".active{background:rgba(168,139,89,.16) !important}\n}\n"
       + K % '[data-motion="minimal"]' + "," + K % '[data-motion="minimal"]' + ":hover," + K % '[data-motion="minimal"]' + ":active{transform:none !important;transition:none !important}\n"
       "@media (prefers-reduced-motion:reduce){" + K % "" + ":hover," + K % "" + ":active{transform:none !important}}\n"
       "</style>\n")
if 'id="forge-658-navflat"' in s:
    raise SystemExit("the 658 rules are already in the page")

# 3. THE DOVE
LEAF, DOVE, DOVE_BARE = "\U0001F33F", "\U0001F54A️", "\U0001F54A"
rep('<span class="forge-quiet-glyph" aria-hidden="true">' + LEAF + '</span>', '<span class="forge-quiet-glyph" aria-hidden="true">' + DOVE + '</span>')
rep('way("' + LEAF + ' Quiet screen","forge-quiet-way")', 'way("' + DOVE + ' Quiet screen","forge-quiet-way")')
rep('way("' + LEAF + ' I need quiet","forge-quiet-low")', 'way("' + DOVE + ' I need quiet","forge-quiet-low")')
rep('{t:"' + LEAF + ' The quiet screen",', '{t:"' + DOVE + ' The quiet screen",')
DOVE_PIC = open(os.path.join(HERE, "dove_picture.txt"), encoding="ascii").read().strip()
if not DOVE_PIC.startswith("data:image/svg+xml;base64,") or hashlib.sha256(DOVE_PIC.encode()).hexdigest() != "9994fa3f2ad0ee01e069800a397bd790943130f44636918864ee76de929e2091":
    raise SystemExit("dove_picture.txt: not the dove's picture that Ingenium 8.30 and Phaistos carry")
key = '"' + LEAF + '": "data:image/svg+xml;base64,'
if s.count(key) != 1 or ('"' + DOVE_BARE + '": "') in s:
    raise SystemExit("the leaf's flat picture was not found once (or the dove's is there)")
i = s.find(key)
j = s.find('"', i + len(key))
s = s[:j + 1] + ', "' + DOVE_BARE + '": "' + DOVE_PIC + '"' + s[j + 1:]

k = s.rfind("</body>")
s = s[:k] + NAV + s[k:]

# the owner's apps this build is made with, by their fingerprints: the same apps as 657, so already named
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 657 page carries is not among the owner's apps it names")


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
