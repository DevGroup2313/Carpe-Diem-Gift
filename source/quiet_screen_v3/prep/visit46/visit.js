/* ---------- 4.6: THE VISIT (19 December 2026): a place seen close, over the whole screen (see the note above) ----------
   Visit(root, o) builds it inside the screen once, the first time it is opened. o: words() -> the screen's words; night() and
   still(); restAfter (thousandths of a second with nothing touched before it rests); software (the browser's own software
   drawing allowed, for tests); onClose(). The place's visit (places: visit) gives its words (key, about, title, sub, paras, note)
   and pics() -> a promise of {w, h, cy, mot, day:{pic}, night:{pic}}: each picture a data: address, and the motion map (red:
   how much the wind moves that point; green: a star that twinkles by Night), the same for both. It gives {open(place), close(), isOpen(),
   key(e) -> true when it took the key, dress(), state()}. */
function Visit(root,o){
  var layer=null,cv=null,wait=null,waitSay=null,back=null,card=null,cin=null,hint=null,about=null,kMinus=null,kPlus=null,kFit=null;
  var on=false,place=null,V=null,pics=null,imgs={},look="",raf=0,lastT=0,t0=0,tNow=0,lastIn=0,rested=false,restT=0,loadN=0;
  var gl=null,c2=null,prog=null,loc={},tex={},glLost=false,dpr=1,cardOn=false,hintGone=false,firstMove=true;
  var PT={},pinch=null,tapAt=0,tapX=-1e9,tapY=-1e9,gz=null,fl=null;
  var S={w:1,h:1,iw:1,ih:1,k0:1,z:1,tz:1,cx:0,cy:0,tcx:0,tcy:0,drag:false};
  var ZMAX=4;
  function W(){var w=null;try{w=o.words();}catch(e){}return w||{};}
  function wd(k,d){var w=W();return w[k]||d||"";}
  function isNight(){try{return !!o.night();}catch(e){return false;}}
  function isStill(){try{return !!o.still();}catch(e){return false;}}
  function touchDevice(){try{return window.matchMedia("(pointer: coarse)").matches;}catch(e){return false;}}
  function restMs(){var r=+o.restAfter;return r>0?r:(touchDevice()?180000:300000);}
  function svg(p){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'+p+'</svg>';}
  var IC={minus:svg('<path d="M6 12h12"/>'),plus:svg('<path d="M6 12h12M12 6v12"/>'),
    fit:svg('<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/><circle cx="12" cy="12" r="2.2"/>')};
  function mk(tag,cls,attrs,text){var n=document.createElement(tag);if(cls)n.className=cls;if(attrs)for(var k in attrs)if(attrs.hasOwnProperty(k))n.setAttribute(k,attrs[k]);
    if(text!=null)n.textContent=text;return n;}

  /* ---------- built once ---------- */
  function build(){if(layer&&layer.parentNode===root)return;
    if(layer&&layer.parentNode)layer.parentNode.removeChild(layer);
    var id=(root.id||"qsc")+"-vis";
    layer=mk("div","qsc-vis",{id:id,role:"dialog","aria-modal":"true",hidden:"","data-vis-ready":"0"});
    cv=mk("canvas","qsc-vis-cv",{"aria-hidden":"true"});layer.appendChild(cv);
    wait=mk("div","qsc-vis-wait",{role:"status"});waitSay=mk("span","qsc-vis-say");wait.appendChild(waitSay);
    var bar=mk("span","qsc-vis-bar",{"aria-hidden":"true"});bar.appendChild(mk("i"));wait.appendChild(bar);layer.appendChild(wait);
    back=mk("button","qsc-key qsc-vis-back",{type:"button",id:id+"-back"});back.addEventListener("click",function(){close();});layer.appendChild(back);
    card=mk("section","qsc-vis-card",{id:id+"-card",hidden:"","aria-labelledby":id+"-title"});
    cin=mk("div","qsc-vis-in",{tabindex:"0"});card.appendChild(cin);layer.appendChild(card);
    hint=mk("p","qsc-vis-hint",{"aria-hidden":"true"});layer.appendChild(hint);
    var keys=mk("div","qsc-vis-keys");
    about=mk("button","qsc-key qsc-vis-about",{type:"button",id:id+"-about","aria-expanded":"false","aria-controls":id+"-card"});
    about.addEventListener("click",function(){showCard(!cardOn);});keys.appendChild(about);
    kMinus=mk("button","qsc-key qsc-vis-round qsc-vis-minus",{type:"button",id:id+"-minus"});kMinus.innerHTML=IC.minus;
    kMinus.addEventListener("click",function(){wake();zoomBy(0.8);});keys.appendChild(kMinus);
    kPlus=mk("button","qsc-key qsc-vis-round qsc-vis-plus",{type:"button",id:id+"-plus"});kPlus.innerHTML=IC.plus;
    kPlus.addEventListener("click",function(){wake();zoomBy(1.25);});keys.appendChild(kPlus);
    kFit=mk("button","qsc-key qsc-vis-round qsc-vis-fit",{type:"button",id:id+"-fit"});kFit.innerHTML=IC.fit;
    kFit.addEventListener("click",function(){wake();fit(false);});keys.appendChild(kFit);
    layer.appendChild(keys);
    cv.addEventListener("pointerdown",onDown);
    try{layer.addEventListener("wheel",onWheel,{passive:false});}catch(e){layer.addEventListener("wheel",onWheel,false);}
    layer.addEventListener("gesturestart",onGStart,false);layer.addEventListener("gesturechange",onGChange,false);layer.addEventListener("gestureend",onGEnd,false);
    layer.addEventListener("dblclick",function(e){try{e.preventDefault();}catch(x){}});
    root.appendChild(layer);}
  /* the words, in the app's language each time it opens (and when the app changes its language) */
  var saidKey="";
  function words(){if(!layer||!place)return;var v=place.visit||{},nm=v.title||place.name||"";
    var sk=JSON.stringify([nm,v.about,v.sub,v.paras,v.note,wd("visBack"),wd("visHint"),wd("visWait"),wd("further"),wd("closer"),wd("whole")]);
    if(sk===saidKey)return;saidKey=sk;
    layer.setAttribute("aria-label",nm);
    back.textContent=wd("visBack","Back to the Quiet screen");
    about.textContent=v.about||nm;
    var fu=wd("further","Further"),cl=wd("closer","Closer"),wh=wd("whole","Back to the whole view");
    kMinus.setAttribute("aria-label",fu);kMinus.title=fu;kPlus.setAttribute("aria-label",cl);kPlus.title=cl;kFit.setAttribute("aria-label",wh);kFit.title=wh;
    hint.textContent=wd("visHint","Drag to look around. Scroll or pinch to come closer.");
    waitSay.textContent=wd("visWait","Opening {name}\u2026").replace("{name}",nm);
    while(cin.firstChild)cin.removeChild(cin.firstChild);
    var h=mk("h2","",{id:layer.id+"-title"},v.title||nm);cin.appendChild(h);
    if(v.sub)cin.appendChild(mk("p","qsc-vis-sub",null,v.sub));
    (v.paras||[]).forEach(function(t){cin.appendChild(mk("p","qsc-vis-p",null,t));});
    (v.note?[].concat(v.note):[]).forEach(function(t){cin.appendChild(mk("p","qsc-vis-note",null,t));});
    cin.setAttribute("aria-label",v.title||nm);}

  /* ---------- the view: where it looks and how close (in the picture's own points; S.k0 fills the screen) ---------- */
  function measure(){var r=layer.getBoundingClientRect();S.w=Math.max(1,r.width||root.clientWidth||1);S.h=Math.max(1,r.height||root.clientHeight||1);
    S.k0=Math.max(S.w/S.iw,S.h/S.ih);}
  function clampC(z,c){var k=S.k0*z,hw=S.w/(2*k),hh=S.h/(2*k);
    return [Math.min(Math.max(c[0],Math.min(hw,S.iw/2)),Math.max(S.iw-hw,S.iw/2)),Math.min(Math.max(c[1],Math.min(hh,S.ih/2)),Math.max(S.ih-hh,S.ih/2))];}
  function home(){var c=clampC(1,[S.iw/2,S.ih*(V&&V.cy>0&&V.cy<1?V.cy:0.5)]);return c;}
  function fit(now){var c=home();S.tz=1;S.tcx=c[0];S.tcy=c[1];if(now){S.z=1;S.cx=c[0];S.cy=c[1];}fl=null;go();}
  function setTarget(z,cx,cy){z=Math.min(ZMAX,Math.max(1,z));var c=clampC(z,[cx,cy]);S.tz=z;S.tcx=c[0];S.tcy=c[1];go();}
  function zoomAt(f,sx,sy){if(sx==null){sx=S.w/2;sy=S.h/2;}var k=S.k0*S.tz,px=S.tcx+(sx-S.w/2)/k,py=S.tcy+(sy-S.h/2)/k,z=Math.min(ZMAX,Math.max(1,S.tz*f)),k2=S.k0*z;
    setTarget(z,px-(sx-S.w/2)/k2,py-(sy-S.h/2)/k2);gone();}
  function zoomBy(f){zoomAt(f,S.w/2,S.h/2);}
  function pan(dx,dy){var k=S.k0*S.z,c=clampC(S.z,[S.cx-dx/k,S.cy-dy/k]);S.cx=S.tcx=c[0];S.cy=S.tcy=c[1];S.tz=S.z;go();}
  function step(dir){var k=S.k0*S.tz,d=0.14;var dx=dir==="left"?-S.w*d:dir==="right"?S.w*d:0,dy=dir==="up"?-S.h*d:dir==="down"?S.h*d:0;
    setTarget(S.tz,S.tcx+dx/k,S.tcy+dy/k);gone();}
  /* each frame the view eases to where it is going; a fling drifts on and slows */
  function ease(dt){var moving=false,a=1-Math.exp(-dt*12);
    if(fl){var k=S.k0*S.z;var c=clampC(S.z,[S.cx-fl.vx*dt/k,S.cy-fl.vy*dt/k]);S.cx=S.tcx=c[0];S.cy=S.tcy=c[1];var dec=Math.exp(-dt*4.2);fl.vx*=dec;fl.vy*=dec;
      if(Math.abs(fl.vx)+Math.abs(fl.vy)<8)fl=null;else moving=true;}
    if(Math.abs(S.tz-S.z)>1e-4||Math.abs(S.tcx-S.cx)>0.02||Math.abs(S.tcy-S.cy)>0.02){
      S.z+=(S.tz-S.z)*a;S.cx+=(S.tcx-S.cx)*a;S.cy+=(S.tcy-S.cy)*a;var c2=clampC(S.z,[S.cx,S.cy]);S.cx=c2[0];S.cy=c2[1];moving=true;}
    else{S.z=S.tz;S.cx=S.tcx;S.cy=S.tcy;}
    return moving;}

  /* ---------- drawn by the graphics chip: the picture where the view is; by its motion map the grass and leaves move in the wind,
     and by Night the stars twinkle. Without the chip, the picture alone, still ---------- */
  var VS="attribute vec2 a;varying vec2 v;uniform vec2 uRes;void main(){v=(a*0.5+0.5)*uRes;v.y=uRes.y-v.y;gl_Position=vec4(a,0.0,1.0);}";
  var FS="#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n"+
    "varying vec2 v;uniform sampler2D uPic,uMot;uniform vec2 uImg;uniform vec3 uView;uniform float uT,uWind,uStar;\n"+
    "void main(){vec2 p=uView.xy+v*uView.z;vec2 uv=p/uImg;vec4 m=texture2D(uMot,uv);float w=m.r*uWind;\n"+
    " if(w>0.003){float g=0.62+0.38*sin(uT*0.31+p.x*0.0019-p.y*0.0007)*sin(uT*0.17+p.x*0.0011+1.3);\n"+
    "  float ph=uT*1.55-p.x*0.016+p.y*0.006;vec2 d=vec2(sin(ph)+0.32*sin(ph*2.17+1.9),0.22*sin(ph*1.31+0.7))*g*w*2.4;uv=(p+d)/uImg;}\n"+
    " vec3 c=texture2D(uPic,uv).rgb;float st=m.g*uStar;\n"+
    " if(st>0.02){vec2 ce=floor(p/2.5);float h=fract(sin(dot(ce,vec2(12.9898,78.233)))*43758.5453);\n"+
    "  float tw=0.5+0.5*sin(uT*(0.9+2.1*h)+h*6.2832);c*=1.0+st*(tw*1.1-0.5);}\n"+
    " gl_FragColor=vec4(c,1.0);}";
  function glMake(){if(gl||c2)return !!gl;glLost=false;
    var opt={alpha:false,antialias:false,depth:false,stencil:false,preserveDrawingBuffer:false,powerPreference:"low-power",failIfMajorPerformanceCaveat:!o.software};
    try{gl=cv.getContext("webgl",opt)||cv.getContext("experimental-webgl",opt);}catch(e){gl=null;}
    if(gl){try{
      var sh=function(t,src){var s=gl.createShader(t);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s)||"shader");return s;};
      prog=gl.createProgram();gl.attachShader(prog,sh(gl.VERTEX_SHADER,VS));gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(prog);
      if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(prog)||"program");
      gl.useProgram(prog);var b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
      var a=gl.getAttribLocation(prog,"a");gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
      ["uRes","uPic","uMot","uImg","uView","uT","uWind","uStar"].forEach(function(n){loc[n]=gl.getUniformLocation(prog,n);});
      gl.uniform1i(loc.uPic,0);gl.uniform1i(loc.uMot,1);
      cv.addEventListener("webglcontextlost",onLost,false);return true;}
      catch(e){try{window.__qscVisErr=String(e&&e.message||e);}catch(x){}glFree();}}
    try{c2=cv.getContext("2d");}catch(e){c2=null;}return false;}
  function onLost(e){try{e.preventDefault();}catch(x){}glLost=true;tex={};}
  function texOf(img){var t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);return t;}
  /* the look's two textures (made when first wanted, kept while it is open) */
  function texFor(lk){if(!gl||glLost)return null;var I=imgs[lk];if(!I||!I.pic)return null;
    if(!tex[lk]){try{tex[lk]={pic:texOf(I.pic),mot:I.mot?texOf(I.mot):null};}catch(e){return null;}}
    if(!tex[lk].mot){if(!tex.none){var n=document.createElement("canvas");n.width=n.height=1;var x=n.getContext("2d");x.fillStyle="#000";x.fillRect(0,0,1,1);tex.none=texOf(n);}tex[lk].mot=tex.none;}
    return tex[lk];}
  function glFree(){try{if(cv)cv.removeEventListener("webglcontextlost",onLost,false);}catch(e){}
    if(gl){try{var x=gl.getExtension("WEBGL_lose_context");if(x)x.loseContext();}catch(e){}}
    gl=null;c2=null;prog=null;loc={};tex={};}
  function size(){if(!cv)return;dpr=Math.min(window.devicePixelRatio||1,touchDevice()?2:2);var bw=Math.max(1,Math.round(S.w*dpr)),bh=Math.max(1,Math.round(S.h*dpr));
    if(cv.width!==bw||cv.height!==bh){cv.width=bw;cv.height=bh;}}
  function draw(t){if(!on||!layer)return;var lk=look,I=imgs[lk];if(!I||!I.pic)return;size();
    var k=S.k0*S.z,x0=S.cx-S.w/(2*k),y0=S.cy-S.h/(2*k);
    if(gl&&!glLost){var T=texFor(lk);if(!T)return;gl.viewport(0,0,cv.width,cv.height);gl.useProgram(prog);
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,T.pic);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,T.mot);
      gl.uniform2f(loc.uRes,cv.width,cv.height);gl.uniform2f(loc.uImg,S.iw,S.ih);gl.uniform3f(loc.uView,x0,y0,1/(k*dpr));
      var moving=!isStill();gl.uniform1f(loc.uT,t);gl.uniform1f(loc.uWind,moving?1:0);gl.uniform1f(loc.uStar,moving&&lk==="night"?1:0);
      gl.drawArrays(gl.TRIANGLE_STRIP,0,4);}
    else if(c2){c2.setTransform(1,0,0,1,0,0);c2.imageSmoothingEnabled=true;try{c2.imageSmoothingQuality="high";}catch(e){}
      c2.drawImage(I.pic,x0,y0,S.w/k,S.h/k,0,0,cv.width,cv.height);}
    layer.setAttribute("data-vis-ready","1");}
  /* the loop: while the view moves (as fast as the screen), and for the wind and the stars (about 30 times a second) until it rests
     after a while with nothing touched; held still, it draws only when something has changed; nothing while the page is hidden */
  function frame(now){raf=0;if(!on)return;if(document.hidden)return;
    var dt=lastT?Math.min(0.1,(now-lastT)/1000):1/60;var moving=ease(dt);
    var animate=!isStill()&&!rested&&(!!(gl&&!glLost));
    if(moving||animate){if(!moving&&now-lastT<31){raf=requestAnimationFrame(frame);return;}}
    lastT=now;if(animate||!tNow)tNow=(now-t0)/1000;draw(tNow);
    if(moving||animate)raf=requestAnimationFrame(frame);}
  function go(){if(!on||raf||document.hidden)return;raf=requestAnimationFrame(frame);}
  function wake(){lastIn=Date.now();if(rested){rested=false;}clearTimeout(restT);restT=setTimeout(function(){rested=true;},restMs());go();}
  function gone(){if(hintGone||!hint)return;hintGone=true;hint.setAttribute("data-gone","1");}

  /* ---------- the hand: a drag looks around (and drifts on a little when let go); the wheel, a pinch of the trackpad or of two
     fingers comes closer about the place under them; a double press comes closer there, or back to the whole view ---------- */
  function pxy(e){var r=layer.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top];}
  function pids(){return Object.keys(PT);}
  function pinchInfo(){var k=pids(),a=PT[k[0]],b=PT[k[1]];return {d:Math.max(10,Math.sqrt((a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y))),x:(a.x+b.x)/2,y:(a.y+b.y)/2};}
  function onDown(e){if(!on||e.button>0)return;wake();var p=pxy(e);fl=null;
    PT[e.pointerId]={x:p[0],y:p[1],x0:p[0],y0:p[1],lt:Date.now(),vx:0,vy:0,moved:false,touch:e.pointerType==="touch"};
    try{cv.setPointerCapture(e.pointerId);}catch(x){}
    if(pids().length===2){var pi=pinchInfo();pinch={d:pi.d,x:pi.x,y:pi.y};for(var k in PT)PT[k].moved=true;}
    try{e.preventDefault();}catch(x){}}
  function onMove(e){var P=PT[e.pointerId];if(!P)return;var p=pxy(e),tn=Date.now(),dx=p[0]-P.x,dy=p[1]-P.y;lastIn=tn;
    if(pinch&&pids().length>=2){P.x=p[0];P.y=p[1];P.lt=tn;var pi=pinchInfo();
      var k=S.k0*S.z,px=S.cx+(pinch.x-S.w/2)/k,py=S.cy+(pinch.y-S.h/2)/k,z=Math.min(ZMAX,Math.max(1,S.z*pi.d/pinch.d)),k2=S.k0*z;
      var c=clampC(z,[px-(pi.x-S.w/2)/k2,py-(pi.y-S.h/2)/k2]);S.z=S.tz=z;S.cx=S.tcx=c[0];S.cy=S.tcy=c[1];
      pinch.d=pi.d;pinch.x=pi.x;pinch.y=pi.y;gone();go();return;}
    if(!P.moved&&Math.sqrt((p[0]-P.x0)*(p[0]-P.x0)+(p[1]-P.y0)*(p[1]-P.y0))>(P.touch?10:4)){P.moved=true;layer.setAttribute("data-vis-drag","1");gone();}
    if(P.moved){pan(dx,dy);var dt=Math.max(8,tn-P.lt);P.vx=P.vx*0.5+dx/dt*1000*0.5;P.vy=P.vy*0.5+dy/dt*1000*0.5;}
    P.x=p[0];P.y=p[1];P.lt=tn;}
  function onUp(e){var P=PT[e.pointerId];if(!P)return;delete PT[e.pointerId];var left=pids().length;
    try{cv.releasePointerCapture(e.pointerId);}catch(x){}
    if(!left)layer.removeAttribute("data-vis-drag");
    if(pinch){if(left<2)pinch=null;for(var k in PT){PT[k].x0=PT[k].x;PT[k].y0=PT[k].y;PT[k].moved=true;}return;}
    if(P.moved){if(e.type!=="pointercancel"&&Date.now()-P.lt<90&&!isStill())fl={vx:P.vx,vy:P.vy};go();return;}
    if(e.type==="pointercancel")return;
    var p=pxy(e),tn=Date.now();
    if(tn-tapAt<330&&Math.abs(p[0]-tapX)<34&&Math.abs(p[1]-tapY)<34){tapAt=0;if(S.tz>2.4)fit(false);else zoomAt(2,p[0],p[1]);return;}
    tapAt=tn;tapX=p[0];tapY=p[1];}
  function onWheel(e){if(!on)return;var tg=e.target;if(card&&card.contains(tg))return;try{e.preventDefault();}catch(x){}wake();
    var u=e.deltaMode===1?16:e.deltaMode===2?(S.h||800):1,dy=(e.deltaY||0)*u,dx=(e.deltaX||0)*u,p=pxy(e);
    if(e.ctrlKey){zoomAt(Math.exp(-dy*0.010),p[0],p[1]);return;}
    if(Math.abs(dx)>Math.abs(dy)*1.2){var k=S.k0*S.tz;setTarget(S.tz,S.tcx+dx*0.8/k,S.tcy);gone();return;}
    zoomAt(Math.exp(-dy*0.0016),p[0],p[1]);}
  function onGStart(e){if(!on||pids().length)return;try{e.preventDefault();}catch(x){}gz={s:1};wake();}
  function onGChange(e){if(!gz)return;try{e.preventDefault();}catch(x){}var s1=e.scale||1,r=layer.getBoundingClientRect();
    zoomAt(s1/gz.s,(e.clientX||r.left+r.width/2)-r.left,(e.clientY||r.top+r.height/2)-r.top);gz.s=s1;}
  function onGEnd(e){if(!gz)return;try{e.preventDefault();}catch(x){}gz=null;}
  function onResize(){if(!on)return;measure();var c=clampC(S.tz,[S.tcx,S.tcy]);S.tcx=c[0];S.tcy=c[1];c=clampC(S.z,[S.cx,S.cy]);S.cx=c[0];S.cy=c[1];
    size();tNow=tNow||0.001;go();draw(tNow);}
  function onVis(){if(!on)return;if(!document.hidden){lastT=0;go();}}

  /* ---------- the card: about the place, in the app's language; About opens it and puts it away, as Esc does ---------- */
  function showCard(v){if(!layer)return;cardOn=!!v;about.setAttribute("aria-expanded",cardOn?"true":"false");
    if(cardOn){card.removeAttribute("hidden");cin.scrollTop=0;gone();try{cin.focus({preventScroll:true});}catch(e){}}
    else{card.setAttribute("hidden","");}}

  /* ---------- the pictures: read once a visit, each look's own; the look shown follows the app's at once ---------- */
  function loadImg(src){return new Promise(function(res,rej){if(!src){res(null);return;}var i=new Image();i.decoding="async";
    i.onload=function(){res(i);};i.onerror=function(){rej(new Error("a picture could not be read"));};i.src=src;});}
  function loadLook(lk){if(imgs[lk]&&imgs[lk].p)return imgs[lk].p;var P=pics&&pics[lk];if(!P||!P.pic)return Promise.reject(new Error("it has no picture for "+lk));
    var e={pic:null,mot:null};e.p=Promise.all([loadImg(P.pic),loadImg(P.mot||pics.mot)]).then(function(a){e.pic=a[0];e.mot=a[1];return e;},function(err){delete imgs[lk];throw err;});
    imgs[lk]=e;return e.p;}
  function dress(){if(!on||!layer)return;var lk=isNight()?"night":"day";
    if(lk===look)return;look=lk;if(!pics)return;var n=++loadN;
    loadLook(lk).then(function(){if(!on||n!==loadN)return;tNow=tNow||0.001;draw(tNow);go();
        /* the other look comes after, so that a change of the app's look is shown at once */
        setTimeout(function(){if(on&&pics)loadLook(lk==="night"?"day":"night").catch(function(){});},1200);},
      function(err){if(on&&n===loadN)fail(err);});}
  function fail(err){if(!layer)return;layer.setAttribute("data-vis-failed","1");
    waitSay.textContent=wd("visFail","{name} could not open here: ").replace("{name}",(place&&place.visit&&place.visit.title)||(place&&place.name)||"")+String(err&&err.message||err);}

  /* ---------- open and close ---------- */
  function open(p){if(on||!p||!p.visit)return false;place=p;V=p.visit;build();on=true;
    layer.removeAttribute("hidden");layer.setAttribute("data-vis-ready","0");layer.removeAttribute("data-vis-failed");layer.removeAttribute("data-vis-drag");
    cardOn=false;card.setAttribute("hidden","");hintGone=false;hint.removeAttribute("data-gone");saidKey="";words();about.setAttribute("aria-expanded","false");
    imgs={};tex={};pics=null;look="";lastT=0;tNow=0;t0=(window.performance&&performance.now)?performance.now():Date.now();rested=false;fl=null;PT={};pinch=null;gz=null;
    S.iw=V.w||1650;S.ih=V.h||1050;measure();fit(true);glMake();size();
    window.addEventListener("resize",onResize);document.addEventListener("visibilitychange",onVis);
    document.addEventListener("pointermove",onMove,true);document.addEventListener("pointerup",onUp,true);document.addEventListener("pointercancel",onUp,true);
    try{back.focus({preventScroll:true});}catch(e){}
    wake();var n=++loadN;
    Promise.resolve().then(function(){return typeof V.pics==="function"?V.pics():V.pics;}).then(function(P){
        if(!on||n!==loadN)return;if(!P||!P.day||!P.night)throw new Error("its pictures are not in this copy");
        pics=P;if(P.w&&P.h){S.iw=P.w;S.ih=P.h;measure();fit(true);}look="";dress();},
      function(err){if(on&&n===loadN)fail(err);});
    return true;}
  function close(quiet){if(!on)return;on=false;loadN++;if(raf)cancelAnimationFrame(raf);raf=0;clearTimeout(restT);
    window.removeEventListener("resize",onResize);document.removeEventListener("visibilitychange",onVis);
    document.removeEventListener("pointermove",onMove,true);document.removeEventListener("pointerup",onUp,true);document.removeEventListener("pointercancel",onUp,true);
    glFree();imgs={};pics=null;PT={};pinch=null;gz=null;fl=null;
    /* nothing of it is drawn once it is closed: its canvas is emptied and the layer leaves the screen */
    if(cv){cv.width=1;cv.height=1;}
    if(layer){layer.setAttribute("hidden","");if(layer.parentNode)layer.parentNode.removeChild(layer);}
    layer=null;cv=null;
    if(!quiet){try{o.onClose&&o.onClose();}catch(e){}}}
  /* the keys while it is open: Esc puts the card away, then gives the Quiet Screen back; the arrows look around, + and - come
     closer and go back, 0 shows the whole view; Tab goes round its own keys */
  function key(e){if(!on)return false;var k=e.key||"";wake();
    function stop(){try{e.preventDefault();e.stopPropagation();if(e.stopImmediatePropagation)e.stopImmediatePropagation();}catch(x){}}
    if(k==="Escape"||k==="Esc"){stop();if(cardOn){showCard(false);try{about.focus({preventScroll:true});}catch(x){}}else close();return true;}
    if(k==="Tab"){stop();var ks=[].filter.call(layer.querySelectorAll('button,[tabindex]:not([tabindex="-1"])'),function(n){
        if(n.disabled||n.closest("[hidden]"))return false;var r=n.getBoundingClientRect();return r.width>0||r.height>0;});
      if(!ks.length)return true;var i=ks.indexOf(document.activeElement);
      i=i<0?(e.shiftKey?ks.length-1:0):(i+(e.shiftKey?-1:1)+ks.length)%ks.length;try{ks[i].focus({preventScroll:true});}catch(x){ks[i].focus();}return true;}
    var ae=document.activeElement;if(e.altKey||e.metaKey||e.ctrlKey)return false;
    if(cardOn&&card.contains(ae)&&/^(Arrow|Page|Home|End| )/.test(k))return false;
    var dir={ArrowLeft:"left",ArrowRight:"right",ArrowUp:"up",ArrowDown:"down"}[k];
    if(dir){stop();step(dir);return true;}
    if(k==="+"||k==="="){stop();zoomBy(1.25);return true;}
    if(k==="-"||k==="_"||k==="\u2212"){stop();zoomBy(0.8);return true;}
    if(k==="0"){stop();fit(false);return true;}
    return false;}
  function focusHome(){if(on&&back)try{back.focus({preventScroll:true});}catch(e){}}
  return {open:open,close:close,isOpen:function(){return on;},key:key,focus:focusHome,
    dress:function(p){if(!on)return;if(p&&place&&p.id===place.id&&p.visit){place=p;var pf=V&&V.pics;V=p.visit;if(!V.pics)V.pics=pf;}dress();words();},
    el:function(){return layer;},
    state:function(){return {open:on,place:place?place.id:null,look:look,ready:!!(layer&&layer.getAttribute("data-vis-ready")==="1"),
      failed:!!(layer&&layer.getAttribute("data-vis-failed")==="1"),gl:!!(gl&&!glLost),card:cardOn,hint:!hintGone,z:S.z,tz:S.tz,cx:S.cx,cy:S.cy,
      w:S.w,h:S.h,iw:S.iw,ih:S.ih,k0:S.k0,rested:rested,drawing:!!raf,t:tNow,canvas:cv?[cv.width,cv.height]:null};},
    view:{zoomAt:zoomAt,zoomBy:zoomBy,pan:pan,step:step,fit:function(){fit(false);},rest:function(){rested=true;},wake:wake}};}
