"""1096 · the Quiet Screen, version 3, in Carpe Diem.

Carpe Diem carried the shared Quiet Screen of version 2 (pass 1062: a breathing circle on a still page). Version 3
(source/quiet_screen_v3) is a scene drawn by the graphics chip: a paper lantern afloat on dark water, its light breathing
(in for four seconds, out for six), under the elven night, the same in every app that has the screen. On the far shore
stands a landscape rendered in 3D in Blender (source/quiet_screen_v3/blender): an imagined ancient city by night, its
lamps lit, mirrored in the water. The words, the one way back (the key or Esc) and the thoughts key are as before; a
"Soft sound" key is new (water, a soft chord that breathes with the light, now and then a harp; made in the browser, off
until it is turned on, the choice kept).

The module replaces version 2 whole, under the same block names (qsc-css and qsc-js). The app's wiring (pass 1062) keeps
its side key, its words, its hooks (Minimal motion and Calm hold the scene still; the thoughts panel; timed notes held
back while it is open; where focus goes back) and now hands the module Carpe Diem's colours for version 3 (palettes.js:
carpe, by night and at the blue hour), its night (elven) and its landscape. The landscape travels in the page as one block
(cd-quiet-land: four pictures as data: addresses and their measures), read only when the screen first opens; the module
draws it sharp over its band of the screen and lets the drawn shore give way to it. The sound key's words are given in
English and French."""
import base64, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
LAND_PREFIX = None          # set by cd1096.py: a land as blender/land_export.py writes it (PREFIX_land.jpg and the others)

ORDER = ["bg", "ink", "keyInk", "keyFace", "keyFace2", "keyEdge", "keyShade", "glow", "skyHi", "skyLo", "haze", "hill", "water",
         "light", "lightRim", "mist", "star", "auroraA", "auroraB", "city", "wisp"]


def module():
    """the module as the page carries it: its style block and its script block, nothing else"""
    m = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
    if not (m.startswith('<style id="qsc-css">') and m.endswith("</script>") and m.count('<script id="qsc-js">') == 1):
        raise SystemExit("p_quiet96: quiet_screen.html is not the two blocks expected")
    if "v:3" not in m:
        raise SystemExit("p_quiet96: quiet_screen.html is not version 3")
    return m


def carpe_look():
    """Carpe Diem's colours for version 3, as palettes.js gives them (carpe: night and day)"""
    pal = open(os.path.join(QS3, "palettes.js"), encoding="utf-8").read()
    m = re.search(r"\n  carpe: \{\n(.*?)\n  /\* The Forge", pal, re.S)
    if not m:
        raise SystemExit("p_quiet96: palettes.js has no carpe look")
    out = {}
    for when in ("night", "day"):
        a = re.search(when + r": qscLook\(\[(.*?)\]\)", m.group(1), re.S)
        if not a:
            raise SystemExit("p_quiet96: palettes.js: carpe has no %s" % when)
        vals = re.findall(r'"([^"]+)"', a.group(1))
        if len(vals) != len(ORDER):
            raise SystemExit("p_quiet96: carpe %s has %d colours, %d expected" % (when, len(vals), len(ORDER)))
        out[when] = dict(zip(ORDER, vals))
    return out


def land_block():
    """the landscape as one block of the page: its four pictures as data: addresses, and its measures"""
    pre = LAND_PREFIX
    if not pre:
        raise SystemExit("p_quiet96: no landscape given")

    def data(suffix, kind):
        return "data:%s;base64,%s" % (kind, base64.b64encode(open(pre + suffix, "rb").read()).decode("ascii"))
    meta = json.load(open(pre + ".json", encoding="utf-8"))
    for k in ("az", "el", "glow", "skyline", "size"):
        if k not in meta:
            raise SystemExit("p_quiet96: the landscape's measures have no %s" % k)
    L = dict(land=data("_land.jpg", "image/jpeg"), lights=data("_lights.jpg", "image/jpeg"), mask=data("_mask.png", "image/png"),
             glow=data("_glow.jpg", "image/jpeg"), meta=meta)
    js = json.dumps(L, separators=(",", ":"))
    if "</" in js:
        raise SystemExit("p_quiet96: the landscape's block would close itself")
    return '<script type="application/json" id="cd-quiet-land">' + js + "</script>"


def js_look(look):
    def one(d):
        return "{ " + ", ".join("%s: '%s'" % (k, d[k]) for k in ORDER) + " }"
    return "{\n    night: " + one(look["night"]) + ",\n    day: " + one(look["day"]) + " }"


def apply(p, full):
    # the module: version 2's two blocks give way to version 3's
    a, _ = p.block("qsc-css")
    b0, b = p.block("qsc-js")
    between = p.s[p.block("qsc-css")[1]:b0]
    if between.strip():
        raise SystemExit("p_quiet96: something stands between the module's two blocks")
    p.s = p.s[:a] + module() + p.s[b:]
    # the wiring: the sound key's words, Carpe Diem's colours for version 3, its night and its landscape
    a, b = p.block("cd-1062-quiet")
    w = p.s[a:b]

    def rep(old, new):
        nonlocal w
        if w.count(old) != 1:
            raise SystemExit("p_quiet96: the wiring: %r found %d times" % (old[:80], w.count(old)))
        w = w.replace(old, new)
    rep("back: 'I am ready to come back', thought: '💭 A thought came in' };",
        "back: 'I am ready to come back', thought: '💭 A thought came in', sound: '♪ Soft sound' };")
    rep("back: 'Revenir au bureau', thought: '💭 Une pensée est arrivée' };",
        "back: 'Revenir au bureau', thought: '💭 Une pensée est arrivée', sound: '♪ Son doux' };")
    i = w.find("  /* Carpe Diem's colours: cream by day with a gold and blue circle; a dim night blue by night */\n  var LOOK = {")
    j = w.find("  function seen(n)")
    if i < 0 or j < i:
        raise SystemExit("p_quiet96: the wiring's colours were not where expected")
    w = (w[:i] + "  /* Carpe Diem's colours for the Quiet Screen's scene (version 3): the elven night in its navy and gold; by day the\n"
         "     same night at the blue hour, Vesta's blue over a warm horizon */\n"
         "  var LOOK = " + js_look(carpe_look()) + ";\n"
         "  /* the landscape on the far shore (rendered in 3D), read from its block the first time the screen opens */\n"
         "  var LAND;\n"
         "  function land(world) { if (world !== 'elven') return null; if (LAND === undefined) { LAND = null; try { var n = $('cd-quiet-land'); if (n) LAND = JSON.parse(n.textContent); } catch (e) { LAND = null; } } return LAND; }\n"
         + w[j:])
    rep("var QS = QuietScreen.create({ id: 'cd-quiet', look: LOOK, night: night,",
        "var QS = QuietScreen.create({ id: 'cd-quiet', look: LOOK, world: 'elven', land: land, night: night,")
    # Vesta's page draws its parts again now and then (pass 1095), and the Now card's key was gone until the next round of
    # keep(), up to two seconds: now it comes back in the same frame
    rep("  setInterval(keep, 2000);\n",
        "  setInterval(keep, 2000);\n"
        "  /* the Now card is drawn again now and then: its key comes back at once, at most once a frame */\n"
        "  try { var pend = false; new MutationObserver(function () { if (pend) return; pend = true; requestAnimationFrame(function () { pend = false; try { way(); } catch (e) {} }); })"
        ".observe(document.body, { childList: true, subtree: true }); } catch (e) {}\n")
    p.s = p.s[:a] + w + p.s[b:]
    # the landscape's block, after the wiring
    if 'id="cd-quiet-land"' in p.s:
        raise SystemExit("p_quiet96: the page already has a landscape block")
    a, b = p.block("cd-1062-quiet")
    p.s = p.s[:b] + "\n" + land_block() + p.s[b:]
