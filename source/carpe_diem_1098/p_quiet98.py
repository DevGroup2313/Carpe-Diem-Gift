"""1098 · the Quiet Screen, version 4.0, in Carpe Diem.

The screen Ingenium, Phaistos and Clavis carry (source/quiet_screen_v3/quiet_screen.html, the same file as Ingenium's
thoughts/quiet_screen.html). Version 4.0 can be explored, and the owner chooses its light:

* Drag to look along the city; scroll or pinch to come closer, and press twice quickly to come closer still; the arrow
  keys, + and - do the same, and 0 brings back the whole view. A key at the top right brings back the whole view.
* Every part answers a press: the land (by night its lights brighten round the place; by day its windows catch the sun
  and birds rise), the water, the sky and the lantern.
* A small diamond key at the top right opens a panel with its own Day look and Night look: the light (by the hour, or
  dawn, morning, noon, afternoon, golden hour or dusk by day; moonrise, moonlight or deep night by night), the view
  (closer, further, look left, right, up or down, the whole view), the city, the sky (how the clouds drift; birds by day,
  falling stars by night) and the screen (the words on it, whether it keeps moving, its soft sound and how loud). The
  choices are kept.

The wiring (pass 1062, 1096, 1097) is kept: only the panel's words are added to its two word lists, in English and in
French (places.py, _CTL). The nine cities are the same as in 1097."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
sys.path.insert(0, QS3)
import places as PL


def module():
    """the module as the page carries it: its style block and its script block, nothing else (version 4.0)"""
    m = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
    if not (m.startswith('<style id="qsc-css">') and m.endswith("</script>") and m.count('<script id="qsc-js">') == 1):
        raise SystemExit("p_quiet98: quiet_screen.html is not the two blocks expected")
    if "v:3,rev:3" not in m or "qsc-ctl" not in m or "function hourLight" not in m:
        raise SystemExit("p_quiet98: quiet_screen.html is not version 4.0 (its corner key, its panel and its light by the hour)")
    return m


def apply(p, full):
    # the module: version 3.5's two blocks give way to version 4.0's
    a, _ = p.block("qsc-css")
    b0, b = p.block("qsc-js")
    if p.s[p.block("qsc-css")[1]:b0].strip():
        raise SystemExit("p_quiet98: something stands between the module's two blocks")
    old = p.s[a:b]
    if "v:3,rev:3" not in old or "qsc-birds" not in old:
        raise SystemExit("p_quiet98: the page does not carry version 3.5")
    if "qsc-ctl" in old:
        raise SystemExit("p_quiet98: the page carries version 4.0 already")
    p.s = p.s[:a] + module() + p.s[b:]
    # the wiring: the panel's words added to its English and French lists
    a, b = p.block("cd-1062-quiet")
    w = p.s[a:b]
    mark = "  var W = QuietScreen.words;"
    if w.count(mark) != 1 or w.count("var EN = {") != 1 or w.count("var FR = {") != 1:
        raise SystemExit("p_quiet98: the wiring's word lists were not where expected")
    en, fr = (json.dumps(PL._CTL[k], ensure_ascii=False, separators=(",", ":")) for k in ("en", "fr"))
    add = ("  /* 1098: the Quiet Screen 4.0's corner key and its panel (the light, the view, the city, the sky and the screen) */\n"
           "  (function (a, b) { var k; for (k in a) EN[k] = a[k]; for (k in b) FR[k] = b[k]; })(" + en + ",\n    " + fr + ");\n")
    w = w.replace(mark, add + mark, 1)
    p.s = p.s[:a] + w + p.s[b:]
    if p.s.count('id="cd-quiet-place-') != 9:
        raise SystemExit("p_quiet98: the nine cities' blocks are not all there")
