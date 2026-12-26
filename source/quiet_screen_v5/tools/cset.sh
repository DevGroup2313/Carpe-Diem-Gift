#!/bin/bash
# cset.sh : the fall laid into Velaris's pictures -> real/city/city_*
S=${QS_WORK}; cd /home/user/Carpe-Diem-Gift/source/quiet_screen_v3/blender; export FALLS_FILMS=$S/real/raw FALLS_CUTS=$S/real/cuts
rm -f $S/real/city/city*; cp $S/real/city/raw/city* $S/real/city/; $S/bl/bin/python land_falls.py set city $S/star/g_night $S/star/g_day $S/real/city/city
