# Carpe Diem 1092

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1092 is made from build 1091 by `cd1092.py IN_1091.html OUT.html`: once for the owner's full edition, and once for
the public sample's evaluation copy. The parts:

* `p_schedae92.py`: **the Schedae panel in the design of Ingenium's, in Carpe Diem's own colours.** The owner's words (28
  November 2026): "make the Tabula and Imago apps buttons smaller and the exact same size as their default shapes from
  Magister's dock"; asked whether she meant Carpe Diem's own Schedae panel, "Yes ... Please make the changes there too";
  then, shown the two keys at the dock's size: "Actually it looks weird now, please give it the same design as the Schedae
  panel from Ingenium and the rest of my other apps instead." Ingenium's panel is as she made it there (7.33, 17 November:
  the keys under its title taken away; "the gold jewelled new note button and the glossy look"), and Clavis's notes card
  follows it. So the two keys under the title (Tabula and Imago, each stretched across half the panel) are taken away:
  Tabula and Imago stay a press away on Magister's dock and every studio's bar, and a note still goes to Tabula with its own
  key. New note is a jewelled stone, Carpe Diem's own gold stone (the one its painter keeps for the curriculum's workspace
  key), with the dock stones' gold rim, depth, lift and sparkle (`.cd-sch-new`). Pin and Send to Tabula ("To Tabula" before,
  as Ingenium's) are Ingenium's glossy raised keys in Carpe Diem's blue wash, rising into place and lifting 3 px under the
  pointer, and Delete the same key with no wash, in Carpe Diem's quiet ink, at the right (`.cd-sch-btn`, by day and by
  night; still for the minimal motion). The Guide's and the tour's words that showed the two keys say what the panel holds
  now, in English and in French. What each key does is unchanged.
* `p_builders.py`: the install kits carry build 1092 (the owner's edition).

The public sample is kept in its repository only as its evaluation copy (made compact; see `source/evaluation`), so the
pass is made on that copy: the same edits, found by their pattern since the copy's names are one letter; the build record in
the page and in the copy's mark; and the integrity seal, made again. The committee demonstration is sealed with its access
code, which no repository holds; it stays at build 1090 until it is sealed again with the code. The iPhone and iPad
repository was not in reach of the session that made this build; `release.py notes.json ios REPO FULL_PAGE.html` brings it
to 1092.

Tests: `tests/t_panel.js PAGE [--expect-bug]` (no app keys under the title; New note Carpe Diem's gold stone, 26 px high,
gold rim, white Georgia; each note's Pin, Send to Tabula and Delete, raised, Delete at the right, a key rising 3 px under
the pointer; the Guide's and the tour's words, English and French; Send to Tabula still sending the note; no page error) on
both 1092 pages, and with `--expect-bug` on 1091, where it finds the old panel. Pass 1091's `tests/t_needle.js` on both 1092
pages, and `source/evaluation/t_eval.js` on the public sample served from its folder (the seal intact, its mark, every room;
its Tabula typing check reads empty on 1091 as on 1092).
