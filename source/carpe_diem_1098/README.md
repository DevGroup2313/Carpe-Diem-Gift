# Carpe Diem 1098

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1098 is made from build 1097 by `cd1098.py IN_1097.html OUT.html`, for the owner's full edition, and written into
the repositories by `release.py` (`notes.json`).

* `p_quiet98.py`: **the Quiet Screen, version 4.0**, the screen Ingenium, Phaistos and Clavis carry
  (`source/quiet_screen_v3/quiet_screen.html`, the same file as Ingenium's `thoughts/quiet_screen.html`).
  - It can be explored: drag to look along the city; scroll or pinch to come closer, and press twice quickly to come
    closer still; the arrow keys, + and − do the same, and 0 brings back the whole view.
  - Every part answers a press: the land (by night its lights brighten round the place; by day its windows catch the
    sun and birds rise), the water, the sky and the lantern.
  - A small diamond key at the top right opens a panel with its own Day look and Night look: the light (by the hour, or
    dawn, morning, noon, afternoon, golden hour or dusk by day; moonrise, moonlight or deep night by night), the view,
    the city, the sky (how the clouds drift; birds by day, falling stars by night) and the screen (the words on it,
    whether it keeps moving, its soft sound and how loud). The choices are kept.
  - The wiring is kept; the panel's words are added to its English and French lists (`places.py`, `_CTL`). The nine
    cities are the same as in 1097.
* `p_builders.py`: the install kits carry build 1098.

Test (Playwright; WebGL through SwiftShader, its software drawing allowed for the test only):

* `tests/t_quiet98.js PAGE [--shots DIR]`: the Quiet Screen 4.0 in 1098 (the version and the wiring; the screen opens;
  the corner key and its panel in English and in French; a drag turns the view; the wheel comes closer and the home key
  brings back the whole view; a light chosen is kept; Esc closes the panel, then the screen; no page error). 25 of 25
  pass on 1098. One check counts the frames drawn in 1.2 seconds: on a test machine busy with other work its software
  drawing can fall below that pace, so run it on an idle machine.
