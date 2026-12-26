#!/usr/bin/env python3
"""apply_falls.py IN.html OUT.html (python3 -I): real, filmed waterfalls on the Quiet Screen (26 December 2026). Run after apply_moon.py, before
apply_simple.py; it takes the place of apply_water.py (the computed water, never released) and of the film the elven valley had since 4.4.

The owner's words (26 December 2026): "The waterfalls are all still weirdly placed and also look really fake."

What a land with falls carries (blender/land_falls.py): cut, one grey picture with every frame of its falls (how much of each point real water
covers, as a square root), and in its note cuts: [...], where each stands in the view, how its frames lie in the picture, how fast they are shown,
how far the water moves from one to the next, and the light on white water there by day and by night. The bare, wet rock behind each fall is part of
the land's own picture. The page lays the water of the moment over it, in the light of the hour. still, dstill: the land with its water at one
moment, for the lake's mirror and for a screen that cannot have the sharp drawing."""
import sys

s = open(sys.argv[1], encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('expected %d, found %d: %r' % (n, c, old[:140]))
    s = s.replace(old, new)


def between(a, b, new, keep_b=True):
    """what stands from a to b (b itself stays, unless keep_b is False)"""
    global s
    if s.count(a) != 1:
        raise SystemExit('the beginning is there %d times: %r' % (s.count(a), a[:120]))
    i = s.index(a)
    j = s.index(b, i + len(a))
    s = s[:i] + new + s[j if keep_b else j + len(b):]


# ---------- the shader ----------
rep('uFa[6],uFb[6],uFc,uFd,uFe,uFf,', 'uFa[4],uFb[4],uFd[4],uFe[4],uFf[4],uFc,uFg,')
between('/* the waterfalls of a land that has them (the elven valley, 3.2). 4.4 (her words', 'CLF,\n"void main()', '''/* the waterfalls of a land that has them: real ones, filmed (apply_falls.py; blender/land_falls.py). Each lies in a window of the view; its picture
   of the moment (tF) says how much of each point the water covers, and white water in the hour's own light is laid over the land's rock by so much:
   white at its heart, a little blue and deeper where it is thin.
   Between two frames, each is moved by as far as the water falls in that time, so that it flows on without a step. uFc.x: how many; uFa: the
   window (its left, its top, one over its width and its height); uFb: its first frame in the picture (where, how large); uFd: how many frames a
   row, which moment it is, how many frames; uFe: how far the water moves in a frame at its lip and at its foot; uFf: the light on it at the lip,
   and how much of that there is at the foot; uFg: half a point of the picture */
"float cell(vec4 b,float n,float k,vec2 q,vec2 h){float c=mod(k,n);return texture2D(tF,b.xy+(vec2(c,floor(k/n+0.001))+clamp(q,h,1.0-h))*b.zw).r;}",
"vec3 falls(vec3 ld,float az,float el,out float cv){cv=0.0;",
"  for(int i=0;i<4;i++){if(float(i)>=uFc.x)break;vec4 r=uFa[i];vec2 q=vec2(az-r.x,r.y-el)*r.zw;if(q.x<0.0||q.y<0.0||q.x>1.0||q.y>1.0)continue;",
"    vec4 b=uFb[i],d=uFd[i],m=uFe[i],l=uFf[i];float k=floor(d.y),f=d.y-k;vec2 v=mix(m.xy,m.zw,q.y),h=uFg.xy/b.zw;",
"    float w=mix(cell(b,d.x,k,q-v*f,h),cell(b,d.x,mod(k+1.0,d.z),q+v*(1.0-f),h),f);w*=w;",
"    vec3 c=l.rgb*mix(1.0,l.a,q.y);c=mix(c*vec3(0.80,0.87,0.96),(c*0.55+0.45*dot(c,vec3(0.30,0.50,0.20)))*1.16,smoothstep(0.30,1.0,w));c=grade(dlift(min(c,1.0),uLs.w));",
"    ld=sqrt(mix(ld*ld,c*c,w));cv=max(cv,w);}",
"  return ld;}",
''')
rep('"  float fcv=0.0;if(uFc.x>0.0)ld=falls(ld,az,el,uF.y,fcv);",', '"  float fcv=0.0;if(uFc.x>0.0)ld=falls(ld,az,el,fcv);",')
# (the veils that were drawn along the foot of the old valley's cliffs)
between('/* in a valley of falls (uFc.y): veils of mist', '"  col*=mix(0.66,1.0,max(uA.z,0.76*uLs.z));",', '')

# ---------- the land's note: where its falls are ----------
between('/* the waterfalls of a land (the elven valley, 3.2; from its note:', '/* 4.7: the photographed clouds', '''/* the filmed waterfalls of a land, from its note (cuts, sheet), for the sharp drawing: in radians, and in parts of their picture; four at most */
function cutsOf(M){if(M._cut)return M._cut;var A=function(){return new Float32Array(16);},a=A(),b=A(),d=A(),e=A(),f=[A(),A()],n=0,S=M.sheet||[1,1],c=(M.cuts||[]).slice(0,4);
  c.forEach(function(q){var r=q.r,t=q.t,v=q.v,i=n*4;a.set([r[0]*DEG,r[1]*DEG,1/(r[2]*DEG),1/(r[3]*DEG)],i);b.set([t[0]/S[0],t[1]/S[1],t[2]/S[0],t[3]/S[1]],i);
    d.set([t[4],0,q.n,0],i);e.set([v[0]/t[2],v[1]/t[3],v[2]/t[2],v[3]/t[3]],i);
    [q.night,q.day].forEach(function(l,j){var u=l[0],w=l[1];f[j].set([u[0],u[1],u[2],(w[0]+w[1]+w[2])/(u[0]+u[1]+u[2])],i);});n++;});
  M._cut={a:a,b:b,d:d,e:e,f:f,n:n,g:[0.5/S[0],0.5/S[1]],c:c};return M._cut;}
''')
between('function filmLoad(cb){', "im.src=FILM.src;}\n", '', keep_b=False)

# ---------- loading ----------
rep('.concat(L.day?["day"]:[]),dm=L.dayMeta;', '''.concat(L.day?["day"]:[]),dm=L.dayMeta;
    /* a land with filmed falls: their frames, and the land with its water at one moment */
    if(L.cut&&M.cuts&&M.cuts.length&&M.sheet)parts=parts.concat(["cut"],L.still?["still"]:[],L.dstill&&L.day?["dstill"]:[]);''')
rep('if(k==="sway"){if(++ld.n===parts.length)', 'if(k==="sway"||k==="cut"||k==="still"||k==="dstill"){if(++ld.n===parts.length)')
rep('small(dy&&LD.img.day?LD.img.day:LD.img.land)', 'small(dy&&LD.img.day?LD.img.dstill||LD.img.day:LD.img.still||LD.img.land)')
rep('var im=dy&&LD.img.day?LD.img.day:LD.img.land,mk=LD.img.mask', 'var im=dy&&LD.img.day?LD.img.dstill||LD.img.day:LD.img.still||LD.img.land,mk=LD.img.mask')
rep('  function texLum(g,src){var t=g.createTexture();', '  function texLum(g,src,plain){var t=g.createTexture();')
rep('g.texImage2D(g.TEXTURE_2D,0,g.LUMINANCE,g.LUMINANCE,g.UNSIGNED_BYTE,src);texParams(g,g.CLAMP_TO_EDGE,true);return t;}',
    'g.texImage2D(g.TEXTURE_2D,0,g.LUMINANCE,g.LUMINANCE,g.UNSIGNED_BYTE,src);texParams(g,g.CLAMP_TO_EDGE,!plain);return t;}')
rep('  /* 4.7: a grey picture (the clouds) as a one-channel texture, smoothed at every distance */',
    '  /* 4.7: a grey picture (the clouds) as a one-channel texture, smoothed at every distance (plain: as it is, for the falls\' frames) */')
rep('''        w:LD.img.sway?texImg(g,LD.img.sway,false):null};''',
    '''        w:LD.img.sway?texImg(g,LD.img.sway,false):null,f:LD.img.cut&&g.getParameter(g.MAX_TEXTURE_SIZE)>=Math.max(LD.meta.sheet[0],LD.meta.sheet[1])?texLum(g,LD.img.cut,true):null};''')
rep('"uFc","uFd","uFe","uFf","uSw"', '"uFc","uFd","uFe","uFf","uFg","uSw"')

# ---------- the lamps' own flicker ----------
# (it was each point's own, a grain that shimmered on every broad lit wall, and grew finer the longer the page stood open; now it is smooth, a
# building's width across, and steady: its two beats fit the clock's ten minutes, so that it never jumps)
rep('"  float n=texture2D(tN,t*uLs.xy/300.0).b,m=texture2D(tN,t*uLs.xy/211.0+0.37).r,T=uF.y;",',
    '"  float n=texture2D(tN,t*uLs.xy/1100.0).g,m=texture2D(tN,t*uLs.xy/770.0+0.37).g,T=uF.y;",')
rep('"  float fl=1.0+0.07*sin(T*(2.1+1.8*n)+n*61.0)+0.05*sin(T*(5.3+2.9*m)+m*47.0);",', '"  float fl=1.0+0.07*sin(T*2.900737+n*19.0)+0.05*sin(T*6.702064+m*23.0);",')

# ---------- the frames ----------
between('''    /* 4.4: a land with waterfalls, or with trees that move in the wind, is drawn again with every frame of the scene, so that
       its water flows and its trees sway smoothly */
    var FA=fallsOf(M),dt=''', 'if(!o.force&&lf>=1&&!still&&t-o.at<(FA.n||o.T.w||o.cl?0:95))return;', '''    /* a land with waterfalls is drawn again with every frame of the scene, so that its water flows */
    var CT=o.T.f?cutsOf(M):null,dt=Math.min(0.25,Math.max(0,(t-o.at)/1000));
    ''')
rep('if(!o.force&&lf>=1&&!still&&t-o.at<(FA.n||o.T.w||o.cl?0:95))return;', 'if(!o.force&&lf>=1&&!still&&t-o.at<(CT||o.T.w||o.cl?0:95))return;')
rep('g.bindTexture(g.TEXTURE_2D,o.T.f||o.T.n);var fm=o.T.f?FILM.m:null;', 'g.bindTexture(g.TEXTURE_2D,o.T.f||o.T.n);')
rep('''    g.uniform4f(U.uFe,fm?fm.n:0,fm?fm.dv:0,0,0);g.uniform4f(U.uFf,fm?fm.ac:1,fm?fm.ar:1,fm?0.5/fm.cw:0,fm?0.5/fm.ch:0);
''', '''    /* the falls: each at its own moment of its own loop */
    if(CT){for(var ci=0;ci<CT.n;ci++){var cq=CT.c[ci];CT.d[ci*4+1]=Math.min(fr(T*cq.fps/cq.n+ci*0.37)*cq.n,cq.n-0.001);}
      g.uniform4f(U.uFg,CT.g[0],CT.g[1],0,0);g.uniform4fv(U.uFa,CT.a);g.uniform4fv(U.uFb,CT.b);g.uniform4fv(U.uFd,CT.d);g.uniform4fv(U.uFe,CT.e);g.uniform4fv(U.uFf,CT.f[o.dy?1:0]);}
''')
rep('g.uniform4f(U.uFc,FA.n,FA.n?1:0,fr(cloudT/190),0);if(FA.n){g.uniform4fv(U.uFa,FA.a);g.uniform4fv(U.uFb,FA.b);g.uniform4f(U.uFd,fm?fr(T/fm.loop):0,0,0,0);}',
    'g.uniform4f(U.uFc,CT?CT.n:0,0,fr(cloudT/190),0);')
rep('g.uniform4f(U.uF,lf,T%600,MIST_LAND,E?1:0);', 'g.uniform4f(U.uF,lf,T%600,MIST_LAND*(CT?0.22:1),E?1:0);')
rep('if(away())return 10;if(slowDev())return 12;return TOUCH?15:20;}', '''if(LD&&LD.ready&&LD.img.cut)return away()?12:slowDev()?15:TOUCH?24:30;
    if(away())return 10;if(slowDev())return 12;return TOUCH?15:20;}''')

# ---------- the old film's block ----------
# its own block alone, and the two comments round it: since 4.9 the flowers' block (ing-scene-qsc-flowers) stands between those
# comments too, and it stays (until 26 December 2026 this cut everything from one comment to the other, the flowers with it)
import re as _re
_i = s.index('<!-- qsc-falls-data:'); _j = s.index('<!-- /qsc-falls-data -->', _i)
_part = s[_i:_j + len('<!-- /qsc-falls-data -->')]
_film = _re.search(r'<script\b[^>]*\bid="qsc-falls-data"[^>]*>[^<]*</script>\n?', _part)
if not _film:
    raise SystemExit('the old film\'s block is not between its comments')
_kept = _part.replace(_film.group(0), '')
_kept = _re.sub(r'^<!-- qsc-falls-data:[^>]*-->\n?', '', _kept)
_kept = _kept.replace('<!-- /qsc-falls-data -->', '')
s = s[:_i] + _kept + s[_j + len('<!-- /qsc-falls-data -->'):]
for gone in ('FILM', 'fallsOf', 'filmMeta', 'filmLoad', 'fcell', 'qsc-falls-data'):
    if gone in s:
        raise SystemExit('still there: ' + gone)
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('falls ok', len(s))
