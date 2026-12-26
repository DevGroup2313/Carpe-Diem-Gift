#!/bin/bash
# vclean.sh [day|night|both] : the valley's clean pictures (no old stains, the windows laid in), without loss -> real/vale/raw
S=${QS_WORK}; cd /home/user/Carpe-Diem-Gift/source/quiet_screen_v3/blender; mkdir -p $S/real/vale/raw; L=$S/real/vale/raw/vale; w=${1:-both}
NO="km=0.12 kg=6 ke=1.0 sat=1.15 moon=0.58,0.74,1.0"
night() { $S/bl/bin/python land_clean.py $S/elven/f_night $([ -f $S/real/win/night/left/at.json ] && echo $S/real/win/night) && $S/bl/bin/python land_export.py $S/elven/f_night/clean.npz $L png=1 land_top=15.6 $NO | cut -c1-140; }
day() { $S/bl/bin/python land_clean.py $S/elven/f_day $S/real/win/day && $S/bl/bin/python land_export.py $S/elven/f_day/clean.npz $L day=1 png=1 land_top=15.6 | cut -c1-140; }
[ $w != day ] && night; [ $w != night ] && day; ls -la $S/real/vale/raw | awk '{print $5,$9}' | tr '\n' ' '
