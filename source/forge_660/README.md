# The Forge 660

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 660 (9s92) of The Forge is made from the 659 page as released (Forge-windows, branch
`claude/carpe-diem-design-overhaul-qv7o4q`) by `forge660.py THE_FORGE_659.html OUT_DIR LAND_DIR`, and written into the four
repositories by `forge_repo_660.py THE_FORGE.html FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE INGENIUM_SOURCE`, as 659 was.
`LAND_DIR` holds the cities rendered for the Quiet Screen's far shore, as Ingenium carries them
(`source/build/thoughts/quiet_v3/lands`).

* **The Quiet Screen, version 3.5**, as Carpe Diem 1097 has it (`source/quiet_screen_v3`).
  - Its own Day look: in the Day theme the city across the water stands in the sun under a blue sky with white clouds,
    and the keys and the list of cities are pale and lit, with dark words. At night it keeps its stars, its lamps and
    its moon. The look follows the theme at once.
  - Every press is answered, even while motion is held still (Minimal motion, Calm mode or the device's reduced motion):
    rings on the water, the lantern rocked, a few seconds of motion, then rest. The pointer leaves a wake on the water.
    Version 3.5 keeps those few seconds going when the page writes its own attributes during them (3.4 stopped them).
  - By day a press on the sky sends a flight of birds across it; at night, a falling star.
  - Nine cities (`source/quiet_screen_v3/places.py`), Babylon still the first, each by day and by night, each in its own
    block (`forge-quiet-place-ID`).
  - The Guide's entry for the screen says what it is now (nine cities, the Day look, every press answered).
* The full page carries Ingenium 6.8.12, Carpe Diem 1058 and Inkwell 7.52 as 659 did, each checked against the size and
  fingerprint the 659 page names, and its own new lean page.

Test: `tests/t_forge660.js THE_FORGE.html [--shots DIR]`: 18 checks on 660 (the build and the module; the Guide's entry;
the nine cities' blocks and their weight; the side key; Babylon first at night, drawn and moving; the falling star; the
Day look at once, its dark words and its birds; Minimal motion at rest and a press still answered, then rest again; two
other cities by day; Esc; no page error). The test lets the test machine's software drawing through (it has no graphics
chip); the apps never do.
