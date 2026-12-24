# Carpe Diem 1104

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1104 is made from build 1103 by `cd1104.py IN_1103.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects).

The owner's words (24 December 2026): "I want my old About page restored for Carpe Diem please. I want it to properly reflect
my app in my own words."

* `p_about104.py`: **the About panel in the owner's own words again.** Pass 1060 (29 October 2026, `source/carpe_diem_1060/
  p_about.py`) cut five of the panel's paragraphs to about half their length. This part puts them back as build 1059 had them
  (commit 7412505), word for word, in English and in French: what Carpe Diem is, the seal, what runs on your device, how Carpe
  Diem teaches, and about the creator. Nothing else in the panel changed after 1059 (its headings, the quotation, the closing
  line and their order are the same in 1059, 1060 and 1103), so the panel's code (`openAbout`) is now build 1059's, byte for
  byte: the part stops unless the panel it starts from is that of 1060 to 1103 (SHA-256 2aa5e12a0080f0d5...) and the panel it
  leaves is that of 1059 (a56c7d496ec2e686...). The panel's Day and Night looks are unchanged: they are the panel's own, as in
  1059 and since.
* `p_builders.py`: the install kits carry build 1104.
* `repo_ios104.py notes.json REPO FULL_PAGE.html`: **the full edition into the iPhone and iPad repository** (offline-ios), in
  place of the committee demonstration of build 1058 that it held since 19 October 2026, as the owner asked in October ("I
  want the full version of the Carpe Diem for my iphone and ipad, not the demo version"; pass 1060 wrote the change, but no
  session could reach the repository until now). The app's version is notes.json's ios_version (2026122401) in BUILD_INFO.txt,
  the Xcode project and, through the project, Info.plist; README.txt takes the build line release.py's ios() reads, so every
  later pass brings the repository up with `release.py notes.json ios REPO FULL_PAGE.html`.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`, `release.py`) are those of
pass 1103, unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Test (Playwright):

* `tests/t_about104.js PAGE [--shots DIR]`: the build is 1104; by Day and by Night, in English and in French, the five
  paragraphs read as build 1059 had them, from their first words to their last; none of the shorter wordings is left; the
  title, the headings, the quotation and the closing line are kept; the build line names 1104; every heading and paragraph,
  and the build line, reads at a contrast of 4.5 or more against the colour really drawn behind it (read from a photograph of
  the panel with its words made see-through); the panel scrolls to the end of the creator's paragraph with the closing line
  in view below it, and no scroll bar shows; the close key shuts it; no page error. 38 of 38 pass on 1104, at 1440 by 900 and
  at an iPhone's screen size (`--size 390x844`, on the iPhone and iPad project's page).
