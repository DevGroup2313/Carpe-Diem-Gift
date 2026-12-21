"""1102 · the Quiet Screen 4.10 in Carpe Diem, as Ingenium 8.64, Phaistos 3.58 and Clavis 206 carry it.

The owner's words (21 December 2026), of the boats' previews: "I approve of the previews, please build them into the app, commit and
push them everywhere and continue working on my list of requests." Her choices (20 December 2026): the Minoan ship as the Minoan
town's second choice, the reed boat among Babylon's three, the white sailing ship for Numenor.

Version 4.10 (source/quiet_screen_v3/quiet_screen.html, the same file as Ingenium's thoughts/quiet_screen.html of 21 December 2026)
is 4.9's code with the three boats in its block of pictures (ing-scene-qsc-flowers: twelve things), each drawn from pictures made
by following the light (Cycles), by Night lit by the moon and its own lanterns; the panel's Water part offers each where its place
does. It also brings two changes made for the pages that keep those pictures in a file beside them (none in Carpe Diem, which
carries them inside its page): no lantern while they come, and held still the thing drawn once they are in.

The module replaces version 4.9 whole, from its style block (qsc-css) to the note that closes its last block of pictures; the
wiring (cd-1062-quiet) and the ten cities' blocks are kept as 1101 wrote them (the boats' names were added to its English and
French lists in 1101)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
END = "<!-- /qsc-falls-data -->"


def module():
    m = open(os.path.join(QS3, "quiet_screen.html"), encoding="utf-8").read().strip()
    if not (m.startswith('<style id="qsc-css">') and m.endswith(END) and m.count('<script id="qsc-js">') == 1):
        raise SystemExit("p_quiet102: quiet_screen.html is not the blocks expected")
    for need in ('id="ing-scene-qsc-flowers"', '"mship4":', '"reedboat4":', '"whiteship4":', "function o4Wait", "PLACE3X"):
        if need not in m:
            raise SystemExit("p_quiet102: quiet_screen.html is not version 4.10 (%s is missing)" % need)
    return m


def apply(p, full):
    a = p.s.find('<style id="qsc-css">')
    if a < 0 or p.s.count('<style id="qsc-css">') != 1:
        raise SystemExit("p_quiet102: the module's style block was not found once")
    b = p.s.find(END, a)
    if b < 0:
        raise SystemExit("p_quiet102: the end of the module's last block was not found")
    b += len(END)
    old = p.s[a:b]
    if 'id="ing-scene-qsc-flowers"' not in old or '"mship4":' in old:
        raise SystemExit("p_quiet102: the page does not carry version 4.9")
    for k in ("thMship", "thReedboat", "thWhiteship"):
        if p.s.count(k) < 2:
            raise SystemExit("p_quiet102: the wiring does not name %s" % k)
    p.s = p.s[:a] + module() + p.s[b:]
