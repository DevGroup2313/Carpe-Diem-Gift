# Carpe Diem 1096 (in preparation)

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1096 is made from build 1095 by `cd1096.py IN_1095.html OUT.html LAND_PREFIX`, for the owner's full edition. It is
not released yet: the landscape on the Quiet Screen's far shore is the owner's to choose among the options rendered for
it (see `source/quiet_screen_v3/blender`).

* `p_quiet96.py`: **the Quiet Screen, version 3.** The shared module of version 2 (a breathing circle on a still page,
  pass 1062) gives way to version 3 (`source/quiet_screen_v3`): a scene drawn by the graphics chip, a paper lantern
  afloat on dark water under the elven night, its light breathing (in for four seconds, out for six). On the far shore
  stands a landscape rendered in 3D in Blender: an imagined ancient city by night, its lamps lit and mirrored in the
  water. It is a speculative reconstruction, not a record of how the city looked.
  - The words, the one way back (the key or Esc), the thoughts key, the side key with the dove and the Now card's key
    are as before. A new key, "♪ Soft sound" ("♪ Son doux" in French), plays water, a soft chord that breathes with the
    light and now and then a harp, all made in the browser; it is off until it is turned on, and the choice is kept.
  - Carpe Diem's colours for version 3 (`palettes.js`: carpe): the elven night in its navy and gold; by day the same
    night at the blue hour.
  - The landscape travels in the page as one block (`cd-quiet-land`: four pictures as data: addresses, about 0.3 to
    0.7 MB, and their measures), read only when the screen first opens.
  - Minimal motion, Calm mode and the system's reduced motion hold the scene still. The screen is light on the device:
    it draws a small picture spread to the screen, twenty times a second at most, rests after five minutes untouched,
    and draws nothing while the page is hidden. Without a graphics chip it paints a still scene.
  - Vesta's page draws its parts again now and then (pass 1095), and the Now card's Quiet screen key was gone until the
    wiring's next round, up to two seconds later. It now comes back in the same frame.
* `p_builders.py`: the install kits carry build 1096.

Test (Playwright; WebGL through SwiftShader, its software drawing allowed for the test only):

* `tests/t_quiet96.js PAGE [--expect-bug] [--no-gl] [--shots DIR]`: 19 checks on 1096 (version 3 and the wiring; the
  landscape's block; the side key; the screen opened, its words, its sound key, its colours; the scene drawn, the
  landscape loaded, come in and drawn sharp; the screen dim; the blue hour by day; Esc and focus; French; Minimal
  motion; the Now card's key kept through Vesta's redraws; no page error). With `--expect-bug` on 1095: 3 checks.
