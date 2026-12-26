# The Quiet Screen's landscapes

These scripts build the landscapes behind the Quiet Screen's lantern as 3D scenes in Blender and render them at night.
Each landscape is a band 90 degrees wide (azimuth -45 to 45) and 22.5 degrees high (elevation -0.75 to 21.75), seen
from a boat on the water.

The historical cities are imagined reconstructions. They follow the broad outline of what is known of each place, but
much of the detail is invented. The elven valley and the starlit city are imagined places; they copy no film, drawing
or book.

## Files

| File | What it does |
| --- | --- |
| `land_lib.py` | the camera, the terrain, the lamps, the four render passes, and saving the channels |
| `land_kit.py` | shapes for the ancient cities: temples, colonnades, walls, ships, palms |
| `land_real.py` | the realism kit (version 5): photo-scan surfaces, houses with real openings, scanned plants, the moon in colour |
| `land_city.py` | the starlit world's city (Ingenium and Clavis) |
| `land_vale.py` | the elven valley: halls on terraces, a great bridge, waterfalls (every app, as a choice); `skyline` prints its outline |
| `land_ancient.py` | the ancient cities: alexandria, thebes, babylon, tenochtitlan, angkor, minoan |
| `land_hidden.py` | in preparation: the hidden valley of the elves. Halls with swept roofs over a gorge of scanned cliffs, a gallery over falling water, two bridges, a snowy peak |
| `elven_kit.py` | the shapes of its buildings: halls, galleries, towers, pavilions, bridges, stairs, lanterns |
| `land_velaris.py` | in preparation: the city of starlight on its river, for the starlit world |
| `land_elven.py` | the older elven landscape |
| `land_look.py` | composites the channels into a picture, as the Quiet Screen will show it |
| `land_preview.py` | the older preview of the grey channels |
| `tools/fetch_assets.sh` | downloads the photo scans (see below) |
| `tools/fetch_hidden.py` | downloads the further scans of the hidden valley |
| `tools/sample.py` | frames a whole band as a 16:9 screen shows it, with a simple stand-in for the water |

## The photo scans

The surfaces, trees and shrubs come from Poly Haven (polyhaven.com). Its assets are CC0 (public domain). They are not
kept in this repository. To fetch them (about 600 MB) into `./assets`, run:

```bash
bash tools/fetch_assets.sh
```

The hidden valley of the elves uses more of them (sea cliffs, rock faces, a jacaranda, slates). Fetch those too, into the same
folder:

```bash
python3 -I tools/fetch_hidden.py ./assets
```

Each file's MD5 is checked against Poly Haven's list. The downloads are treated as data: Blender opens the `.blend` files
with its script auto-run turned off. To keep them elsewhere, give the folder as the first argument, and set
`LAND_ASSETS` to it when rendering.

## Rendering

Blender 5.3 is used as a Python module (`pip install bpy`). The scripts also need numpy, scipy and Pillow.

```bash
LAND_ASSETS=./assets python land_ancient.py alexandria out/alex test
```

```bash
python land_look.py out/alex/channels.npz out/alex.png world=elven cut=0
```

The mode is `draft`, `test` or `final` (more samples each step); `check` builds the scene and stops before rendering.
`land_vale.py` also has `skyline`, which prints how high the land rises at each bearing, so that it stays clear of the
words.
To render part of the band only, set `LAND_CROP=x0,x1,y0,y1` (fractions of the band; y is measured from the top).

The render has four passes, and a fifth for falling water:

1. the moon and the night sky alone, in colour;
2. what the lamps light, including the lamplight that falls from lit windows onto sills, reveals and streets;
3. the lamps and lit windows themselves, as the eye sees them;
4. the distance to each point, for the haze.
5. where a land has falling water that its scene marks (the hidden valley), that water alone. `land_export.py` puts it in the
   mask's blue channel, and the Quiet Screen sets it moving there.

`land_look.py` adds them: the sky, the land in the moon's light, the lamplight, the haze with distance, the glow of the
city's lights in the air, a small halo round each bright light, a film curve and a faint grain.

## By day

Set `LAND_DAY=1` to render the same city by day. The sun then shines from the moon's bearing, 27 degrees up, in a warm
white, and a pale blue sky fills the shadows. The moon stands behind the eye and to one side in every city, so each
house shows a face in the sun and a face in shade. The lamps and windows stay dark. There are two renders only: the land
in the sun, and the distance to each point.

```bash
LAND_DAY=1 LAND_ASSETS=./assets python land_ancient.py thebes out/thebes_day final
```

```bash
python land_export.py out/thebes_day/channels.npz final/thebes day=1
```

With `day=1`, `land_export.py` writes `final/thebes_day_land.jpg` and `final/thebes_day.json` only. It keeps the same
rows as the night's pictures, so that the night's mask serves for both. Export the night first. `places.py` then gives
the Quiet Screen the day picture beside the night's, and the Quiet Screen shows it by day, under a day sky.

## The classical cities, and the bands for a page's head (26 December 2026)

Rome (`land_rome.py`), Athens (`land_athens.py`) and Alexandria (`land_pharos.py`) stand on their own kit:

- `classic_kit.py`: the orders (Doric, Ionic, Corinthian, Tuscan), entablatures, pediments with figures, temples, arcades,
  basilicas, stoas, a triumphal arch, obelisks, a theatre, a lighthouse, houses, statues, people, quays, ships;
- `grove_kit.py`: trees from scanned plants (pine, cypress, olive, plane, bushes);
- `classic_scene.py`: what the scenes share: the two views, the ground, the lamps, the light, the ways to render;
- `tools/fetch_classic.py` fetches the scans they use (Poly Haven, CC0).

Little is left of most of these buildings. Their places follow the ancient descriptions and the ruins in broad lines, drawn
closer together; the water before Rome and Athens is imagined; the shapes are this folder's own.

```bash
LAND_VIEW=head LAND_RES=1.5 LAND_DAY=1 LAND_ASSETS=./assets python land_rome.py out/rome_day wide
```

`LAND_VIEW=head` renders 160 by 20 degrees from 7 metres over the water, for the head of a page, where one looks along the
shore and comes nearer; without it the scene gives the Quiet Screen's band. `head_planes.py` makes the head's planes from
a day's and a night's render: the light, the colour, the outline and the distance, each a small picture.

```bash
python head_planes.py out/rome_day out/rome_night out/planes/rome centre=0.5
```

The letters on the arch and on the temples are set in Cinzel (SIL Open Font Licence), given by its path in `LAND_FONT`; without
it the inscriptions stay blank.

### Babylon (`land_ishtar.py`)

The Ishtar Gate in its two heights, the walls of lions along the Processional Way, the palace of Nebuchadnezzar, terraced gardens,
the stepped tower Etemenanki, the temple of Ninmah, the town and its river boats:

- `babylon_beasts.py`: the lion, the bull and the dragon as raised reliefs, modelled for this folder after the known glazed bricks;
- `babylon_kit.py`: glazed and baked brick, bands of rosettes, stepped battlements, gate towers, buttressed walls, the stepped tower
  with its flights, planted terraces, houses, standards, guardian bulls, round reed boats.

The gate and the lions follow the excavated remains and their rebuilding in Berlin in broad lines. The arrangement is drawn closer together,
the basin before the gate is imagined, and nobody has found where the Hanging Gardens stood, or whether they stood in Babylon at all. The
height of the stepped tower is not certain: an ancient tablet makes it about 91 metres, and some scholars think of far less; here it is about 72.
