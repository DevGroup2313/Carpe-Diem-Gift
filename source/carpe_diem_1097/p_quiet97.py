"""1097 · the Quiet Screen 3.5 in Carpe Diem: its own Day look, and every press answered.

The owner's words (9 December 2026): "The Quiet Screen pages on all of the apps are still missing their day mode looks and
their screens are still NOT interactive". Carpe Diem 1096 carried version 3.1 of the shared screen: by day the same elven
night at the blue hour, and a scene that held still, and answered nothing, while motion was held still (Minimal motion,
Calm mode, the system's reduced motion). Version 3.5 is the screen Ingenium, Phaistos and Clavis carry (3.4 with the fix below)
(source/quiet_screen_v3/quiet_screen.html, the same file as Ingenium's thoughts/quiet_screen.html):

* its own Day look: in the Day theme the city across the water stands in the sun under a blue sky with white clouds, and the
  keys and the list of cities are pale and lit, with dark words; at night it keeps its stars, its lamps and its moon;
* every press answered, even while motion is held still: a press on the water spreads rings, a press on the lantern rocks it,
  and the scene moves for a few seconds before it rests again; the pointer leaves a wake on the water. (3.5: Carpe Diem
  writes its body's class at each press, and each write dressed the screen again, which stopped those few seconds after two
  or three frames; they now go on through it);
* by day a press on the sky sends a flight of birds across it; at night it brings a falling star;
* nine cities instead of seven: Alexandria (still the first), Thebes, Babylon, Tenochtitlan, a Minoan town, Angkor, the
  elven valley, Númenor and Velaris (the starlit city), each by day and by night (the pictures Ingenium carries).

The module replaces version 3.1 whole under the same block names (qsc-css and qsc-js). The wiring (cd-1062-quiet) keeps its
side key, its words, its hooks and Carpe Diem's colours; only its list of cities is written again (places.py, with each
city's line by day), and the seven cities' blocks give way to the nine."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
sys.path.insert(0, QS3)
import places as PL
LAND_DIR = None             # set by cd1097.py: the cities as Ingenium carries them (thoughts/quiet_v3/lands)


def module():
    """the module as the page carries it: its style block and its script block, nothing else (version 3.4)"""
    m = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
    if not (m.startswith('<style id="qsc-css">') and m.endswith("</script>") and m.count('<script id="qsc-js">') == 1):
        raise SystemExit("p_quiet97: quiet_screen.html is not the two blocks expected")
    if "v:3,rev:3" not in m or "qsc-birds" not in m or "function daykeys" not in m:
        raise SystemExit("p_quiet97: quiet_screen.html is not version 3.4 (its Day keys and its birds)")
    return m


def apply(p, full):
    # the module: version 3.1's two blocks give way to version 3.4's
    a, _ = p.block("qsc-css")
    b0, b = p.block("qsc-js")
    if p.s[p.block("qsc-css")[1]:b0].strip():
        raise SystemExit("p_quiet97: something stands between the module's two blocks")
    old = p.s[a:b]
    if "v:3,rev:1" not in old:
        raise SystemExit("p_quiet97: the page does not carry version 3.1")
    p.s = p.s[:a] + module() + p.s[b:]
    # the wiring: the list of cities written again (nine, each with its line by day)
    a, b = p.block("cd-1062-quiet")
    w = p.s[a:b]
    i = w.find("  /* the cities for the far shore (Quiet Screen 3.1), each read from its own block only when it is chosen */\n")
    j = w.find("  function seen(n)")
    if i < 0 or j < i:
        raise SystemExit("p_quiet97: the wiring's list of cities was not where expected")
    if "function fr()" not in w and "function fr ()" not in w:
        raise SystemExit("p_quiet97: the wiring has no fr() to ask for French")
    w = w[:i] + PL.js("cd-quiet", land_dir=LAND_DIR) + w[j:]
    p.s = p.s[:a] + w + p.s[b:]
    # the cities' blocks: the seven give way to the nine, after the wiring as before
    ids = re.findall(r'<script[^>]*\sid="cd-quiet-place-([a-z]+)"', p.s)
    if len(ids) != 7:
        raise SystemExit("p_quiet97: %d city blocks found, 7 expected" % len(ids))
    for pid in ids:
        a, b = p.block("cd-quiet-place-" + pid)
        if p.s[a - 1:a] == "\n":
            a -= 1
        p.s = p.s[:a] + p.s[b:]
    if not LAND_DIR:
        raise SystemExit("p_quiet97: no cities given")
    ready = [x["id"] for x in PL.ready(LAND_DIR)]
    if len(ready) != 9 or ready[0] != "alexandria":
        raise SystemExit("p_quiet97: %d cities ready (%s), nine expected with Alexandria first" % (len(ready), ", ".join(ready)))
    a, b = p.block("cd-1062-quiet")
    p.s = p.s[:b] + "\n" + PL.blocks("cd-quiet", LAND_DIR) + p.s[b:]
    if p.s.count('id="cd-quiet-place-') != 9:
        raise SystemExit("p_quiet97: the nine cities' blocks are not all there")
