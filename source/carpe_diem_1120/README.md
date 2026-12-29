# Carpe Diem 1120


Build 1120 refines Carpe Diem's introduction door. The owner's words (29 December 2026): "I want the top bar for Carpe Diem's
Introduction door to be redesigned. I have made this request many times before and it keeps on getting ignored, it looks weird next to
the new page design and I want it fixed. The books 3D lift and animation is off and looks and feels fake, there are weird gaps and
inconsistencies that give it away, please fix that. The day shape buttons used to be a lighter blue and not just plain white acyrlics,
please fix that as well. I want the introduction door to be more refined and look more elegant and elevated without looking completly
different than the rest of the Carpe Diem app." She was shown the previews and approved them; this build carries top bar A, the clear
light blue and no tooltip over the shelf.

## What changes

* **The top bar** (`p_door120.py`, `door120/door_look.css`): on a wide screen it leaves the page and sits on the door's own frame line
  at the top right, clear of the greeting, as a label set into the frame (small capitals, gilt lozenges between the words), with its own
  Day and Night look. On a narrow screen it keeps its own row above the shelf, in the same form. In 1119 it covered the greeting's first
  line on a window of 1,000 by 625.
* **The shapes of the day**, and their More shapes key, are cards of the app's own light blue by Day and a deep blue slate by Night.
* **The books** (`door120/*.webp`, rendered in Cycles from `door120/scene/fleur_scene3.py` and packed by `door120/scene/prep7.py` with
  `soften.py`): each book is drawn whole, and the book on the left lies in front of its neighbour as it stands, so a lifted book shows no
  step cut into its side. Each book has a second picture, lifted, which fades in as it rises, so the light and its neighbours' shadows
  move on it as they should. Under a lifted book the shelf is drawn as it looks with that book raised: its footprint lit, its gleam on
  the gilt moved and its shadow on the wall raised, with no dark gap. The lift is about 3 per cent of the shelf; pressed, a book sinks to
  half its lift. Every picture has its Day and its Night look, and the theme changes them at once.
* **No tooltip over the shelf**: the shelf keeps its spoken label for screen readers.
* Nothing moves by itself; with reduced motion asked for, the books stay where they stand.
* **The install kits** say build 1120 (`p_builders.py`).

## How it is made

1. `CD_BAR=A CD_SHADE=clear CD_TIP=drop python3 -I cd1120.py IN_1119.html OUT.html`, run from this folder inside Carpe-Diem-Gift
   (the kits are read from this repository; nothing of another app is read). A, clear and drop are also the defaults.
2. `release.py notes.json gift REPO` writes the build's record into the three projects, and the page is copied into them
   (`Mac project/carpe_diem.html`, `Windows project/carpe_diem.html`, `Fire tablet project/app/src/main/assets/carpe_diem.html`).
3. `release.py notes.json ios REPO PAGE` writes the iPhone and iPad repository (Offline-IOS), version 2026122910.

## Tests

`node tests/t_door1120.js URL` checks the door on the owner's Mac window (1,000 by 625), a 16-inch screen and a phone, by Day and by
Night: the top bar clear of the greeting and with its own Night look, the shape cards and More shapes key in light blue and deep slate,
all 17 pictures of the shelf with their Night twins, the books' order, a book's rise, press and settle, no tooltip, reduced motion and no
errors. Run on 29 December 2026: all right (29 checks). `node ../carpe_diem_1118/tests/t_wide1118.js URL` still holds on this build. A
separate check moved the pointer over each of the door's 14 keys by Day and by Night: every one moves under the pointer.
