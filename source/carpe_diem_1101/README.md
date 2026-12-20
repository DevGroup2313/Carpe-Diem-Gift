# Carpe Diem 1101

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1101 is made from build 1100 by `cd1101.py IN_1100.html OUT.html LAND_DIR`, for the owner's full edition, and written
into the repositories by `release.py` (`notes.json`). LAND_DIR is the cities as Ingenium carries them (its
`source/build/thoughts/quiet_v3/lands`).

The owner's words (20 and 21 December 2026): "The flowers still look fake and cartoonish"; "I want the same sound the rocks on
the water from the Vesta page makes for the flower in the water"; "I want the flower to sink a little under my finger when I
press it and spring back when I let go and I also want rings rippling on the water when I press it as well as a secondary
effect"; "I hate the white noise in the background"; and, of the previews, "I approve of the previews, please build them into
the app and commit and push them".

* `p_quiet101.py`: **the Quiet Screen, version 4.9**, the screen Ingenium 8.63, Phaistos 3.57 and Clavis 205 carry
  (`source/quiet_screen_v3/quiet_screen.html`, the same file as Ingenium's `thoughts/quiet_screen.html` of 20 December 2026;
  `places.py` is Ingenium's too). Carpe Diem 1100 carried version 4.5.
  - 4.6: a place may be visited (the code only: no place carries its pictures yet, so no key shows).
  - 4.7: real clouds, cut from a photographed sky, that drift with the wind chosen; a new choice, Weather (Fair, Showers,
    Rain); the trees of seven more places move in the wind; the Citadelle seen from about a kilometre and a half.
  - 4.8: a press on the floating thing is answered as the stones on Vesta's water answer, with their own sounds; the
    murmur of water under the music is gone.
  - 4.9: each place's own flower, drawn from pictures made by following the light (Blender's Cycles): by Day the sky and
    the sun on thin petals the light passes through, by Night the same flower glowing from within. The panel's Water part
    names each place's own things (Velaris offers two, Babylon two).
  - The module (from its style block to the note that closes its last block of pictures) gives way to version 4.9's; the
    wiring keeps its side key, its hooks and Carpe Diem's colours; its list of cities is written again and the new words (the
    Weather choice, the flowers' names, the place's own key and its press line) are added to its English and French lists.
    The ten cities' blocks are written again.
* `qs_credit.py`: the clouds' credit ("Kloofendal 48d Partly Cloudy (Pure Sky)" by Greg Zaal, its sky edited by Jarod Guest,
  Poly Haven, CC0) after the Quiet Screen's three earlier credits, in the three projects' notices and in every kit's.
* `p_builders.py`: the install kits carry build 1101.

Test (Playwright; WebGL through SwiftShader, its software drawing allowed for the test only):

* `tests/t_quiet101.js PAGE [--shots DIR]`: version 4.9's blocks (nine flowers); the ten cities with the Citadelle among them;
  the side key opens on Alexandria as before; on the Citadelle, by Night and by Day, its own red hibiscus drawn on the water,
  and each of the six choices for the middle of the water, kept and shown, with the breathing words that go with it; the
  panel's Water part and Weather choice in English and in French; no page error. 27 of 27 pass on 1101.
