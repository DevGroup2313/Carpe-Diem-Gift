# Carpe Diem 1093

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1093 is made from build 1092 by `cd1093.py IN_1092.html OUT.html`: once for the owner's full edition, and once for
the public sample's evaluation copy. The parts:

* `p_papers93.py`: **the four wisteria papers, and Primrose's night in champagne taupe.** The owner's words (28 November
  2026), of Clavis's sticky notes: "I really like the colour swatches of the sticky notes, please make it the standard colour
  palette and please push it everywhere also to all of my apps, just replace the mustard yellow night mode look for Clavis'
  night mode dressing and just add the new wisteria shades without changing the other apps established sticky notes colours."
  Asked whether that meant keeping each app's own papers, adding the four new shades and giving the mustard night paper Clavis's
  champagne taupe, her answer: "Yes please continue working on my requests." So the six papers (Foolscap, Primrose, Inkwell,
  Claret, Laurel, Vespers) keep their day shades and their nights, except Primrose's night, the olive bronze (#3a3a1e), which is
  now Clavis's champagne taupe (#423833, edge #24201d). Four papers join them with Clavis's names, shades and nights: Hydrangea
  (periwinkle; deep periwinkle by night, #24263f), Orchid (orchid pink; dark orchid, #38213a), Lilac grey (lilac grey; slate
  lilac, #2c2833) and Wisteria (wisteria; deep wisteria, #31234a). Each has Carpe Diem's way with a paper by day, Clavis's shade
  at its top deepening a little to its foot. The swatches stand in two rows: the six she knows, then the four new ones. The
  paper's name over a swatch and its day and night words (English and French), the guide's tip that names the papers and the
  tour's card on the night papers say so. The papers are kept in four places, each edited: the main list (`STICKY_COLORS`), the
  floating windows' notes (`cd-mod-sticky`), and the two night maps (`cd-sn-night-paper` and `cd-mod-notedress`).
* `p_builders.py`: the install kits carry build 1093 (the owner's edition).

The public sample is kept in its repository only as its evaluation copy (made compact; see `source/evaluation`), so the
pass is made on that copy: the same edits, found by patterns that read both forms (the compact copy writes its French with
the letters themselves, the owner's edition with escapes); the build record in the page and in the copy's mark; and the
integrity seal, made again. The committee demonstration is sealed with its access code, which no repository holds; it stays
at build 1090 until it is sealed again with the code. The iPhone and iPad repository (`offline-ios`), at 1090, is brought to
1093 by `release.py notes.json ios REPO FULL_PAGE.html`.

Tests: `tests/t_papers.js PAGE [--expect-bug]` (ten papers in two rows, named; each new paper's day shade and deep night;
Primrose's champagne taupe by night; the six others as before, by day and by night; the name over a new swatch with its day
words; the guide's tip and the tour's card in English and French, nothing left of the olive bronze; no page error): 26 checks
on both 1093 pages, and with `--expect-bug` on 1092 (13 checks: six papers, the olive bronze). Pass 1092's `tests/t_panel.js`
on both 1093 pages (9 checks each), and `source/evaluation/t_eval.js` on the public sample served from its folder.
