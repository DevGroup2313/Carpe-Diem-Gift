"""Writes preview.html: the Quiet Screen (version 3) alone, in any app's colours, to look at and to test.
usage: make_preview.py OUT.html [starlit=PREFIX] [elven=PREFIX] [places=DIR] [visit=DIR]
(PREFIX: a rendered land, as blender/land_export.py writes it: PREFIX_land.jpg and the others, put in the page as data:
addresses, as an app of one file carries them; given for a night, that night shows it, unless ?noland is in the address.
places=DIR: every city of places.py, from DIR (DIR/alexandria_land.jpg and the others), as an app carries them (3.1): the
place key and its list, each app's own first city and words; ?place=ID shows that city first. visit=DIR (4.6): the visits whose
pictures are in DIR (make_visit.py), each in its block, so that their places can be visited.)
Open OUT.html#carpe (or #forge, #phaistos, #clavisWisteria, #clavisTan, #clavisAubergine, #clavisBlack; nothing for Ingenium's own),
with ?night, ?still or ?nogl in the address to see it by night, held still, or without the graphics chip; ?lang=fr or ?lang=ht
for its words in French or Haitian Creole (4.6); ?rest=3000 has the
light settle after three seconds with nothing touched; ?release=2000 gives the graphics chip's memory back two seconds after it
closes; ?world=elven (or starlit) shows the other night than the app's own; ?star=5 brings the first falling star after five seconds. The page lets the screen use the browser's own
software drawing (the apps never do), so that it can be tested on a machine without a graphics chip."""
import os, sys, json, base64
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places47 as PL
mod = open(os.path.join(HERE, "qs47.html"), encoding="utf-8").read()
pal = open(os.path.join(HERE, "palettes.js"), encoding="utf-8").read()
def data(path, kind):
    return "data:" + kind + ";base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")
lands = {}
pdir = None
vdir = None
for a in sys.argv[2:]:
    w, pre = a.split("=", 1)
    if w == "places":
        pdir = pre
        continue
    if w == "visit":
        vdir = pre
        continue
    lands[w] = dict(land=data(pre + "_land.jpg", "image/jpeg"), lights=data(pre + "_lights.jpg", "image/jpeg"),
                    mask=data(pre + "_mask.png", "image/png"), glow=data(pre + "_glow.jpg", "image/jpeg"),
                    meta=json.load(open(pre + ".json", encoding="utf-8")))
page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quiet screen, version 3</title>
<style>html,body{margin:0;height:100%;background:#888;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}</style>
<script>
/* without the graphics chip: ?nogl takes it away before the screen asks for it */
if(/[?&]nogl/.test(location.search)){var gc=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k){return /webgl/.test(k)?null:gc.apply(this,arguments);};}
</script>
</head><body>
<p style="padding:20px">The page under the quiet screen.</p>
""" + mod + """
""" + (PL.blocks("qp", pdir) if pdir else "") + """
""" + (PL.visit_blocks("qp-visit", vdir) if vdir else "") + """
<script>
""" + pal + """
(function(){
var app=(location.hash||"").slice(1),Q=location.search,QP_LANG=((/[?&]lang=(fr|ht)/.exec(Q)||[])[1])||"en";
var night=/[?&]night/.test(Q),still=/[?&]still/.test(Q),rest=/[?&]rest=([0-9]+)/.exec(Q),rel=/[?&]release=([0-9]+)/.exec(Q),wq=/[?&]world=([a-z]+)/.exec(Q),fq=/[?&]star=([0-9]+)/.exec(Q);
var look=null;
if(/^clavis/.test(app))look={day:QSC_LOOKS[app],night:QSC_LOOKS[app]};
else if(QSC_LOOKS[app])look=QSC_LOOKS[app];
var world=wq?wq[1]:(QSC_WORLDS[app]||"starlit");
var thoughts={open:function(){},isOpen:function(){return false;}};
var LANDS=""" + json.dumps(lands, separators=(",", ":")) + """,noland=/[?&]noland/.test(Q);
""" + (PL.js("qp", "false", None, "QP_LANG") + """  var APPW=""" + json.dumps({a: PL.words(a) for a in PL.DEFAULT}, ensure_ascii=False, separators=(",", ":")) + """,FIRST=""" + json.dumps(PL.DEFAULT, separators=(",", ":")) + """;
  var aw=APPW[/^clavis/.test(app)?"clavis":(app||"ingenium")];aw=aw&&(aw[QP_LANG]||aw.en);if(aw)for(var k in aw)QuietScreen.words[k]=aw[k];
  var pq=/[?&]place=([a-z]+)/.exec(Q);if(pq)try{localStorage.setItem("qsc-place-qp",pq[1]);}catch(e){}
  /* for checks: ?light=noon (or any light of the day or of the night), ?cl=calm|breezy|windy, ?wx=fair|showers|rain */
  try{var cq={},cs=localStorage.getItem("qsc-ctl-qp");if(cs)cq=JSON.parse(cs)||{};var lq=/[?&]light=([a-z]+)/.exec(Q),clq=/[?&]cl=([a-z]+)/.exec(Q),wq2=/[?&]wx=([a-z]+)/.exec(Q);
    if(lq)cq[night?"nl":"dl"]=lq[1];if(clq)cq.cl=clq[1];if(wq2)cq.wx=wq2[1];localStorage.setItem("qsc-ctl-qp",JSON.stringify(cq));}catch(e){}
""" if pdir else "  function places(){return null;}var FIRST={};\n") + """window.QS=QuietScreen.create({id:"qp",look:look,world:world,night:function(){return night;},still:function(){return still;},tc:function(){return thoughts;},
  restAfter:rest?+rest[1]:0,releaseAfter:rel?+rel[1]:0,firstStar:fq?+fq[1]:0,software:true,
  places:noland?null:places,place:FIRST[/^clavis/.test(app)?"clavis":(app||"ingenium")],
  land:function(w){return noland?null:(LANDS[w]||null);}});
window.setNight=function(n){night=!!n;QS.dress();};window.setStill=function(s){still=!!s;QS.dress();};
QS.open();
})();
</script>
</body></html>
"""
open(sys.argv[1], "w", encoding="utf-8").write(page)
print("wrote", sys.argv[1], len(page))
