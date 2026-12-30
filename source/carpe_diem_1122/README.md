# Carpe Diem 1122


Build 1122 brings the five rooms up to standard. The owner's words (30 December 2026): "There is white chunk or light grey almost white
section area that flashes at the bottom of Tabula's page when I am typing on the paper inside of the page, it is present in all of the
apps that contain Tabula and it looks like a glitch or a bug. ... I want it to be fully troubleshooted and upgraded to be brought up to
standards, I want the same done for Abacus, Imago, Scriba and Fontes." And: "I am referring to an additional white band that flashes
whenever I am typing on the page, that is the white band that I referring to and want you to remove and fix."

## What was wrong

* **Tabula's flash.** Tabula's own layout wrote the paper's minimum height on every key (its text's height and 120 pixels); the real
  pages script (`tab-realpages`), which lays the white sheets behind the text, set it back 50 ms later. For those 50 ms the paper and the
  grey around it (`#cfd3d9` by Day) were shorter than the sheet, and the page's lighter ground (`#e9ebee`, almost white) showed on both
  sides of the sheet: a pale band across the foot of the page, for about three frames, on a new line near the foot. By Night the two
  greys are nearly the same, so it hardly showed. Recorded frame by frame: one flash in 296 frames by Day before; none after.
* **By Night, Day panels and faint words.** Tabula's status bar stayed white. Imago's tab row and ribbon stayed white under light
  labels (34 words at 1.1 to 1.5 : 1), its font, size and spacing boxes stayed white, its dividers and rail edge were drawn white.
  Abacus's formula examples (1.3 : 1) and its sheet tab stayed light.
* **By Day, faint words.** Tabula's prompt over the page (2.2 : 1), Imago's group labels and Slides heading (2.6 : 1), and the Fold rows
  key in Abacus and Imago (2.9 : 1, one grey written into the key for Day and Night alike).
* **A room in its own window** read its own page as the host and turned Night off after 1.2 and 4 seconds.

## What changes (`p_rooms1122.py`, `rooms_std.py`, `tabfix.py`)

* Tabula: the real pages height is held by a stylesheet rule marked important (`--cd-real-min`), which Tabula's per-key value cannot
  override, so the page and the grey never shrink between two keys; the sheets also follow a change of theme at once.
* By Night, in the family's own colours (bars `#1f2226`, lettering `#f2f5f8` and `#e8ecf1`, edges `#343a41`): Tabula's status bar;
  Imago's tab row, ribbon, boxes, dividers, rail edge and hint line; Abacus's formula examples and sheet tab.
* By Day: Tabula's prompt, Imago's group labels and Slides heading are darker; the Fold rows key takes a Day and a Night colour.
* Scriba and Fontes passed every check (no flash, no Day panel by Night, every word at 3 : 1 or more) and are unchanged.
* The install kits say build 1122 (`p_builders.py`).

## How it is made

1. `python3 -I cd1122.py IN_1121.html OUT.html`, run from this folder inside Carpe-Diem-Gift.
2. `release.py notes.json gift REPO`, then the page is copied into the three projects.
3. `release.py notes.json ios REPO PAGE` writes the iPhone and iPad repository, version 2026123010.
4. The public sample and the committee demo are made from this page (see EDITIONS.md); from this build the committee demo carries no
   access code (her words, 30 December 2026: "Please remove that access code since I don't even have it").

## Tests

`node tests/t_rooms1122.js URL` opens Carpe Diem, takes each room's own page from it, records every frame while typing at the foot of a
long Tabula page by Day and by Night (no frame may flash), and checks each room by Day and by Night: no large panel left light by Night,
no light edge or small light field by Night (colour swatches aside), no word under 3 : 1.
