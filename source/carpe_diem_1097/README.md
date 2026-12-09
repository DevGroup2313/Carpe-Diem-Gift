# Carpe Diem 1097

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1097 is made from build 1096 by `cd1097.py IN_1096.html OUT.html LAND_DIR`, for the owner's full edition, and
written into the repositories by `release.py` (`notes.json`). `LAND_DIR` holds the cities for the Quiet Screen's far
shore as Ingenium carries them (its `source/build/thoughts/quiet_v3/lands`: each city's four pictures and its measures).

* `p_quiet97.py`: **the Quiet Screen, version 3.5**, the screen Ingenium, Phaistos and Clavis carry
  (`source/quiet_screen_v3/quiet_screen.html`, the same file as Ingenium's `thoughts/quiet_screen.html`, with 3.5's fix).
  - Its own Day look: in the Day theme the city across the water stands in the sun under a blue sky with white clouds,
    and the keys and the list of cities are pale and lit, with dark words. At night it keeps its stars, its lamps and
    its moon.
  - Every press answered, even while motion is held still (Minimal motion, Calm mode, the system's reduced motion): a
    press on the water spreads rings, a press on the lantern rocks it, and the scene moves for a few seconds before it
    rests again. The pointer leaves a wake on the water. Version 3.5: Carpe Diem writes its body's class at each press,
    and each write dressed the screen again, which stopped those few seconds after two or three frames; they now go on.
  - By day a press on the sky sends a flight of birds across it; at night it brings a falling star.
  - Nine cities instead of seven: Alexandria (still the first), Thebes, Babylon, Tenochtitlan, a Minoan town, Angkor,
    the elven valley, Númenor and Velaris, each by day and by night. Their blocks weigh about 4.6 MB together.
  - The wiring (pass 1062, 1096) keeps its side key, its words, its hooks and Carpe Diem's colours; only its list of
    cities is written again (`places.py`, with each city's line by day).
* `p_builders.py`: the install kits carry build 1097.

Test (Playwright; WebGL through SwiftShader, its software drawing allowed for the test only):

* `tests/t_quiet97.js PAGE [--shots DIR]`: 17 checks on 1097 (version and wiring; the nine cities' blocks; the side key;
  the screen at night on Alexandria, drawn and moving; the falling star; the Day look at once on a change of theme; the
  keys' dark words by day; the birds in their own layer; Minimal motion: the scene rests, a press is answered, then it
  rests again; two of the new cities by day; Esc; no page error). 17 of 17 pass on 1097.
