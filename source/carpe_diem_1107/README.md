# Carpe Diem 1107

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1107 is made from build 1106 by `cd1107.py IN_1106.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects) and `release.py notes.json
ios REPO FULL_PAGE.html` (the iPhone and iPad repository, offline-ios).

* `p_fix107.py`, two corrections found in the pictures of build 1106's checks:
  * **the French edition of Les Misérables named apart.** Build 1106 wrote the module's French edition "Les Misérables
    (Victor Hugo, French edition)", so its title alone was the novel's own, and the module's two book keys (in its row of
    the Curriculum, in its Lesson room and in each week) both read "Open Les Misérables book card" ("Ouvrir la fiche : Les
    Misérables" in French). It is now written as Flaubert's is, "Les Misérables, French edition", with Victor Hugo as its
    author, so its key reads "Open Les Misérables, French edition book card"; in French the two books read "Les Misérables
    (édition anglaise)" and "Les Misérables (édition française)", as Madame Bovary's and Le Rouge et le Noir's do. The
    edition's entry on the French shelf takes the new name; its words do not change, and its place on the shelf keeps its
    id, so nothing kept against it moves.
  * **the French week labels spaced.** The French words gave "cur.week" twice, "Semaine " for the week labels and, later in
    the same table, "Semaine" for the Today and Week switch of the agenda; the later one won, so in French every module's
    week tabs and headings read "Semaine1". The switch now has a word of its own (`cur.weekView`), and the labels read
    "Semaine 1". In the Lesson room's list of the four weeks the label's box now grows with its word and keeps it on one
    line (in English it stays 46 pixels wide, as before).
* `p_builders.py`: the install kits carry build 1107.
* `release.py`: as in pass 1106.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`) are those of pass 1106,
unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Tests (Playwright, invented data only):

* `tests/t_curric107.js PAGE [--shots DIR] [--size WxH] [--only day-fr]`: build 1106's test of the Les Misérables module (its
  data, every room it appears in, by Day and by Night, in English and in French, and how every line reads against the colour
  drawn behind it), with the edition under its new name, and these checks added: the module's two book keys read differently,
  in its row and in its Lesson room, in both languages; in French the two editions are named apart; the Lesson room's tabs
  read "Week 1" to "Week 4" ("Semaine 1" to "Semaine 4"); its list of the four weeks keeps each label on one line; week one's
  heading reads "Week 1 ·" ("Semaine 1 ·"); the French edition's card is titled with its own name.
* `tests/t_about107.js PAGE [--shots DIR] [--size WxH]`: pass 1106's About test with the build it expects moved to 1107 (the
  About panel is unchanged by this pass).

Results (build 1107): `t_about107` 46 of 46 at 1440 by 900 and 46 of 46 at 390 by 844. `t_curric107` 164 of 168 at each
size; the four that failed at each size were the test's own: in French the Lesson room's subtitle now reads the two books'
French titles, which the test did not yet count among the module's own words, so in French it measured none of the
module's lines there (by Day and by Night). The test now counts the books' French titles; run again alone, the French
checks pass 59 of 59 by Day and 59 of 59 by Night, at both sizes.
