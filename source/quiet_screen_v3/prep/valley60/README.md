# The hidden valley of the elves (in preparation)

The scene is `../../blender/land_hidden.py`, with the shapes of `../../blender/elven_kit.py`. These two scripts change the Quiet
Screen for it. Run each with `python3 -I`, in this order, on a copy of the screen's page:

1. `apply_moon.py IN.html OUT.html`: the crescent moon hangs in the gorge's notch beside the snowy peak, clear of the words.
2. `apply_flow.py IN.html OUT.html`: falling water moves wherever the land's mask marks it (its blue channel, from the scene's fifth
   render), under the arches and down the cliffs alike.

Nothing here is released yet.
