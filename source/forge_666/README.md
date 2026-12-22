# The Forge 666

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 666 (9s98) of The Forge is made from the 665 page as released (forge-windows, branch `claude/tender-fermat-3f415n`)
by `forge666.py THE_FORGE_665.html OUT_DIR`, and written into the four repositories by
`forge_repo_666.py THE_FORGE.html FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE INGENIUM_SOURCE`, as 665 was.

The owner's words (19 December 2026), of the two pictures of La Citadelle: "I approve of the Citadelle previews, it finally looks
right on Day mode. Please build it into the app and commit and push it everywhere on all of my apps"; "I approve of the Citadelle
previews on Night mode, everything looks great." (22 December 2026): "please finally build the new Citadelle design into the app and
commit and push".

* **La Citadelle up close**, the Quiet Screen 4.6's visit with its pictures at last, as Ingenium 8.67, Clavis 207 and Carpe Diem
  1103 have it. The visit's code came with 4.6 and the wiring already names its block (`forge-quiet-visit-ID`), but no pass
  carried the pictures, so its key never showed. `forge666.py` writes the block once, after the module's last block:
  `source/quiet_screen_v3/visit` (the two pictures she approved, 1650 by 1050, by Day and by Night; their motion map, by which
  the grass and leaves move in the wind and the stars twinkle by Night; `citadelle.json`), written by `places.visit_blocks`.
* The Guide's entry for the screen names the visit (the Forge's Guide has one text for English and French).
* The Forge's Quiet Screen speaks English only (its wiring's `places()` reads `var f = false`, as in 665), so the visit's key and
  card are in English with the app in French too.
* The module, the wiring and the ten places' blocks are 665's; the full page carries the same apps as 665 (each checked against
  the size and fingerprint the 665 page names), and its own new lean page.
* THIRD_PARTY_NOTICES.txt names what made the pictures, after the clouds' entry, in the four repositories (the lines of Carpe Diem
  1103's `qs_credit.py`, "from 666").

Tests: `tests/t_forge666.js THE_FORGE.html [--shots DIR]`: the build and the block carried once; the Guide naming the visit; no
key on Alexandria; the key on the Citadelle; the visit opened, its pictures 1650 by 1050; by Night the Night picture, the card
opened and closed, the plus, minus and fit keys; the switch to Day followed while it is open; Esc and the back key close it, focus
back on the key; no page error. 20 of 20 pass. 665's `t_forge665.js` on 666: 41 of 42, the one failure being the build number it
expects (665).
