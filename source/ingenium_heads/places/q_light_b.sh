#!/bin/bash
# the four buildings again, in the sun's true direction; the tower at its new place on the hill's crest (and its lamps there)
S=/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad; cd $S/vreal; Q=light_b.txt; rm -f $Q; export THREADS=2; B="nice -n 14 $S/bl/bin/python"
r(){ $B $1 -- $S/vreal/$2 $3 $4 $5 > ${2%.npy}.log 2>&1; echo "$2 $? $(date -u +%H:%M)" >> $Q; }
export D0=119 TXC=0.0083 BASEY=0.1289 BOX=1265,1585,240,580; r tower_card.py opes/tower2_day.npy 96 day; r tower_card.py opes/tower2_lamps.npy 120 lamps; unset D0 TXC BASEY BOX
r garden_card.py settings/ex3_day.npy 80 day; r poseidon_card.py guide/temple3_day.npy 88 day; r temple_card.py temple_day3.npy 88 day "1900 2720 10 404"; echo "B_DONE $(date -u +%H:%M)" >> $Q
