#!/bin/bash
# films.sh n|d : the four simple scenes, 6 seconds each, filmed picture by picture -> simple/F/<place>_<n|d>
S=${QS_WORK}; cd $S/elven; export NODE_PATH=$(npm root -g); W=$1; mkdir -p $S/simple/F; cp -n $S/real/p_real.html $S/simple/film_page.html
for p in moonlake mistlake dusklake lanternlake; do rm -rf $S/simple/F/${p}_$W; node film.js $S/simple/film_page.html $S/simple/F/${p}_$W $p $W 1280x720 1 0,0,1280,720 6 24 > $S/simple/F/${p}_$W.log 2>&1; done; echo done > $S/simple/F/$W.done
