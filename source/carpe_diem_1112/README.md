# Carpe Diem 1112

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1112 is made from build 1111 by `cd1112.py IN_1111.html OUT.html`, for the owner's full edition, and written
into the repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects) and
`release.py notes.json ios REPO FULL_PAGE.html` (the iPhone and iPad repository, offline-ios).

* `p_label112.py`, at the owner's word of 24 December 2026 ("For the labels, I choose deep navy, please build it into
  the app and push it everywhere"): **the Library's shelf label by Night in deep navy.** Asked to see the label in
  navy blue instead of brown by Night, the owner was shown it over the real shelf in its brown leather and in two
  navies, and chose the first. By Night the label (`#lib-preview`) is now #1e2d4e at its head to #131e37 at its foot,
  in place of the brown leather (#241813 to #180f08), and its little arrow takes the navy's colour at the end it
  stands on (#131e37 below the label, #1e2d4e above it). The gilt edge, the shadow, the gold ornament with its glow,
  the title (#f3e2a8) and the author (#cbb274) are as they were; the short note under the author is a lighter gold
  (#b39d64, was #9a854f), so that it reads at 4.5 to 1 or more on the navy. On the paler end of the navy the title
  reads at 10.55, the author 6.59, the note 5.14 and the ornament 7.83 to 1. By Day the label is the cards' cream page
  of 1110, unchanged. The colours are given by the theme's rule (`body[data-theme="night"]`), so the label follows the
  look at once, by hand, by Auto or at rest. Each edit is made at one exact place, found once, or the pass stops.
* `p_builders.py`: the install kits carry build 1112.
* `release.py`: as in pass 1110.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`) are those of pass
1111, unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Tests (Playwright, invented data only):

* `tests/t_label112.js PAGE --prev PREV_PAGE [--shots DIR] [--size WxH]`: pass 1110's check of the shelf label,
  carried, with the pointer resting on a real spine of the shelf: by Day every value of the label, its words, its
  ornament and both its arrows is build 1111's; by Night the label is the deep navy, its arrow the navy's colour above
  and below, its note the lighter gold, and every other value is build 1111's, value for value; every word reads at
  4.5 to 1 or more on both ends of the label in each look, the ornament at 3 or more; no colour of the label is drawn
  the same by Day and by Night; the label follows Dark, Light and Auto at once while it is shown; it stays inside the
  screen; no error on the page.
* `tests/t_night112.js PAGE [--prev PREV_PAGE] [--shots DIR] [--size WxH]`: pass 1108's check of the book cards,
  carried: by Day every word at 4.5 to 1 or more, by Night every line; with `--prev` (build 1111), by Day and by Night
  every colour of the four cards is 1111's (the cards are unchanged in this pass).
* `tests/t_shelves112.js`, `tests/t_curric112.js`, `tests/t_about112.js`: the tests of passes 1111 and 1107, expecting
  build 1112.

Results (build 1112): `t_label112` with `--prev` (build 1111) 33 of 33 at 1440 by 900 and 33 of 33 at 390 by 844: by
Night the label is the deep navy (#1e2d4e to #131e37) with its arrow in the navy's colour above and below, and its
words read on the paler end of the navy at 10.55 to 1 (the title), 6.59 (the author) and 5.14 (the note, in the
lighter gold), the ornament at 7.83; by Day every value is 1111's (the title 12.82 to 1, the author 7.55, the note
5.07, the ornament 3.25); the label turned navy at once when Dark was chosen by hand and when the device turned dark
under Auto. `t_night112` with `--prev` (build 1111) 73 of 73 at each size: by Day and by Night every colour of the
four cards is 1111's; by Day every word reads at 4.70 or more at 1440 by 900 and 4.67 or more at 390 by 844, by Night
every line at 4.89 or more. `t_shelves112` 22 of 22 at each size (by Day every word at 4.67 or more, by Night every
line at 4.84 or more). `t_curric112` 168 of 168 and `t_about112` 46 of 46 at each size. The empty rating stars, a
drawing that this pass does not change, read at 1.69 to 1.75 by Day. Builds: the install kits, the Fire tablet's APK,
Windows and the iPhone and iPad app passed at their first attempt; the Mac app waited for one of GitHub's Macs.
