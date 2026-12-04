# The Forge 659 (in preparation)

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 659 (9s91) of The Forge is made from the 658 page as released (Forge-windows, branch
`claude/carpe-diem-design-overhaul-qv7o4q`) by `forge659.py THE_FORGE_658.html OUT_DIR LAND_PREFIX`, and written into the four
repositories by `forge_repo_659.py THE_FORGE.html FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE INGENIUM_SOURCE`, as 658 was. It
is not released yet: the landscape on the Quiet Screen's far shore is the owner's to choose among the options rendered for it.

* **The Quiet Screen, version 3**, as Carpe Diem 1096 has it (`source/quiet_screen_v3`). The shared module of version 2
  (pass 644: a breathing circle on a still page) gives way to version 3: a paper lantern afloat on dark water under the
  elven night, drawn by the graphics chip, its light breathing (in for four seconds, out for six). On the far shore stands
  a landscape rendered in 3D in Blender: an imagined ancient city by night, its lamps lit and mirrored in the water, a
  speculative reconstruction. The words, the one way back (the key or Esc), the thoughts key, the side key with the dove and
  the keys at Focus are as before; a "♪ Soft sound" key is new (off until it is turned on, the choice kept).
  - The Forge's colours for version 3 (`palettes.js`: forge): the elven night in deep teal and ember gold; by day the same
    night at the blue hour.
  - The landscape travels in the page as one block (`forge-quiet-land`), read only when the screen first opens.
  - The Guide's entry for the screen says what it is now, and names the dove (658 had left the leaf's name in it).
* The full page carries Ingenium 6.8.12, Carpe Diem 1058 and Inkwell 7.52 as 658 did, each checked against the size and
  fingerprint the 658 page names, and its own new lean page.

Test: `tests/t_forge659.js THE_FORGE.html [--expect-bug] [--no-gl] [--shots DIR]`: 13 checks on 659 (the build and the
module; the Guide's entry; the landscape's block; the side key; the screen opened, its words, its sound key, its colours; the
scene drawn, the landscape loaded and drawn sharp; the blue hour by day; Esc and focus; Minimal motion; no page error), and
with `--expect-bug` on 658: 3 checks. The test lets the test machine's software drawing through (it has no graphics chip);
the apps never do.
