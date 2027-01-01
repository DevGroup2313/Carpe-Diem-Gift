"""1123 · the elven valley's waterfalls as the owner approved them, and its houses old and quiet, as Ingenium 9.16 and Clavis 223
carry them.

The owner's words (1 January 2027): "Approve the valley" (Ingenium's live preview 16), then "The houses and their lights are way too
bright on the elven valley, please fix it, it looks really modern and fake" (made as live preview 17), and, of carrying it into the
family's other apps: "Yes, all four". Earlier (31 December 2026): "I want the curved or sideway waterfalls from the original design,
they never needed to be removed, just refined and improved."

Two changes, each found once in the page or the pass stops:
* the screen (screen_six.py, Ingenium's thoughts/quiet_v3/falls/screen_six.py, copied here): it draws up to six falls (it drew
  four); a fall whose width is given negative shows its film turned round; a fall's foot can fade into the air; the mask's blue hides
  a fall where something stands in front of it (the bridge, its railing, the rocks);
* the valley's block (cd-quiet-place-vale), written again from vale/ (Ingenium 9.16's thoughts/quiet_v3/lands: valley_falls.py,
  arrangement "orig", then dim_vale.py): the middle fall slanted as first made, in its own place, and its pair beside it, slanting
  the same way, each pouring from the cliff's own edge and widening as it falls, behind the bridge; two more falls along the cliffs;
  by Night the houses moonlit stone, their windows low and amber, as lamps and candles; by Day old ivory stone. The other places'
  blocks are left as they are."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "quiet_screen_v3"))
import places as PL
import screen_six as SS

VALE = os.path.join(HERE, "vale")


def apply(p, full):
    # the screen: six falls
    if SS.MARK in p.s:
        raise SystemExit("p_vale1123: the page already draws six falls")
    for a, b in SS.EDITS:
        if p.s.count(a) != 1:
            raise SystemExit("p_vale1123: found %d times in the page: %s" % (p.s.count(a), a[:80]))
    for a, b in SS.EDITS:
        p.s = p.s.replace(a, b)
    # the valley's block, written again
    meta = json.load(open(os.path.join(VALE, "vale.json"), encoding="utf-8"))
    if len(meta.get("cuts", [])) != 6 or not meta.get("dimmed"):
        raise SystemExit("p_vale1123: vale/ is not the approved valley (six falls, the quiet houses)")
    a, b = p.block("cd-quiet-place-vale")
    js = json.dumps(PL.land(os.path.join(VALE, "vale")), separators=(",", ":"))
    if "</" in js:
        raise SystemExit("p_vale1123: the valley's block would close itself")
    if not p.s[a:b].startswith('<script type="application/json" id="cd-quiet-place-vale">'):
        raise SystemExit("p_vale1123: the valley's block is not where expected")
    p.s = p.s[:a] + '<script type="application/json" id="cd-quiet-place-vale">' + js + "</script>" + p.s[b:]
    got = re.findall(r'<script[^>]*\sid="cd-quiet-place-([a-z]+)"', p.s)
    if got.count("vale") != 1 or len(got) != 11:
        raise SystemExit("p_vale1123: the places' blocks are now %s" % got)
