# The Quiet Screen's real sky (5.2, 29 December 2026)

Her words (29 December 2026): "the clouds are ugly and look fake", and before (14 December 2026): "All of the clouds looks fake and not
cloud-like at all. I want real proper clouds that move about on the sky". Her choice, from the preview: the app's own sky colours by
Day; then: "I want both options built in as choices for me to choose from at my leisure".

The sky is a real photograph of fair-weather cumulus (Kloofendal 48d Partly Cloudy, Pure Sky, by Poly Haven, CC0), all round the horizon:

- By Day its clouds are drawn as photographed, with their own light and shading. Its clear sky is drawn toward the app's own sky colours
  (the light of the hour), or left in the photograph's true colours: the choice is in the screen's panel, under Sky, as Day sky.
- By Night the same clouds are found in it (white rather than blue, against the clear sky's own blue at each height) and drawn in the
  look's moonlit colours, brighter near the moon; they pass in front of the moon, and the stars behind a cloud are hidden.
- It drifts slowly round (once in about half an hour), and stands still when motion is held still.
- Showers and rain still lay the grey sheet of an overcast sky over it.
- The starlit city's own night keeps its clear sky, so that its river of stars stays whole.

Files:
- `make_sky.py`: cuts the band the screen shows from the photograph's tone-mapped 8K JPG and writes `sky8192.webp` and `sky8192.json`.
- `patch_qs52_sky.py`: the change to `quiet_screen.html` (the shader, the stars' shader, the picture's loading, the panel's Day sky).
  `python3 patch_qs52_sky.py ../../quiet_screen.html sky8192.webp sky8192.json`
- `sky8192.webp`, `sky8192.json`: the picture and its measures, as the screen carries them (block `qsc-sky-data`).

The photograph takes the old cloud strip's own place among the screen's pictures, so no device needs more than before.
