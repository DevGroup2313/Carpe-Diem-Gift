#!/bin/bash
# vale.sh NIGHT_DIR DAY_DIR LANDS_DIR [draft] : the water and the mist of both renders, the exports (dry, wet), and the maps for the screen
S=${S:?a work folder: S/elven holds the renders, S/water the built simulation, S/bl a Python with bpy, numpy and scipy}
export WATER_BUILD=$S/water; PY="nice $S/bl/bin/python"; N=$S/elven/$1; D=$S/elven/$2; L=$S/elven/$3/vale; X=$N/x/vale; mkdir -p $S/elven/$3 $N/x; dr=""; W=""
[ "$4" = draft ] && dr="draft=1" && W="n=16000 nf=8000"
NO="km=0.12 kg=6 ke=1.0 sat=1.15 moon=0.58,0.74,1.0 $NX"; DO="$DX"
$PY land_water.py $N $W $NW | grep -v "left out" || exit 1
$PY land_water.py $D $W $DW | grep -v "left out" || exit 1
rm -f ${L}_* $L.json $X*
$PY land_export.py $N/dry.npz $L $dr land_top=15.6 $NO | cut -c1-160 || exit 1
$PY land_export.py $N/wet.npz $X $dr land_top=15.6 $NO preview=elven | cut -c1-100 || exit 1
$PY land_export.py $D/dry.npz $L day=1 land_top=15.6 $DO | cut -c1-120 || exit 1
$PY land_export.py $D/wet.npz $X day=1 land_top=15.6 $DO preview=day | cut -c1-100 || exit 1
$PY land_water.py pack $N $D $L wet=$X "night=$NO" "day=$DO" || exit 1
ls -la ${L}* | awk '{print $5,$9}' | sed 's#/.*/##'; du -ch ${L}* | tail -1
