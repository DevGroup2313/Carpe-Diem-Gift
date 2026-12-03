# Carpe Diem 1095

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1095 is made from build 1094 by `cd1095.py IN_1094.html OUT.html`, for the owner's full edition. The parts:

* `p_vesta95.py`: **Vesta.** The owner's words (3 December 2026): "give Carpe Diem's Focus page the Vesta makeover redesign
  and upgrade. I want Carpe Diem to have its own Vesta page with full and absolute parity with Ingenium's". Read in
  Ingenium 8.30's sources: r290 (the head kit), r291 (the stepping stones in WebGL), r295 (the sound of a stone meeting
  water) and r235 (Focus in parts).
  - The Focus page is named Vesta on the side bar, in its title, in the guided tour, in the Guide and in Display, in
    English and in French. The timer's "Focus" phase, the Focus room and the deep focus words keep their names.
  - The page opens on Ingenium's head: a card 470 pixels tall, rounded 30, with the eyebrow "One step at a time", the
    title Vesta in Carpe Diem's serif and gold rule, the page's own lede, the keys "Open Today" and "Your routines", what it
    is for, and the hint in italics. Behind the words, stepping stones across still water, drawn in 3D by the graphics chip
    (Ingenium's scene, its camera, its frame pacing and its quality steps): the stones are the steps of the task in hand,
    the stone in the light is the step to do, the label at the right names it. A stone pressed makes the water answer in
    one of Ingenium's ways (a ring, a double ring, a hop, a swirl, a glint, a bloom, and every seventh time a chain), with
    the sound of a stone meeting water when Carpe Diem's sounds are on; Calm mode keeps it silent. Carpe Diem's colours:
    by day a morning sky over a blue lake, the first stone in Carpe Diem's deep blue and the last a pearl one; by night a
    sky of stars and northern lights over dark water, the first stone pale and the second in the night blue.
  - Below the head the page is in four parts under four raised card tabs, as Ingenium's: Today (Now, what today asks,
    the routines), Work (Steps, Time, the Inbox), Calm, and Supports. Each tab says what stands in it now ("Step 2 of 4:
    Write one paragraph on sampling", "Next: …", "Calm mode off · a usual day", "6 of 7 on"). The arrow keys move between
    them; the part chosen is kept. A card brought into view or focused from elsewhere (for example the Inbox's field)
    opens its part first. When the support module draws the page again, the part stays and nothing rises again.
  - Minimal motion, Calm mode and the system's reduced motion keep the water still (no frame drawn at rest). Where the
    graphics chip is not there, a painted lake stands in its place. On a phone's width the water comes under the words.
* `p_hero95.py`: **Home's masthead stays on Home.** Found while Vesta was made: the day and night key on any page but Home
  put Home's seal, title and notices above that page. The seal is drawn again in the theme's colours as before, but the
  page is marked as Home's only while Home is shown.
* `p_navflat95.py`: **the side bar lies flat at rest.** The owner's words (3 December 2026): "Please also remove all of the
  raised popped out 3D button at rest look from Carpe Diem and the Forge's side navigation bars to match Ingenium's and
  Phaistos displays better." By night the keys stood as raised dark cards, and in Folio as raised paper cards (the chosen
  one with a white face). Now they are flat rows in every look, as Ingenium 8.30's and Phaistos's: under the pointer a
  soft tint of the accent and a lift of one pixel with no shadow; the chosen page in its colour and weight, with Carpe
  Diem's own mark on the rail. Minimal motion keeps them still. Only the side bar is touched.
* `p_dove95.py`: **the dove on the Quiet Screen's key.** The owner's words (3 December 2026): "I want the dove emoji to
  replace the leaf emoji for the Quiet Screen button on the side emoji buttons". The side key, the Now card's "Quiet
  screen" key, the Guidebook film's side keys and the floating windows' copy of the key show the dove, as Ingenium and
  Phaistos do. Where Windows 10 shows the side keys as the app's flat pictures (pass 1060), the dove's picture is
  Ingenium's own. The leaf stays where it means Calm mode and the Gentle Day.
* `p_builders.py`: the install kits carry build 1095.

Tests (Playwright; WebGL through SwiftShader):

* `tests/t_vesta.js PAGE [--expect-bug] [--shots DIR]`: 26 checks on 1095 (the masthead; the name in every place; the head;
  the stones drawn; the scene by day read from the screen; the four tabs, their look, their parts; a redraw keeps the part;
  the arrow keys; a card reached from elsewhere; a task's steps and Done; a stone pressed and its sound, silent in Calm
  mode; by night; Minimal motion; French; a phone's width; no page error). With `--expect-bug` on 1094: 6 checks.
* `tests/t_navdove.js PAGE [--expect-bug] [--shots DIR]`: 18 checks on 1095 (in each of four looks: flat at rest, the chosen
  page marked, the soft tint and one pixel under the pointer; Minimal motion; the side bar only; the dove on the key, in
  the film and in the pictures for Windows 10; Calm mode's leaf kept; no page error). With `--expect-bug` on 1094: 4 checks.
* Pass 1094's `tests/t_notes.js` passes 19/19 on 1095, and pass 1093's `tests/t_papers.js` 26/26.

The public sample's evaluation copy is not made in this pass: its repository (`carpe-diem-demo`) is at build 1091, and passes
1092 to 1095 are made for the owner's edition.
