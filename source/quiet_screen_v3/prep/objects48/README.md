# The floating things in live 3D (Quiet Screen 4.8, in preparation, 20 December 2026)

Each place has a thing for the day (a real flower or an ornate boat) and one for the night (a precious lamp or a magical light),
drawn live in WebGL at the screen's full sharpness; pressed, it sinks with a low thud and rises with a flourish.

- `kit2.py`: meshes and painted texture sheets (numpy; ambient occlusion from Blender's mathutils, the `bpy` module).
- `things2.py`: the models so far: lotus (Angkor, day), alabaster (Thebes, night), barque (Thebes, day), starlight (Velaris, night).
  `python3 -I things2.py models2.json [ids]`
- `ob3.js`: the renderer (the scene's own sky as a cube for reflections, the land's Hable curve, sway, flames, glows).
- `apply_ob3.py`: patches the Quiet Screen (the output of `sky47/apply_wx.py`): `python3 -I apply_ob3.py IN.html OUT.html models2.json ob3.js`.
- `plop_wav.py`, `rec3.js`, `ob3shot.js`: preview films with the press sound (a soft plop, nothing under it), and close checks.
- La Citadelle's thing: the red hibiscus by day, the same flower glowing by night (`hibiscus`, `hibiscus_glow`).
