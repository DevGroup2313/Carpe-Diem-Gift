# Phaistos's page heads with real cities (in preparation)

State on 26 December 2026: previews sent, nothing released. The app's own sources live in Ingenium-Mac-Mini (`source/build/phaistos`);
this folder keeps the work safe until the previews are approved, and then moves there.

| Page | City | What stands there |
|---|---|---|
| Mentes | Babylon | the Ishtar Gate, the Processional Way, Etemenanki, the gardens (13 places) |
| Concordia | Rome | the Forum: Concord, Saturn, the Senate House, the arch, the basilicas (17 places) |
| The Guide | Alexandria | the great harbour, the lighthouse, the royal shore (14 places) |
| Settings | Athens | the Acropolis with the Parthenon, the theatre of Dionysos, the temples about it (18 places) |

The arrangements are approximate, and the water or the place before each city is imagined; the captions say so where it matters.

## What a reader can do

At rest the city stands behind the page's words and is mirrored in the water. A drag looks along it. The keys, a wheel once near, a pinch,
a double press or a press on a building come nearer: the words and the medallion give way, and the building's name and one line about it
are shown. "Whole view" or Escape brings the words back. The last key opens the city over the whole window, with every place as a key. On
Mentes, "Walk in Babylon" opens the streets. Nothing moves by itself but water, clouds and stars. On a phone the city stands beneath the words.

## Files

- `page/pool_cities.py POOL.js OUT.js` makes the new `pool.js` from the released one of 3.85. It stops if a line that it changes is not found.
- `page/city_ui.js` holds the keys, the plate, the names, the whole window and their words in eight languages; `page/cities.css` the look.
- `page/rome.json`, `athens.json`, `pharos.json`, `babylon.json` hold the places (bearing and height in degrees) with their English lines;
  `page/words_a.py` (French, Haitian Creole, Spanish, Portuguese) and `page/words_b.py` (Italian, Dutch, German) the other languages.
  `page/captions.py` joins them and stops when one is missing. The translations have not been read by native speakers yet.
- `planes/CITY` holds each city as six grey pictures (lightness by Day and by Night, colour by Day and by Night, edge, depth), made by
  `../quiet_screen_v3/blender/head_planes.py` from the scenes `land_ishtar.py`, `land_rome.py`, `land_pharos.py` and `land_athens.py`.
- `page/build_all.sh POOL.js PAGE_DIR OUT_DIR` makes the trial page: 96.0 MB, where GitHub allows a file of 100 MB.
- `facts/sources.txt` holds the pages read for the captions of Alexandria and Babylon.

## Tests (each takes the page's address)

- `tests/t_heads.js URL [WxH[t]] [day,night] [pages]`: seen, looked along, come nearer, pressed, opened over the window, left again.
- `tests/t_lang_heads.js URL [sizes]`: every key and name in the eight languages; nothing over anything else.
- `tests/legible.js URL [WxH] [day,night] [pages]`: how well the page's words read over the city at nine bearings (WCAG's contrast).
- `tests/t_calm.js URL`: how many pictures are drawn each second at rest, when touched, under Minimal motion and on another page.
- `tests/walk.js URL OUT day|night`: from Mentes into the streets of Babylon and back.
- `tests/film_heads.js`, `tests/shots.js`, `tests/purple.py`: films, pictures and the count of purple points for the previews.

## What the release needs

1. The new `pool.js`, `city_ui.js` and the sheet's rules in `source/build/phaistos`; the cities given to the page as `window.PHX_CITIES` by
   `make_phaistos.py`. Heads without a free city keep the northern lights' two original rose edges, (1.0, 0.56, 0.62) and (1.0, 0.52, 0.60).
2. The rule for the chosen tab's picture for every page: in 3.85 that picture is white on a white key by Day.
3. In `source/build/modules/r447.js`, `IngWalk.open(from, where)`: the streets open from a head, without the Quiet Screen under them.
4. New still pictures (`pool_stills.js`), with the finest picture asked for (`PhxPool.cost.best = 1`).
5. The notices: Poly Haven's scans (CC0) and the Cinzel letters of the inscriptions (SIL Open Font Licence 1.1); see `../quiet_screen_v5/CREDITS.md`.
6. What's new in eight languages, the tests in `source/rig`, the purple check, and the page's weight below 100 MB.
