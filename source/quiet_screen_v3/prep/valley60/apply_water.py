#!/usr/bin/env python3
"""apply_water.py IN.html OUT.html PATTERN.json (python3 -I): real falling water and real mist on the Quiet Screen, for a land that carries
their maps (land_water.py; its note says water: {...}). Run after apply_moon.py, before apply_simple.py; it takes the place of apply_flow.py.

The owner's words (25 December 2026): "The waterfalls and fogs and mist still look really bad and fake please fix it."

What the land carries: flow (how thick the water is before each point, how thick its spray, where across the stream the point is), path (when
the water there left the lip, how long ago), air (how thick the mist is, how much of it the falls throw up, how far off), wl and dwl (white
water and mist in the light there, by night and by day). What the page carries once: the pattern (qsc-water-data): how thick falling water is,
moment by moment, across a dozen metres, at three depths of its fall. The water at a point is the pattern at the moment it left the lip."""
import json
import sys

s = open(sys.argv[1], encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('expected %d, found %d: %r' % (n, c, old[:140]))
    s = s.replace(old, new)


# ---------- the shader ----------
rep('"uniform vec4 uO,uA,uLd,uLs,uF,uOg,uOrb,uFa[6],uFb[6],uFc,uFd,uFe,uFf,uSw,uGr,uGs,uPk,uOb,uW;uniform vec3 uCam;uniform mat3 uCM;",',
    '"uniform vec4 uO,uA,uLd,uLs,uF,uOg,uOrb,uFa[6],uFb[6],uFc,uFd,uFe,uFf,uSw,uGr,uGs,uPk,uOb,uW,uWa,uWb,uWc,uWd;uniform vec3 uCam;uniform mat3 uCM;",')
rep('"  return ld;}",\nCLF,', '''"  return ld;}",
/* a land that carries its falling water and its mist as maps (apply_water.py, blender/land_water.py). The maps lie in one picture (tW): the
   flow over its first four sevenths; under it, at half size, the path (left) and the air (right); under those, a quarter of the size, four
   side by side: white water in the great light, what the lamps add to it, the mist in the great light, what the lamps add to that. The
   pattern of falling water is the picture tF: time downward, twelve metres across, in four columns, each made for points twice as wide.
   uWa: whether this land has them, the falls' time (in loops), the side the light comes from, how wide a point of the screen is (radians);
   uWb: the loop (s), the pattern's width (m), the widest stream (m), the longest fall (s); uWc: what white stands for in the maps (water,
   spray, mist) and in the pattern; uWd: half a point of the smaller maps, and two clocks for the mist (the wind's; its own) */
"vec3 wpt(float c,float s,float l){return texture2D(tF,vec2((l*256.0+4.0+248.0*fract(c/uWb.y))*0.0009765625,fract(s))).rgb*uWc.w;}",
"vec3 wli(vec2 t,float k){return texture2D(tW,vec2((k+t.x)*0.25,(6.0+t.y)*0.142857143)).rgb;}",
"void water(vec2 t,float az,float el,inout vec3 ld,inout vec3 lg){",
"  vec3 f=texture2D(tW,vec2(t.x,t.y*0.571428571)).rgb;vec2 h=clamp(t,uWd.xy,1.0-uWd.xy);vec3 ai=texture2D(tW,vec2(0.5+0.5*h.x,(2.0+h.y)*0.285714286)).rgb;",
"  float tau=f.r*f.r*uWc.x,sp=f.g*f.g*uWc.y,mt=ai.r*ai.r*uWc.z;",
/* the water: the pattern where and when it left the lip; the spray behind it, slower; the grain of its drops */
"  if(tau+sp>0.006){vec3 pa=texture2D(tW,vec2(0.5*h.x,(2.0+h.y)*0.285714286)).rgb;",
"    vec2 pv=pa.rg-0.50196;float ag=pa.b*uWb.w,c=f.b*uWb.z,sq=uWa.y-atan(pv.y,pv.x)*0.159154943,ok=min(length(pv)*2.1,1.0);",
"    float l=clamp(floor(log2(max(ai.b*1000.0*uWa.w,0.001)*20.6612)+0.5),0.0,3.0);",
"    float z=log(max(4.905*ag*ag,0.3)),a1=clamp((z-1.09861)*0.649160,0.0,1.0),a2=clamp((z-2.63906)*0.785569,0.0,1.0);",
"    vec3 w1=vec3(1.0-a1,a1*(1.0-a2),a2),w2=vec3(0.0,1.0-a2,a2);",
"    float p1=dot(wpt(c,sq,l),w1),p2=dot(wpt(4.44-c*0.577,sq+0.37-0.02*ag,l),w2),p3=dot(wpt(2.28+c*2.0,sq*2.0+0.61,min(l+1.0,3.0)),w2);",
"    p1=mix(1.0,p1,ok);p2=mix(1.0,p2,ok);p3=mix(1.0,p3,ok);",
"    float q=0.73*p1+0.16*p2+0.11*p3,dx=(dot(wpt(c+0.24,sq,l),w1)-p1)*ok,a=1.0-exp(-tau*pow(q,1.35)-sp*(0.40+0.35*p2+0.25*p3));",
"    float li=clamp(0.31+0.91*(1.0-exp(-0.82*q))-0.05*uWa.z*dx*min(tau,1.5),0.30,1.25);",
"    vec3 wm=grade(dlift(wli(h,0.0),uLs.w)),wl=wli(h,1.0),to=ld+lg,tw=wm+wl;",
"    ld=sqrt(mix(ld*ld,wm*wm*li,a));lg=max(sqrt(mix(to*to,tw*tw*li,a))-ld,vec3(0.0));}",
/* the mist: billows drift through the banks with the wind; what the falls throw up boils, and rises */
"  if(mt>0.003){float u=uWd.z,b=uWd.w;",
"    float n1=0.62*texture2D(tN,vec2(az*4.7-u*2.0,el*11.0+0.13)).g+0.38*texture2D(tN,vec2(az*8.3-u*5.0,el*21.0+0.61+u)).r;",
"    float n2=0.60*texture2D(tN,vec2(az*13.0+0.31-u*2.0,el*9.0-b*8.0)).g+0.40*texture2D(tN,vec2(az*19.0+0.07+u,el*14.0-b*13.0)).r;",
"    float n=smoothstep(0.24,0.76,mix(n1,n2,ai.g)),am=1.0-exp(-mt*(0.30+1.40*n));",
"    vec3 cm=grade(dlift(wli(h,2.0),uLs.w)),cl=wli(h,3.0),to=ld+lg,tm=cm+cl;",
"    ld=sqrt(mix(ld*ld,cm*cm,am));lg=max(sqrt(mix(to*to,tm*tm,am))-ld,vec3(0.0));}}",
CLF,''')
rep('"  float fcv=0.0;if(uFc.x>0.0)ld=falls(ld,az,el,uF.y,fcv);",',
    '"  float fcv=0.0;if(uFc.x>0.0)ld=falls(ld,az,el,uF.y,fcv);",\n"  vec3 lg=texture2D(tG,t).rgb;if(uWa.x>0.5)water(t,az,el,ld,lg);",')
rep('"  vec3 lg=texture2D(tG,t).rgb;float pk=uPk.w>0.0?pkf(az,el):0.0;",', '"  float pk=uPk.w>0.0?pkf(az,el):0.0;",')

# ---------- the pattern: in the page, read once ----------
rep('var FILM={m:null,src:"",img:null,ok:false,bad:false,tried:false};', '''var FILM={m:null,src:"",img:null,ok:false,bad:false,tried:false};
/* the pattern of falling water (this file's block "qsc-water-data"; blender/land_water.py pattern): its picture and its measures */
var WAT={m:null,src:"",bad:false};
function waterMeta(){if(WAT.m||WAT.bad)return WAT.m;try{var el=document.getElementById("qsc-water-data"),D=el?JSON.parse(el.textContent):null;
    if(D&&D.a&&D.m&&D.m.loop>0&&D.m.wide>0&&D.m.max>0){WAT.m=D.m;WAT.src=D.a;}else WAT.bad=true;}catch(e){WAT.bad=true;}return WAT.m;}
/* what a land's water needs, if it has any and the page has the pattern: its maps by name */
function waterParts(L,M){return M.water&&L.flow&&L.path&&L.air&&L.wl&&waterMeta()?["flow","path","air","wl"].concat(L.day&&L.dwl?["dwl"]:[]).concat(L.still?["still"]:[]).concat(L.dstill?["dstill"]:[]).concat(["pat"]):[];}''')

# ---------- loading ----------
rep('.concat(L.day?["day"]:[]),dm=L.dayMeta;', '.concat(L.day?["day"]:[]).concat(waterParts(L,M)),dm=L.dayMeta;')
rep('      im.src=L[k];});', '      im.src=k==="pat"?WAT.src:L[k];});')
# the small pictures, for the lake's mirror (and for a screen that cannot have the sharp drawing): with the water in them
rep('small(dy&&LD.img.day?LD.img.day:LD.img.land)', 'small(dy&&LD.img.day?LD.img.dstill||LD.img.day:LD.img.still||LD.img.land)')
rep('var im=dy&&LD.img.day?LD.img.day:LD.img.land,mk=LD.img.mask', 'var im=dy&&LD.img.day?LD.img.dstill||LD.img.day:LD.img.still||LD.img.land,mk=LD.img.mask')
rep('  /* a picture made small for the scene\'s own drawing', '''  /* a land's water and mist: its maps laid in one picture (see the shader) */
  function texWater(g,M,I,dy){var w=M.size[0],h=M.size[1],t=g.createTexture(),wl=dy&&I.dwl?I.dwl:I.wl;g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_ALIGNMENT,1);
    g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    try{g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);}catch(e){}
    g.texImage2D(g.TEXTURE_2D,0,g.RGB,w,h*7/4,0,g.RGB,g.UNSIGNED_BYTE,null);
    [[I.flow,0,0],[I.path,0,h],[I.air,w/2,h],[wl,0,h*3/2]].forEach(function(p){g.texSubImage2D(g.TEXTURE_2D,0,p[1],p[2],g.RGB,g.UNSIGNED_BYTE,p[0]);});
    texParams(g,g.CLAMP_TO_EDGE,false);return t;}
  /* a picture made small for the scene\'s own drawing''')
rep('''        w:LD.img.sway?texImg(g,LD.img.sway,false):null};''', '''        w:LD.img.pat?texWater(g,LD.meta,LD.img,dayOn()):null,f:LD.img.pat?texImg(g,LD.img.pat,false):null};''')
rep('"uFc","uFd","uFe","uFf","uSw"', '"uFc","uFd","uFe","uFf","uWa","uWb","uWc","uWd","uSw"')

# the lamps' own flicker: it was each point's own, a grain that shimmered on every broad lit wall, and grew finer the longer the page stood open; now
# it is smooth, a building's width across, and steady (its two beats fit the clock's ten minutes, so that it never jumps)
rep('"  float n=texture2D(tN,t*uLs.xy/300.0).b,m=texture2D(tN,t*uLs.xy/211.0+0.37).r,T=uF.y;",',
    '"  float n=texture2D(tN,t*uLs.xy/1100.0).g,m=texture2D(tN,t*uLs.xy/770.0+0.37).g,T=uF.y;",')
rep('"  float fl=1.0+0.07*sin(T*(2.1+1.8*n)+n*61.0)+0.05*sin(T*(5.3+2.9*m)+m*47.0);",', '"  float fl=1.0+0.07*sin(T*2.900737+n*19.0)+0.05*sin(T*6.702064+m*23.0);",')

# ---------- the frames ----------
rep('    var FA=fallsOf(M),dt=Math.min(0.25,Math.max(0,(t-o.at)/1000));', '    var FA=fallsOf(M),WT=LD.img.pat&&o.T.w?M.water:null,dt=Math.min(0.25,Math.max(0,(t-o.at)/1000));')
rep('var fm=o.T.f?FILM.m:null;', '''var fm=o.T.f&&!WT?FILM.m:null;
    /* the falling water and the mist: the falls' own time, the mist's two clocks (the wind she chose; the falls' breath) */
    if(WT){g.uniform4f(U.uWa,1,fr(T/WT.loop),o.dy&&WT.sideDay!=null?WT.sideDay:WT.side,2*TANY/Hc);g.uniform4f(U.uWb,WT.loop,WT.wide,WT.across,WT.age);
      g.uniform4f(U.uWc,WT.tau,WT.spray,WT.mist,WAT.m.max);g.uniform4f(U.uWd,2/M.size[0],2/M.size[1],fr(cloudT/160),fr(T/100));}else g.uniform4f(U.uWa,0,0,0,0);''')
rep('g.uniform4f(U.uF,lf,T%600,MIST_LAND,E?1:0);', 'g.uniform4f(U.uF,lf,T%600,MIST_LAND*(WT?0.22:1),E?1:0);')
rep('if(away())return 10;if(slowDev())return 12;return TOUCH?15:20;}', '''if(LD&&LD.ready&&LD.img.pat)return away()?12:slowDev()?15:TOUCH?24:30;
    if(away())return 10;if(slowDev())return 12;return TOUCH?15:20;}''')

# ---------- the pattern's block ----------
pat = open(sys.argv[3], encoding='utf-8').read().strip()
json.loads(pat)
rep('<!-- qsc-clouds-data:', '<!-- qsc-water-data: the pattern of falling water (quiet_v3/blender/land_water.py pattern) -->\n<script type="application/json" id="qsc-water-data">'
    + pat + '</script>\n<!-- /qsc-water-data -->\n<!-- qsc-clouds-data:')
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('water ok', len(s))
