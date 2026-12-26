#!/bin/bash
# enc.sh n|d NAME [KBITS] : the four scenes one after another, 5.6 s each, a soft change between them -> simple/send/NAME.mp4
S=${QS_WORK}; W=$1; N=$2; B=${3:-330}; F=$S/simple/F; mkdir -p $S/simple/send; I=""; for p in moonlake mistlake dusklake lanternlake; do I="$I -framerate 24 -i $F/${p}_$W/f%04d.jpg"; done
Q="settb=AVTB,format=yuv420p"; G="[0]$Q[a];[1]$Q[b];[2]$Q[c];[3]$Q[d];[a][b]xfade=transition=fade:duration=0.5:offset=5.4[x];[x][c]xfade=transition=fade:duration=0.5:offset=10.8[y];[y][d]xfade=transition=fade:duration=0.5:offset=16.2,format=yuv420p[v]"
cd $S/simple/F; for P in 1 2; do O=$([ $P = 1 ] && echo "-f null /dev/null" || echo "-movflags +faststart $S/simple/send/$N.mp4"); ffmpeg -y -loglevel error $I -filter_complex "$G" -map "[v]" -c:v libx264 -preset veryslow -tune film -b:v ${B}k -pass $P -passlogfile $S/simple/F/log_$W -pix_fmt yuv420p $O || exit 1; done; ls -la $S/simple/send/$N.mp4 | awk '{print $5}'
