"""Quiet Screen 4.7, part one: real clouds. Patches quiet_screen.html (4.5 or 4.6) in place of a copy.

python3 -I apply_sky.py IN.html OUT.html CLOUDS.webp CLOUDS.json

The clouds are the photographed clouds of Babylon's sky (make_cloud_strip.py), carried in the file's own block "qsc-clouds-data"
(as the waterfalls' film is). Every change is a replacement of text that occurs exactly once."""
import base64, json, sys

src, dst, pic, meta = sys.argv[1:5]
s = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit("apply_sky: %d (not %d) of: %s" % (n, count, old[:120]))
    s = s.replace(old, new)


# ---------------------------------------------------------------- the shared drawing of the clouds (both programs)
CLF = r'''/* 4.7 (her words, 14 December 2026: "All of the clouds looks fake and not cloud-like at all. I want real proper clouds that move
   about on the sky and not this crappy thing"): the clouds are real clouds, photographed: the same sky as Babylon's (a fair day's
   cumulus, by Poly Haven, given to the public domain under CC0), cut from the blue round them, and the strip of it the screen looks
   at (quiet_v3/clouds). They lie on a level sheet two kilometres up, so that the far ones sink toward the horizon, small and slow,
   and the near ones pass higher, larger and quicker; the wind she chose carries them over, from the left and a little toward the
   eye. So that the sheet never runs out, each cloud goes so far and then thins away from its edges while the one behind it builds
   from its core, at a moment that differs over the sky, as clouds come and go. By day they take the light of the day she chose (its
   clouds' light and shade, so that each app keeps its colours); by night the moon's: dim and grey, silver at their thin edges near
   the moon, never darker than the night behind them, the stars hidden where they pass. The far ones fade into the haze. They are
   drawn with the land, as sharp as the screen (the scene, drawn smaller, then leaves the sky's clouds to it and keeps only their
   image in the water). tC: the strip, in grey (its upper half the clouds' brightness, its lower half their cover); uCs: its first bearing and its
   width, its lowest height and its height (radians); uCp.x: how its rows lie (closer near the horizon); uCw: where the wind goes,
   how far a cloud goes before it thins away (m), where the wind is in that (a fraction); uCo: how overcast, how dark, night, how
   many; uCm: toward the sun (by day) or the moon (by night), and how bright; uCx: whether the sharp drawing shows the sky's clouds,
   whether there are clouds; uCp.yz: where the grey sheet of an overcast sky is; cCa, cCb: the clouds' light and shade; cCh: the
   haze they fade into */
var CLF=[
"uniform sampler2D tC;uniform vec4 uCs,uCw,uCo,uCm,uCx,uCp;uniform vec3 cCa,cCb,cCh;",
"vec4 clTap(vec2 X,out vec2 sp){vec3 d=normalize(vec3(X.x,2000.0,X.y));float az=atan(d.x,-d.z),u=(az-uCs.x)/uCs.y;sp=vec2(az,asin(d.y));if(u<=0.0||u>=1.0)return vec4(0.0);",
"  float e=asin(d.y),g=clamp((e-uCs.z)/uCs.w,0.0,1.0),r=clamp(1.0-pow(g,uCp.x),0.002,0.998)*0.5;",
"  float t=min(pow(texture2D(tC,vec2(u,r)).r,2.2),0.995),tp=uCs.z+uCs.w;",
"  float a0=texture2D(tC,vec2(u,0.5+r)).r*smoothstep(0.0,0.05,u)*smoothstep(1.0,0.95,u)*smoothstep(0.012,0.030,e)*smoothstep(tp,tp-0.06,e),a=a0;",
/* the photograph is finer than the screen only at a distance: up close its edges are soft, so each is drawn crisp (over about
   a point of the screen) along its own outline, frayed into the small round heads a cumulus is made of: a fine noise fixed to the
   point of the photograph the cloud is drawn from (so that it rides with the cloud), the same size every way, and less of it low
   over the horizon, where the photograph is as fine as the screen. uCx.z: how much finer a point of the screen is than one of the
   photograph's; uCx.w: how crisp */
"  if(uCx.w>0.0&&a>0.003){vec2 p=vec2(az,e)*8.0;float nf=texture2D(tN,p+0.53).r*0.65+texture2D(tN,p+0.21).b*0.35;",
"    float e4=4.0*a*(1.0-a)*smoothstep(0.035,0.14,e),fw=clamp(0.27/max(uCx.z,0.5),0.03,0.45),ad=a+(nf-0.5)*0.50*e4;",
"    a=mix(a,smoothstep(0.34-fw,0.34+fw,ad)*(0.84+0.16*smoothstep(0.35,0.90,a)),uCx.w);}",
"  return vec4(vec3(t/(1.0-t)/max(a0,0.05)),a);}",
/* behind the words the clouds are thinner, so that the words stay easy to read (q: the screen, -1 to 1) */
"float clW(vec2 q){float o=max(max(uW.x-q.x,q.x-uW.z),max(uW.y-q.y,q.y-uW.w));return 1.0-0.40*(1.0-smoothstep(0.0,0.25,o));}",
"vec4 clouds(vec3 w,float wf){if(uCx.y<0.5||w.y<0.004)return vec4(0.0);",
"  vec2 X=w.xz/w.y*2000.0;float q=texture2D(tN,vec2(atan(w.x,-w.z)*0.16+0.13,asin(w.y)*0.16+0.41)).a;",
"  float f=fract(uCw.w+q*0.35),wn=smoothstep(0.72,1.0,f);vec2 Wd=uCw.xy*uCw.z;vec3 S=vec3(0.0);float A=0.0;",
"  for(int i=0;i<2;i++){float wt=i==0?1.0-wn:wn;if(wt<0.003)continue;",
"    vec2 Xi=X-Wd*(i==0?f:f-1.0),sp;vec4 k=clTap(Xi,sp);float a=min(1.0,k.a*uCo.w);if(a<0.003)continue;",
"    float th=(1.0-wt)*1.10-0.10+(texture2D(tN,sp*5.0+0.29).r-0.5)*0.36*wt*(1.0-wt);",
"    float a2=a*smoothstep(th,th+0.16,a);S+=k.rgb*a2*(1.0-A);A+=a2*(1.0-A);}",
"  A*=wf;vec3 L=S/max(A/max(wf,0.01),0.003);float s=clamp((log2(max(dot(L,vec3(0.2126,0.7152,0.0722)),0.0001))+1.62)/1.40,0.0,1.0);",
"  vec3 col=mix(cCb,cCa,s)*mix(0.93,1.05,s);",
"  if(uCo.z>0.5){float dm=acos(clamp(dot(w,uCm.xyz),-1.0,1.0));col=mix(cCb,cCa,s*(0.30+0.70*uCm.w))+cCa*(1.0-smoothstep(0.30,0.95,A))*exp(-dm*3.2)*uCm.w*0.9;}",
/* an overcast sky (the weather she chose): a grey sheet behind the clouds, broken at first, then whole */
"  if(uCo.x>0.0){vec2 Xd=X/16000.0+uCp.yz;float n1=texture2D(tN,Xd).a,n2=texture2D(tN,Xd*3.1+0.37).r;",
"    float dk=uCo.x*smoothstep(0.08,0.55,uCo.x*0.9+(n1-0.5)*0.9+(n2-0.5)*0.35);vec3 dc=mix(cCb,cCa,0.25+0.40*n2)*(0.84+0.16*n1);",
"    float A2=A+dk*(1.0-A);col=(col*A+dc*dk*(1.0-A))/max(A2,0.003);A=A2;}",
"  col*=mix(1.0,0.66,uCo.y);col=mix(col,cCh,exp(-w.y*14.0)*0.70);",
"  return vec4(col*A,A);}"].join("\n");
'''
rep('var FS=[\n"varying vec2 v;",', CLF + 'var FS=[\n"varying vec2 v;",')

# the scene: by day, the photographed clouds in place of the drawn ones (kept for when the photograph cannot be had)
rep('"vec3 daysky(vec3 c,float az,float up,float refl){float sd=cos(az-uC.w);",',
    'CLF,\n"vec3 daysky(vec3 c,float az,float up,float refl){float sd=cos(az-uC.w);",')
rep('"  if(up>0.008){float t=1.0/(sin(up)+0.04);vec2 P=vec2(sin(az),cos(az))*t*0.60,D=vec2(uC.z,uC.z*0.25);",',
    '"  if(uCx.y>0.5){if(refl>0.5||uCx.x<0.5){vec4 k=clouds(vec3(sin(az)*cos(up),sin(up),-cos(az)*cos(up)),refl<0.5?clW(v*2.0-1.0):1.0);c=c*(1.0-k.a)+k.rgb;}}",\n'
    '"  else if(up>0.008){float t=1.0/(sin(up)+0.04);vec2 P=vec2(sin(az),cos(az))*t*0.60,D=vec2(uC.z,uC.z*0.25);",')
# by night: the elven sky's thin drawn clouds give way to the photographed ones, moonlit; and in every night, the clouds
rep('"    float m=smoothstep(0.50,0.88,nz.r*0.7+nz.g*0.3+(nw.r-0.5)*0.18)*smoothstep(0.015,0.07,up)*smoothstep(0.46,0.14,up);",',
    '"    float m=smoothstep(0.50,0.88,nz.r*0.7+nz.g*0.3+(nw.r-0.5)*0.18)*smoothstep(0.015,0.07,up)*smoothstep(0.46,0.14,up)*(1.0-uCx.y);",')
rep('"    c=scr(c,cSt*(exp(-dm*11.0)*0.09+exp(-dm*42.0)*0.10)*uMn.w);}",',
    '"    c=scr(c,cSt*(exp(-dm*11.0)*0.09+exp(-dm*42.0)*0.10)*uMn.w);}",\n'
    '"  if(uC.y<0.5&&uCx.y>0.5&&(refl>0.5||uCx.x<0.5)){vec4 k=clouds(w,refl<0.5?clW(v*2.0-1.0):1.0);c=c*(1.0-k.a)+k.rgb;}",')

# the sharp drawing: the clouds of the sky behind the land
rep('"uniform vec4 uO,uA,uLd,uLs,uF,uOg,uOrb,uFa[6],uFb[6],uFc,uFd,uFe,uFf,uSw,uGr,uGs,uPk,uOb;uniform vec3 uCam;uniform mat3 uCM;",',
    '"uniform vec4 uO,uA,uLd,uLs,uF,uOg,uOrb,uFa[6],uFb[6],uFc,uFd,uFe,uFf,uSw,uGr,uGs,uPk,uOb,uW;uniform vec3 uCam;uniform mat3 uCM;",')
rep('"void main(){vec2 sv=gl_FragCoord.xy/uO.zw;",', 'CLF,\n"void main(){vec2 sv=gl_FragCoord.xy/uO.zw;",')
rep('"  vec2 t=vec2((az-uLd.x)/(uLd.y-uLd.x),(uLd.z-el)/(uLd.z-uLd.w));",',
    '"  vec2 t=vec2((az-uLd.x)/(uLd.y-uLd.x),(uLd.z-el)/(uLd.z-uLd.w));",\n'
    '"  vec4 K=vec4(0.0);if(uCx.y>0.5&&rd.y>0.004){K=clouds(rd,clW(sv*2.0-1.0));vec2 kq=sv-0.5;",\n'
    '"    K.rgb*=mix(0.66,1.0,max(uA.z,0.76*uLs.z))*(1.0-mix(0.20,0.28,uA.z)*pow(dot(kq,kq)*2.0,1.3));}",')
rep('"  if(A<0.002){gl_FragColor=vec4(0.0);return;}",', '"  if(A<0.002){gl_FragColor=K;return;}",')
rep('"  gl_FragColor=vec4(min(max(col,0.0),vec3(a)),a);}"].join("\\n");',
    '"  gl_FragColor=vec4(min(max(col,0.0),vec3(a)),a)+K*(1.0-a);}"].join("\\n");')

# ---------------------------------------------------------------- the photograph: its block, read once
rep('''function filmLoad(cb){''', '''/* 4.7: the photographed clouds (quiet_v3/clouds: embed_clouds.py puts them in this file's block "qsc-clouds-data"): the strip and
   its measures, its picture made once it is wanted */
var CLD={m:null,src:"",img:null,ok:false,bad:false,tried:false};
function cloudMeta(){if(CLD.m||CLD.bad)return CLD.m;try{var el=document.getElementById("qsc-clouds-data"),D=el?JSON.parse(el.textContent):null;
    if(D&&D.a&&D.m&&D.m.az&&D.m.el&&D.m.pow>0)CLD.m=D.m,CLD.src=D.a;else CLD.bad=true;}catch(e){CLD.bad=true;}return CLD.m;}
function cloudLoad(cb){if(CLD.ok||CLD.tried||CLD.bad||!cloudMeta())return;CLD.tried=true;var im=new Image();
  im.onload=function(){CLD.img=im;CLD.ok=true;if(cb)cb();};im.onerror=function(){CLD.bad=true;};im.src=CLD.src;}
function filmLoad(cb){''')

rep('''  /* a picture made small for the scene's own drawing''', '''  /* 4.7: a grey picture (the clouds) as a one-channel texture, smoothed at every distance */
  function texLum(g,src){var t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_ALIGNMENT,1);
    g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    try{g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);}catch(e){}
    g.texImage2D(g.TEXTURE_2D,0,g.LUMINANCE,g.LUMINANCE,g.UNSIGNED_BYTE,src);texParams(g,g.CLAMP_TO_EDGE,true);return t;}
  /* a picture made small for the scene's own drawing''')
# ---------------------------------------------------------------- the scene's program: the new settings
rep('''"uDy","uBd","uBe","uGr","uGs","uGc","uPk","uOb","uCam","uCM","uLR","tN","tR","tS","tL","tM","tG"].concat(UNI)''',
    '''"uDy","uBd","uBe","uGr","uGs","uGc","uPk","uOb","uCam","uCM","uLR","tN","tR","tS","tL","tM","tG","tC","uCs","uCw","uCo","uCm","uCx","uCp","cCa","cCb","cCh"].concat(UNI)''')
rep('''gl.uniform1i(UM.tL,3);gl.uniform1i(UM.tM,4);gl.uniform1i(UM.tG,5);''',
    '''gl.uniform1i(UM.tL,3);gl.uniform1i(UM.tM,4);gl.uniform1i(UM.tG,5);gl.uniform1i(UM.tC,6);TX.c=null;''')
# the sharp drawing's program
rep('''"uSw","uGr","uGs","uPk","uOb","cLo","cHz","cMs","cRm","cLt","tL","tG","tM","tN","tW","tF"].forEach''',
    '''"uSw","uGr","uGs","uPk","uOb","cLo","cHz","cMs","cRm","cLt","tL","tG","tM","tN","tW","tF","tC","uCs","uCw","uCo","uCm","uCx","uCp","cCa","cCb","cCh","uW"].forEach''')
rep('''g.uniform1i(U.tW,4);g.uniform1i(U.tF,5);}''', '''g.uniform1i(U.tW,4);g.uniform1i(U.tF,5);g.uniform1i(U.tC,6);}''')

# ---------------------------------------------------------------- each frame: where the clouds are, and their light
rep('''  /* 4.1: the lantern's own sharp drawing (LV)''', '''  /* 4.7: the clouds this frame (cloudState), and how each program is told of them (cloudU) */
  var CLS={on:false,sharp:false};
  function cloudState(T,dy,E,mw){var M=cloudMeta(),on=!!(M&&CLD.ok);if(M&&!CLD.ok)cloudLoad(function(){dirty=true;if(OV)OV.force=true;if(root&&!root.hidden&&(still||!run))once();});
    var o={on:on,sharp:on&&!!(OV&&OV.ok&&LD&&LD.ready&&!LD.failed),night:!dy};if(!on){CLS=o;return o;}
    var s=cloudT*25,L=5000,wx=0.944,wz=0.330;o.cs=[M.az[0]*DEG,(M.az[1]-M.az[0])*DEG,M.el[1]*DEG,(M.el[0]-M.el[1])*DEG];
    o.cw=[wx,wz,L,(s/L)%1];o.cp=[M.pow,(-(s*wx)/16000)%1,(-(s*wz)/16000)%1,0];o.co=[0,0,dy?0:1,Math.max(0.5,1-CTH*6)];
    if(dy){var sb=LD&&LD.sun!=null?LD.sun:2.2,se=0.47;o.cm=[Math.sin(sb)*Math.cos(se),Math.sin(se),-Math.cos(sb)*Math.cos(se),1];
      o.ca=pal.auroraA;o.cb=pal.auroraB;}
    else{o.cm=[moon[0],moon[1],moon[2],mw];var ms=pal.mist,st_=pal.star,lo=pal.skyLo,hi=pal.skyHi;
      o.ca=[(ms[0]*0.65+st_[0]*0.35)*0.62,(ms[1]*0.65+st_[1]*0.35)*0.62,(ms[2]*0.65+st_[2]*0.35)*0.62];
      o.cb=[(lo[0]*0.4+hi[0]*0.6)*1.18+ms[0]*0.035,(lo[1]*0.4+hi[1]*0.6)*1.18+ms[1]*0.035,(lo[2]*0.4+hi[2]*0.6)*1.18+ms[2]*0.035];}
    var hl=pal.skyLo,hz=pal.haze;o.ch=[hl[0]+(hz[0]-hl[0])*0.42,hl[1]+(hz[1]-hl[1])*0.42,hl[2]+(hz[2]-hl[2])*0.42];
    CLS=o;return o;}
  function cloudU(g,U,ov,hpx){var o=CLS,tx=o.on?o.cs[1]/CLD.m.size[0]:1,pa=2*TANY/Math.max(1,hpx||1);
    g.uniform4f(U.uCx,!ov&&o.sharp?1:0,o.on&&(!ov||o.sharp)?1:0,tx/pa,1);if(!o.on)return;
    g.uniform4f(U.uCs,o.cs[0],o.cs[1],o.cs[2],o.cs[3]);g.uniform4f(U.uCw,o.cw[0],o.cw[1],o.cw[2],o.cw[3]);g.uniform4f(U.uCo,o.co[0],o.co[1],o.co[2],o.co[3]);
    g.uniform4f(U.uCm,o.cm[0],o.cm[1],o.cm[2],o.cm[3]);g.uniform4f(U.uCp,o.cp[0],o.cp[1],o.cp[2],o.cp[3]);
    g.uniform3f(U.cCa,o.ca[0],o.ca[1],o.ca[2]);g.uniform3f(U.cCb,o.cb[0],o.cb[1],o.cb[2]);g.uniform3f(U.cCh,o.ch[0],o.ch[1],o.ch[2]);}
  /* 4.1: the lantern's own sharp drawing (LV)''')
# the frame: the clouds' state once E and the moon are known; the sharp drawing then covers the sky from the top of the screen
rep('''    var E=WD.elven,N=night?1:0,dy=dayOn(),mw=dy?0:E?(night?1:0.72):0;''',
    '''    var E=WD.elven,N=night?1:0,dy=dayOn(),mw=dy?0:E?(night?1:0.72):0;
    cloudState(T,dy,E,mw);if(OV&&OV.ok){OV.cl=CLS.sharp;if(CLS.sharp){var ft=OV.top+OV.h;OV.top=0;OV.h=ft>0?ft:H0;}}''')
# the scene's clouds texture (made once the picture is in), and the settings
rep('''gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,TX.g||TX.z);
    /* the rendered land: where it lies''', '''gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,TX.g||TX.z);
    if(CLS.on&&!TX.c)try{TX.c=texLum(gl,CLD.img);}catch(e){TX.c=null;}gl.activeTexture(gl.TEXTURE6);gl.bindTexture(gl.TEXTURE_2D,TX.c||TX.z);cloudU(gl,UM,false,cv.height);
    /* the rendered land: where it lies''')
# the sharp drawing: drawn again with every frame while there are clouds; its own texture of them; their settings, and the words
rep('''if(!o.force&&lf>=1&&!still&&t-o.at<(FA.n||o.T.w?0:95))return;''', '''if(!o.force&&lf>=1&&!still&&t-o.at<(FA.n||o.T.w||o.cl?0:95))return;''')
rep('''    g.activeTexture(g.TEXTURE5);g.bindTexture(g.TEXTURE_2D,o.T.f||o.T.n);var fm=o.T.f?FILM.m:null;''',
    '''    g.activeTexture(g.TEXTURE5);g.bindTexture(g.TEXTURE_2D,o.T.f||o.T.n);var fm=o.T.f?FILM.m:null;
    if(CLS.sharp&&!o.T.c)try{o.T.c=texLum(g,CLD.img);}catch(e){o.T.c=null;}g.activeTexture(g.TEXTURE6);g.bindTexture(g.TEXTURE_2D,o.T.c||o.T.n);
    if(!o.T.c)CLS.sharp=false;cloudU(g,U,true,Hc);var WN=NV.away||!CFG.words?FARW:wordsN;g.uniform4f(U.uW,WN[0],WN[1],WN[2],WN[3]);''')

rep('''      overlay:OV?{ok:!!OV.ok,top:OV.top,h:OV.h,size:OV.cv?[OV.cv.width,OV.cv.height]:null,frames:OV.n||0}:null,''',
    '''      overlay:OV?{ok:!!OV.ok,top:OV.top,h:OV.h,size:OV.cv?[OV.cv.width,OV.cv.height]:null,frames:OV.n||0,clouds:!!OV.cl}:null,
      sky47:{on:!!CLS.on,sharp:!!CLS.sharp,loaded:!!CLD.ok,bad:!!CLD.bad},''')
# ---------------------------------------------------------------- the block, at the end of the file
pic_b = base64.b64encode(open(pic, "rb").read()).decode("ascii")
m = json.load(open(meta))
blk = json.dumps(dict(a="data:image/webp;base64," + pic_b, m=dict(az=m["az"], el=m["el"], pow=m["pow"], size=m["size"])),
                 separators=(",", ":"))
rep('<!-- qsc-falls-data: the waterfalls\' film (quiet_v3/falls/embed_falls.py) -->',
    '<!-- qsc-clouds-data: the photographed clouds (quiet_v3/clouds/embed_clouds.py) -->\n'
    '<script type="application/json" id="qsc-clouds-data">' + blk + '</script>\n<!-- /qsc-clouds-data -->\n'
    '<!-- qsc-falls-data: the waterfalls\' film (quiet_v3/falls/embed_falls.py) -->')
open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst, len(s))
