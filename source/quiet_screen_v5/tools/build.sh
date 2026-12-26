#!/bin/bash
# build.sh [LANDS_DIR OUT.html] : the trial page with the filmed falls
S=${QS_WORK}; cd $S/star
SRC=/home/user/ingenium-mac-mini/source/build/thoughts/quiet_screen.html
python3 -I apply_vsky.py $SRC r1.html > /dev/null && python3 -I apply_moon.py r1.html r2.html && python3 -I apply_falls.py r2.html r3.html && python3 -I apply_simple.py r3.html r5.html $S/simple/moon/moon256.jpg && python3 -I apply_smoon.py r5.html r6.html && python3 -I apply_mirror.py r6.html r4.html || exit 1
bash $S/simple/mk2.sh $S/star/r4.html ${1:-$S/real/all} ${2:-$S/real/p_real.html} | tail -1; rm -f r1.html r2.html r3.html r5.html r6.html
