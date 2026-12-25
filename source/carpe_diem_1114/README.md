# Carpe Diem 1114

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1114 gives Carpe Diem the introduction door the owner approved, and fits the app to the screen it is on. The owner's words (25
December 2026): "Carpe Diem's introduction door was never redesigned, please do so and also adjust the display to better fit my 16
inch screen and larger mac mini curved screen display"; earlier the same day, "Carpe Diem looks a little off-centre and distorted on
my mac's bigger 16 inch screen, please make sure that it adjust to compliment every screen size that it is on", and "Carpe Diem,
Inkwell and the Forge's windows still do not fill the screen and remember the last size that I previously had it at before closing".

## What was wrong

* **The door.** The third design of the doors (`source/door_v3`), approved for Carpe Diem, the Forge and Inkwell, had been built into
  the Forge 668 and Inkwell 7.55 only.
* **Off the middle.** With the side bar on, the page's column was at most 1,080 pixels wide, and one rule gave it a left margin that
  was worked out for a column of 1,240. Past 1,440 pixels every page therefore stood up to 80 pixels to the left of the middle.
* **Small on a large screen.** Nothing grew: a 34-inch screen of 3,440 pixels showed a column of 1,080.
* **The window.** 1113 keeps the window's size, but at its first start it took 86 per cent of the screen.

## How it is made

In this order:

1. `p_screen114.py PROGRAM.py` writes the window's part into `Mac project/carpe_diem_app.py` and `Windows project/carpe_diem_app.py`.
   Each edit is made at one exact place, found once, or nothing is written.
   * `_screen_room` is the room a Mac's menu bar and Dock leave (`NSScreen.visibleFrame`); elsewhere it is the whole screen.
   * `_window_start`: with no size kept, the window fills that room on a Mac, and opens maximised on Windows. A size kept by 1113
     that is only its own 86 per cent is not taken for a choice; every other kept size is used, in the middle of the room, and a
     window left maximised on Windows opens maximised.
   * `display_zoom` is the window's own zoom (`WKWebView.pageZoom`, the recipe of Ingenium 7.75), asked for by the page. CSS `zoom`
     is not used: it breaks lengths in vw and vh, and pointer positions. Windows has no such call here, so the page's own fit works
     alone there.
2. `cd1114.py IN_1113.html OUT.html` makes the page:
   * `p_door.py`: the door, from `source/door_v3` (`door.cd_blocks`). By Day a cream study, by Night deep navy, with a brass
     hourglass on two navy books that turns over when it is pressed. It grows with the window (`door_fit.py`: every length is a
     multiple of `--u`, one pixel at 1,440 by 900 and up to 2.2), and on short windows and on tablets held sideways it draws closer,
     so that it is all in view without scrolling. At 1,440 by 900 it is the approved door, box for box.
   * `p_fit114.py` (`fit.css`, `fit.js`): past 1,440 pixels the page stands in the middle of the window, up to 1,400 pixels wide,
     and the side bar, the seal, the side keys and the panels they open keep beside it. On a Mac the page then asks the window for
     its size: about 110 per cent on a 16-inch screen, 150 per cent on a 34-inch curved one, 100 per cent under 1,700 pixels. Display
     has a new row, Size on this screen (Auto, 100, 110, 125 or 150 per cent), kept on the device (`cd.size.v1`), and shown only
     where the window can do it. A window exactly at a threshold keeps the size it has, so it never goes back and forth.
   * `p_words114.py`: what the Guide and the guided tour say of the door and of the size, in English and in French.
   * `p_builders.py`: the install kits, with the two programs as step 1 left them.
3. `release.py notes.json gift REPO` and `release.py notes.json ios REPO PAGE` write the build's record into the two repositories, and
   the page is copied into the three projects.

The hourglass's pictures were rendered again for this build (`source/door_v3/blend/render_cd114.sh`): twice as sharp, with the gilt
title on the upper book read whole (`flat_font.py` joins the overlapping outlines of the lettering, which Blender drew as holes) and
the three posts reaching the lid.

The other parts (`lib.py`, `selfsrc.py`, `p_minforge.py`, `qs_credit.py`, `repo_gift.py`) are those of pass 1113, unchanged.
`release.py` names the iPhone and iPad's own previous build (1112). The public sample's evaluation copy and the committee
demonstration are not made in this pass.

## Tests

* `tests/t_screen114.py PROGRAM.py mac|windows` (Python, the window and the screens stood in for): the first size and place on several
  screens with the Dock at the foot, at the side and hidden; 1113's own 86 per cent set aside and a chosen size kept; Windows opening
  maximised and staying so; the rooms' windows clear of the Dock; the zoom asked for by one window and given to that one only.
* `tests/t_fit114.js PAGE [--prev PAGE_1113]`: the eight pages on six window shapes with either navigation, in the middle and with
  nothing outside the window; the panels beside their keys by Day and by Night; a room open over the page; the size row in both
  languages, its choice kept, Auto's sizes, no going back and forth, no row in a browser; and, at 1,440 pixels and under, every page
  exactly as in 1113.
* `tests/t_door114.js PAGE [PICTURES]`: the door on fifteen window shapes in both languages; the approved door box for box at 1,440
  by 900; every word's contrast by Day and by Night; its six pictures; the theme followed at once; every key; the Guide and the tour.
* `tests/t_about114.js`, `tests/t_night114.js`: the tests of passes 1107 and 1108, expecting build 1114 (and 1113 before it).
* `.github/mac-check/t_mac_windows.py` (on a GitHub Mac, with the newest web component): the window against the room its screen
  leaves, the page drawn at 125 and at 100 per cent, and the door and the eight pages measured and pictured by Day and by Night in
  the shapes of a 34-inch curved screen's window and of a 16-inch one's.
