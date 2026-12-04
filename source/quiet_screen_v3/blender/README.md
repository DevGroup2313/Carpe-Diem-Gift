# The Quiet Screen's landscapes

These scripts build the landscapes behind the Quiet Screen's lantern as 3D scenes in Blender and render them at night.
Each landscape is a band 90 degrees wide (azimuth -45 to 45) and 22.5 degrees high (elevation -0.75 to 21.75), seen
from a boat on the water.

The historical cities are imagined reconstructions. They follow the broad outline of what is known of each place, but
much of the detail is invented.

## Files

| File | What it does |
| --- | --- |
| `land_lib.py` | the camera, the terrain, the lamps, the four render passes, and saving the channels |
| `land_kit.py` | shapes for the ancient cities: temples, colonnades, walls, ships, palms |
| `land_real.py` | the realism kit (version 5): photo-scan surfaces, houses with real openings, scanned plants, the moon in colour |
| `land_city.py` | the starlit world's city (Ingenium and Clavis) |
| `land_ancient.py` | the ancient cities: alexandria, thebes, babylon, tenochtitlan, angkor, minoan |
| `land_elven.py` | the older elven landscape |
| `land_look.py` | composites the channels into a picture, as the Quiet Screen will show it |
| `land_preview.py` | the older preview of the grey channels |
| `tools/fetch_assets.sh` | downloads the photo scans (see below) |
| `tools/sample.py` | frames a whole band as a 16:9 screen shows it, with a simple stand-in for the water |

## The photo scans

The surfaces, trees and shrubs come from Poly Haven (polyhaven.com). Its assets are CC0 (public domain). They are not
kept in this repository. To fetch them (about 600 MB) into `./assets`, run:

```bash
bash tools/fetch_assets.sh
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
To render part of the band only, set `LAND_CROP=x0,x1,y0,y1` (fractions of the band; y is measured from the top).

The render has four passes:

1. the moon and the night sky alone, in colour;
2. what the lamps light, including the lamplight that falls from lit windows onto sills, reveals and streets;
3. the lamps and lit windows themselves, as the eye sees them;
4. the distance to each point, for the haze.

`land_look.py` adds them: the sky, the land in the moon's light, the lamplight, the haze with distance, the glow of the
city's lights in the air, a small halo round each bright light, a film curve and a faint grain.
