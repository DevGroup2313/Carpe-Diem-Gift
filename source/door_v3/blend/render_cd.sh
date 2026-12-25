#!/bin/bash
# Carpe Diem's door pictures: the books (with the hourglass's shadow) and the hourglass alone, both ways up, Day and Night.
# usage: PY=/path/to/a/python/with/bpy-4.2 bash render_cd.sh   (run from this folder; then python3 pack.py ../pack.json)
set -u
cd "$(dirname "$0")"
PY=${PY:-python3}
for m in day night; do
  CD_LAYER=books nice -n 19 $PY cd_scene.py $m down cd_books_$m.png 840 64 > r_books_$m.log 2>&1; echo "books $m $?"
  CD_LAYER=glass nice -n 19 $PY cd_scene.py $m down cd_glass_${m}_down.png 840 64 > r_gd_$m.log 2>&1; echo "glass down $m $?"
  CD_LAYER=glass nice -n 19 $PY cd_scene.py $m up cd_glass_${m}_up.png 840 64 > r_gu_$m.log 2>&1; echo "glass up $m $?"
done
echo "renders done"
