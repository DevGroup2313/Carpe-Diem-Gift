#!/bin/bash
# fetch_assets.sh [DEST] : the photo scans the landscapes use, into DEST (default: ../assets beside this folder).
# All are CC0 (public domain) assets from Poly Haven (polyhaven.com): textures at 1k (colour, roughness, height, normal)
# and models at 1k (.blend with their textures). Each file's MD5 is checked against Poly Haven's list.
# Needs bash, curl and python3. The downloads are data: they are kept apart from the scripts, and read by python -I.
set -e
here=$(cd "$(dirname "$0")" && pwd)
dest=${1:-$here/../assets}
mkdir -p "$dest/meta" "$dest/tex" "$dest/models"
TEX="white_stucco clay_plaster plastered_wall_02 yellow_plaster_02 patterned_clay_wall clay_block_wall large_sandstone_blocks_01
white_sandstone_blocks_02 seaworn_sandstone_brick clay_roof_tiles_02 reed_roof_04 rock_face cliff_side coast_sand_01 dry_ground_01
aerial_grass_rock brown_planks_05 palm_tree_bark"
MODELS="island_tree_01 island_tree_02 island_tree_03 searsia_lucida shrub_02 boulder_01 mountainside coastal_cliff_01 namaqualand_cliff_01"
for id in $TEX $MODELS; do
  [ -s "$dest/meta/$id.json" ] || curl -s --fail --max-time 30 "https://api.polyhaven.com/files/$id" -o "$dest/meta/$id.json"
done
python3 -I "$here/ph_list.py" "$dest/meta" tex $TEX > "$dest/tex.list"
python3 -I "$here/ph_list.py" "$dest/meta" model $MODELS > "$dest/model.list"
fetch() {
  while IFS=$'\t' read -r url rel md5; do
    out="$2/$rel"; mkdir -p "$(dirname "$out")"
    if [ -s "$out" ] && [ -n "$md5" ] && [ "$(md5sum "$out" | cut -d' ' -f1)" = "$md5" ]; then continue; fi
    for k in 1 2 3 4; do curl -s --fail --max-time 600 -o "$out" "$url" && break; echo "retry $k $rel"; done
    if [ -n "$md5" ] && [ "$(md5sum "$out" | cut -d' ' -f1)" != "$md5" ]; then echo "BAD md5 $rel"; fi
  done < "$1"
}
fetch "$dest/tex.list" "$dest/tex"
fetch "$dest/model.list" "$dest/models"
echo "assets in $dest"
