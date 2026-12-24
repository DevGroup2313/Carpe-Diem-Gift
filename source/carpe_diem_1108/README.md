# Carpe Diem 1108

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1108 is made from build 1107 by `cd1108.py IN_1107.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects) and `release.py notes.json
ios REPO FULL_PAGE.html` (the iPhone and iPad repository, offline-ios).

* `p_night108.py`, **the book cards' own Night look**, at the owner's word (24 December 2026): "I want the book cards to have
  a Night mode look instead of having the same cream and bright card colour on Night mode against a dark screen".
  * Until now a book card kept its cream page by Night: the Night rule for the card's page set its inks back to the Day ones
    on purpose, so the card stayed one bright cream sheet in its leather frame over the dark Library.
  * By Night the page is now a dark page by lamplight, in the Library's dark academia: a warm umber ground (#241e17 to
    #1a1611) with a faint glow of gold at its head and a fine gilt line inside its edge; the words in warm ivory and
    parchment; the eyebrow, the labels, the rule and its ornament in gold leaf; the epigraph in parchment with a gilt edge;
    the drop cap in copper rose; the questions in a box of translucent gold; the stars in gold; the Mark as read key edged
    in gold; the Close the book key in leather with a gilt edge. The leather frame of each card is kept as it is.
  * The same Night look is given to the other cards drawn on the same page: the Library's Hidden Architecture card (its
    seal, in dark ink by Day, is drawn in gold by Night, where dark ink would vanish) and the reading card at the head of a
    Marathon book's study panel.
  * By Day nothing changes. The colours written into the card's code are now read through CSS variables whose fallback is
    the Day colour, and the variables are given only by Night, so the card follows the look at once (by hand, by Auto, or at
    rest) without being drawn again.
* `p_builders.py`: the install kits carry build 1108.
* `release.py`: as in pass 1107.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`) are those of pass 1107,
unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Tests (Playwright, invented data only):

* `tests/t_night108.js PAGE [--prev PREV_PAGE] [--shots DIR] [--size WxH]`: by Day and by Night, in English and in French,
  four cards (a Marathon book's card, the card of the French edition of Les Misérables, the Hidden Architecture card and the
  study panel's reading card): by Night the page is dark and every line on the card reads at 4.5 or more, scrolled from its
  head to its end; by Day the page is the cream page it was and, with `--prev` (build 1107), every colour of every part of
  each card is the one it was; the seal is gold by Night and dark by Day; a card left open follows the look at once when
  the look is turned to Night and back; no error on the page.

Results (build 1108): `t_night108` with `--prev` 57 of 57 at 1440 by 900 and 57 of 57 at 390 by 844. The faintest line by
Night is 4.89 (the French edition's card); by Day the lines below 4.5 are those of build 1107, unchanged (the gold labels
about 3.1 to 3.6, the empty stars about 1.7).
`t_curric108` 168 of 168 at 1440 by 900 and 168 of 168 at 390 by 844; `t_about108` 46 of 46 at each size. Build 1108's pictures
at 390 by 844 showed the side keys standing over the Hidden Architecture card by Day and by Night, as in the builds before;
pass 1109 puts the card above them.
