# The Forge 658

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 658 (9s90) of The Forge is made from the 657 page as released (Forge-windows, branch `claude/festive-einstein-sjyhuk`) by
`forge658.py THE_FORGE_657.html OUT_DIR`, and written into the four repositories by
`forge_repo_658.py THE_FORGE.html FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE INGENIUM_SOURCE` (the Forge's helpers for the Mac
app's quick page and the fingerprints are kept with Ingenium's sources). Earlier passes of The Forge are kept with Ingenium's
sources (`source/offline_project/forge_NNN`); this one is kept here, beside Carpe Diem 1095, which made the same change.

The owner's words (3 December 2026): "Please also remove all of the raised popped out 3D button at rest look from Carpe Diem
and the Forge's side navigation bars to match Ingenium's and Phaistos displays better." and "I want the dove emoji to replace
the leaf emoji for the Quiet Screen button on the side emoji buttons".

* **The side bar flat at rest.** By night the keys were raised dark keys and in Folio raised paper keys (cd-chunk4-fixes and
  the Forge's identity layer, cd-9s58-identity and cd-9s58-folio, one of whose rules carries an id's weight). Now they are
  flat rows in every look, as Ingenium 8.30's and Phaistos's: under the pointer a soft tint of the accent and one pixel up
  with no shadow; the chosen page in its colour and weight with its mark; still under Minimal motion. The rules carry two
  ids' weight. The apps' keys at the foot of the bar (Tabula, Abacus and the others) stay raised, as Ingenium's do.
* **The dove.** The Quiet Screen key, its "Quiet screen" and "I need quiet" keys and the Guide's entry show the dove, as
  Ingenium's do; where the side keys are drawn as flat pictures (Windows 10), the dove's picture is Ingenium's own
  (`dove_picture.txt`, checked by its fingerprint). Calm mode and the Gentle Day keep the leaf.
* The full page carries Ingenium 6.8.12, Carpe Diem 1058 and Inkwell 7.52 as 657 did, each checked against the size and
  fingerprint the 657 page names, and its own new lean page.

Test: `tests/t_forge658.js THE_FORGE.html [--expect-bug] [--shots DIR]`: 22 checks on 658 (the build; in each of four looks:
flat at rest, the chosen page, the tint and one pixel under the pointer, the apps' keys still raised; Minimal motion; the
dove on the key, on its other keys and in the pictures; Calm mode's leaf kept; no page error), and with `--expect-bug` on
657: 4 checks.
