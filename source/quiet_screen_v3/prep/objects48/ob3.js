/* ---------- 4.8: the floating things in live 3D (her words, 20 December 2026: "These look poorly rendered and very fake and
   blurred, they do not look crisp and refined like the true 3D look that I want ... I also want them to be animated and clickable
   and interactive. I want them to sink and have the heavy thud feel when I click on it the same way that Ingenium's engine logo
   button does"; of the first models: "These look cartoonish and not realistic and 3D, please continue to push the designs and
   animations further"; and her answers: precious lamps and magical lights by night, real flowers and ornate boats by day, as
   large as today). Each thing is a real model (quiet_v3/objects3) with its painted sheet (its colours and how rough each part
   is: a petal's veins and blush, a leaf's veins, calcite's bands, gold leaf's wear), drawn each frame at the screen's full
   sharpness with its edges smoothed. It is lit as the scene is: by the sky round it (a cube of the scene's own sky, its far
   shore and its water, made from the land's picture: OB3.env), by the sun or the moon, and by its own flame; its metal and
   its beads of water mirror that sky; petals, leaves and stone let light through; the part under the water is hidden and its
   reflection below wavers with the water; petals and leaves stir in the air; a flame lives (it sways and flickers), a light
   breathes. It passes through the same curve as the land's pictures, so that it sits in the scene as part of it.
   OB3.make(gl) readies a canvas; OB3.load(R, rec) a model; OB3.env(R, faces) the sky round it; OB3.draw(R, model, S). ---------- */
var OB3=(function(){"use strict";
var VS=[
"attribute vec4 aP;attribute vec4 aN;attribute vec4 aC;attribute vec2 aT;",
"uniform vec3 uQc,uQh;uniform mat3 uM;uniform vec4 uT;uniform vec3 uR,uU,uF,uCam;uniform vec4 uPr,uMap,uRf,uSw,uCl,uAn;uniform vec3 uCx;",
"uniform vec4 uMa[8];uniform vec4 uMb[8];uniform vec4 uMc[8];",
"varying vec3 vW,vN;varying vec4 vC,vMa,vMb;varying vec2 vT;varying float vE;varying float vBp;",
"void main(){vec3 p=uQc+aP.xyz/32767.0*uQh;vec3 n=aN.xyz/127.0;int m=int(aP.w+0.5);vec4 mc=uMc[m];float wt=aN.w/127.0;",
/* a flower touched folds its petals in toward its heart (their tips most), then opens them again (uCl.x: how far) */
"  if(mc.z>0.0&&uCl.x!=0.0){vec3 d=p-uCl.yzw;float al=dot(d,uCx);vec3 rd=d-uCx*al;float r=length(rd),k=clamp(uCl.x*mc.z*wt*1.6,-0.7,0.9);",
"    p=uCl.yzw+uCx*(al+r*0.62*k)+rd*(1.0-0.70*k);n=normalize(mix(n,normalize(uCx*0.4-rd/max(r,1e-4)),0.35*max(k,0.0)));}",
/* a wave running round the petals after a press: each lifts and falls in turn, dying away (uAn: time since, -, how strong) */
"  if(mc.z>0.0&&uAn.z>0.0){vec3 d=p-uCl.yzw;float al=dot(d,uCx);vec3 rd=d-uCx*al;float r=length(rd);vec3 bx=normalize(cross(uCx,vec3(0.0,0.0,2.0)*0.5+uCx.yzx*0.01));vec3 by=cross(uCx,bx);",
"    float az=atan(dot(rd,by),dot(rd,bx)),t=uAn.x;float f=uAn.z*exp(-t*2.3)*sin(t*12.5-2.0*az)*smoothstep(0.0,0.06,t);",
"    p+=n*f*wt*0.075*mc.z+rd/max(r,1e-4)*f*wt*0.03*mc.z;}",
/* a plant's parts stir in the air: each by its own weight, out of step with its neighbours; more after a press */
"  if(mc.x>0.0){float ph=dot(p,vec3(23.0,11.0,17.0));float t=uSw.x*mc.y;float a=wt*mc.x*uSw.y*(1.0+uSw.z*(0.6+0.4*sin(t*9.0+ph)));",
"    p+=a*vec3(sin(t*1.31+ph)+0.5*sin(t*2.9+ph*1.7),0.45*sin(t*1.93+ph*1.3),cos(t*1.07+ph*0.8)+0.5*sin(t*2.3+ph*0.6))+wt*mc.x*uSw.w*0.3*vec3(2.0,0.0,1.0);}",
"  vec3 w=uM*(p*uT.w)+uT.xyz;vec3 nw=uM*n;",
"  if(uRf.x>0.5){float dp=max(0.0,w.y);w.y=-w.y;nw.y=-nw.y;",
"    float q=dp/max(uT.w,1e-4);w.x+=uRf.z*uT.w*q*(0.55*sin(q*9.0+uRf.y*2.7)+0.45*sin(q*15.0-uRf.y*3.9+w.z*20.0/max(uT.w,1e-4)));}",
"  vW=w;vN=nw;vC=aC/255.0;vT=aT/65535.0;vMa=uMa[m];vMb=uMb[m];vE=mc.x>0.0?1.0:wt;vBp=mc.w;",
"  vec3 d=w-uCam;float zc=dot(d,uF);",
"  gl_Position=vec4(dot(d,uR)/uPr.x*uMap.x+uMap.y*zc,dot(d,uU)/uPr.y*uMap.z+uMap.w*zc,(zc*(uPr.w+uPr.z)-2.0*uPr.w*uPr.z)/(uPr.w-uPr.z),zc);}"
].join("\n");
var FS=[
"varying vec3 vW,vN;varying vec4 vC,vMa,vMb;varying vec2 vT;varying float vE;varying float vBp;",
"uniform sampler2D tA;uniform samplerCube tE;",
"uniform vec3 uCam,uSunD,uSunC,uWa,uLc;uniform vec4 uAmb,uLp,uWl,uGr,uGs,uFx,uT,uX,uPg;",
"vec3 grade(vec3 c){float l=dot(c,vec3(0.299,0.587,0.114));return mix(vec3(l),c,uGr.w)*uGr.xyz*uGs.x;}",
/* the land's own curve (its pictures pass through it): Hable's, at the scene's exposure */
"vec3 hb(vec3 x){return (x*(0.15*x+0.05)+0.004)/(x*(0.15*x+0.50)+0.06)-0.0666667;}",
"vec3 tone(vec3 c){c=max(c,0.0)*2.6*uX.x;return pow(clamp(hb(c)/0.72513,0.0,1.0),vec3(1.0/2.2));}",
"vec3 envc(vec3 d,float b){return pow(textureCube(tE,d,b).rgb,vec3(2.2))*uX.y;}",
"float ggx(float ndh,float r){float a=r*r;a*=a;float d=ndh*ndh*(a-1.0)+1.0;return a/(3.14159*d*d);}",
"void main(){",
"  float wl=uWl.x+uWl.y*(0.6*sin(vW.x*1.74/uT.w+uWl.z*2.3)+0.4*sin(vW.z*1.38/uT.w-uWl.z*1.7));",
"  bool rf=uWl.w>0.5;if(!rf&&vW.y<wl)discard;if(rf&&vW.y>-wl)discard;",
"  vec3 V=normalize(uCam-vW);vec3 N=normalize(vN);if(dot(N,V)<0.0)N=-N;",
"  vec4 tx=texture2D(tA,vT);vec3 base=pow(tx.rgb,vec3(2.2))*vC.rgb;float ao=vC.a;",
"#ifdef DERIV",
"  if(vBp>0.0){float lum=dot(tx.rgb,vec3(0.299,0.587,0.114));vec3 dpx=dFdx(vW),dpy=dFdy(vW);float dlx=dFdx(lum),dly=dFdy(lum);",
"    vec3 r1=cross(dpy,N),r2=cross(N,dpx);float det=dot(dpx,r1);vec3 gr=sign(det)*(dlx*r1+dly*r2);",
"    N=normalize(abs(det)*N-gr*vBp*uT.w*0.009);}",
"#endif",
"  float emk=vMa.w,gm=emk>0.0?tx.a:1.0;float rough=clamp(emk>0.0?vMa.x:tx.a*vMa.x,0.035,1.0),metal=vMa.y,trans=vMa.z;",
"  vec3 L=normalize(uSunD);float ndl=dot(N,L),nl=max(ndl,0.0),ndv=max(dot(N,V),0.03);",
"  vec3 H=normalize(L+V);float ndh=max(dot(N,H),0.0);",
"  float k=(rough+1.0);k=k*k/8.0;float G=1.0/((ndv*(1.0-k)+k)*(nl*(1.0-k)+k));",
"  vec3 F0=mix(vec3(0.04),base,metal);vec3 Fs=F0+(1.0-F0)*pow(1.0-max(dot(H,V),0.0),5.0);",
"  vec3 spec=ggx(ndh,rough)*G*0.25*Fs*uSunC*nl;",
"  vec3 irr=envc(N,6.0)*uAmb.x;",
"  float kd=1.0-metal;",
"  float wr=trans*0.45;float nlw=max((ndl+wr)/(1.0+wr),0.0);",
"  vec3 diff=base*kd*(irr*ao+uSunC*mix(nl,nlw,min(1.0,trans))*mix(1.0,ao,0.4));",
/* light through thin things: a petal or a leaf with the sun behind it glows with its own colour, deeper */
"  float bk=max(-ndl,0.0);diff+=base*sqrt(base)*uSunC*trans*(bk*0.8+0.18*pow(max(dot(-V,L),0.0),4.0))*mix(1.0,ao,0.5);",
"  diff+=base*sqrt(base)*envc(-N,6.0)*uAmb.x*trans*0.55;",
/* thin petals light one another and let light through: their folds are never dark (the more, the thinner they are) */
"  diff+=base*kd*irr*trans*0.45*(1.0-0.6*ao)+base*kd*uSunC*trans*0.10*(1.0-ao);",
"  vec3 R=reflect(-V,N);float fr=pow(1.0-ndv,5.0);vec3 Fe=F0+(max(vec3(1.0-rough),F0)-F0)*fr;",
"  vec3 ec=envc(R,rough*7.0);",
/* gilding and polished metal under an open sky: the sky's blue is muted in them and they keep their own warmth */
"  if(metal>0.5){float el=dot(ec,vec3(0.299,0.587,0.114));ec=mix(vec3(el),ec,0.35)*1.15+irr/max(uAmb.x,1e-3)*0.20*rough;}",
"  vec3 envs=ec*Fe*mix(ao,1.0,0.25)*uAmb.y*smoothstep(-0.25,0.15,R.y+0.4);",
"  vec3 sheen=vMb.w*pow(1.0-ndv,2.5)*(irr+uSunC*nl*0.6)*0.45*mix(vec3(1.0),base,0.4);",
"  vec3 Lp=uLp.xyz-vW;float dl=length(Lp);Lp/=max(dl,1e-5);float ldl=dot(N,Lp);",
"  float att=uLp.w/(1.0+dl*dl/(uFx.w*uFx.w+1e-6));vec3 lc=uLc*att;vec3 Hl=normalize(Lp+V);",
"  vec3 lamp=base*kd*lc*(max(ldl,0.0)*ao+trans*max(-ldl,0.0)*0.9)+ggx(max(dot(N,Hl),0.0),rough)*0.25*Fs*lc*max(ldl,0.0)*G;",
"  vec3 em=vMb.rgb*emk*vE*uFx.y*gm*(0.7+0.3*tx.rgb);",
/* metal near a lit lamp mirrors the lamp's own glowing body (not in the sky round it): it shines warm */
"  if(metal>0.5)lamp+=lc*F0*(0.30+0.70*fr)*mix(ao,1.0,0.5)*0.55;",
"  vec3 col=diff+spec+envs+sheen+lamp+em;",
/* touched, it glows softly in its own colours for a moment */
"  col+=base*uPg.x*(0.35+0.65*vE)*kd;",
"  float wet=1.0-0.30*kd*(1.0-smoothstep(0.0,0.05*uT.w,abs(vW.y)-abs(wl)));col*=wet;",
"  col=grade(col);",
"  if(rf){float a=uFx.z;vec3 c=tone(col*mix(vec3(1.0),uWa*2.0+0.3,0.25))*a;",
"    float fd=smoothstep(1.5,0.0,-vW.y/max(uT.w,1e-4));gl_FragColor=vec4(c*fd,a*fd);return;}",
"  gl_FragColor=vec4(tone(col),1.0);}"
].join("\n");
/* the flames, the glows, the motes and the rays: soft shapes drawn on cards that face the eye, added to the light */
var PVS=[
"attribute vec4 aQ;attribute vec4 aP;attribute vec4 aC;",
"uniform vec3 uR,uU,uF,uCam;uniform vec4 uPr,uMap,uRf;",
"varying vec2 vQ;varying vec4 vC;varying vec2 vK;",
"void main(){vec2 q=aQ.xy;float s=aP.w;vec3 c=aP.xyz;float tall=aQ.z<0.5?1.75:(aQ.z>3.5?0.22:1.0);",
"  vec3 w;if(uRf.x>0.5){c.y=-c.y;w=c+uR*q.x*s*(1.0+0.15*sin(uRf.y*3.1+q.y))+uU*(-q.y)*s*tall*1.45;}else w=c+uR*q.x*s+uU*q.y*s*tall;",
"  vQ=q;vC=aC;vK=aQ.zw;vec3 d=w-uCam;float zc=dot(d,uF);",
"  gl_Position=vec4(dot(d,uR)/uPr.x*uMap.x+uMap.y*zc,dot(d,uU)/uPr.y*uMap.z+uMap.w*zc,(zc*(uPr.w+uPr.z)-2.0*uPr.w*uPr.z)/(uPr.w-uPr.z),zc);}"
].join("\n");
var PFS=[
"varying vec2 vQ;varying vec4 vC;varying vec2 vK;uniform vec4 uRf;",
"vec3 page(vec3 c){c=max(c,0.0);vec3 s=0.6+0.4*(1.0-exp((0.6-c)/0.4));c=mix(c,s,step(vec3(0.6),c));return pow(c,vec3(1.0/2.2));}",
"float h1(float n){return fract(sin(n)*43758.5453);}",
"float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);float a=h1(i.x+i.y*57.0),b=h1(i.x+1.0+i.y*57.0),c=h1(i.x+(i.y+1.0)*57.0),d=h1(i.x+1.0+(i.y+1.0)*57.0);return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}",
"void main(){vec2 q=vQ;float t=uRf.y,sd=vK.y;int kd=int(vK.x+0.5);vec3 col=vec3(0.0);",
"  if(kd==0){",
/* a candle's flame: a teardrop that sways and flickers, rising turbulence near its tip, a white heart, a blue foot */
"    float fl=0.5*sin(t*13.0+sd*17.0)+0.5*sin(t*7.3+sd*5.0);",
"    float h=(q.y+0.62)/1.62;float tb=vn(vec2(q.x*3.0+sd,q.y*2.5-t*5.5))-0.5;",
"    q.x+=0.09*sin(q.y*3.0+t*6.2+sd)*clamp(h,0.0,1.0)+0.03*fl*h+0.10*tb*h*h;",
"    float w=0.40*pow(max(0.0,1.0-h),0.55)*smoothstep(-0.07,0.17,h)*(1.0+0.07*fl);",
"    float d=abs(q.x)/max(w,1e-3);",
"    float body=smoothstep(1.0,0.40,d)*smoothstep(1.0,0.78,h+0.07*fl+0.06*tb)*smoothstep(-0.09,0.03,h);",
"    float core=smoothstep(0.60,0.0,d)*smoothstep(0.55,0.10,h)*smoothstep(-0.05,0.10,h);",
"    col=mix(vec3(1.0,0.26,0.04),vec3(1.0,0.66,0.22),smoothstep(0.05,0.75,1.0-h))*body*0.95;",
"    col+=vec3(1.0,0.92,0.76)*core*1.55;",
"    col+=vec3(0.10,0.26,0.95)*smoothstep(0.17,0.0,h)*smoothstep(0.9,0.2,d)*0.32;",
"    col*=vC.rgb;",
"  }else if(kd==1){float r=length(q);col=vC.rgb*(exp(-r*r*5.0)*0.55+exp(-r*r*22.0)*0.45)*smoothstep(1.0,0.82,r);",
"  }else if(kd==2){float r=length(q);float tw=0.65+0.35*sin(t*(4.0+sd*3.0)+sd*31.0);col=vC.rgb*exp(-r*r*14.0)*tw;",
"  }else if(kd==4){if(uRf.x>0.5)discard;float r=length(q);float rp=0.85+0.15*sin(r*22.0-t*2.4+sd);col=vC.rgb*(exp(-r*r*3.2)*0.8+exp(-r*r*14.0)*0.5)*rp*smoothstep(1.0,0.7,r);",
"  }else{float a=sd+t*0.05;mat2 m=mat2(cos(a),-sin(a),sin(a),cos(a));vec2 p=m*q;",
"    float r1=exp(-p.x*p.x*900.0)*exp(-p.y*p.y*2.2)+exp(-p.y*p.y*900.0)*exp(-p.x*p.x*2.2);",
"    vec2 p2=mat2(0.7071,-0.7071,0.7071,0.7071)*p;float r2=exp(-p2.x*p2.x*1400.0)*exp(-p2.y*p2.y*9.0)+exp(-p2.y*p2.y*1400.0)*exp(-p2.x*p2.x*9.0);",
"    col=vC.rgb*(r1+0.45*r2)*smoothstep(1.0,0.7,length(q));}",
"  col*=vC.a;if(uRf.x>0.5)col*=uRf.w;",
"  gl_FragColor=vec4(page(col),0.0);}"
].join("\n");

function sh(g,t,s){var o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw new Error("ob3 shader: "+g.getShaderInfoLog(o));return o;}
function prog(g,vs,fs,at,ext){var p=g.createProgram();g.attachShader(p,sh(g,g.VERTEX_SHADER,vs));g.attachShader(p,sh(g,g.FRAGMENT_SHADER,(ext||"")+fs));
  for(var i=0;i<at.length;i++)g.bindAttribLocation(p,i,at[i]);g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw new Error("ob3 link: "+g.getProgramInfoLog(p));return p;}
function locs(g,p,names){var u={};names.forEach(function(k){u[k]=g.getUniformLocation(p,k);});return u;}
function bytes(b64){var s=atob(b64),n=s.length,a=new Uint8Array(n);for(var i=0;i<n;i++)a[i]=s.charCodeAt(i);return a;}

function make(g){var pre="precision "+(function(){try{var hp=g.getShaderPrecisionFormat(g.FRAGMENT_SHADER,g.HIGH_FLOAT);return hp&&hp.precision>0?"highp":"mediump";}catch(e){return "mediump";}})()+" float;\n";
  var dv=null;try{dv=g.getExtension("OES_standard_derivatives");}catch(e){dv=null;}
  var P=prog(g,VS,pre+FS,["aP","aN","aC","aT"],dv?"#extension GL_OES_standard_derivatives : enable\n#define DERIV 1\n":""),Q=prog(g,PVS,pre+PFS,["aQ","aP","aC"]);
  var R={g:g,P:P,U:locs(g,P,["uQc","uQh","uM","uT","uR","uU","uF","uCam","uPr","uMap","uRf","uSw","uCl","uAn","uCx","uPg","uMa[0]","uMb[0]","uMc[0]","tA","tE","uSunD","uSunC","uWa","uLc","uAmb","uLp","uWl","uGr","uGs","uFx","uX"]),
    Q:Q,QU:locs(g,Q,["uR","uU","uF","uCam","uPr","uMap","uRf"]),pb:g.createBuffer(),pi:g.createBuffer(),pa:new Float32Array(160*4*12),pn:0,E:null};
  g.useProgram(P);g.uniform1i(R.U.tA,0);g.uniform1i(R.U.tE,1);
  /* until the scene gives its sky: a plain one */
  env(R,null);return R;}
/* the sky round the thing, as a cube: faces[i] a canvas (or pixels) for +x, -x, +y, -y, +z, -z; without them a plain grey-blue */
function env(R,faces){var g=R.g;if(!R.E)R.E=g.createTexture();g.bindTexture(g.TEXTURE_CUBE_MAP,R.E);
  var T=[g.TEXTURE_CUBE_MAP_POSITIVE_X,g.TEXTURE_CUBE_MAP_NEGATIVE_X,g.TEXTURE_CUBE_MAP_POSITIVE_Y,g.TEXTURE_CUBE_MAP_NEGATIVE_Y,g.TEXTURE_CUBE_MAP_POSITIVE_Z,g.TEXTURE_CUBE_MAP_NEGATIVE_Z];
  g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
  for(var i=0;i<6;i++){if(faces&&faces[i])g.texImage2D(T[i],0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,faces[i]);
    else{var px=new Uint8Array(4*16*16);for(var j=0;j<256;j++){px[j*4]=120;px[j*4+1]=140;px[j*4+2]=165;px[j*4+3]=255;}g.texImage2D(T[i],0,g.RGBA,16,16,0,g.RGBA,g.UNSIGNED_BYTE,px);}}
  g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_MAG_FILTER,g.LINEAR);
  g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
  g.generateMipmap(g.TEXTURE_CUBE_MAP);}
/* a cube's six faces from a function of direction (x, y, z) -> [r, g, b] (0..255): n pixels a side */
function cube(n,fn){var out=[],dirs=[[1,0,0,0,0,-1,0,-1,0],[-1,0,0,0,0,1,0,-1,0],[0,1,0,1,0,0,0,0,1],[0,-1,0,1,0,0,0,0,-1],[0,0,1,1,0,0,0,-1,0],[0,0,-1,-1,0,0,0,-1,0]];
  for(var f=0;f<6;f++){var D=dirs[f],px=new Uint8Array(n*n*4);
    for(var y=0;y<n;y++)for(var x=0;x<n;x++){var a=(2*(x+0.5)/n-1),b=(2*(y+0.5)/n-1);
      var dx=D[0]+a*D[3]+b*D[6],dy=D[1]+a*D[4]+b*D[7],dz=D[2]+a*D[5]+b*D[8],l=Math.sqrt(dx*dx+dy*dy+dz*dz),c=fn(dx/l,dy/l,dz/l),o=(y*n+x)*4;
      px[o]=c[0];px[o+1]=c[1];px[o+2]=c[2];px[o+3]=255;}
    out.push({w:n,px:px});}
  return out;}
function envPix(R,faces){var g=R.g;if(!R.E)R.E=g.createTexture();g.bindTexture(g.TEXTURE_CUBE_MAP,R.E);
  var T=[g.TEXTURE_CUBE_MAP_POSITIVE_X,g.TEXTURE_CUBE_MAP_NEGATIVE_X,g.TEXTURE_CUBE_MAP_POSITIVE_Y,g.TEXTURE_CUBE_MAP_NEGATIVE_Y,g.TEXTURE_CUBE_MAP_POSITIVE_Z,g.TEXTURE_CUBE_MAP_NEGATIVE_Z];
  for(var i=0;i<6;i++)g.texImage2D(T[i],0,g.RGBA,faces[i].w,faces[i].w,0,g.RGBA,g.UNSIGNED_BYTE,faces[i].px);
  g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_MAG_FILTER,g.LINEAR);
  g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_CUBE_MAP,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
  g.generateMipmap(g.TEXTURE_CUBE_MAP);}

function load(R,rec,ready){var g=R.g,m={n:rec.n,t:rec.t,qc:rec.c,qh:rec.h,kind:rec.kind,anch:rec.anch||{},fl:rec["float"]||{},draw:rec.draw||1,bb:rec.bb,ok:false};
  var ma=new Float32Array(32),mb=new Float32Array(32),mc=new Float32Array(32);
  (rec.mats||[]).forEach(function(r,i){if(i<8){ma.set(r.slice(0,4),i*4);mb.set(r.slice(4,8),i*4);mc.set((r.slice(8,12).concat([0,0,0,0])).slice(0,4),i*4);}});m.ma=ma;m.mb=mb;m.mc=mc;
  function buf(t,a){var b=g.createBuffer();g.bindBuffer(t,b);g.bufferData(t,a,g.STATIC_DRAW);return b;}
  var p=bytes(rec.p),nr=bytes(rec.nr),cl=bytes(rec.cl),ix=bytes(rec.ix),uv=rec.uv?bytes(rec.uv):new Uint8Array(rec.n*4);
  m.bp=buf(g.ARRAY_BUFFER,new Int16Array(p.buffer));m.bn=buf(g.ARRAY_BUFFER,new Int8Array(nr.buffer));m.bc=buf(g.ARRAY_BUFFER,cl);m.bt=buf(g.ARRAY_BUFFER,new Uint16Array(uv.buffer));
  m.bi=buf(g.ELEMENT_ARRAY_BUFFER,new Uint16Array(ix.buffer));
  /* its painted sheet: white until it has come */
  m.tx=g.createTexture();g.bindTexture(g.TEXTURE_2D,m.tx);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array([235,235,235,150]));
  if(rec.tex){var im=new Image();im.onload=function(){try{g.bindTexture(g.TEXTURE_2D,m.tx);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
      try{g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);}catch(e){}
      g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);g.generateMipmap(g.TEXTURE_2D);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
      var ax=g.getExtension("EXT_texture_filter_anisotropic")||g.getExtension("WEBKIT_EXT_texture_filter_anisotropic");if(ax)g.texParameterf(g.TEXTURE_2D,ax.TEXTURE_MAX_ANISOTROPY_EXT,4);
      m.ok=true;if(ready)ready();}catch(e){}};im.src=rec.tex;}else m.ok=true;
  return m;}

function common(R,u,S){var g=R.g;g.uniform3fv(u.uR,S.R);g.uniform3fv(u.uU,S.U);g.uniform3fv(u.uF,S.F);g.uniform3fv(u.uCam,S.cam);
  g.uniform4fv(u.uPr,S.pr);g.uniform4fv(u.uMap,S.map);}
function mesh(R,m,S,refl){var g=R.g,u=R.U;
  g.uniform4f(u.uRf,refl?1:0,S.t,refl?S.wob:0,0);g.uniform4f(u.uWl,S.wl[0],S.wl[1],S.wl[2],refl?1:0);
  g.uniform4f(u.uFx,S.fx[0],S.fx[1],refl?S.refl:1,S.fx[3]);
  g.drawElements(g.TRIANGLES,m.t*3,g.UNSIGNED_SHORT,0);}
function on(R,m){var g=R.g;g.bindBuffer(g.ARRAY_BUFFER,m.bp);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,4,g.SHORT,false,0,0);
  g.bindBuffer(g.ARRAY_BUFFER,m.bn);g.enableVertexAttribArray(1);g.vertexAttribPointer(1,4,g.BYTE,false,0,0);
  g.bindBuffer(g.ARRAY_BUFFER,m.bc);g.enableVertexAttribArray(2);g.vertexAttribPointer(2,4,g.UNSIGNED_BYTE,false,0,0);
  g.bindBuffer(g.ARRAY_BUFFER,m.bt);g.enableVertexAttribArray(3);g.vertexAttribPointer(3,2,g.UNSIGNED_SHORT,false,0,0);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,m.bi);}
function offA(g){for(var i=0;i<4;i++)g.disableVertexAttribArray(i);}
/* S: R, U, F, cam (the eye), pr [ASP*TANY, TANY, near, far], map [ax, bx, ay, by], M (3x3, column by column), T [x, y, z, scale],
   sunD, sunC, wa, amb [diffuse, mirror, -, -], lp [x, y, z, strength] and lc (its colour), wl [height, lap, time, 0], gr, gs (the
   scene's grade), fx [flare, glow, -, light's reach], x [exposure, sky's strength], sw [time, sway, tremble, lean], refl, wob, t,
   parts: the cards [[kind, x, y, z, size, r, g, b, a, seed], ...] (kind 0 flame, 1 glow, 2 mote, 3 rays) */
function draw(R,m,S){var g=R.g,u=R.U;
  g.useProgram(R.P);common(R,u,S);
  g.uniform3fv(u.uQc,m.qc);g.uniform3fv(u.uQh,m.qh);g.uniformMatrix3fv(u.uM,false,S.M);g.uniform4fv(u.uT,S.T);
  g.uniform4fv(u["uMa[0]"],m.ma);g.uniform4fv(u["uMb[0]"],m.mb);g.uniform4fv(u["uMc[0]"],m.mc);
  g.uniform3fv(u.uSunD,S.sunD);g.uniform3fv(u.uSunC,S.sunC);g.uniform3fv(u.uWa,S.wa);
  g.uniform3fv(u.uLc,S.lc);g.uniform4fv(u.uAmb,S.amb);g.uniform4fv(u.uLp,S.lp);g.uniform4fv(u.uGr,S.gr);g.uniform4fv(u.uGs,S.gs);
  g.uniform4fv(u.uX,S.x);g.uniform4fv(u.uSw,S.sw);
  var hc=m.anch&&m.anch.heart?m.anch.heart:[0,0,0],ax=m.anch&&m.anch.axc?m.anch.axc:[0,1,0];
  g.uniform4f(u.uCl,S.close||0,hc[0],hc[1],hc[2]);g.uniform4f(u.uAn,S.an?S.an[0]:0,0,S.an?S.an[1]:0,0);g.uniform3f(u.uCx,ax[0],ax[1],ax[2]);g.uniform4f(u.uPg,S.pglow||0,0,0,0);
  g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,m.tx);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_CUBE_MAP,R.E);g.activeTexture(g.TEXTURE0);
  on(R,m);
  g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);g.depthMask(true);g.disable(g.CULL_FACE);
  /* first its reflection (the water mirrors it, wavering) and its lights' reflections; then, the depth cleared, the thing itself */
  var np=S.parts&&S.parts.length;
  if(S.refl>0){g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);mesh(R,m,S,true);g.disable(g.BLEND);
    if(np){offA(g);cards(R,S,true);g.useProgram(R.P);on(R,m);g.enable(g.DEPTH_TEST);}
    g.clear(g.DEPTH_BUFFER_BIT);}
  mesh(R,m,S,false);offA(g);
  if(np)cards(R,S,false);
  g.disable(g.DEPTH_TEST);g.disable(g.BLEND);g.depthMask(true);}
function cards(R,S,refl){var g=R.g,u=R.QU,L=S.parts,n=Math.min(L.length,160),a=R.pa,o=0,C=[[-1,-1],[1,-1],[1,1],[-1,1]];
  for(var i=0;i<n;i++){var p=L[i];for(var c=0;c<4;c++){a[o++]=C[c][0];a[o++]=C[c][1];a[o++]=p[0];a[o++]=p[9]||0;a[o++]=p[1];a[o++]=p[2];a[o++]=p[3];a[o++]=p[4];
    a[o++]=p[5];a[o++]=p[6];a[o++]=p[7];a[o++]=p[8];}}
  if(R.pn<n){var I=new Uint16Array(n*6);for(i=0;i<n;i++){I.set([i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3],i*6);}g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,R.pi);g.bufferData(g.ELEMENT_ARRAY_BUFFER,I,g.STATIC_DRAW);R.pn=n;}
  g.useProgram(R.Q);common(R,u,S);g.bindBuffer(g.ARRAY_BUFFER,R.pb);g.bufferData(g.ARRAY_BUFFER,a.subarray(0,o),g.DYNAMIC_DRAW);
  for(var k=0;k<3;k++){g.enableVertexAttribArray(k);g.vertexAttribPointer(k,4,g.FLOAT,false,48,k*16);}
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,R.pi);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);g.depthMask(false);
  if(refl)g.uniform4f(u.uRf,1,S.t,0,S.refl*0.8);else g.uniform4f(u.uRf,0,S.t,0,1);
  g.drawElements(g.TRIANGLES,n*6,g.UNSIGNED_SHORT,0);
  g.depthMask(true);g.disable(g.BLEND);for(k=0;k<3;k++)g.disableVertexAttribArray(k);}
return {make:make,load:load,draw:draw,env:env,envPix:envPix,cube:cube};})();
