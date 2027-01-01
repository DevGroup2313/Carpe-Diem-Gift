# Carpe Diem 1123


Build 1123 brings the elven valley's waterfalls as the owner approved them, and its houses old and quiet, as Ingenium 9.16 and Clavis
223 carry them. The owner's words (1 January 2027): "Approve the valley" (Ingenium's live preview 16); then "The houses and their
lights are way too bright on the elven valley, please fix it, it looks really modern and fake" (made as live preview 17); and, of
carrying it into the family's other apps: "Yes, all four". Earlier (31 December 2026): "I want the curved or sideway waterfalls from
the original design, they never needed to be removed, just refined and improved."

## What changes (`p_vale1123.py`)

* **The screen** (`screen_six.py`, a copy of Ingenium's `thoughts/quiet_v3/falls/screen_six.py`): it draws up to six falls (it drew
  four); a fall whose width is given negative shows its film turned round; a fall's foot can fade into the air; the mask's blue hides a
  fall where something stands in front of it (the bridge, its railing, the rocks). Each change is found once in the page, or the pass
  stops.
* **The valley's block** (`cd-quiet-place-vale`), written again from `vale/` (Ingenium 9.16's `thoughts/quiet_v3/lands`, made by
  `valley_falls.py` with the arrangement "orig", then `dim_vale.py`): the middle fall slanted as first made, in its own place, with its
  pair beside it, slanting the same way, each pouring from the cliff's own edge and widening as it falls, behind the bridge; two more
  falls along the cliffs; by Night the houses moonlit stone, their windows lit low and amber, as lamps and candles; by Day old ivory
  stone. The other ten places' blocks are left as they are.
* The install kits say build 1123 (`p_builders.py`).

Compared block by block with the 1122 page: only the screen's script, the valley's block, the build's stamps and boot map, the kits,
the mini Forge's trust mark and the page's photograph of itself differ.

## How it is made

1. `python3 -I cd1123.py IN_1122.html OUT.html`, run from this folder inside Carpe-Diem-Gift.
2. `release.py notes.json gift REPO`, then the page is copied into the three projects.
3. `release.py notes.json ios REPO PAGE` writes the iPhone and iPad repository, version 2027010110.
4. The public sample and the committee demo are made from this page (see EDITIONS.md).

## Tests

`node tests/t_vale1123.js PAGE [--shots DIR]`: the build is 1123; the screen draws up to six falls; the valley carries six falls and
the quiet houses, its filmed falls, its Day and its still pictures; the places' blocks are the ten cities and the lake; the valley
chosen by Night and by Day, its land drawn, no error of the screen, no page error. 13 passed of 13.
