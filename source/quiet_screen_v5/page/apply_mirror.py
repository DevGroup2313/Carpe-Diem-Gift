#!/usr/bin/env python3
"""apply_mirror.py IN.html OUT.html (python3 -I): a truer mirror in the Quiet Screen's water, in every place (26 December 2026).

Before, each line of the far water showed one exact row of the land's small picture, and the graphics chip took coarser copies of it from one line
to the next: windows, lamps and walls broke into square dashes. On real water that is far off, one point of the picture holds a thousand ripples,
and each mirrors a little higher than still water would: lamps and walls run into soft upright streaks. Near the eye the ripples are seen one by
one, and the page draws those itself. So the land's pictures are made ready once for each place, for near water and for far water, and the water
takes from each by how far off it is. Nothing is computed while the screen runs, but for a few more looks into a picture."""
import sys
s = open(sys.argv[1], encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('expected %d, found %d: %r' % (n, c, old[:140]))
    s = s.replace(old, new)


# ---------- the page's side: the pictures the water mirrors ----------
# (the gold each light pours down the starlit city's water: worked out in one place, for both textures)
rep('''function texGold(g,img,el){var w=img.naturalWidth||img.width,h=img.naturalHeight||img.height,c=document.createElement("canvas");c.width=w;c.height=h;var x=c.getContext("2d");x.drawImage(img,0,0);
    var D=x.getImageData(0,0,w,h),p=D.data,q=''', '''function goldIn(p,w,h,el){var q=''')
rep('''    for(o=0;o<w*h;o++)p[o*4+3]=Math.round(255*(1-Math.exp(-F[o]*GOLD1)));
    var t=''', '''    for(o=0;o<w*h;o++)p[o*4+3]=Math.round(255*(1-Math.exp(-F[o]*GOLD1)));}
  function texGold(g,img,el){var w=img.naturalWidth||img.width,h=img.naturalHeight||img.height,c=document.createElement("canvas");c.width=w;c.height=h;var x=c.getContext("2d");x.drawImage(img,0,0);
    var D=x.getImageData(0,0,w,h);goldIn(D.data,w,h,el);
    var t=''')
rep('''  /* ---------- the rendered land, if the app gives one: its four pictures, loaded once ---------- */
''', '''  /* what the water mirrors, made ready once: a small picture (1024 by 256) for the near water, whose ripples are drawn one by one (hardly softened),
     and one for the far water, where a point holds a thousand ripples and each mirrors a little higher than still water would: every row gathers
     what stands over it, so that windows, lamps and walls run into soft upright streaks. One under the other; for the lights (kind 2) the picture
     as it is comes first, for the air. kind 0: a mask; 1 and 2: a picture, whose brightness is gathered as light is. el: its top and foot (degrees) */
  function mirrorPic(img,el,kind){var w=1024,h=256,n=w*h,W=w*3,p=small(img).getContext("2d").getImageData(0,0,w,h).data,q=(el[0]-el[1])/h,f=kind===2?1:0,
      O=new Uint8Array(n*4*(2+f)),A=new Float32Array(n*3),B=new Float32Array(n*3),T=new Float32Array(W),dn=Math.exp(-q/(f?1.7:1.35)),i,o,k,j,x,y,v,u,a,b,r,t;
    function down(P,Q,r){for(k=0;k<W;k++){for(t=0,y=-r;y<=r;y++)t+=P[(y<0?0:y)*W+k];T[k]=t;}
      for(y=0;y<h;y++)for(o=y*W,a=Math.min(y+r+1,h-1)*W,b=Math.max(y-r,0)*W,k=0;k<W;k++){Q[o+k]=T[k]/(2*r+1);T[k]+=P[a+k]-P[b+k];}}
    function across(P,Q,r){for(y=0;y<h;y++)for(k=0;k<3;k++){o=y*W+k;for(t=0,x=-r;x<=r;x++)t+=P[o+(x<0?0:x)*3];
      for(x=0;x<w;x++){Q[o+x*3]=t/(2*r+1);a=x+r+1;b=x-r;t+=P[o+(a>w-1?w-1:a)*3]-P[o+(b<0?0:b)*3];}}}
    if(f){O.set(p);goldFor(p,w,h,el);}
    for(j=0;j<2;j++){for(i=0,o=0;i<n;i++)for(k=0;k<3;k++,o++){v=p[i*4+k]/255;A[o]=kind?v*v:v;}
      if(j){T.fill(0);for(y=0,o=0;y<h;y++)for(k=0;k<W;k++,o++){T[k]=T[k]*dn+A[o]*(1-dn);A[o]=0.85*T[k]+0.15*A[o];}}
      r=Math.max(1,Math.round((j?0.36:0.13)/q));down(A,B,r);down(B,A,r);r=j?(f?3:5):1;across(A,B,r);across(B,A,r);
      for(i=0,o=0,u=n*4*(j+f);i<n;i++,u+=4){for(k=0;k<3;k++,o++){v=A[o];if(v<0)v=0;O[u+k]=Math.min(255,Math.round(255*(kind?Math.sqrt(v):v)));}O[u+3]=f?p[i*4+3]:255;}}
    return O;}
  function goldFor(p,w,h,el){if(H.skyOf&&H.skyOf())goldIn(p,w,h,el);}

  /* ---------- the rendered land, if the app gives one: its four pictures, loaded once ---------- */
''')
rep('''    if(gl)["l","m","g"].forEach(function(k){if(TX[k])try{gl.deleteTexture(TX[k]);}catch(e){}TX[k]=null;});TX.lf=null;}''',
    '''    if(gl)["l","m","g","rl","rm","rg"].forEach(function(k){if(TX[k])try{gl.deleteTexture(TX[k]);}catch(e){}TX[k]=null;});TX.lf=null;}
  /* whether the pictures the water mirrors are ready. They are made while the sharp drawing shows the land (the small pictures are then the mirror's
     alone), one in each frame, so that no frame waits long */
  function mirOn(){if(TX.rx||!TX.l||!LD||!LD.meta||!ovOn())return false;
    try{var M=LD.meta,k=!TX.rl?"rl":!TX.rm?"rm":!TX.rg?"rg":"";if(!k)return true;
      TX[k]=texture(gl,k==="rl"?mirrorPic(dayOn()&&dayPic()?LD.img.dstill||dayPic():LD.img.still||LD.img.land,M.el,1):k==="rm"?mirrorPic(LD.img.mask,M.el,0):mirrorPic(LD.img.glow,[M.glow.el[0],M.el[1]],2),
        1024,k==="rg"?768:512,gl.CLAMP_TO_EDGE,false);dirty=true;return k==="rg";}
    catch(e){TX.rx=true;return false;}}''')
rep('''["l","m","g"].forEach(function(k){if(TX[k])gl.deleteTexture(TX[k]);TX[k]=null;});
        TX.l=''', '''["l","m","g","rl","rm","rg"].forEach(function(k){if(TX[k])gl.deleteTexture(TX[k]);TX[k]=null;});TX.rx=false;
        TX.l=''')
rep('gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,TX.l||TX.z);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,TX.m||TX.z);gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,TX.g||TX.z);',
    'var mir=mirOn();gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,mir?TX.rl:TX.l||TX.z);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,mir?TX.rm:TX.m||TX.z);gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,mir?TX.rg:TX.g||TX.z);')
rep('gl.uniform4f(UM.uLe,LM.glow.el[0]*DEG,ovOn()?1:0,MIST_LAND,lf);}', 'gl.uniform4f(UM.uLe,LM.glow.el[0]*DEG,mir?2:ovOn()?1:0,MIST_LAND,lf);}')
# ---------- the drawing ----------
rep('''/* the sky in a direction w (refl: seen in the water) */
"vec3 sky(vec3 w,float refl){''', '''/* the land's pictures as the water mirrors them (uLe.y 2: made ready for near and for far water, see mirrorPic); gMi: how far off this water is, 0 to 1 */
"float gMi=0.0;",
"vec4 mirt(sampler2D t,float u,float v){float y=clamp(v*0.5,0.001,0.499);return mix(texture2D(t,vec2(u,y)),texture2D(t,vec2(u,y+0.5)),gMi);}",
"vec4 mirg(float u,float v,float refl){float y=clamp(v,0.002,0.998)/3.0;if(refl<0.5)return texture2D(tG,vec2(u,y));return mix(texture2D(tG,vec2(u,y+0.33333333)),texture2D(tG,vec2(u,y+0.66666667)),gMi);}",
/* the sky in a direction w (refl: seen in the water) */
"vec3 sky(vec3 w,float refl){''')
rep('vec4 g4=texture2D(tG,vec2(lu,(uLe.x-el)/(uLe.x-uLd.w)));', 'bool mi=uLe.y>1.5;float gv=(uLe.x-el)/(uLe.x-uLd.w);vec4 g4=mi?mirg(lu,gv,refl):texture2D(tG,vec2(lu,gv));')
rep('vec3 ld=grade(dlift(texture2D(tL,vec2(lu,vl)).rgb,uDy.x));vec2 mk=texture2D(tM,vec2(lu,vl)).rg;A=mk.r*k;",',
    'vec3 ld=grade(dlift((mi?mirt(tL,lu,vl):texture2D(tL,vec2(lu,vl))).rgb,uDy.x));vec2 mk=(mi?mirt(tM,lu,vl):texture2D(tM,vec2(lu,vl))).rg;A=mk.r*k;",')
# (the far water's ripples, too small to be drawn one by one, still lie in level lines and patches, thinner toward the shore: they tilt what it mirrors a
# little, and where they rest it is clearer)
rep('"    vec3 n=normalize(vec3(-g.x,1.0,-g.y));",', '"    float fw=1.0-lod;vec4 fn=texture2D(tN,vec2(atan(rd.x,-rd.z)*2.6+uOf.x*0.10,log(dist)*2.3+uOf.y*0.16));float fr=fn.b*0.60+fn.r*0.40-0.5;g.y+=fw*0.034*fr;",\n"    vec3 n=normalize(vec3(-g.x,1.0,-g.y));",')
rep('"    vec3 rc=sky(r,1.0);', '"    gMi=clamp(fw*(1.0+1.1*fr),0.0,1.0);vec3 rc=sky(r,1.0)*(1.0+0.55*fw*fr);')
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('mirror ok', len(s))
