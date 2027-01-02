#!/bin/bash
# the hourglass in its ring: everything the card needs, gold first, then silver; quick masks beside
S=/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad; cd $S/vreal; Q=w_q.txt; rm -f $Q; G=$S/vreal/nr/wg; A=$S/vreal/nr/ws; mkdir -p $G $A; P="$S/bl/bin/python near2.py --"; export THREADS=4
go(){ local o=$1 m=$2 n=$3 k=$4 sp=$5; shift 5; env "$@" KRES=$k SPP=$sp nice -n 12 $P $o ${PS:-day} $m $n > nr_w_$(basename $o)_${m}_${PS:-day}.log 2>&1; echo "$(basename $o) $m ${PS:-day} $? $(date -u +%H:%M)" >> $Q; }
go $G slab 1 2 64 SAND=purple; go $G rest 1 2 80 SAND=purple; go $G base 1 2 56 SAND=purple; go $G states 9 2 48 SAND=purple; go $G states 9 2 48 SAND=natural; go $G full 1 2 40 SAND=purple; go $G full 1 2 40 SAND=natural; go $G mask 20 1 12 SAND=purple; go $G turn 20 1.5 36 SAND=purple; echo "GOLD_DAY $(date -u +%H:%M)" >> $Q
export ING_METAL=silver; go $A rest 1 2 80 SAND=purple; go $A turn 20 1.5 36 SAND=purple; echo "SILVER_DAY $(date -u +%H:%M)" >> $Q
