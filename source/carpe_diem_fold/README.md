# Carpe Diem's side bar, folded away (in preparation)

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

The owner's list asks for the foldable side bar in Carpe Diem, like the Forge's. This is the part that makes it, kept here until the owner has
seen it; it then goes into Carpe Diem's next pass (it is written for the page of build 1114 and carries no number of its own).

* `fold.css`, `fold.js`: a small arrow key beside the head of the side bar. One press puts the bar away and gives its place to the page,
  which then stands in the middle of the window; the same key, now at the left edge, brings the bar back. The key has the shape and the
  shadows measured on the Forge's key, by Day, by Night and in Folio, rises under the pointer, and lies flat when Display's Depth is Flat.
  The choice is kept on the device (`cd.rail.v1`). With Navigation: Top, and in a window 980 pixels wide or less, there is no key and
  nothing changes. While a card of the guided tour is on the page the bar stands open, because the tour points at its rows.
* `p_fold.py`: `apply(p, full)`, a part for a pass's `PARTS` (`source/carpe_diem_1114/cd1114.py` shows how parts are applied). It also
  writes one sentence on the key, in English and in French, in Display's Navigation, in the guided tour and in the Guide.
* `tests/t_rail.js PAGE [--prev PAGE_BEFORE] [PICTURES]`: 146 checks on eight window sizes, in both languages and all four looks: where the
  key stands, the pointer, the keyboard and a finger, a restart, the eight pages, the contrast, the tour, and that with the bar open the
  page and the bar stand exactly as in the page before.
