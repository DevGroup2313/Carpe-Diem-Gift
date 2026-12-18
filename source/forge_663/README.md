# The Forge 663

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 663 (9s95) of The Forge is made from the 662 page as released (Forge-windows, branch `claude/tender-fermat-3f415n`)
by `forge663.py THE_FORGE_662.html OUT_DIR LAND_DIR`, and written into the four repositories by
`forge_repo_663.py THE_FORGE.html FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE INGENIUM_SOURCE`, as 662 was. `LAND_DIR`
holds the places rendered for the Quiet Screen's far shore, as Ingenium carries them (`source/build/thoughts/quiet_v3/lands`).

The owner's words (17 and 18 December 2026): "finally committing and pushing the Haitian 3D landscapes for the Quiet Screen
pages of all of my apps"; "I would like to see another object instead of the lantern in the middle of the water, I even want
to see it without anything in the middle as well on the Quiet Screen page"; and, of the previews, "I approve of the
previews, please commit and push it everywhere".

* **The Quiet Screen, version 4.5**, as Carpe Diem 1100 and Clavis 204 have it (`source/quiet_screen_v3`, the same files
  as Ingenium's). The Forge 662 carried version 4.1.
  - 4.4: the sky moves (the northern lights rise and fall and their rays shimmer; by day the clouds drift and change their
    shape); the six falls of the elven valley are filmed water (a film by David Nind, public domain); the day's birds are
    gulls drawn from a real gull model ("Seagull" by Dayvable, CC BY 4.0); a land may sway in the wind.
  - 4.5: the Citadelle, on the real ground of its mountain in the north of Haiti (NASA's SRTM heights, public domain), by
    Day and by Night, its forest moving in the wind; and in the panel, a new part, Water, for what floats in the middle:
    the lantern, a water lily, a glass float, a paper boat, or nothing. Without the lantern a ring spreads over the water
    at each breath out.
  - The Forge's wiring (`forge-quiet-644-js`) keeps its colours, its hooks and its side key; its list of places is written
    again (ten, Babylon still the first), and the ring's breathing words are added with the Forge's own last words ("The
    fire is banked, and your work will keep."). The Forge speaks English, and the Water part's other English words are
    the module's own.
  - The Guide's entry for the screen says what it is now (ten places, the Citadelle among them, and what floats in the
    middle of the water).
  - The nine places' blocks give way to the ten (`forge-quiet-place-ID`).
* The four repositories' `THIRD_PARTY_NOTICES.txt` gain a tenth entry: the gull model (CC BY 4.0, which asks for the
  credit), the waterfall film (CC0) and the ground of the Citadelle's mountain (SRTM, public domain).
* The full page carries Ingenium 6.8.12, Carpe Diem 1058 and Inkwell 7.52 as 662 did, each checked against the size and
  fingerprint the 662 page names, and its own new lean page.

Test: `tests/t_forge663.js THE_FORGE.html [--shots DIR]`: 26 checks (the build and the module with its three blocks of
pictures; the ten places' blocks, each with its land, the Citadelle with its own day and its sway; the Guide's entry; the
side key; Babylon first at night; the Citadelle chosen by night, then its own Day look at once; the five choices for the
middle of the water by Night and by Day, each kept and shown with its breathing words; the choice kept with the others;
the Forge's own last words; the panel's Water part by Day and by Night; Esc; no page error). The test lets the test
machine's software drawing through (it has no graphics chip); the apps never do.
