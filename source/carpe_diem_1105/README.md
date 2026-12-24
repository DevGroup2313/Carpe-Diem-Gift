# Carpe Diem 1105

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1105 is made from build 1104 by `cd1105.py IN_1104.html OUT.html`, for the owner's full edition, and written into the
repositories by `release.py notes.json gift REPO` (the page itself copied into the three projects) and `release.py notes.json
ios REPO FULL_PAGE.html` (the iPhone and iPad repository, offline-ios).

* `p_about105.py`: **one sentence of the About panel made true again, at the owner's word.** Build 1104 restored the panel as
  the owner wrote it before build 1060; its opening paragraph said "There are no notifications, no accounts, and nothing to
  sign in to". Two parts of the app qualify that sentence: the Reminders panel's Desktop alerts (off until turned on) and,
  since build 1086, a sign-in of one's own choosing that seals on the device everything Carpe Diem keeps there (off until
  turned on). Asked whether to keep the sentence or adjust it, the owner answered (24 December 2026): "Adjust that sentence".
  The sentence keeps the owner's words and their order and gains two conditions: "There are no notifications unless you turn
  on desktop alerts, no accounts, and nothing to sign in to unless you choose to protect your copy with a password of your
  own; the app runs entirely on your own device and keeps your work with you." In French: "Aucune notification, sauf si vous
  activez les alertes de bureau, aucun compte, et aucune connexion, sauf si vous choisissez de protéger votre exemplaire par
  un mot de passe bien à vous; l'application fonctionne entièrement sur votre appareil et garde votre travail avec vous."
  "No accounts" stays: the sign-in belongs to the copy alone and is no account with anyone. Nothing else in the panel changes:
  the part stops unless the panel it starts from is 1104's (SHA-256 a56c7d496ec2e686...) and the panel it leaves is the one
  checked (314bdac8205b1213...). The panel's Day and Night looks are unchanged.
* `p_builders.py`: the install kits carry build 1105.
* `release.py`: as in pass 1104, and its `ios` step now also brings up the version that step 14 of the iPhone and iPad
  README.txt tells you to look for (pass 1104's `repo_ios104.py` had written it once by hand).

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`'s `trust`, `qs_credit.py`, `repo_gift.py`) are those of pass 1104,
unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Test (Playwright):

* `tests/t_about105.js PAGE [--shots DIR] [--size WxH]`: the build is 1105; by Day and by Night, in English and in French,
  the opening sentence reads with its two conditions and its earlier wording is gone; the five paragraphs read as build 1059
  had them, from their first words to their last; none of the shorter wordings of builds 1060 to 1103 is left; the title, the
  headings, the quotation and the closing line are kept; the build line names 1105; every heading and paragraph, and the
  build line, reads at a contrast of 4.5 or more against the colour really drawn behind it; the panel scrolls to the end of
  the creator's paragraph with the closing line in view below it, and no scroll bar shows; the close key shuts it; no page
  error. 46 of 46 pass on 1105, at 1440 by 900 and at an iPhone's screen size (`--size 390x844`).
