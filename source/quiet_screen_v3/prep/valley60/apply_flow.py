#!/usr/bin/env python3
"""apply_flow.py IN.html OUT.html (python3 -I): falling water that moves wherever a land's mask marks it (blue), instead of six falls drawn
from film. For a land whose note says flow: 1 (the hidden valley of the elves). Run after apply_moon.py."""
import sys
s = open(sys.argv[1], encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('expected %d, found %d: %r' % (n, c, old[:120]))
    s = s.replace(old, new)


rep('"  return ld;}",\nCLF,', '''"  return ld;}",
/* a land that marks its falling water in its mask (blue; the hidden valley of the elves): every fall of it moves, under the
   arches and down the cliffs alike. The water comes down in threads and in heavier bursts that stretch as they fall, each layer
   at its own pace, faster where it has fallen farther; it is paler where a burst passes and thinner between, so the rock shows
   through. uFd.y: the seconds, in a loop of 512 (every pace below brings the noise back to where it began in that time); uFd.x: how
   far this point's fall has run is not known, so the pace is one for all (some three degrees a second, as falls some seventy
   metres high look from the water) */
"vec3 flow(vec3 c,float az,float el,float w,float D){float a=az*57.29578,e=el*57.29578,T=uFd.y;",
"  float n0=texture2D(tN,vec2(a*0.061+0.13,e*0.031+T*0.015625)).g-0.5;a+=n0*0.22;",
"  float t1=texture2D(tN,vec2(a*0.42,e*0.0260+T*0.078125)).b;",
"  float t2=texture2D(tN,vec2(a*0.87+0.31,e*0.0430+T*0.140625)).b;",
"  float b1=texture2D(tN,vec2(a*0.36+0.57,e*0.0310+T*0.09375)).r;",
"  float b2=texture2D(tN,vec2(a*0.95+0.11,e*0.0560+T*0.171875)).r;",
"  float k=0.34*t1+0.26*t2+0.40*b1+0.30*b2;",
"  float m=smoothstep(0.44,0.88,k);",
"  float hi=max(c.r,max(c.g,c.b));vec3 wh=mix(c/max(hi,0.02),vec3(1.0),0.45);",
"  vec3 lit=max(c*1.42,wh*hi*1.30+wh*0.035*D),dim=c*0.70;",
"  return mix(c,min(mix(dim,lit,m),vec3(1.0)),w);}",
CLF,''')
rep('"  vec2 mk=texture2D(tM,t).rg;float A=mk.r*wB;",', '"  vec3 mk=texture2D(tM,t).rgb;float A=mk.r*wB;",')
rep('"  float fcv=0.0;if(uFc.x>0.0)ld=falls(ld,az,el,uF.y,fcv);",', '"  float fcv=0.0;if(uFc.x>0.0)ld=falls(ld,az,el,uF.y,fcv);",\n"  if(uFc.w>0.5&&mk.b>0.012)ld=flow(ld,az,el,clamp(mk.b*1.5,0.0,1.0),uLs.z);",')
# the note's word, the frames, the time
rep("var FA=fallsOf(M),dt=Math.min(0.25,Math.max(0,(t-o.at)/1000));", "var FA=fallsOf(M),FLW=M.flow?1:0,dt=Math.min(0.25,Math.max(0,(t-o.at)/1000));")
rep("t-o.at<(FA.n||o.T.w||o.cl?0:95))return;", "t-o.at<(FA.n||FLW||o.T.w||o.cl?0:95))return;")
rep("g.uniform4f(U.uFc,FA.n,FA.n?1:0,fr(cloudT/190),0);", "g.uniform4f(U.uFc,FA.n,FA.n||FLW?1:0,fr(cloudT/190),FLW);if(FLW)g.uniform4f(U.uFd,0,T%512,0,0);")
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('flow ok', len(s))
