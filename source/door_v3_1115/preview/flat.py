"""flat.py [OUT.html] : the live page of the two doors as ONE plain page that shows everything with no script and no frames.

Why: the first live page kept each door in a frame of its own and built it with a script; the owner's viewer showed a blank
screen. Here each door is the finished door itself (taken from the live per-door pages by grab.js, doors.json), its rules are
fixed to the size of the window it stands for (a 16-inch Mac, 1728 x 1050, and a phone, 390 x 844: every media block decided
and every screen unit turned into pixels), and plain switches (radio keys) choose the app, the bar, the look, the light, the
language and the size through the stylesheet alone. A script, where the viewer allows one, only adds the turning hourglass,
the sparks, the gliding mark of the Words bar, and the exact scale."""
import json, os, re, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, D + '/src'); sys.dont_write_bytecode = True
import door
SIZES = {'mac': (1728, 1050), 'phone': (390, 844)}
APPS = (('cd', 'cd', 'Carpe Diem'), ('fg', 'forge', 'The Forge'))
BARS = {'cd': (('objects', '1 Objects'), ('line', '2 Words'), ('crown', '3 Crown'), ('tray', '4 Tray')),
        'fg': (('shelf', '1 Shelf'), ('scale', '2 Scale'), ('sunrise', '3 Sunrise'), ('raised', '4 Raised keys'))}
GROUND = {'cd': ('#f5f5f7', '#121013'), 'fg': ('#e9ecef', '#0a0c0f')}


# ---------- a small reader for the door's stylesheet ----------
def _skip_str(s, i):
    q = s[i]; i += 1
    while i < len(s) and s[i] != q:
        i += 2 if s[i] == '\\' else 1
    return i + 1

def parse(s, i=0):
    """[('rule', selector, body) | ('at', prelude, children) | ('raw', text)] up to the closing brace or the end"""
    out, buf = [], ''
    while i < len(s):
        c = s[i]
        if s.startswith('/*', i):
            j = s.find('*/', i + 2); i = len(s) if j < 0 else j + 2; continue
        if c in '"\'':
            j = _skip_str(s, i); buf += s[i:j]; i = j; continue
        if c == '}':
            return out, i + 1
        if c == '{':
            head = buf.strip(); buf = ''
            if head.startswith('@media') or head.startswith('@supports'):
                kids, i = parse(s, i + 1); out.append(('at', head, kids)); continue
            depth, j = 1, i + 1
            while j < len(s) and depth:
                if s[j] in '"\'':
                    j = _skip_str(s, j); continue
                if s.startswith('/*', j):
                    k = s.find('*/', j + 2); j = len(s) if k < 0 else k + 2; continue
                depth += {'{': 1, '}': -1}.get(s[j], 0); j += 1
            body = s[i + 1:j - 1]
            out.append(('raw', head + '{' + body + '}') if head.startswith('@') else ('rule', head, body))
            i = j; continue
        if c == ';' and buf.strip().startswith('@'):
            out.append(('raw', buf.strip() + ';')); buf = ''; i += 1; continue
        buf += c; i += 1
    return out, i

def split_top(s, sep=','):
    out, depth, cur, i = [], 0, '', 0
    while i < len(s):
        c = s[i]
        if c in '"\'':
            j = _skip_str(s, i); cur += s[i:j]; i = j; continue
        if c in '([': depth += 1
        elif c in ')]': depth -= 1
        if c == sep and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += c
        i += 1
    out.append(cur)
    return out


# ---------- the window a door stands in ----------
def feature(f, W, H):
    """True or False when the size decides it; None when the viewer's device does (hover, reduced motion...)"""
    m = re.match(r'\s*([\w-]+)\s*(?::\s*(.+?))?\s*$', f)
    if not m: return None
    k, v = m.group(1), (m.group(2) or '').strip()
    px = lambda t: float(re.match(r'([\d.]+)', t).group(1))
    if k == 'min-width': return W >= px(v)
    if k == 'max-width': return W <= px(v)
    if k == 'min-height': return H >= px(v)
    if k == 'max-height': return H <= px(v)
    if k == 'orientation': return (W > H) == (v == 'landscape')
    if k in ('min-aspect-ratio', 'max-aspect-ratio'):
        a, b = [float(x) for x in v.split('/')]
        return (W / H >= a / b) if k.startswith('min') else (W / H <= a / b)
    return None

def media(prelude, W, H):
    """None: the block is dropped; True: its rules apply as they are; a string: the part the viewer's device decides"""
    q = prelude[len('@media'):].strip()
    keep = []
    for alt in split_top(q):
        alt = re.sub(r'^\s*(only\s+)?screen\s+and\s+', '', alt.strip())
        if alt.startswith('not ') or alt in ('print',):
            if alt == 'print': continue
            keep.append(alt); continue
        if alt in ('all', 'screen', ''):
            return True
        feats = re.findall(r'\(([^()]+)\)', alt)
        left, dead = [], False
        for f in feats:
            r = feature(f, W, H)
            if r is False: dead = True; break
            if r is None: left.append('(' + f.strip() + ')')
        if dead: continue
        if not left: return True
        keep.append(' and '.join(left))
    if not keep: return None
    return '@media ' + ', '.join(keep)

UNIT = re.compile(r'(?<![\w.#-])(-?\d*\.?\d+)(vw|vh|dvh|svh|lvh|vmin|vmax)\b')
def units(t, W, H):
    def f(m):
        n, u = float(m.group(1)), m.group(2)
        base = {'vw': W, 'vh': H, 'dvh': H, 'svh': H, 'lvh': H, 'vmin': min(W, H), 'vmax': max(W, H)}[u]
        return ('%.3f' % (n * base / 100)).rstrip('0').rstrip('.') + 'px'
    return UNIT.sub(f, t)

def looks(sel):
    """the app's own marks of the look on its body become the page's switches"""
    sel = sel.replace(':not([data-theme="night"])', ':not(:has(#q-night:checked))').replace('[data-theme="night"]', ':has(#q-night:checked)')
    sel = sel.replace(':not(.mode-folio)', ':not(:has(#q-folio:checked))')
    return re.sub(r'\.mode-folio(?![\w-])', ':has(#q-folio:checked)', sel)

def scoped(sel, scope):
    out = []
    for one in split_top(sel):
        one = looks(one.strip())
        if not re.search(r'#cd-door(?![\w-])', one):
            continue                     # (every rule of the door names it; anything else belongs to the app around it)
        out.append(re.sub(r'#cd-door(?![\w-])', '.' + scope + ' #cd-door', one, count=1))
    return ',\n'.join(out)

def emit(tree, W, H, scope):
    out = []
    for it in tree:
        if it[0] == 'rule':
            s = scoped(it[1], scope)
            if s: out.append(s + '{' + units(it[2], W, H) + '}')
        elif it[0] == 'at':
            if it[1].startswith('@media'):
                r = media(it[1], W, H)
                if r is None: continue
                inner = emit(it[2], W, H, scope)
                if not inner: continue
                out.append(inner if r is True else r + '{' + inner + '}')
            else:
                out.append(it[1] + '{' + emit(it[2], W, H, scope) + '}')
        elif it[1].startswith('@keyframes') or it[1].startswith('@-webkit-keyframes'):
            out.append(units(it[1], W, H))
    return '\n'.join(out)


# ---------- the pictures and fonts, once for every size ----------
def data_urls(css, app):
    """every picture of the rules becomes a variable on the app's own wrapper, so the two sizes share one copy"""
    pics, names, out, i = [], {}, [], 0
    while True:
        j = css.find('url(', i)
        if j < 0: out.append(css[i:]); break
        k = j + 4
        while k < len(css) and css[k] in ' \t\n': k += 1
        if css.startswith('data:', k) or (css[k] in '"\'' and css.startswith('data:', k + 1)):
            e = _skip_str(css, k) if css[k] in '"\'' else css.find(')', k)
            e2 = css.find(')', e) if css[k] in '"\'' else e
            u = css[j:e2 + 1]
            if u not in names:
                names[u] = '--%sp%d' % (app, len(names)); pics.append((names[u], u))
            out.append(css[i:j]); out.append('var(%s)' % names[u]); i = e2 + 1
        else:
            out.append(css[i:j + 4]); i = j + 4
    return ''.join(out), pics

def door_css(app):
    h = door.blocks_only(app, True)
    css = ''.join(re.findall(r'<style[^>]*>(.*?)</style>', h, re.S))
    fonts = re.findall(r'@font-face\s*\{[^}]*\}', css)
    css = re.sub(r'@font-face\s*\{[^}]*\}', '', css)
    css, pics = data_urls(css, app)
    cfg = json.loads(re.search(r'window\.__cdxStage = (\{.*?\});\n', h).group(1))
    return parse(css)[0], fonts, pics, cfg


# ---------- the page ----------
PAGE_CSS = r'''
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;background:#eef1f5;color:#1c2b3a;font:15px/1.5 -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.wrap{padding:18px 16px 28px;max-width:1800px;margin:0 auto}
h1{font:600 26px/1.15 "Iowan Old Style",Palatino,"Palatino Linotype",Georgia,serif;margin:0 0 6px;letter-spacing:-.01em}
.lead{margin:0 0 14px;max-width:70ch;color:#3d4f61}
.q{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.strip{position:sticky;top:0;z-index:20;display:flex;flex-wrap:wrap;align-items:center;gap:10px 22px;padding:10px 12px;margin:0 -12px 14px;border-radius:14px;background:rgba(253,253,254,.94);border:1px solid rgba(28,52,78,.12);box-shadow:0 6px 18px rgba(16,42,58,.08)}
.grp{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.grp > b{font:600 12px/1 inherit;font-family:inherit;color:#5b6b7b;margin-right:2px}
.strip label{display:inline-block;border:1px solid rgba(28,52,78,.16);border-radius:9px;background:#fff;color:#33465a;font-weight:600;font-size:13px;line-height:1;padding:9px 12px;cursor:pointer;white-space:nowrap;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent;
 box-shadow:inset 0 -2px 0 rgba(16,42,58,.12),0 2px 0 rgba(16,42,58,.26),0 4px 5px rgba(16,42,58,.14),0 9px 12px rgba(16,42,58,.08);transition:transform .22s cubic-bezier(.34,1.45,.64,1),box-shadow .2s,background .2s,color .2s}
.strip label{position:relative}.strip label::after{content:"";position:absolute;left:0;right:0;top:100%;height:5px}
@supports not selector(:has(a)){.vwin.mac,.cap.mac,.copy.C-cd-mac-objects-en{display:block}}
.q:checked + label{background:#1d4f74;border-color:#173f5d;color:#fff;box-shadow:inset 0 2px 4px rgba(6,24,38,.38),0 1px 0 rgba(255,255,255,.9);transform:translateY(1px)}
.q:focus-visible + label{outline:2px solid #1d6fa3;outline-offset:3px}
@media (hover:hover){.q:not(:checked) + label:hover{transform:translateY(-3px);box-shadow:inset 0 -2px 0 rgba(16,42,58,.12),0 4px 0 rgba(16,42,58,.26),0 9px 10px rgba(16,42,58,.18),0 18px 22px rgba(16,42,58,.13)}}
.rec{font-size:11px;font-weight:600;color:#8a6a1f;margin-left:-2px}
.view{display:block}
.vscroll{width:100%;overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;padding:2px 0 22px}
.vwin{position:relative;overflow:hidden;border-radius:12px;box-shadow:0 0 0 1px rgba(28,52,78,.14),0 14px 34px rgba(16,42,58,.16);display:none;margin:0 auto}
body:has(#q-zoom-full:checked){--kmac:1;--kph:1}
.small{display:none;margin:-4px 0 12px;font-size:13px;color:#5b6b7b}
.vwin.mac{width:calc(1728px * var(--kmac));height:calc(1050px * var(--kmac))}
.vwin.phone{width:calc(390px * var(--kph));height:calc(844px * var(--kph));border-radius:22px}
.vbox{position:absolute;left:0;top:0;transform-origin:0 0;overflow:hidden}
.vwin.mac .vbox{width:1728px;height:1050px;transform:scale(var(--kmac))}
.vwin.phone .vbox{width:390px;height:844px;transform:scale(var(--kph))}
.copy{display:none}
.cap{margin:2px 0 0;font-size:13px;color:#5b6b7b;text-align:center;display:none}
.note{margin:6px auto 0;max-width:70ch;font-size:13px;color:#5b6b7b;text-align:center}
:root{--kmac:.2;--kph:.8}
body:has(#q-night:checked){background:#10161c;color:#e6edf3}
body:has(#q-night:checked) .lead,body:has(#q-night:checked) .note,body:has(#q-night:checked) .cap,body:has(#q-night:checked) .grp > b{color:#aebdca}
body:has(#q-night:checked) .strip{background:rgba(30,38,47,.94);border-color:rgba(255,255,255,.1);box-shadow:0 6px 18px rgba(0,0,0,.35)}
body:has(#q-night:checked) .strip label{background:#2c3844;border-color:rgba(255,255,255,.12);color:#dfe8ef;box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 2px 0 rgba(0,0,0,.7),0 5px 7px rgba(0,0,0,.4),0 10px 14px rgba(0,0,0,.25)}
body:has(#q-night:checked) .q:checked + label{background:#cfe3f1;border-color:#e2eef6;color:#12283a;box-shadow:inset 0 2px 4px rgba(10,34,52,.42)}
body:has(#q-night:checked) .rec{color:#e0bd6a}
body:has(#q-night:checked) .vwin{box-shadow:0 0 0 1px rgba(255,255,255,.1),0 14px 34px rgba(0,0,0,.5)}
body:has(#q-app-fg:checked) .grp-cd,body:has(#q-app-cd:checked) .grp-fg{display:none}
body:has(#q-mac:checked) .vwin.mac,body:has(#q-phone:checked) .vwin.phone{display:block}
body:has(#q-mac:checked) .cap.mac,body:has(#q-phone:checked) .cap.phone{display:block}
#tip{position:fixed;left:50%;bottom:22px;transform:translate(-50%,12px);z-index:50;padding:9px 16px;border-radius:10px;font-size:13.5px;background:#fff;color:#1d2b38;border:1px solid rgba(20,50,74,.2);box-shadow:0 2px 0 rgba(20,50,74,.28),0 10px 22px rgba(20,50,74,.2);opacity:0;pointer-events:none;transition:opacity .2s,transform .2s;max-width:80vw}
#tip.on{opacity:1;transform:translate(-50%,0)}
@media (max-width:640px){.strip{gap:8px 12px;padding:8px}.strip label{padding:8px 9px;font-size:12.5px}h1{font-size:22px}}
@media (max-width:760px){.strip{position:static}.small{display:block}}
body:has(#q-night:checked) .small{color:#aebdca}
@media (prefers-reduced-motion:reduce){.strip label{transition:none}}
'''

def steps():
    """the scale of each window for the width of the viewer, in steps of 8 px (a script, where allowed, makes it exact)"""
    out = []
    for w in range(320, 1800 + 1, 8):
        av = w - 32
        out.append('@media (min-width:%dpx){:root{--kmac:%.4f;--kph:%.4f}}' % (w, min(1, av / 1728), min(1, av / 390)))
    return '\n'.join(out)

JS = r'''
(function(){try{
  var D=document,W=window,tip=D.getElementById("tip"),tt=0;
  function say(t){tip.textContent=t;tip.className="on";clearTimeout(tt);tt=setTimeout(function(){tip.className="";},2400);}
  function calm(){try{return W.matchMedia("(prefers-reduced-motion: reduce)").matches;}catch(e){return false;}}
  function night(){var n=D.getElementById("q-night");return !!(n&&n.checked);}
  var CFG=__CFG__;
  /* the exact scale of each window */
  var view=D.querySelector(".view");
  function fit(){var w=view.clientWidth;if(!w)return;D.documentElement.style.setProperty("--kmac",Math.min(1,w/1728).toFixed(5));D.documentElement.style.setProperty("--kph",Math.min(1,w/390).toFixed(5));}
  fit();W.addEventListener("resize",fit);if(W.ResizeObserver)new ResizeObserver(fit).observe(view);
  /* the hourglass turns over (Carpe Diem) */
  function turn(st){if(st.__busy)return;var up=st.classList.contains("cdx-up"),from=st.querySelector(up?".cdx-o3":".cdx-o2");
    if(calm()||!from||!from.animate){st.classList.toggle("cdx-up");return;}st.__busy=1;
    var a=from.animate([{transform:"rotate(0deg)"},{transform:"rotate(180deg)"}],{duration:1050,easing:"cubic-bezier(.62,0,.3,1)",fill:"forwards"});
    a.onfinish=function(){st.classList.toggle("cdx-up");setTimeout(function(){try{a.cancel();}catch(e){}st.__busy=0;},320);};}
  /* sparks fly from the anvil (the Forge) */
  function sparks(st,C){var box=st.querySelector(".cdx-lift");if(!box||calm())return;var flare=st.querySelector(".cdx-flare");
    if(flare&&flare.animate)flare.animate([{opacity:0,transform:"translate(-50%,-50%) scale(.6)"},{opacity:1,transform:"translate(-50%,-50%) scale(1)",offset:.18},{opacity:0,transform:"translate(-50%,-50%) scale(1.25)"}],{duration:900,easing:"ease-out"});
    var cv=st.__cv;if(!cv){cv=st.__cv=D.createElement("canvas");cv.className="cdx-sparks";cv.setAttribute("aria-hidden","true");box.appendChild(cv);}
    var r=box.getBoundingClientRect(),dpr=Math.min(1.25,W.devicePixelRatio||1),cw=Math.max(1,Math.round(r.width*dpr)),ch=Math.max(1,Math.round(r.height*dpr));
    if(cv.width!==cw||cv.height!==ch){cv.width=cw;cv.height=ch;}var g=cv.getContext("2d");if(!g)return;
    var ox=C.origin[0]*cw,oy=C.origin[1]*ch,s=cw/400,P=st.__p||(st.__p=[]);
    for(var i=0;i<70;i++){var ang=-Math.PI/2+(Math.random()-.5)*2.5,sp=(2.2+Math.random()*5.2)*s;P.push({x:ox+(Math.random()-.5)*18*s,y:oy+(Math.random()-.5)*6*s,vx:Math.cos(ang)*sp,vy:Math.sin(ang)*sp-1.2*s,life:0,max:34+Math.random()*40,w:(0.9+Math.random()*1.3)*s});}
    if(st.__run)return;st.__run=1;var lighter=night();
    var step=function(){if(D.hidden)P.length=0;g.clearRect(0,0,cw,ch);g.globalCompositeOperation=lighter?"lighter":"source-over";g.lineCap="round";
      for(var j=P.length-1;j>=0;j--){var p=P[j],px=p.x,py=p.y;p.vy+=.16*s;p.vx*=.985;p.x+=p.vx;p.y+=p.vy;p.life++;var k=p.life/p.max;if(k>=1||p.y>ch){P.splice(j,1);continue;}
        var hot=1-k;g.strokeStyle="rgba(255,"+Math.round(150+100*hot)+","+Math.round(40+150*hot*hot)+","+(.95*(1-k*k)).toFixed(3)+")";g.lineWidth=p.w*(1.2-.6*k);g.beginPath();g.moveTo(px-p.vx*1.6,py-p.vy*1.6);g.lineTo(p.x,p.y);g.stroke();}
      if(P.length)W.requestAnimationFrame(step);else{g.clearRect(0,0,cw,ch);st.__run=0;}};W.requestAnimationFrame(step);}
  D.addEventListener("click",function(e){var t=e.target;if(!t.closest)return;var cp=t.closest(".copy");if(!cp)return;
    var st=t.closest(".cdx-stage");if(st){if(cp.getAttribute("data-app")==="cd")turn(st);else sparks(st,CFG.fg);return;}
    var b=t.closest("#cd-door button");if(!b)return;var fr=cp.getAttribute("data-lang")==="fr";
    if(b.classList.contains("cdx-flag")){var q=D.getElementById(fr?"q-en":"q-fr");if(q)q.checked=true;return;}
    if(b.classList.contains("cdx-chip")&&!/More|Plus/.test(b.textContent)){[].forEach.call(b.parentNode.querySelectorAll(".cdx-chip"),function(x){x.classList.toggle("cdx-on",x===b);});return;}
    say((fr?"Dans l\u2019app\u00a0: ":"In the app: ")+(b.getAttribute("title")||(b.innerText||"").trim().split("\n")[0]));});
  D.addEventListener("keydown",function(e){var st=e.target&&e.target.closest&&e.target.closest(".cdx-stage");if(!st||!(e.key==="Enter"||e.key===" "))return;e.preventDefault();st.click();});
  /* the mark of the Words bar glides to the key pointed at */
  [].forEach.call(D.querySelectorAll(".cd-door-cluster"),function(row){var m=row.querySelector(".cdx-mark");if(!m)return;
    [].forEach.call(row.querySelectorAll("button"),function(k){var on=function(){m.style.setProperty("--mx",(k.offsetLeft+k.offsetWidth/2)+"px");};k.addEventListener("pointerenter",on);k.addEventListener("focus",on);});
    row.addEventListener("pointerleave",function(){m.style.removeProperty("--mx");});});
}catch(e){}})();'''

def radio(name, val, text, checked=False, extra=''):
    i = 'q-%s' % val
    return '<input class="q" type="radio" name="%s" id="%s"%s><label for="%s">%s</label>%s' % (name, i, ' checked' if checked else '', i, text, extra)

def page(doors):
    css_parts, wraps, copies, show = [PAGE_CSS, steps()], [], {'mac': [], 'phone': []}, []
    cfgs = {}
    for a, app, nm in APPS:
        tree, fonts, pics, cfg = door_css(app)
        cfgs[a] = {'origin': cfg.get('origin')}
        raw = json.load(open(D + '/raw/%s.json' % a))
        v = ''.join('%s:%s;' % kv for kv in raw['vars'].items())
        css_parts.append('\n'.join(fonts))
        g = GROUND[a]
        css_parts.append('.A-%s{%s%s}' % (a, ''.join('%s:%s;' % p for p in pics), v))
        css_parts.append('.A-%s .vbox{background:%s;color:var(--text-primary);font:16px/normal -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",system-ui,sans-serif;letter-spacing:normal;text-align:left;-webkit-font-smoothing:antialiased}'
                         'body:has(#q-night:checked) .A-%s .vbox{background:%s}.A-%s button{font:inherit;cursor:pointer}' % (a, g[0], a, g[1], a))
        for sz, (W, H) in SIZES.items():
            scope = 'S-%s-%s' % (a, sz)
            css_parts.append(emit(tree, W, H, scope))
            for bar, _ in BARS[a]:
                for lang in ('en', 'fr'):
                    d = doors['%s.%s.%s.%s' % (a, sz, bar, lang)]
                    h = re.sub(r'style="([^"]*)"', lambda m: 'style="%s"' % units(m.group(1), W, H), d['html'])
                    cls = 'C-%s-%s-%s-%s' % (a, sz, bar, lang)
                    copies[sz].append('<div class="copy A-%s %s %s" data-app="%s" data-lang="%s"><div class="vbox">%s</div></div>' % (a, scope, cls, a, lang, h))
                    show.append('body:has(#q-app-%s:checked):has(#q-%s-%s:checked):has(#q-%s:checked) .%s{display:block}' % (a, a, bar, lang, cls))
    css_parts.append('\n'.join(show))
    strip = ('<nav class="strip" aria-label="Switches">'
             '<div class="grp" role="radiogroup" aria-label="App"><b>App</b>' + radio('app', 'app-cd', 'Carpe Diem', True) + radio('app', 'app-fg', 'The Forge') + '</div>'
             '<div class="grp grp-cd" role="radiogroup" aria-label="Top bar of Carpe Diem"><b>Top bar</b>' +
             ''.join(radio('cdbar', 'cd-' + b, t, i == 0, '<span class="rec">\u2605</span>' if i == 0 else '') for i, (b, t) in enumerate(BARS['cd'])) + '</div>'
             '<div class="grp grp-fg" role="radiogroup" aria-label="Top bar of the Forge"><b>Top bar</b>' +
             ''.join(radio('fgbar', 'fg-' + b, t, i == 0, '<span class="rec">\u2605</span>' if i == 0 else '') for i, (b, t) in enumerate(BARS['fg'])) + '</div>'
             '<div class="grp" role="radiogroup" aria-label="Look"><b>Look</b>' + radio('look', 'classic', 'Classic', True) + radio('look', 'folio', 'Folio') + '</div>'
             '<div class="grp" role="radiogroup" aria-label="Light"><b>Light</b>' + radio('light', 'day', 'Day', True) + radio('light', 'night', 'Night') + '</div>'
             '<div class="grp" role="radiogroup" aria-label="Language"><b>Language</b>' + radio('lang', 'en', 'English', True) + radio('lang', 'fr', 'Fran\u00e7ais') + '</div>'
             '<div class="grp" role="radiogroup" aria-label="Screen"><b>Screen</b>' + radio('size', 'mac', 'Mac', True) + radio('size', 'phone', 'Phone') + '</div>'
             '<div class="grp" role="radiogroup" aria-label="Size"><b>Size</b>' + radio('zoom', 'zoom-fit', 'Fit', True) + radio('zoom', 'zoom-full', 'Actual size') + '</div>'
             '</nav>')
    body = ('<div class="wrap"><h1>The top bars of the two doors</h1>'
            '<p class="lead">Choose a top bar for each app with the keys below, in each look. Point at the keys of the door to see them rise. '
            'My recommendation is marked \u2605: 1 Objects for Carpe Diem, 1 Shelf for the Forge. Nothing here changes the apps.</p>'
            + strip + '<p class="small">On a small screen, choose Phone, or Actual size and slide the door sideways.</p>'
            '<main class="view"><div class="vscroll"><div class="vwin mac">' + ''.join(copies['mac']) + '</div><div class="vwin phone">' + ''.join(copies['phone']) + '</div></div>'
            '<p class="cap mac">As on your 16-inch Mac (1728 \u00d7 1050)</p><p class="cap phone">On a phone (390 \u00d7 844)</p></main>'
            '<p class="note">The keys of the door do nothing here; in the apps they open Display, the Guide and About, as now.</p></div>'
            '<div id="tip" role="status"></div>')
    js = JS.replace('__CFG__', json.dumps(cfgs))
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>The top bars of the two doors</title><style>' + '\n'.join(css_parts) + '</style></head>\n<body>' + body +
            '<script>' + js + '</script></body></html>\n')

if __name__ == '__main__':
    doors = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'doors.json')))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'doors_flat.html')
    h = page(doors)
    open(out, 'w', encoding='utf-8').write(h)
    print(out, len(h), 'bytes')
