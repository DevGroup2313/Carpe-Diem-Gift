# Quiet Screen 4.9: the flowers as path-traced pictures

Her words (20 December 2026): "The sounds is too sharp, loud and echoey... It does not sound like the Vesta page in the
slightest. The flowers still look fake and cartoonish."

## The sound

The screen already plays Vesta's own sounds, voice for voice (4.8, `objects48/apply_ob3.py`). The fault was in the preview
films: their track was made outside the browser (`objects48/stone_wav.py`), without the browser's own levelling of the echo
(a convolver's "normalize"), so the echo was about 100 times too strong, and the whole was then turned up by about 20 dB.
`stone_offline.js` now makes each film's track with the browser's own sound engine (an OfflineAudioContext), from Vesta's own
code taken word for word from `carpe_diem_1095/p_vesta95.py`, at Vesta's own level, with nothing made louder afterwards.

## The flowers

No longer drawn live from a model: each is drawn from pictures made by following the light (Blender 4.5, Cycles), the way
films are rendered. The petals are thin, and light passes through them; they have fine veins; the sky and the sun light them
by Day; by Night the same flower is lit from within.

* `fl_geo.py`: petals (each its own outline, cupping, curve, midrib, waved edge, unevenness), tubes, lathes, floating leaves.
* `fl_mat.py`: the materials: petals (colour along their length, inside and outside, veins, light through them, their own
  light by Night), floating leaves (veins, a fine net, the rim's colour, water on them), and others.
* `fl_render.py`: the flowers and their renders. For each look, three pictures: the flower alone, its reflection (seen from as
  far below the water), and its leaves alone, each with its size and where the flower's foot on the water lies in it, and the
  flower's front waterline (so that the screen can let it sink a little and hide what goes under).
  `venv45/bin/python fl_render.py OUT lotus,wl_white,wl_blue 128 720 day,night f,r,p`
* `assemble.py`: gathers one flower's pictures from several render folders.
* `apply_ob4.py`: puts them in the screen (after `objects48/apply_ob3.py`): the leaves, then the reflection, then the flower;
  by Night a soft halo and its light on the water. A press is answered as in 4.8 (Vesta's stones).
* `comp.py`: a quick look at a flower as the screen lays it. `ob3shot.js`: close shots of the screen.

Done and released (Clavis 205, Carpe Diem 1101 and The Forge 664 on 20 December 2026; Ingenium 8.63 and Phaistos 3.57 on
21 December 2026): the pink lotus (Angkor), the blue water lily (Thebes, the starlit city), the white water lily
(Alexandria, the elven valley, the vale; one of Babylon's three), the red hibiscus (La Citadelle), the red dahlia
(Tenochtitlan), the Madonna lily (the Minoan town), the moonflower and the night-blooming cereus (Velaris), the pomegranate
blossom (Babylon). Pictures in `pictures/` (WebP; the JSON as the screen reads it). Next: the boats (the Minoan ship, the reed
boat, the white sailing ship), whose builders are written in `fl_render.py` but not yet good enough to show.

A page that keeps the pictures in a file beside it (Ingenium's and Phaistos's, `carried.py`) fetches them the first time they
are wanted. While they come, the water is left empty (not the lantern), and the scene is drawn again once they are in, also
when it is held still (`o4Wait`, `O4CB` in `apply_ob4.py`; added on 21 December 2026 after a check of Phaistos 3.57).
