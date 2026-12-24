# The Forge 667

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 667 (9s99) of The Forge changes the programs on Windows and on the Mac, not the page. The owner's words (24 December
2026): "I also want the app's windows to remember the last size that it was set at on my devices and reopen to that same size
the same way it is done on Ingenium and Phaistos, please make the fix and apply that same recipe to the other apps such as Carpe
Diem, the Forge, Lakay, Lares and etc,. because their windows always open up small and I have to constantly resize it".

It is made in three steps, in this order:

1. `forge_window_667.py PROGRAM.py "Pass 667"` writes Ingenium's window recipe into `forge-windows/the_forge_app.py` and
   `forge-mac/Mac project/the_forge_app.py` (the same part as Carpe Diem 1113's `p_window113.py`). Each edit is made at one
   exact place, found once, or nothing is written. The main window opens at the size it was last left at (`window.json`, in the
   Forge's own folder beside the web view's storage), cut to the screen if the screen is smaller; with no size kept yet, 86 per
   cent of the screen, never less than the first size of before (1180 by 820) and never more than the screen. The size is
   written 0.8 s after the window last changed, whole, with the title bar a Mac may count in taken off; a minimised window is
   never kept, and a change made just before the window closes is. Each start writes the size it opens at, and why, into the
   record, as a plain note (the builds stop on any fault written there). A room opened in a window of its own opens at the main
   window's size, no longer at 1050 by 760. The Mac copy's seal steps of pass 642 (the bundle's own icon and the Desktop's
   shortcuts on macOS 26) are unchanged.
2. `forge667.py THE_FORGE_666.html OUT_DIR`: 666's page with its build at 667 (666's steps 1, 4 and 5: the build stamp, the
   loading bar's map, the full page carrying the same apps as 666, each checked against the size and fingerprint the 666 page
   names, and its own new lean page). The page's look is unchanged.
3. `forge_repo_667.py THE_FORGE.html FORGE_WINDOWS FORGE_MAC INGENIUM_SOURCE` writes the page, `BUILD_INFO.txt`, the README's
   opening ("New in 667", from `notes_667.txt`) and the fingerprints into the Windows and Mac repositories, and the Mac's quick
   page and its parts. The iPhone and iPad and the Fire tablet's repositories stay at 666: nothing changes there.

Tests:

* `tests/t_window667.py PROGRAM.py` (Python, pywebview's window and screens stood in for, in a folder of its own): the first
  size on a 16-inch MacBook Pro's screen (1486 by 960), on 1920 by 1080, 1366 by 768 and 1280 by 800, and with no screen known;
  a kept size used, cut to a smaller screen, or set aside when too small or unreadable, each start's note in the record and no
  fault written; the size kept 0.8 s after the last change with the title bar taken off, no growth from start to start, a
  minimised window never kept, a drag keeping only its last size, a change just before closing kept, the file written whole, a
  difference over 80 points not taken for a title bar; the main window made at that size and kept; a room's window at the main
  window's size (1050 by 760 when none is known); on the Mac copy, its seal steps there once.
* `tests/t_forge667.js THE_FORGE.html [--shots DIR]`: 666's test, expecting build 667.

Results (build 667): `t_window667.py` 29 of 29 on the Windows program and 30 of 30 on the Mac program; `t_forge667.js` on the
667 page 20 of 20 (the visit by Night and by Day, its switch followed while it is open).
