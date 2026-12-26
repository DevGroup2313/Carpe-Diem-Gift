#!/bin/bash
# vset.sh : the falls laid into the valley's pictures -> real/vale/vale_*
S=${QS_WORK}; cd /home/user/Carpe-Diem-Gift/source/quiet_screen_v3/blender; export FALLS_FILMS=$S/real/raw FALLS_CUTS=$S/real/cuts
rm -f $S/real/vale/vale*; cp $S/real/vale/raw/vale* $S/real/vale/; $S/bl/bin/python land_falls.py set vale $S/elven/f_night $S/elven/f_day $S/real/vale/vale
