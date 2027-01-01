"""opt_preview.py OUT.html PAGE LAND_DAY LAND_NIGHT NAME=LABEL=TT_DIR_PREFIX ... : a live preview of one Ingenium page's three new instrument
options (1 January 2027), each turning once round in its own light (turntable.py), on the page's own head card before its own landscape, by Day
and by Night; a switch between the options, and all three side by side. One file, under 1 MB.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose from as
well"; and (31 December 2026) "I want to see the live interactive previews of them both. I am sick of you just sending still images of something
that moves"."""
import base64, io, json, os, sys
from PIL import Image

OUT, PAGE, LD, LN = sys.argv[1:5]
OPTS = [a.split('=', 2) for a in sys.argv[5:]]
SZ, Q = int(os.environ.get('TT_SIZE', '240')), int(os.environ.get('TT_Q', '76'))


def b64(img, fmt, **kw):
    bio = io.BytesIO(); img.save(bio, fmt, **kw); return 'data:image/%s;base64,' % fmt.lower() + base64.b64encode(bio.getvalue()).decode()


def sheet(d):
    fr = sorted(f for f in os.listdir(d) if f.startswith('f') and f.endswith('.png'))
    n = len(fr); cols = 5; rows = (n + cols - 1) // cols
    S = Image.new('RGBA', (cols * SZ, rows * SZ), (0, 0, 0, 0))
    for k, f in enumerate(fr):
        im = Image.open(os.path.join(d, f)).convert('RGBA').resize((SZ, SZ), Image.LANCZOS)
        S.paste(im, ((k % cols) * SZ, (k // cols) * SZ))
    return b64(S, 'WEBP', quality=Q, method=6), n


D = {'land': {}, 'opts': []}
for k, p in (('day', LD), ('night', LN)):
    im = Image.open(p).convert('RGB'); w = 1100; im = im.resize((w, int(im.size[1] * w / im.size[0])), Image.LANCZOS)
    D['land'][k] = b64(im, 'WEBP', quality=74, method=6)
for name, label, pre in OPTS:
    o = {'name': name, 'label': label}
    for k in ('day', 'night'):
        o[k], o['n'] = sheet(pre + '_' + k)
    D['opts'].append(o)
html = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__PAGE__'s instrument: three new options (preview)</title>
<style>
html,body{margin:0}body{background:#efeaf6;color:#2a2140;font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif}
body.night{background:#100b1c;color:#ebe5f7}
.wrap{max-width:1180px;margin:22px auto 40px;padding:0 20px}
h1{margin:0 0 4px;font:600 27px/1.2 "Cormorant Garamond",Cormorant,Garamond,Georgia,serif}
p.lead{margin:0 0 14px;font-size:13.5px;line-height:1.55;opacity:.88;max-width:1000px}
.keys{display:flex;gap:8px;margin:6px 0 14px;flex-wrap:wrap}
.keys button{appearance:none;-webkit-appearance:none;border:1px solid rgba(110,80,180,.28);background:#fff;color:#2a2140;border-radius:999px;padding:8px 15px;
  font:600 13px/1 Inter,system-ui,sans-serif;cursor:pointer;box-shadow:0 1px 0 #fff inset,0 2px 5px rgba(60,40,110,.12);transition:transform .15s ease}
.keys button:hover{transform:translateY(-2px)}.keys button.on{background:linear-gradient(180deg,#7a52d0,#5f39b4);color:#fff;border-color:transparent}
body.night .keys button{background:#231b33;color:#ebe5f7;border-color:rgba(200,180,255,.22)}body.night .keys button.on{background:linear-gradient(180deg,#8a62e0,#6a44c4);color:#fff}
.sep{width:1px;background:rgba(110,80,180,.25);margin:0 4px}
.card{position:relative;border-radius:26px;overflow:hidden;box-shadow:0 14px 34px rgba(60,40,110,.22);aspect-ratio:1100/459;background:#000}
.card img.land{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.card .title{position:absolute;left:5%;top:12%;font:600 clamp(26px,4vw,52px)/1 "Cormorant Garamond",Cormorant,Georgia,serif;color:#fff;text-shadow:0 2px 14px rgba(20,10,40,.55)}
.card canvas.inst{position:absolute;right:4%;top:4%;height:92%;aspect-ratio:1/1}
h2{font:700 10.5px/1 Inter,system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase;opacity:.75;margin:20px 0 10px}
.row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.cell{border-radius:20px;background:rgba(255,255,255,.55);box-shadow:0 6px 18px rgba(60,40,110,.12);padding:10px;text-align:center}
body.night .cell{background:rgba(255,255,255,.06)}
.cell canvas{width:100%;aspect-ratio:1/1;display:block}.cell span{font:600 13px/1.3 Inter,system-ui,sans-serif}
</style></head><body>
<div class="wrap">
<h1>__PAGE__'s instrument: three new options</h1>
<p class="lead">A live preview, not the app. Each option is turning once round in its own light, in the silver and violet enamel of the
options you chose for Mentes and Concordia, on __PAGE__'s own head card __BG__. Choose one to see it on the card; all three
turn side by side below. The instrument you have now stays a choice in the app. Once you pick, the ones you choose are built into the app
to answer a press, as the others do.</p>
<div class="keys"><button data-look="day" class="on">By Day</button><button data-look="night">By Night</button><span class="sep"></span><span id="opts"></span>
<span class="sep"></span><button id="pause">Pause</button></div>
<div class="card"><img class="land" id="land" alt=""><div class="title">__PAGE__</div><canvas class="inst" id="main" width="480" height="480"></canvas></div>
<h2>The three side by side</h2><div class="row" id="row"></div>
</div>
<script>
var D=__D__,look='day',cur=0,paused=false,t0=performance.now(),tp=0,IM={};
function img(src){return new Promise(function(r){var i=new Image();i.onload=function(){r(i)};i.src=src;});}
var jobs=[];D.opts.forEach(function(o,i){['day','night'].forEach(function(k){jobs.push(img(o[k]).then(function(im){IM[i+k]=im;}));});});
D.opts.forEach(function(o,i){var b=document.createElement('button');b.textContent=o.label;b.dataset.opt=i;if(!i)b.className='on';document.getElementById('opts').appendChild(b);
  var c=document.createElement('div');c.className='cell';c.innerHTML='<canvas width="300" height="300" id="s'+i+'"></canvas><span>'+o.label+'</span>';document.getElementById('row').appendChild(c);});
function frame(cv,o,i,T){var g=cv.getContext('2d'),im=IM[i+look];if(!im)return;var n=o.n,sz=im.naturalWidth/5,f=(T*n/8)%n,a=Math.floor(f),b=(a+1)%n,t=f-a;
  g.clearRect(0,0,cv.width,cv.height);g.globalAlpha=1;g.drawImage(im,(a%5)*sz,Math.floor(a/5)*sz,sz,sz,0,0,cv.width,cv.height);
  g.globalAlpha=t;g.drawImage(im,(b%5)*sz,Math.floor(b/5)*sz,sz,sz,0,0,cv.width,cv.height);g.globalAlpha=1;}
function tick(){requestAnimationFrame(tick);var T=paused?tp:(performance.now()-t0)/1000;tp=T;frame(document.getElementById('main'),D.opts[cur],cur,T);
  D.opts.forEach(function(o,i){frame(document.getElementById('s'+i),o,i,T);});}
function setLook(){document.getElementById('land').src=D.land[look];document.body.classList.toggle('night',look==='night');}
document.querySelectorAll('[data-look]').forEach(function(b){b.onclick=function(){look=b.dataset.look;document.querySelectorAll('[data-look]').forEach(function(x){x.classList.toggle('on',x===b)});setLook();};});
document.querySelectorAll('[data-opt]').forEach(function(b){b.onclick=function(){cur=+b.dataset.opt;document.querySelectorAll('[data-opt]').forEach(function(x){x.classList.toggle('on',x===b)});};});
document.getElementById('pause').onclick=function(){paused=!paused;if(!paused)t0=performance.now()-tp*1000;this.textContent=paused?'Play':'Pause';};
setLook();Promise.all(jobs).then(function(){requestAnimationFrame(tick);});
</script></body></html>"""
html = html.replace('__D__', json.dumps(D)).replace('__BG__', os.environ.get('BG_TEXT', 'before its landscape')).replace('__PAGE__', PAGE)
open(OUT, 'w', encoding='utf-8').write(html)
print(OUT, len(html.encode('utf-8')), 'bytes')
