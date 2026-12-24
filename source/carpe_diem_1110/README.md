# Carpe Diem 1110

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1110 is made from build 1109 by `cd1110.py IN_1109.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects) and `release.py notes.json
ios REPO FULL_PAGE.html` (the iPhone and iPad repository, offline-ios).

* `p_label110.py`, at the owner's word of 24 December 2026 ("Give it a Day look"): **the Library's shelf label by Day.** The
  label that names a book when the pointer rests on its spine (`#lib-preview`: the ornament, the title, the author and a
  short note) was dark leather and gold in both looks. By Day it is now the book cards' cream page, in the colours the cards
  already use by Day: the page's gradient (#f6efdf to #efe6d0) with its faint inner shade, a fine sepia edge, the title in
  the cards' deep ink (#2a2018), the author in their sepia (#5a4222), the note in a deeper brown (#7a5a2f), and the
  ornament in their gold (#9a7a2c), without the glow it has by Night; its little arrow is the page's colour, below the label
  and above it. Each word reads at 4.5 to 1 or more on both ends of the page (the title 12.8, the author 7.5, the note 5.1
  on the paler end), and the ornament at 3.25 (a small drawing). By Night the label keeps its dark leather, its gilt edge
  and its gold, value for value. The colours are given by the theme's own rule (`body[data-theme="night"]`), so the label
  follows the look at once, chosen by hand or turned by Auto, while it is shown and nobody touches anything. The label's
  shape, size, type and place are unchanged.
* `p_builders.py`: the install kits carry build 1110.
* `release.py`: as in pass 1109.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`) are those of pass 1109,
unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Tests (Playwright, invented data only):

* `tests/t_label110.js PAGE --prev PREV_PAGE [--shots DIR] [--size WxH]`: with the mouse brought to rest on a real spine of
  the shelf, by Day the label is the cards' cream page, its arrow the page's colour above and below, the ornament without
  glow, every word at 4.5 to 1 or more and the ornament at 3 or more on both ends of the page, and its shape, size, type and
  place those of PREV_PAGE (only its colours changed); by Night every value of the label, its words, its ornament and both
  its arrows is PREV_PAGE's; no colour of the label is the same by Day and by Night; with the label shown and nothing
  touched, it changes at once when Dark and then Light are chosen as the theme menu chooses them, and when Auto follows the
  device from light to dark and back; the label stays inside the screen; no error on the page.
* `tests/t_night110.js`, `tests/t_curric110.js`, `tests/t_about110.js`: the tests of passes 1109, 1108 and 1107, expecting
  build 1110 (`t_night110 --prev` compares every colour of every book card by Day with build 1109).

Results (build 1110): `t_label110` with `--prev` (build 1109) 30 of 30 at 1440 by 900 and 30 of 30 at 390 by 844 (by Day
only the label's colours differ from 1109's; by Night no value differs; the label follows Dark, Light and Auto at once);
`t_night110` with `--prev` (build 1109) 57 of 57 at each size, every colour of the book cards by Day the same as 1109's and
the faintest line by Night 4.89, as in 1109; `t_curric110` 168 of 168 at each size; `t_about110` 46 of 46 at each size.
Builds: the install kits, the Fire tablet's APK, Windows and the Mac app passed at their first attempt; the iPhone and iPad
app waited for one of GitHub's Apple silicon Macs.
