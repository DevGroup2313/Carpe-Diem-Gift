# Carpe Diem 1096

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1096 is made from build 1095 by `cd1096.py IN_1095.html OUT.html LAND_DIR`, for the owner's full edition, and
written into the repositories by `release.py` (`notes.json`). `LAND_DIR` holds the cities rendered for the Quiet Screen's
far shore, as `source/quiet_screen_v3/blender/land_export.py` writes them.

* `p_quiet96.py`: **the Quiet Screen, version 3.1.** The shared module of version 2 (a breathing circle on a still page,
  pass 1062) gives way to version 3 (`source/quiet_screen_v3`): a scene drawn by the graphics chip, a paper lantern
  afloat on dark water under the elven night, its light breathing (in for four seconds, out for six).
  - On the far shore stands a city rendered in 3D in Blender, by night, its lamps lit and mirrored in the water.
    Alexandria comes first. A raised key with the city's name opens the list of seven: Alexandria, Thebes, Babylon,
    Tenochtitlan, a Minoan town, Angkor and the starlit city (`source/quiet_screen_v3/places.py`). The one chosen comes
    in after a short dip to dark (at once when the scene is held still), with its own night (the starlit city has its
    starlit sky), and the choice is kept. The list says that each city is an imagined view, not an exact likeness: the
    ancient ones follow the broad outline of what is known of each place, and much of the detail is invented.
  - The words: a line about the city on the far shore, then the lantern ("Breathe in as the lantern brightens, and out
    as it dims."), then Carpe Diem's own last words ("The day will wait for you."), in English and in French.
  - The one way back (the key or Esc), the thoughts key, the side key with the dove and the Now card's key are as
    before. A new key, "♪ Soft sound" ("♪ Son doux" in French), plays water, a soft chord that breathes with the light
    and now and then a harp, all made in the browser; it is off until it is turned on, and the choice is kept.
  - Carpe Diem's colours for version 3 (`palettes.js`: carpe): the elven night in its navy and gold; by day the same
    night at the blue hour.
  - Each city travels in the page as its own block (`cd-quiet-place-ID`: four pictures as data: addresses and their
    measures, from about 0.2 MB for Tenochtitlan to about 0.95 MB for the starlit city, about 3.1 MB for the seven),
    read only when that city is first shown.
  - Minimal motion, Calm mode and the system's reduced motion hold the scene still. The screen is light on the device:
    it draws a small picture spread to the screen, twenty times a second at most, rests after five minutes untouched,
    and draws nothing while the page is hidden. Without a graphics chip it paints a still scene.
  - Vesta's page draws its parts again now and then (pass 1095), and the Now card's Quiet screen key was gone until the
    wiring's next round, up to two seconds later. It now comes back in the same frame.
* `p_builders.py`: the install kits carry build 1096.

Test (Playwright; WebGL through SwiftShader, its software drawing allowed for the test only):

* `tests/t_quiet96.js PAGE [--expect-bug] [--no-gl] [--shots DIR]`: 26 checks on 1096 (version 3.1 and the wiring; the
  seven cities' blocks and their weight; the side key; the screen opened; Alexandria first, the place key, the words;
  the sound key; the colours; the scene drawn, the city loaded, come in and drawn sharp; the list of seven; two other
  cities, one under the starlit sky; the choice kept on a new page; the screen dim; the blue hour by day; Esc and
  focus; French; Minimal motion; the Now card's key kept through Vesta's redraws; no page error). With `--expect-bug`
  on 1095: 3 checks.
* The shared module's own tests (`source/quiet_screen_v3/tests`): `t_quiet3.js` (88 checks) and `t_places31.js` (33
  checks on the city key and its list, in each app's words).
