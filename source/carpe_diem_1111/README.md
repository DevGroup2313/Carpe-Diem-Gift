# Carpe Diem 1111

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1111 is made from build 1110 by `cd1111.py IN_1110.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects) and `release.py notes.json
ios REPO FULL_PAGE.html` (the iPhone and iPad repository, offline-ios).

* `p_labels111.py`, at the owner's word of 24 December 2026 ("Darken the labels"): **the small gold labels on the book cards
  by Day.** On the cards' cream page these labels read at 3.1 to 3.6 to 1, where 4.5 is the guide for words. By Day they
  are now deeper, each at one exact place in the page's rules:
  * the line above each title (`.bd2-eyebrow`), the names of the card's parts such as Theme and About (`.bd2-label`) and
    the heading of the questions to carry (`.bd2-gq-h`): from #9a7a2c to a deeper gold, #7a5a14;
  * the source under each epigraph (`.bd2-epi .c`): from #8a6f44 to a deeper sepia, #6b5433;
  * the cards' two faintest inks (`--cream-ink-3` and `--cream-ink-4` on `.lib-detail-page`), which draw their small
    sepia lines and the heading and numbers of the guiding questions: from #8a6f44 and #9a7a3f to #6b5433 and #735d36,
    the fourth still the paler of the two;
  * the words of the key that opens the full reading entry (`.bd2-fullbtn`): from #3a2c0e to #2c2108 on the gold key;
  * the lines of the cards that the Library's own rules colour as its headings on the dark shelf (those spaced at 0.16em
    or 0.14em, or at 0.1em in capitals), among them the Hidden Architecture card's top line: they were the Library's pale
    gold (rgb 218,166,88) in both looks, which read at 1.9 to 1 on the cream page; inside the cards they are now the
    deeper gold by Day, #7a5a14.

  By Night every one of these is as it was: the Night rules already give the labels, the epigraph's source and the key
  their own colours, the cards' Night inks are set by the cards' own Night rule, and the Library's pale gold for the lines
  it colours is restated for Night inside the cards (`body[data-theme="night"]`). The colours are given by the theme's
  rules, so the cards follow the look at once. The empty rating stars, a drawing and not words, are unchanged.
* `p_builders.py`: the install kits carry build 1111.
* `release.py`: as in pass 1110.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`) are those of pass 1110,
unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Tests (Playwright, invented data only):

* `tests/t_night111.js PAGE [--prev PREV_PAGE] [--shots DIR] [--size WxH]`: pass 1108's check of the cards, carried. For
  four cards (a Marathon book's card, the French edition of Les Misérables, the Hidden Architecture card and the study
  panel's reading card), by Day and by Night, in English and in French: by Day every word reads at 4.5 to 1 or more,
  scrolled from the card's head to its end (the empty rating stars are reported apart); by Night every line, the stars
  included; with `--prev` (build 1110), by Day the only colours that differ are those of the parts named above, each
  changed to its own deeper colour and to nothing else, and by Night every colour is 1110's; the seal of the Hidden
  Architecture card is gold by Night and dark ink by Day; the card follows the look at once, its labels taking the Night
  gold and the deeper Day gold without the card being drawn again; no error on the page.
* `tests/t_shelves111.js PAGE [--size WxH]`: the card of the first book on each of the Library's ten shelves, opened from
  the Library page: by Day every word at 4.5 to 1 or more, by Night every line; no error on the page.
* `tests/t_label111.js`, `tests/t_curric111.js`, `tests/t_about111.js`: the tests of passes 1110 and 1107, expecting build
  1111 (`t_label111 --prev` compares the Library's shelf label with build 1110's, value for value, by Day and by Night).

Results (build 1111): `t_night111` with `--prev` (build 1110) 73 of 73 at 1440 by 900 and 73 of 73 at 390 by 844: by
Day every word of the four cards reads at 4.70 or more at 1440 by 900 and 4.67 or more at 390 by 844, and only the
named labels and sepia lines differ from 1110's, each in its deeper colour (10, 11, 1 and 6 parts darker on the four
cards); by Night every colour is 1110's, the faintest line 4.89 to 1. `t_shelves111` 22 of 22 at each size: on the
first card of each of the ten shelves every word by Day reads at 4.67 or more and every line by Night at 4.84 or more.
`t_label111` with `--prev` (build 1110) 29 of 29 at each size (the shelf label is 1110's, value for value, by Day and
by Night). `t_curric111` 168 of 168 and `t_about111` 46 of 46 at each size. The empty rating stars, a drawing that
this pass does not change, read at 1.69 to 1.75 by Day. Builds: the install kits, the Fire tablet's APK and Windows
passed at their first attempt; the Mac app and the iPhone and iPad app waited for one of GitHub's Macs.
