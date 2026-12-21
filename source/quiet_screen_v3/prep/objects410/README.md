# Quiet Screen 4.10: the boats

Her words (21 December 2026), of the previews: "I approve of the previews, please build them into the app, commit and push them
everywhere and continue working on my list of requests." Her choices (20 December 2026): the Minoan ship as the Minoan town's
second choice, the reed boat among Babylon's three, the white sailing ship for Numenor.

Made as the flowers of 4.9 were (`../../v49/flowers`): path traced in Blender 4.5 (Cycles), three pictures for each look.

* `fl_boats.py`: the three boats, each an original model. The Minoan ship: a planked hull painted with a frieze of running
  spirals, its stern sweeping up into a curled post, a spur at the bow, a cabin of posts and hide panels, a mast with a linen
  sail strengthened by a grid of bands (its yard braced round), stays, shrouds, garlands, oars resting on the water and two
  steering oars. The reed boat: three bundles of single reeds bound with cord every centimetre or two (closer on the horns),
  both ends drawn up into horns that curl back with their tips fanned out, pitch at the water, a reed mat and a jar inside.
  The white ship: a planked white hull with a blue strake between gilded lines, a raised stern with its cabin and windows, a
  swan-necked gilded prow ending in a scroll, a bowsprit, two masts each with a course and a topsail, a staysail, shrouds,
  stays and a pennant. By Night each is lit by the moon and its own lanterns.
* `boat_tex.py`: the painted frieze of running spirals and the dappled hide (`textures/`), drawn anew with numpy and PIL.
* `fl_render.py`: 4.9's renderer, with the boats' builders taken from `fl_boats.py` and a brighter moon for them by Night
  (`MOONK`). `venv45/bin/python fl_render.py OUT mship,reedboat,whiteship 256 720 day,night f,r`
* `apply_ob4.py`: 4.9's, with the boats in its map (each a choice of its place, `PLACE3X`), their sizes, and by Night a small
  soft pool of light under them.
* `pictures/`: the pictures (WebP) and each boat's record as the screen reads it.
