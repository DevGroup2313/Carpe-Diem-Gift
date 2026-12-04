# The Forge 659

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 659 (9s91) of The Forge is made from the 658 page as released (Forge-windows, branch
`claude/carpe-diem-design-overhaul-qv7o4q`) by `forge659.py THE_FORGE_658.html OUT_DIR LAND_DIR`, and written into the four
repositories by `forge_repo_659.py THE_FORGE.html FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE INGENIUM_SOURCE`, as 658 was.
`LAND_DIR` holds the cities rendered for the Quiet Screen's far shore, as `source/quiet_screen_v3/blender/land_export.py`
writes them.

* **The Quiet Screen, version 3.1**, as Carpe Diem 1096 has it (`source/quiet_screen_v3`). The shared module of version 2
  (pass 644: a breathing circle on a still page) gives way to version 3: a paper lantern afloat on dark water under the
  elven night, drawn by the graphics chip, its light breathing (in for four seconds, out for six).
  - On the far shore stands a city rendered in 3D in Blender, by night, its lamps lit and mirrored in the water. Babylon
    comes first. A raised key with the city's name opens the list of seven: Alexandria, Thebes, Babylon, Tenochtitlan, a
    Minoan town, Angkor and the starlit city (`source/quiet_screen_v3/places.py`). The one chosen comes in after a short
    dip to dark (at once when the scene is held still), with its own night, and the choice is kept. The list says that
    each city is an imagined view, not an exact likeness.
  - The words (English): a line about the city on the far shore, then the lantern ("Breathe in as the lantern brightens,
    and out as it dims."), then the Forge's own last words ("The fire is banked, and your work will keep.").
  - The one way back (the key or Esc), the thoughts key, the side key with the dove and the keys at Focus are as before;
    a "♪ Soft sound" key is new (off until it is turned on, the choice kept).
  - The Forge's colours for version 3 (`palettes.js`: forge): the elven night in deep teal and ember gold; by day the same
    night at the blue hour.
  - Each city travels in the page as its own block (`forge-quiet-place-ID`, about 3.1 MB for the seven), read only when
    that city is first shown.
  - The Guide's entry for the screen says what it is now (the lantern, Babylon first, the seven cities, each imagined),
    and names the dove (658 had left the leaf's name in it).
* The full page carries Ingenium 6.8.12, Carpe Diem 1058 and Inkwell 7.52 as 658 did, each checked against the size and
  fingerprint the 658 page names, and its own new lean page.

Test: `tests/t_forge659.js THE_FORGE.html [--expect-bug] [--no-gl] [--shots DIR]`: 22 checks on 659 (the build and the
module; the Guide's entry; the seven cities' blocks and their weight; no block of the old kind; the side key; the screen
opened, its words, its sound key, its colours; Babylon first and the Forge's words; the scene drawn, the city loaded and
drawn sharp; the list of seven and its note; two other cities, one under the starlit sky; the choice kept; the blue hour by
day; Esc and focus; Minimal motion; no page error), and with `--expect-bug` on 658: 3 checks. The test lets the test
machine's software drawing through (it has no graphics chip); the apps never do.
