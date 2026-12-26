#!/bin/bash
# full.sh : the lake at its full size, by Night, then by Day (from a copy of the sources)
S=${QS_WORK}; cd $S/simple/full_src; export LAND_RES=1 LAND_ASSETS=$S/assets
rm -f $S/simple/f_night.done $S/simple/f_day.done
T0=$(date +%s); nice $S/bl/bin/python land_lake.py $S/simple/f_night draft > $S/simple/f_night.log 2>&1; echo "night exit $? in $(( $(date +%s) - T0 )) s" > $S/simple/f_night.done
T0=$(date +%s); LAND_DAY=1 nice $S/bl/bin/python land_lake.py $S/simple/f_day draft > $S/simple/f_day.log 2>&1; echo "day exit $? in $(( $(date +%s) - T0 )) s" > $S/simple/f_day.done
