# The Quiet Screen: work in preparation (not released)

Two changes to the shared Quiet Screen, kept here until they ship in every app.

## visit46: La Citadelle, visited (Quiet Screen 4.6)

A place seen close, over the whole screen, in the screen's own Day and Night looks: drag to look around, scroll or pinch to
come closer, the − + and fit keys, and the About card in English, French and Haitian Creole. Grass and leaves move in the
wind (each picture's motion map) and, by Night, the stars twinkle.

* `apply_visit.py` patches `quiet_screen.html` 4.5 into 4.6.
* `places.py` carries the visits' words and their pictures' blocks; `make_visit.py` makes the motion map.
* `tests/t_visit46.js` checks the visit (60 checks). It ran on stand-in pictures: the two approved pictures are still to come.

## sky47: the sky and the weather (Quiet Screen 4.7)

* **Real clouds.** The photographed clouds of Babylon's sky (a Poly Haven sky, CC0), made into the one strip of sky the screen
  looks at (`make_cloud_strip.py` writes `clouds.webp`, 2048 by 2048 in grey: the clouds' brightness above, their cover below).
  They lie on a sheet two kilometres up and drift with the wind the panel sets, thinning away and building again as real
  clouds do. They are drawn with the land at the screen's own sharpness, their edges crisp. By day they take the light of the
  day chosen; by night the moon's.
* **The weather.** A new choice in the panel's Sky part: Fair, Showers, Rain. Rain greys the sky, darkens the land into the
  rain's haze, roughens the water, and changes in strength by itself, from a drizzle to a downpour and back. Streaks fall at
  three distances; rings spread where drops strike the water; a soft sound of rain on the water when the sound is on.
* `apply_sky.py` (the clouds), then `apply_wx.py` (the weather), patch 4.6 into 4.7.
* `make_preview47.py` writes a page to look at; `shoot.js` photographs it; `rec.js` films it on a virtual clock.

Still to do before release: a sway map for every place (so that every place's trees move in the wind), the words of the
Weather choice in each app's three languages, and the tests.
