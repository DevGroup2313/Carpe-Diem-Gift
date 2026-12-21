"""Quiet Screen 4.8: the floating things in live 3D (patches the output of apply_wx.py, in place of apply_ob.py).

    python3 -I apply_ob3.py IN.html OUT.html models.json ob3.js

Her words (20 December 2026): "These look poorly rendered and very fake and blurred, they do not look crisp and refined like the
true 3D look that I want. They do not look up to standards. I also want them to be animated and clickable and interactive. I
want them to sink and have the heavy thud feel when I click on it the same way that Ingenium's engine logo button does or
something similar so that it gives me that satisfying digital fidget toy feeling and effect. I also don't like any of the object
choices that you sent me, try again." Her answers the same day: "I want to see precious lamps and magical lights at night time
and real flowers and ornate boats on the day time for these landscapes", and the size: "As today".

So each place has a thing for the day and a thing for the night (PLACE3), real models drawn live (OB3, in ob3.js) on the
lantern's own canvas at the screen's full sharpness. Pressed, the thing sinks at once and heavily (as Ingenium's seal sinks
under a press, r175: in about a twelfth of a second) with a low thud (as the seal's press sounds, r176's pageSet: a deep tone
falling a little, under a soft knock); let go, it rises back past where it rests and settles as a heavy float does, throwing a
few drops, each press with a flourish of its own (a spin, a wobble, a hop, a twirl), and the water rings round it. Under the
pointer it lifts a little and leans toward it. Held still (Minimal motion), a press only brightens it. A place without its own
thing yet keeps the lantern. Every change replaces text that occurs exactly once."""
import json, sys

src, dst, models, js = sys.argv[1:5]
s = open(src, encoding="utf-8").read()
M = json.load(open(models))
OB3JS = open(js, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit("apply_ob3: %d (not %d) of: %s" % (n, count, old[:140]))
    s = s.replace(old, new)


# ---- the models, the renderer, and each place's two things
rep('var OBS={},OBIDS=["lily","float","boat"];',
    'var OBS={},OBIDS=["lily","float","boat"];\n' + OB3JS + '''
/* each place's thing by day and by night (4.8; a place without one yet keeps the lantern) */
var PLACE3={citadelle:{day:"hibiscus",night:"hibiscus_glow"},angkor:{day:"lotus",night:"lotus_glow"},thebes:{day:"wl2_blue",night:"wl2_blue_glow"},
  tenochtitlan:{day:"dahlia2",night:"dahlia2_glow"},minoan:{day:"mlily2",night:"mlily2_glow"},alexandria:{day:"wl2_white",night:"wl2_white_glow"},
  elven:{day:"wl2_white",night:"wl2_white_glow"},vale:{day:"wl2_white",night:"wl2_white_glow"},starlit:{day:"wl2_blue",night:"wl2_blue_glow"},
  babylon:{day:"pomegranate",night:"pomegranate_glow"},city:{day:"moonflower",night:"moonflower_glow"}};
var O3D=null;
function o3Rec(id){if(!id)return null;if(O3D===null){try{var e=document.getElementById("qsc-ob3-data");O3D=e?JSON.parse(e.textContent):{};}catch(x){O3D={};}}return O3D[id]||null;}
function o3Has(id){return !!o3Rec(id);}
/* how a press is answered (her words, 20 December 2026: "I want the same sound the rocks on the water from the Vesta page makes for
   the flower in the water"; "I want the flower to sink a little under my finger when I press it and spring back when I let go and I
   also want rings rippling on the water when I press it as well as a secondary effect"): as Vesta's stones answer theirs (Ingenium's
   r291 and r295, Carpe Diem's Vesta), in one of six ways, never the same twice running, every seventh a chain; a preview may give
   them in order (?ways=hop,double) */
var STONEW=["ring","double","hop","swirl","glint","bloom"],PRESSW=(function(){try{var m=/[?&]ways=([a-z,]+)/.exec(location.search||"");return m?m[1].split(","):null;}catch(e){return null;}})();''')

# ---- the lantern's canvas: with a depth buffer and smoothed edges, for the models
rep('''var c=el("canvas","qsc-lamp",{"aria-hidden":"true"}),g=null,P=null,U={},qb=null,T=null,P2=null,U2={};
    var o={alpha:true,premultipliedAlpha:true,antialias:false,depth:false,stencil:false,preserveDrawingBuffer:false,powerPreference:"low-power",failIfMajorPerformanceCaveat:!H.software};''',
    '''var c=el("canvas","qsc-lamp",{"aria-hidden":"true"}),g=null,P=null,U={},qb=null,T=null,P2=null,U2={};
    var o={alpha:true,premultipliedAlpha:true,antialias:true,depth:true,stencil:false,preserveDrawingBuffer:false,powerPreference:"low-power",failIfMajorPerformanceCaveat:!H.software};''')

# ---- the scene: what floats (the place's own thing for the day or the night, her other choices as before)
rep('var obT=OBIDS.indexOf(CFG.ob)>=0?CFG.ob:"",OS=obT?obSprites(obT):null;',
    'var o3w=CFG.ob==="place"&&CFG.o3?(dayOn()?CFG.o3.day:CFG.o3.night):"";if(!o3Has(o3w))o3w="";\n'
    '    var obT=o3w||(OBIDS.indexOf(CFG.ob)>=0?CFG.ob:""),OS=o3w?true:obT?obSprites(obT):null;')
rep('var lpT=CFG.ob==="lantern"&&OB.v<0.004?1:0;', 'var lpT=(CFG.ob==="lantern"||(CFG.ob==="place"&&!o3w))&&OB.v<0.004?1:0;')
rep('var lv=LP>0.004?lvPlace(B,cp,ly,R0):(lvHide(),LA=null,false),ob=null,obm=null,obl=null,OO=OB.cur&&OB.v>0.004?OBS[OB.cur]:null;',
    'var lv=LP>0.004?lvPlace(B,cp,ly,R0):(lvHide(),LA=null,false),ob=null,obm=null,obl=null,OO=OB.cur&&OB.v>0.004?OBS[OB.cur]:null;\n'
    '    var o3=!lv&&OB.cur&&OB.v>0.004&&o3Has(OB.cur)?OB.cur:"";if(o3)OO=null;')
rep('Math.max(LP,OO&&OO.ok?OO.m.rp*OB.v:0)', 'Math.max(LP,OO&&OO.ok?OO.m.rp*OB.v:0,o3?0.85*OB.v:0)')
rep('if(lv)lvDraw(N,k,fl,ly,R0,cp);else if(ob)obDraw(ob,OO,OB.cur,dy?"day":"night",obm,obl);else if(!(LP>0.004))lvHide();',
    'if(lv)lvDraw(N,k,fl,ly,R0,cp);else if(o3)o3Draw(o3,B,cp,T,dy,st,flare,dh,mw);else if(ob)obDraw(ob,OO,OB.cur,dy?"day":"night",obm,obl);else if(!(LP>0.004))lvHide();')
rep('''    var ob=o.ob==="none"||(OBIDS.indexOf(o.ob)>=0&&obHas(o.ob))?o.ob:"lantern";''',
    '''    var ob=o.ob==="none"||o.ob==="place"||(OBIDS.indexOf(o.ob)>=0&&obHas(o.ob))?o.ob:"lantern";CFG.o3=o.o3||null;''')
rep('function hover(x,y){var on=!!(ok&&W0&&x>-1e8&&lampAt(x,y)),to=on?1:0;',
    'function hover(x,y){HP[0]=x;HP[1]=y;var on=!!(ok&&W0&&x>-1e8&&lampAt(x,y)),to=on?1:0;')
rep('touch:touch,hover:hover,lampAt:lampAt,', 'touch:touch,hover:hover,lampAt:lampAt,hold:o3Hold,unhold:o3Unhold,')

# ---- the thing in 3D, drawn and moved
rep('  function init(){if(gl&&PM)return true;if(broken)return false;', r'''  /* 4.8: the thing in live 3D (see OB3): its model on the lantern's canvas; how it moves: it rides the swell, rocks and turns a
     little; under the pointer it lifts and leans toward it; pressed, it sinks at once, heavily, and held it stays down; let go, it
     comes back up past where it rests and settles as a heavy float does, with a flourish of its own each time, throwing drops */
  var P3={y:0,v:0,hold:false,yaw:0,wy:0,rx:0,vx:0,rz:0,vz:0,seq:0,drops:[],tr:0},HP=[-1e9,-1e9],LIN3={k:"",c:null};
  var FLOUR=["bob","spin","wobble","hop","twirl","bob","hop","spin","wobble"];
  function o3Model(id){var o=LV;if(!o||!o.ok)return null;
    if(!o.r3){try{o.r3={R:OB3.make(o.gl),M:{}};}catch(e){o.r3={bad:true};try{window.__qscErr=String(e&&e.message||e);}catch(x){}}}
    if(o.r3.bad)return null;var m=o.r3.M[id];if(m)return m.bad?null:m;
    try{m=OB3.load(o.r3.R,o3Rec(id),function(){if(root&&!root.hidden&&(still||!run))once();});}catch(e){m={bad:true};try{window.__qscErr=String(e&&e.message||e);}catch(x){}}o.r3.M[id]=m;return m.bad?null:m;}
  /* the sky round the thing, as the scene shows it: its colours, the sun's or the moon's glow, the far shore from the land's own
     picture, the water mirroring them below (made again when the place, the light or the weather changes) */
  var ENV3={k:""};
  function o3Land(dy){if(!LD||!LD.ready||LD.failed||!LD.meta)return null;var im=dy&&LD.img.day?LD.img.day:LD.img.land,mk=LD.img.mask,li=dy?null:LD.img.lights;if(!im||!mk)return null;
    var W=256,H=24,c=document.createElement("canvas");c.width=W;c.height=H;var x=c.getContext("2d");
    try{x.drawImage(im,0,0,W,H);var a=x.getImageData(0,0,W,H).data;x.clearRect(0,0,W,H);x.drawImage(mk,0,0,W,H);var b=x.getImageData(0,0,W,H).data,l=null;
      if(li){x.clearRect(0,0,W,H);x.drawImage(li,0,0,W,H);l=x.getImageData(0,0,W,H).data;}
      return {W:W,H:H,c:a,m:b,l:l,az:[LD.meta.az[0]*DEG,LD.meta.az[1]*DEG],el:[LD.meta.el[0]*DEG,LD.meta.el[1]*DEG]};}catch(e){return null;}}
  function o3Env(R,dy){var key=palKey+"|"+(dy?1:0)+"|"+(LD&&LD.ready?LD.src.length+":"+LD.src.slice(-16):"-")+"|"+WX.o.toFixed(1)+"|"+(moon[0]).toFixed(2);
    if(R.envK===key)return;R.envK=key;var P=o3Land(dy),hi=pal.skyHi,lo=pal.skyLo,hz=pal.haze,wa=pal.water,ov=WX.o;
    var sb=LD&&LD.sun!=null?LD.sun:2.2,se=0.47,SU=dy?[Math.sin(sb)*Math.cos(se),Math.sin(se),-Math.cos(sb)*Math.cos(se)]:[moon[0],moon[1],moon[2]];
    var gc=dy?[1.0,0.93,0.80]:[0.55,0.60,0.72];
    function up(dx,dy_,dz){var el=Math.asin(Math.max(-1,Math.min(1,dy_))),az=Math.atan2(dx,-dz),t=Math.min(1,Math.max(0,el/0.6));t=t*t*(3-2*t);
      var c=[lo[0]+(hi[0]-lo[0])*t,lo[1]+(hi[1]-lo[1])*t,lo[2]+(hi[2]-lo[2])*t],h=Math.exp(-Math.max(0,el)*14)*0.5,i;
      for(i=0;i<3;i++)c[i]=c[i]*(1-h)+hz[i]*h;
      if(ov>0){var l=0.299*c[0]+0.587*c[1]+0.114*c[2];for(i=0;i<3;i++)c[i]=c[i]*(1-0.6*ov)+l*0.6*ov;}
      var sd=dx*SU[0]+dy_*SU[1]+dz*SU[2];if(sd>0){var gk=(Math.pow(sd,90)*(dy?1.6:0.5)+Math.pow(sd,10)*(dy?0.18:0.05))*(1-0.8*ov);for(i=0;i<3;i++)c[i]+=gc[i]*gk;}
      if(P&&az>P.az[0]&&az<P.az[1]&&el<P.el[0]&&el>P.el[1]-0.01){var px=Math.min(P.W-1,Math.floor((az-P.az[0])/(P.az[1]-P.az[0])*P.W)),py=Math.min(P.H-1,Math.max(0,Math.floor((P.el[0]-el)/(P.el[0]-P.el[1])*P.H))),o=(py*P.W+px)*4,cv_=P.m[o]/255;
        for(i=0;i<3;i++)c[i]=P.c[o+i]/255*(dy?1:2.2)+(P.l?P.l[o+i]/255*1.4:0)+c[i]*(1-cv_);}
      else if(!P&&el<0.035&&el>-0.01){var hk=1-el/0.035;for(i=0;i<3;i++)c[i]=c[i]*(1-0.5*hk)+pal.hill[i]*0.5*hk;}
      return c;}
    var faces=OB3.cube(48,function(dx,dy_,dz){var c;if(dy_>=0)c=up(dx,dy_,dz);else{var m=up(dx,-dy_,dz),k=0.42+0.25*Math.exp(dy_*6);c=[wa[0]*(1-k)+m[0]*k,wa[1]*(1-k)+m[1]*k,wa[2]*(1-k)+m[2]*k];}
      return [Math.min(255,Math.round(Math.pow(Math.max(0,c[0]),1)*255)),Math.min(255,Math.round(c[1]*255)),Math.min(255,Math.round(c[2]*255))];});
    try{OB3.envPix(R,faces);}catch(e){}}
  function o3Cur(){return OB.cur&&OB.v>0.3&&o3Has(OB.cur)?OB.cur:"";}
  /* a press: the flower sinks a little under the finger at once, and the water rings; let go, it springs back; then the way's own
     further answer: a second ring (double), a hop and its landing (hop), small rings turning about it as it turns a little (swirl), a
     skip of rings running away over the water (glint), a deeper dip and its rings (bloom), or, every seventh, a chain of rings across */
  function o3Way(){P3.count=(P3.count||0)+1;var w;if(PRESSW&&PRESSW.length)w=PRESSW[(P3.count-1)%PRESSW.length];
    else if(P3.count%7===0)w="chain";else{var c=STONEW.filter(function(n){return n!==P3.last;});w=c[Math.floor(Math.random()*c.length)];}P3.last=w;return w;}
  function o3Ring(x,z,T,a){rings[ri]=[x,z,T,a];ri=(ri+1)%3;}
  function o3RingMore(x,z,T,a){rings[3+hi]=[x,z,T,a];hi=(hi+1)%3;}
  function o3Hold(x,y){if(!ok||!W0||!o3Cur()||!lampAt(x,y))return "";var tn=now(),w=o3Way();
    if(still){var T0=clk(tn);flareAt=T0;if(!(burstTo>0)){burstBase=stillT;burstFrom=tn;}burstTo=tn+2400;if(!run){run=true;kick();}return w;}
    var T=(tn-t0)/1000;P3.hold=true;P3.way=w;P3.at=T;P3.q=[];
    o3Ring(orbX,orbZ,T,w==="bloom"?0.060:0.045);
    if(w==="double")P3.q.push([T+0.30,orbX,orbZ,0.035]);
    else if(w==="bloom")P3.q.push([T+0.18,orbX,orbZ,0.026]);
    else if(w==="swirl"){for(var k=0;k<4;k++){var a=k*TAU/4+0.4;P3.q.push([T+0.10+0.12*k,orbX+Math.cos(a)*orbR*1.7,orbZ+Math.sin(a)*orbR*1.7,0.018]);}}
    else if(w==="glint"){var gx=orbX,gz=orbZ,dd=orbR*2.0,tt=T;for(var k2=1;k2<=4;k2++){tt+=0.20*Math.pow(0.78,k2-1);gz-=dd*Math.pow(0.85,k2-1);gx+=dd*0.18;P3.q.push([tt,gx,gz,0.030*Math.pow(0.78,k2)]);}}
    else if(w==="chain"){for(var k3=-2;k3<=2;k3++)if(k3)P3.q.push([T+Math.abs(k3)*0.32,orbX+k3*orbR*2.6,orbZ,0.030]);}
    var A=OA;if(A){var dx=(x-(A.x0+A.x1)/2)/Math.max(8,(A.x1-A.x0)/2);P3.vz-=0.30*Math.max(-1,Math.min(1,dx));P3.vx+=0.22;}
    navWake(3800);return w;}
  function o3Unhold(fl){if(!P3.hold)return;P3.hold=false;var T=(now()-t0)/1000;P3.rt=T;
    if(P3.way==="hop"){P3.hopAt=T;(P3.q=P3.q||[]).push([T+0.43,orbX,orbZ,0.040]);}
    if(P3.way==="swirl"){var yo=P3.to!=null?P3.to:0;P3.from=yo;P3.to=yo+0.6;P3.sa=T;}
    navWake(fl?3600:2400);}
  function o3Ease(x){return x*x*(3-2*x);}
  function o3Step(dt,st){if(st||!(dt>0)){P3.y=0;P3.v=0;P3.wy=0;P3.vx=P3.vz=0;P3.rx=P3.rz=0;return;}
    var n=Math.max(1,Math.ceil(dt/0.004)),h=dt/n,dp=P3.way==="bloom"?0.11:0.075;
    for(var i=0;i<n;i++){var tg=P3.hold?-dp:0,kk=P3.hold?260:130,cc=P3.hold?26:9.5;
      P3.v+=(kk*(tg-P3.y)-cc*P3.v)*h;P3.y+=P3.v*h;
      P3.vx+=(-50*P3.rx-4.0*P3.vx)*h;P3.rx+=P3.vx*h;P3.vz+=(-50*P3.rz-4.0*P3.vz)*h;P3.rz+=P3.vz*h;}}
  function o3Rot(yaw,rx,rz){var cy=Math.cos(yaw),sy=Math.sin(yaw),cx=Math.cos(rx),sx=Math.sin(rx),cz=Math.cos(rz),sz=Math.sin(rz);
    return new Float32Array([cy*cz+sy*sx*sz,cx*sz,-sy*cz+cy*sx*sz, -cy*sz+sy*sx*cz,cx*cz,sy*sz+cy*sx*cz, sy*cx,-sx,cy*cx]);}
  function o3Lin(){var key=palKey+"|"+(WX.o).toFixed(2);if(LIN3.k===key)return LIN3.c;
    function L(c,g){var l=0.299*c[0]+0.587*c[1]+0.114*c[2];return [0,1,2].map(function(i){var v=c[i]*(1-g)+l*g;return Math.pow(Math.max(0,v),2.2);});}
    var g=0.6*WX.o;LIN3={k:key,c:{hi:L(pal.skyHi,g),lo:L(pal.skyLo,g),wa:L(pal.water,g*0.5)}};return LIN3.c;}
  function o3Draw(id,B,cp,T,dy,st,flare,dt,mw){var m=o3Model(id),o=LV;if(!m||!o||!o.ok){lvHide();OA=null;return;}
    P3.dip=(m.fl&&m.fl.dip)||0.40;o3Step(st?0:Math.min(0.05,dt),st);
    var s=orbR*m.draw,f3=m.fl||{},rk=f3.rock!=null?f3.rock:0.5,lamp=m.kind==="lamp",lite=m.kind==="light",gfl=m.kind==="glow";
    var bob=st?0:(0.030*Math.sin(T*TAU/5.8)+0.016*Math.sin(T*TAU/3.7+1.1)),hov=f3.hover?(st?0:0.035*Math.sin(T*1.1)):0;
    var y=(bob+0.05*HV.v+P3.y+hov)*s;
    var lx=0,lz=0;if(HV.v>0.01&&OA){var cx=(OA.x0+OA.x1)/2,hw=Math.max(8,(OA.x1-OA.x0)/2);
      lz=-0.10*HV.v*Math.max(-1,Math.min(1,(HP[0]-cx)/hw));lx=0.07*HV.v*Math.max(-1,Math.min(1,(HP[1]-OA.y)/hw));}
    var rx=rk*(st?0:0.035*Math.sin(T*TAU/6.3+0.4))+P3.rx+lx,rz=rk*(st?0:0.03*Math.sin(T*TAU/4.4+0.2))+P3.rz+lz;
    var tnow=(now()-t0)/1000,pa=tnow-(P3.at==null?-99:P3.at),cl=0,pg=0,an=0,pb=0,yo=P3.to!=null?P3.from+(P3.to-P3.from)*o3Ease(Math.min(1,Math.max(0,(tnow-(P3.sa||0))/1.2))):0;
    if(P3.q&&P3.q.length){for(var qi=P3.q.length-1;qi>=0;qi--){var Q=P3.q[qi];if(tnow>=Q[0]){o3RingMore(Q[1],Q[2],Q[0],Q[3]);P3.q.splice(qi,1);}}}
    if(pa>=0&&pa<3.0)pg=(P3.way==="bloom"?1.0:0.45)*Math.exp(-pa*2.0)*Math.min(1,pa/0.06);
    var hp=tnow-(P3.hopAt==null?-99:P3.hopAt);if(!st&&hp>=0&&hp<0.45)pb=0.075*Math.sin(Math.PI*hp/0.45);
    if(st)yo=P3.to||0;
    y+=pb*s;
    var yaw=(f3.yaw||0)+(st?0:(lite?T*0.30:0.22*Math.sin(T*TAU/41)))+P3.yaw+yo;
    var Mx=o3Rot(yaw,rx,rz),Tw=[orbX,y,orbZ,s];
    function W(p){return [Mx[0]*p[0]*s+Mx[3]*p[1]*s+Mx[6]*p[2]*s+Tw[0],Mx[1]*p[0]*s+Mx[4]*p[1]*s+Mx[7]*p[2]*s+Tw[1],Mx[2]*p[0]*s+Mx[5]*p[1]*s+Mx[8]*p[2]*s+Tw[2]];}
    /* where it is on the screen: its box, its reflection's, its flames' and glows' */
    var p0=project([orbX,0,orbZ],B,cp);if(!(p0[2]>0.02)){OA=null;lvHide();return;}
    var x=(p0[0]+1)*0.5*W0,yy=(1-p0[1])*0.5*H0,bb=m.bb,X0=1e9,X1=-1e9,Y0=1e9,Y1=-1e9,R1=-1e9;
    for(var c=0;c<8;c++){var w=W([c&1?bb[3]:bb[0],c&2?bb[4]:bb[1],c&4?bb[5]:bb[2]]);
      [w,[w[0],-w[1],w[2]]].forEach(function(q,j){var pp=project(q,B,cp);if(!(pp[2]>0.02))return;var X=(pp[0]+1)*0.5*W0,Y=(1-pp[1])*0.5*H0;
        X0=Math.min(X0,X);X1=Math.max(X1,X);if(j===0){Y0=Math.min(Y0,Y);Y1=Math.max(Y1,Y);}else R1=Math.max(R1,Y);});}
    var an=m.anch||{},ext=[];(an.flame||[]).forEach(function(f){ext.push([f,f[3]*1.4]);});(an.glow||[]).forEach(function(f){ext.push([f,f[3]*1.7]);});
    (an.flies||[]).forEach(function(f){ext.push([f,f[3]*2.4]);});
    (an.pool||[]).forEach(function(f){var w=W(f);w[1]=0;var pp=project(w,B,cp);if(!(pp[2]>0.02))return;var X=(pp[0]+1)*0.5*W0,Y=(1-pp[1])*0.5*H0,r=f[3]*s/(pp[2]*TANY)*H0*0.5;
      X0=Math.min(X0,X-r);X1=Math.max(X1,X+r);R1=Math.max(R1,Y+r*0.3);Y0=Math.min(Y0,Y-r*0.3);});
    ext.forEach(function(e){var w=W(e[0]),pp=project(w,B,cp);if(!(pp[2]>0.02))return;var X=(pp[0]+1)*0.5*W0,Y=(1-pp[1])*0.5*H0,r=e[1]*s/(pp[2]*TANY)*H0*0.5;
      X0=Math.min(X0,X-r);X1=Math.max(X1,X+r);Y0=Math.min(Y0,Y-r);R1=Math.max(R1,2*yy-Y+r);});
    if(!(X1>X0)){OA=null;lvHide();return;}
    OA={x:x,y:yy,x0:X0,x1:X1,y0:Y0,yr:yy+(Math.max(R1,yy)-yy)*0.75};
    var half=Math.max(x-X0,X1-x,yy-Y0,R1-yy)*1.08+8;lvSize(2*Math.ceil(half));
    var sd=o.side,px=o.px,x0=Math.round((x-sd/2)*px)/px,y0=Math.round((yy-sd/2)*px)/px;
    if(x0>W0||y0>H0||x0+sd<0||y0+sd<0){lvHide();return;}
    o.x0=x0;o.y0=y0;o.cv.style.transform="translate("+x0+"px,"+y0+"px)";
    /* the light: the day's sun (its bearing as the land's) or the moon; the sky and the water's colours; its own flame */
    var LC=o3Lin(),ov=WX.o,sun,sc;
    if(dy){var sb=LD&&LD.sun!=null?LD.sun:2.2,se=0.47;sun=[Math.sin(sb)*Math.cos(se),Math.sin(se),-Math.cos(sb)*Math.cos(se)];
      var gs_=Math.min(1,GRD.sun||0),wc=[1-0.10*gs_+0.10*gs_*GRD.sc[0],1-0.25*gs_+0.25*gs_*GRD.sc[1],1-0.45*gs_+0.45*gs_*GRD.sc[2]];
      sc=[2.6*wc[0]*(1-0.72*ov),2.45*wc[1]*(1-0.72*ov),2.2*wc[2]*(1-0.72*ov)];}
    else{sun=[moon[0],Math.max(0.12,moon[1]),moon[2]];var st_=pal.star,mk=0.10+0.22*Math.min(1,mw||0);sc=[st_[0]*mk,st_[1]*mk*1.05,st_[2]*mk*1.25];}
    var fk=st?1:0.93+0.07*Math.sin(T*9.0)*Math.sin(T*3.3+1.0),lit=lamp?(dy?0.25:1):lite||gfl?(dy?0.35:1):0;
    /* a glowing flower breathes its light, slowly */
    if(gfl&&!st)fk=0.88+0.12*Math.sin(T*TAU/6.5);
    /* a light breathes: slowly brighter and softer, about every five and a half seconds */
    if(lite&&!st)fk=0.86+0.14*Math.sin(T*TAU/5.5);
    var lp=an.light?W(an.light):[0,-9,0],lc=an.lightc||[1,0.6,0.3];
    var li=(lamp?2.1*fk*(1+0.55*flare):lite?1.25*fk*(1+0.9*flare):gfl?1.15*fk*(1+0.3*flare):0)*(dy?0.15:1);
    var parts=[];
    (an.flame||[]).forEach(function(f,i){var w=W(f),hf=f[3]*s*(1+0.25*flare),cs=hf/2.835;
      parts.push([1,w[0],w[1]+hf*0.35,w[2],hf*2.6,0.30*lit,0.17*lit,0.07*lit,1,i]);parts.push([0,w[0],w[1]+1.085*cs,w[2],cs,1,1,1,dy?0.85:1,i+0.37]);});
    (an.pool||[]).forEach(function(f,i){var w=W(f),sz=f[3]*s;if(!(li>0))return;parts.push([4,w[0],0.002*s,w[2],sz,lc[0]*0.32*li/2.1,lc[1]*0.32*li/2.1,lc[2]*0.32*li/2.1,1,i]);});
    if(gfl)(an.glow||[]).forEach(function(f,i){var w=W(f),sz=f[3]*s;parts.push([1,w[0],w[1],w[2],sz*1.5,lc[0]*0.13*lit*fk,lc[1]*0.13*lit*fk,lc[2]*0.13*lit*fk,1,i]);
      parts.push([1,w[0],w[1],w[2],sz*0.6,lc[0]*0.20*lit*fk,lc[1]*0.22*lit*fk,lc[2]*0.22*lit*fk,1,i+0.5]);});
    if(!gfl)(an.glow||[]).forEach(function(f,i){var w=W(f),sz=f[3]*s*(1+0.35*flare);
      parts.push([1,w[0],w[1],w[2],sz*1.3,0.16*lit*fk,0.20*lit*fk,0.28*lit*fk,1,i]);parts.push([1,w[0],w[1],w[2],sz*0.45,0.30*lit*fk,0.34*lit*fk,0.42*lit*fk,1,i+0.5]);
      parts.push([3,w[0],w[1],w[2],sz*1.15,0.40*lit*fk,0.46*lit*fk,0.60*lit*fk,0.32,i+0.2]);});
    (an.motes||[]).forEach(function(f){var w=W(f),r=f[3]*s*(1+0.8*flare);for(var i=0;i<22;i++){var a=i*2.399+T*0.25*(i%2?1:-1),hh=((T*0.06+i*0.137)%1);
      parts.push([2,w[0]+Math.cos(a)*r*(0.5+0.5*((i*0.37)%1)),w[1]-r*0.6+hh*r*2.2,w[2]+Math.sin(a)*r*(0.5+0.5*((i*0.61)%1)),r*0.06,0.8*lit,0.88*lit,1.0*lit,Math.sin(hh*3.1416),i*0.71]);}});
    /* the koukouy (La Citadelle by night): fireflies drifting about over the water, each flashing in its own time; pressed, they
       all flash at once and scatter, then drift back */
    (an.flies||[]).forEach(function(f){var c=W(f),R=f[3]*s*(1+1.8*flare),n=f[4]||30;
      for(var i=0;i<n;i++){var h1=(i*0.6180339)%1,h2=(i*0.4142136)%1,h3=(i*0.7320508)%1,tt=st?7:T;
        var x=c[0]+R*(0.62*Math.sin(tt*(0.16+0.22*h1)+h2*TAU)+0.25*Math.sin(tt*(0.43+0.3*h3)+h1*9.0)),
            y=c[1]+R*(0.30*Math.sin(tt*(0.21+0.2*h2)+h3*TAU)+0.12*Math.sin(tt*0.9+i))*(1-0.3*flare),
            z=c[2]+R*(0.62*Math.cos(tt*(0.13+0.2*h3)+h1*TAU)+0.25*Math.cos(tt*(0.37+0.3*h2)+h2*7.0));
        var per=1.8+2.7*h3,ph=Math.sin(TAU*(tt/per+h1)),b=Math.pow(Math.max(0,ph),8)*0.95+0.07+0.9*flare;
        if(y<0.004*s)y=0.004*s;
        parts.push([1,x,y,z,R*0.11,0.42*b*lit,0.62*b*lit,0.16*b*lit,1,i*0.37]);parts.push([2,x,y,z,R*0.035,0.85*b*lit,1.0*b*lit,0.55*b*lit,1,i*0.91]);}});
    for(var i=P3.drops.length-1;i>=0;i--){var d=P3.drops[i],tt=T-d.t0,h=(d.vy*tt-4.9*tt*tt)*0.55;if(tt<0||h<-0.02||tt>1.4){if(tt>1.4||h<-0.02)P3.drops.splice(i,1);continue;}
      var rr=(d.r+d.vr*tt)*s;parts.push([2,orbX+Math.cos(d.a)*rr,h*s,orbZ+Math.sin(d.a)*rr*0.8,0.035*s*d.s,0.55,0.62,0.70,dy?0.9:0.45,i*0.3]);}
    var zc=(orbX-cp[0])*B.F[0]+(-cp[1])*B.F[1]+(orbZ-cp[2])*B.F[2];
    var S3={R:B.R,U:B.U,F:B.F,cam:cp,pr:[ASP*TANY,TANY,Math.max(0.01,zc-4*s),zc+4*s],map:[W0/sd,W0/sd-2*x0/sd-1,H0/sd,1-H0/sd+2*y0/sd],M:Mx,T:Tw,
      sunD:sun,sunC:sc,wa:LC.wa,amb:dy?[1.0,1.0,1-ov,0]:[0.8,0.9,0,0],lp:[lp[0],lp[1],lp[2],li],lc:lc,
      wl:[0,st?0:0.010*s*(f3.lap!=null?f3.lap:0.3),T,0],gr:[GRD.t[0],GRD.t[1],GRD.t[2],GRD.s],gs:[0.5+0.5*GRD.x,0,0,0],
      fx:[flare,(lamp?(dy?0.30:1.6*fk*(1+0.5*flare)):lite?(dy?0.8:2.0*fk*(1+0.6*flare)):gfl?(dy?0.35:0.95*fk*(1+0.25*flare)):0),0,s*1.6],refl:dy?0.50:0.58,wob:st?0:0.05+0.12*WX.r,t:st?7:T%600,parts:parts};
    S3.x=[dy?1.0:1.0,dy?1.35:1.0,0,0];S3.close=cl;S3.an=[Math.max(0,pa),an];S3.pglow=pg*(dy?0.22:0.12);if(gfl||lamp||lite)S3.fx[1]*=1+0.6*pg;S3.sw=[st?0:T%600,st?0:0.011*(0.6+0.4*Math.min(2.4,CS)),st?0:P3.tr*2.2,st?0:0.006];
    o3Env(o.r3.R,dy);
    var g=o.gl,cvv=o.cv;g.viewport(0,0,cvv.width,cvv.height);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
    try{OB3.draw(o.r3.R,m,S3);}catch(e){try{window.__qscErr=String(e&&e.message||e);}catch(x){}}
    o.n++;if(!o.shown){o.shown=true;cvv.style.visibility="";}}
  function init(){if(gl&&PM)return true;if(broken)return false;''')

# ---- the thud, in the screen's own sound: a deep tone falling a little, a second above it, under a soft knock (as the seal's)
rep('''    touch:function(kind,x){if(!ctx||!live)return;var t=ctx.currentTime+0.02;if(t<lastTouch+0.25)return;lastTouch=t;var p=Math.max(-0.8,Math.min(0.8,x||0));''',
    '''    touch:function(kind,x){if(!ctx||!live)return;var t=ctx.currentTime+0.02;var p=Math.max(-0.8,Math.min(0.8,x||0));
      if(kind.indexOf("stone:")===0){stone(t,kind.slice(6),p);return;}if(kind==="object3")return;
      if(t<lastTouch+0.25)return;lastTouch=t;''')
rep('''  function drop(at,p){''', '''  /* the stone meeting the water, as Vesta's (Ingenium's r295, Carpe Diem's Vesta), voice for voice, in its own small room (1.2 s) */
  var SB=null,SNZ=null;
  function sbus(){if(SB)return SB;var b=ctx.createGain(),cv=ctx.createConvolver(),wt=ctx.createGain(),n=Math.floor(ctx.sampleRate*1.2),buf=ctx.createBuffer(2,n,ctx.sampleRate);
    for(var c=0;c<2;c++){var d=buf.getChannelData(c);for(var i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,3.6)*0.5;}
    cv.buffer=buf;wt.gain.value=0.20;b.connect(ctx.destination);b.connect(cv);cv.connect(wt);wt.connect(ctx.destination);SB=b;return b;}
  function snz(){if(SNZ)return SNZ;var n=Math.floor(ctx.sampleRate*0.5),b=ctx.createBuffer(1,n,ctx.sampleRate),d=b.getChannelData(0);for(var k=0;k<n;k++)d[k]=Math.random()*2-1;return SNZ=b;}
  function stone(t,name,pan){var c=ctx,out_=sbus(),Rr=Math.random;try{out_.gain.setValueAtTime(Math.max(0.0001,1.0*VOL),t);}catch(e){}
    function pn(node,p){if(c.createStereoPanner){var s_=c.createStereoPanner();s_.pan.value=Math.max(-1,Math.min(1,p));node.connect(s_);s_.connect(out_);}else node.connect(out_);}
    function slap(t0,amp,fc,dur,p){var n=c.createBufferSource();n.buffer=snz();var f=c.createBiquadFilter();f.type="bandpass";f.frequency.value=fc;f.Q.value=0.9;var h=c.createBiquadFilter();h.type="highpass";h.frequency.value=700;
      var g=c.createGain();g.gain.setValueAtTime(0.0001,t0);g.gain.exponentialRampToValueAtTime(amp,t0+0.002);g.gain.exponentialRampToValueAtTime(0.0001,t0+dur);n.connect(f);f.connect(h);h.connect(g);pn(g,p);n.start(t0,Rr()*0.4);n.stop(t0+dur+0.02);}
    function bub(t0,f0,rise,tau,amp,p){var o=c.createOscillator(),g=c.createGain();o.type="sine";o.frequency.setValueAtTime(f0,t0);o.frequency.exponentialRampToValueAtTime(f0*rise,t0+tau*3.2);
      g.gain.setValueAtTime(0.0001,t0);g.gain.exponentialRampToValueAtTime(amp,t0+0.003);g.gain.exponentialRampToValueAtTime(0.0001,t0+tau*5.0);o.connect(g);pn(g,p);o.start(t0);o.stop(t0+tau*5.0+0.03);}
    function drops(t0,n,amp,p){for(var k=0;k<n;k++){var tk=t0+0.06+Rr()*0.32,f=900+Rr()*1300;bub(tk,f,1.35+Rr()*0.3,0.010+Rr()*0.008,amp*(0.5+Rr()*0.6),p+(Rr()-0.5)*0.5);if(Rr()<0.5)slap(tk,amp*0.25,3200,0.012,p);}}
    function setDown(t0,p,k){slap(t0,0.020*k,2400,0.022,p);bub(t0+0.004,520+Rr()*160,1.7,0.020,0.045*k,p);}
    function plunk(t0,p,k){slap(t0,0.030*k,1900,0.035,p);bub(t0+0.006,240+Rr()*60,1.9,0.034,0.070*k,p);bub(t0+0.012,610+Rr()*120,1.5,0.012,0.020*k,p);drops(t0,3,0.018*k,p);}
    function skip(t0,p,n){var dt=0.20,a=1.0,tk=t0,pp=p;for(var k=0;k<n;k++){slap(tk,0.022*a,2700,0.016,pp);bub(tk+0.003,700+k*60,1.5,0.010,0.022*a,pp);tk+=dt;dt*=0.78;a*=0.78;pp+=0.16;}plunk(tk,pp,0.55);}
    if(name==="double"){setDown(t,pan,1.0);setDown(t+0.30,pan,0.8);}
    else if(name==="hop"){setDown(t,pan,0.45);plunk(t+0.43,pan,1.0);}
    else if(name==="swirl"){for(var k=0;k<5;k++)bub(t+k*0.16+Rr()*0.04,380+k*45,1.6,0.024,0.024*(1-k*0.12),pan+Math.sin(k*1.3)*0.35);}
    else if(name==="glint"){skip(t,pan-0.25,5);}
    else if(name==="chain"){for(var k2=0;k2<5;k2++)setDown(t+k2*0.32,(k2-2)*0.30,0.9-k2*0.08);}
    else if(name==="bloom"){plunk(t,pan,1.15);}
    else{plunk(t,pan,0.85);}}
  function drop(at,p){''')

# ---- the screen: a press held on the thing sinks it and thuds; let go it rises; a drag lets it go without a flourish
rep('''    var p=pxy(e),tn=Date.now();PT[e.pointerId]={x:p[0],y:p[1],x0:p[0],y0:p[1],lt:tn,vx:0,vy:0,moved:false,touch:e.pointerType==="touch"};''',
    '''    var p=pxy(e),tn=Date.now();PT[e.pointerId]={x:p[0],y:p[1],x0:p[0],y0:p[1],lt:tn,vx:0,vy:0,moved:false,touch:e.pointerType==="touch"};
    var hw=pids().length===1&&scene.hold?scene.hold(p[0],p[1]):"";if(hw&&snd&&soundOn&&snd.touch)snd.touch("stone:"+hw,root.clientWidth?p[0]/root.clientWidth*2-1:0);''')
rep('''    if(!P.moved&&Math.sqrt((p[0]-P.x0)*(p[0]-P.x0)+(p[1]-P.y0)*(p[1]-P.y0))>(P.touch?10:5)){P.moved=true;scene.nav.drag(true);}''',
    '''    if(!P.moved&&Math.sqrt((p[0]-P.x0)*(p[0]-P.x0)+(p[1]-P.y0)*(p[1]-P.y0))>(P.touch?10:5)){P.moved=true;scene.nav.drag(true);if(scene.unhold)scene.unhold(false);}''')
rep('''  function onUp(e){var P=PT[e.pointerId];if(!P)return;delete PT[e.pointerId];var left=pids().length;
    if(pinch){if(left<2)pinch=null;if(!left)scene.nav.drag(false);''',
    '''  function onUp(e){var P=PT[e.pointerId];if(!P)return;delete PT[e.pointerId];var left=pids().length;
    if(scene&&scene.unhold)scene.unhold(!P.moved&&!pinch&&e.type!=="pointercancel");
    if(pinch){if(left<2)pinch=null;if(!left)scene.nav.drag(false);''')

# ---- her choice: the place's own things first (kept under a new name, so that they are what everyone first sees)
rep('''ob:o.ob==="none"||(OBIDS.indexOf(o.ob)>=0&&obHas(o.ob))?o.ob:"lantern"};}''',
    '''ob:o.ob==="none"||(OBIDS.indexOf(o.ob)>=0&&obHas(o.ob))?o.ob:"lantern",
      obp:o.obp==="lantern"||o.obp==="none"||(OBIDS.indexOf(o.obp)>=0&&obHas(o.obp))?o.obp:"place"};}
  /* 4.8: the place's two things (by day and by night), as the scene needs them */
  function o3Pair(){var p=placeNow(),w=root?root.getAttribute("data-qsc-world"):"";return (p&&PLACE3[p.id])||PLACE3[w||"starlit"]||null;}''')
rep('''  function cfgScene(){return {birds:CF.bd,stars:CF.fs,words:CF.wd,clouds:CF.cl,ob:CF.ob,wx:CF.wx};}''',
    '''  function cfgScene(){var c=CF.obp||"place";return {birds:CF.bd,stars:CF.fs,words:CF.wd,clouds:CF.cl,ob:c,o3:c==="place"?o3Pair():null,wx:CF.wx};}''')
rep('''    [["lantern",WORDS.lantern]].concat(OBIDS.filter(obHas).map(function(k){return [k,WORDS[k]||k];})).concat([["none",WORDS.nothing]]).forEach(function(o){
      var b=el("button","qsc-key",{type:"button","data-qsc-ob":o[0],"aria-pressed":CF.ob===o[0]?"true":"false"});
      b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(o[1]));
      b.addEventListener("click",function(){cfgSet("ob",o[0]);});og.appendChild(b);});''',
    '''    [["place",WORDS.placeOwn||"The place's own"],["lantern",WORDS.lantern]].concat(OBIDS.filter(obHas).map(function(k){return [k,WORDS[k]||k];})).concat([["none",WORDS.nothing]]).forEach(function(o){
      var b=el("button","qsc-key",{type:"button","data-qsc-ob":o[0],"aria-pressed":(CF.obp||"place")===o[0]?"true":"false"});
      b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(o[1]));
      b.addEventListener("click",function(){cfgSet("obp",o[0]);});og.appendChild(b);});''')
rep('''b.setAttribute("aria-pressed",b.getAttribute("data-qsc-ob")===CF.ob?"true":"false");''',
    '''b.setAttribute("aria-pressed",b.getAttribute("data-qsc-ob")===(CF.obp||"place")?"true":"false");''')
rep('''  function hintFor(){var o=CF.ob,k=o==="lantern"?"hint":o==="none"?"hintNone":"hint"+o.charAt(0).toUpperCase()+o.slice(1);return WORDS[k]||WORDS.hintNone||WORDS.hint;}''',
    '''  function hintFor(){var o=CF.obp||"place",k=o==="lantern"?"hint":o==="none"?"hintNone":o==="place"?"hintThing":"hint"+o.charAt(0).toUpperCase()+o.slice(1);
    return WORDS[k]||WORDS.hintNone||WORDS.hint;}''')
rep('''(s?WORDS.stay:CF.ob!=="lantern"&&WORDS.breatheNone?WORDS.breatheNone:WORDS.breathe)''',
    '''(s?WORDS.stay:(CF.obp||"place")!=="lantern"&&WORDS.breatheNone?WORDS.breatheNone:WORDS.breathe)''')
rep('''root.setAttribute("data-qsc-ob",CF.ob);''', '''root.setAttribute("data-qsc-ob",CF.obp||"place");''')
rep('''waterL:"Water",middle:"In the middle",lantern:"Lantern",nothing:"Nothing",''',
    '''waterL:"Water",middle:"In the middle",lantern:"Lantern",nothing:"Nothing",placeOwn:"The place's own",
  hintThing:"Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or what floats on it.",''')

# ---- a press let go on a thing in 3D makes no second sound (its plop was the press's own)
rep('''    if(lampAt(x,y)){kickAt=T;flareAt=T;ring(T);rings[ri]=[orbX,orbZ,T+0.45,0.015];ri=(ri+1)%3;navWake(2800);return CFG.ob==="lantern"?"lantern":"object";}''',
    '''    if(lampAt(x,y)){kickAt=T;flareAt=T;ring(T);rings[ri]=[orbX,orbZ,T+0.45,0.015];ri=(ri+1)%3;navWake(2800);if(o3Cur())return "object3";return CFG.ob==="lantern"?"lantern":"object";}''')

# ---- her words (20 December 2026): "I hate the white noise in the background": the water's murmur under the music (a noise
#      darkened to a sea, a river, a brook or a lake) is gone; the music, the birds, the crickets and the rain stay
rep('''  function bed(){if(!S||parts.indexOf("b")<0)return;''', '''  function bed(){return;if(!S||parts.indexOf("b")<0)return;''')

# ---- the models' block
blk = '<script type="application/json" id="qsc-ob3-data">' + json.dumps(M, separators=(",", ":")) + '</script>\n'
rep('<script type="application/json" id="qsc-falls-data">', blk + '<script type="application/json" id="qsc-falls-data">')
open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst, len(s))
