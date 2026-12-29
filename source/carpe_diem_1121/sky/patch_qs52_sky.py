"""The Quiet Screen 5.2: the real sky. Her words (29 December 2026): "the clouds are ugly and look fake", as before (14 December 2026): "All
of the clouds looks fake and not cloud-like at all. I want real proper clouds that move about on the sky and not this crappy thing".

Until now the clouds were cut out of a photographed sky at a quarter of the screen's own sharpness, repainted in two flat tones of the
look's colours, their edges frayed by noise, and laid over a painted sky. Now the sky is the photograph itself (a fair day's cumulus,
Kloofendal 48d Partly Cloudy, by Poly Haven, given to the public domain under CC0), all round the horizon, at 8192 points round:
- by Day its clouds are drawn as they were photographed, with their own light and shading; its clear sky is, as she chooses in
  the panel (Day sky), drawn toward the look's own sky colours (how far: "soft") or left in the photograph's true colours;
- by Night the same clouds are found in it (where it is white, not blue, measured against the clear sky's own colour at each height,
  which is paler near the horizon) and drawn in the look's moonlit colours, brighter near the moon, over the night; they pass in front
  of the moon, and the stars behind a cloud are hidden;
- it drifts slowly round (once in about half an hour), and stands still when motion is held still;
- the weather she chooses still darkens it: by showers and rain the grey sheet of an overcast sky covers it, as before;
- the starlit city's own night keeps its clear sky, so that its river of stars stays whole.
The photograph takes the cloud strip's own place among the screen's pictures (unit 6), so no device needs more than before.

    python3 patch_qs52_sky.py <quiet_screen.html> <sky.webp> <sky.json>
sky.json: {"el": the height of the photograph's top edge in degrees, "az0": the bearing of its middle in degrees,
           "size": [w, h], "drift": radians a second, "gain": its brightness by Day, "soft": by Day, how far its clear sky is drawn
           toward the look's own pastel sky (0: as photographed; 1: the look's), "sat": [A, B, C]: the clear sky's colour strength
           at a height e (degrees) is A - B exp(-e / C)}
"""
import base64, json, sys

p, img, meta = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(p, encoding="utf-8").read()
if "qsc-sky-data" in s:
    sys.exit("%s: the real sky is in it already" % p)


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        sys.exit("%s: expected %d, found %d: %r" % (p, n, c, old[:90]))
    s = s.replace(old, new)


M = json.load(open(meta))
for k in ("el", "az0", "size", "drift", "sat", "soft"):
    if k not in M:
        sys.exit("sky.json has no %s" % k)
if max(M["size"]) > 16383:
    sys.exit("the sky is larger than WebP holds")
_qa = s.find('<script id="qsc-js">'); _qb = s.find("</script>", _qa)
if _qa < 0 or s.count('<script id="qsc-js">') != 1:
    sys.exit("%s: the Quiet Screen's script is not there once" % p)
if "uSkp" in s[_qa:_qb] or "skyCl(" in s[_qa:_qb]:
    sys.exit("%s: a name the real sky uses is taken" % p)
A, B, C = M["sat"]

# the shader's part shared by the scene and the sharp drawing: the photograph (unit 6), what of it is cloud, and the night's clouds
GL = ('"uniform vec4 uSkp;",\n'
      '/* 5.2: the real sky (uSkp: on, how far it has drifted, the height of its top edge, its brightness by Day) */\n'
      '"vec2 skyUV(float az,float up){return vec2(fract((az+uSkp.y)/6.2831853+0.5),clamp(1.0-up/uSkp.z,0.001,0.999));}",\n'
      '/* how much of it is cloud: white rather than blue, against the clear sky\'s own blue at that height (paler near the horizon) */\n'
      '"float skyCl(vec3 p,float up){float mx=max(p.r,max(p.g,p.b)),mn=min(p.r,min(p.g,p.b)),sat=(mx-mn)/max(mx,0.0001);'
      'float sk=max(0.28,%.3f-%.3f*exp(-degrees(up)/%.3f));'
      'return (1.0-smoothstep(0.30*sk,0.72*sk,sat))*smoothstep(0.05,0.20,mx)*smoothstep(0.007,0.035,up);}",\n'
      '"vec3 photo(float az,float up){return texture2D(tC,skyUV(az,up)).rgb*uSkp.w;}",\n'
      '/* by Day (uSkp.x - 1: how soft): its clear sky drawn toward the look\'s own pastel sky (c), its clouds as photographed, their shade a little greyer */\n'
      '"vec3 dayPhoto(vec3 c,float az,float up,out float m){vec3 p=photo(az,up);m=skyCl(pow(p,vec3(2.2)),up);float k=clamp(uSkp.x-1.0,0.0,1.0);",\n'
      '"  vec3 sk=mix(p,c,0.62*k),cl=mix(p,vec3(dot(p,vec3(0.299,0.587,0.114))),0.25*k)*(1.0+0.05*k);return mix(sk,cl,m);}",\n'
      '/* by Night: the clouds in the look\'s moonlit colours, their own shading kept, brighter near the moon; over whatever lies behind */\n'
      '"vec3 nightPhoto(vec3 c,vec3 w,float az,float up){vec3 p=pow(photo(az,up),vec3(2.2));float m=skyCl(p,up);if(m<0.003)return c;",\n'
      '"  float l=clamp(dot(p,vec3(0.2126,0.7152,0.0722))/max(uSkp.w,0.0001),0.0,1.2);vec3 col=mix(cCb,cCa,clamp((l-0.18)*1.35,0.0,1.0));",\n'
      '"  float dm=acos(clamp(dot(w,uCm.xyz),-1.0,1.0));col*=1.0+0.55*exp(-dm*3.0)*uCm.w;return mix(c,col,m*0.94);}",\n'
      '/* the weather she chose (showers, rain): the grey sheet of an overcast sky drawn over the photograph, broken at first, then whole;\n'
      '   darker in the rain, hazier toward the horizon (as the old clouds drew it) */\n'
      '"vec3 overcast(vec3 c,vec3 w){if(uCo.x<=0.0||w.y<0.004)return c;vec2 X=w.xz/w.y*2000.0,Xd=X/16000.0+uCp.yz;",\n'
      '"  float n1=texture2D(tN,Xd).a,n2=texture2D(tN,Xd*3.1+0.37).r;float dk=uCo.x*smoothstep(0.08,0.55,uCo.x*0.9+(n1-0.5)*0.9+(n2-0.5)*0.35);",\n'
      '"  vec3 dc=mix(cCb,cCa,0.25+0.40*n2)*(0.84+0.16*n1)*mix(1.0,0.66,uCo.y);dc=mix(dc,cCh,exp(-w.y*14.0)*0.70);",\n'
      '"  return mix(c,dc,dk*smoothstep(0.004,0.05,w.y));}",\n') % (A, B, C)
rep('''"uniform sampler2D tC;uniform vec4 uCs,uCw,uCo,uCm,uCx,uCp,uWx;uniform vec3 cCa,cCb,cCh;",''',
    '''"uniform sampler2D tC;uniform vec4 uCs,uCw,uCo,uCm,uCx,uCp,uWx;uniform vec3 cCa,cCb,cCh;",\n''' + GL.rstrip("\n"))
# the strip's clouds are not drawn while the photograph shows (in the scene and in the sharp drawing)
rep('''"vec4 clouds(vec3 w,float wf){if(uCx.y<0.5||w.y<0.004)return vec4(0.0);",''',
    '''"vec4 clouds(vec3 w,float wf){if(uCx.y<0.5||w.y<0.004||uSkp.x>0.5)return vec4(0.0);",''')
# by Day the photograph is the sky; by Night its clouds over the night (not over the starlit city's river of stars)
rep('''"  else if(up>0.008){float t=1.0/(sin(up)+0.04);vec2 P=vec2(sin(az),cos(az))*t*0.60,D=vec2(uC.z,uC.z*0.25);",''',
    '''"  else if(up>0.008&&uSkp.x<0.5){float t=1.0/(sin(up)+0.04);vec2 P=vec2(sin(az),cos(az))*t*0.60,D=vec2(uC.z,uC.z*0.25);",''')
# by Day the photograph is laid first, then the pale moon over its clear sky, then its clouds again in front of the moon
rep('''"  if(uSc.x>0.5&&uSc.x<2.5&&uSc.z>0.0)c=fullmoon(c,w,refl);else if(uSc.x>2.5&&uSc.x<3.5)c=dusks(c,az,up)*(1.0-0.10*refl);",''',
    '''"  vec3 dp=c;float dq=0.0;if(uC.y>0.5&&uSkp.x>0.5){dp=dayPhoto(c,az,max(up,0.0),dq);c=dp;}",
"  if(uSc.x>0.5&&uSc.x<2.5&&uSc.z>0.0){c=fullmoon(c,w,refl);if(dq>0.0)c=mix(c,dp,dq);}else if(uSc.x>2.5&&uSc.x<3.5)c=dusks(c,az,up)*(1.0-0.10*refl);",
"  if(uC.y>0.5&&uSkp.x>0.5)c=overcast(c,w);",''')
rep('''"  if(uC.y<0.5&&uCx.y>0.5&&(refl>0.5||uCx.x<0.5)){vec4 k=cloudz(w,refl<0.5?clW(v*2.0-1.0):1.0);c=c*(1.0-k.a)+k.rgb;}",''',
    '''"  if(uC.y<0.5&&uSkp.x>0.5&&uCx.y>0.5&&uVe.x<0.5)c=overcast(nightPhoto(c,w,az,up),w);",
"  if(uC.y<0.5&&uCx.y>0.5&&(refl>0.5||uCx.x<0.5)){vec4 k=cloudz(w,refl<0.5?clW(v*2.0-1.0):1.0);c=c*(1.0-k.a)+k.rgb;}",''')

# the stars, the moon and the falling stars: hidden behind a cloud of the photograph (by Night; the sprites are not drawn by Day)
rep('''"uniform mat3 uV;uniform vec3 uCam;uniform vec2 uRes;uniform vec4 uA,uT,uW,uS0,uS1,uMn,uWx;",
"varying vec4 vC,vU;",''',
    '''"uniform mat3 uV;uniform vec3 uCam;uniform vec2 uRes;uniform vec4 uA,uT,uW,uS0,uS1,uMn,uWx;",
"varying vec4 vC,vU;",
/* 5.2: where in the real sky's photograph a star stands (vK.z: whether it is one of the sky's own lights) */
"uniform vec4 uSkp;varying vec3 vK;",
"vec3 skyAt(vec3 d){d=normalize(d);float up=asin(clamp(d.y,0.0,1.0));return vec3(fract((atan(d.x,-d.z)+uSkp.y)/6.2831853+0.5),clamp(1.0-up/uSkp.z,0.001,0.999),up);}",''')
rep('''"  vC=col;vU=vec4(cr,k,w);",''',
    '''"  vK=vec3(0.0);if(uSkp.x>0.5){if(k<1.5||k>5.5)vK=vec3(skyAt(k>5.5?uMn.xyz:aP.xyz).xy,1.0);else if(k>4.5&&k<5.5)vK=vec3(skyAt(mix(uS1.xyz,uS0.xyz,cr.x*0.5+0.5)).xy,1.0);}",
"  vC=col;vU=vec4(cr,k,w);",''')
rep('''"varying vec4 vC,vU;uniform sampler2D tN;uniform vec4 uL;",''',
    '''"varying vec4 vC,vU;uniform sampler2D tN;uniform vec4 uL;",
"uniform sampler2D tC;uniform vec4 uSkp;varying vec3 vK;",
"float skyCs(vec3 p,float up){float mx=max(p.r,max(p.g,p.b)),mn=min(p.r,min(p.g,p.b)),sat=(mx-mn)/max(mx,0.0001);float sk=max(0.28,%.3f-%.3f*exp(-degrees(up)/%.3f));return (1.0-smoothstep(0.30*sk,0.72*sk,sat))*smoothstep(0.05,0.20,mx);}",''' % (A, B, C))
rep('''"  gl_FragColor=vec4(vC.rgb*(a*vC.a),1.0);}"].join("\\n");''',
    '''"  if(vK.z>0.5){float up=(1.0-vK.y)*uSkp.z;a*=1.0-0.97*skyCs(pow(texture2D(tC,vK.xy).rgb,vec3(2.2)),up)*smoothstep(0.007,0.035,up);}",
"  gl_FragColor=vec4(vC.rgb*(a*vC.a),1.0);}"].join("\\n");''')

# the picture, its texture in the strip's own place, and its measures for each program
rep('''var CLD={m:null,src:"",img:null,ok:false,bad:false,tried:false};''',
    '''var CLD={m:null,src:"",img:null,ok:false,bad:false,tried:false};
/* 5.2: the real sky (block "qsc-sky-data"): the photograph round the whole horizon, and its measures; on: whether the scene has it as
   a picture (false if that failed, so that the old clouds show instead) */
var SKY={m:null,src:"",img:null,ok:false,bad:false,tried:false,on:false,fail:false},SKU=[0,0,1,1];
function skyMeta(){if(SKY.m||SKY.bad)return SKY.m;var el=document.getElementById("qsc-sky-data");if(!el)return null;
    /* (a page may make its screen before it has read the block: then it is looked for again later, never given up) */
    try{var D=JSON.parse(el.textContent);
    if(D&&D.img&&D.m&&D.m.el>0&&D.m.size)SKY.m=D.m,SKY.src=D.img;else SKY.bad=true;}catch(e){SKY.bad=true;}return SKY.m;}
function skyLoad(cb){if(SKY.ok||SKY.tried||SKY.bad||!skyMeta())return;SKY.tried=true;var im=new Image();
  im.onload=function(){SKY.img=im;SKY.ok=true;if(cb)cb();};im.onerror=function(){SKY.bad=true;};im.src=SKY.src;}
/* the photograph as a texture: made smaller first where the device cannot hold it whole */
function texSky(g,src){var mx=g.getParameter(g.MAX_TEXTURE_SIZE)||4096,w=src.width,h=src.height;
  if(w>mx){var cv=document.createElement("canvas");cv.width=mx;cv.height=Math.max(1,Math.round(h*mx/w));cv.getContext("2d").drawImage(src,0,0,cv.width,cv.height);src=cv;}
  var t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_ALIGNMENT,1);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);
  g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);try{g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);}catch(e){}
  g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,src);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);return t;}''')
rep('''function cloudState(T,dy,E,mw){var M=cloudMeta(),on=!!(M&&CLD.ok);if(M&&!CLD.ok)cloudLoad(function(){dirty=true;if(OV)OV.force=true;if(root&&!root.hidden&&(still||!run))once();});''',
    '''function cloudState(T,dy,E,mw){var M=cloudMeta(),on=!!(M&&CLD.ok);if(M&&!CLD.ok)cloudLoad(function(){dirty=true;if(OV)OV.force=true;if(root&&!root.hidden&&(still||!run))once();});
    if(skyMeta()&&!SKY.ok)skyLoad(function(){dirty=true;if(OV)OV.force=true;if(root&&!root.hidden&&(still||!run))once();});
    var sm=SKY.m,son=SKY.ok&&SKY.on;SKU[0]=son?1+(CFG.ds==="true"?0:(sm.soft!=null?+sm.soft:1)):0;SKU[1]=son?(sm.az0*DEG+(still?0:T*(sm.drift||0)))%TAU:0;SKU[2]=son?sm.el*DEG:1;SKU[3]=son?(sm.gain||1):1;''')
rep('''g.uniform4f(U.uCx,!ov&&o.sharp?1:0,o.on&&(!ov||o.sharp)?1:0,tx/pa,1);g.uniform4f(U.uWx,WX.o,WX.r,clock%1200,0);if(!o.on)return;''',
    '''g.uniform4f(U.uCx,!ov&&o.sharp?1:0,o.on&&(!ov||o.sharp)?1:0,tx/pa,1);g.uniform4f(U.uWx,WX.o,WX.r,clock%1200,0);g.uniform4f(U.uSkp,SKU[0],SKU[1],SKU[2],SKU[3]);if(!o.on)return;''')
rep('''if(CLS.on&&!TX.c)try{TX.c=texLum(gl,CLD.img);}catch(e){TX.c=null;}gl.activeTexture(gl.TEXTURE6);gl.bindTexture(gl.TEXTURE_2D,TX.c||TX.z);cloudU(gl,UM,false,cv.height);''',
    '''if(CLS.on&&!TX.c)try{TX.c=texLum(gl,CLD.img);}catch(e){TX.c=null;}if(SKY.ok&&!TX.p&&!SKY.fail)try{TX.p=texSky(gl,SKY.img);}catch(e){TX.p=null;SKY.fail=true;}
      if(SKY.on!==!!TX.p){SKY.on=!!TX.p;dirty=true;if(OV)OV.force=true;}gl.activeTexture(gl.TEXTURE6);gl.bindTexture(gl.TEXTURE_2D,TX.p||TX.c||TX.z);cloudU(gl,UM,false,cv.height);''')
# the Day sky, her choice in the panel's Sky part (her words, 29 December 2026: "I want both options built in as choices for me to choose
# from at my leisure"): the app's own sky colours (the first, as she chose first) or the photograph's true colours; kept as the panel's
# other choices are, and the same for every place
rep('''weatherL:"Weather",fair:"Fair",showers:"Showers",rain:"Rain",''',
    '''weatherL:"Weather",fair:"Fair",showers:"Showers",rain:"Rain",skyDayL:"Day sky",skyApp:"App colours",skyTrue:"True colours",''')
rep('''wx:o.wx==="showers"||o.wx==="rain"?o.wx:"fair",bd:''', '''wx:o.wx==="showers"||o.wx==="rain"?o.wx:"fair",ds:o.ds==="true"?"true":"app",bd:''')
rep('''s4.appendChild(segRow(WORDS.weatherL||"Weather",[["fair",WORDS.fair||"Fair"],["showers",WORDS.showers||"Showers"],["rain",WORDS.rain||"Rain"]],"wx"));''',
    '''s4.appendChild(segRow(WORDS.weatherL||"Weather",[["fair",WORDS.fair||"Fair"],["showers",WORDS.showers||"Showers"],["rain",WORDS.rain||"Rain"]],"wx"));
    s4.appendChild(segRow(WORDS.skyDayL||"Day sky",[["app",WORDS.skyApp||"App colours"],["true",WORDS.skyTrue||"True colours"]],"ds"));''')
rep('''wx:CF.wx};}''', '''wx:CF.wx,ds:CF.ds};}''')
rep('''CFG.wx=o.wx==="showers"||o.wx==="rain"?o.wx:"fair";''', '''CFG.wx=o.wx==="showers"||o.wx==="rain"?o.wx:"fair";CFG.ds=o.ds==="true"?"true":"app";''')
# the uniforms each program reads
rep('''"tC","uCs","uCw","uCo","uCm","uCx","uCp","cCa","cCb","cCh","uWx"]''', '''"tC","uCs","uCw","uCo","uCm","uCx","uCp","cCa","cCb","cCh","uWx","uSkp"]''')
rep('''"cCa","cCb","cCh","uW","uWx","uSc","uSm","uDk"]''', '''"cCa","cCb","cCh","uW","uWx","uSc","uSm","uDk","uSkp"]''')
rep('''US={};["uV","uCam","uRes","uA","uT","uW","uS0","uS1","uMn","tN","uL","uWx"]''', '''US={};["uV","uCam","uRes","uA","uT","uW","uS0","uS1","uMn","tN","uL","uWx","tC","uSkp"]''')
rep('''TX.c=null;TX.d=null;\n    gl.useProgram(PS);gl.uniform1i(US.tN,0);''', '''TX.c=null;TX.d=null;TX.p=null;SKY.on=false;SKY.fail=false;\n    gl.useProgram(PS);gl.uniform1i(US.tN,0);gl.uniform1i(US.tC,6);''')
rep('''if(nIdx&&!dy){gl.useProgram(PS);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);''',
    '''if(nIdx&&!dy){gl.useProgram(PS);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.uniform4f(US.uSkp,SKU[0],SKU[1],SKU[2],SKU[3]);''')
# the photograph's block, before the clouds' own
blk = json.dumps({"img": "data:image/webp;base64," + base64.b64encode(open(img, "rb").read()).decode("ascii"), "m": M}, separators=(",", ":"))
if "</" in blk:
    sys.exit("the sky's block would close itself")
# (before the clouds' own block; a page that strips its comments carries it without the comment before it)
rep('''<script type="application/json" id="qsc-clouds-data">''',
    '''<script type="application/json" id="qsc-sky-data">%s</script>
<script type="application/json" id="qsc-clouds-data">''' % blk)
open(p, "w", encoding="utf-8").write(s)
print("the real sky:", p)
