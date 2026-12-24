# Carpe Diem 1113

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1113 changes the desktop programs, not the page. The owner's words (24 December 2026): "I also want the app's windows to
remember the last size that it was set at on my devices and reopen to that same size the same way it is done on Ingenium and
Phaistos, please make the fix and apply that same recipe to the other apps such as Carpe Diem, the Forge, Lakay, Lares and etc,.
because their windows always open up small and I have to constantly resize it"; and, of the icons on a Mac with macOS 26, "I only
want the logo to shown with nothing around it or shrinking, please make the fix for those apps and all of my other apps to make
sure that this does not ever happen again".

It is made in three steps, in this order:

1. `p_window113.py PROGRAM.py "Build 1113" [--seal-shortcuts]` writes Ingenium's window recipe into `Mac project/carpe_diem_app.py`
   (with `--seal-shortcuts`) and `Windows project/carpe_diem_app.py`. Each edit is made at one exact place, found once, or nothing
   is written.
   * **The window's size.** `_window_start` gives the main window the size it was last left at (`window.json`, in Carpe Diem's own
     folder beside the web view's storage: `~/Library/Application Support/CarpeDiem` on a Mac, `%LOCALAPPDATA%\CarpeDiem` on
     Windows), cut to the screen if the screen is smaller; with no size kept yet, 86 per cent of the screen, never less than the
     first size of before (1180 by 820) and never more than the screen (1486 by 960 on a 16-inch MacBook Pro). `_window_keep`
     writes the size 0.8 s after the window last changed, whole (a file beside it, then put in its place), takes off the title bar
     a Mac may count in, keeps no minimised window, and keeps a change made just before the window closes. Each start writes the
     size it opens at, and why, into the record (`window: opens at ...`). The least size is unchanged (380 by 560).
   * **The rooms' windows.** A room opened in a window of its own (`open_app`) opens at the size the main window was last left at
     (`_room_size`), no longer at 1050 by 760; a room set beside Carpe Diem is placed as before.
   * **The seal on the Desktop (the Mac copy).** `show_seal_in_dock` gave the bundle its seal as a custom icon once for each copy
     and then stopped; it now goes on, at every start, to `_seal_shortcuts` (The Forge's of pass 642, from Ingenium 6.1): on macOS
     26 and later, the shortcuts on the Desktop to Carpe Diem (Finder aliases and symbolic links) and copies of it there get the
     seal as their own icon, and the shortcuts to the rooms' own apps (those `rooms_to_desktop` makes) get the room's own icon
     (`rooms/*.icns`). macOS 26 draws a shortcut with the app's shipped icon in its grey square, but leaves a custom icon on the
     shortcut as it is (the owner's words of 20 October 2026, of Ingenium: "the shortcut on the desktop has the grey look"). Each
     shortcut is given its seal once (`seal_shortcuts.json`, beside the web view's storage). Nothing changes on an older Mac.
2. `cd1113.py IN_1112.html OUT.html` makes the page: 1112's, with its build record at 1113 and its install kits carrying the
   repository's files as they now are (`p_builders.py`, which takes the two programs from the repository). The page's look is
   unchanged.
3. `release.py notes.json gift REPO` writes the build's record into the repository, and the page is copied into the three projects.
   The iPhone and iPad repository is not written in this pass: nothing changes there.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`, `qs_credit.py`, `repo_gift.py`, `p_builders.py`, `release.py`) are those of
pass 1112, unchanged. The public sample's evaluation copy and the committee demonstration are not made in this pass.

Tests:

* `tests/t_window113.py PROGRAM.py [--seal]` (Python, pywebview's window and screens stood in for, in a folder of its own): the first
  size on a 16-inch MacBook Pro's screen, on 1920 by 1080, 1366 by 768 and 1280 by 800, and with no screen known; a kept size used,
  cut to a smaller screen, or set aside when too small or unreadable, and each start's note in the record, with no fault written; the
  size kept 0.8 s after the last change with the title bar taken off, no growth from start to start, a minimised window never kept,
  a drag keeping only its last size, a change just before closing kept, the file written whole, a difference over 80 points not taken
  for a title bar; the main window made at that size and kept; a room's window at the main window's size (1050 by 760 when none is
  known); with `--seal`, the shortcuts' step at every start, on macOS 26 only, a room's shortcut with the room's icon.
* `tests/t_about113.js`, `tests/t_night113.js`: the tests of passes 1107 and 1108, expecting build 1113 (and 1112 before it).

Results (build 1113): `t_window113.py` 36 of 36 on the Mac program (with `--seal`) and 29 of 29 on the Windows program.
`t_about113` 46 of 46 at 1440 by 900 and at 390 by 844. `t_night113` with `--prev` (build 1112) 73 of 73 at 1440 by 900: by Day and
by Night every colour of the four cards is 1112's, and every word reads at 4.5 to 1 or more (the faintest 4.70 by Day).
