# The doors of Carpe Diem 1115 and the Forge 670 (in progress)

This folder holds the next form of the introduction door, for both apps. It sits beside `source/door_v3`, which is the door
that shipped in Carpe Diem 1114, so that no build can carry a top bar the owner has not chosen yet.

## State, 26 December 2026

- Eight top bars, four for each app, are drawn and checked. The owner chooses one for each app; nothing ships before that.
  `door.py` carries the choice in `BAR = {'cd': ..., 'forge': ...}` (now `objects` and `shelf`, the recommendations).
- Carpe Diem: 1 Objects, 2 Words, 3 Crown, 4 Tray. The Forge: 1 Shelf, 2 Scale, 3 Sunrise, 4 Raised keys.
- Every part of the door that can be pressed has the signature lift: it rises when pointed at and goes down when pressed;
  nothing moves at rest, under Minimal motion, under the system's reduced motion, or with the lift turned off in Display.
- Each door has four palettes: Classic Day, Folio Day, Classic Night and Folio Night.

## The fine scale

The owner's words on the first sizes of these bars: "Why are the buttons and the entire top bar of the introduction door of
both apps so big and chunky? It looks cheap and really bad." At a 16-inch window the keys were 56 px tall with 21.6 px bold
letters, half as tall again as the door's own chips. Every bar is now drawn at seven tenths of that size (`--fine`, .82 on a
phone), its letters at about five sixths (`--fz`) in a lighter weight with a floor of 14.5 px on a computer, one frame to a key,
and the door's chip shadow at rest. The lift of the bar's keys is computed again in the bar's own unit (the block at the top
of `bars/base.css`), so their shadows shrink with them.

## The live page for choosing

The owner's viewer showed the first live page blank: it built both doors with a script inside frames, and the viewer blocks
one or both. `preview/flat.py` writes a plain page instead: the finished doors (taken by `preview/grab.js` from the per-door
pages that `preview/mk_pv.py` makes), their rules decided for each window size and scoped to each copy, and the app's looks
turned into radio switches. It shows everything with scripts and frames blocked; a script, where allowed, only adds the
hourglass's turn, the sparks and the exact scale. The preview tools were run from a working folder laid out as `src/` (this
folder) and `raw/` (`preview/raw`); the built page and its pictures show the owner's name in the doors' credit line and are
never committed.

## Checks run on 26 December 2026

| Check | Result |
|---|---|
| `tests/sweep.js`: every bar, both languages, windows 1100 to 3440 by 680 to 1440 | 3,049 of 3,056 right; 7 French Forge windows of 1000 x 700 to 725 scroll by 8 to 44 px, as before |
| `tests/outer2.js`: 1440 x 900, 1024 x 700, 390 x 844 | 45 passed, 0 failed |
| `tests/calm.js`: lift on, Minimal motion, lift off, reduced motion | all right (the one card that rose 0.4 px with four checks running at once rose 5 px alone) |
| `tests/contrast.js`: every key's words in the four looks, at rest and pointed at | lowest 8.8 : 1 |
| `preview/test.js`: the plain page with scripts off (32 doors, the lift, the looks, Actual size) and on (turn, sparks, flag) | 45 passed, 0 failed |
| `preview/cmp.js`: the plain page against the real doors, 12 cases | at most 4 % of pixels differ, by letter smoothing |
| `preview/wknojs.py`: Safari's engine (WebKitGTK), scripts off and on, 1200 and 390 wide | every door shown |
