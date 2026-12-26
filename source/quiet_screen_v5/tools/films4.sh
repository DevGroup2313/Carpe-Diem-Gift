#!/bin/bash
# films4.sh PLACE n|d NAME : the whole view, then close views (X,Y of 640 x 360 boxes, in a window of 1600 x 900) -> F/NAME.0 .1 .2 .3
S=${QS_WORK}; cd $S/elven; export NODE_PATH=$(npm root -g); F=$S/real/F; P=$1; L=$2; N=$3; shift 3; PG=${PAGE:-$S/real/p_real.html}
rm -rf $F/$N.*; node film.js $PG $F/$N.0 $P $L 1600x900 1 0,0,1600,900 ${SECS:-2.6} 30 > $F/$N.0.log 2>&1 &
i=1; for xy in "$@"; do node film.js $PG $F/$N.$i $P $L 1600x900 2 $xy,640,360 ${SECS:-2.6} 30 > $F/$N.$i.log 2>&1 & i=$((i+1)); done
wait; cat $F/$N.?.log
