#!/bin/bash
# the hourglass and its parapet again, in the sun's true direction (the panorama had been turned the wrong way round)
S=/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad; cd $S/vreal; Q=light_a.txt; rm -f $Q; O=$S/vreal/nr/gold_sun; mkdir -p $O; export THREADS=3 SAND=purple PURPLEV=3 ING_METAL=gold
go(){ KRES=$3 SPP=$4 nice -n 13 $S/bl/bin/python near.py -- $O day $1 $2 > nr_sun_$1.log 2>&1; echo "$1 $? $(date -u +%H:%M)" >> $Q; }
go slab 1 2 64; go base 1 2 64; go states 10 2 48; go solo 1 2 72; go full 1 2 56; go flip 10 1.3 40; echo "SUN_DONE $(date -u +%H:%M)" >> $Q
