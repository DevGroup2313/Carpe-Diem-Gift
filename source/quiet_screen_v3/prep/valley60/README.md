# The hidden valley of the elves (in preparation)

The scene is `../../blender/land_hidden.py`, with the shapes of `../../blender/elven_kit.py`. It is rendered dry; its water and its mist are
laid over the finished render by `../../blender/land_water.py`:

- `../../blender/water_sim.c` follows some tens of thousands of drops from each stream's lip down the measured rock (the air slows them, the
  rock turns them, ledges burst them), and walks through the banks of mist line of sight by line of sight, lit by the lamps and by the moon
  or the sun. It is built with gcc the first time.
- `vale.sh NIGHT DAY LANDS [draft]` does the whole chain: the water and mist of both renders, the land's pictures (dry), the still pictures
  for the lake's mirror (with the water), and the maps the screen needs to set the water and the mist moving.

These scripts change the Quiet Screen for it. Run each with `python3 -I`, in this order, on a copy of the screen's page:

1. `apply_moon.py IN.html OUT.html`: the crescent moon hangs in the free part of the sky nearest the snowy peak, clear of every line of
   the words and of the key in the corner, whatever the screen's size.
2. `apply_water.py IN.html OUT.html PATTERN.json`: falling water and mist that move, for a land that carries their maps. PATTERN.json is made
   once by `land_water.py pattern PATTERN.json`: how thick falling water is, moment by moment, at three depths of a fall.

`film.js PAGE OUTDIR PLACE n|d WxH DPR x,y,w,h SECONDS [FPS]` films the moving screen frame by frame, its clock moved by hand.

Nothing here is released yet.
