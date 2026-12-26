#!/bin/bash
# win.sh day|night [WINDOWS] : the valley's scene, only its two windows -> real/win/{day,night}/{left,right}
S=${QS_WORK}; rm -rf $S/real/win/src; mkdir -p $S/real/win/src $S/real/win/$1; cp $S/elven/full_src/*.py $S/real/win/src/; cp /home/user/Carpe-Diem-Gift/source/quiet_screen_v3/blender/land_hidden.py $S/real/win/src/; cd $S/real/win/src
export LAND_WINDOWS="${2:-left:-28.8,-22.4,8.0,12.0;right:25.8,30.6,4.0,10.4}" LAND_RES=1 LAND_ASSETS=$S/assets; [ $1 = day ] && export LAND_DAY=1
$S/bl/bin/python land_hidden.py $S/real/win/$1 draft > $S/real/win/$1.log 2>&1; grep "the wood\|rendered\|Error\|Traceback" $S/real/win/$1.log; ls $S/real/win/$1
