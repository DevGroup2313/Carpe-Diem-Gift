"""1101 · the Quiet Screen 4.9 in Carpe Diem, as Ingenium 8.63, Phaistos 3.57 and Clavis 205 carry it.

The owner's words (20 and 21 December 2026): "The flowers still look fake and cartoonish"; "I want the same sound the rocks on the
water from the Vesta page makes for the flower in the water"; "I want the flower to sink a little under my finger when I press it
and spring back when I let go and I also want rings rippling on the water when I press it as well as a secondary effect"; "I hate
the white noise in the background"; and, of the previews, "I approve of the previews, please build them into the app and commit
and push them". Carpe Diem 1100 carried version 4.5 (pass 1100). Version 4.9 (source/quiet_screen_v3/quiet_screen.html, the same
file as Ingenium's thoughts/quiet_screen.html of 20 December 2026) brings:

* 4.6: a place may be visited (the screen's code only; no place carries its pictures yet, so no key shows).
* 4.7: real clouds, cut from a photographed sky, drifting with the wind chosen; a new choice, Weather (Fair, Showers, Rain); the
  trees of seven more places moving in the wind; the Citadelle seen from about a kilometre and a half.
* 4.8: a press on the floating thing answered as the stones on Vesta's water answer, with their own sounds (the thing sinks a
  little, rings spread, it springs back, then one of six further answers); the murmur of water under the music gone.
* 4.9: each place's own flower drawn from pictures made by following the light (Cycles): the pink lotus, the blue and the white
  water lilies, the red hibiscus, the red dahlia, the Madonna lily, the pomegranate blossom, the moonflower and the
  night-blooming cereus; by Night the same flower glows from within. The panel's Water part names each place's own things.

The module replaces version 4.5 whole: from its style block (qsc-css) to the end of its last block of pictures (the note
<!-- /qsc-falls-data -->), version 4.5's five blocks give way to version 4.9's eight (qsc-css, qsc-js, the birds, the floating
things of 4.5, the clouds, the flowers, the 4.8 models (none) and the falls). The wiring (cd-1062-quiet) keeps its side key, its
hooks and Carpe Diem's colours; its list of cities is written again (ten, Alexandria still the first), and the new words (the
Weather choice, the flowers' names, the place's own key and its press line) are added to its English and French lists. The ten
cities' blocks are written again (the Citadelle's new picture; the wind maps of seven more places)."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
sys.path.insert(0, QS3)
import places as PL
LAND_DIR = None             # set by cd1101.py: the cities as Ingenium carries them (thoughts/quiet_v3/lands)
END = "<!-- /qsc-falls-data -->"


def module():
    """the module as the page carries it: version 4.9's blocks, from its style block to the note that closes its last block"""
    m = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
    if not (m.startswith('<style id="qsc-css">') and m.endswith(END) and m.count('<script id="qsc-js">') == 1):
        raise SystemExit("p_quiet101: quiet_screen.html is not the blocks expected")
    for need in ("v:3,rev:3", "qsc-ctl", 'id="qsc-bird-data"', 'id="qsc-falls-data"', 'id="qsc-ob-data"', 'id="qsc-clouds-data"',
                 'id="ing-scene-qsc-flowers"', 'id="qsc-ob3-data"', "function o4Draw", "PLACE3X", "breatheNone"):
        if need not in m:
            raise SystemExit("p_quiet101: quiet_screen.html is not version 4.9 (%s is missing)" % need)
    return m


def apply(p, full):
    # the module: version 4.5's blocks give way to version 4.9's
    a = p.s.find('<style id="qsc-css">')
    if a < 0 or p.s.count('<style id="qsc-css">') != 1:
        raise SystemExit("p_quiet101: the module's style block was not found once")
    b = p.s.find(END, a)
    if b < 0:
        raise SystemExit("p_quiet101: the end of the module's last block was not found")
    b += len(END)
    old = p.s[a:b]
    if 'id="qsc-ob-data"' not in old or 'id="qsc-falls-data"' not in old or "breatheNone" not in old:
        raise SystemExit("p_quiet101: the page does not carry version 4.5")
    if 'id="ing-scene-qsc-flowers"' in p.s or 'id="qsc-clouds-data"' in p.s:
        raise SystemExit("p_quiet101: the page carries version 4.9 already")
    p.s = p.s[:a] + module() + p.s[b:]
    # the wiring: the list of cities written again, and the new words
    a, b = p.block("cd-1062-quiet")
    w = p.s[a:b]
    i = w.find("  /* the cities for the far shore (Quiet Screen 3.1")
    j = w.find("  function seen(n)")
    if i < 0 or j < i:
        raise SystemExit("p_quiet101: the wiring's list of cities was not where expected")
    if not LAND_DIR:
        raise SystemExit("p_quiet101: no cities given")
    w = w[:i] + PL.js("cd-quiet", land_dir=LAND_DIR) + w[j:]
    mark = "  var W = QuietScreen.words;"
    if w.count(mark) != 1 or "1100: the Quiet Screen 4.5's Water part" not in w:
        raise SystemExit("p_quiet101: the wiring's word lists were not where expected")
    keys = ["weatherL", "fair", "showers", "rain", "placeOwn", "hintThing", "thLotus", "thWlBlue", "thWlWhite", "thHibiscus",
            "thDahlia", "thMlily", "thMship", "thMoonflower", "thCereus", "thPomegranate", "thReedboat", "thWhiteship"]
    cw = PL.words("carpe")
    en = {k: cw["en"][k] for k in keys if k in cw["en"]}
    fr = {k: cw["fr"][k] for k in keys if k in cw["fr"]}
    for need in ("weatherL", "thLotus", "thCereus"):
        if need not in en or need not in fr:
            raise SystemExit("p_quiet101: places.py has no %s" % need)
    en, fr = (json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in (en, fr))
    add = ("  /* 1101: the Quiet Screen 4.9's new words: the Weather choice, each place's own things by name, the key for them and its\n"
           "     press line (in English the screen's own where Carpe Diem has none) */\n"
           "  (function (a, b) { var k; for (k in a) EN[k] = a[k]; for (k in b) FR[k] = b[k]; })(" + en + ",\n    " + fr + ");\n")
    w = w.replace(mark, add + mark, 1)
    p.s = p.s[:a] + w + p.s[b:]
    # the cities' blocks: the ten written again (the Citadelle's new picture, the wind maps)
    ids = re.findall(r'<script[^>]*\sid="cd-quiet-place-([a-z]+)"', p.s)
    if len(ids) != 10:
        raise SystemExit("p_quiet101: %d city blocks found, 10 expected" % len(ids))
    for pid in ids:
        a, b = p.block("cd-quiet-place-" + pid)
        if p.s[a - 1:a] == "\n":
            a -= 1
        p.s = p.s[:a] + p.s[b:]
    ready = [x["id"] for x in PL.ready(LAND_DIR)]
    if len(ready) != 10 or ready[0] != "alexandria" or "citadelle" not in ready:
        raise SystemExit("p_quiet101: %d cities ready (%s), ten expected with Alexandria first and the Citadelle among them"
                         % (len(ready), ", ".join(ready)))
    a, b = p.block("cd-1062-quiet")
    p.s = p.s[:b] + "\n" + PL.blocks("cd-quiet", LAND_DIR) + p.s[b:]
    if p.s.count('id="cd-quiet-place-') != 10:
        raise SystemExit("p_quiet101: the ten cities' blocks are not all there")
