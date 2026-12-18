"""Pass 662 of the Forge: the 661 page with the Thoughts panel as Ingenium 8.57 has it (Open the Inbox stands up from its card).

The owner's words (17 December 2026): "The "Open the inbox" button from the Thoughts popup panel is way too flat on all of my
apps (Ingenium, Carpe Diem, and so forth). I want you to fix that". The Forge 661 carried an older copy of the shared panel
(the one Ingenium had before its 6.52 build, its comments taken out): its first key on the reminder card, Open the Inbox,
lay flat on the card by Night. Ingenium 8.57's panel (source/build/thoughts/thought_cloud.html) gives that key a lip beneath
it by Day and by Night (--tc-acc-lip), raises it under the pointer and presses it down when pressed, and keeps it still when
motion is held still. Its interface is the same as the 661 copy's (the same options read from the host, the same methods
returned), so the Forge's wiring is unchanged.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 662, 9s94;
  2. the shared panel: the 661 copy's two blocks (tc-css and the script after it) give way to Ingenium 8.57's, whole;
  3. the loading bar's map of the page's scripts made again (as pass 643);
  4. the full page: the apps it carries, as 661 carried them (each checked against the size and fingerprint the 661 page
     names), and its own new lean page.
Everything else is 661's.

usage:
  forge662.py THE_FORGE_661.html OUT_DIR THOUGHT_CLOUD.html
THE_FORGE_661.html is the 661 page as released (Forge-windows, branch claude/tender-fermat-3f415n); THOUGHT_CLOUD.html is
Ingenium 8.57's source/build/thoughts/thought_cloud.html."""
import base64, gzip, hashlib, json, os, re, sys

STAMP, PASS, DATE = "9s94", "662", "2026-12-18"
PREV_STAMP, PREV_PASS, PREV_DATE = "9s93", "661", "2026-12-09"
if len(sys.argv) != 4:
    sys.exit(__doc__)
src, out_dir, tc_path = sys.argv[1:4]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 661 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 661 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 661 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 661 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 661 page")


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

# 2. THE SHARED PANEL, AS INGENIUM 8.57 HAS IT
tc = open(tc_path, encoding="utf-8").read().strip()
if not (tc.startswith('<style id="tc-css">') and tc.endswith("</script>") and tc.count("<script>") == 1
        and "--tc-acc-lip" in tc and "window.ThoughtCloud={create:create" in tc):
    raise SystemExit("thought_cloud.html is not Ingenium 8.57's two blocks")
if s.count('<style id="tc-css">') != 1:
    raise SystemExit("the panel's style was not found once")
a = s.index('<style id="tc-css">')
e = s.index("</style>", a) + len("</style>")
if s[e:e + 9] != "\n<script>":
    raise SystemExit("the panel's script does not follow its style")
z = s.index("</script>", e) + len("</script>")
old = s[a:z]
if "window.ThoughtCloud={create:create" not in old or "--tc-acc-lip" in old:
    raise SystemExit("the 661 page does not carry the older panel")


def face(x):
    """what the host may give the panel, and what the panel gives back"""
    i = x.rfind("api={")
    return (sorted(set(re.findall(r"\bH\.([A-Za-z_]\w*)", x))),
            sorted(set(re.findall(r"(?:^|[{,\s])([A-Za-z_$][\w$]*):(?=function|[A-Za-z_$])", x[i:x.find("return api;", i)]))))


if face(old) != face(tc):
    raise SystemExit("Ingenium 8.57's panel does not have the 661 copy's interface")
s = s[:a] + tc + s[z:]
if s.count("--tc-acc-lip") != tc.count("--tc-acc-lip"):
    raise SystemExit("the lip is named elsewhere in the page")

# the owner's apps this build is made with, by their fingerprints: the same apps as 661, so already named
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 661 page carries is not among the owner's apps it names")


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
