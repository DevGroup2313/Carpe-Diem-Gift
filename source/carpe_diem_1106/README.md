# Carpe Diem 1106

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1106 is made from build 1105 by `cd1106.py IN_1105.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects) and `release.py notes.json
ios REPO FULL_PAGE.html` (the iPhone and iPad repository, offline-ios).

* `p_curric106.py`, with the new words in `lm106.py`: **Les Misérables by Victor Hugo joins the curriculum, at the owner's
  word** (24 December 2026): "I also want the curriculum of Carpe Diem to be adjusted to include "Les Miserables" by Victor
  Hugo. Please make sure that the terms are properly adjusted, and that it properly added everywhere inside of the app". It is
  module nine of Term Four (id t4m9, a new id, so that no one's saved work moves), shown sixth, between Zola's Germinal and
  Dickens's A Tale of Two Cities. The curriculum orders its books by argument: Germinal's system crushing a whole class is
  answered by one conscience set against the law, before Dickens's revolution; the lecture says that the novel came out in
  1862, before Germinal, and why it is read after. It is read whole in English, with the French edition beside it for set
  passages, as Stendhal and Flaubert are read this term, and it has everything a Term Four French module has, in English and
  in French: the curriculum entry and its note, the epigraph, the four-week lecture, the Library's reading entry (three terms,
  three questions), the guiding questions, the French deep questions, a quiz of three with a writing check, the French lesson,
  the French edition on the Library's French shelf, and the novel's people known to the tutor by name. The only words quoted
  from Hugo are two short phrases of his French preface (1862), in French, in the French lecture; the English paraphrases. So
  that the terms read true: Zola's thread leads to Hugo, and Hugo's to Dickens (the Library's reading entry in both languages,
  and the entry kept beside it); Term Four's lecture arc, in both languages, and its seminar deck in the Author Studio name
  Hugo; the Hawthorne lecture's review of the term, in both languages, names Hugo's convict between Zola and Dickens; every
  count of the curriculum says forty-one modules (quarante et un in French): the Curriculum's heading, the Guide, the
  gradebook's note, the tour. Term Three's Hugo (Notre-Dame de Paris) keeps its place, and the owner's Hidden Architecture
  essay is not touched. Every edit is made at one exact place, found exactly once, or the pass stops.
* `p_semfr106.py`: **the term seminar's module slides in French.** The seminar room's opening lecture for a term gives each
  module a slide from its reading entry, whose words are in French too, but the slides took only the English, so a French
  reader met English slides in a French lecture, for every module of every term. They now take the French when the app is in
  French, as the Library's book card does. Found while checking the new module.
* `p_builders.py`: the install kits carry build 1106.
* `release.py`: as in pass 1105.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`) are those of pass 1105,
unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Tests (Playwright, invented data only):

* `tests/t_curric106.js PAGE [--shots DIR] [--size WxH] [--only day-fr]`: first, that every structure of the new module has
  the same parts as Zola's, its neighbour, and that the curriculum has forty-one modules; then, by Day and by Night, in English
  and in French: Term Four's order, and the row's title with its French mark; the count in words; the key term in the
  glossary; the open module's two books and note (opened by a real click); the Lesson room (by a real click) with the whole
  lecture and the French card, and week one's plan and guiding question; Hugo's seminar slide, sixth of nine, in the language,
  and every module's slide in every term in the language (all 41); the seminar room's order; the novel on the Term IV shelf
  and the French edition on the French shelf, and both cards in the language; the quiz's first question; the tutor (Javert,
  Jean Valjean, and another Marius not taken for Hugo's); and how every line reads in the open module, the Lesson room and its
  first week, both book cards scrolled to their end, and the quiz, against the colour really drawn behind it (read from
  photographs once the room is still, lines that another part of the page covers left out): every sentence written for the
  module at 4.5 or more, unless the room draws it in its own fainter style for every module, and nothing drawn fainter than in
  the same room for the neighbouring module (Zola's; for the French edition's card, Le Rouge et le Noir's); no page error.
  143 of 143 pass at 1440 by 900, and 143 of 143 at an iPhone's screen size (`--size 390x844`). It lists, without failing them,
  the rooms' own small words below 4.5, the same before this pass and for every module: the book cards' gold headings and
  kicker (about 3.1 to 3.5), the grey hints "ouvrir ↗", "Français · pour ce texte" and "Question 1 of 5" (about 2.9 to 3.0 by
  Day), the gold "Play as narrated lecture" key (1.9 by Day), the French card's slate title (3.6 by Day), the chosen tab in
  gold (3.5 by Day, 4.0 by Night) and the blue week tabs (4.4 by Day).
* `tests/t_about106.js PAGE [--shots DIR] [--size WxH]`: pass 1105's About test with the build it expects moved to 1106 (the
  About panel is unchanged by this pass). 46 of 46 pass at 1440 by 900 and 46 of 46 at 390 by 844.
