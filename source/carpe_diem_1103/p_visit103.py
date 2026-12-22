"""1103 · La Citadelle up close in Carpe Diem: the Quiet Screen 4.6's visit with its pictures at last, as Ingenium 8.67 and Clavis 207
carry them.

The owner's words (19 December 2026), of the two pictures: "I approve of the Citadelle previews, it finally looks right on Day mode.
Please build it into the app and commit and push it everywhere on all of my apps"; "I approve of the Citadelle previews on Night
mode, everything looks great." (22 December 2026): "please finally build the new Citadelle design into the app and commit and push".

The visit's code came with the Quiet Screen 4.6 (pass 1101) and its wiring names the block it reads (cd-quiet-visit-ID), but no pass
carried its pictures, so its key never showed. This part writes that block once, after the module's last block: the pictures of
source/quiet_screen_v3/visit (citadelle_day.jpg and citadelle_night.jpg, 1650 by 1050, the two pictures she approved; their motion
map, citadelle_motion.png; citadelle.json), the same files as Ingenium's thoughts/quiet_v3/visit, written by places.visit_blocks
(the same places.py as Ingenium's). Nothing else of the page changes."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QS3 = os.path.join(os.path.dirname(HERE), "quiet_screen_v3")
VISITS = os.path.join(QS3, "visit")
END = "<!-- /qsc-falls-data -->"
PREFIX = "cd-quiet-visit"


def blocks():
    sys.path.insert(0, QS3)
    import places
    ready = places.visit_ready(VISITS)
    if ready != list(places.VISITS):
        raise SystemExit("p_visit103: source/quiet_screen_v3/visit: the pictures of a visit are missing (%s ready of %s)" % (ready, list(places.VISITS)))
    return places.visit_blocks(PREFIX, VISITS), ready


def apply(p, full):
    if p.s.count("function Visit(root,o)") != 1:
        raise SystemExit("p_visit103: the page's Quiet Screen has no visit (version 4.6 or later)")
    if p.s.count("document.getElementById('%s-' + id)" % PREFIX) != 1:
        raise SystemExit("p_visit103: the wiring does not read the visit's block (%s-ID) once" % PREFIX)
    if ('id="%s-' % PREFIX) in p.s:
        raise SystemExit("p_visit103: the page carries a visit's block already")
    if p.s.count(END) != 1:
        raise SystemExit("p_visit103: the end of the module's last block was not found once")
    b, ready = blocks()
    i = p.s.index(END) + len(END)
    p.s = p.s[:i] + "\n" + b + p.s[i:]
    print("    visit: %s (%d bytes)" % (", ".join(ready), len(b.encode("utf-8"))))
