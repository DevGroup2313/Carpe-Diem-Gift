# Carpe Diem 1109

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1109 is made from build 1108 by `cd1109.py IN_1108.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects) and `release.py notes.json
ios REPO FULL_PAGE.html` (the iPhone and iPad repository, offline-ios).

* `p_fix109.py`, two corrections found while checking build 1108:
  * **the Hidden Architecture card above the side keys.** The card is drawn inside the Library's own section, in the page's
    scrolling layer (`#cd-scroll`, stacked at 1); the side keys (the reminders bell, the Quiet Screen dove, the thought, the
    theme, the horoscope and the sticky notes keys, the dock's handle and the seal) stand above that layer, at 9150, so they
    were drawn over the card: on a phone, where the card spans the screen, they covered the end of its lines, by Day and by
    Night. A book card is drawn in the page's modal layer (9600), above them. While the Hidden Architecture card is open and
    the Library is shown, the page now carries the class `cd-arch-open` and the scrolling layer stands at 9500, under the
    modal layer and the pinned notes (9700), so the card covers the side keys as a book card does. When the card is closed,
    or the Library left, the layer is at 1 again and the side keys are back. The card, its place and its look are unchanged,
    by Day and by Night.
  * **"Studied alongside" in French.** The line under a companion book joined "de" to the primary book's title as it stood:
    "Étudié aux côtés de Les Misérables", "de Le Rouge et le Noir", "de Histoires". It now joins "de" to the title's own
    article and elides it before a vowel or a mute h, as French does: "des Misérables (édition anglaise)", "du Rouge et le
    Noir (édition anglaise)", "du Procès", "du Prince", "des Métamorphoses", "d’Histoires"; "de La Poétique" and "de
    L’Iliade" stay as French writes them. One helper (`cdStudiedAlongside`) writes the line for the two places that show it,
    the book card and the Library's open card. English is unchanged.
* `p_builders.py`: the install kits carry build 1109.
* `release.py`: as in pass 1108.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`) are those of pass 1108,
unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Tests (Playwright, invented data only):

* `tests/t_fix109.js PAGE [--shots DIR] [--size WxH]`: by Day and by Night, with the Hidden Architecture card open, every side
  key shown at that size is under the card, and every point of the card's text, where it is drawn, is the card's own; closed
  with its Close key, the side keys are on top again and the page carries no mark of the card; the Library left with the
  card open, the side keys are on top again, and the Library shown again, the card is there again above them; in French the
  French edition's card and the Library's open card read "Étudié aux côtés des Misérables (édition anglaise)", in English
  "Studied alongside Les Misérables"; no companion book's French line reads "de Le", "de Les" or "de" before a vowel, and
  Herodotus reads "d’Histoires"; no error on the page. Run on build 1108 at 390 by 844, its side key checks fail, as they
  should.
* `tests/t_night109.js`, `tests/t_curric109.js`, `tests/t_about109.js`: the tests of passes 1108 and 1107, expecting build
  1109 (`t_night109 --prev` compares every colour by Day with build 1108).

Results (build 1109): `t_fix109` 22 of 22 at 1440 by 900 and 22 of 22 at 390 by 844 (run on build 1108 at 390 by 844, its
side key checks fail, as they should); `t_night109` with `--prev` (build 1108) 57 of 57 at each size, every colour by Day
the same as 1108's and the faintest line by Night 4.89, as in 1108; `t_curric109` 168 of 168 at each size; `t_about109` 46
of 46 at each size. Builds: the install kits, the Fire tablet's APK, Windows, the Mac app (the first since build 1103: the
Mac builds of 1104 to 1108 found none of GitHub's Apple silicon Macs free) and the iPhone and iPad app all passed.
