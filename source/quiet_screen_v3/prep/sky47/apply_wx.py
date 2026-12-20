"""Quiet Screen 4.7, part two: the weather (rain). Patches the output of apply_sky.py.

python3 -I apply_wx.py IN.html OUT.html

Her words (4 December 2026): "I also want to see a Quiet Screen page where it is raining with varying intensity". A new choice in
the panel's Sky part, Weather: Fair (as before), Showers, Rain. Every change is a replacement of text that occurs exactly once."""
import sys

src, dst = sys.argv[1:3]
s = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit("apply_wx: %d (not %d) of: %s" % (n, count, old[:120]))
    s = s.replace(old, new)


# ---------------------------------------------------------------- the words (Ingenium's own; the other apps' come from places.py)
rep('''windy:"Windy",birds:"Birds passing",''', '''windy:"Windy",weatherL:"Weather",fair:"Fair",showers:"Showers",rain:"Rain",birds:"Birds passing",''')

# ---------------------------------------------------------------- the rain's layer
rep('''.qsc-screen[data-qsc-gl="1"] .qsc-ov{opacity:1}''', '''.qsc-screen[data-qsc-gl="1"] .qsc-ov{opacity:1}
/* 4.7: the rain, in a clear canvas of its own over the land, under the birds and the lantern */
.qsc-rain{position:absolute;left:0;top:0;width:100%;height:100%;display:none;pointer-events:none;z-index:1}''')

# ---------------------------------------------------------------- the drawing: under the rain, the land darker and greyer as it
# goes into the rain's haze, its cloud shadows gone under a grey sky, the water rougher (uWx: how overcast, how hard it rains)
rep('''"vec3 daysky(vec3 c,float az,float up,float refl){float sd=cos(az-uC.w);",''', '''"float rh(vec2 p,float s){return fract(sin(dot(p,vec2(127.1,311.7))+s)*43758.5453);}",
/* 4.7: the rings raindrops make on the water: in cells of the water (sc metres), each cell's drop striking at its own moments (a
   new place each time; only some cells each time, more as it rains harder), its ring spreading for about a second and fading:
   the slope it gives the water, so that the reflections waver round it */
"vec2 rrip(vec2 p,float sc,float sd){vec2 q=p/sc,b=floor(q-0.5),g=vec2(0.0);float t=uWx.z;",
"  for(int j=0;j<2;j++)for(int i=0;i<2;i++){vec2 id=b+vec2(float(i),float(j));",
"    float per=0.9+0.6*rh(id,sd+3.1),ph=t/per+rh(id,sd),cyc=floor(ph);ph-=cyc;",
"    float on=step(rh(id+cyc,sd+5.3),uWx.y*1.1);vec2 ctr=id+0.2+0.6*vec2(rh(id+cyc,sd+7.9),rh(id+cyc,sd+9.4));",
"    vec2 dv=q-ctr;float d=length(dv),x=(d-ph*0.55)*14.0;",
"    g+=dv/max(d,0.001)*(sin(x*3.1416)*exp(-x*x*0.35)*(1.0-ph)*(1.0-ph)*on);}",
"  return g*0.17;}",
"vec3 daysky(vec3 c,float az,float up,float refl){float sd=cos(az-uC.w);",''')
rep('''"uniform sampler2D tC;uniform vec4 uCs,uCw,uCo,uCm,uCx,uCp;uniform vec3 cCa,cCb,cCh;",''',
    '''"uniform sampler2D tC;uniform vec4 uCs,uCw,uCo,uCm,uCx,uCp,uWx;uniform vec3 cCa,cCb,cCh;",''')
rep('''"  if(uLs.z>0.5)ld*=1.0-smoothstep(0.55,0.76,texture2D(tN,vec2(az*0.9+uFc.z,el*6.0+0.23)).g)*vec3(0.26,0.25,0.22);",''',
    '''"  if(uLs.z>0.5)ld*=1.0-smoothstep(0.55,0.76,texture2D(tN,vec2(az*0.9+uFc.z,el*6.0+0.23)).g)*vec3(0.26,0.25,0.22)*(1.0-uWx.x);",''')
rep('''"  vec3 col=mix(ld,mix(cLo,cHz,0.42)*0.95*mk.r,mk.g*(1.0-0.45*uLs.z))*wB;",''',
    '''"  vec3 col=mix(ld,mix(cLo,cHz,0.42)*0.95*mk.r,mk.g*(1.0-0.45*uLs.z))*wB;",
"  if(uWx.x>0.0)col=mix(col*mix(1.0,0.80,uWx.x)*mix(1.0,0.82,uWx.y),cCh*0.80*mk.r*wB,clamp(uWx.y*(0.08+0.45*mk.g)+uWx.x*(0.04+0.12*mk.g),0.0,0.75));",
/* the veil of rain over the far shore: fine falling streaks, paler, more over the farther land, in broad curtains that drift */
"  if(uWx.y>0.001){float vn=texture2D(tN,vec2(sv.x*uO.z/1900.0,sv.y*0.30+uWx.z*0.55)).b,sh=0.55+0.9*texture2D(tN,vec2(az*0.45-uWx.z*0.004,0.37)).a;",
"    col=mix(col,cCh*1.06*mk.r*wB,clamp(smoothstep(0.42,0.80,vn)*uWx.y*0.22*sh*(0.35+0.65*mk.g),0.0,0.4));}",''')
rep('''"      if(uC.y>0.5)ld*=1.0-smoothstep(0.55,0.76,texture2D(tN,vec2(az*0.9+uDy.y,el*6.0+0.23)).g)*vec3(0.26,0.25,0.22);",''',
    '''"      if(uC.y>0.5)ld*=1.0-smoothstep(0.55,0.76,texture2D(tN,vec2(az*0.9+uDy.y,el*6.0+0.23)).g)*vec3(0.26,0.25,0.22)*(1.0-uWx.x);",
"      if(uWx.x>0.0)ld=mix(ld*mix(1.0,0.80,uWx.x)*mix(1.0,0.82,uWx.y),cCh*0.80,clamp(uWx.y*(0.08+0.45*mk.g)+uWx.x*(0.04+0.12*mk.g),0.0,0.75));",''')
rep('''"    g+=(r1*0.105+r2*0.070*lod)*lod*mix(0.30,1.0,pa)*uSk.w;",''',
    '''"    g+=(r1*0.105+r2*0.070*lod)*lod*mix(0.30,1.0,pa)*uSk.w;",
"    if(uWx.y>0.001){g+=(r1*0.03+r2*0.06)*lod*uWx.y;float fd=smoothstep(28.0,4.0,dist);if(fd>0.0)g+=(rrip(p.xz,0.44,1.7)+rrip(p.xz+vec2(5.3,1.9),0.27,2.9))*fd*uWx.y;}",''')
rep('''"  vec2 q=v-0.5;col*=1.0-mix(0.20,0.28,N)*pow(dot(q,q)*2.0,1.3);",''', '''"  col*=mix(1.0,0.74,uWx.y*uWx.x);vec2 q=v-0.5;col*=1.0-mix(0.20,0.28,N)*pow(dot(q,q)*2.0,1.3);",''')
rep('''g.uniform4f(U.uGs,GRD.x,GRD.l>=0?GRD.l:(dy?0:1),dy?GRD.sun:0,GRD.sa);''',
    '''g.uniform4f(U.uGs,GRD.x,GRD.l>=0?GRD.l:(dy?0:1),dy?GRD.sun*(1-WX.o):0,GRD.sa);''')
rep('''"cCa","cCb","cCh"].concat(UNI)''', '''"cCa","cCb","cCh","uWx"].concat(UNI)''')
rep('''"cCa","cCb","cCh","uW"].forEach''', '''"cCa","cCb","cCh","uW","uWx"].forEach''')
rep('''    g.uniform4f(U.uCx,!ov&&o.sharp?1:0,o.on&&(!ov||o.sharp)?1:0,tx/pa,1);if(!o.on)return;''',
    '''    g.uniform4f(U.uCx,!ov&&o.sharp?1:0,o.on&&(!ov||o.sharp)?1:0,tx/pa,1);g.uniform4f(U.uWx,WX.o,WX.r,clock%1200,0);if(!o.on)return;''')
rep('''o.co=[0,0,dy?0:1,Math.max(0.5,1-CTH*6)];''', '''o.co=[WX.o,WX.r*0.75,dy?0:1,Math.max(0.5,1-CTH*6)];''')

# ---------------------------------------------------------------- the weather: where it is, and the rain itself
rep('''  /* 4.7: the clouds this frame (cloudState), and how each program is told of them (cloudU) */''', r'''  /* 4.7 (her words, 4 December 2026: "I also want to see a Quiet Screen page where it is raining with varying intensity"): the
     weather she chose. WX.o: how overcast the sky is; WX.r: how hard it rains (each 0 to 1). Rain: the sky grey all over, and the
     rain never the same for long, from a drizzle to a downpour and back, in three slow waves of their own (about 47, 19 and 7
     seconds); Showers: fair spells and grey ones, a shower in each grey one (about every two and a half minutes). The rain comes
     on over a few seconds and stops over a few more; held still, it stands as a steady rain */
  var WX={r:0,o:0,sent:-1};
  function wxAim(T){var m=CFG.wx,r=0,o=0;
    if(m==="rain"){o=1;r=0.55+0.25*Math.sin(TAU*T/47)+0.15*Math.sin(TAU*T/19+1.3)+0.07*Math.sin(TAU*T/7.3+0.4);}
    else if(m==="showers"){var x=0.5+0.5*Math.sin(TAU*T/150)+0.25*Math.sin(TAU*T/53+0.8),sp=x<=0.55?0:x>=0.95?1:(x-0.55)/0.4;sp=sp*sp*(3-2*sp);
      o=0.30+0.62*sp;r=sp*(0.50+0.28*Math.sin(TAU*T/23+0.3)+0.12*Math.sin(TAU*T/9.1));}
    return [Math.max(0,Math.min(1,r)),o];}
  function wxStep(T,dt){var a=wxAim(T);if(still){WX.r=CFG.wx==="rain"?0.6:0;WX.o=a[1];}
    else{WX.r+=(a[0]-WX.r)*(1-Math.exp(-dt/(a[0]>WX.r?3.5:6)));WX.o+=(a[1]-WX.o)*(1-Math.exp(-dt/7));if(WX.r<0.002&&a[0]===0)WX.r=0;}
    if(H.rain&&Math.abs(WX.r-WX.sent)>0.02){WX.sent=WX.r;try{H.rain(WX.r);}catch(e){}}}
  /* the rain, in its own clear canvas over the land (RN), as sharp as the screen: streaks of falling drops at three distances, the
     near ones long, few and faint, the far ones short and many, all leaning a little with the wind she chose; and where drops strike
     the water, small rings that spread and fade, flattened as the water lies, larger near the eye. It is drawn on its own up to
     thirty times a second while it rains (the scene's own drawing is slower), and not at all once the rain has stopped */
  var RN={cv:null,x:null,d:null,rg:[],raf:0,px:1,w:0,h:0,at:0,yh:0,acc:0};
  var RD=[[3.5,12],[12,40],[0.9,2.2]],RNN=[380,1000,16],RW=[1.3,0.9,4.6],RA=[0.30,0.17,0.09];
  function rnMake(){if(RN.cv)return true;var c=el("canvas","qsc-rain",{"aria-hidden":"true"}),x=null;try{x=c.getContext("2d");}catch(e){x=null;}if(!x)return false;
    stage.appendChild(c);RN.cv=c;RN.x=x;RN.d=[[],[],[]];RN.rg=[];return true;}
  function rnSize(){var px=Math.min(slowDev()?1:2,Math.max(1,window.devicePixelRatio||1)),w=Math.max(1,Math.round(W0*px)),h=Math.max(1,Math.round(H0*px));
    if(RN.cv.width!==w||RN.cv.height!==h){RN.cv.width=w;RN.cv.height=h;}RN.px=px;RN.w=W0;RN.h=H0;}
  /* a drop of each kind: middle (3.5 to 12 metres), far (12 to 40: short, many), near (0.9 to 2.2: wide, few, out of focus) */
  function rnNew(k,u0,u1,v0,v1,top){var d=RD[k][0]+Math.random()*(RD[k][1]-RD[k][0]),pm=H0/(2*d*TANY);
    return {u:u0-40+Math.random()*(u1-u0+80),v:top?v0-Math.random()*(v1-v0)*0.35:v0+Math.random()*(v1-v0),L:pm*0.22*(0.8+0.4*Math.random()),s:pm*9.0*(0.85+0.3*Math.random()),
      w:RW[k]*(0.8+0.4*Math.random()),a:RA[k]*(0.55+0.9*Math.random())};}
  function rnHide(){if(RN.raf){cancelAnimationFrame(RN.raf);RN.raf=0;}if(RN.cv&&RN.cv.style.display!=="none"){RN.cv.style.display="none";RN.x.clearRect(0,0,RN.cv.width,RN.cv.height);}RN.rg=[];}
  function rnDrop(){rnHide();if(RN.cv&&RN.cv.parentNode)RN.cv.parentNode.removeChild(RN.cv);RN.cv=RN.x=RN.d=null;}
  /* 4.7, remade (her words, 20 December 2026: "The rain also looks really fake and synthetic, please fix it"). The drops as the eye
     sees them: each a soft streak (its sprite brightest near its lower end, fading up along its length and at its sides), added to
     the light behind it, so that they show against the dark land and water and all but vanish against a bright sky, as rain does;
     the nearest ones wider and fainter, out of focus; all leaning a little with the wind. Where a drop strikes the water close by,
     a small splash flashes and is gone. The rings the drops make on the water are drawn in the water itself (rrip), so that they
     break up its reflections as real rain does */
  function rnSprite(W){var c=document.createElement("canvas"),Hh=96;c.width=W;c.height=Hh;var x=c.getContext("2d"),im=x.createImageData(W,Hh),d=im.data;
    for(var j=0;j<Hh;j++){var v=j/(Hh-1),a=Math.pow(v,1.7)*(1-Math.pow(Math.max(0,(v-0.84)/0.16),2));
      for(var i=0;i<W;i++){var u=(i+0.5)/W*2-1,e=Math.exp(-u*u*4.0),k=4*(j*W+i);d[k]=d[k+1]=d[k+2]=255;d[k+3]=Math.round(255*a*e);}}
    x.putImageData(im,0,0);return c;}
  function rnDot(){var c=document.createElement("canvas"),S=24;c.width=c.height=S;var x=c.getContext("2d"),g=x.createRadialGradient(S/2,S/2,0,S/2,S/2,S/2);
    g.addColorStop(0,"rgba(255,255,255,1)");g.addColorStop(0.35,"rgba(255,255,255,0.45)");g.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=g;x.fillRect(0,0,S,S);return c;}
  function rnDraw(dt,T,moving){var o=RN,c=o.x,R=WX.r;if(!c)return;if(o.w!==W0||o.h!==H0)rnSize();if(o.cv.style.display!=="block")o.cv.style.display="block";
    c.setTransform(o.px,0,0,o.px,0,0);c.globalCompositeOperation="source-over";c.globalAlpha=1;c.clearRect(0,0,W0,H0);if(!pal)return;
    if(!o.sp)o.sp=[rnSprite(5),rnSprite(5),rnSprite(15)],o.dot=rnDot();
    var A=Math.min(1.4,W0*H0/1296000)*(slowDev()?0.5:TOUCH?0.7:1),dy=dayOn(),nk=dy?1:0.8;
    var sl=-(0.05+0.08*Math.min(2.4,CS))*(1+0.25*Math.sin(T*0.13)),sn=Math.sin(sl),cs=Math.cos(sl);
    /* the frame the drops fall in (u across, v down the slant): the screen's corners in it */
    var us=[0,W0,0,W0].map(function(x,q){var y=q<2?0:H0;return cs*x+sn*y;}),vs=[0,W0,0,W0].map(function(x,q){var y=q<2?0:H0;return -sn*x+cs*y;});
    var u0=Math.min.apply(null,us),u1=Math.max.apply(null,us),v0=Math.min.apply(null,vs),v1=Math.max.apply(null,vs);
    c.globalCompositeOperation="lighter";
    /* the splashes close by: a short flash where a drop strikes the near water */
    if(moving){var yh=o.yh,n=Math.floor(R*70*A*dt+Math.random());for(var j=0;j<n&&o.rg.length<90;j++){
        var yy=yh+(H0-yh)*(0.45+0.55*Math.random()),th=Math.atan((yy-yh)/(H0*0.5)*TANY);if(th<0.01)continue;
        var dd=CAMH/Math.tan(th),pm=H0/(2*dd*TANY);o.rg.push({x:Math.random()*W0,y:yy,r:Math.max(1.2,0.018*pm),q:Math.sin(th),a:0,l:0.10+0.08*Math.random()});}
      for(j=o.rg.length-1;j>=0;j--){var g=o.rg[j];g.a+=dt/g.l;if(g.a>=1)o.rg.splice(j,1);}}
    for(j=0;j<o.rg.length;j++){g=o.rg[j];var rr=g.r*(0.6+0.8*g.a);c.globalAlpha=0.22*(1-g.a)*nk;c.drawImage(o.dot,g.x-rr,g.y-rr*Math.max(0.5,g.q*2.2),rr*2,rr*2*Math.max(0.5,g.q*2.2));}
    /* the drops */
    c.setTransform(o.px*cs,o.px*sn,-o.px*sn,o.px*cs,0,0);
    for(var k=0;k<3;k++){var D=o.d[k],m=Math.round(RNN[k]*A*R),spr=o.sp[k];while(D.length<m)D.push(rnNew(k,u0,u1,v0,v1,false));if(!m)continue;
      for(var i=0;i<m;i++){var p=D[i];if(moving){p.v+=p.s*dt;if(p.v-p.L>v1||p.u<u0-60||p.u>u1+60){p=D[i]=rnNew(k,u0,u1,v0,v1,true);}}
        c.globalAlpha=p.a*(0.6+0.4*R)*nk;c.drawImage(spr,p.u-p.w*0.5,p.v-p.L,p.w,p.L);}}
    c.globalAlpha=1;c.globalCompositeOperation="source-over";}
  function rnTick(){RN.raf=0;if(!RN.cv||!run||still||rest||document.hidden||!root||root.hidden||!(WX.r>0.003||RN.rg.length)){rnHide();return;}
    var t=now(),dt=Math.min(0.1,Math.max(0,(t-(RN.at||t))/1000));RN.at=t;RN.acc+=dt;
    if(RN.acc>=(TOUCH||slowDev()?0.045:0.030)){rnDraw(Math.min(0.1,RN.acc),clock,true);RN.acc=0;}RN.raf=requestAnimationFrame(rnTick);}
  function rnRun(B,cp){var hp=project([cp[0],0,cp[2]-2000],B,cp);RN.yh=hp[2]>0?(1-hp[1])*0.5*H0:H0*0.45;
    if(!(WX.r>0.003||RN.rg.length)){if(RN.cv)rnHide();return;}if(!rnMake())return;
    if(still||rest){if(RN.raf){cancelAnimationFrame(RN.raf);RN.raf=0;}RN.rg=[];rnDraw(0,clock,false);return;}
    if(!RN.raf&&!document.hidden){RN.at=0;RN.acc=1;RN.raf=requestAnimationFrame(rnTick);}}
  /* 4.7: the clouds this frame (cloudState), and how each program is told of them (cloudU) */''')
# the frame: the weather's step before the clouds' state; the rain after everything else is drawn
rep('''    cloudState(T,dy,E,mw);if(OV&&OV.ok)''', '''    wxStep(T,dtc>0&&dtc<0.5?dtc:0);mw*=1-0.92*WX.o;cloudState(T,dy,E,mw);if(OV&&OV.ok)''')
rep('''    BK.B=B;if(nb){birdsPaint(B);bkStart();}else{bkStop();bkHide();}''', '''    BK.B=B;if(nb){birdsPaint(B);bkStart();}else{bkStop();bkHide();}
    rnRun(B,cp);''')
# opened: the sky as overcast as the weather is at once, the rain coming on; closed: the rain gone; released: its canvas too
rep('''lastPhase=0;rings=[[0,0,-99,0],''', '''WX.r=0;WX.o=wxAim(0)[1];WX.sent=-1;lastPhase=0;rings=[[0,0,-99,0],''')
rep('''  function stop(){run=false;halt();bkHide();''', '''  function stop(){run=false;halt();bkHide();rnHide();''')
rep('''ovDrop();lvDrop();bkDrop();root.setAttribute("data-qsc-gl","0");}''', '''ovDrop();lvDrop();bkDrop();rnDrop();root.setAttribute("data-qsc-gl","0");}''')
rep('''"uniform mat3 uV;uniform vec3 uCam;uniform vec2 uRes;uniform vec4 uA,uT,uW,uS0,uS1,uMn;",''',
    '''"uniform mat3 uV;uniform vec3 uCam;uniform vec2 uRes;uniform vec4 uA,uT,uW,uS0,uS1,uMn,uWx;",''')
rep('''"  if(k<1.5||(k>4.5&&k<5.5))col.a*=1.0-0.78*inW;else if(k>5.5)col.a*=1.0-0.4*inW;",''',
    '''"  if(k<1.5||(k>4.5&&k<5.5))col.a*=1.0-0.78*inW;else if(k>5.5)col.a*=1.0-0.4*inW;",
"  if(k<1.5||(k>3.5&&k<4.5)||k>5.5)col.a*=1.0-uWx.x;",''')
rep('''US={};["uV","uCam","uRes","uA","uT","uW","uS0","uS1","uMn","tN","uL"]''', '''US={};["uV","uCam","uRes","uA","uT","uW","uS0","uS1","uMn","tN","uL","uWx"]''')
rep('''gl.uniform4f(US.uMn,moon[0],moon[1],moon[2],mw);''', '''gl.uniform4f(US.uMn,moon[0],moon[1],moon[2],mw);gl.uniform4f(US.uWx,WX.o,WX.r,0,0);''')
# no birds in the rain; no falling stars through a grey sky
rep('''if(!dy||!CFG.birds||still||rest){birdNext=0;return;}''', '''if(!dy||!CFG.birds||still||rest||WX.r>0.15){birdNext=0;return;}''')
rep('''if(!star.on&&T>=star.next&&(CFG.stars||star.forced))''', '''if(!star.on&&T>=star.next&&(CFG.stars||star.forced)&&WX.o<0.5)''')
# the scene's settings and its state (for tests)
rep('''  function setCfg(o){o=o||{};CFG.birds=o.birds!==false;CFG.stars=o.stars!==false;CFG.words=o.words!==false;''',
    '''  function setCfg(o){o=o||{};CFG.birds=o.birds!==false;CFG.stars=o.stars!==false;CFG.words=o.words!==false;
    CFG.wx=o.wx==="showers"||o.wx==="rain"?o.wx:"fair";''')
rep('''      sky47:{on:!!CLS.on,sharp:!!CLS.sharp,loaded:!!CLD.ok,bad:!!CLD.bad},''',
    '''      sky47:{on:!!CLS.on,sharp:!!CLS.sharp,loaded:!!CLD.ok,bad:!!CLD.bad},wx:{kind:CFG.wx,r:WX.r,o:WX.o,drawn:!!(RN.cv&&RN.cv.style.display!=="none"),rings:RN.rg.length,ticking:!!RN.raf},''')
rep('''  return {start:start,stop:stop,restyle:restyle,''', '''  return {wx:function(){return {r:WX.r,o:WX.o};},start:start,stop:stop,restyle:restyle,''')

# ---------------------------------------------------------------- the panel: Weather, in the Sky part, kept with her other choices
rep('''      cl:o.cl==="calm"||o.cl==="windy"?o.cl:"breezy",''', '''      cl:o.cl==="calm"||o.cl==="windy"?o.cl:"breezy",wx:o.wx==="showers"||o.wx==="rain"?o.wx:"fair",''')
rep('''  function cfgScene(){return {birds:CF.bd,stars:CF.fs,words:CF.wd,clouds:CF.cl,ob:CF.ob};}''',
    '''  function cfgScene(){return {birds:CF.bd,stars:CF.fs,words:CF.wd,clouds:CF.cl,ob:CF.ob,wx:CF.wx};}''')
rep('''    var s4=sec(box,WORDS.sky);s4.appendChild(segRow(WORDS.clouds,[["calm",WORDS.calm],["breezy",WORDS.breezy],["windy",WORDS.windy]],"cl"));''',
    '''    var s4=sec(box,WORDS.sky);s4.appendChild(segRow(WORDS.clouds,[["calm",WORDS.calm],["breezy",WORDS.breezy],["windy",WORDS.windy]],"cl"));
    s4.appendChild(segRow(WORDS.weatherL||"Weather",[["fair",WORDS.fair||"Fair"],["showers",WORDS.showers||"Showers"],["rain",WORDS.rain||"Rain"]],"wx"));''')

# ---------------------------------------------------------------- the sound of the rain
rep('''  function tick(){timer=0;if(!live||!ctx)return;plan(ctx.currentTime+2.5);timer=setTimeout(tick,900);}''',
    '''  /* 4.7: the rain, as heard from the water: a soft hiss of drops on the lake, darker than white noise (nothing above about 2.4 kHz
     and little under 350 Hz), as strong as the rain (at its heaviest about as loud as the river's murmur), with now and then a
     nearer drop, a small high note that falls and is gone in a tenth of a second */
  var RV=0,RAIN=null;
  function rainSet(){if(!ctx)return;var t=ctx.currentTime;
    if(!RAIN&&RV>0.003){NZ=NZ||noiseBuf();var s=src(),hp=ctx.createBiquadFilter();hp.type="highpass";hp.frequency.value=350;hp.Q.value=0.5;
      var f=lp(2400,0.5),g=ctx.createGain();g.gain.value=0.0001;s.connect(hp);hp.connect(f);f.connect(g);out(g,0,0.85,0.30);RAIN={s:s,g:g};ev.push(s);}
    if(RAIN){RAIN.g.gain.cancelScheduledValues(t);RAIN.g.gain.setValueAtTime(Math.max(0.0001,RAIN.g.gain.value),t);RAIN.g.gain.setTargetAtTime(Math.max(0.0001,0.050*Math.pow(RV,0.8)),t,1.2);}}
  function drip(at,p){var o=ctx.createOscillator(),g=ctx.createGain(),f=1300+R()*1300;o.frequency.setValueAtTime(f,at);o.frequency.exponentialRampToValueAtTime(f*0.62,at+0.07);
    g.gain.setValueAtTime(0.0001,at);g.gain.linearRampToValueAtTime(0.0055*(0.5+0.5*R()),at+0.004);g.gain.exponentialRampToValueAtTime(0.0001,at+0.09);
    o.connect(g);out(g,p,0.7,0.3);o.start(at);o.stop(at+0.12);}
  function tick(){timer=0;if(!live||!ctx)return;plan(ctx.currentTime+2.5);
    if(RV>0.04){var t1=ctx.currentTime+0.05,n=Math.floor(RV*2.2+R());for(var i=0;i<n;i++)drip(t1+R()*0.9,R()*1.6-0.8);}
    timer=setTimeout(tick,900);}''')
rep('''    bed();
''', '''    bed();RAIN=null;if(RV>0.003)rainSet();
''')
rep('''    /* a falling star: three soft glass notes, falling (the starlit sky) */''',
    '''    /* 4.7: how hard it rains (0 to 1), as the scene tells it */
    rain:function(v){RV=Math.max(0,Math.min(1,+v||0));if(ctx&&live)rainSet();},
    /* a falling star: three soft glass notes, falling (the starlit sky) */''')
rep('''    restChanged:function(){words2();},breathChanged:function(){if(snd)snd.replan();},''',
    '''    restChanged:function(){words2();},breathChanged:function(){if(snd)snd.replan();},rain:function(v){if(snd&&snd.rain)snd.rain(v);},''')
rep('''snd.start(function(dt){return scene?scene.breathIn(Math.max(0,dt)):0.5;});}''',
    '''snd.start(function(dt){return scene?scene.breathIn(Math.max(0,dt)):0.5;});if(snd.rain&&scene&&scene.wx)snd.rain(scene.wx().r);}''')
open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst, len(s))
