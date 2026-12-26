#!/bin/bash
# cexp.sh : Velaris's dry pictures, without loss (once)
S=${QS_WORK}; cd /home/user/Carpe-Diem-Gift/source/quiet_screen_v3/blender; mkdir -p $S/real/city/raw; L=$S/real/city/raw/city
$S/bl/bin/python land_clean.py $S/star/g_night && $S/bl/bin/python land_clean.py $S/star/g_day && $S/bl/bin/python land_export.py $S/star/g_night/clean.npz $L png=1 land_top=15.6 $(cat $S/star/night_opts.txt) | cut -c1-140; $S/bl/bin/python land_export.py $S/star/g_day/clean.npz $L day=1 png=1 land_top=15.6 $(cat $S/star/day_opts.txt) | cut -c1-140; ls -la $S/real/city/raw | awk '{print $5,$9}'
