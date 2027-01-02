#!/bin/bash
# the hourglass in its rolling ring: the stone and cradle with the wheel's shadow, the wheel alone at rest and in its turn, by Day and by fire
S=/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad; cd $S/vreal; Q=w_q.txt; rm -f $Q; G=$S/vreal/nr/wg; A=$S/vreal/nr/ws; mkdir -p $G $A $G/fire $A/fire; P="$S/bl/bin/python near2.py --"; export THREADS=4 SAND=purple
go(){ local o=$1 ps=$2 m=$3 n=$4 k=$5 sp=$6; KRES=$k SPP=$sp nice -n 12 $P $o $ps $m $n > nr_w_$(basename $(dirname $o))_$(basename $o)_${m}_$ps.log 2>&1; echo "$(basename $o) $m $ps $? $(date -u +%H:%M)" >> $Q; }
go $G day front 1 2 12; go $G day rest 1 2 80; go $G day base 1 2 64; go $G day mask 1 2 12; go $G/fire fire rest 1 2 64; go $G/fire fire base 1 2 48; echo "GOLD_REST $(date -u +%H:%M)" >> $Q
go $G day turn 20 1.5 36; echo "GOLD_TURN $(date -u +%H:%M)" >> $Q
export ING_METAL=silver; go $A day rest 1 2 80; go $A day base 1 2 64; go $A/fire fire rest 1 2 64; go $A/fire fire base 1 2 48; echo "SILVER_REST $(date -u +%H:%M)" >> $Q; go $A day turn 20 1.5 36; echo "SILVER_TURN $(date -u +%H:%M)" >> $Q
