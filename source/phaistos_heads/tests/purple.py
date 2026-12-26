# purple.py IN... : how much of a picture is purple by Phaistos's rule (hue 230 to 332, a channel difference of 6 or more of 255), and where
import sys, numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(float); mx=a.max(2); mn=a.min(2); d=mx-mn; r,g,b=a[...,0],a[...,1],a[...,2]
    h=np.zeros_like(mx); k=d>0; m=k&(mx==r); h[m]=(60*((g-b)/np.where(d==0,1,d))%360)[m]; m=k&(mx==g)&(mx!=r); h[m]=(60*((b-r)/np.where(d==0,1,d))+120)[m]; m=k&(mx==b)&(mx!=r)&(mx!=g); h[m]=(60*((r-g)/np.where(d==0,1,d))+240)[m]
    p=(h>=230)&(h<=332)&(d>=6); s=np.where(p)
    hh=h[p]; print(f.split('/')[-1], '%.3f%%'%(100*p.mean()), 'rows', (int(s[0].min()),int(s[0].max())) if p.any() else '-', 'hue median %.0f'%np.median(hh) if p.any() else '', 'above 240: %.3f%%'%(100*((h>=240)&(h<=332)&(d>=6)).mean()), 'above 250: %.3f%%'%(100*((h>=250)&(h<=332)&(d>=10)).mean()))
    if p.any(): Image.fromarray((np.where(p[...,None],np.array([255,0,255]),a*0.4)).astype('uint8')).save(f.rsplit('.',1)[0]+'_purple.png')
