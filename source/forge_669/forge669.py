"""Pass 669 of the Forge: the 668 page with the Guidebook and About redesigned in the door's language (panels.css and panels.js,
beside this script), and the anvil without the square shadow behind it, its build at 669. The owner's words (25 December 2026):
"I also really dislike the way the Forge's Guidebook panel and About panel looks, please redesign them so that they look much
better and more fitting to the app." (the preview approved the same day: "I approve of all of the previews, please build them
into the app"), and "Please remove the square box shadow that is on the Forge's logo and please make sure that it kept its
animated and clickable feel and effect."
What it does, each change found exactly once or the pass stops:
  1. the build stamp: 669, 9t01;
  2. the Guidebook's tour key is put in when the Guidebook opens (panels.js), no longer by a timer every 1.2 seconds for as
     long as the page is open;
  3. the door's two anvil pictures replaced by those anvil_shadow.py wrote into door_v3/pack.json: the floor's grey square
     taken away, a soft shadow kept under the feet and the hammer's head; the door's press, flare and sparks are kept, and
     now stay still when the Forge's own Motion setting is Reduced (they asked Carpe Diem's setting before);
     the door's words no longer climb over its Display, Guide and About keys when they run longer (in French), and the
     keys' row stays above everything else; and its first key says "Ouvrir l’Éditeur" in French, as "Open the Editor" in English;
  4. the two panels' look and their small script, put before the page's last </body>; the door's anvil at their head, made
     smaller (300 pixels wide) from the same pictures, and answering a press as on the door (it gives a little, the bar
     flares, sparks fly; still while motion is reduced); the Guidebook's tour key in the app's language (it was English only);
  5. the loading bar's map of the page's scripts made again (as pass 643);
  6. the full page: the apps it carries, as 668 carried them (each checked against the size and fingerprint the 668 page
     names), and its own new lean page.

usage:
  forge669.py THE_FORGE_668.html OUT_DIR
THE_FORGE_668.html is the 668 page as released (Forge-windows, branch claude/tender-fermat-3f415n, the_forge.html)."""
import base64, gzip, hashlib, io, json, os, re, sys

STAMP, PASS, DATE = "9t01", "669", "2026-12-25"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t00", "668", "2026-12-25"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 668 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 668 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 668 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 668 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 668 page")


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
        raise SystemExit("an app the 668 page carries is not among the owner's apps it names")

# 2. THE TOUR KEY, PUT IN WHEN THE GUIDEBOOK OPENS
rep("placeTourButton(); setInterval(placeTourButton, 1200);",
    "placeTourButton(); window.__forgePlaceTour = placeTourButton;   /* 669: put in as the Guidebook opens (panels.js), no longer every 1.2 s */")

# 3. THE DOOR'S ANVIL WITHOUT ITS SQUARE SHADOW (anvil_shadow.py wrote the two pictures again into door_v3/pack.json;
#    the 668 page holds the pictures of the 668 sources, commit 49040a04, once each)
from PIL import Image
import subprocess
pack = json.load(open(os.path.join(os.path.dirname(HERE), "door_v3", "pack.json")))
old_pack = json.loads(subprocess.check_output(["git", "-C", os.path.dirname(os.path.dirname(HERE)), "show", "49040a04:source/door_v3/pack.json"]))
for key in ("forge_day", "forge_night"):
    if old_pack["forge"]["img"][key] == pack["forge"]["img"][key]:
        raise SystemExit("door_v3/pack.json: the anvil's %s is still the 668 picture (run anvil_shadow.py first)" % key)
    rep(old_pack["forge"]["img"][key], pack["forge"]["img"][key])

# the door's anvil stays still when the Forge's Motion setting is Reduced (or System, with the system's reduce motion on):
# the door asked Carpe Diem's setting, which the Forge does not use, so its sparks flew whatever the Forge's setting said
rep("""  function still() {
    try {
      var m = (W.state && W.state.motion) || (D.body && D.body.getAttribute('data-motion')) || '';""",
    """  function still() {
    try {
      var fg = D.body && D.body.getAttribute('data-fg-motion');   /* the Forge's own Motion setting, already resolved against the system's (669) */
      if (fg) return fg === 'reduced';
      var m = (W.state && W.state.motion) || (D.body && D.body.getAttribute('data-motion')) || '';""")

# the door's words never climb over its Display, Guide and About keys: in French the right column ran taller than the
# screen's middle row and, centred in it, rose over the keys' row and took their presses (door_v3/door_base.css has the same)
rep('grid-template-rows:auto minmax(0,1fr) auto !important;',
    'grid-template-rows:auto minmax(auto,1fr) auto !important;   /* the middle row grows with its words (French runs longer) and the door scrolls, never over the keys (669) */')
rep('.cdx-top{ grid-area:top; display:flex !important; justify-content:space-between !important; align-items:center !important; padding:2px 0 0 !important; }',
    '.cdx-top{ grid-area:top; display:flex !important; justify-content:space-between !important; align-items:center !important; padding:2px 0 0 !important; position:relative; z-index:4; }')

# the door's first key in French says what it does, as in English ("Open the Editor"): it said "Aller à l’Accueil", Carpe Diem's words
rep('body.appendChild(mk(fr ? "Aller \\u00e0 l\\u2019Accueil" : "Open the Editor", fr ? "Les fichiers vous attendent" : "Your files are waiting", true, cdCloseDoor));',
    'body.appendChild(mk(fr ? "Ouvrir l\\u2019\\u00c9diteur" : "Open the Editor", fr ? "Les fichiers vous attendent" : "Your files are waiting", true, cdCloseDoor));')

# 4. THE TWO PANELS


def small(key):
    im = Image.open(io.BytesIO(base64.b64decode(pack["forge"]["img"][key]))).convert("RGBA")
    im = im.resize((300, round(300 * im.height / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86, method=6)
    return base64.b64encode(b.getvalue()).decode("ascii")


css = open(os.path.join(HERE, "panels.css"), encoding="utf-8").read()
strong = ":not(#fp-a):not(#fp-b):not(#fp-c)"
for tok, sel in (("@NPB@", 'html body[data-theme="night"] :is(#forgeGuideBack,#forgeAboutBack)'), ("@PB@", "html body :is(#forgeGuideBack,#forgeAboutBack)"),
                 ("@GB@", "html body #forgeGuideBack"), ("@AB@", "html body #forgeAboutBack")):
    css = css.replace(tok, sel + strong)
if re.search(r"@N?[PGA]B@", css):
    raise SystemExit("panels.css: a word of the form @..@ was left unfilled")
css = css.replace("{{anvil_day}}", small("forge_day")).replace("{{anvil_night}}", small("forge_night"))
sx, sy = pack["forge"]["spark"]
css = css.replace("left:@SX@; top:@SY@;", "left:%.2f%%; top:%.2f%%;" % (sx * 100, sy * 100))
js = open(os.path.join(HERE, "panels.js"), encoding="utf-8").read().replace("{{spark}}", json.dumps([sx, sy]))
if "{{" in css or "{{" in js or "@SX@" in css:
    raise SystemExit("panels: a place to fill was left empty")
for t in (css, js):
    if "</style" in t.lower() or "</script" in t.lower():
        raise SystemExit("a closing tag inside the panels' blocks")
blocks = '<style id="forge-669-panels-css">\n' + css + '</style>\n<script id="forge-669-panels">\n' + js + '</script>\n'
k = s.rfind("</body>")
if k < 0 or s[k + 7:].strip() not in ("</html>", ""):
    raise SystemExit("the page's own </body> was not found at its end")
s = s[:k] + blocks + s[k:]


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
