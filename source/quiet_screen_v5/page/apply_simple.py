#!/usr/bin/env python3
"""apply_simple.py IN.html OUT.html MOON.jpg (python3 -I): the four simple scenes of the Quiet Screen (the Moonlit lake, the Moon in mist,
Dusk and the Lantern), as places beside the cities. All four stand on one lake (one land, embedded once); the page itself draws what makes
each of them: a full moon whose halo breathes, mist that drifts over the hills and across the light, the last glow behind the hills that
rises and falls with the breath, a paper lantern close by on the water. By Day: a pale morning moon, a morning mist, the sun just gone.
MOON.jpg: the Moon's near side (NASA's Scientific Visualization Studio, CGI Moon Kit, from the Lunar Reconnaissance Orbiter; public domain).
Run after apply_moon.py and apply_flow.py."""
import base64
import sys
s = open(sys.argv[1], encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('expected %d, found %d: %r' % (n, c, old[:140]))
    s = s.replace(old, new)


# ---------- the shared part of the two drawings (the scene's and the sharp land's) ----------
SCF = r'''/* the four simple scenes (the owner's choice among the first drawings of the Quiet Screen: a moonlit lake, the moon in mist, dusk, a
   lantern). uSc: which (1 to 4; 0: a city), the moon's half width, how much of the moon shows, by day (1) or by night; uSm: where the moon
   stands (or, at dusk, the colour of the last light), and the breath (0 to 1) */
var SCF=[
"uniform vec4 uSc,uSm;",
/* the mist: banks that drift slowly, two layers going opposite ways and a broad one behind them; thick low on the water, thinner higher
   up, with a thin veil that crosses the moon now and then */
"float mista(float az,float up){float n0=texture2D(tN,vec2(az*0.46+uOg.x*2.0,up*2.0+0.13)).g,n1=texture2D(tN,vec2(az*1.15-uOg.y,up*5.2+0.61)).r,n2=texture2D(tN,vec2(az*2.4+uOg.y*2.0,up*11.0+0.27)).b;",
"  float n=smoothstep(0.26,0.72,n0*0.46+n1*0.36+n2*0.18),x=up/0.062,y=(up-0.098)/0.040;",
"  return clamp(exp(-x*sqrt(x))*(0.40+0.62*n)+exp(-y*y)*0.50*n*n+0.05*n*exp(-up*5.0),0.0,0.95);}",
"vec3 mistc(float az,float el){vec3 d=vec3(sin(az)*cos(el),sin(el),-cos(az)*cos(el));float dm=acos(clamp(dot(d,uSm.xyz),-1.0,1.0));",
"  vec3 c=mix(mix(cMs,cHz,0.30),vec3(0.94,0.955,0.97),0.30*uSc.w);",
"  return c*mix(0.92,1.0,uSc.w)+vec3(0.92,0.95,1.0)*(exp(-dm*5.5)*0.30+exp(-dm*1.9)*0.07)*(0.62+0.38*uSm.w)*mix(1.0,0.35,uSc.w);}",
/* the last light, low and wide behind the gap in the hills: it rises as the breath comes in, and sinks as it goes out */
"vec3 duskg(float az,float up){float dx=(az-0.061)*0.50,b=0.30+0.70*uSm.w,d2=dx*dx+up*up*mix(1.9,1.0,uSm.w);",
"  return uSm.rgb*(exp(-d2*62.0)*0.62+exp(-sqrt(d2)*5.2)*0.40)*b;}",
/* how far the haze takes a point of the land, and into what colour */
"float hza(float g,float az,float up){float h=g*(1.0-0.45*uSc.w);if(uSc.x>1.5&&uSc.x<2.5)h=1.0-pow(1.0-min(g,0.97),7.0)*(1.0-mista(az,up));return h;}",
"vec3 hcl(float az,float el){vec3 h=mix(cLo,cHz,0.42)*0.95;if(uSc.x>1.5&&uSc.x<2.5)h=mistc(az,el);else if(uSc.x>2.5&&uSc.x<3.5)h+=duskg(az,max(el,0.0))*0.50;return h;}"
].join("\n");
'''
i = s.find('"varying vec2 v;",\n"uniform vec2 uRes;uniform vec4 uA,uB,uC')
j = s.rfind('var FS=[', 0, i)
s = s[:j] + SCF + s[j:]

# ---------- the scene's own drawing ----------
FULLMOON = r'''/* the full moon of the first two scenes (its picture: NASA's, from the Lunar Reconnaissance Orbiter): by night its light and a halo that
   breathes; by day pale in the blue, as a morning moon is */
SCF,
"uniform sampler2D tD;",
"vec3 fullmoon(vec3 c,vec3 w,float refl){float R=uSc.y,dm=acos(clamp(dot(w,uSm.xyz),-1.0,1.0)),mi=step(1.5,uSc.x),ou=max(dm-R,0.0);",
"  if(uSc.w<0.5)c=scr(c,mix(cSt,vec3(1.0,0.95,0.86),0.40)*(exp(-ou*(12.0-4.0*mi))*0.20+exp(-ou*46.0)*0.22)*(0.42+0.58*uSm.w)*uSc.z);",
"  if(dm<R*1.3){vec3 m=uSm.xyz,rt=normalize(vec3(-m.z,0.0,m.x)),u=cross(rt,m);vec2 q=vec2(dot(w,rt),dot(w,u))/sin(R);",
"    float sf=uB.z*1.3/R+refl*0.12+mi*0.10,d=1.0-smoothstep(1.0-sf,1.0+sf*0.4,length(q)),t=texture2D(tD,vec2(0.5+q.x*0.488,0.5-q.y*0.488)).r;",
"    vec3 mc=mix(cSt,vec3(1.0,0.95,0.86),0.55)*(0.26+0.86*t)*mix(1.0,0.90,mi);",
"    if(uSc.w<0.5)c=mix(c,mc,d*uSc.z);else c=mix(c,vec3(0.97,0.975,0.98),d*uSc.z*clamp((t-0.22)*1.05,0.06,0.72));}",
"  return c;}",
'''
rep('''/* the sky in a direction w (refl: seen in the water) */
"vec3 sky(vec3 w,float refl){''', FULLMOON + '''/* the sky in a direction w (refl: seen in the water) */
"vec3 sky(vec3 w,float refl){''')
rep('"  if(uC.y>0.5){c=daysky(c,az,up,refl);', '"  if(uSc.x>0.5&&uSc.x<2.5&&uSc.z>0.0)c=fullmoon(c,w,refl);else if(uSc.x>2.5&&uSc.x<3.5)c=scr(c,duskg(az,up)*(1.0-0.30*refl));",\n"  if(uC.y>0.5){c=daysky(c,az,up,refl);')
# (the crescent's own glow is not drawn round the full moon: the halo above is its light)
rep('"    c=scr(c,cSt*(exp(-dm*11.0)*0.09+exp(-dm*42.0)*0.10)*uMn.w);}",', '"    if(uSc.x<0.5)c=scr(c,cSt*(exp(-dm*11.0)*0.09+exp(-dm*42.0)*0.10)*uMn.w);}",')
rep('c=c*(1.0-A)+mix(ld,hzc()*0.95*mk.r,mk.g*(1.0-0.45*uC.y))*k;}', 'c=c*(1.0-A)+mix(ld,hcl(az,el)*mk.r,hza(mk.g,az,up))*k;}')
rep('"    c+=g*k*uGs.y*(1.0+1.6*pkf(az,el));if(uVe.x>0.5&&refl>0.5&&uC.y<0.5)c+=cCt*vec3(1.0,0.84,0.58)*(g4.a*(0.75+1.05*g4.a)*k*uGs.y);}",', '"    c+=g*k*uGs.y*(1.0+1.6*pkf(az,el));if(uVe.x>0.5&&refl>0.5&&uC.y<0.5)c+=cCt*vec3(1.0,0.84,0.58)*(g4.a*(0.75+1.05*g4.a)*k*uGs.y);}",\n"  if(uSc.x>1.5&&uSc.x<2.5)c=mix(c,mistc(az,el),mista(az,up)*(1.0-A));",')
rep('"    col=mix(col,scr(cMs,cLt*exp(-rel*0.12)*0.30*(0.6+0.4*bk)*uOb.x),md);",',
    '"    col=mix(col,scr(cMs,cLt*exp(-rel*0.12)*0.30*(0.6+0.4*bk)*uOb.x),md);",\n'
    '"    if(uSc.x>1.5&&uSc.x<2.5){float fz=atan(rd.x,-rd.z);col=mix(col,mistc(fz,0.0),smoothstep(2.5,46.0,dist)*(0.50+0.40*mz));}",')
# the moon's path on the water breathes with its halo
rep('col+=cSt*pow(max(dot(n,hm),0.0),700.0)*0.40*uMn.w;}', 'col+=cSt*pow(max(dot(n,hm),0.0),700.0)*0.40*uMn.w*(uSc.x>0.5?(uSc.x<1.5?0.80:0.42)*(0.55+0.45*uSm.w):1.0);}')

# ---------- the sharp land's drawing ----------
rep('"  vec3 col=mix(ld,mix(cLo,cHz,0.42)*0.95*mk.r,mk.g*(1.0-0.45*uLs.z))*wB;",', '"  vec3 col=mix(ld,hcl(az,el)*mk.r,hza(mk.g,az,max(el,0.0)))*wB;",')
k = s.find('var OFS=[')
k2 = s.find('CLF,\n"void main(){vec2 sv=gl_FragCoord.xy/uO.zw;",', k)
if k2 < 0:
    raise SystemExit('the sharp land: no main')
s = s[:k2] + 'SCF,\n' + s[k2:]

# ---------- the stars: none over the moon, and few close to it ----------
rep('"  if(k<1.5||(k>3.5&&k<4.5)||k>5.5)col.a*=1.0-uWx.x;",',
    '"  if(k<1.5||(k>3.5&&k<4.5)||k>5.5)col.a*=1.0-uWx.x;",\n'
    '"  if(k<1.5&&uMn.w<0.0)col.a*=smoothstep(-uMn.w*1.05,-uMn.w*4.0,acos(clamp(dot(normalize(aP.xyz),uMn.xyz),-1.0,1.0)));",')

# ---------- the page's side ----------
rep('var LIGHT={\n', '''/* the four simple scenes, by the name their place gives (p.scene) */
var SCENEN={moon:1,mist:2,dusk:3,lantern:4};
/* the full moon's picture (this file's block "qsc-moon-data"), made once it is wanted */
var MOONP={src:"",img:null,ok:false,tried:false};
function moonLoad(cb){if(MOONP.tried)return;MOONP.tried=true;try{var e=document.getElementById("qsc-moon-data"),D=e?JSON.parse(e.textContent):null;if(!D||!D.a)return;
    var im=new Image();im.onload=function(){MOONP.img=im;MOONP.ok=true;if(cb)cb();};im.src=D.a;}catch(x){}}
var LIGHT={
''')
rep('  var LD=null,OV=null;\n', '''  var LD=null,OV=null;
  /* the simple scene shown (0: a city), and its moon's half width (radians) */
  var SC=0,moonR=0.032;
  /* the land's picture by day: at dusk the sun is behind the hills, so the picture lit from there (the night's) is used, and lifted less */
  function dayPic(){return SC===3?null:LD.img.day;}
  function picK(){return dayOn()?(SC===3?2:1):0;}
''')
rep('  function dayK(){return dayOn()&&!LD.img.day?DAYK:0;}', '  function dayK(){return dayOn()&&!dayPic()?(SC===3?DUSKK:DAYK):0;}')
rep('var DAYK=4.5; ', 'var DUSKK=2.6;var DAYK=4.5; ')
rep('T={l:texImg(g,dayOn()&&LD.img.day?LD.img.day:LD.img.land,false)', 'T={l:texImg(g,dayOn()&&dayPic()?dayPic():LD.img.land,false)')
rep('force:true,n:0,dy:dayOn()};', 'force:true,n:0,dy:dayOn(),pk:picK()};')
rep('if(OV&&OV.dy!==dy)ovDrop();', 'if(OV&&(OV.dy!==dy||OV.pk!==picK()))ovDrop();')
rep('(TX.lf!==LD||TX.ldy!==dy)', '(TX.lf!==LD||TX.ldy!==picK())')
rep('small(dy&&LD.img.day?LD.img.dstill||LD.img.day:LD.img.still||LD.img.land)', 'small(dy&&dayPic()?LD.img.dstill||dayPic():LD.img.still||LD.img.land)')
rep('TX.lf=LD;TX.ldy=dy;}', 'TX.lf=LD;TX.ldy=picK();}')
rep('var im=dy&&LD.img.day?LD.img.dstill||LD.img.day:LD.img.still||LD.img.land,mk=LD.img.mask', 'var im=dy&&dayPic()?LD.img.dstill||dayPic():LD.img.still||LD.img.land,mk=LD.img.mask')
# the uniforms
rep('"uAu","uAv","uVe","uW","uDy"', '"uAu","uAv","uVe","uSc","uSm","tD","uW","uDy"')
rep('gl.uniform1i(UM.tC,6);TX.c=null;', 'gl.uniform1i(UM.tC,6);gl.uniform1i(UM.tD,7);TX.c=null;TX.d=null;')
rep('"uCp","cCa","cCb","cCh","uW","uWx"].forEach(function(k){U[k]=', '"uCp","cCa","cCb","cCh","uW","uWx","uSc","uSm"].forEach(function(k){U[k]=')
# which scene: asked for when the screen is measured, as the place may have changed
rep('  function measure(){var w=Math.max(200,root.clientWidth||window.innerWidth||800),h=Math.max(200,root.clientHeight||window.innerHeight||600);W0=w;H0=h;ASP=w/h;',
    '  function measure(){var w=Math.max(200,root.clientWidth||window.innerWidth||800),h=Math.max(200,root.clientHeight||window.innerHeight||600);W0=w;H0=h;ASP=w/h;SC=(H.sceneOf&&H.sceneOf())|0;')
# the lantern's own scene: the lantern close by, larger and a little lower
rep('    lay={hy:hy,oy:oy,or:r,wb:wb};', '    if(SC===4){r=Math.max(26,Math.min(h*0.098,w*0.19,band*0.25));oy=Math.max(hy+r*1.7,top+band*0.64);}\n    lay={hy:hy,oy:oy,or:r,wb:wb};')
# the moon's place: the free part of the sky nearest the gap; a little smaller where there is little sky
rep('''  function moonAt(o,B){var L=lineBoxes(),best=null,a,e,d,da,de,g;
    for(g=1.9;g>1&&!best;g-=0.4)for(a=-0.44;a<=0.4401;a+=0.0125)for(e=0.05;e<=0.33;e+=0.0075){da=a-o.p[0];de=e-o.p[1];d=da*da+1.6*de*de;
      if((!best||d<best[2])&&moonFits(a,e,o.r,B,L,g))best=[a,e,d];}
    return best;}''', '''  function moonAt(o,B){var L=lineBoxes(),best=null,a,e,d,da,de,g,k,r;
    for(k=0;k<(o.min?4:1)&&!best;k++){r=o.r*(1-k*(1-(o.min||1))/3);
      for(g=o.min?1.35:1.9;g>(o.min?1.1:1)&&!best;g-=o.min?0.2:0.4)for(a=-0.44;a<=0.4401;a+=0.0125)for(e=0.04;e<=0.33;e+=0.0075){da=a-o.p[0];de=e-o.p[1];d=da*da+1.6*de*de;
        if((!best||d<best[2])&&moonFits(a,e,r,B,L,g))best=[a,e,d,r];}}
    return best;}''')
rep('mb=MO?moonAt(MO,B):null;if(mb)moon=dirOf(mb[0],mb[1]);}TANY=tz;}', 'mb=MO?moonAt(MO,B):null;if(mb){moon=dirOf(mb[0],mb[1]);moonR=mb[3];}else if(MO&&MO.min){moon=dirOf(MO.p[0],MO.p[1]);moonR=MO.r*MO.min;}}TANY=tz;}')
rep('mw*=1-0.92*WX.o;cloudState(T,dy,E,mw);', 'if(SC>2)mw=0;mw*=1-0.92*WX.o;cloudState(T,dy,E,mw);')
rep('gl.uniform4f(UM.uVe,VS?1:0,VS?VS[0]:0,VS?VS[1]:0,VS?VS[2]:0);', '''gl.uniform4f(UM.uVe,VS?1:0,VS?VS[0]:0,VS?VS[1]:0,VS?VS[2]:0);
    if((SC===1||SC===2)&&!TX.d){if(MOONP.ok)try{TX.d=texLum(gl,MOONP.img);}catch(e){TX.d=null;}else moonLoad(function(){dirty=true;if(root&&!root.hidden&&(still||!run))once();});}
    gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,TX.d||TX.z);
    /* what the scene needs, for both drawings: at dusk, the last light's colour in the place of the moon */
    SCU[0]=SC;SCU[1]=moonR;SCU[2]=(SC===1||SC===2)&&TX.d?(1-0.92*WX.o):0;SCU[3]=dy?1:0;SMU[3]=k;
    if(SC===3){var gl3=dy?DUSKC.day:DUSKC.night,gk=1-0.75*WX.o;SMU[0]=gl3[0]*gk;SMU[1]=gl3[1]*gk;SMU[2]=gl3[2]*gk;}else{SMU[0]=moon[0];SMU[1]=moon[1];SMU[2]=moon[2];}
    gl.uniform4fv(UM.uSc,SCU);gl.uniform4fv(UM.uSm,SMU);''')
rep('  var SC=0,moonR=0.032;\n', '  var SC=0,moonR=0.032,SCU=new Float32Array(4),SMU=new Float32Array(4),DUSKC={day:[1.0,0.60,0.40],night:[0.92,0.46,0.34]};\n')
rep('gl.uniform4f(US.uMn,moon[0],moon[1],moon[2],mw);', 'gl.uniform4f(US.uMn,moon[0],moon[1],moon[2],SC===1||SC===2?-moonR:mw);')
rep('g.uniform4f(U.uO,0,0,Wc,Hc);', 'g.uniform4f(U.uO,0,0,Wc,Hc);g.uniform4fv(U.uSc,SCU);g.uniform4fv(U.uSm,SMU);')
# at dusk by day, the low sun's glow stands over the gap too
rep('dy?GRD.sun*(1-WX.o):0,GRD.sa);', 'dy?GRD.sun*(1-WX.o)*(SC===3?0.55:1):0,SC===3?0.061:GRD.sa);')

# ---------- the wiring: the place's scene, its own thing in the middle, its light, its breathing words, its list ----------
rep('    moonOf:function(){var p=placeNow();return p&&p.id==="vale"?VMOON:null;},',
    '    sceneOf:function(){var p=placeNow();return p&&SCENEN[p.scene]||0;},\n'
    '    moonOf:function(){var p=placeNow();return p&&p.id==="vale"?VMOON:p&&(p.scene==="moon"||p.scene==="mist")?LMOON:null;},')
rep('  var VMOON={p:[0.060,0.130],r:0.0165};\n', '  var VMOON={p:[0.060,0.130],r:0.0165};\n  /* the lake\'s: over the gap in the far hills, large, and smaller where the screen leaves little sky */\n  var LMOON={p:[0.061,0.094],r:0.032,min:0.60};\n')
rep('function cfgScene(){var c=CF.obp||"place";', '/* a simple scene brings its own middle: the lantern in the Lantern, still water in the other three (unless a thing is chosen) */\n'
    '  function cfgScene(){var c=CF.obp||"place",sp=placeNow();if(c==="place"&&sp&&SCENEN[sp.scene])c=sp.scene==="lantern"?"lantern":"none";')
rep('function lightNow(n){var c=n?CF.nl:CF.dl;return c!=="hour"&&LIGHT[c]?c:hourLight(n);}',
    'function lightNow(n){var c=n?CF.nl:CF.dl,sp=placeNow();if(c==="hour"&&sp&&sp.scene==="dusk")return n?"moonrise":"dusk";return c!=="hour"&&LIGHT[c]?c:hourLight(n);}')
rep('''    var w=(ln?ln+" ":"")+(s?WORDS.stay:''', '''    var bw=p&&(CF.obp||"place")==="place"?(!night()&&p.dayBreathe!=null&&placeDay(p)?p.dayBreathe:p.breathe):"";
    var w=(ln?ln+" ":"")+(s?WORDS.stay:bw?bw+(WORDS.stay?" "+WORDS.stay:""):''')
rep('    var label=(WORDS.placeGlyph?WORDS.placeGlyph+" ":"")+p.name;', '    var gy=p.glyph||WORDS.placeGlyph,label=(gy?gy+" ":"")+p.name;')
rep('''    var al=(WORDS.place||"")+": "+p.name+". "+(WORDS.places||"");if(placeKey.getAttribute("aria-label")!==al){placeKey.setAttribute("aria-label",al);placeKey.title=WORDS.places||"";}}''',
    '''    var sc=P.some(function(q){return !!q.scene;}),wl=sc&&WORDS.placesS||WORDS.places||"",al=((p.scene&&WORDS.placeS)||WORDS.place||"")+": "+p.name+". "+wl;
    if(placeKey.getAttribute("aria-label")!==al){placeKey.setAttribute("aria-label",al);placeKey.title=wl;}}''')
rep('placeList.setAttribute("aria-label",WORDS.places||"");', 'placeList.setAttribute("aria-label",(P.some(function(q){return q&&q.scene;})&&WORDS.placesS)||WORDS.places||"");')
rep('imagined:"Each city is an imagined view, not an exact likeness.",', 'imagined:"Each city is an imagined view, not an exact likeness.",scenes:"Quiet scenes",placeS:"The quiet scene",placesS:"Choose a city or a quiet scene",')
# the lists (under the place key, and in the panel): the simple scenes under a small heading of their own, after the cities
rep('''    P.forEach(function(p){if(!p||!p.id)return;var b=el("button","qsc-key",{type:"button","data-qsc-place":p.id,"aria-pressed":cur&&p.id===cur.id?"true":"false"});
      b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(p.name||p.id));
      b.addEventListener("click",function(){choose(p.id);});placeList.appendChild(b);if(!first)first=b;});
    if(WORDS.imagined)placeList.appendChild(el("p","qsc-placenote",{},WORDS.imagined));''',
    '''    var noted1=false;
    P.forEach(function(p){if(!p||!p.id)return;
      /* the note about the cities stands under them, then the simple scenes under their own small heading */
      if(p.scene&&!noted1){noted1=true;if(WORDS.imagined)placeList.appendChild(el("p","qsc-placenote",{},WORDS.imagined));placeList.appendChild(el("p","qsc-placehead",{},WORDS.scenes||"Quiet scenes"));}
      var b=el("button","qsc-key",{type:"button","data-qsc-place":p.id,"aria-pressed":cur&&p.id===cur.id?"true":"false"});
      b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(p.name||p.id));
      b.addEventListener("click",function(){choose(p.id);});placeList.appendChild(b);if(!first)first=b;});
    if(WORDS.imagined&&!noted1)placeList.appendChild(el("p","qsc-placenote",{},WORDS.imagined));''')
rep('  .qsc-placenote{margin:2px 4px 0;', '''  .qsc-placehead{margin:8px 4px 0;font-family:var(--qsc-serif,Georgia,"Times New Roman",serif);font-size:16.5px;line-height:1.3;text-align:left}
  .qsc-pgrid .qsc-placehead{grid-column:1/-1}
  .qsc-placenote{margin:2px 4px 0;''') if s.count('  .qsc-placenote{margin:2px 4px 0;') == 1 else rep('.qsc-placenote{margin:2px 4px 0;', '''.qsc-placehead{margin:8px 4px 0;font-family:var(--qsc-serif,Georgia,"Times New Roman",serif);font-size:16.5px;line-height:1.3;text-align:left}
.qsc-pgrid .qsc-placehead{grid-column:1/-1}
.qsc-placenote{margin:2px 4px 0;''')
# (in the panel: the cities, their note, then the simple scenes in a part of their own)
rep('''      P.forEach(function(p){if(!p||!p.id)return;var b=el("button","qsc-key",{type:"button","data-qsc-place":p.id,"aria-pressed":"false"});
        b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(p.name||p.id));
        b.addEventListener("click",function(){choose(p.id);ctlSync();});pg.appendChild(b);});
      s3.appendChild(pg);if(WORDS.imagined)s3.appendChild(el("p","qsc-placenote",{},WORDS.imagined));}''',
    '''      var ps=el("div","qsc-pgrid");
      P.forEach(function(p){if(!p||!p.id)return;var b=el("button","qsc-key",{type:"button","data-qsc-place":p.id,"aria-pressed":"false"});
        b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(p.name||p.id));
        b.addEventListener("click",function(){choose(p.id);ctlSync();});(p.scene?ps:pg).appendChild(b);});
      s3.appendChild(pg);if(WORDS.imagined)s3.appendChild(el("p","qsc-placenote",{},WORDS.imagined));
      if(ps.firstChild)sec(box,WORDS.scenes||"Quiet scenes").appendChild(ps);}''')
# ---------- their sounds: the lake's own water, and little else ----------
rep('var SOUNDS={\n', '''var SOUNDS={
  moonlake:{seed:1103,pad:"elven",lead:"glass",bed:"lake",bedV:0.85,night:["owl"],day:["birds"]},
  mistlake:{seed:1201,pad:"starlit",lead:"glass",bed:"lake",bedV:0.70,night:[],day:["dove"]},
  dusklake:{seed:1301,pad:"elven",lead:"harp",notes:[57,62,64,66,69,71,74,76],bed:"lake",bedV:0.85,night:["crickets"],day:["birds"],down:0.8},
  lanternlake:{seed:1409,pad:"starlit",lead:"glass",bed:"lake",bedV:0.80,night:["crickets"],day:["birds"]},
''')
# ---------- the moon's picture ----------
moon = base64.b64encode(open(sys.argv[3], 'rb').read()).decode('ascii')
m = s.find('<!-- qsc-clouds-data')
if m < 0:
    raise SystemExit('no place for the moon')
s = s[:m] + '<!-- qsc-moon-data: the Moon\'s near side (NASA\'s Scientific Visualization Studio, CGI Moon Kit; public domain) -->\n<script type="application/json" id="qsc-moon-data">{"a":"data:image/jpeg;base64,' + moon + '"}</script>\n<!-- /qsc-moon-data -->\n' + s[m:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('simple scenes ok', len(s))
