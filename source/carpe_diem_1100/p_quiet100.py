"""1100 · the Quiet Screen 4.5 in Carpe Diem, as Ingenium, Phaistos and Clavis carry it.

The owner's words (17 and 18 December 2026): "finally committing and pushing the Haitian 3D landscapes for the Quiet Screen
pages of all of my apps"; "I would like to see another object instead of the lantern in the middle of the water, I even want
to see it without anything in the middle as well on the Quiet Screen page"; and, of the previews, "I approve of the previews,
please commit and push it everywhere". Carpe Diem 1099 carried version 4.0 (pass 1098). Version 4.5
(source/quiet_screen_v3/quiet_screen.html, the same file as Ingenium's thoughts/quiet_screen.html of 18 December 2026) brings:

* 4.4: the sky moves (the northern lights rise and fall and their rays shimmer; by day the clouds drift and change their
  shape); the six falls of the elven valley are filmed water (a film by David Nind, public domain); the day's birds are gulls
  drawn from a real gull model ("Seagull" by Dayvable, CC BY 4.0); a land may sway in the wind.
* 4.5: the Citadelle, on the real ground of its mountain in the north of Haiti, by Day and by Night, its forest moving in the
  wind; and in the panel, a new part, Water, for what floats in the middle: the lantern, a water lily, a glass float, a paper
  boat, or nothing. Without the lantern a ring spreads over the water at each breath out, and the breathing words follow it.

The module replaces version 4.0 whole: its two blocks (qsc-css, qsc-js) give way to version 4.5's two and its three blocks of
pictures (qsc-bird-data, qsc-falls-data, qsc-ob-data). The wiring (cd-1062-quiet) keeps its side key, its hooks and Carpe
Diem's colours; its list of cities is written again (ten, Alexandria still the first) and the Water part's words, with the
ring's breathing words and Carpe Diem's own last words, are added to its English and French lists (places.py: _MID and
words("carpe")). The nine cities' blocks give way to the ten."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
sys.path.insert(0, QS3)
import places as PL
LAND_DIR = None             # set by cd1100.py: the cities as Ingenium carries them (thoughts/quiet_v3/lands)


def module():
    """the module as the page carries it: its style block, its script block and its three blocks of pictures (version 4.5)"""
    m = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
    # 4.4 and 4.5 close each block of pictures with a note of its name (<!-- /qsc-falls-data -->), so the file ends with one
    if not (m.startswith('<style id="qsc-css">') and re.sub(r"(\s*<!--[^>]*-->)+$", "", m).endswith("</script>")
            and m.count('<script id="qsc-js">') == 1):
        raise SystemExit("p_quiet100: quiet_screen.html is not the blocks expected")
    for need in ("v:3,rev:3", "qsc-ctl", 'id="qsc-bird-data"', 'id="qsc-falls-data"', 'id="qsc-ob-data"', "breatheNone"):
        if need not in m:
            raise SystemExit("p_quiet100: quiet_screen.html is not version 4.5 (%s is missing)" % need)
    return m


def apply(p, full):
    # the module: version 4.0's two blocks give way to version 4.5's blocks
    a, a1 = p.block("qsc-css")
    b0, b = p.block("qsc-js")
    if p.s[a1:b0].strip():
        raise SystemExit("p_quiet100: something stands between the module's two blocks")
    old = p.s[a:b]
    if "v:3,rev:3" not in old or "qsc-ctl" not in old or "function hourLight" not in old:
        raise SystemExit("p_quiet100: the page does not carry version 4.0")
    if 'id="qsc-ob-data"' in p.s or 'id="qsc-bird-data"' in p.s:
        raise SystemExit("p_quiet100: the page carries version 4.4 or 4.5 already")
    p.s = p.s[:a] + module() + p.s[b:]
    # the wiring: the list of cities written again (ten, each with its line by day), and the Water part's words
    a, b = p.block("cd-1062-quiet")
    w = p.s[a:b]
    i = w.find("  /* the cities for the far shore (Quiet Screen 3.1")
    j = w.find("  function seen(n)")
    if i < 0 or j < i:
        raise SystemExit("p_quiet100: the wiring's list of cities was not where expected")
    if not LAND_DIR:
        raise SystemExit("p_quiet100: no cities given")
    w = w[:i] + PL.js("cd-quiet", land_dir=LAND_DIR) + w[j:]
    mark = "  var W = QuietScreen.words;"
    if w.count(mark) != 1 or w.count("var EN = {") != 1 or w.count("var FR = {") != 1 or "1098: the Quiet Screen 4.0" not in w:
        raise SystemExit("p_quiet100: the wiring's word lists were not where expected")
    cw = PL.words("carpe")
    en, fr = (dict(PL._MID[k], breatheNone=cw[k]["breatheNone"]) for k in ("en", "fr"))
    if not en["breatheNone"].endswith("The day will wait for you.") or not fr["breatheNone"].endswith("La journée vous attendra."):
        raise SystemExit("p_quiet100: the ring's breathing words do not end with Carpe Diem's own last words")
    en, fr = (json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in (en, fr))
    add = ("  /* 1100: the Quiet Screen 4.5's Water part (what floats in the middle: the lantern, a water lily, a glass float, a paper\n"
           "     boat or nothing), each choice's press line, and the breathing words that follow the ring when the lantern is not there */\n"
           "  (function (a, b) { var k; for (k in a) EN[k] = a[k]; for (k in b) FR[k] = b[k]; })(" + en + ",\n    " + fr + ");\n")
    w = w.replace(mark, add + mark, 1)
    p.s = p.s[:a] + w + p.s[b:]
    # the cities' blocks: the nine give way to the ten, after the wiring as before
    ids = re.findall(r'<script[^>]*\sid="cd-quiet-place-([a-z]+)"', p.s)
    if len(ids) != 9:
        raise SystemExit("p_quiet100: %d city blocks found, 9 expected" % len(ids))
    for pid in ids:
        a, b = p.block("cd-quiet-place-" + pid)
        if p.s[a - 1:a] == "\n":
            a -= 1
        p.s = p.s[:a] + p.s[b:]
    ready = [x["id"] for x in PL.ready(LAND_DIR)]
    if len(ready) != 10 or ready[0] != "alexandria" or "citadelle" not in ready:
        raise SystemExit("p_quiet100: %d cities ready (%s), ten expected with Alexandria first and the Citadelle among them"
                         % (len(ready), ", ".join(ready)))
    a, b = p.block("cd-1062-quiet")
    p.s = p.s[:b] + "\n" + PL.blocks("cd-quiet", LAND_DIR) + p.s[b:]
    if p.s.count('id="cd-quiet-place-') != 10:
        raise SystemExit("p_quiet100: the ten cities' blocks are not all there")
