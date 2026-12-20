# The Forge 664

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 664 (9s96) of The Forge is made from the 663 page as released (Forge-windows, branch `claude/tender-fermat-3f415n`)
by `forge664.py THE_FORGE_663.html OUT_DIR LAND_DIR`, and written into the four repositories by
`forge_repo_664.py THE_FORGE.html FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE INGENIUM_SOURCE`, as 663 was. `LAND_DIR`
holds the places rendered for the Quiet Screen's far shore, as Ingenium carries them (`source/build/thoughts/quiet_v3/lands`).

The owner's words (20 and 21 December 2026): "The flowers still look fake and cartoonish"; "I want the same sound the rocks on
the water from the Vesta page makes for the flower in the water"; "I want the flower to sink a little under my finger when I
press it and spring back when I let go and I also want rings rippling on the water when I press it as well as a secondary
effect"; "I hate the white noise in the background"; and, of the previews, "I approve of the previews, please build them into
the app and commit and push them".

* **The Quiet Screen, version 4.9**, as Carpe Diem 1101 and Clavis 205 have it (`source/quiet_screen_v3`, the same files as
  Ingenium 8.63's). The Forge 663 carried version 4.5.
  - 4.6: a place may be visited (the code only: no place carries its pictures yet, so no key shows).
  - 4.7: real clouds, cut from a photographed sky, that drift with the wind chosen; the Weather choice (fair, showers, rain);
    the trees of seven more places in the wind; the Citadelle from about a kilometre and a half.
  - 4.8: a press on the floating thing is answered as the stones on Vesta's water answer, with their own sounds; no murmur of
    water under the music.
  - 4.9: each place's own flower, drawn from pictures made by following the light (Blender's Cycles), glowing by Night; the
    panel's Water part names each place's own things.
  - The Forge's wiring (`forge-quiet-644-js`) keeps its colours, its hooks and its side key; its list of places is written
    again (ten, Babylon still the first), and the flowers' English names are added to its words (the Weather choice's words
    and the rest of the Water part's are the module's own English ones).
  - The Guide's entry for the screen says what it is now (each place's own flower; the weather).
  - The ten places' blocks are written again (`forge-quiet-place-ID`: the Citadelle's new picture, the wind maps).
* The four repositories' `THIRD_PARTY_NOTICES.txt`: the tenth entry (the Quiet Screen's pictures) gains the clouds of its sky
  ("Kloofendal 48d Partly Cloudy (Pure Sky)" by Greg Zaal, its sky edited by Jarod Guest, Poly Haven, CC0).
* The full page carries the same apps as 663 (each checked against the size and fingerprint the 663 page names), and its own
  new lean page.

Test: `tests/t_forge664.js THE_FORGE.html [--shots DIR]`: 30 checks (the build and the module with its blocks and nine named
flowers; the ten places' blocks; the Guide's entry; the side key; Babylon first at night; the Citadelle by Night and by Day, its
own hibiscus drawn on the water, and each of the six choices for the middle of the water kept and shown with its breathing words;
the Forge's own last words; the panel's Water part and Weather choice by Day and by Night; Esc; no page error). 30 of 30 pass.
