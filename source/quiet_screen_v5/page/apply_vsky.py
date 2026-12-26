"""The Quiet Screen: the night sky of the starlit city (Velaris, place "city"). apply_vsky.py IN.html OUT.html
Only for that place, by Night; every other place and every Day is drawn exactly as before.
- a river of stars with depth: it rises beside the domed house on the left and crosses above the words, up to the right: a pale core with a
  little warmth in it, dark lanes of dust, grains of stars;
- a crescent moon on the left, in the free part of the sky (apply_moon.py finds the place), and its path on the water;
- the night itself a deep blue, with hardly any northern lights; no purple (the owner's word on the version before: "a lot of purple hues")."""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        sys.exit('expected %d, found %d: %r' % (n, c, old[:100]))
    s = s.replace(old, new)
rep('"vec3 aurora(float az,float el,float refl){', '''/* the starlit city's own sky (uVe: whether it is that city by night; where its river of stars rises: bearing and height; which way it leans) */
"uniform vec4 uVe;uniform float uVs;",
/* a field of stars on a net of sz points a radian: few bright, many faint */
"float stf(vec2 a,float sz,float few,float sd){vec2 g=a*sz,ig=floor(g);float h=h21(ig+sd);if(h<few)return 0.0;vec2 o=vec2(fract(h*57.31),fract(h*91.73))*0.6-0.3,f=fract(g)-0.5-o;",
"  float m=fract(h*713.7);return exp(-dot(f,f)*26.0)*(0.16+0.84*m*m*m);}",
"vec3 velsky(vec3 c,float az,float el,float refl){vec2 q=vec2(az-uVe.y,el-uVe.z),ld=vec2(cos(uVe.w),sin(uVe.w));",
/* the river of stars, leaning to the right; al: along it, ac: across it; it wanders a little, and widens */
"  float al=dot(q,ld),ac=dot(q,vec2(-ld.y,ld.x))+0.013*sin(al*10.0+0.6),w=0.047+0.060*max(al,0.0),d=ac/w;",
"  float bd=exp(-d*d*0.72)*smoothstep(-0.12,0.06,al);",
"  if(bd>0.004){vec4 n1=texture2D(tN,vec2(al*1.35+0.41,ac*2.6+0.13)),n2=texture2D(tN,vec2(al*4.2+0.09,ac*6.4+0.71)),n3=texture2D(tN,vec2(al*9.7+0.57,ac*12.0+0.27));",
"    float cl=0.20+1.10*n1.r+0.85*(n2.g-0.5)+0.55*(n3.r-0.5);",
/* the dark lanes of dust that run down its middle */
"    float rf=exp(-pow((d-0.10+2.3*(n1.g-0.5)+0.9*(n2.b-0.5))/0.27,2.0))*(0.45+1.0*n2.r)*smoothstep(1.7,0.4,abs(d));",
"    float co=exp(-d*d*2.2),lm=bd*max(cl,0.0)*(1.0-0.88*clamp(rf,0.0,1.0));",
"    vec3 mc=mix(vec3(0.10,0.21,0.50),vec3(0.70,0.80,1.0),clamp(co*cl*1.10,0.0,1.0));",
"    mc=mix(mc,vec3(1.0,0.85,0.68),0.50*co*smoothstep(0.42,0.80,n1.b));",
"    c=scr(c,mc*lm*uVs*(1.0-0.45*refl));",
"    if(refl<0.5)c+=vec3(0.86,0.91,1.0)*bd*(stf(vec2(az,el),620.0,0.90,3.0)*0.62+stf(vec2(az,el),380.0,0.94,9.0)*0.85);}",
/* and stars over the whole sky, thinner toward the far shore, where the air is thicker */
"  if(refl<0.5){float up=smoothstep(0.02,0.16,el);c+=vec3(0.90,0.94,1.0)*up*(stf(vec2(az,el),300.0,0.965,1.0)*0.95+stf(vec2(az,el),520.0,0.955,5.0)*0.42);}",
"  return c;}",
"vec3 aurora(float az,float el,float refl){''')
rep('''birds(c,az,el);}else if(E<0.5){float d=(el-(uRv.x+uRv.y*az))/uRv.z;float band=exp(-d*d);",''',
    '''birds(c,az,el);}else if(E<0.5){float d=(el-(uRv.x+uRv.y*az))/uRv.z;float band=uVe.x>0.5?0.0:exp(-d*d);",
"    if(uVe.x>0.5){c=velsky(c,az,el,refl);if(uMn.w>0.0){float dv=acos(clamp(dot(w,uMn.xyz),-1.0,1.0));c=scr(c,cSt*(exp(-dv*11.0)*0.08+exp(-dv*42.0)*0.10)*uMn.w);}}",''')
rep('''"    if(E>0.5){vec3 hm=normalize(uMn.xyz-rd);''', '''"    if(uMn.w>0.0){vec3 hm=normalize(uMn.xyz-rd);''')
rep('mw=dy?0:E?(night?1:0.72):0;', 'VS=dy||!H.skyOf?null:H.skyOf(),mw=dy?0:E||VS?(night?1:0.72):0;')
rep('E||dy?0:(night?0.62:0.16))', 'E||dy?0:VS?(night?0.10:0.04):(night?0.62:0.16));gl.uniform4f(UM.uVe,VS?1:0,VS?VS[0]:0,VS?VS[1]:0,VS?VS[2]:0);gl.uniform1f(UM.uVs,night?0.60:0.26)')
rep('"uAu","uAv","uW","uDy"', '"uAu","uAv","uVe","uW","uDy","uVs"')
# the crescent moon: first as in the elven night; apply_moon.py then hangs it in the free part of the sky
rep('if(WD&&WD.elven){var y0=','var VL=false;if(WD&&(WD.elven||(H.skyOf&&H.skyOf()))){var y0=')
rep('[0,-0.05,0.05,-0.09,0.10,0.54,0.49,0.59].forEach(function(dx)','(VL?[-0.125]:[0,-0.05,0.05,-0.09,0.10,0.54,0.49,0.59]).forEach(function(dx)')
rep('if(E)put([0,0,-1],6,1,0.5,','put([0,0,-1],6,1,0.5,')          # its disc: drawn only where a moon is up (uMn.w)
rep('me=Math.max(Math.asin(md[1]),tp+0.0165*2.6)','me=Math.max(Math.asin(md[1]),tp+0.0165*(VL?1.7:2.6))')
# which place has this sky, and where its river of stars rises, as the eye sees it (radians)
rep('''    land:function(w){var p=placeNow();if(p)return p.world&&p.world!==w?null:placeLand(p);''',
    '''    skyOf:function(){var p=placeNow();return p&&p.id==="city"?(innerWidth>innerHeight*1.15?VPEAK:VPEAKN):null;},
    land:function(w){var p=placeNow();if(p)return p.world&&p.world!==w?null:placeLand(p);''')
rep('  function placeStore(v){', '  var VPEAK=[0.166,0.061,1.08],VPEAKN=[0.020,0.090,1.36];   /* the starlit city: where its river of stars rises, and how it leans (radians): on a wide screen beside the words, on a tall one over the peak */\n  function placeStore(v){')
# the night itself: a deeper blue, for Velaris only
rep('var STARSKY=[', '''var VELSKY={skyHi:"#040a1c",skyLo:"#17305f",haze:"#2f4c80",hill:"#060b18",water:"#040a19",mist:"#223a63",star:"#f4f8ff",
  auroraA:"#2f6fb8",auroraB:"#79b8dc",city:"#ffcb80",wisp:"#d3e2ff"};
var STARSKY=[''')
rep('''    /* by day, a city with its picture in the sun brings the day's sky and water (3.2) */''',
    '''    if(n&&w==="starlit"&&pl&&pl.id==="city")STARSKY.forEach(function(k){full[k]=VELSKY[k];imp[k]=1;});   /* Velaris: its own deeper night */
    /* by day, a city with its picture in the sun brings the day's sky and water (3.2) */''')

# the lamps' gold on the water: how each light of the city runs down the lake toward the eye, laid in the fourth part of its lights' picture
rep('''  /* 4.7: a grey picture (the clouds) as a one-channel texture, smoothed at every distance */''',
    '''  /* the starlit city: its lights' picture, and in its fourth part the gold each light pours down the water toward the eye. A lamp's image in water
     that moves is no point: it is a column, bright where the still water would show it, fading toward the eye. el: the picture's top and foot (degrees) */
  function texGold(g,img,el){var w=img.naturalWidth||img.width,h=img.naturalHeight||img.height,c=document.createElement("canvas");c.width=w;c.height=h;var x=c.getContext("2d");x.drawImage(img,0,0);
    var D=x.getImageData(0,0,w,h),p=D.data,q=(el[0]-el[1])/h,a1=Math.exp(-q/4.8),a2=Math.exp(-q/0.22),B=new Float32Array(w*h),F=new Float32Array(w*h),i,y,o,s,l,e;
    for(y=0;y<h;y++){e=el[0]-(y+0.5)*q;if(e<-0.75)continue;e=0.07+1.5*Math.exp(-Math.max(e,0));
      for(i=0;i<w;i++){o=(y*w+i)*4;l=(p[o]*0.45+p[o+1]*0.45+p[o+2]*0.1)/255-GOLD0;B[y*w+i]=l>0?l*l*e:0;}}
    for(i=0;i<w;i++){for(s=0,y=h-1;y>=0;y--){o=y*w+i;s=s*a1+B[o]*(1-a1);F[o]=s;}for(s=0,y=0;y<h;y++){o=y*w+i;s=s*a2+B[o]*(1-a1);F[o]+=s*a2;}}
    for(o=0;o<w*h;o++)p[o*4+3]=Math.round(255*(1-Math.exp(-F[o]*GOLD1)));
    var t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_ALIGNMENT,1);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    try{g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);}catch(e2){}
    g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,D);texParams(g,g.CLAMP_TO_EDGE,true);return t;}
  /* 4.7: a grey picture (the clouds) as a one-channel texture, smoothed at every distance */''')
rep('TX.g=texImg(gl,LD.img.glow,true);', 'try{TX.g=H.skyOf&&H.skyOf()&&LD.meta?texGold(gl,LD.img.glow,[LD.meta.glow.el[0],LD.meta.el[1]]):texImg(gl,LD.img.glow,true);}catch(e){TX.g=texImg(gl,LD.img.glow,true);}')
rep('''vec3 g=texture2D(tG,vec2(lu,(uLe.x-el)/(uLe.x-uLd.w))).rgb;float vl=''', '''vec4 g4=texture2D(tG,vec2(lu,(uLe.x-el)/(uLe.x-uLd.w)));vec3 g=g4.rgb;float vl=''')
rep('''"    c+=g*k*uGs.y*(1.0+1.6*pkf(az,el));}",''', '''"    c+=g*k*uGs.y*(1.0+1.6*pkf(az,el));if(uVe.x>0.5&&refl>0.5&&uC.y<0.5)c+=cCt*vec3(1.0,0.84,0.58)*(g4.a*(0.75+1.05*g4.a)*k*uGs.y);}",''')
rep('var VELSKY={', 'var GOLD0=0.42,GOLD1=110.0;   /* the city of starlight: from which brightness on a light runs down the water, and how strongly */\nvar VELRISE={skyLo:["#5f7793",0.24],haze:["#a29c9c",0.20],skyHi:["#0c1d44",0.10],water:["#0d1f3c",0.08]};   /* its moonrise: a warmer blue, no violet */\nvar VELSKY={')
rep('if(LT.shift)nightShift(full,LT.shift,imp);}', 'if(LT.shift)nightShift(full,ln==="moonrise"&&H.skyOf&&H.skyOf()?VELRISE:LT.shift,imp);}')
rep('sh=LIGHT[id].shift;if(sh)nightShift(o,sh,null);return o;}', 'sh=id==="moonrise"&&H.skyOf&&H.skyOf()?VELRISE:LIGHT[id].shift;if(sh)nightShift(o,sh,null);return o;}')
open(sys.argv[2], 'w', encoding='utf-8').write(s)
# a clear night over the city of starlight: in fair weather only a few thin clouds
s2 = "o.co=[WX.o,WX.r*0.75,dy?0:1,Math.max(0.5,1-CTH*6)];"
if s.count(s2) != 1: raise SystemExit('the clouds')
s = s.replace(s2, "o.co=[WX.o,WX.r*0.75,dy?0:1,Math.max(0.5,1-CTH*6)*(!dy&&H.skyOf&&H.skyOf()?0.30+0.70*WX.o:1)];")
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('written', sys.argv[2])
