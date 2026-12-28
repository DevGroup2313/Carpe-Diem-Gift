# Carpe Diem 1119

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1119 gives Carpe Diem's introduction door its own looks and the centre of its logo made real. The owner's words of the doors
(28 December 2026): "while they do look nice do not match the actual or feature its proper logo and designs. It is an entirely different
colour palette and the top bar from the introduction door looks horrible and out of place". She chose the 3D design inside the logo,
standing alone; asked that the books look like real 3D books and the fleur-de-lis shelf real as well, crisp and well defined; found the
first rays overwhelming and the next too quiet; and, shown pictures 40 and 41, chose "Shelf with rays".

## What changes

* **The door in Carpe Diem's own colours, type and top bar** (`door119/door_look.css`): the ground, cards, keys and their lift by Day and
  by Night as the app has them; Georgia for the name and the app's system type for the words; Display, Guide, About, the flag and the lock
  in the app's own top bar (beside the door's columns on a wide screen, in their own row on a narrow one); the frame and corner marks in
  the app's blue, the frame placed without the inset shorthand that Chrome 83 does not know.
* **The centre of the logo in 3D** (`p_door119.py`, `door119/*.webp`): the fleur-de-lis, line for line from the logo, as a shelf of gilt
  bronze set with blue enamel by Day and all gold by Night, holding the logo's five books bound in leather (boards standing proud of the
  pages, rounded spines, raised bands between gilt fillets, the logo's gilt lozenge, headbands, gilt top edges), with the logo's rays behind
  as blades of gilt bronze that fade before the name. The hourglass and its dial are gone from the door. Every picture has its Day and
  its Night look, and the theme changes them at once.
* **The books** are each a layer of their own: the book under the pointer slides up out of the shelf, and pressed it sinks back a little.
  Nothing moves by itself; with reduced motion asked for, the books stay where they stand.
* **Chrome 83**: the door's object keeps its shape where aspect-ratio is unknown (a padding fallback under @supports).
* **The install kits** say build 1119 (`p_builders.py`).

## How it is made

1. `cd1119.py IN_1118.html OUT.html`, run from this folder inside Carpe-Diem-Gift (the kits are read from this repository).
2. `release.py notes.json gift REPO` writes the build's record into the three projects, and the page is copied into them
   (`Mac project/carpe_diem.html`, `Windows project/carpe_diem.html`, `Fire tablet project/app/src/main/assets/carpe_diem.html`).
3. `release.py notes.json ios REPO PAGE` writes the iPhone and iPad repository (Offline-IOS), version 2026122811.

## The pictures

Rendered in Blender 4.2 (Cycles, 96 samples, 1,100 pixels) from `door119/scene/fleur_scene2.py`, one layer at a time
(`FL_LAYER=base`, `book0` to `book4`, `rays`; the rays on a canvas 1.35 times as wide at the same scale), and packed by
`door119/scene/prep6.py` with `soften.py` (the shadow on the wall kept soft and close). The studio light is Blender's own, CC0
(Greg Zaal, HDRI Haven). The books' places for the pointer are in `door119/shelf.json`.

## Tests

`node tests/t_door1119.js URL` checks the door on a 16-inch screen and on a phone, by Day and by Night. Run on 28 December 2026: all right.
`node ../carpe_diem_1118/tests/t_wide1118.js URL` still holds on this build (the page and the seal on a large display).
