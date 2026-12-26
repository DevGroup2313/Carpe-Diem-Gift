# Carpe Diem 1116

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1116 brings the Quiet Screen 5.0 and the side bar that folds away. The owner's words (26 December 2026): "The waterfalls are
all still weirdly placed and also look really fake." Of the previews (the falls, the four quiet scenes, this side bar, and the page
heads of another app): "Release all four". Pass 1115 is kept for the doors' work in progress (`source/door_v3_1115`), which is not in
this pass.

## What changes

* **The Quiet Screen 5.0** (`p_quiet116.py`), as Ingenium 8.92, Phaistos 3.86, Clavis 212 and the Forge 671 carry it. The waterfalls of
  the elven valley and of Velaris are real water, filmed at real falls in Yosemite and in the Grand Canyon, each where such a fall
  would stand; the film carried since 4.4 is gone, and with it the dark stains the drawn water left on the rock. Four quiet scenes
  join the ten cities, on one lake carried once: the Moonlit lake, the Moon in mist, Dusk and the Lantern, by Day and by Night. Over
  Velaris by Night a river of stars and a crescent moon; in the elven valley the moon in the free part of the sky; in every place a
  truer mirror in the water. The places' blocks are written again (eleven: the ten cities and the lake).
* **The side bar folds away** (`p_fold.py`, `fold.css`, `fold.js`, from `source/carpe_diem_fold`, approved as a preview): a small arrow
  key beside the head of the side bar puts it away and gives its room to the page, which then stands in the middle of the window; the
  same key, at the left edge, brings it back. The key has the shape and the shadows of the Forge's own key, by Day, by Night and in
  Folio, rises under the pointer and lies flat when Display's Depth is Flat. The choice is kept on the device (`cd.rail.v1`). With
  Navigation: Top, and in a window 980 pixels wide or less, there is no key and nothing changes. One sentence on it in English and
  in French, in Display's Navigation, the guided tour and the Guide.
* **The credits** (`qs_credit.py`): the three films of the falls (two by G. Edward Johnson, CC BY 4.0; one of the U.S. National Park
  Service), the scans of the lands, the ground of Velaris's mountains and the moon, in place of the film no longer carried, in the
  three projects' notices and in every kit.

## How it is made

1. `cd1116.py IN_1114.html OUT.html` makes the page (`p_quiet116`, `p_fold`, `p_builders`); the places are Ingenium's
   (`thoughts/quiet_v3/lands`, or `INGENIUM_LANDS`).
2. `qs_credit.falls()` is written into the three projects' `THIRD_PARTY_NOTICES.txt`.
3. `release.py notes.json gift REPO` and `release.py notes.json ios REPO PAGE` write the build's record into the two repositories, and
   the page is copied into the three projects.

The page is 84.7 MB: the new lands are carried twice, once in their blocks and once in the page's own copy of its sources
(`cd-self-src-data`), where pictures do not compress.

## Tests

* `tests/t_quiet116.js PAGE [--shots DIR]` (new): the build, the screen's blocks (the flowers and boats among them), the old film gone, the
  places' blocks, the falls and the Day pictures carried, the scenes named in English and in French, and the six new or remade places
  chosen by Night and by Day.
* `tests/t_rail.js PAGE [--prev PAGE_1114]`: the side bar's key, 146 checks on eight window sizes, in both languages and all four looks.
* `tests/t_about116.js`, `tests/t_night116.js`: the tests of passes 1107 and 1108, expecting build 1116 (and 1114 before it).
* `tests/t_door114.js`, `tests/t_fit114.js`: the door and the fit of 1114, run on 1116.
