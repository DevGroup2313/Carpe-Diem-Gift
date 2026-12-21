"""Quiet Screen 4.9: the flowers as path-traced pictures (patches the output of apply_ob3.py).

    python3 -I apply_ob4.py IN.html OUT.html RENDER_DIR [id=place,place ...]

Her words (20 December 2026): "The flowers still look fake and cartoonish"; and before that: "Please make the flower bigger
and more realistic. I want it refined and sharpened so that it looks like a real flower." So a place's flower is no longer drawn
live from a model: it is drawn from pictures made by following the light (Blender's Cycles): the petals thin, the light passing
through them, their veins, the sky and the sun on them, by day; by night the same flower lit from within. For each look three
pictures: its leaves on the water, its reflection (seen from as far below the water) and the flower itself; the screen lays the
leaves, then the reflection, then the flower, and adds by night the glow about its heart and its light on the water.
A press is answered as before (Vesta's stones, 4.8): the flower sinks a little under the finger, its foot going under the water,
and the water rings; let go, it springs back; then the way's own further answer (a second ring, a hop, rings turning about it as it
sways, a skip of rings away, a deeper dip, or every seventh a chain of rings), with the same sounds. Every change replaces text that
occurs exactly once.

4.10 (21 December 2026): the boats, made the same way (fl_boats.py): the Minoan ship (the Minoan town's second choice), the reed
boat (Babylon's third) and the white sailing ship (Numenor's own). Her words: "I approve of the previews, please build them into the
app, commit and push them everywhere". By Night a boat is seen by the moon and its own lanterns; its pool of light on the water is
small (OWN: poolR, halo). Each a key of its own in the panel's Water part, where its place offers it (PLACE3X)."""
import base64, io, json, os, sys
from PIL import Image

src, dst, rdir = sys.argv[1:4]
MAP = {"lotus": ["angkor"], "wl_blue": ["thebes", "starlit"], "wl_white": ["alexandria", "elven", "vale"], "hibiscus": ["citadelle"],
       "dahlia": ["tenochtitlan"], "mlily": ["minoan"], "moonflower": ["city"], "cereus": [], "pomegranate": ["babylon"],
       "mship": [], "reedboat": [], "whiteship": []}     # 4.10: the boats, each a choice of its place (PLACE3X)
for a in sys.argv[4:]:
    k, v = a.split("=")
    if k == "only":
        MAP = {x: MAP[x] for x in v.split(",")}
    else:
        MAP[k] = v.split(",")
s = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit("expected %d, found %d: %s" % (count, n, old[:120]))
    s = s.replace(old, new)


def guard(im):
    """every picture kept out of purple's hues (230 to 332 degrees, which Phaistos never shows), with a margin: a lavender pixel goes
    to the blue beside it (224 degrees), a magenta one to the pink beside it (336), its lightness and strength kept. The same
    pictures go to every app; the change is too small to be seen"""
    import numpy as np
    a = np.asarray(im).astype(np.float64); rgb = a[..., :3] / 255.0
    mx = rgb.max(-1); mn = rgb.min(-1); c = mx - mn
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    with np.errstate(invalid="ignore", divide="ignore"):
        h = np.where(mx == r, ((g - b) / c) % 6, np.where(mx == g, (b - r) / c + 2, (r - g) / c + 4)) * 60.0
    sel = (c * 255 >= 4) & (h >= 226) & (h <= 335) & (a[..., 3] > 0)
    if not sel.any():
        return im, 0
    nh = np.where(h < 281, 224.0, 336.0)
    hp = nh / 60.0; x = c * (1 - np.abs(hp % 2 - 1))
    z = np.zeros_like(c)
    k = np.floor(hp).astype(int) % 6
    R = np.choose(k, [c, x, z, z, x, c]); Gc = np.choose(k, [x, c, c, x, z, z]); B = np.choose(k, [z, z, x, c, c, x])
    m = mn
    out = a.copy()
    for i, ch in enumerate((R, Gc, B)):
        out[..., i] = np.where(sel, (ch + m) * 255.0, a[..., i])
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), "RGBA"), int(sel.sum())


def webp(path, flip, q):
    if not os.path.exists(path) and os.path.exists(path[:-4] + ".webp"):     # the pictures as kept (pictures/: WebP)
        path = path[:-4] + ".webp"
    im = Image.open(path).convert("RGBA")
    im, n = guard(im)
    if n:
        print("   kept out of purple:", n, "pixels of", os.path.basename(path))
    if flip:
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, alpha_quality=95, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode("ascii"), len(b.getvalue())


# ---- the pictures, and what the screen needs to lay and move them
OWN = {"lotus": dict(s=0.080, rock=0.5, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.075, poolR=0.16),
       "dahlia": dict(s=0.062, rock=0.5, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.060, poolR=0.13),
       "hibiscus": dict(s=0.062, rock=0.5, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.060, poolR=0.13),
       "moonflower": dict(s=0.064, rock=0.5, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.065, poolR=0.14),
       "cereus": dict(s=0.066, rock=0.5, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.065, poolR=0.14),
       "mlily": dict(s=0.066, rock=0.5, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.060, poolR=0.13),
       "pomegranate": dict(s=0.070, rock=0.5, lap=0.0008, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.045, poolR=0.10),
       # the boats: rocking more, their lamps by night (their dip and hop measured on 6 cm, not on their length)
       "mship": dict(s=0.068, r=0.06, rock=1.0, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.020, poolR=0.050, halo=0.022),
       "reedboat": dict(s=0.060, r=0.06, rock=1.0, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.020, poolR=0.045, halo=0.020),
       "whiteship": dict(s=0.074, r=0.06, rock=1.0, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.020, poolR=0.050, halo=0.022),
       "wl_blue": dict(s=0.068, rock=0.5, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.065, poolR=0.14, halo=0.045),
       "wl_white": dict(s=0.068, rock=0.5, lap=0.0010, dayL=1.0, nightL=1.0, hourL=1.25, glowR=0.065, poolR=0.14, halo=0.035)}
REC, total = {}, 0
for oid in MAP:
    meta = json.load(open(os.path.join(rdir, oid + ".json")))
    m = dict(OWN[oid]); m["slab"] = meta.get("slab", 0.008); m["anch"] = meta.get("anch", {})
    for k in ("day", "day_r", "night", "night_r", "pday", "pnight"):
        if k not in meta:
            continue
        i = meta[k]; m[k] = {"w": round(i["w"], 5), "h": round(i["h"], 5), "ax": round(i["ax"], 5), "ay": round(i["ay"], 5)}
        if "wl" in i:
            m[k]["wl"] = [round(v, 4) for v in i["wl"]]
    m["r"] = m.get("r") or round(meta["day"]["w"] / 2, 4)
    rec = {"m": m}
    for key, name, flip, q in (("d", "day", False, 90), ("n", "night", False, 90), ("dr", "day_r", True, 82), ("nr", "night_r", True, 82),
                               ("pd", "pday", False, 86), ("pn", "pnight", False, 86)):
        if name not in meta:
            continue
        fn = os.path.join(rdir, "%s_%s.png" % (oid, name)) if not name.startswith("p") else os.path.join(rdir, "%s_%s.png" % (oid, name))
        rec[key], n = webp(fn, flip, q); total += n
        print(oid, name, n // 1024, "KB")
    REC[oid + "4"] = rec

# ---- the renderer lends its glow (the cards about a flower's heart and its light on the water) to the pictures
rep('return {make:make,load:load,draw:draw,env:env,envPix:envPix,cube:cube};})();',
    'function glow(R,S){var g=R.g;if(!S.parts||!S.parts.length)return;g.disable(g.DEPTH_TEST);if(S.refl>0)cards(R,S,true);cards(R,S,false);g.disable(g.BLEND);}\n'
    'return {make:make,load:load,draw:draw,env:env,envPix:envPix,cube:cube,glow:glow};})();')

# ---- the pictures' records, and the places that now have them
rep('function o3Has(id){return !!o3Rec(id);}',
    '''var O4D=null;
var O4W=false;
var O4CB=null;
function o4Rec(id){if(!id)return null;if(O4D===null){var e=document.getElementById("ing-scene-qsc-flowers");
    /* a page kept beside its parts (a copy served from its folder) fetches the pictures the first time they are wanted, and the
       scene is drawn again once they are in */
    if(e&&e.getAttribute("data-defer")&&!(e.textContent||"").replace(/\\s+/g,"")){if(!O4W&&typeof window.ingFill==="function"){O4W=true;
      try{window.ingFill(e.id).then(function(){O4D=null;if(O4CB)O4CB();},function(){O4D={};if(O4CB)O4CB();});}catch(x){O4D={};}}return null;}
    try{O4D=e&&(e.textContent||"").replace(/\\s+/g,"")?JSON.parse(e.textContent):{};}catch(x){O4D={};}}return O4D[id]||null;}
/* while those pictures are on their way the water is left empty: the lantern is not shown for a moment in the flower's place */
function o4Wait(){if(O4D!==null||!O4W)return false;var e=document.getElementById("ing-scene-qsc-flowers");
    return !!(e&&e.getAttribute("data-defer")&&!(e.textContent||"").replace(/\\s+/g,""));}
function o3Has(id){return !!o3Rec(id)||!!o4Rec(id);}''')
# ---- the scene's own frame: a place's flower still on its way keeps the lantern away
rep('var o3w=CFG.ob==="place"&&CFG.o3?(dayOn()?CFG.o3.day:CFG.o3.night):"";if(!o3Has(o3w))o3w="";',
    'var o3w=CFG.ob==="place"&&CFG.o3?(dayOn()?CFG.o3.day:CFG.o3.night):"",o3p=false;if(!o3Has(o3w)){o3p=!!o3w&&o4Wait();o3w="";}')
rep('var lpT=(CFG.ob==="lantern"||(CFG.ob==="place"&&!o3w))&&OB.v<0.004?1:0;',
    'var lpT=(CFG.ob==="lantern"||(CFG.ob==="place"&&!o3w&&!o3p))&&OB.v<0.004?1:0;')
for oid, places in MAP.items():
    for p in places:
        old = {"citadelle": 'citadelle:{day:"hibiscus",night:"hibiscus_glow"}', "tenochtitlan": 'tenochtitlan:{day:"dahlia2",night:"dahlia2_glow"}',
               "minoan": 'minoan:{day:"mlily2",night:"mlily2_glow"}', "babylon": 'babylon:{day:"pomegranate",night:"pomegranate_glow"}',
               "city": 'city:{day:"moonflower",night:"moonflower_glow"}',
               "angkor": 'angkor:{day:"lotus",night:"lotus_glow"}', "thebes": 'thebes:{day:"wl2_blue",night:"wl2_blue_glow"}',
               "starlit": 'starlit:{day:"wl2_blue",night:"wl2_blue_glow"}', "alexandria": 'alexandria:{day:"wl2_white",night:"wl2_white_glow"}',
               "elven": 'elven:{day:"wl2_white",night:"wl2_white_glow"}', "vale": 'vale:{day:"wl2_white",night:"wl2_white_glow"}'}[p]
        rep(old, '%s:{day:"%s4",night:"%s4"}' % (p, oid, oid))

# ---- her choices (20 December 2026): "I want the recommended option of the Minoan lily as well as the Minoan ship added as options
#      for the Quiet Screen pages"; for Velaris "I want options A and B" (the moonflower and the night-blooming cereus); for Babylon
#      "I want to see all three". So each place may have several things of its own, each a key of its own in the panel's Water
#      group (named, where before one key said "The place's own"); her choice is kept for each place.
rep('var O4D=null;', '''var PLACE3X={angkor:[["lotus4","thLotus"]],thebes:[["wl_blue4","thWlBlue"]],starlit:[["wl_blue4","thWlBlue"]],
  alexandria:[["wl_white4","thWlWhite"]],elven:[["wl_white4","thWlWhite"]],vale:[["wl_white4","thWlWhite"]],citadelle:[["hibiscus4","thHibiscus"]],
  tenochtitlan:[["dahlia4","thDahlia"]],minoan:[["mlily4","thMlily"],["mship4","thMship"]],city:[["moonflower4","thMoonflower"],["cereus4","thCereus"]],
  babylon:[["pomegranate4","thPomegranate"],["wl_white4","thWlWhite"],["reedboat4","thReedboat"]],isle:[["whiteship4","thWhiteship"]]};
function o4Opts(pid){return (PLACE3X[pid]||[]).filter(function(o){return !!o4Rec(o[0]);});}
var O4D=null;''')
rep('''obp:o.obp==="lantern"||o.obp==="none"||(OBIDS.indexOf(o.obp)>=0&&obHas(o.obp))?o.obp:"place"};}''',
    '''obp:o.obp==="lantern"||o.obp==="none"||(OBIDS.indexOf(o.obp)>=0&&obHas(o.obp))?o.obp:"place",obx:o.obx&&typeof o.obx==="object"?o.obx:{}};}''')
rep('''  function o3Pair(){var p=placeNow(),w=root?root.getAttribute("data-qsc-world"):"";return (p&&PLACE3[p.id])||PLACE3[w||"starlit"]||null;}''',
    '''  function o3Pid(){var p=placeNow(),w=root?root.getAttribute("data-qsc-world"):"";return p&&p.id?p.id:(w||"starlit");}
  function o3Pair(){var p=placeNow(),w=root?root.getAttribute("data-qsc-world"):"",L=o4Opts(o3Pid());
    if(L.length){var i=Math.min(L.length-1,Math.max(0,((CF.obx||{})[o3Pid()])|0));return {day:L[i][0],night:L[i][0]};}
    return (p&&PLACE3[p.id])||PLACE3[w||"starlit"]||null;}
  /* the place's own things as keys of their own, made again when the place changes */
  var obGrid=null,obGridP=null;
  function obOpts(){if(!obGrid)return;var pid=o3Pid(),L=o4Opts(pid);if(obGridP===pid+"|"+L.length)return;obGridP=pid+"|"+L.length;
    [].slice.call(obGrid.querySelectorAll("[data-qsc-obi]")).forEach(function(b){b.parentNode.removeChild(b);});
    var first=obGrid.firstChild,list=L.length?L.map(function(o,i){return [i,WORDS[o[1]]||o[1]];}):[[0,WORDS.placeOwn||"The place's own"]];
    list.forEach(function(o){var b=el("button","qsc-key",{type:"button","data-qsc-ob":"place","data-qsc-obi":String(o[0]),"aria-pressed":"false"});
      b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(o[1]));
      b.addEventListener("click",function(){var k=o3Pid();CF.obx=CF.obx||{};var same=CF.obp==="place"&&((CF.obx[k])|0)===o[0];CF.obx[k]=o[0];
        if(same)return;CF.obp="place";cfgSave();dress();ctlSync();});
      obGrid.insertBefore(b,first);});}''')
rep('''    [["place",WORDS.placeOwn||"The place's own"],["lantern",WORDS.lantern]].concat(OBIDS.filter(obHas).map(function(k){return [k,WORDS[k]||k];})).concat([["none",WORDS.nothing]]).forEach(function(o){''',
    '''    obGrid=og;obGridP=null;
    [["lantern",WORDS.lantern]].concat(OBIDS.filter(obHas).map(function(k){return [k,WORDS[k]||k];})).concat([["none",WORDS.nothing]]).forEach(function(o){''')
rep('''    s35.appendChild(el("div","qsc-sl",{"aria-hidden":"true"},WORDS.middle));s35.appendChild(og);''',
    '''    obOpts();s35.appendChild(el("div","qsc-sl",{"aria-hidden":"true"},WORDS.middle));s35.appendChild(og);''')
rep('''    [].forEach.call(ctl.querySelectorAll(".qsc-obgrid .qsc-key"),function(b){b.setAttribute("aria-pressed",b.getAttribute("data-qsc-ob")===(CF.obp||"place")?"true":"false");});''',
    '''    obOpts();var obi=((CF.obx||{})[o3Pid()])|0,nOpt=o4Opts(o3Pid()).length;if(obi>=nOpt)obi=0;
    [].forEach.call(ctl.querySelectorAll(".qsc-obgrid .qsc-key"),function(b){var bi=b.getAttribute("data-qsc-obi");
      b.setAttribute("aria-pressed",b.getAttribute("data-qsc-ob")===(CF.obp||"place")&&(bi==null||+bi===obi)?"true":"false");});''')

# ---- without the graphics chip a place's own thing cannot be drawn: the screen paints its lantern there, as before 4.8, and the
#      breathing words are the lantern's
rep('.qsc-screen:not([data-qsc-ob="lantern"]) .qsc-orb{display:none}',
    '.qsc-screen:not([data-qsc-ob="lantern"]) .qsc-orb{display:none}.qsc-screen[data-qsc-gl="0"][data-qsc-ob="place"] .qsc-orb{display:block}')
rep('''(s?WORDS.stay:(CF.obp||"place")!=="lantern"&&WORDS.breatheNone?WORDS.breatheNone:WORDS.breathe)''',
    '''(s?WORDS.stay:(CF.obp||"place")!=="lantern"&&!((CF.obp||"place")==="place"&&root&&root.getAttribute("data-qsc-gl")==="0")&&WORDS.breatheNone?WORDS.breatheNone:WORDS.breathe)''')

# ---- the drawing
rep('  function o3Draw(id,B,cp,T,dy,st,flare,dt,mw){', r'''  /* 4.9: a flower drawn from its path-traced pictures: its leaves on the water, its reflection, the flower (see apply_ob4.py) */
  var O4T={},NOCL=[];for(var i4=0;i4<64;i4++)NOCL.push(-1);
  O4CB=function(){if(root&&!root.hidden&&(still||!run))once();};
  function o4Pics(id,look){var k=id+"|"+look,P=O4T[k];if(P)return P.ok?P:null;var R=o4Rec(id);if(!R)return null;
    P=O4T[k]={ok:false,bad:false,im:{}};var keys=(look==="day"?["d","dr","pd"]:["n","nr","pn"]).filter(function(q){return !!R[q];}),left=keys.length;
    keys.forEach(function(q){var i=new Image();P.im[q]=i;i.onload=function(){if(--left>0||P.bad)return;P.ok=true;if(root&&!root.hidden&&(still||!run))once();};
      i.onerror=function(){P.bad=true;};i.src=R[q];});return null;}
  function o4Tex(id,look){var o=LV,k="o4|"+id+"|"+look,T=o.ot[k];if(T)return T.bad?null:T;var P=o4Pics(id,look);if(!P)return null;var g=o.gl,m=o4Rec(id).m,d=look==="day";
    try{T={s:obTex(g,P.im[d?"d":"n"]),r:obTex(g,P.im[d?"dr":"nr"]),p:P.im[d?"pd":"pn"]?obTex(g,P.im[d?"pd":"pn"]):null,pf:obProf(g,m[look].wl,m[look+"_r"].wl),pz:obProf(g,NOCL,NOCL)};}catch(e){T={bad:true};}
    o.ot[k]=T;return T.bad?null:T;}
  function o4Draw(id,B,cp,T,dy,st,flare,dt,mw){var R4=o4Rec(id),o=LV;if(!R4||!o||!o.ok||!o.P2){lvHide();OA=null;return;}
    var m=R4.m,look=dy?"day":"night",TX=o4Tex(id,look);if(!TX){lvHide();OA=null;return;}
    if(!o.r3){try{o.r3={R:OB3.make(o.gl),M:{}};}catch(e){o.r3={bad:true};}}
    P3.dip=0.4;o3Step(st?0:Math.min(0.05,dt),st);
    var Rm=m.r||0.08,tnow=(now()-t0)/1000,pa=tnow-(P3.at==null?-99:P3.at),pg=0,pb=0,sw=0;
    if(P3.q&&P3.q.length){for(var qi=P3.q.length-1;qi>=0;qi--){var Q=P3.q[qi];if(tnow>=Q[0]){o3RingMore(Q[1],Q[2],Q[0],Q[3]);P3.q.splice(qi,1);}}}
    if(pa>=0&&pa<3.0)pg=(P3.way==="bloom"?1.0:0.45)*Math.exp(-pa*2.0)*Math.min(1,pa/0.06);
    var hp=tnow-(P3.hopAt==null?-99:P3.hopAt);if(!st&&hp>=0&&hp<0.45)pb=0.075*Math.sin(Math.PI*hp/0.45);
    /* a picture cannot turn: swirled, the flower sways a little instead while its rings turn about it */
    if(!st&&P3.sa!=null){var sa=tnow-P3.sa;if(sa>=0&&sa<1.8)sw=0.045*Math.sin(sa*7.0)*Math.exp(-sa*2.0);}
    var rk=m.rock!=null?m.rock:0.5,rot=(st?0:rk*(0.012*Math.sin(T*TAU/6.3+0.4)+0.007*Math.sin(T*TAU/3.1+1.7)))+0.5*P3.rz+sw;
    var sink=(-P3.y-pb-0.04*HV.v)*Rm,lap=st?0:(m.lap||0.001);
    var bob=st?0:(0.030*Math.sin(T*TAU/5.8)+0.016*Math.sin(T*TAU/3.7+1.1)),hy=bob*orbR*0.3;
    var p0=project([orbX,hy,orbZ],B,cp);if(!(p0[2]>0.02)){OA=null;lvHide();return;}
    var x=(p0[0]+1)*0.5*W0,y=(1-p0[1])*0.5*H0,k=orbR/m.s,f=k*H0*0.5/(p0[2]*TANY);
    var M=m[look],Mr=m[look+"_r"],Mp=m["p"+look]||{w:0,h:0,ax:0.5,ay:0.5},w=M.w*f,h=M.h*f,wr=Mr.w*f,hr=Mr.h*f,wp=Mp.w*f,hq=Mp.h*f;
    var an=m.anch||{},gR=dy?0:(m.glowR||0.06)*f*1.6;
    var half=Math.max(M.ax*w,(1-M.ax)*w,(1-M.ay)*h,M.ay*h,Mr.ax*wr,(1-Mr.ax)*wr,Mr.ay*hr,(1-Mr.ay)*hr,Mp.ax*wp,(1-Mp.ax)*wp,(1-Mp.ay)*hq,Mp.ay*hq,
      dy?0:(m.poolR||0.12)*f*1.1,gR+(an.light?an.light[2]*f:0))*1.06+8;
    lvSize(2*Math.ceil(half));
    var sd=o.side,px=o.px,x0=Math.round((x-sd/2)*px)/px,y0=Math.round((y-sd/2)*px)/px;
    if(x0>W0||y0>H0||x0+sd<0||y0+sd<0){lvHide();return;}
    o.x0=x0;o.y0=y0;o.cv.style.transform="translate("+x0+"px,"+y0+"px)";
    OA={x:x,y:y,x0:x-M.ax*w,x1:x+(1-M.ax)*w,y0:y-(1-M.ay)*h,yr:y+Mr.ay*hr*0.75};
    var g=o.gl,U=o.U2,c=o.cv,ax=(x-x0)*px,ay=(sd-(y-y0))*px;
    g.viewport(0,0,c.width,c.height);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.useProgram(o.P2);
    g.disable(g.DEPTH_TEST);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
    g.activeTexture(g.TEXTURE2);g.bindTexture(g.TEXTURE_2D,o.T);
    var hz=pal.haze,lh=0.299*hz[0]+0.587*hz[1]+0.114*hz[2]||0.3,cs=(dy?m.dayL:m.nightL)*(1+pg*(dy?0.10:0.30));
    g.uniform4f(U.uBox,x0/W0,1-(y0+sd)/H0,sd/W0,sd/H0);
    g.uniform4f(U.uC,cs*(0.82+0.18*hz[0]/lh),cs*(0.82+0.18*hz[1]/lh),cs*(0.82+0.18*hz[2]/lh),1);
    g.uniform4f(U.uD,pal.water[0],pal.water[1],pal.water[2],dy?0:1);g.uniform4f(U.uR,st?7:T%600,st?0:0.035,0,0);
    g.uniform4f(U.uGr,GRD.t[0],GRD.t[1],GRD.t[2],GRD.s);g.uniform4f(U.uGs,GRD.x,0,0,0);
    g.bindBuffer(g.ARRAY_BUFFER,o.qb);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
    function lay(tex,prof,pass,Ma,Mb,wa,ha,wb,hb,rt,sk,lp){g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,prof);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,tex);
      g.uniform4f(U.uP,ax,ay,wa*px,ha*px);g.uniform4f(U.uQ,wb*px,hb*px,rt,sk);g.uniform4f(U.uM,Ma.ax,Ma.ay,Mb.ax,Mb.ay);g.uniform4f(U.uH,Ma.w,Ma.h,Mb.w,Mb.h);
      g.uniform4f(U.uW,lp,(T*2.3)%TAU,dy?0.55:0.50,OB.v);g.uniform1f(U.uPass,pass);g.drawArrays(g.TRIANGLE_STRIP,0,4);}
    /* its reflection first, then its leaves over the water, then the flower */
    lay(TX.r,TX.pf,0,M,Mr,w,h,wr,hr,rot,sink,lap);
    if(TX.p)lay(TX.p,TX.pz,1,Mp,Mp,wp,hq,wp,hq,rot*0.12,0,0);
    lay(TX.s,TX.pf,1,M,Mr,w,h,wr,hr,rot,sink,lap);
    g.disable(g.BLEND);g.disableVertexAttribArray(0);
    /* by night: the glow about its heart, breathing slowly, brighter when pressed, and its light on the water */
    if(!dy&&an.light&&o.r3&&!o.r3.bad){var lc=an.lightc||[1,0.8,0.6],fk=st?1:0.88+0.12*Math.sin(T*TAU/6.5),li=1.15*fk*(1+0.3*flare)*(1+0.9*pg),
        hx=orbX+an.light[0]*k,hyy=hy+(an.light[2]-sink)*k,hz_=orbZ,gs=(m.glowR||0.06)*k,parts=[];
      /* only a soft halo: the flower's own light is in its picture (a bright card over it would wash its petals out) */
      var hk=(m.halo||0.055)*li;parts.push([1,hx,hyy,hz_,gs*1.6,lc[0]*hk,lc[1]*hk,lc[2]*hk,1,0]);
      parts.push([4,hx,0.002*orbR,hz_,(m.poolR||0.12)*k,lc[0]*0.24*li/2.1,lc[1]*0.24*li/2.1,lc[2]*0.24*li/2.1,1,0]);
      var zc=(orbX-cp[0])*B.F[0]+(-cp[1])*B.F[1]+(orbZ-cp[2])*B.F[2],s4=orbR*3;
      var S4={R:B.R,U:B.U,F:B.F,cam:cp,pr:[ASP*TANY,TANY,Math.max(0.01,zc-4*s4),zc+4*s4],map:[W0/sd,W0/sd-2*x0/sd-1,H0/sd,1-H0/sd+2*y0/sd],t:st?7:T%600,refl:0,parts:parts};   /* its reflection is in its own pictures */
      try{OB3.glow(o.r3.R,S4);}catch(e){}}
    o.n++;if(!o.shown){o.shown=true;c.style.visibility="";}}
  function o3Draw(id,B,cp,T,dy,st,flare,dt,mw){''')
rep('else if(o3)o3Draw(o3,B,cp,T,dy,st,flare,dh,mw);', 'else if(o3)(o4Rec(o3)?o4Draw:o3Draw)(o3,B,cp,T,dy,st,flare,dh,mw);')

# ---- the pictures' block
blk = '<script type="application/json" id="ing-scene-qsc-flowers">' + json.dumps(REC, separators=(",", ":")) + '</script>\n'
rep('<script type="application/json" id="qsc-ob3-data">', blk + '<script type="application/json" id="qsc-ob3-data">')
open(dst, "w", encoding="utf-8").write(s)
print("pictures %d KB; wrote %s (%d KB)" % (total // 1024, dst, len(s) // 1024))
