// ---------------------------------------------------------------------------------------------------------------------
// the shaders. Every surface is lit the same way: the moon (cool, from its direction), the sky's faint light from above,
// and the fires and lamps near it (each lamp's light falling off with distance, more on what faces it), then the haze
// of the night air, then a soft shoulder for the brightest light. Walls with windows draw them here: each floor's row of
// small windows (fewer on the ground floor), doors, a few lit by a lamp within, some shuttered, the rest dark.

var GLSL_HEAD = [
  '#ifdef GL_FRAGMENT_PRECISION_HIGH',
  'precision highp float;',
  '#else',
  'precision mediump float;',
  '#endif'
].join('\n');

var GLSL_COMMON = [
  'uniform vec3 u_cam;',
  'uniform vec3 u_moon;',
  'uniform vec3 u_moonCol;',
  'uniform vec3 u_amb;',
  'uniform vec3 u_fog;',
  'uniform vec3 u_fogK;',          // x: 1 / the haze's depth (m); y: how much the haze can hide; z: the sea's level
  'uniform float u_expo;',
  'uniform sampler2D u_cells;',
  'uniform sampler2D u_lamps;',
  'uniform vec4 u_cg;',            // the lamps' grid of cells: x0, y0, 1 / cell size, columns
  'uniform vec4 u_ct;',            // the cells' texture size (w, h), the lamps' texture size (w, h)
  'uniform vec4 u_lb;',            // the lamps' places: x0, y0, z0, unit (m)
  'uniform vec4 u_cn;',            // rows of cells, the lamps' strength, the windows' strength, 0
  'float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}',
  'float hash3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}',
  'float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);',
  '  return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);}',
  'float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*noise(p);p=p*2.03+vec2(1.7,9.2);a*=.5;}return s;}',
  'float b2(vec2 v){return dot(floor(v*255.+.5),vec2(256.,1.));}',
  // the light of the lamps near a point (wp, in the world) on a surface facing n; wrap: how far light wraps round
  'vec3 lampsAt(vec3 wp,vec3 n,float wrap){',
  '  vec2 c=floor((wp.xy-u_cg.xy)*u_cg.z);',
  '  vec3 sum=vec3(0.);',
  '  if(c.x<0.||c.y<0.||c.x>=u_cg.w||c.y>=u_cn.x)return sum;',
  '  float per=u_ct.z*.25;',
  '  for(int k=0;k<8;k++){',
  '    vec4 e=texture2D(u_cells,(vec2(c.x*8.+float(k),c.y)+.5)/u_ct.xy);',
  '    if(e.a<.5)break;',
  '    float id=b2(e.rg);',
  '    float ty=floor(id/per),tx=(id-ty*per)*4.;',
  '    vec4 a=texture2D(u_lamps,(vec2(tx,ty)+.5)/u_ct.zw);',
  '    vec4 b=texture2D(u_lamps,(vec2(tx+1.,ty)+.5)/u_ct.zw);',
  '    vec4 cc=texture2D(u_lamps,(vec2(tx+2.,ty)+.5)/u_ct.zw);',
  '    vec3 lp=vec3(u_lb.xy+vec2(b2(a.rg),b2(a.ba))*u_lb.w,u_lb.z+b2(b.rg)*.05);',
  '    float P=exp2(floor(b.b*255.+.5)/16.);',
  '    float R=b.a*510.;',
  '    vec3 d=lp-wp;',
  '    float d2=dot(d,d);',
  '    float f=max(0.,1.-d2/(R*R));',
  '    float ndl=clamp((dot(n,d)*inversesqrt(d2+1e-4)+wrap)/(1.+wrap),0.,1.);',
  '    sum+=cc.rgb*cc.rgb*(P*f*f*ndl/(d2+.8));',
  '  }',
  '  return sum*u_cn.y;',
  '}',
  'vec3 lightAt(vec3 wp,vec3 n,float wrap,float ao){',
  '  float m=max(dot(n,u_moon),0.);',
  '  return u_moonCol*m+u_amb*(.55+.45*n.z)*ao+lampsAt(wp,n,wrap);',
  '}',
  'vec3 finish(vec3 c,float dist){',
  '  float fog=(1.-exp(-dist*u_fogK.x))*u_fogK.y;',
  '  c=mix(c,u_fog,fog);',
  '  c=vec3(1.)-exp(-c*u_expo);',
  '  c=pow(c,vec3(1./2.2));',
  '  return c+(hash(gl_FragCoord.xy)-.5)/255.;',
  '}'
].join('\n');

// the surfaces by kind: plaster, mud brick, stone, a flat roof, tiles, wood, reed, an opening, gilding, cloth, glazed
// brick. uv in metres along the surface; base: the colour given (linear); returns the colour, and in spec the shine
var GLSL_MATERIAL = [
  'vec3 material(float kind,vec3 base,vec2 uv,out float spec){',
  '  spec=0.;',
  '  float big=fbm(uv*.35);',
  '  float fine=noise(uv*7.3)*.5+noise(uv*23.)*.5;',
  '  vec3 c=base*(.80+.32*big)*(.92+.14*fine);',
  '  if(kind<.5){',               // plaster: stains and patches, worn at the foot
  '    c*=.94+.10*smoothstep(.45,.7,fbm(uv*.9+3.1));',
  '  }else if(kind<1.5){',        // mud brick: courses of brick under a skin of mud
  '    vec2 q=vec2(uv.x/.36+.5*floor(uv.y/.11),uv.y/.11);',
  '    float j=step(.92,fract(q.x))+step(.86,fract(q.y));',
  '    c*=(1.-.10*min(j,1.))*(.92+.16*hash(floor(q)));',
  '  }else if(kind<2.5){',        // dressed stone: courses of blocks, each a little different, the joints dark
  '    float row=floor(uv.y/.56);',
  '    vec2 q=vec2(uv.x/(1.05+.35*hash(vec2(row,3.)))+.5*row,uv.y/.56);',
  '    vec2 fq=fract(q);',
  '    float j=smoothstep(.0,.035,fq.x)*smoothstep(1.,.965,fq.x)*smoothstep(0.,.05,fq.y)*smoothstep(1.,.95,fq.y);',
  '    c*=(.62+.38*j)*(.86+.24*hash(floor(q)));',
  '  }else if(kind<3.5){',        // a flat roof of beaten earth or plaster
  '    c*=.88+.18*noise(uv*2.1);',
  '  }else if(kind<4.5){',        // tiles: rows down the slope, each tile rounded
  '    float r=fract(uv.y/.28),t=fract(uv.x/.22+.5*floor(uv.y/.28));',
  '    c*=(.70+.30*sin(t*3.1416))*(.82+.18*smoothstep(0.,.25,r))*(.88+.2*hash(floor(vec2(uv.x/.22,uv.y/.28))));',
  '    spec=.08;',
  '  }else if(kind<5.5){',        // wood: boards and their grain
  '    float b=floor(uv.x/.19);',
  '    c*=(.78+.3*hash(vec2(b,1.)))*(.85+.15*noise(vec2(uv.x*40.,uv.y*1.5)))*(1.-.35*step(.94,fract(uv.x/.19)));',
  '  }else if(kind<6.5){',        // reed: thatch in streaks
  '    c*=.75+.35*noise(vec2(uv.x*30.,uv.y*2.));',
  '  }else if(kind<7.5){',        // an opening: dark within
  '    c=base;',
  '  }else if(kind<8.5){',        // gilding: shines
  '    c=base*(.9+.2*fine);spec=.9;',
  '  }else if(kind<9.5){',        // cloth
  '    c*=.9+.1*noise(uv*40.);',
  '  }else{',                     // glazed brick: courses, a glaze that shines a little
  '    vec2 q=vec2(uv.x/.33+.5*floor(uv.y/.085),uv.y/.085);',
  '    float j=step(.93,fract(q.x))+step(.85,fract(q.y));',
  '    c*=(1.-.32*min(j,1.))*(.85+.25*hash(floor(q)));',
  '    spec=.35;',
  '  }',
  '  return c;',
  '}'
].join('\n');

var VS_BOX = [
  'attribute vec4 a_c;',          // the unit block's corner: x, y (-.5 or .5), its height (0 foot, 1 top of the wall, 2 top of the parapet, 3 the roof's ridge), inset
  'attribute vec4 a_n;',          // its face's normal (a roof's slope: its direction), the face (0-3 walls, 4 roof, 5 gable, 6 slope, 8-11 parapets within, 12-15 their tops)
  'attribute vec4 a_i0;',         // the block: x, y, foot, turn
  'attribute vec4 a_i1;',         // its width, depth, height, roof's height
  'attribute vec4 a_i2;',         // its walls' colour and kind
  'attribute vec4 a_i3;',         // its roof's colour and kind
  'attribute vec4 a_i4;',         // its parapets' heights (cm)
  'attribute vec4 a_i5;',         // its style of windows, a number of its own, how far it is sunk (dm), flags
  'uniform mat4 u_vp;',
  'uniform vec3 u_cam;',
  'varying vec3 v_rel;',
  'varying vec3 v_n;',
  'varying vec4 v_uv;',
  'varying vec4 v_col;',
  'varying vec4 v_par;',
  'void main(){',
  '  float face=a_n.w;',
  '  float side=mod(face,4.);',
  '  float par=dot(a_i4,vec4(equal(vec4(side),vec4(0.,1.,2.,3.))))*.01;',
  '  float w=a_i1.x,d=a_i1.y,h=a_i1.z,rh=a_i1.w,sink=a_i5.z*.1;',
  '  vec2 hs=vec2(w,d)*.5;',
  '  vec2 lc=a_c.xy*vec2(w,d)-sign(a_c.xy)*(a_c.w*min(.4,min(w,d)*.2));',
  '  float zr=a_c.z;',
  '  float z=zr<.5?-sink:(zr<1.5?h:(zr<2.5?h+par:h+rh));',
  '  vec3 n=a_n.xyz;',
  '  if(face>5.5&&face<6.5){float span=abs(a_n.x)*hs.x+abs(a_n.y)*hs.y;n=normalize(vec3(a_n.xy*rh,span));}',
  '  float c=cos(a_i0.w),s=sin(a_i0.w);',
  '  vec3 world=vec3(a_i0.xy+vec2(lc.x*c-lc.y*s,lc.x*s+lc.y*c),a_i0.z+z);',
  '  v_rel=world-u_cam;',
  '  v_n=vec3(n.x*c-n.y*s,n.x*s+n.y*c,n.z);',
  '  float u=side<.5?lc.x+hs.x:(side<1.5?lc.y+hs.y:(side<2.5?hs.x-lc.x:hs.y-lc.y));',
  '  float L=(side<.5||(side>1.5&&side<2.5))?w:d;',
  '  bool flatish=(face>3.5&&face<4.5)||(face>5.5&&face<6.5)||face>11.5;',
  '  if(face>4.5&&face<5.5){u=lc.y+hs.y;L=d;}',
  '  v_uv=vec4(flatish?lc.x:u,flatish?lc.y:z,L,h);',
  '  v_col=(face>3.5&&face<4.5)||(face>5.5&&face<6.5)?a_i3:a_i2;',
  '  v_par=vec4(a_i5.x,a_i5.y,face,a_i5.w);',
  '  gl_Position=u_vp*vec4(v_rel,1.);',
  '}'
].join('\n');

var FS_BOX = [
  GLSL_HEAD, GLSL_COMMON, GLSL_MATERIAL,
  'uniform sampler2D u_sty;',
  'uniform vec2 u_styN;',          // rows of styles, 0
  'varying vec3 v_rel;',
  'varying vec3 v_n;',
  'varying vec4 v_uv;',
  'varying vec4 v_col;',
  'varying vec4 v_par;',
  'vec4 sty(float row,float i){return texture2D(u_sty,vec2((i+.5)/16.,(row+.5)/u_styN.x));}',
  // the windows and doors of a wall: emission (rgb) and how far the place is an opening (a)
  'vec4 openings(float row,float seed,float face,vec2 uv,float L,float H,inout vec3 base,inout float kind){',
  '  vec4 S0=sty(row,0.),S1=sty(row,1.),S2=sty(row,2.),S3=sty(row,3.),S4=sty(row,4.);',
  '  float hw=hash(vec2(seed,face+.37)),h2=hash(vec2(seed+1.3,face)),h3=hash(vec2(face,seed+7.1));',
  '  float st=S0.x*8.;',
  '  float ww=mix(S0.y,S0.z,hw)*2.,wh=ww*mix(S0.w,S1.x,h2)*3.,sp=max(ww+1.,mix(S1.y,S1.z,h3)*8.);',
  '  float u=uv.x,v=uv.y;',
  '  if(L<2.2||H<2.3||v<0.||v>H-.3)return vec4(0.);',
  '  float glow=pow(hash(vec2(seed*.71,3.3)),1.4);',
  '  float litP=S2.y*(.25+1.6*glow);',
  '  float f=floor(v/st);',
  '  float floors=max(1.,floor((H+.4)/st));',
  '  if(f>=floors)return vec4(0.);',
  '  float i,uc,x0,x1,y0,y1,what=0.;',     // what: 0 window, 1 door, 2 shop
  '  float hi;',
  '  if(S4.y>.5&&f<.5){',
  '    float k=max(1.,floor(L/mix(3.6,5.,hw))),sw=L/k;',
  '    i=floor(u/sw);uc=(i+.5)*sw;',
  '    hi=hash3(vec3(seed,face*7.+i,9.));',
  '    float ow=min(sw-.7,mix(2.,2.9,hi)),oh=min(min(st-.45,H-.4),mix(2.3,2.7,h2));',
  '    if(ow<1.)return vec4(0.);',
  '    x0=uc-ow*.5;x1=uc+ow*.5;y0=.25;y1=oh;what=2.;',
  '  }else{',
  '    float n=floor((L-.6)/sp);',
  '    if(n<1.){n=1.;sp=L;}',
  '    float off=(L-n*sp)*.5+sp*.5;',
  '    i=clamp(floor((u-off)/sp+.5),0.,n-1.);',
  '    uc=off+i*sp;',
  '    hi=hash3(vec3(seed,face*7.+i,f));',
  '    float nd=floor(L/mix(S3.x*32.,S3.y*32.,h2)+hash(vec2(seed,face+5.))*.8);',
  '    if(f<.5&&hash3(vec3(face,i,seed+2.))<nd/n){',
  '      float dw=min(sp-.6,mix(1.,1.5,hi)),dh=min(min(st-.5,H-.4),mix(2.,2.4,h3));',
  '      if(dw<.7||dh<1.7)return vec4(0.);',
  '      x0=uc-dw*.5;x1=uc+dw*.5;y0=0.;y1=dh;what=1.;',
  '    }else{',
  '      if(hi>=(f<.5?S1.w:S2.x))return vec4(0.);',
  '      float sill=f*st+(f<.5?S3.w*4.:.95);',
  '      float top=min(min(sill+wh*(f<.5?S4.x*2.:1.),f*st+st-.35),H-.35);',
  '      if(top-sill<.35)return vec4(0.);',
  '      x0=uc-ww*.5;x1=uc+ww*.5;y0=sill;y1=top;',
  '    }',
  '  }',
  '  float jit=(hash(vec2(i,seed))-.5)*.24;',
  '  x0+=jit;x1+=jit;',
  '  if(u<x0-.07||u>x1+.07||v<y0-.09||v>y1+.06)return vec4(0.);',
  // a sill below, a lintel above: a frame of the wall's own stuff, a little lighter
  '  if(u<x0||u>x1||v<y0||v>y1){base*=1.12;return vec4(0.);}',
  '  float rv=min(min(u-x0,x1-u),min(v-y0,y1-v));',
  '  float l=hash3(vec3(seed+3.,face*13.+i,f+.5));',
  '  float pLit=what>1.5?S4.z:(what>.5?S3.z*(.25+1.6*glow):litP);',
  '  float reveal=smoothstep(.0,.16,rv);',
  '  if(l<pLit){',
  '    float nl=max(1.,floor(S4.w*8.+.5));',
  '    float ci=floor(hash(vec2(l*91.,seed))*nl);',
  '    vec3 lc=sty(row,6.+ci).rgb;lc*=lc;',
  '    float E=S2.w*4.*mix(.45,1.3,hash(vec2(seed*3.1,i+f)))*(what>.5?1.3:1.);',
  '    float lat=1.;',
  '    if(what<.5&&hash(vec2(i*1.7,seed+f))<.55){vec2 g=fract(vec2(u-x0,v-y0)/.13);lat=1.-.55*step(.82,max(g.x,g.y));}',
  '    float grad=.55+.45*smoothstep(y1,y0+(y1-y0)*.2,v);',
  '    kind=7.;base=vec3(.012);',
  '    return vec4(lc*E*grad*lat*(.25+.75*reveal),1.);',
  '  }',
  '  if(what<.5&&l<pLit+(1.-pLit)*S2.z){',  // a shutter, closed
  '    vec4 sc=sty(row,5.);',
  '    base=sc.rgb*sc.rgb*mix(.75,1.25,hash(vec2(i,f+seed)));kind=5.;',
  '    return vec4(0.,0.,0.,.4);',
  '  }',
  '  if(what>.5&&what<1.5){base=vec3(.11,.075,.05)*mix(.7,1.2,hi);kind=5.;return vec4(0.,0.,0.,.5);}',
  '  kind=7.;base=vec3(.012)*(.4+.6*reveal);',
  '  return vec4(0.,0.,0.,1.);',
  '}',
  'void main(){',
  '  vec3 n=normalize(v_n);',
  '  if(!gl_FrontFacing)n=-n;',
  '  vec3 wp=v_rel+u_cam;',
  '  float face=v_par.z;',
  '  float kind=floor(v_col.a*255.+.5);',
  '  vec3 base=v_col.rgb*v_col.rgb;',
  '  vec4 em=vec4(0.);',
  '  float row=floor(v_par.x+.5);',
  '  if(face<3.5&&row>.5)em=openings(row,v_par.y,face,v_uv.xy,v_uv.z,v_uv.w,base,kind);',
  '  float spec;',
  '  vec3 alb=kind>6.5&&kind<7.5?base:material(kind,base,v_uv.xy,spec);',
  '  if(kind>6.5&&kind<7.5)spec=0.;',
  '  float ao=face<3.5?mix(.55,1.,smoothstep(-.2,2.2,v_uv.y)):1.;',
  '  vec3 lit=lightAt(wp,n,.15,ao)*ao;',
  '  vec3 c=alb*lit+em.rgb*u_cn.z;',
  '  if(spec>0.){vec3 vd=normalize(-v_rel);vec3 hv=normalize(u_moon+vd);c+=u_moonCol*spec*pow(max(dot(n,hv),0.),40.)*.6;}',
  '  if(face<3.5&&floor(v_par.w+.5)>1.5)c=alb*lit+base*vec3(1.,.62,.32)*1.6*u_cn.z;',  // a wall lit from within (the arcades)
  '  gl_FragColor=vec4(finish(c,length(v_rel)),1.);',
  '}'
].join('\n');

var VS_SHAPE = [
  'attribute vec3 a_p;',
  'attribute vec4 a_nl;',          // normal (bytes), lamplight (0..1 of 2.55)
  'attribute vec4 a_ck;',          // colour (sRGB bytes), kind
  'attribute vec2 a_uv;',
  'uniform mat4 u_vp;',
  'uniform vec3 u_cam;',
  'varying vec3 v_rel;',
  'varying vec3 v_n;',
  'varying vec4 v_ck;',
  'varying vec3 v_uvl;',
  'void main(){',
  '  v_rel=a_p-u_cam;',
  '  v_n=a_nl.xyz;',
  '  v_ck=a_ck;',
  '  v_uvl=vec3(a_uv,a_nl.w);',
  '  gl_Position=u_vp*vec4(v_rel,1.);',
  '}'
].join('\n');

var FS_SHAPE = [
  GLSL_HEAD, GLSL_COMMON, GLSL_MATERIAL,
  'varying vec3 v_rel;',
  'varying vec3 v_n;',
  'varying vec4 v_ck;',
  'varying vec3 v_uvl;',
  'void main(){',
  '  vec3 n=normalize(v_n);',
  '  if(!gl_FrontFacing)n=-n;',
  '  vec3 wp=v_rel+u_cam;',
  '  float kind=floor(v_ck.a*255.+.5);',
  '  vec3 base=v_ck.rgb*v_ck.rgb;',
  '  float spec;',
  '  vec3 alb=material(kind,base,v_uvl.xy,spec);',
  '  vec3 c=alb*lightAt(wp,n,.15,1.);',
  '  if(kind>6.5&&kind<7.5){float l=v_uvl.z*2.55;c=base*(l>0.?l*1.4*u_cn.z:.15);}',
  '  if(spec>0.){vec3 vd=normalize(-v_rel);vec3 hv=normalize(u_moon+vd);c+=u_moonCol*spec*pow(max(dot(n,hv),0.),40.)*.6+lampsAt(wp,reflect(-vd,n),0.)*spec*.5;}',
  '  gl_FragColor=vec4(finish(c,length(v_rel)),1.);',
  '}'
].join('\n');

var VS_GROUND = [
  'attribute vec3 a_p;',
  'attribute vec4 a_ns;',          // normal (bytes), sand
  'uniform mat4 u_vp;',
  'uniform vec3 u_cam;',
  'uniform float u_drop;',         // the far land, where the town's own ground lies over it, is dropped a little below it
  'uniform vec4 u_box;',
  'varying vec3 v_rel;',
  'varying vec4 v_ns;',
  'void main(){',
  '  vec3 p=a_p;',
  '  if(u_drop>0.&&p.x>u_box.x&&p.x<u_box.z&&p.y>u_box.y&&p.y<u_box.w)p.z-=u_drop;',
  '  v_rel=p-u_cam;',
  '  v_ns=a_ns;',
  '  gl_Position=u_vp*vec4(v_rel,1.);',
  '}'
].join('\n');

var FS_GROUND = [
  GLSL_HEAD, GLSL_COMMON,
  'uniform vec3 u_soil;',
  'uniform vec3 u_sand;',
  'uniform vec3 u_grass;',
  'uniform vec3 u_rock;',
  'uniform vec4 u_gp;',            // grass's share, snow's height, sand's reach above the water, the far land's own soil from (m)
  'uniform vec3 u_farSoil;',
  'varying vec3 v_rel;',
  'varying vec4 v_ns;',
  'void main(){',
  '  vec3 n=normalize(v_ns.xyz);',
  '  vec3 wp=v_rel+u_cam;',
  '  float d=length(v_rel);',
  '  vec2 q=wp.xy;',
  '  float big=fbm(q/60.),mid=fbm(q/9.),fine=noise(q*1.7)*.5+noise(q*6.1)*.5;',
  '  vec3 soil=mix(u_soil,u_farSoil,smoothstep(u_gp.w*.8,u_gp.w,length(wp.xy)));',
  '  vec3 c=soil*(.78+.4*big)*(.88+.22*mid);',
  '  float grass=smoothstep(.5-u_gp.x*.35,.62-u_gp.x*.35,fbm(q/38.+4.))*smoothstep(.55,.8,n.z);',
  '  c=mix(c,u_grass*(.8+.4*mid),grass);',
  '  float sand=max(v_ns.w,1.-smoothstep(u_fogK.z+u_gp.z*.6,u_fogK.z+u_gp.z,wp.z));',
  '  c=mix(c,u_sand*(.85+.25*mid),clamp(sand,0.,1.));',
  '  float rock=1.-smoothstep(.62,.84,n.z+.1*(mid-.5));',
  '  c=mix(c,u_rock*(.7+.5*fbm(q/6.+vec2(wp.z/4.,0.))),rock);',
  '  if(u_gp.y>0.){float snow=smoothstep(u_gp.y,u_gp.y+120.,wp.z+80.*(big-.5))*smoothstep(.55,.75,n.z);c=mix(c,vec3(.62,.65,.72),snow);}',
  '  c*=.9+.2*fine*(1.-smoothstep(30.,200.,d));',
  '  if(wp.z<u_fogK.z)c*=.4;',
  '  vec3 col=c*lightAt(wp,n,.25,1.);',
  '  gl_FragColor=vec4(finish(col,d),1.);',
  '}'
].join('\n');

// the sky: the night's colour from the horizon up, stars (a few brighter, all still), a faint river of stars, the moon
// and its halo; drawn behind everything from each point's direction
var GLSL_SKY = [
  'uniform vec3 u_skyLo;',
  'uniform vec3 u_skyHi;',
  'vec3 skyCol(vec3 dir){',
  '  float e=max(dir.z,0.);',
  '  vec3 c=mix(u_skyLo,u_skyHi,pow(e,.45));',
  '  vec3 p=dir*260.;',
  '  vec3 cell=floor(p);',
  '  float r=hash3(cell);',
  '  if(r>.82){vec3 sp=cell+.5+.38*(vec3(hash3(cell+1.3),hash3(cell+7.1),hash3(cell+3.7))-.5);',
  '    float s=smoothstep(.10,0.,length(p-sp))*pow((r-.82)/.18,3.)*1.6;',
  '    c+=s*mix(vec3(1.,.86,.7),vec3(.75,.85,1.),hash3(cell+9.))*smoothstep(0.,.12,dir.z);}',
  '  float band=exp(-pow(dot(dir,normalize(vec3(.55,-.35,.76))),2.)*18.);',
  '  c+=vec3(.010,.012,.018)*band*(.5+fbm(dir.xy*9.+dir.z*3.))*smoothstep(0.,.2,dir.z);',
  '  float md=dot(dir,u_moon);',
  '  c+=u_moonCol*(smoothstep(.99985,.99993,md)*9.+pow(max(md,0.),60.)*.10+pow(max(md,0.),6.)*.018);',
  '  return c;',
  '}'
].join('\n');

var VS_SKY = [
  'attribute vec2 a_p;',
  'uniform mat4 u_ivp;',
  'varying vec3 v_dir;',
  'void main(){',
  '  vec4 w=u_ivp*vec4(a_p,1.,1.);',
  '  v_dir=w.xyz/w.w;',
  '  gl_Position=vec4(a_p,.9999,1.);',
  '}'
].join('\n');

var FS_SKY = [
  GLSL_HEAD, GLSL_COMMON, GLSL_SKY,
  'varying vec3 v_dir;',
  'void main(){',
  '  vec3 dir=normalize(v_dir);',
  '  vec3 c=skyCol(dir);',
  '  c=mix(c,u_fog,(1.-smoothstep(0.,.10,dir.z))*u_fogK.y);',
  '  c=vec3(1.)-exp(-c*u_expo);',
  '  gl_FragColor=vec4(pow(c,vec3(1./2.2))+(hash(gl_FragCoord.xy)-.5)/255.,1.);',
  '}'
].join('\n');

// the water: dark, and as glass, it gives back the sky and the moon (a path of light broken by ripples), and near the
// fires their glow
var VS_WATER = [
  'attribute vec2 a_p;',
  'uniform mat4 u_vp;',
  'uniform vec3 u_cam;',
  'uniform float u_sea;',
  'uniform float u_size;',
  'varying vec3 v_rel;',
  'void main(){',
  '  vec3 p=vec3(u_cam.xy+a_p*u_size,u_sea);',
  '  v_rel=p-u_cam;',
  '  gl_Position=u_vp*vec4(v_rel,1.);',
  '}'
].join('\n');

var FS_WATER = [
  GLSL_HEAD, GLSL_COMMON, GLSL_SKY,
  'varying vec3 v_rel;',
  'void main(){',
  '  vec3 wp=v_rel+u_cam;',
  '  float d=length(v_rel);',
  '  vec3 vd=v_rel/d;',
  '  vec2 q=wp.xy;',
  '  float fade=1.-smoothstep(40.,900.,d);',
  '  vec2 g=vec2(noise(q*.35)-noise(q*.35+vec2(3.7,1.1)),noise(q*.31+vec2(5.,2.))-noise(q*.31+vec2(1.,8.)))*.7',
  '        +vec2(noise(q*1.9)-.5,noise(q*1.7+9.)-.5)*.6*fade;',
  '  vec3 n=normalize(vec3(g*.09,1.));',
  '  vec3 r=reflect(vd,n);',
  '  r.z=abs(r.z);',
  '  float cosi=max(-vd.z,0.);',
  '  float fr=.02+.98*pow(1.-cosi,5.);',
  '  vec3 sky=skyCol(r);',
  '  float glint=pow(max(dot(r,u_moon),0.),900.)*40.+pow(max(dot(r,u_moon),0.),120.)*1.2;',
  '  vec3 c=vec3(.003,.005,.008)+sky*fr+u_moonCol*glint*fr;',
  '  vec3 l=lampsAt(wp+vec3(0.,0.,.3),vec3(0.,0.,1.),0.);',
  '  c+=l*(.05+.25*fr);',
  '  gl_FragColor=vec4(finish(c,d),1.);',
  '}'
].join('\n');

// trees as upright cards, two crossed (so a tree has body from every side), cut from pictures made at the start
var VS_TREE = [
  'attribute vec3 a_q;',           // the card's corner: across (-.5..5), up (0..1), which card (0 or 1)
  'attribute vec4 a_t0;',          // the tree: x, y, z, height
  'attribute vec4 a_t1;',          // width (x height), turn, its picture's place in the sheet (u, v of its cell)
  'uniform mat4 u_vp;',
  'uniform vec3 u_cam;',
  'uniform vec2 u_cell;',          // a cell's size in the sheet
  'varying vec3 v_rel;',
  'varying vec2 v_uv;',
  'varying vec3 v_n;',
  'void main(){',
  '  float a=a_t1.y+a_q.z*1.5708;',
  '  vec2 ax=vec2(cos(a),sin(a));',
  '  float wid=a_t0.w*a_t1.x;',
  '  vec3 p=vec3(a_t0.xy+ax*a_q.x*wid,a_t0.z+a_q.y*a_t0.w);',
  '  v_rel=p-u_cam;',
  '  v_uv=a_t1.zw+vec2(a_q.x+.5,1.-a_q.y)*u_cell;',
  '  v_n=normalize(vec3(ax*a_q.x*1.6,a_q.y*1.2-.2));',
  '  gl_Position=u_vp*vec4(v_rel,1.);',
  '}'
].join('\n');

var FS_TREE = [
  GLSL_HEAD, GLSL_COMMON,
  'uniform sampler2D u_tex;',
  'varying vec3 v_rel;',
  'varying vec2 v_uv;',
  'varying vec3 v_n;',
  'void main(){',
  '  vec4 t=texture2D(u_tex,v_uv);',
  '  if(t.a<.5)discard;',
  '  vec3 wp=v_rel+u_cam;',
  '  vec3 n=normalize(v_n);',
  '  vec3 base=t.rgb*t.rgb;',
  '  vec3 c=base*lightAt(wp,n,.6,1.);',
  '  gl_FragColor=vec4(finish(c,length(v_rel)),1.);',
  '}'
].join('\n');

// the flames: a small bright core and a soft glow round it, each turned to the eye; their likenesses in the water
var VS_FLAME = [
  'attribute vec2 a_q;',
  'attribute vec4 a_f0;',          // x, y, z, size
  'attribute vec4 a_f1;',          // colour (bytes), flicker
  'uniform mat4 u_vp;',
  'uniform vec3 u_cam;',
  'uniform vec2 u_ax;',            // the screen's right, in the world (x, y)
  'uniform float u_mirror;',
  'uniform float u_sea;',
  'varying vec2 v_q;',
  'varying vec4 v_c;',
  'varying float v_d;',
  'void main(){',
  '  vec3 c=a_f0.xyz;',
  '  if(u_mirror>.5)c.z=2.*u_sea-c.z;',
  '  vec3 rel=c-u_cam;',
  '  float d=length(rel);',
  '  float s=a_f0.w*(1.+d*.004)*(u_mirror>.5?1.:1.);',
  '  vec3 up=u_mirror>.5?vec3(0.,0.,3.2):vec3(0.,0.,1.);',
  '  vec3 p=rel+vec3(u_ax*a_q.x*s,0.)+up*a_q.y*s;',
  '  v_q=a_q;',
  '  v_c=a_f1;',
  '  v_d=d;',
  '  gl_Position=u_vp*vec4(p,1.);',
  '}'
].join('\n');

var FS_FLAME = [
  GLSL_HEAD,
  'uniform vec3 u_fog;',
  'uniform vec3 u_fogK;',
  'uniform float u_mirror;',
  'uniform float u_gain;',
  'varying vec2 v_q;',
  'varying vec4 v_c;',
  'varying float v_d;',
  'void main(){',
  '  float r=length(v_q);',
  '  float core=smoothstep(.22,.0,r);',
  '  float halo=exp(-r*r*7.)*.35;',
  '  float a=core+halo;',
  '  if(u_mirror>.5){a*=(.55+.45*sin(v_q.y*23.+v_c.a*40.))*smoothstep(1.,.3,abs(v_q.y))*.45;}',
  '  vec3 col=v_c.rgb*v_c.rgb;',
  '  col=mix(col,vec3(1.,.93,.8),core*.6);',
  '  float fog=(1.-exp(-v_d*u_fogK.x))*u_fogK.y;',
  '  gl_FragColor=vec4(col*a*u_gain*(1.-fog),1.);',
  '}'
].join('\n');
