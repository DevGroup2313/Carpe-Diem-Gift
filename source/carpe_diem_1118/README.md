# Carpe Diem 1118

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1118 lets Carpe Diem fill a large display. The owner asked for her apps to be fixed on larger displays ("Phaistos and Ingenium
especially as well as Carpe Diem"). Shown the page reaching across the window beside its side bar, by Day and by Night, she answered of
the seal behind Home: "The seal should fill the page, it looks too small in the background. Please fix it".

## What changes

* **The page across a large display** (`p_wide118.py`, `cd-wide-1118-css`). Since 1114 the page stood in the middle of a wide window,
  at most 1,400 pixels wide; in a window wider than 1,440 pixels it is now as wide as the window beside its side bar, as Ingenium's
  pages are. The side bar, the seal and the side keys keep their places beside it (1114's own measures). Up to 1,800 pixels (a
  16-inch screen at 110 per cent among them) the page is as before; below 1,441 pixels nothing changes.
* **The seal behind Home spans the page** (`cdCenterHomeSeal`): 94 per cent of the page's width, as in a narrower window, where it
  was held to 1,180 pixels and to a little over the window's height. Its colours by Day and by Night are as they were.
* **The install kits** say build 1118 (`p_builders.py`).

## How it is made

1. `cd1118.py IN_1117.html OUT.html`, run from this folder inside Carpe-Diem-Gift (the kits are read from this repository).
2. `release.py notes.json gift REPO` writes the build's record into the three projects, and the page is copied into them
   (`Mac project/carpe_diem.html`, `Windows project/carpe_diem.html`, `Fire tablet project/app/src/main/assets/carpe_diem.html`).
3. `release.py notes.json ios REPO PAGE` writes the iPhone and iPad repository (Offline-IOS), version 2026122810.
