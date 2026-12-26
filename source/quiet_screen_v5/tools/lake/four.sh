#!/bin/bash
# four.sh n|d NAME [SIZE] [LIGHT] : builds the trial page and takes the four simple scenes, on one sheet
S=${QS_WORK}; W=$1; N=$2; Z=${3:-1440x900}; LT=${4:-}
[ -z "$NOB" ] && { $S/real/build.sh > $S/simple/build.log 2>&1 || { tail -3 $S/simple/build.log; exit 1; }; }
python3 - "$W" "$Z" "$LT" <<PY
import json,sys
S='$S'; w,z,l=sys.argv[1:4]; J=[]
for p in ('moonlake','mistlake','dusklake','lanternlake'):
    j=dict(out=f'{S}/simple/out/{p}_{w}.png',place=p,when=w,size=z,dpr=1)
    if l: j['light']=l
    J.append(j)
json.dump(J,open(f'{S}/elven/s1.json','w'))
PY
cd $S/elven; NODE_PATH=$(npm root -g) node st.js $S/real/p_real.html s1.json | grep -v " ok *$"; $S/bl/bin/python -I - "$N" "$W" <<PY
import sys
from PIL import Image
S='$S/simple/out/'; ims=[Image.open(S+p+'_'+sys.argv[2]+'.png').convert('RGB') for p in ('moonlake','mistlake','dusklake','lanternlake')]
w,h=ims[0].size; k=720/w if w>h else 340/w; a,b=int(w*k),int(h*k)
if w>h:
    o=Image.new('RGB',(a*2+8,b*2+8)); [o.paste(im.resize((a,b),Image.LANCZOS),((i%2)*(a+8),(i//2)*(b+8))) for i,im in enumerate(ims)]
else:
    o=Image.new('RGB',(a*4+24,b)); [o.paste(im.resize((a,b),Image.LANCZOS),(i*(a+8),0)) for i,im in enumerate(ims)]
o.save(S+sys.argv[1]+'.png')
PY
