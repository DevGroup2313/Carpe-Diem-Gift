#!/bin/bash
# enc4.sh NAME : its shots faded into one another -> send/NAME.mp4 (KBITS; under 1 MB)
S=${QS_WORK}; F=$S/real/F; N=$1; B=${KBITS:-900}; Q="scale=1280:720:flags=lanczos,format=yuv420p,settb=AVTB,fps=31.25"; mkdir -p $S/real/send
IN=(); X=""; k=0; for d in $F/$N.[0-9]; do [ -d $d ] || continue; IN+=(-framerate 31.25 -i $d/f%04d.jpg); X+="[$k:v]$Q[s$k];"; k=$((k+1)); done
D=$(python3 -c "import glob; print(len(glob.glob('$F/$N.0/*.jpg'))/31.25)"); last=s0; for i in $(seq 1 $((k-1))); do o=$(python3 -c "print(round(($D-0.4)*$i,3))"); X+="[$last][s$i]xfade=transition=fade:duration=0.4:offset=$o[m$i];"; last=m$i; done; X+="[$last]format=yuv420p[v]"
for p in 1 2; do if [ $p = 1 ]; then O="-f null /dev/null"; else O="-movflags +faststart $S/real/send/$N.mp4"; fi
 ffmpeg -y -loglevel error "${IN[@]}" -filter_complex "$X" -map "[v]" -c:v libx264 -preset slow -pix_fmt yuv420p -b:v ${B}k -pass $p -passlogfile $F/$N -an $O; done
ls -la $S/real/send/$N.mp4 | awk '{print $5,$9}'; ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames:format=duration -of csv=p=0 $S/real/send/$N.mp4 | tr '\n' ' '; echo
