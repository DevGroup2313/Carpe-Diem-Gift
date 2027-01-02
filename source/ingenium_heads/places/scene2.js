/* Vesta's scene, alive (1 January 2027). One drawing for the whole card: the photographed sky, its clouds passing (about a tenth of a degree a
   second, as fair-weather clouds do); the photographed shore with the temple, its leaves stirring; and the lake, whose small waves are worked
   out in the lake's own measure and mirror that very sky and shore, so its light is always moving. By Night the same place under the moon:
   stars, the same clouds, the temple's fires and their paths on the water.
   VestaScene(canvas, {sky, land, lamps, stars}, {tan, aspect, ox, pitch, yaw}) -> {draw(t, night), resize()} */
function VestaScene(cv, pics, eye) {
  var gl = cv.getContext("webgl", { premultipliedAlpha: true, alpha: false, antialias: false, powerPreference: "low-power" });
  if (!gl) return null;
  var VS = "attribute vec2 p;varying vec2 v;void main(){v=p*0.5+0.5;gl_Position=vec4(p,0.0,1.0);}";
  var FS = [
    "#ifdef GL_FRAGMENT_PRECISION_HIGH", "precision highp float;", "#else", "precision mediump float;", "#endif",
    "varying vec2 v;uniform sampler2D tS,tL,tG,tR,tC;uniform float uT,uN,uAsp,uTan,uOx,uPitch,uH,uPx;uniform vec2 uSkyA,uSkyE;uniform vec4 uLand;uniform float uSc,uGust,uLamp;uniform vec4 uLB;uniform vec4 uS[5];uniform vec4 uSb[5];uniform vec4 uRp[6];uniform float uStn;",
    "float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}",
    "float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}",
    /* value noise with its slopes (for the water's small waves) */
    "vec3 vd(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*f*(f*(f*6.0-15.0)+10.0),du=30.0*f*f*(f*(f-2.0)+1.0);float a=h2(i),b=h2(i+vec2(1,0)),c=h2(i+vec2(0,1)),d=h2(i+vec2(1,1));",
    "  return vec3(a+(b-a)*u.x+(c-a)*u.y+(a-b-c+d)*u.x*u.y,du*(vec2(b-a,c-a)+(a-b-c+d)*u.yx));}",
    /* the sky by direction: q = (across, up) as tangents of the level eye */
    "vec4 skyT(vec2 q,float lod){float az=atan(q.x/uSc),el=atan(q.y/uSc/sqrt(1.0+q.x*q.x/uSc/uSc));float dr=uT*0.0019;",                       /* 0.109 degrees a second */
    "  float w=uSkyA.y;float pos=mod(dr,w*2.0);float k=pos<w?pos:2.0*w-pos;",                                                                   /* to the strip's end and, very slowly, back */
    "  vec2 st=vec2((az-uSkyA.x-k)/uSkyE.y,0.0);st.y=(el-uSkyE.x)/radians(24.5);",
    "  vec2 b=vec2(vn(st*vec2(34.0,11.0)+vec2(uT*0.021,0.0)),vn(st*vec2(34.0,11.0)+vec2(7.3,uT*0.018)))-0.5;st+=b*vec2(0.0016,0.0060)*smoothstep(0.1,0.4,st.y);",  /* the clouds billow a little as they go */
    "  st.y=clamp(st.y,0.004,0.994);return vec4(texture2D(tS,st).rgb,uN>0.01?texture2D(tC,st).r:0.0);}",
    "vec3 lin(vec3 c){return c*c*(0.305306*c+0.682171)+0.012522*c;}",
    "vec3 star(vec2 q){vec3 s=vec3(0.0);for(int k=0;k<2;k++){float sc=k==0?47.0:96.0;vec2 g=q*sc+float(k)*17.0,i=floor(g),f=fract(g);float r=h2(i+3.7*float(k));if(r>0.895){vec2 c=vec2(h2(i+1.3),h2(i+2.9))*0.7+0.15;float d=length(f-c)/sc;",
    "    float m=pow((r-0.895)/0.105,4.0);float tw=0.82+0.18*sin(uT*(1.1+2.0*h2(i))+r*90.0);s+=mix(vec3(0.80,0.86,1.0),vec3(1.0,0.90,0.80),h2(i+5.0))*exp(-d*d/(uPx*uPx*0.30))*(0.045+0.95*m)*tw;}}return s;}",
    "vec3 skyC(vec2 q,float lod){vec4 s=skyT(q,lod);vec3 d=lin(s.rgb);{float w=smoothstep(0.02,0.30,1.0-(max(d.b,0.001)-d.r)/max(d.b,0.001)*1.45);d=mix(d*vec3(0.80,1.06,1.16)*1.52,d*vec3(1.0,0.985,0.95)*1.42,w);}if(uN<0.01)return d;",
    /* by Night: a deep clear sky, its stars, and the same clouds lit by the moon, violet-grey */
    "  float e=clamp(q.y/0.20,0.0,1.0);vec3 n=mix(vec3(0.030,0.032,0.072),vec3(0.0065,0.0070,0.026),e);float L=dot(d,vec3(0.30,0.55,0.15));vec3 c=mix(vec3(0.016,0.016,0.034),vec3(0.150,0.152,0.215),smoothstep(0.22,0.92,L));",
    "  vec3 st=lod<0.5?star(q):vec3(0.0);n+=st*(1.0-s.a)*smoothstep(0.03,0.09,q.y);return mix(d,mix(n,c,s.a*0.92),uN);}",
    "vec3 nightL(vec3 d){float g=dot(d,vec3(0.25,0.60,0.15));vec3 c=mix(vec3(g),d,0.42)*vec3(0.58,0.72,1.12);return c*(0.085+0.10*g)+vec3(0.0006,0.0008,0.0020);}",
    /* the land by direction; its leaves stir */
    "vec2 lUV(vec2 q){return vec2((q.x-uLand.x)*uLand.y,(q.y-uLand.z)*uLand.w);}",
    "vec4 landT(vec2 q,float still){vec2 u=lUV(q);if(u.y<0.0||u.y>1.0)return vec4(0.0);float g=vn(vec2(q.x*9.0-uT*0.22,uT*0.05));float hgt=smoothstep(-0.008,0.05,q.y)*(1.0-smoothstep(0.088,0.115,q.y));",
    "  float tmpl=smoothstep(0.158,0.138,abs(q.x+0.224));float sw=(vn(vec2(q.x*70.0+uT*0.9,q.y*46.0-uT*0.35))-0.5)+0.6*(vn(vec2(q.x*190.0-uT*1.7,q.y*130.0+uT*0.8))-0.5);",
    "  u.x+=sw*hgt*(1.0-tmpl)*(0.25+1.3*g)*0.00050*still;u.y+=sw*hgt*(1.0-tmpl)*0.0010*still*(0.3+g);return still>0.5?texture2D(tL,u):texture2D(tR,u);}",
    "vec3 lampT(vec2 q){vec2 u=vec2((q.x-uLB.x)*uLB.y,(q.y-uLB.z)*uLB.w);if(u.x<0.0||u.x>1.0||u.y<0.0||u.y>1.0)return vec3(0.0);vec2 j=(vec2(vn(vec2(uT*5.1,u.y*26.0+floor(u.x*3.0)*7.0)),vn(vec2(uT*4.3+9.0,u.x*17.0)))-0.5)*vec2(0.0022,0.0030);vec3 h=texture2D(tG,vec2(u.x,u.y*0.5+0.5)).rgb,c=texture2D(tG,clamp(vec2(u.x,u.y*0.5)+j*vec2(1.0,0.5),vec2(0.0),vec2(1.0,0.4985))).rgb;h*=h;c*=c;",
    /* each fire breathes by itself: slow swells, quick small falterings; the one within, the two by the water */
    "  float k=u.x<0.44?0.0:31.0;float fh=0.90+0.17*vn(vec2(uT*1.3,2.0))+0.06*vn(vec2(uT*4.9,6.0)),fb=0.78+0.34*vn(vec2(uT*2.1+k,4.0+k))+0.14*vn(vec2(uT*7.7+k,8.0));return (h*fh+c*fb)*uLamp;}",
    "vec3 scene(vec2 q,float lod,float still){vec3 s=skyC(q,lod);vec4 l=landT(q,still);vec3 d=lin(l.rgb/max(l.a,0.004))*l.a;d=mix(d,nightL(d/max(l.a,0.01))*l.a,uN);s=s*(1.0-l.a)+d;if(uN>0.01)s+=lampT(q)*uN;return s;}",
    /* the lake's surface at a place: its slope, from wind waves of several sizes that travel, and gusts that darken and roughen it in patches */
    "vec2 wav(vec2 p,float foot,out float rough,out float gust){vec2 s=vec2(0.0);rough=0.0;gust=vn(p*vec2(0.055,0.028)+vec2(uT*0.035,-uT*0.055));gust=0.35+1.15*smoothstep(0.30,0.72,gust)+uGust;",
    "  float L=2.3,A=0.030;vec2 dir=vec2(0.55,-0.83);for(int i=0;i<7;i++){float w=smoothstep(0.35,1.6,L/foot);vec2 a=vec2(dir.x,dir.y),b=vec2(-a.y,a.x);vec2 q=vec2(dot(p,a)*1.0,dot(p,b)*0.46)/L*2.0;",
    "    float sp=0.62*sqrt(L);vec3 n=vd(q+vec2(uT*sp/L*1.6,float(i)*13.7)),m=vd(q*1.31+vec2(-uT*sp/L*0.9,5.1+float(i)*7.9));vec2 g=(n.yz+m.yz*0.8);vec2 sl=(a*g.x+b*g.y*0.46)*A;s+=sl*w*gust;rough+=A*A*(1.0-w*w)*gust*gust*0.55;",
    "    L*=0.58;A*=0.94;float c=cos(0.9+float(i)*0.7),d=sin(0.9+float(i)*0.7);dir=normalize(vec2(c*0.55+0.30,-0.80+d*0.35));}return s;}",
    /* ---- the day's steps: five river stones in the water, leading to the temple's own steps (the pool's stones, modules/r291.js): each a pebble
       turned and set in the lake, lit by the lake's sun, wet where the water laps it, mirrored in the water with the sky */
    "vec3 rL(vec3 d,float a){float c=cos(a),s=sin(a);return vec3(c*d.x+s*d.z,d.y,-s*d.x+c*d.z);}vec3 rW(vec3 d,float a){float c=cos(a),s=sin(a);return vec3(c*d.x-s*d.z,d.y,s*d.x+c*d.z);}",
    "float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);vec2 a=i.xy+i.z*vec2(37.0,17.0),b=a+vec2(37.0,17.0);return mix(mix(mix(h2(a),h2(a+vec2(1,0)),f.x),mix(h2(a+vec2(0,1)),h2(a+vec2(1,1)),f.x),f.y),mix(mix(h2(b),h2(b+vec2(1,0)),f.x),mix(h2(b+vec2(0,1)),h2(b+vec2(1,1)),f.x),f.y),f.z);}",
    "float hitSt(vec3 ro,vec3 rd,out vec3 n,out vec3 pl,out float id){float tb=1e9;id=-1.0;n=vec3(0.0,1.0,0.0);pl=vec3(0.0);for(int i=0;i<5;i++){vec4 a=uS[i],b=uSb[i];if(b.x<-1.0)continue;vec3 R=vec3(a.z,b.y,a.w);vec3 o=rL(ro-vec3(a.x,b.x,a.y),b.z)/R,d=rL(rd,b.z)/R;",
    "  float A=dot(d,d),B=dot(o,d),C=dot(o,o)-1.0,h=B*B-A*C;if(h<0.0)continue;float t=(-B-sqrt(h))/A;if(t<0.001||t>tb)continue;vec3 pu=o+d*t;if((ro+rd*t).y<-0.02)continue;tb=t;pl=pu*R;n=normalize(rW(pu/R,b.z));id=float(i);}return tb;}",
    "vec3 env(vec3 r){vec3 c=mix(vec3(0.30,0.42,0.62),vec3(0.62,0.70,0.80),smoothstep(0.9,0.05,r.y));c=mix(c,vec3(0.05,0.09,0.07),smoothstep(0.10,-0.02,r.y));if(r.z>0.25&&r.y>0.0)c=mix(c,scene(vec2(r.x,r.y)/r.z,1.5,0.0),smoothstep(0.25,0.55,r.z));return mix(c,c*vec3(0.020,0.022,0.045)+vec3(0.0015,0.0016,0.005),uN*(1.0-smoothstep(0.25,0.55,r.z)));}",
    "vec3 stone(vec3 p,vec3 n,vec3 pl,float id,vec3 rd){float g=n3(pl*vec3(5.0,9.0,5.0)+id*7.0)*0.55+n3(pl*17.0+id*3.0)*0.30+n3(pl*52.0+id)*0.15;vec3 bn=vec3(n3(pl*13.0+1.7)-0.5,n3(pl*13.0+5.1)-0.5,n3(pl*13.0+9.4)-0.5)*0.26+vec3(n3(pl*47.0+2.0)-0.5,0.0,n3(pl*47.0+7.0)-0.5)*0.16;n=normalize(n+bn);",
    "  vec3 D=id<0.5?vec3(0.118,0.082,0.218):(id<3.5?vec3(0.262,0.232,0.362):vec3(0.545,0.515,0.560)),Nn=id<0.5?vec3(0.56,0.50,0.74):(id<1.5?vec3(0.155,0.085,0.335):vec3(0.19,0.17,0.27));vec3 al=mix(D,Nn,uN)*(0.42+1.20*g);al=mix(al,al*vec3(1.16,1.02,0.84),smoothstep(0.45,0.70,n3(pl*6.0+id*11.0)));float ve=smoothstep(0.47,0.50,n3(vec3(pl.x*2.2+pl.z*3.1,pl.y*14.0+pl.x*2.0,pl.z*2.0)+id*5.0))*smoothstep(0.55,0.51,n3(vec3(pl.x*2.2+pl.z*3.1,pl.y*14.0+pl.x*2.0,pl.z*2.0)+id*5.0));al=mix(al,vec3(0.50,0.47,0.52),ve*0.30*smoothstep(0.35,0.6,g));al*=0.92+0.55*smoothstep(0.70,0.86,n3(pl*92.0+id))-0.50*smoothstep(0.70,0.86,n3(pl*71.0+id*3.0))-0.22*smoothstep(0.55,0.75,n3(pl*26.0+id*2.0));",
    "  float wet=1.0-smoothstep(0.004,0.030+0.012*g,p.y);al*=1.0-0.50*wet;vec3 L=normalize(vec3(-0.747,0.616,-0.251));float di=max(dot(n,L),0.0);float ao=0.45+0.55*smoothstep(-0.5,0.6,n.y);vec3 sun=mix(vec3(1.95,1.78,1.52),vec3(0.135,0.165,0.265),uN),sk=mix(vec3(0.30,0.36,0.46),vec3(0.020,0.024,0.048),uN);vec3 c=al*(sun*di+sk*ao);",
    "  vec3 r=reflect(rd,n);float F=0.04+0.96*pow(1.0-max(dot(-rd,n),0.0),5.0);c+=env(r)*F*mix(0.35,1.0,wet);c+=sun*pow(max(dot(r,L),0.0),mix(14.0,120.0,wet))*mix(0.028,0.45,wet);return c;}",
    "float rings(vec2 p){float h=0.0;for(int i=0;i<5;i++){vec4 a=uS[i],b=uSb[i];if(b.x<-1.0)continue;float r=length((p-a.xy)/vec2(a.z,a.w)),d=length(p-a.xy);h+=0.0042*sin(d*31.0-uT*2.3+float(i))*exp(-max(0.0,r-0.9)*2.1);}for(int j=0;j<6;j++){vec4 R=uRp[j];float age=uT-R.z;if(age>0.0&&age<7.0){float d=length(p-R.xy),rad=age*0.62;h+=R.w*0.62*exp(-pow((d-rad)/0.17,2.0))*sin((d-rad)*21.0)*exp(-age*0.45)*smoothstep(0.0,0.3,age);}}return h;}",
    "void main(){vec2 sp=(v*2.0-1.0)*vec2(uAsp,1.0)*uTan+vec2(uOx,0.0);float cp=cos(uPitch),sn=sin(uPitch);vec3 rd=vec3(sp.x,sp.y*cp+sn,cp-sp.y*sn);",         /* x across, y up, z ahead (level) */
    "  vec2 q=rd.xy/rd.z;vec3 col;float shore=-0.0079;",
    "  if(q.y>shore){col=scene(q,0.0,1.0);}",
    "  else{float D=uH/(-q.y);vec2 p=vec2(q.x*D,D);float foot=D*uPx*mix(1.0,1.0/max(-q.y,0.01),0.16);float ro,gu;vec2 s=wav(p,max(foot,0.008),ro,gu);vec3 O=vec3(0.0,uH,0.0),d3=normalize(vec3(q,1.0)),sn3,spl;float sid=-1.0,ts=1e9,near=0.0;",
    "    if(uStn>0.5&&D<16.0){ts=hitSt(O,d3,sn3,spl,sid);if(ts<D/d3.z*0.99999+0.03&&ts<1e8){vec3 P=O+d3*ts;if(P.y>-0.004){col=stone(P,sn3,spl,sid,d3);near=1.0;}}if(near<0.5){float e=0.011;s+=vec2(rings(p+vec2(e,0.0))-rings(p-vec2(e,0.0)),rings(p+vec2(0.0,e))-rings(p-vec2(0.0,e)))/(2.0*e)*vec2(1.0,-1.0)*0.9;}}",
    "    if(near<0.5){",
    /* one mirrored look for each of a few facets: their spread is what the eye cannot resolve, so far water is softly drawn and near water shows each wave */
    "    vec3 acc=vec3(0.0);float F=0.0;float g=sqrt(ro)+0.0015;float n1=h2(gl_FragCoord.xy+fract(uT)*61.0);",
    "    for(int k=0;k<5;k++){float u=(float(k)+n1)/5.0-0.5;vec2 f=s+vec2(0.55*sin(u*17.0+n1*6.28),u*3.1)*g;",
    "      float e=-q.y;float up=e+2.0*f.y*0.92;up=abs(up)+0.0004;float ac=q.x+2.0*f.x*e*1.6;",
    "      vec2 r=vec2(ac,up-2.0*uH/150.0*min(1.0,e/0.03)*0.0);float ct=clamp(e+f.y,0.012,1.0);float Fr=0.02+0.98*pow(1.0-min(ct*0.995,1.0),5.0);",
    "      acc+=scene(vec2(r.x,max(r.y,shore+0.0006)),1.5,0.0)*Fr;F+=Fr;}",
    "    acc/=5.0;F/=5.0;",
    /* what is seen through the surface: the lake's own green depth, lighter where the sun goes in */
    "    vec3 deep=mix(vec3(0.021,0.052,0.050),vec3(0.0026,0.0045,0.0098),uN);deep*=1.0+0.9*clamp(s.y*9.0,-0.5,1.0);",
    "    col=acc+deep*(1.0-F);",
    "    if(uStn>0.5&&D<16.0){vec3 P=vec3(p.x,0.001,p.y),wn=normalize(vec3(-s.x*0.8,1.0,s.y*0.8)),rr=reflect(d3,wn),n2,l2;rr.y=abs(rr.y);float i2,t2=hitSt(P,rr,n2,l2,i2);float ct=max(dot(-d3,wn),0.0),Fr=0.02+0.98*pow(1.0-ct,5.0);if(t2<1e8)col=stone(P+rr*t2,n2,l2,i2,rr)*max(Fr,0.10)+deep*(1.0-Fr);",
    "      float ao=1.0;for(int i=0;i<5;i++){vec4 a=uS[i],b=uSb[i];if(b.x<-1.0)continue;float r=length((p-a.xy)/vec2(a.z,a.w));ao*=mix(0.55,1.0,smoothstep(0.86,1.35,r));}col*=ao;}}",
        "    float edge=smoothstep(shore-0.0022,shore-0.0002,q.y);col=mix(col,col*0.45,edge*0.8);}",
    "  col=max(col,0.0);col=mix(col,col*(1.0+col/6.0)/(1.0+col)*1.06,uN);col=mix(1.055*pow(col,vec3(0.41667))-0.055,col*12.92,step(col,vec3(0.0031308)));col+=(h2(gl_FragCoord.xy)-0.5)/255.0;gl_FragColor=vec4(clamp(col,0.0,1.0),1.0);}"].join("\n");
  function sh(t, s) { var x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; }
  var pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr)); gl.useProgram(pr);
  var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); var lp = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(lp); gl.vertexAttribPointer(lp, 2, gl.FLOAT, false, 0, 0);
  var U = {}; ["tS", "tL", "tG", "tR", "tC", "uT", "uN", "uAsp", "uTan", "uOx", "uPitch", "uH", "uPx", "uSkyA", "uSkyE", "uLand", "uSc", "uGust", "uLamp", "uLB", "uStn"].forEach(function (n) { U[n] = gl.getUniformLocation(pr, n); });
  U.uS = gl.getUniformLocation(pr, "uS[0]"); U.uSb = gl.getUniformLocation(pr, "uSb[0]"); U.uRp = gl.getUniformLocation(pr, "uRp[0]");
  function tex(unit, im, pm) { var t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !!pm);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(function (q) { gl.texParameteri(gl.TEXTURE_2D, q[0], q[1]); }); return t; }
  tex(0, pics.sky, false); tex(1, pics.land, true); tex(2, pics.lamps, false); (function () { var c = document.createElement("canvas"); c.width = 1400; c.height = Math.round(1400 * pics.land.height / pics.land.width); var g = c.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(pics.land, 0, 0, c.width, c.height); tex(3, c, true); })(); gl.uniform1i(U.tR, 3); tex(4, pics.cloud, false); gl.uniform1i(U.tC, 4); gl.uniform1i(U.tS, 0); gl.uniform1i(U.tL, 1); gl.uniform1i(U.tG, 2);
  var M = pics.meta;
  gl.uniform1f(U.uSc, 0.8); gl.uniform1f(U.uH, 1.12); gl.uniform4f(U.uLand, M.land[0], 1 / (M.land[1] - M.land[0]), M.land[2], 1 / (M.land[3] - M.land[2]));
  gl.uniform4f(U.uLB, M.lb[0], 1 / (M.lb[1] - M.lb[0]), M.lb[2], 1 / (M.lb[3] - M.lb[2])); gl.uniform2f(U.uSkyA, M.sky.left, M.sky.drift); gl.uniform2f(U.uSkyE, M.sky.e0, M.sky.span);
  return { gl: gl, draw: function (t, night, gust, st) { gl.viewport(0, 0, cv.width, cv.height); gl.uniform1f(U.uAsp, cv.width / cv.height); gl.uniform1f(U.uTan, eye.tan); gl.uniform1f(U.uOx, eye.ox); gl.uniform1f(U.uPitch, eye.pitch); gl.uniform1f(U.uPx, 2 * eye.tan / cv.height);
    gl.uniform1f(U.uT, t); gl.uniform1f(U.uN, night); gl.uniform1f(U.uGust, gust || 0); gl.uniform1f(U.uLamp, M.lamp || 2.6); gl.uniform1f(U.uStn, st ? 1 : 0); if (st) { gl.uniform4fv(U.uS, st.a); gl.uniform4fv(U.uSb, st.b); gl.uniform4fv(U.uRp, st.r); } gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } };
}
