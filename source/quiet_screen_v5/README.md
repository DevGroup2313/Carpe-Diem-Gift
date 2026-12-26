# The Quiet Screen 5 (in preparation)

Not released. The parts of the Quiet Screen's next version, kept here while the owner looks at the previews.

The owner's words (26 December 2026): "The waterfalls are all still weirdly placed and also look really fake."

## What changes

- **The falls of the elven valley and of Velaris are real, filmed water.** Until now they were computed. Each comes from a film of a real fall
  (CREDITS.md) and is laid into the rendered land. Each stands where such a fall would stand: the great ones at the head of the valley, down a
  high cliff; the two small ones of the elven valley over the edge of a cliff, out of a wood, and down into trees. None comes out from under a building.
- **The dark stains on the rock are gone.** The computed falls had darkened the rock along their way; the stains stayed in the pictures after the
  water was taken out. The pictures are now made from the clean render (`blender/land_clean.py`).
- **A small wood** stands where each side fall comes down, so that the water ends among trees and not on a roof (`blender/land_hidden.py`, WOOD).
- **Four simple scenes** beside the cities: the Moonlit lake, the Moon in mist, Dusk and the Lantern, by Day and by Night. All four stand on one
  lake (`../quiet_screen_v3/blender/land_lake.py`, `lands/lake`); the page draws what makes each of them. They follow each app's own colours; the last
  light of Dusk is rose and violet where the app's own night is violet, and gold where it is not (so none of it is purple in Phaistos).
- The sky, the moon and the lake's mirror (the page's parts below).

## The parts

- `page/`: each script changes the Quiet Screen's page (`quiet_screen.html`), in this order: `apply_vsky`, `apply_moon`, `apply_falls`, `apply_simple`,
  `apply_smoon`, `apply_mirror`. Each stops if a line it looks for is not found exactly.
- `lands/vale`, `lands/city`, `lands/lake`: the finished pictures the page carries (land by night and by day, lights, mask, glow, the water's sheet `_falls.webp`,
  and the land with its water at one moment for the mirror).
- `pack/places50.py`: the packer with the new places and the `cuts` a land may carry. At release its new lines go into each app's own packer.
  `pack/words_scenes.py`: the simple scenes' names and words in Spanish, Portuguese, Italian, Dutch and German (the packer has the English, the French
  and the Haitian Creole).
- `tools/`: how the pictures and the trial page are made, and how the page is filmed for a preview (`QS_WORK` names the working folder); `tools/lake/`: the same for the four simple scenes.
- The falls themselves: `../quiet_screen_v3/blender/land_falls.py` (its first lines explain how the water is lifted off the rock).

## A note on previews

The films of 25 and 26 December made before 07:28 UTC were taken with a faulty tool: the page's clock ran on while each picture was taken, so the
water jumped by most of a second from one picture to the next. `tools/film.js` now stops the clock first.
