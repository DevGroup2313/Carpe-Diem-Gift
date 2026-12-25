"""The Quiet Screen: Velaris's own night sky (in preparation). apply_vsky.py IN.html OUT.html
Only for the place whose id is "city" (Velaris), by Night; every other place and every Day is drawn exactly as before.
- a river of stars with depth (a pale core, dark lanes, grains of stars), rising from the peak at the valley's head;
- three bright stars over the peak; a crescent moon, set where there is room, with its path on the water;
- her northern lights and sparkles kept, calmer; the night itself a deeper blue."""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        sys.exit('expected %d, found %d: %r' % (n, c, old[:100]))
    s = s.replace(old, new)
rep('"vec3 aurora(float az,float el,float refl){', '''/* Velaris's own sky (uVe: whether it is Velaris by night; its peak's bearing and height; the stars' slow twinkle) */
"uniform vec4 uVe;",
"vec3 velsky(vec3 c,float az,float el,float refl){vec2 q=vec2(az-uVe.y-0.012,el-uVe.z+0.02);",
/* the river of stars: it rises from behind the peak and leans to the right, widening; a pale core, a violet edge, dark lanes of
   dust along it, and grains of stars too small to be drawn one by one */
"  float al=q.x*0.27+q.y*0.963,ac=q.x*0.963-q.y*0.27,w=0.052+0.150*max(al,0.0),d=ac/w;",
"  float bd=exp(-d*d)*smoothstep(-0.03,0.09,al);",
"  if(bd>0.004){vec4 n1=texture2D(tN,vec2(ac*2.1+0.13,al*0.95+0.41)),n2=texture2D(tN,vec2(ac*5.3+0.71,al*3.1+0.09));",
"    float cl=0.22+1.10*n1.r+0.55*(n2.g-0.5);",
"    float rf=exp(-pow((d-0.10+1.9*(n1.g-0.5))/0.24,2.0))*(0.45+0.9*n2.r)*smoothstep(1.6,0.5,abs(d));",
"    float co=exp(-d*d*2.6),lm=bd*max(cl,0.0)*(1.0-0.80*clamp(rf,0.0,1.0));",
"    vec3 mc=mix(vec3(0.15,0.20,0.56),vec3(0.66,0.74,1.0),clamp(co*cl,0.0,1.0));",
"    mc=mix(mc,vec3(0.66,0.40,0.86),0.55*smoothstep(0.45,0.80,n1.b)*(1.0-0.6*co));",
"    c=scr(c,mc*lm*0.44*(1.0-0.45*refl));",
"    if(refl<0.5){vec2 g=vec2(az,el)*620.0,ig=floor(g);float h=h21(ig);if(h>0.965){vec2 f=fract(g)-0.5;c+=vec3(0.80,0.87,1.0)*exp(-dot(f,f)*16.0)*bd*(0.25+0.75*fract(h*91.7))*0.75;}}}",
/* the three stars over the peak */
"  for(int i=0;i<3;i++){float fi=float(i);vec2 p=vec2(uVe.y+(fi<0.5?-0.027:(fi<1.5?0.027:0.0)),uVe.z+(fi<1.5?0.036:0.074));",
"    vec2 r=vec2((az-p.x)*cos(el),(el-p.y));float d2=dot(r,r),tw=0.90+0.10*sin(uVe.w*6.2832*2.0+fi*2.1),sf=1.0+refl*2.0;",
"    float st=exp(-d2/(2.6e-6*sf))*1.5+exp(-d2/(2.2e-5*sf))*0.50+exp(-d2/3.0e-4)*0.10;",
"    st+=(exp(-abs(r.x)*1500.0-abs(r.y)*120.0)+exp(-abs(r.y)*1500.0-abs(r.x)*120.0))*0.34*(1.0-refl);",
"    c+=mix(vec3(0.42,0.60,1.0),vec3(0.92,0.96,1.0),exp(-d2/6.0e-6))*st*tw*(1.0-0.5*refl);}",
"  return c;}",
"vec3 aurora(float az,float el,float refl){''')
rep('''birds(c,az,el);}else if(E<0.5){float d=(el-(uRv.x+uRv.y*az))/uRv.z;float band=exp(-d*d);",''',
    '''birds(c,az,el);}else if(E<0.5){float d=(el-(uRv.x+uRv.y*az))/uRv.z;float band=uVe.x>0.5?0.0:exp(-d*d);",
"    if(uVe.x>0.5){c=velsky(c,az,el,refl);if(uMn.w>0.0){float dv=acos(clamp(dot(w,uMn.xyz),-1.0,1.0));c=scr(c,cSt*(exp(-dv*11.0)*0.08+exp(-dv*42.0)*0.10)*uMn.w);}}",''')
rep('''"    if(E>0.5){vec3 hm=normalize(uMn.xyz-rd);''', '''"    if(uMn.w>0.0){vec3 hm=normalize(uMn.xyz-rd);''')
rep('mw=dy?0:E?(night?1:0.72):0;', 'VS=dy||!H.skyOf?null:H.skyOf(),mw=dy?0:E||VS?(night?1:0.72):0;')
rep('E||dy?0:(night?0.62:0.16))', 'E||dy?0:VS?(night?0.24:0.08):(night?0.62:0.16));gl.uniform4f(UM.uVe,VS?1:0,VS?VS[0]:0,VS?VS[1]:0,fr(T/7))')
rep('"uAu","uAv","uW","uDy"', '"uAu","uAv","uVe","uW","uDy"')
# the crescent moon stands over the ridge on the left, clear of the palace's cliff (on a narrow screen: as the elven night's moon)
rep('if(WD&&WD.elven){var y0=','var VL=!!(H.skyOf&&H.skyOf()&&ASP>1.15);if(WD&&(WD.elven||(H.skyOf&&H.skyOf()))){var y0=')
rep('[0,-0.05,0.05,-0.09,0.10,0.54,0.49,0.59].forEach(function(dx)','(VL?[-0.125]:[0,-0.05,0.05,-0.09,0.10,0.54,0.49,0.59]).forEach(function(dx)')
rep('if(E)put([0,0,-1],6,1,0.5,','put([0,0,-1],6,1,0.5,')          # its disc: drawn only where a moon is up (uMn.w)
rep('me=Math.max(Math.asin(md[1]),tp+0.0165*2.6)','me=Math.max(Math.asin(md[1]),tp+0.0165*(VL?1.7:2.6))')
# which place has this sky: its peak's bearing and height, as the eye sees it (radians)
rep('''    land:function(w){var p=placeNow();if(p)return p.world&&p.world!==w?null:placeLand(p);''',
    '''    skyOf:function(){var p=placeNow();return p&&p.id==="city"?VPEAK:null;},
    land:function(w){var p=placeNow();if(p)return p.world&&p.world!==w?null:placeLand(p);''')
rep('  function placeStore(v){', '  var VPEAK=[0.305,0.160];   /* Velaris: where its peak stands (radians) */\n  function placeStore(v){')
# the night itself: a deeper blue, for Velaris only
rep('var STARSKY=[', '''var VELSKY={skyHi:"#050819",skyLo:"#1b2a5c",haze:"#34457e",hill:"#070a18",water:"#040817",mist:"#26345f",star:"#f3f6ff",
  auroraA:"#7a5bd4",auroraB:"#8fa2ee",city:"#ffcb80",wisp:"#d3dcff"};
var STARSKY=[''')
rep('''    /* by day, a city with its picture in the sun brings the day's sky and water (3.2) */''',
    '''    if(n&&w==="starlit"&&pl&&pl.id==="city")STARSKY.forEach(function(k){full[k]=VELSKY[k];imp[k]=1;});   /* Velaris: its own deeper night */
    /* by day, a city with its picture in the sun brings the day's sky and water (3.2) */''')
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('written', sys.argv[2])
