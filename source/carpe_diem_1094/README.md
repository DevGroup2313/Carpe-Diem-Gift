# Carpe Diem 1094

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1094 is made from build 1093 by `cd1094.py IN_1093.html OUT.html`, for the owner's full edition. The parts:

* `p_notes94.py`: **the sticky notes as Ingenium's.** The owner's words (3 December 2026): "I want the automatic midscroll
  effect of the sticky notes from Ingenium added to Carpe Diem ... I want my signature raised 3D popped out look upon hover of
  the sticky notes from Ingenium's sticky notes menu panel and its Live Preview panel added to Carpe Diem's sticky notes menu
  and panel and applied throughout the app. I want the raised look of the colour swatches of the sticky notes added to Carpe
  Diem as well, right now they all look flat". Read in Ingenium 8.30's sources: r370 (the room kept below the line being
  written), r359 (her standard for a side menu, first made for the Live Preview panel's More and then given to the note's menu),
  r398 (the popped out lift of a card under the pointer) and the swatches' raised recipe, by day and by night.
  - As she writes near a note's foot (within about three lines), the note scrolls gently so the line being written stands a
    little above the middle (at 42 per cent of the note's height), with blank room kept under the last line: Ingenium's code
    and numbers. Carpe Diem grows a new note line by line up to four fifths of the window, which Ingenium does not, so here a
    note "that keeps a size" is one she has resized (its size is kept with the note) or one grown to its tallest. A note she
    has resized keeps her size and no longer grows by itself; the writing scrolls inside it. A new note grows as before.
  - The note's menu is one raised card; its rows lie quiet in it and rise under the pointer (a white face, a soft shadow, one
    pixel up, Carpe Diem's blue ink; its own night card and lighter blue by night); a pressed row sinks to its seat. Delete
    stays in Carpe Diem's quiet ink (pass 1092).
  - The paper swatches stand up (a lit lip, a shaded foot, a cast), rise 2 pixels and grow 8 per cent under the pointer and
    press down. By night each is lit from above. The night papers' painter (`cd-sn-night-paper`, and `cd-mod-notedress` for
    the floating windows) laid a flat ring on each swatch, inline and important, which no raised look could pass; it no longer
    does, and the raised night recipe carries the same ring.
  - The notes in the Schedae panel lie flat and pop out under the pointer: the white face fades in, the raised shadow comes up,
    the note rises 3 pixels with a spring. The keys keep their place on the panel (the note's box is 8 pixels wider on each side
    and padded by the same, for the lift).
  - Through the app: the right-click menu, the Status menu and the floating windows' note menu are the same raised card with
    rising rows; any menu later given the class `cd-side-menu` takes it. The floating windows' notes keep room below the line
    too. The rules carry the weight of an id (`body:not(#cd94)`), over the older rules for keys that raised every row at rest
    (by day, in Folio and by night).
* `p_thought94.py`: **the thoughts panel and the support module, Ingenium's own, whole.** The owner's words (3 December 2026):
  "I was very clear that I want full and absolute parity with Ingenium's thought bubble panel and system." The two shared
  modules are now Ingenium 8.30's files byte for byte (`shared/thought_cloud.html`, `shared/support_core.html`, from Ingenium's
  `source/build/thoughts`): the 💭 panel, its Inbox, the reminder card's look an app can give, and the support module's newer
  Break it down (it reads the task's parts and doing words and offers 3 to 6 steps that name it), its longer tasks and steps
  (2,000 and 2,400 characters, 400 tasks). Carpe Diem's dress (`data-tc-app="cd"`) is part of the shared file. Read side by
  side on 3 December 2026 by day, by night, in Folio and on a phone's width, build 1093's panel already had Ingenium's design;
  what was older was code. A colourful, flat panel was not found in the owner's edition at 1093.
* `p_builders.py`: the install kits carry build 1094.

The public sample's evaluation copy is not made in this pass: its repository (`carpe-diem-demo`) is at build 1091, and passes
1092 to 1094 are made for the owner's edition. The committee demonstration is sealed with its access code, which no
repository holds.

Tests: `tests/t_notes.js PAGE [--expect-bug] [--shots DIR]`: 19 checks on 1094 (a resized note keeps its size, room is kept
and the line stands a little above the middle; a new note still grows; the note menu's card, quiet rows and rising row; the
raised swatches and their lift; the Schedae panel's lift and raised dots; the right-click menu; by night; the floating
windows' notes and menu; the support module's steps reader; a thought kept in the Inbox; no page error), and with
`--expect-bug` on 1093 (6 checks: the caret at the foot, flat swatches, the older support module). Pass 1093's
`tests/t_papers.js` passes 26/26 on 1094. Pass 1092's `tests/t_panel.js` passes 8 of 9: its check 3 measures Delete 2 pixels
from the note's box, which is now 8 pixels wider on each side for the lift; Delete's place on the panel is unchanged.
