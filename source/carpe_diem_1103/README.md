# Carpe Diem 1103

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1103 is made from build 1102 by `cd1103.py IN_1102.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects).

The owner's words (19 December 2026), of the two pictures of La Citadelle: "I approve of the Citadelle previews, it finally looks
right on Day mode. Please build it into the app and commit and push it everywhere on all of my apps"; "I approve of the Citadelle
previews on Night mode, everything looks great." (22 December 2026): "please finally build the new Citadelle design into the app and
commit and push".

* `p_visit103.py`: **La Citadelle up close**, the Quiet Screen 4.6's visit with its pictures at last. The visit's code came with
  4.6 (pass 1101) and the wiring already names its block (`cd-quiet-visit-ID`), but no pass carried the pictures, so its key never
  showed. This part writes the block once, after the module's last block: `source/quiet_screen_v3/visit` (the two pictures she
  approved, 1650 by 1050, by Day and by Night; their motion map, by which the grass and leaves move in the wind and the stars
  twinkle by Night; `citadelle.json`), the same files as Ingenium 8.67's `thoughts/quiet_v3/visit`, written by
  `places.visit_blocks`. Nothing else of the page changes.
* `qs_credit.py`: the visit's credits after the clouds' (the ground's heights and colours, the forest's heights, the fortress's
  outline, the Poly Haven models and surfaces and their makers, the night's stars, the card's source), in the three projects'
  THIRD_PARTY_NOTICES.txt and in every kit the page writes.
* `p_builders.py`: the install kits carry build 1103.

Test (Playwright; WebGL through SwiftShader, its software drawing allowed for the test only):

* `tests/t_visit103.js PAGE [--shots DIR]`: the build and the block carried once; no key on Alexandria; the key on the Citadelle
  in English and in French; the visit opened, its pictures 1650 by 1050; by Night the Night picture, the card opened and closed,
  the plus, minus and fit keys; the switch to Day followed while it is open; Esc and the back key close it, focus back on the key;
  no page error. 19 of 19 pass on 1103.
