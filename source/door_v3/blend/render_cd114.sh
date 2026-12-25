#!/bin/bash
# Carpe Diem's door pictures for 1114: the same scene at 1,200 pixels (sharp on a Retina screen), the title's gilt mended
S=${DOOR_WORK:?a folder with bpyenv and these scripts}
cd $S
mkdir -p big
PY=$S/bpyenv/v311/bin/python
for m in day night; do
  CD_LAYER=books nice -n 15 $PY cd_scene.py $m down big/cd_books_$m.png 1200 72 > big/r_books_$m.log 2>&1; echo "books $m $? $(date +%T)"
  CD_LAYER=glass nice -n 15 $PY cd_scene.py $m down big/cd_glass_${m}_down.png 1200 72 > big/r_gd_$m.log 2>&1; echo "glass down $m $? $(date +%T)"
  CD_LAYER=glass nice -n 15 $PY cd_scene.py $m up big/cd_glass_${m}_up.png 1200 72 > big/r_gu_$m.log 2>&1; echo "glass up $m $? $(date +%T)"
done
echo "renders done"
