"""pool_cities.py IN_pool.js OUT_pool.js : each head its own city (3.85, in preparation)."""
import sys
src, out = sys.argv[1:3]
s = open(src, encoding='utf8').read()


def rep(a, b, n=1):
    global s
    if s.count(a) != n:
        sys.exit('pool_cities.py: found %d times, not %d: %r' % (s.count(a), n, a[:140]))
    s = s.replace(a, b)


# ---- the shader: the haze over the town behind the words (uVl: from, to, strength, how far down)
rep('uniform sampler2D uProf,uMedT,uCY,uCC,uCA,uCD;uniform vec4 uCB,uCX,uCZ;uniform vec3 uCT;"',
    'uniform sampler2D uProf,uMedT,uCY,uCC,uCA,uCD;uniform vec4 uCB,uCX,uCZ,uVl;uniform vec3 uCT;"')
rep('''    "vec4 cityAt(float el,float d){vec2 uv=cityUV(d,el);''', '''    /* 3.85: behind a page's words the whole picture stands in a light haze (by night, in the night's own dark, the lit walls' light held down),
       so that each word reads wherever the city has been dragged; none while the city is looked at (uVl.z is then 0) */
    "float veil(){if(uVl.z<=0.0)return 0.0;vec2 p=vec2(v.x*uRes.x,(1.0-v.y)*uRes.y);float m=1.0;for(int i=0;i<4;i++){vec4 b=uVb[i];if(b.z<=b.x)continue;",
    "  vec2 d=max(max(b.xy-p,p-b.zw),vec2(0.0));float k=1.0-smoothstep(0.0,1.0,length(d/vec2(uVl.x,uVl.y)));m*=1.0-k;}return uVl.z*(1.0-m);}",
    "vec4 cityAt(float el,float d){vec2 uv=cityUV(d,el);''')
rep('"  col=noPurple(tm(col));gl_FragColor=vec4(col,1.0);}"', '''"  float vl=veil();if(vl>0.0){if(uN>0.5)col=mix(col/(1.0+1.9*vl*dot(col,vec3(0.2126,0.7152,0.0722))),cSkyB*1.35,0.34*vl);else col=mix(col,vec3(1.72,1.86,2.06),0.36*vl);}",
    "  col=noPurple(tm(col));gl_FragColor=vec4(col,1.0);}"''')

# ---- the northern lights over a free city: their rose edges in pale mint (over a deep blue sky rose reads as mauve, and Phaistos has no purple)
rep('c=mix(c,vec3(1.0,0.56,0.62),smoothstep(0.11,0.26,dy)*0.45);c=mix(vec3(1.0,0.52,0.60),c,smoothstep(0.0,0.014,dy));col+=c*a;}"',
    'vec3 eg=uCZ.w>0.5?vec3(0.46,1.0,0.80):vec3(1.0,0.54,0.61);c=mix(c,eg,smoothstep(0.11,0.26,dy)*0.45);c=mix(eg,c,smoothstep(0.0,0.014,dy));col+=c*a;}"')

# ---- the mirror of a free city: walked out to from the nearest water, then softened up and down as ripples soften it
rep("""    "vec3 sky(vec3 w){float up=w.y;""", """    /* 3.85: the mirror, found by walking out along the water's ray from the nearest things to the farthest, until the picture there is as near
       as the ray has come (a thing far nearer only stands before it: the ray goes on behind it); then five looks, one above another, wider
       toward the eye, as the ripples of still water draw a mirror out */
    "vec4 cityMir(vec3 r){float d=cityD(atan(r.x,-r.z));if(abs(d)>uCB.x)return vec4(0.0);float T=max(r.y,0.0)/max(length(r.xz),0.0001);",
    "  float u0=d/(2.0*uCB.x)+0.5,q=uCX.z,dq=uCX.z/20.0,hit=-1.0,cd=cos(d);",
    "  for(int i=0;i<20;i++){float vv=(uCB.z-atan(T-2.0*q))/(uCB.z-uCB.y);if(vv<0.0)break;if(vv<0.999){vec2 uv=vec2(u0,vv);float n=texture2D(uCD,uv).r*uCX.z;",
    "    if(texture2D(uCA,uv).r>0.5&&n>=q&&n-q<0.22*q+1.6*dq){hit=q;break;}}q-=dq;}",
    "  if(hit<0.0)return vec4(0.0);float lo=hit,hi=hit+dq;",
    "  for(int i=0;i<4;i++){float m=(lo+hi)*0.5,vv=(uCB.z-atan(T-2.0*m))/(uCB.z-uCB.y);vec2 uv=vec2(u0,min(vv,0.999));float n=texture2D(uCD,uv).r*uCX.z;if(vv<0.999&&texture2D(uCA,uv).r>0.5&&n>=m)lo=m;else hi=m;}",
    "  float e=atan(T-2.0*lo),b=0.0016+0.020*T;return cityAt(e,d)*0.30+(cityAt(e+b,d)+cityAt(e-b,d))*0.22+(cityAt(e+2.1*b,d)+cityAt(e-2.1*b,d))*0.13;}",
    /* 3.85: real clouds behind a free city: the Quiet Screen's own photographed sky (a fair day's cumulus, by Poly Haven, CC0; the page already
       carries it), on a level sheet two kilometres up, drifting, each thinning away from its edges while the next builds from its core */
    "vec4 clTap(vec2 X,out vec2 sp){vec3 d=normalize(vec3(X.x,2000.0,X.y));float az=atan(d.x,-d.z),u=(az-uCs.x)/uCs.y;sp=vec2(az,asin(d.y));if(u<=0.0||u>=1.0)return vec4(0.0);",
    "  float e=asin(d.y),g=clamp((e-uCs.z)/uCs.w,0.0,1.0),r=clamp(1.0-pow(g,uKl.z),0.002,0.998)*0.5;",
    "  float t=min(pow(texture2D(uCl,vec2(u,r)).r,2.2),0.995),tp=uCs.z+uCs.w;",
    "  float a0=texture2D(uCl,vec2(u,0.5+r)).r*smoothstep(0.0,0.05,u)*smoothstep(1.0,0.95,u)*smoothstep(0.012,0.030,e)*smoothstep(tp,tp-0.06,e),a=a0;",
    "  if(a>0.003){float nf=vn2(vec2(az,e*1.25)*120.0)*0.50+vn2(vec2(az,e*1.25)*290.0+7.0)*0.32+vn2(vec2(az,e*1.25)*700.0+3.0)*0.18,e4=4.0*a*(1.0-a)*smoothstep(0.035,0.14,e),fw=0.34,ad=a+(nf-0.5)*0.34*e4;a=mix(a,smoothstep(0.34-fw,0.34+fw,ad)*(0.84+0.16*smoothstep(0.35,0.90,a)),0.75);}",
    "  return vec4(vec3(t/(1.0-t)/max(a0,0.05)),a);}",
    "vec4 cloudsAt(vec3 w){if(w.y<0.004)return vec4(0.0);vec2 X=w.xz/w.y*2000.0;float az=atan(w.x,-w.z),q=vn2(vec2(az*1.3+0.7,asin(w.y)*1.3+2.1));",
    "  float f=fract(uCw.w+q*0.35),wn=smoothstep(0.72,1.0,f);vec2 Wd=uCw.xy*uCw.z;vec3 S=vec3(0.0);float A=0.0;",
    "  for(int i=0;i<2;i++){float wt=i==0?1.0-wn:wn;if(wt<0.003)continue;vec2 Xi=X-Wd*(i==0?f:f-1.0),sp;vec4 k=clTap(Xi,sp);float a=min(1.0,k.a*uKl.y);if(a<0.003)continue;",
    "    float th=(1.0-wt)*1.10-0.10+(vn2(sp*38.0+3.0)-0.5)*0.36*wt*(1.0-wt),a2=a*smoothstep(th,th+0.16,a);S+=k.rgb*a2*(1.0-A);A+=a2*(1.0-A);}",
    "  vec3 L=S/max(A,0.003);float s=clamp((log2(max(dot(L,vec3(0.2126,0.7152,0.0722)),0.0001))+1.62)/1.40,0.0,1.0);",
    "  vec3 lit=uN>0.5?cCloudB*0.85:cCloudB*1.72,shd=uN>0.5?mix(cCloudA,cSkyB,0.35):mix(cCloudA*0.66,cSkyB,0.34),col=mix(shd,lit,s);",
    "  if(uN>0.5){float dm=acos(clamp(dot(w,uMoon),-1.0,1.0));col+=cGlow*(1.0-smoothstep(0.30,0.95,A))*exp(-dm*3.2)*0.8;}",
    "  col=mix(col,skyBase(w.y),exp(-w.y*14.0)*0.62);return vec4(col*A,A);}",
    "vec3 sky(vec3 w){float up=w.y;""")
rep('uniform vec4 uCB,uCX,uCZ,uVl;uniform vec3 uCT;"', 'uniform vec4 uCB,uCX,uCZ,uVl,uVb[4],uCs,uCw,uKl;uniform vec3 uCT;uniform sampler2D uCl;"')
rep("""    if(up>0.0){vec2 cp=w.xz/(up+0.10)*0.85+vec2(uT*0.006,0.0)""", """    if(uKl.x>0.5){vec4 k=cloudsAt(w);c=c*(1.0-k.a)+k.rgb;}else if(up>0.0){vec2 cp=w.xz/(up+0.10)*0.85+vec2(uT*0.006,0.0)""")
# the stars keep their own size when the eye comes nearer, and their light is never cut by the edge of its cell
rep("""float d=length(f-o*0.7);float tw=""", """float d=length(f-o*(uCZ.w>0.5&&h>0.955?0.32:0.7))*(uCZ.w>0.5?max(uKl.w,1.0):1.0);float tw=""")
rep("""smoothstep(0.42,0.0,d)*0.16*tw;}""", """smoothstep(uCZ.w>0.5?0.34:0.42,0.0,d)*0.16*tw;}""")
# the young moon stays round wherever it stands in the picture (a phone's sky reaches high, where a flat picture draws things out)
rep("""float md=dot(w,uMoon);float disc=smoothstep(0.99983,0.99989,md);vec3 off=normalize(uMoon+vec3(0.0105,0.0048,0.0058));""", """float md=dot(w,uMoon),m1=md;vec3 off=normalize(uMoon+vec3(0.0105,0.0048,0.0058));float m2=dot(w,off);if(uCZ.w>0.5){vec3 dl=w/max(dot(w,uF),0.05)-uMoon/max(dot(uMoon,uF),0.05),d2=dl-uR*0.0105-uU*0.0048;m1=1.0-0.5*dot(dl,dl);m2=1.0-0.5*dot(d2,d2);}float disc=smoothstep(0.99983,0.99989,m1);""")
rep("""float shd=smoothstep(0.99984,0.99990,dot(w,off));""", """float shd=smoothstep(0.99984,0.99990,m2);""")
rep("""  if(uN>0.5&&up>0.0){vec2 cp=w.xz/(up+0.10)*0.85+vec2(uT*0.005,0.0);""", """  if(uN>0.5&&uKl.x>0.5){vec4 k=cloudsAt(w);c=c*(1.0-k.a)+k.rgb;}else if(uN>0.5&&up>0.0){vec2 cp=w.xz/(up+0.10)*0.85+vec2(uT*0.005,0.0);""")
rep("""vec4 RC=cityRefl(reflect(rd,normalize(vec3(wn.x*0.15,1.0,wn.z*0.15))));""", """vec4 RC=uCZ.w>0.5?cityMir(reflect(rd,normalize(vec3(wn.x*0.05,1.0,wn.z*0.11)))):cityRefl(reflect(rd,normalize(vec3(wn.x*0.15,1.0,wn.z*0.15))));""")

# ---- drawing: the haze's uniform; a finer picture while a city is looked at
rep('''        gl.uniform4f(u("uCZ"), C.shore, night && C.meteors ? 1 : 0, night && C.glow ? 1 : 0, 0); gl.uniform3fv(u("uCT"), tn);''',
    '''        gl.uniform4f(u("uCZ"), C.shore, night && C.meteors ? 1 : 0, night && C.glow ? 1 : 0, C.mir ? 1 : 0); gl.uniform3fv(u("uCT"), tn);
        var K = C.clouds && CLOUD; gl.uniform4f(u("uKl"), K ? 1 : 0, night ? 0.85 : 1.0, K ? K.m.pow : 1, CAM.z || 1);
        if (K) { var ma = K.m, sm = t * 9 / 5000; gl.uniform4f(u("uCs"), ma.az[0] * Math.PI / 180, (ma.az[1] - ma.az[0]) * Math.PI / 180, ma.el[1] * Math.PI / 180, (ma.el[0] - ma.el[1]) * Math.PI / 180); gl.uniform4f(u("uCw"), 0.944, 0.330, 5000, sm - Math.floor(sm)); }
        var vl = C.veil || { f: [1, 1], k: 0, b: ZB }; gl.uniform4f(u("uVl"), vl.f[0], vl.f[1], vl.k, 0); gl.uniform4fv(u("uVb[0]"), vl.b);''')
rep('''gl.uniform4f(u("uCX"), 0, 1, 1, 1); gl.uniform4f(u("uCZ"), 0, 0, 0, 0); }''', '''gl.uniform4f(u("uCX"), 0, 1, 1, 1); gl.uniform4f(u("uCZ"), 0, 0, 0, 0); gl.uniform4f(u("uKl"), 0, 0, 1, 0); }''')
rep('''    var texC = [tex(2), tex(3), tex(4), tex(5)], CITY = null;''', '''    var texC = [tex(2), tex(3), tex(4), tex(5)], CITY = null, CLOUD = null, texK = tex(6); gl.uniform1i(u("uCl"), 6);
    function setClouds(img, m) { gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, texK); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, gl.LUMINANCE, gl.UNSIGNED_BYTE, img); } catch (e) { return false; } var ok = !gl.getError(); CLOUD = ok ? { m: m } : null; return ok; }''')
rep('''      city: function (c) { CITY = c || null; },''', '''      city: function (c) { CITY = c || null; }, clouds: setClouds, hasClouds: function () { return !!CLOUD; },''')
rep('''    var W0 = 0, H0 = 0, BUDGET = opts.budget || 900000;''', '''    var W0 = 0, H0 = 0, BUDGET = opts.budget || 900000, RATIO = opts.ratio || 1.25, ZB = new Float32Array(16), ONE = new Uint8Array(4);''')
rep('''      var d = Math.min(opts.ratio || 1.25, Math.sqrt(BUDGET / (w * h))) * (opts.q || 1);''', '''      var d = Math.min(RATIO, Math.sqrt(BUDGET / (w * h))) * (opts.q || 1);''')
rep('''      draw: draw, resize: resize, setShore: setShore, setMedal: setMedal,''', '''      draw: draw, resize: resize, setShore: setShore, setMedal: setMedal,
      /* 3.85: how fine the picture is: as every head's at rest; finer while a city is looked at closely */
      fine: function (ratio, budget) { RATIO = ratio || opts.ratio || 1.25; BUDGET = budget || opts.budget || 900000; },
      most: function () { try { return gl.getParameter(gl.MAX_TEXTURE_SIZE) || 4096; } catch (e) { return 4096; } },
      /* 3.85 (heat): one picture, and what it cost the graphics chip: thousandths of a second for a million points. One point is read back before and
         after, so the chip has finished what it had, then this picture */
      timed: function (t) { var n = function () { return W.performance && performance.now ? performance.now() : Date.now(); }; gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, ONE); var a = n(); draw(t); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, ONE); return (n() - a) / Math.max(0.05, cv.width * cv.height / 1e6); },''')
# a picture wider than the graphics chip takes is made smaller before it is given
rep('''      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, gl.LUMINANCE, gl.UNSIGNED_BYTE, img); } catch (e) { return false; }''',
    '''      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      var most = gl.getParameter(gl.MAX_TEXTURE_SIZE) || 4096, iw = img.naturalWidth || img.width;
      if (iw > most) { var sc = D.createElement("canvas"); sc.width = most; sc.height = Math.max(1, Math.round((img.naturalHeight || img.height) * most / iw)); sc.getContext("2d").drawImage(img, 0, 0, sc.width, sc.height); img = sc; }
      try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, gl.LUMINANCE, gl.UNSIGNED_BYTE, img); } catch (e) { return false; }''')

# ---- the cities, one for each head
rep('''  var CIMG = null, D2R = Math.PI / 180, TLIM = 1.05;
  function cityImgs() {
    if (CIMG) return CIMG; var C = W.PHX_CITY; if (!C || !C.planes || !C.meta) return null;
    CIMG = { n: 0, all: 0, bad: 0, im: {} };
    Object.keys(C.planes).forEach(function (k) { var im = new Image(); CIMG.all++; im.onload = function () { CIMG.n++; }; im.onerror = function () { CIMG.bad = 1; }; im.src = C.planes[k]; CIMG.im[k] = im; });
    return CIMG;
  }''', '''  var CIMG = {}, D2R = Math.PI / 180, TLIM = 1.05;
  /* 3.85: each head its own city (W.PHX_CITIES, by the head's kind: its settings, its places, its planes); Home keeps Babylon (W.PHX_CITY) */
  function cityOf(kind) { return (W.PHX_CITIES && W.PHX_CITIES[kind]) || (kind === "hearth" ? W.PHX_CITY : null); }
  function cityImgs(kind) {
    if (CIMG[kind]) return CIMG[kind]; var C = cityOf(kind); if (!C || !C.planes || !C.meta) return null;
    var o = CIMG[kind] = { n: 0, all: 0, bad: 0, im: {} };
    Object.keys(C.planes).forEach(function (k) { var im = new Image(); o.all++; im.onload = function () { o.n++; }; im.onerror = function () { o.bad = 1; }; im.src = C.planes[k]; o.im[k] = im; });
    return o;
  }
  /* 3.85 (heat): the governor of the heads' cities. What one picture costs is measured (the second and the third picture, then one every twenty
     seconds), and the cities keep to about a quarter of the chip's time at most: a slower chip gets a slightly coarser picture, then fewer pictures a
     second; a computer without a graphics chip, or far too busy, holds one fine still picture, drawn again only when something changes or the eye
     moves. Without it, a slow computer spent all its time on the picture behind the words, and the page's own entrance waited for a turn that
     never came: the page stayed empty. */
  var GOV = { c: 0, n: 0, at: 0 };
  function pace(mv, near, big) {
    var top = big ? 2000000 : near ? 1600000 : 1250000, b = top, gap = 41, hold = false, c = GOV.c;
    if (GOV.best && !mv) hold = true;   /* the maker of the still pictures asks for the finest one */
    else if (c && mv) b = Math.max(260000, Math.min(top, 15 / c * 1e6));
    else if (c) { b = Math.min(top, 10.3 / c * 1e6); if (b < 550000) { b = 550000; gap = Math.max(41, c * 0.55 / 0.25); if (gap > 450) { hold = true; b = Math.min(top, Math.max(550000, 350 / c * 1e6)); } } }
    b = top * Math.pow(0.82, Math.round(Math.log(b / top) / Math.log(0.82)));   /* in steps, so that its fineness does not waver */
    return { ratio: near || big ? Math.min(2, Math.max(1.25, W.devicePixelRatio || 1)) : 1.6, budget: b, gap: mv ? 0 : gap, hold: hold, wait: mv && c * b / 1e6 > 24, k: Math.round(b / 1000) + (near ? "n" : "f") };
  }
  /* the Quiet Screen's photographed clouds, which the page already carries (thoughts/quiet_v3/clouds) */
  var CLP = null;
  function cloudPic() {
    if (CLP) return CLP; CLP = { ok: false }; try { var el = D.getElementById("qsc-clouds-data"), o = el ? JSON.parse(el.textContent) : null; if (!o) { var f = W.IngQuietClouds; o = f ? f() : null; }
      if (o && o.a && o.m) { var im = new Image(); CLP.m = o.m; CLP.im = im; im.onload = function () { CLP.ok = true; }; im.src = o.a; } } catch (e) {} return CLP;
  }
  function say(o) { if (!o || typeof o === "string") return o || ""; var c = "en"; try { c = (W.IngLang && W.IngLang.lang && W.IngLang.lang()) || "en"; } catch (e) {} return o[c] || o.en || ""; }''')
rep('''  function head(host, kind) {
    if (!host || !W.PHX_HEIGHTS) return null;''', '''  function head(host, kind, stage) {
    if (!host || !W.PHX_HEIGHTS) return null;''')
rep('''    var CITYON = false, cup = { gen: -1, look: "" }, TURN = { a: 0, to: 0, at: 0, t3: null, drag: null };''',
    '''    var CITYON = false, cup = { gen: -1, look: "" }, TURN = { a: 0, to: 0, at: 0, t3: null, drag: null };
    /* 3.85: a head whose city is looked at freely (every head but Home, whose eye walks round its tripod): VW holds where the eye looks, in
       radians to the right of the city's own middle and up from the water's line, how near it has come (1: at rest), and where it is going */
    var CT = cityOf(kind), FREE = kind !== "hearth" && !!CT, BASE = null, UI = null, LINE = 0, CN = CT && CT.meta.centre || 0;
    var VW = { a: 0, e: 0, z: 1, ta: 0, te: 0, tz: 1, on: 0, place: null, drag: null, pts: {}, pinch: null, moved: 0 };
    if (stage && stage.from) { VW.from = stage.from.at; VW.e = VW.te = stage.from.e; VW.z = VW.tz = Math.max(1, stage.from.z * 0.9); }''')
# the layout of a free head
rep('''        CAM = finish({ p: CP, f: F, r: R, u: U, s: 2 * Math.tan(31 * Math.PI / 360) / h, cx: cx, cy: h / 2 - h * 0.06, ws: 1 }, w, h, V, night());
        var rr = rayAt(CAM, cx, cy), M = add(CAM.p, rr, 4.4 / dot(rr, CAM.f)); foot = [M[0], M[2]]; CAM.medFoot = [M[0], 0, M[2]];''',
    '''        if (FREE && CITYON) {
          LINE = UI && UI.line ? UI.line() : 0;   /* a phone's own strip for the city */
          CN = (CT.meta.centre || 0) - Math.atan((clear(w, h) - w / 2) * restScale(w, h)) / D2R;
          if (VW.from != null) { VW.a = VW.ta = (VW.from - CN) * D2R; VW.from = null; }
          BASE = eye(w, h, 0, 0, 1); BASE.az0 = (V.head + CN) * D2R;
          var mr0 = rayAt(BASE, w * (LINE ? 0.9 : 0.58), h * (LINE ? 0.05 : 0.065)); BASE.moon = mr0;
          if (night()) BASE.light = nrm([mr0[0], Math.max(0.10, mr0[1]), mr0[2]]);
          else { var sn2 = CT.meta.sun || [120, 34], ph2 = sn2[0] * D2R, el2 = sn2[1] * D2R; BASE.light = nrm([-Math.cos(el2) * Math.sin(ph2), Math.sin(el2), -Math.cos(el2) * Math.cos(ph2)]); }
          BASE.mw = nrm(crs(rayAt(BASE, w * 0.04, h * 0.42), rayAt(BASE, w * 0.96, -h * 0.25)));
          CAM = VW.a || VW.e || VW.z !== 1 ? eye(w, h, VW.a, VW.e, VW.z) : BASE;
          CAM.az0 = BASE.az0; CAM.moon = BASE.moon; CAM.light = BASE.light; CAM.mw = BASE.mw;
          var rb = rayAt(BASE, cx, cy), Mb = add(BASE.p, rb, 4.4 / dot(rb, BASE.f)); BASE.medFoot = [Mb[0], 0, Mb[2]];
          var rf = rayAt(CAM, cx, h * 0.86); if (rf[1] < -0.02) { var tf = CAM.p[1] / -rf[1]; foot = [CAM.p[0] + rf[0] * tf, CAM.p[2] + rf[2] * tf]; }
          CAM.medFoot = BASE.medFoot;
        } else {
        CAM = finish({ p: CP, f: F, r: R, u: U, s: 2 * Math.tan(31 * Math.PI / 360) / h, cx: cx, cy: h / 2 - h * 0.06, ws: 1 }, w, h, V, night());
        var rr = rayAt(CAM, cx, cy), M = add(CAM.p, rr, 4.4 / dot(rr, CAM.f)); foot = [M[0], M[2]]; CAM.medFoot = [M[0], 0, M[2]];
        }''')
rep('''    var lastT = 0, lastTs = Date.now();
    function tnow()''', '''    /* 3.85: the free eye over the water: looking a radians to the right of the city's middle and e up, z times nearer than at rest. At rest the
       water's line stands a little above the card's middle, as Home's; as the eye comes nearer it goes to where it looks */
    function restScale(w, h) { return Math.max(2 * Math.tan((stage ? 30 : 26.5) * Math.PI / 360) / h, 0.62 / w); }
    function eye(w, h, a, e, z) {
      var k = Math.max(0, Math.min(1, (z - 1) / 0.6)); k = k * k * (3 - 2 * k);
      var ca = Math.cos(a), sa = Math.sin(a), ce = Math.cos(e), se = Math.sin(e), f = [sa * ce, se, -ca * ce], r = [ca, 0, sa];
      return { p: [0.12, 1.12, 5.7], f: f, r: r, u: crs(r, f), s: restScale(w, h) / z, cx: w / 2, cy: (LINE || h * (stage ? 0.60 : 0.43)) * (1 - k) + h * 0.52 * k, ws: 1, z: z };
    }
    /* how far the eye may look along and up: never past the picture's own ends */
    function bounds(z) {
      var sz = SH.P ? SH.P.size() : [1000, 440], hw = Math.atan(sz[0] / 2 * restScale(sz[0], sz[1]) / z), M = CT.meta, c = CN * D2R, L = M.lon * D2R - 0.05;
      return { lo: Math.min(0, -L + hw - c), hi: Math.max(0, L - hw - c), dn: M.latMin * D2R * 0.7, up: M.latMax * D2R * 0.95 };
    }
    function aim(a, e, z) {
      z = Math.max(1, Math.min(stage ? 5 : 4.2, z)); var b = bounds(z), k = Math.max(0, Math.min(1, (z - 1) / 0.35));
      VW.tz = z; VW.ta = Math.max(b.lo, Math.min(b.hi, a)); VW.te = Math.max(b.dn, Math.min(b.up, e)) * k; dirty = true; lastIn = Date.now(); run();
    }
    /* come nearer (or go back) about the point of the card under the pointer, which stays under it */
    function nearer(k, px, py) {
      if (!CAM || !CITYON) return; var sz = SH.P ? SH.P.size() : null; if (!sz) return;
      var z = Math.max(1, Math.min(stage ? 5 : 4.2, VW.tz * k)), w = sz[0], h = sz[1];
      if (px == null) { px = w / 2; py = h * 0.45; }
      var c0 = eye(w, h, VW.ta, VW.te, VW.tz), q = rayAt(c0, px, py), a0 = Math.atan2(q[0], -q[2]), e0 = Math.asin(q[1]);
      var c1 = eye(w, h, VW.ta, VW.te, z), q1 = rayAt(c1, px, py), a1 = Math.atan2(q1[0], -q1[2]), e1 = Math.asin(q1[1]);
      if (VW.place && z < VW.tz) place(null);
      aim(VW.ta + a0 - a1, VW.te + e0 - e1, z);
    }
    function whole() { place(null); aim(0, 0, 1); }
    /* the place under a point of the card: its box holds the point, the nearest to its middle first */
    function placeAt(px, py) {
      if (!CAM || !CITYON || !CT.meta.places) return null; var q = rayAt(CAM, px, py), a = Math.atan2(q[0], -q[2]) / D2R + CN, e = Math.asin(q[1]) / D2R, best = null, bd = 1.02;
      CT.meta.places.forEach(function (p) { var d = Math.max(Math.abs(a - p.az) / p.w, Math.abs(e - p.el) / p.h); if (d < bd) { bd = d; best = p; } }); return best;
    }
    function place(p) { VW.place = p || null; if (UI) UI.show(p); }
    function goTo(p) {
      if (!p || !SH.P) return; var sz = SH.P.size(), s = restScale(sz[0], sz[1]), z = 0.60 * Math.min(sz[0] * s / (2 * p.w * D2R), sz[1] * s / (2 * p.h * D2R));
      place(p); aim((p.az - CN) * D2R, p.el * D2R, Math.max(1.3, Math.min(3.6, z)));
    }
    /* the eye on its way: drawn at the screen's own pace until it arrives, then left to the heads' own clock */
    var qr = 0;
    function moving() { return Math.abs(VW.ta - VW.a) > 0.0002 || Math.abs(VW.te - VW.e) > 0.0002 || Math.abs(VW.tz - VW.z) > 0.001; }
    function run() { if (qr || !FREE) return; qr = W.requestAnimationFrame(function () { qr = 0; try { draw(tnow()); } catch (e) {} if (moving() || Date.now() < (VW.wet || 0)) run(); }); }
    function step(still) {
      if (!FREE) return; var now = Date.now(), dt = Math.min(0.1, (now - (VW.ts || now)) / 1000); VW.ts = now;
      var k = still ? 1 : 1 - Math.exp(-dt * (VW.drag || VW.pinch ? 26 : 5.2)), was = VW.on;
      ["a", "e", "z"].forEach(function (n) { var t = VW["t" + n], d = t - VW[n]; if (d) { VW[n] = still || Math.abs(d) < (n === "z" ? 0.001 : 0.0002) ? t : VW[n] + d * k; dirty = true; } });
      var on = stage || VW.tz > 1.06 ? 1 : 0; VW.on = still ? on : VW.on + (on - VW.on) * Math.min(1, dt * 6); if (Math.abs(on - VW.on) < 0.004) VW.on = on; if (VW.on !== was) dirty = true;
      if (!stage) { var c = !!on; if (VW.cls !== c) { VW.cls = c; host.classList.toggle("phx-exploring", c); if (UI) UI.state(); } }
    }
    var lastT = 0, lastTs = Date.now();
    function tnow()''')
# the drag, the wheel, the pinch, the press, the keys
rep('''    host.addEventListener("pointerup", endTurn, true); host.addEventListener("pointercancel", endTurn, true);''',
    '''    host.addEventListener("pointerup", endTurn, true); host.addEventListener("pointercancel", endTurn, true);
    if (FREE) freeHands();
    function at(e) { var r = host.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    function own(t) { return !t || !t.closest || !!t.closest("button,a,input,textarea,select,label,summary,[contenteditable],[role=textbox],[role=button],.phx-cv-keys,.phx-cv-plate,.phx-cv-list,.tr-now,.phx-paper"); }
    function freeHands() {
      host.addEventListener("pointerdown", function (e) {
        if (!CITYON || own(e.target) || (e.pointerType === "mouse" && e.button !== 0)) return;
        VW.pts[e.pointerId] = [e.clientX, e.clientY]; var ids = Object.keys(VW.pts); lastIn = Date.now();
        if (ids.length === 2) { var a = VW.pts[ids[0]], b = VW.pts[ids[1]]; VW.drag = null; VW.pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]) || 1 }; }
        else VW.drag = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, on: false, t: Date.now() };
      });
      host.addEventListener("pointermove", function (e) {
        if (!CITYON) return;
        if (VW.pts[e.pointerId]) VW.pts[e.pointerId] = [e.clientX, e.clientY];
        if (VW.pinch) { var ids = Object.keys(VW.pts); if (ids.length < 2) return; var a = VW.pts[ids[0]], b = VW.pts[ids[1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, r = host.getBoundingClientRect();
          nearer(d / VW.pinch.d, (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top); VW.pinch.d = d; return; }
        var g = VW.drag;
        if (!g || e.pointerId !== g.id) { if (e.pointerType === "mouse" && !e.buttons && UI) UI.hover(own(e.target) ? null : placeAt.apply(null, at(e)), at(e)); return; }
        if (!g.on) { if (Math.hypot(e.clientX - g.x0, e.clientY - g.y0) < 6) return; if (e.pointerType !== "mouse" && VW.tz < 1.06 && !stage && Math.abs(e.clientX - g.x0) < Math.abs(e.clientY - g.y0)) { VW.drag = null; return; }
          g.on = true; g.x = e.clientX; g.y = e.clientY; try { host.setPointerCapture(g.id); } catch (x) {} host.classList.add("phx-turning"); if (UI) UI.hover(null); }
        var s = CAM ? CAM.s : 0.0012; aim(VW.ta - (e.clientX - g.x) * s, VW.te + (e.clientY - g.y) * s, VW.tz); g.x = e.clientX; g.y = e.clientY;
      });
      var end = function (e) {
        delete VW.pts[e.pointerId]; if (VW.pinch) { VW.pinch = null; VW.drag = null; return; }
        var g = VW.drag; if (!g || e.pointerId !== g.id) return; VW.drag = null; host.classList.remove("phx-turning"); try { host.releasePointerCapture(g.id); } catch (x) {}
        if (g.on || e.type !== "pointerup" || Date.now() - g.t > 700) return;
        /* a press: on a building, the eye goes to it and its name shows; on the water, a ring spreads from the finger */
        var q = at(e), p = placeAt(q[0], q[1]); if (p) { goTo(p); return; }
        var ry = CAM && rayAt(CAM, q[0], q[1]), P = mine(); if (ry && ry[1] < -0.03 && P) { var t = CAM.p[1] / -ry[1]; if (t < 26) { P.ring(CAM.p[0] + ry[0] * t, CAM.p[2] + ry[2] * t, 0.012, tnow()); VW.wet = Date.now() + 2600; run(); } }
      };
      host.addEventListener("pointerup", end); host.addEventListener("pointercancel", end);
      host.addEventListener("pointerleave", function () { if (UI) UI.hover(null); });
      host.addEventListener("dblclick", function (e) { if (own(e.target) || !CITYON) return; var q = at(e); if (!placeAt(q[0], q[1])) nearer(1.8, q[0], q[1]); });
      /* the wheel scrolls the page as everywhere, until the city is being looked at (or with a pinch on a trackpad, which comes as a wheel with Ctrl) */
      host.addEventListener("wheel", function (e) {
        if (!CITYON || (!stage && !e.ctrlKey && VW.tz < 1.06)) return; if (e.target && e.target.closest && e.target.closest(".phx-cv-list")) return;
        var q = at(e), d = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 240 : 1); if (!stage && !e.ctrlKey && d > 0 && VW.tz <= 1.06) return;
        e.preventDefault(); nearer(Math.exp(-Math.max(-160, Math.min(160, d)) * (e.ctrlKey ? 0.012 : 0.0022)), q[0], q[1]);
      }, { passive: false });
      var gs = 1; host.addEventListener("gesturestart", function (e) { if (CITYON) { e.preventDefault(); gs = 1; } });
      host.addEventListener("gesturechange", function (e) { if (!CITYON || VW.pinch) return; e.preventDefault(); var q = at(e); nearer(e.scale / gs, q[0], q[1]); gs = e.scale; });
      host.addEventListener("keydown", function (e) {
        if (!CITYON || !e.target || !e.target.closest || !e.target.closest(".phx-cv-keys,.phx-gold,.phx-cityview")) return; var k = e.key, st = 0.12 / VW.tz;
        if (k === "ArrowLeft") aim(VW.ta - st, VW.te, VW.tz); else if (k === "ArrowRight") aim(VW.ta + st, VW.te, VW.tz); else if (k === "ArrowUp" && VW.tz > 1.06) aim(VW.ta, VW.te + st * 0.5, VW.tz); else if (k === "ArrowDown" && VW.tz > 1.06) aim(VW.ta, VW.te - st * 0.5, VW.tz);
        else if (k === "+" || k === "=") nearer(1.35); else if (k === "-" || k === "_") nearer(1 / 1.35); else if (k === "Home" || (k === "Escape" && !stage && VW.tz > 1.06)) whole(); else return;
        e.preventDefault(); e.stopPropagation();
      });
    }''')
rep('''    function cityOn(P) {
      var ci = kind === "hearth" ? cityImgs() : null, ok = !!(ci && !ci.bad && ci.n === ci.all && ci.all > 0);
      if (ok !== CITYON) { CITYON = ok; dirty = true; try { host.classList.toggle("phx-city", ok); } catch (e) {} }''', '''    function cityOn(P) {
      var ci = CT ? cityImgs(kind) : null, ok = !!(ci && !ci.bad && ci.n === ci.all && ci.all > 0);
      if (ok !== CITYON) { CITYON = ok; dirty = true; try { host.classList.toggle("phx-city", ok); if (FREE) { host.classList.toggle("phx-free", ok); if (ok && !UI) UI = W.PhxCityUI ? W.PhxCityUI(host, api, CT, !!stage) : null; } } catch (e) {} }''')
rep('''      var M = W.PHX_CITY.meta, lk = night() ? "night" : "day";''', '''      var M = CT.meta, lk = night() ? "night" : "day";''')
rep('''        meteors: 1, glow: 1, tint: CTINT });''', '''        meteors: 1, glow: 1, tint: CTINT, veil: FREE ? veilNow() : null, mir: FREE, clouds: FREE });
      if (FREE && !P.hasClouds()) { var ck = cloudPic(); if (ck && ck.ok) { P.clouds(ck.im, ck.m); dirty = true; } }''')
rep('''    /* the city's planes on the canvas (once for each graphics context; the day's or the night's colours as the look changes) */''', '''    /* 3.85: the haze over the town behind the words: as wide as the words stand, none while the city is looked at */
    var VLK = null;
    function wordBoxes(all) {
      var r = host.getBoundingClientRect(), o = [];
      [".phx-eyebrow,.phx-title,.page-title", ".lede,.phx-lede", ".phx-hint,.rm-hint,.bx-hint,.rm-bar>p,.rm-bar>small", ".bx-count"].concat(all ? [".tr-keys,.rm-bar,.phx-pl-keys", ".tr-now", ".phx-pl-art"] : []).forEach(function (q) { var b = null;
        [].forEach.call(host.querySelectorAll(q), function (el) { if (!el.offsetParent) return; var c = el.getBoundingClientRect(); if (/lede|title|eyebrow|hint|count/.test(q)) { var t = D.createRange(); t.selectNodeContents(el); c = t.getBoundingClientRect(); } if (c.width < 2) return;
          b = b ? [Math.min(b[0], c.left), Math.min(b[1], c.top), Math.max(b[2], c.right), Math.max(b[3], c.bottom)] : [c.left, c.top, c.right, c.bottom]; });
        o.push(b ? [b[0] - r.left, b[1] - r.top, b[2] - r.left, b[3] - r.top] : null); });
      return o;
    }
    function four() { var f = new Float32Array(16); wordBoxes().slice(0, 4).forEach(function (b, i) { if (b) { f[i * 4] = b[0]; f[i * 4 + 1] = b[1]; f[i * 4 + 2] = b[2]; f[i * 4 + 3] = b[3]; } }); return f; }
    /* while a still picture is held: whether the words have moved since (a fold, a longer line, another language) */
    var SHF = 0;
    function shifted() { if (stage || VW.on || Date.now() - SHF < 1500) return false; SHF = Date.now(); if (!VLK) return true; var f = four(); for (var i = 0; i < 16; i++) if (Math.abs(f[i] - VLK.b[i]) > 2) { VLK = CLR = null; dirty = true; return true; } return false; }
    function veilNow() {
      /* 3.87: no haze behind the words, by Day or by Night. The owner's words (26 December 2026): "I do however hate the white or light
         greyish shading that is applied to the text area of the 3D header cards for Phaistos. I hate it and it makes the whole thing look
         cheap." The words keep their own soft shadow instead (cities.css) */
      return null;
      if (stage || VW.on >= 1) return null; var sz = SH.P ? SH.P.size() : [0, 0], key = sz.join("x") + night();
      if (!VLK || VLK.key !== key || Date.now() - VLK.at > 1500) VLK = { key: key, at: Date.now(), b: four() };
      return { f: [Math.max(70, sz[0] * 0.12), Math.max(46, sz[1] * 0.17)], k: 1 - VW.on, b: VLK.b };
    }
    /* the clear part of the card at the height the town stands: the widest run no word and no medallion covers; the city's main building
       stands in its middle at rest (CN: the bearing of the card's own middle, degrees to the right of the scene's north) */
    var CLR = null;
    function clear(w, h) { var k = w + "x" + h; if (!CLR || CLR.k !== k || (!VW.on && Date.now() - CLR.at > 1500)) CLR = { k: k, at: Date.now(), x: clearing(w, h) }; return CLR.x; }
    function clearing(w, h) {
      if (stage || LINE) return w * 0.5; var y0 = h * 0.10, y1 = h * 0.44, B = wordBoxes(true).filter(function (b) { return b && b[3] > y0 && b[1] < y1; }).map(function (b) { return [Math.max(0, b[0] - 14), Math.min(w, b[2] + 14)]; }).sort(function (a, b) { return a[0] - b[0]; });
      var x = 0, best = [0, 0]; B.concat([[w, w]]).forEach(function (b) { if (b[0] - x > best[1] - best[0]) best = [x, b[0]]; x = Math.max(x, b[1]); });
      return best[1] - best[0] > 130 ? (best[0] + best[1]) / 2 : w * 0.5;
    }
    /* the city's planes on the canvas (once for each graphics context; the day's or the night's colours as the look changes) */''')
rep('''      var r = host.getBoundingClientRect(), key = Math.round(r.width) + "x" + Math.round(r.height) + (T3 ? 1 : 0);
      if (kind === "hearth") cityOn(P);''', '''      var r = host.getBoundingClientRect(), key = Math.round(r.width) + "x" + Math.round(r.height) + (T3 ? 1 : 0);
      if (FREE) { step(st); var mv = moving() || !!VW.drag || !!VW.pinch || Date.now() < (VW.wet || 0), pc = pace(mv, VW.on > 0.5, !!stage); if (VW.pk !== pc.k) { VW.pk = pc.k; dirty = true; } P.fine(pc.ratio, pc.budget); key += pc.k; }
      else P.fine(0, 0);
      if (CT) cityOn(P);''')
rep('''      if (st && !dirty && drawnAt) return;''', '''      if (st && !dirty && drawnAt) return;
      if (FREE && CITYON && !st && drawnAt && !dirty && !mv) { if (pc.hold ? !shifted() : Date.now() - drawnAt < pc.gap - 8) return; }''')
rep('''P.draw(tt); drawnAt = Date.now(); dirty = false;''', '''
      if (FREE && CITYON && !st && drawnAt && !mv && (GOV.n < 2 || Date.now() - GOV.at > 20000)) { var ms = P.timed(tt); GOV.c = GOV.n ? GOV.c * 0.5 + ms * 0.5 : ms; GOV.n++; GOV.at = Date.now(); }
      else if (FREE && pc.wait) P.timed(tt); else P.draw(tt);
      drawnAt = Date.now(); dirty = false;''')
rep('''          var mr = im.getBoundingClientRect(), cr2 = host.getBoundingClientRect(), w2 = project(CAM, CAM.medFoot);''', '''          var mr = im.getBoundingClientRect(), cr2 = host.getBoundingClientRect(), w2 = project(FREE && CITYON ? BASE : CAM, CAM.medFoot);''')
rep('''wy: w2[1], k: 22, a: night() ? 0.7 : 0.6 });''', '''wy: w2[1], k: 22, a: (night() ? 0.7 : 0.6) * (1 - (FREE ? VW.on : 0)) });''')
rep('''    return { cv: slot, draw: draw, needs: needs, pool: null };
  }''', '''    var api = { near: function (k) { nearer(k); }, whole: whole, go: goTo, places: function () { return CT ? CT.meta.places || [] : []; }, view: function () { return { a: VW.ta, e: VW.te, z: VW.tz, place: VW.place }; }, stage: function () { openStage(kind, { at: CN + VW.a / D2R, e: VW.e, z: VW.z }, host); }, kind: kind, city: CT, look: aim, words: function () { return wordBoxes(true); }, again: function () { dirty = true; CLR = VLK = null; } };
    host.__phxCity = api;
    return { cv: slot, draw: draw, needs: needs, pool: null, api: api, moving: function () { return FREE && (moving() || Date.now() < (VW.wet || 0)); } };
  }
  /* 3.85: the city over the whole window: the same canvas, its places as keys, its own clock (24 pictures a second; each of the screen's while
     the eye moves; none behind another window) */
  var STAGE = null;
  function openStage(kind, from, opener) {
    if (STAGE || !cityOf(kind)) return; var C = cityOf(kind), el = D.createElement("div"); el.className = "phx-cityview"; el.setAttribute("role", "dialog"); el.setAttribute("aria-modal", "true"); el.setAttribute("aria-label", say(C.name)); el.tabIndex = -1;
    D.body.appendChild(el); var hd = head(el, kind, { from: from }); if (!hd) { el.remove(); return; }
    var focus = D.activeElement, raf = 0, last = 0, t0 = Date.now();
    var loop = function () { raf = W.requestAnimationFrame(loop); if (D.hidden) return; var n = Date.now(); if (!hd.moving() && n - last < 41) return; last = n; try { hd.draw((n - t0) / 1000); } catch (e) {} };
    var close = function () { if (!STAGE) return; STAGE = null; W.cancelAnimationFrame(raf); W.removeEventListener("keydown", key, true); el.classList.add("phx-cv-out"); SH.owner = null; setTimeout(function () { try { el.remove(); } catch (e) {} }, 200); try { if (focus) focus.focus({ preventScroll: true }); } catch (e) {} };
    var key = function (e) { if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); if (hd.api.view().place) { hd.api.whole(); return; } close(); } };
    W.addEventListener("keydown", key, true); STAGE = { el: el, close: close, api: hd.api }; hd.api.close = close; el.__phxStage = 1; loop(); try { el.focus({ preventScroll: true }); } catch (e) {}
  }''')
# the open window has the canvas; the heads under it wait
rep('''      still();
      var P = shared(); if (!P) return;''', '''      still(); if (STAGE && !stage) return;
      var P = shared(); if (!P) return;''')
rep('''if (o && o !== me && o.slot.offsetParent &&''', '''if (o && o !== me && !stage && o.slot.offsetParent &&''')
rep('''  var STAGE = null;
  function openStage''', '''  function openStage''')
rep('''  var SH = { cv: null,''', '''  var STAGE = null;   /* 3.85: the city open over the whole window, when there is one */
  var SH = { cv: null,''')
rep('''  W.PhxPool = { make: make, LOOKS: LOOKS, head: head, state: state, VIEWS: VIEWS };''', '''  W.PhxPool = { make: make, LOOKS: LOOKS, head: head, state: state, VIEWS: VIEWS, stage: openStage, say: say, cityOf: cityOf, cost: GOV, pace: pace };''')
open(out, 'w', encoding='utf8').write(s)
print('wrote', out, len(s))
