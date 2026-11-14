# Carpe Diem 1091

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1091 is made from build 1090 by `cd1091.py IN_1090.html OUT.html`: once for the owner's full edition, and once for
the public sample's evaluation copy. The parts:

* `p_still91.py`: **the Library's Thread shows its needle points again.** The owner's words (14 November 2026): "The
  needle or thread, should be the visuals on the Thread tab inside of the library, its the golden thread with the needle
  points on the left side of the page next to the books' spines." Pass 1070's resting step (`cd-1070-still`) looks at each
  endless animation every 1.5 s and holds still (`data-cd-hush`) what cannot be seen; it counted an element of no size as
  unseen. A knot of the Thread (`.thread-knot`, 10 by 10 pixels) starts at scale 0 and grows in with an animation of its
  own (`knotPop`, after 0.6 s), and its twinkles start at nothing too; at the first look they had no size, so they were
  held at nothing and never appeared (on build 1090, two of the three knots in view; one that grew before the first look
  moved). An element that has a box of its own but is drawn at no size is now judged by the place of the nearest element
  around it that has a size. An element with no box at all, such as a room's frame shut to nothing, is unseen as before,
  and what is out of view is still held still.
* `p_builders.py`: the install kits carry build 1091 (the owner's edition). It now finds the repository from its own place
  (two folders up from this folder), not from a fixed path.

The public sample is kept in its repository only as its evaluation copy (made compact; see `source/evaluation`), so the
pass is made on that copy: the same edit, found by its pattern since the copy's names are one letter (the new name, `up`,
is used by neither script); the build record in the page and in the copy's mark; and the integrity seal, whose core is
unchanged, so its fingerprint stays. The committee demonstration is sealed with its access code, which no repository
holds; it stays at build 1090 until it is sealed again with the code. The iPhone and iPad repository was not in reach of
the session that made this build; `release.py notes.json ios REPO FULL_PAGE.html` brings it to 1091.

Tests: `tests/t_needle.js PAGE [--expect-bug]` (the knots in view grow, are not held still and move; their twinkles
show; with the Library left, what cannot be seen is held still again; no page error) on both 1091 pages, and with
`--expect-bug` on both 1090 pages, where it finds the fault. Pass 1070's `tests/t_still.js` on the owner's edition, all
of it passed, a room's frame shut to nothing among it (served from a folder at http://127.0.0.1:8765/).
