# Carpe Diem 1117

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1117 brings The page, a new room of the Author Studio. The owner's words (27 December 2026): "I want to be able to edit and
update all of my apps in the same way as its done on the Offline Project's Author Studio", and "I want each app to have their own
independant Author Studio that just works and behaves in the same manner". Shown first as pictures by Day and by Night; built on
her word: "Build all three".

## What changes

* **The page** (`p_page117.py`, `page_cd.js`, `page_cd.css`), Carpe Diem's own copy, in Start here after The Editor. Any part of
  the page in view lifts under the pointer (flat at rest, popped out under it, sinking when pressed) and is chosen on a press: it
  wears a ring, Carpe Diem's teal by Day and its gold by Night, never a light fill. A raised bar beside it rewrites it where it
  stands, copies, cuts, pastes, deletes or moves it, chooses the part around it, adds after it, or changes its look (size, weight,
  alignment, colour, with colours of their own by Day and by Night). The Look panel opens below the bar where there is room and above
  it where there is not, so it never covers the bar's keys. The Studio steps aside to the right while the room is on, so the page
  stays in view; the page's floating keys stand beside it.
* **Kept as the Studio keeps everything.** The changes are a new key of the Studio's store (`page`), so the Studio's own log records
  each one with its Undo, its saved versions hold them, Export all carries them, and `applyAll()` lays them again after an Undo, a
  version brought back or an import. Carpe Diem draws its pages again often: when a laid change's part leaves the page, every change
  is laid again on the new one; a change whose part is not there yet waits and is tried again as parts arrive.
* **A part is known by its section, its place there and the words it was built with** (or its own name, where it has one), so a
  change never lands on another part. A heading or the line under it that the Interface room names (`head-*`, `sub-*`) is rewritten
  in the Interface room's own store, so the two rooms never pull against each other. A look is laid with its own priority, so Carpe
  Diem's firmer rules (its Night headings among them) never hide it, and As built gives the part back the look Carpe Diem drew.
* **Escape** ends a rewrite, then closes the Look panel, then lets the part go, then ends the room; the room's listeners are set on
  the window as the Studio loads, before the page's own Escape (`cd-au-escape-670`), so Escape never closes the Studio while the
  room is on.
* **In French** the room, its rail, the bar, the Look panel and its notices read as the Studio's French table writes them (85 words
  added to `cd-studio-fr-1052`, six it held already); a part's words are quoted as French quotes them.
* **The install kits** say build 1117 (`p_builders.py`).

## How it is made

1. `cd1117.py IN_1116.html OUT.html`, run from this folder inside Carpe-Diem-Gift (the kits are read from this repository).
2. `release.py notes.json gift REPO` writes the build's record into the three projects, and the page is copied into them
   (`Mac project/carpe_diem.html`, `Windows project/carpe_diem.html`, `Fire tablet project/app/src/main/assets/carpe_diem.html`).
3. `release.py notes.json ios REPO PAGE` writes the iPhone and iPad repository (Offline-IOS), version 2026122710.

Nothing of another app is read.

## Tests

* `tests/t_page1117.js PAGE_URL OUT`: the build is 1117; the room in Start here; the Studio steps aside; a part lifts and is chosen,
  with the ring in Carpe Diem's teal by Day; a heading the Interface room names is rewritten in its store; Larger; the Look panel
  never over the bar and both clear of the Studio; an addition with its own words; a key moved down and another set aside; each
  change in the Studio's log; every change laid again after a reload; Take back; by Night the ring and Gold are gold; the room, its
  rail and the bar in French, a part's words quoted the French way; no page error (24 checks).
