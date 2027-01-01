#!/usr/bin/env python3
"""screen_six.py QUIET_SCREEN_HTML : the Quiet Screen draws up to six falls, turns a fall round, fades its foot, and hides a fall behind
what its place's mask marks in blue (Quiet Screen, 31 December 2026; valley_falls.py makes the elven valley's six).

Each change is an exact replacement, found once; the file is left alone if one is not found (or if the change is already there).
- the shader's falls: six windows (they were four: the uniforms uFa to uFf hold six; 54 of the fragment shader's vectors in all, under the
  64 every device gives); a window whose width is given negative shows its film turned round; a window's fourth number in uFd is how much
  of its foot fades into the air; the mask's blue (0 in every place until now) hides a fall where something stands in front of it;
- cutsOf: six cuts, a cut's "m" turns it round, its "fade" fades its foot.
    python3 screen_six.py source/build/thoughts/quiet_screen.html"""
import sys

MARK = "uFa[6],uFb[6],uFd[6],uFe[6],uFf[6]"
EDITS = [
    ("uFa[4],uFb[4],uFd[4],uFe[4],uFf[4]", "uFa[6],uFb[6],uFd[6],uFe[6],uFf[6]"),
    ("vec3 falls(vec3 ld,float az,float el,out float cv){cv=0.0;", "vec3 falls(vec3 ld,float az,float el,float oc,out float cv){cv=0.0;"),
    ("for(int i=0;i<4;i++){if(float(i)>=uFc.x)break;vec4 r=uFa[i];vec2 q=vec2(az-r.x,r.y-el)*r.zw;if(q.x<0.0||q.y<0.0||q.x>1.0||q.y>1.0)continue;",
     "for(int i=0;i<6;i++){if(float(i)>=uFc.x)break;vec4 r=uFa[i];vec2 q=vec2((az-r.x)*abs(r.z),(r.y-el)*r.w);if(q.x<0.0||q.y<0.0||q.x>1.0||q.y>1.0)continue;if(r.z<0.0)q.x=1.0-q.x;"),
    ("float w=mix(cell(b,d.x,k,q-v*f,h),cell(b,d.x,mod(k+1.0,d.z),q+v*(1.0-f),h),f);w*=w;",
     "float w=mix(cell(b,d.x,k,q-v*f,h),cell(b,d.x,mod(k+1.0,d.z),q+v*(1.0-f),h),f);w*=w;if(d.w>0.0)w*=1.0-smoothstep(1.0-d.w,1.0,q.y);w*=1.0-oc;"),
    ("vec2 mk=texture2D(tM,t).rg;", "vec3 mk3=texture2D(tM,t).rgb;vec2 mk=mk3.rg;"),
    ("if(uFc.x>0.0)ld=falls(ld,az,el,fcv);", "if(uFc.x>0.0)ld=falls(ld,az,el,mk3.b,fcv);"),
    ("A=function(){return new Float32Array(16);}", "A=function(){return new Float32Array(24);}"),
    ("c=(M.cuts||[]).slice(0,4)", "c=(M.cuts||[]).slice(0,6)"),
    ("a.set([r[0]*DEG,r[1]*DEG,1/(r[2]*DEG),1/(r[3]*DEG)],i)", "a.set([r[0]*DEG,r[1]*DEG,(q.m?-1:1)/(r[2]*DEG),1/(r[3]*DEG)],i)"),
    ("d.set([t[4],0,q.n,0],i)", "d.set([t[4],0,q.n,q.fade||0],i)"),
]
NOTE = ("/* the falls: each is moved by as far as the water falls in that time",
        "/* 9.15 (valley_falls.py, screen_six.py): up to six falls; a window given a negative width shows its film turned round; uFd's fourth\n"
        "   number fades a fall's foot into the air; the mask's blue hides a fall where something stands in front of it (the bridge, its\n"
        "   railing, the rocks), so no film carries holes and none flickers through the bridge. Her words (31 December 2026): \"I want more\n"
        "   waterfalls added to really give the beautiful ethereal elven valley feel and animation\"; \"I want the curved or sideway\n"
        "   waterfalls from the original design, they never needed to be removed, just refined and improved.\" */\n"
        "/* the falls: each is moved by as far as the water falls in that time")


def main(path):
    s = open(path, encoding="utf-8").read()
    if MARK in s:
        print("screen_six.py: %s already draws six falls" % path); return
    for a, b in EDITS:
        if s.count(a) != 1:
            sys.exit("screen_six.py: found %d times: %s" % (s.count(a), a[:80]))
    for a, b in EDITS:
        s = s.replace(a, b)
    if s.count(NOTE[0]) == 1:
        s = s.replace(NOTE[0], NOTE[1])
    open(path, "w", encoding="utf-8").write(s)
    print("screen_six.py: %s draws six falls" % path)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
