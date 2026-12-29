# Carpe Diem 1121


Build 1121 gives the Quiet Screen a real sky. The owner's words (29 December 2026): "the clouds are ugly and look fake"; and before
(14 December 2026): "All of the clouds looks fake and not cloud-like at all. I want real proper clouds that move about on the sky". From
the preview she chose the app's own sky colours by Day, then: "I want both options built in as choices for me to choose from at my
leisure".

## What changes

* **The sky** (`p_sky121.py`, `sky/`): a real photograph of fair-weather cumulus (Kloofendal 48d Partly Cloudy, Pure Sky, by Poly
  Haven, CC0), all round the horizon. By Day its clouds are drawn as photographed; its clear sky is in Carpe Diem's own sky colours or in
  the photograph's true colours, as she chooses in the screen's panel (Sky, Day sky; in French Ciel de jour), kept as the panel's other
  choices are. By Night the same clouds are drawn in the look's moonlit colours, in front of the moon, hiding the stars behind them. It
  drifts slowly and stands still when motion is held still; showers and rain still lay the overcast sheet over it.
* **The install kits** say build 1121 (`p_builders.py`).

## How it is made

1. `python3 -I cd1121.py IN_1120.html OUT.html`, run from this folder inside Carpe-Diem-Gift.
2. `release.py notes.json gift REPO` writes the build's record into the three projects, and the page is copied into them
   (`Mac project/carpe_diem.html`, `Windows project/carpe_diem.html`, `Fire tablet project/app/src/main/assets/carpe_diem.html`).
3. `release.py notes.json ios REPO PAGE` writes the iPhone and iPad repository (Offline-IOS), version 2026122911.

## Tests

`node tests/t_sky1121.js URL OUT` checks, by Day and by Night, that the Quiet Screen opens and carries the real sky, that the panel's
Day sky takes both choices, and that there is no page error.
