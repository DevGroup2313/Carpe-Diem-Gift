# Carpe Diem 1100

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1100 is made from build 1099 by `cd1100.py IN_1099.html OUT.html LAND_DIR`, for the owner's full edition, and written
into the repositories by `release.py` (`notes.json`). LAND_DIR is the cities as Ingenium carries them (its
`source/build/thoughts/quiet_v3/lands`).

The owner's words (17 and 18 December 2026): "finally committing and pushing the Haitian 3D landscapes for the Quiet Screen
pages of all of my apps"; "I would like to see another object instead of the lantern in the middle of the water, I even want
to see it without anything in the middle as well on the Quiet Screen page"; and, of the previews, "I approve of the
previews, please commit and push it everywhere".

* `p_quiet100.py`: **the Quiet Screen, version 4.5**, the screen Ingenium, Phaistos and Clavis carry
  (`source/quiet_screen_v3/quiet_screen.html`, the same file as Ingenium's `thoughts/quiet_screen.html` of 18 December
  2026; `places.py` is Ingenium's too). Carpe Diem 1099 carried version 4.0.
  - 4.4: the sky moves (the northern lights rise and fall; by day the clouds drift and change their shape); the six falls
    of the elven valley are filmed water; the day's birds are gulls drawn from a real gull model.
  - 4.5: the Citadelle, on the real ground of its mountain in the north of Haiti, by Day and by Night, its forest moving
    in the wind; and in the panel, a new part, Water, for what floats in the middle: the lantern, a water lily, a glass
    float, a paper boat, or nothing. Without the lantern a ring spreads over the water at each breath out, and the
    breathing words follow it, ending with Carpe Diem's own last words.
  - The module's two blocks give way to version 4.5's two and its three blocks of pictures; the wiring keeps its side key,
    its hooks and Carpe Diem's colours; its list of cities is written again (ten, Alexandria still the first) and the Water
    part's words are added to its English and French lists. The nine cities' blocks give way to the ten.
* `p_builders.py`: the install kits carry build 1100; the kits' notices take the Quiet Screen's credits (`qs_credit.py`).
* The notices of the Mac, Windows and Fire tablet projects (`THIRD_PARTY_NOTICES.txt`, number 5): the gull model ("Seagull"
  by Dayvable, CC BY 4.0), the waterfall film (by David Nind, CC0) and the ground of the Citadelle's mountain (NASA's SRTM,
  public domain).

Test (Playwright; WebGL through SwiftShader, its software drawing allowed for the test only):

* `tests/t_quiet100.js PAGE [--shots DIR]`: version 4.5's blocks; the ten cities with the Citadelle among them, its own day
  and its sway; the side key opens on Alexandria as before; on the Citadelle, by Night and by Day, each of the five choices
  for the middle of the water, kept and shown, with the breathing words that go with it; the panel's Water part in English
  and in French; no page error. 23 of 23 pass on 1100.
