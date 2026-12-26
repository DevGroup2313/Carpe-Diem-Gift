"""1116 · the Quiet Screen 5.0 in Carpe Diem, as Ingenium 8.92, Phaistos 3.86 and Clavis 212 carry it.

The owner's words (26 December 2026): "The waterfalls are all still weirdly placed and also look really fake." Of the previews (the
filmed falls, the four quiet scenes, the side bar and the page heads of another app): "Release all four", the heads then held back
at the owner's word. Version 5.0 (source/quiet_screen_v3/quiet_screen.html, the same file as Ingenium's thoughts/quiet_screen.html
for 8.92) brings:

* the waterfalls of the elven valley and of Velaris as real, filmed water (each land carries every frame of its falls in one grey
  picture, cut, laid over the bare rock of its own picture in the light of the hour), each where such a fall would stand; the film
  of the falls carried since 4.4 is gone, and with it the dark stains the drawn water had left on the rock;
* four quiet scenes beside the cities, on one lake carried once: the Moonlit lake, the Moon in mist, Dusk and the Lantern, by Day
  and by Night; the last light of Dusk follows Carpe Diem's own night;
* over Velaris by Night a river of stars and a crescent moon with its path on the water, in a deep blue without purple; in the elven
  valley the moon in the free part of the sky; and in every place a truer mirror in the water.

The module replaces 4.10 whole, from its style block (qsc-css) to the note that closed its last block (<!-- /qsc-falls-data -->);
5.0 ends with its block of 3D models (qsc-ob3-data), and its flowers' block stays as 4.10 carried it. The wiring (cd-1062-quiet):
its list of places is written again (fourteen: the ten cities, then the four scenes), and the three new words (the list's heading
for the scenes, the place key's name for a scene, and what the key does) are added to its English and French lists. The places'
blocks are written again: eleven, the ten cities and the lake (the elven valley's and Velaris's are new)."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
sys.path.insert(0, QS3)
import places as PL
LAND_DIR = None             # set by cd1116.py: the places as Ingenium carries them (thoughts/quiet_v3/lands)
OLD_END = "<!-- /qsc-falls-data -->"
NEW_END = '<script type="application/json" id="qsc-ob3-data">{}</script>'
CITIES = ["alexandria", "thebes", "babylon", "tenochtitlan", "minoan", "angkor", "citadelle", "vale", "isle", "city"]
SCENES = ["moonlake", "mistlake", "dusklake", "lanternlake"]


def module():
    """the module as the page carries it: version 5.0's blocks, from its style block to its block of 3D models"""
    m = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
    if not (m.startswith('<style id="qsc-css">') and m.endswith(NEW_END) and m.count('<script id="qsc-js">') == 1):
        raise SystemExit("p_quiet116: quiet_screen.html is not the blocks expected")
    for need in ('id="ing-scene-qsc-flowers"', '"mship4":', 'id="qsc-moon-data"', 'id="qsc-clouds-data"', 'id="qsc-bird-data"',
                 "placesS", "qsc-land", "LD.img.cut"):
        if need not in m:
            raise SystemExit("p_quiet116: quiet_screen.html is not version 5.0 (%s is missing)" % need)
    if 'id="qsc-falls-data"' in m:
        raise SystemExit("p_quiet116: quiet_screen.html still carries the film of 4.4")
    return m


def apply(p, full):
    # the module: version 4.10's blocks give way to version 5.0's
    a = p.s.find('<style id="qsc-css">')
    if a < 0 or p.s.count('<style id="qsc-css">') != 1:
        raise SystemExit("p_quiet116: the module's style block was not found once")
    b = p.s.find(OLD_END, a)
    if b < 0:
        raise SystemExit("p_quiet116: the end of the module's last block (version 4.10) was not found")
    b += len(OLD_END)
    old = p.s[a:b]
    if 'id="qsc-falls-data"' not in old or '"mship4":' not in old:
        raise SystemExit("p_quiet116: the page does not carry version 4.10")
    p.s = p.s[:a] + module() + p.s[b:]
    # the wiring: the list of places written again, and the three new words
    a, b = p.block("cd-1062-quiet")
    w = p.s[a:b]
    i = w.find("  /* the cities for the far shore (Quiet Screen 3.1")
    j = w.find("  function seen(n)")
    if i < 0 or j < i:
        raise SystemExit("p_quiet116: the wiring's list of places was not where expected")
    if not LAND_DIR:
        raise SystemExit("p_quiet116: no places given")
    w = w[:i] + PL.js("cd-quiet", land_dir=LAND_DIR) + w[j:]
    mark = "  var W = QuietScreen.words;"
    if w.count(mark) != 1 or "1101: the Quiet Screen 4.9's new words" not in w:
        raise SystemExit("p_quiet116: the wiring's word lists were not where expected")
    cw = PL.words("carpe")
    keys = ["scenes", "placeS", "placesS"]
    en = {k: cw["en"][k] for k in keys}
    fr = {k: cw["fr"][k] for k in keys}
    en, fr = (json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in (en, fr))
    add = ("  /* 1116: the Quiet Screen 5.0's words for its quiet scenes: the list's heading for them, the place key's name when one is\n"
           "     shown, and what the key does */\n"
           "  (function (a, b) { var k; for (k in a) EN[k] = a[k]; for (k in b) FR[k] = b[k]; })(" + en + ",\n    " + fr + ");\n")
    w = w.replace(mark, add + mark, 1)
    p.s = p.s[:a] + w + p.s[b:]
    # the places' blocks: the ten written again, and the lake
    ids = re.findall(r'<script[^>]*\sid="cd-quiet-place-([a-z]+)"', p.s)
    if sorted(ids) != sorted(CITIES):
        raise SystemExit("p_quiet116: the blocks found are %s, not the ten cities" % ids)
    for pid in ids:
        a, b = p.block("cd-quiet-place-" + pid)
        if p.s[a - 1:a] == "\n":
            a -= 1
        p.s = p.s[:a] + p.s[b:]
    ready = [x["id"] for x in PL.ready(LAND_DIR)]
    if ready != CITIES + SCENES:
        raise SystemExit("p_quiet116: the places ready are %s, not the ten cities and the four scenes" % ", ".join(ready))
    a, b = p.block("cd-1062-quiet")
    p.s = p.s[:b] + "\n" + PL.blocks("cd-quiet", LAND_DIR) + p.s[b:]
    got = re.findall(r'<script[^>]*\sid="cd-quiet-place-([a-z]+)"', p.s)
    if sorted(got) != sorted(CITIES + ["lake"]):
        raise SystemExit("p_quiet116: the places' blocks written are %s" % got)
