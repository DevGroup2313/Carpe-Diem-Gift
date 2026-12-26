"""the live page of both doors, from their own markup (raw/*.json) and the very same rules and script that go into the apps (src/)"""
import json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D + '/src'); sys.dont_write_bytecode = True
import door
GROUND = {'cd': {'day': '#f5f5f7', 'night': '#121013'}, 'fg': {'day': '#e9ecef', 'night': '#0a0c0f'}}
INNER = '''
(function(){
  var LANG = "en", D = document, root = D.documentElement;
  window.state = { lang: "en", mode: "classic", theme: "day", motion: "" };
  var RAW = JSON.parse(D.getElementById("raw").textContent);
  var tip = D.getElementById("tip"), tt = 0;
  function say(t){ tip.textContent = t; tip.className = "on"; clearTimeout(tt); tt = setTimeout(function(){ tip.className = ""; }, 2600); }
  function put(){ var o = D.getElementById("cd-door"); if(o) o.parentNode.removeChild(o); var h = D.createElement("div"); h.innerHTML = RAW[state.lang]; D.body.appendChild(h.firstElementChild); if(window.__cdxDress) window.__cdxDress(); }
  function look(q){
    if(q.mode) state.mode = q.mode; if(q.theme) state.theme = q.theme; if(q.motion !== undefined) state.motion = q.motion;
    D.body.classList.toggle("mode-folio", state.mode === "folio");
    if(state.theme === "night") D.body.setAttribute("data-theme","night"); else D.body.removeAttribute("data-theme");
    if(state.motion) D.body.setAttribute("data-motion", state.motion); else D.body.removeAttribute("data-motion");
    if(q.flat !== undefined){ if(q.flat) D.body.setAttribute("data-cd-lift-off","1"); else D.body.removeAttribute("data-cd-lift-off"); }
    var again = false, C = window.__cdxStage;
    if(q.lang && q.lang !== state.lang){ state.lang = q.lang; again = true; }
    if(q.bar && C.bars[q.bar] && q.bar !== C.bar){ C.bar = q.bar; C.pics = C.bars[q.bar].pics; C.draw = C.bars[q.bar].draw; again = true; }
    if(again) put();
  }
  window.__look = look;
  window.addEventListener("message", function(e){ var q = e.data; if(q && q.doors) look(q.doors); });
  D.addEventListener("click", function(e){
    var b = e.target.closest && e.target.closest("#cd-door button"); if(!b) return;
    var f = state.lang === "fr", t = (b.innerText || "").trim();
    if(b.classList.contains("cdx-flag")){ var l = f ? "en" : "fr"; look({ lang: l }); try{ parent.postMessage({ doorsLang: l }, "*"); }catch(x){} return; }
    if(b.classList.contains("cdx-chip") && !/More|Plus/.test(t)){ [].forEach.call(D.querySelectorAll(".cdx-chip"), function(x){ x.classList.toggle("cdx-on", x === b); }); return; }
    say((f ? "Dans l\\u2019app\\u00a0: " : "In the app: ") + (b.getAttribute("title") || t.split("\\n")[0]));
  });
  put();
  var h = (location.hash || "").slice(1).split(","); if(h[0]) look({ mode: h[0], theme: h[1] || "day", lang: h[2] || "en", bar: h[3] });
  try{ parent.postMessage({ doorsReady: 1 }, "*"); }catch(x){}
})();'''

def inner(app):
    d = json.load(open(D + '/raw/%s.json' % app))
    raw = {}
    for l in ('en', 'fr'):
        h = d[l]
        # the old seal is never drawn on this door: its drawing is left out of the preview to keep it light
        h = re.sub(r'(<div class="cdb3[^>]*>)[\s\S]*?(</span></span></div>)', r'\1</div>', h) if app == 'cd' else re.sub(r'(<div id="fsDoorSeal"[^>]*>)[\s\S]*?(</span></span></div>)', r'\1</div>', h)
        raw[l] = h
    v = ''.join('%s:%s;' % kv for kv in d['vars'].items())
    blocks = door.blocks_only('cd' if app == 'cd' else 'forge', True)
    g = GROUND[app]
    js = json.dumps(raw).replace('</', '<\\/')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Door</title>\n<style>:root{' + v + '}html,body{margin:0;height:100%;background:' + g['day'] + ';font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",system-ui,sans-serif;color:var(--text-primary);-webkit-font-smoothing:antialiased}'
            'body[data-theme="night"]{background:' + g['night'] + '}button{font:inherit;cursor:pointer}'
            '#tip{position:fixed;left:50%;bottom:26px;transform:translate(-50%,12px);z-index:100000;padding:9px 16px;border-radius:10px;font-size:13.5px;background:#fff;color:#1d2b38;border:1px solid rgba(20,50,74,.2);box-shadow:0 2px 0 rgba(20,50,74,.28),0 10px 22px rgba(20,50,74,.2);opacity:0;pointer-events:none;transition:opacity .2s,transform .2s;max-width:80vw}'
            '#tip.on{opacity:1;transform:translate(-50%,0)}body[data-theme="night"] #tip{background:#26323e;color:#eef5fa;border-color:rgba(255,255,255,.16);box-shadow:0 2px 0 rgba(0,0,0,.8),0 10px 22px rgba(0,0,0,.5)}</style></head>\n<body>\n<div id="tip" role="status"></div>\n<script type="application/json" id="raw">' + js + '</script>\n' + blocks + '<script>' + INNER + '</script>\n</body></html>')

if __name__ == '__main__':
    OUT = D + '/' + (sys.argv[1] if len(sys.argv) > 1 else 'pv'); os.makedirs(OUT, exist_ok=True)
    for a in ('cd', 'fg'):
        h = inner(a)
        open(OUT + '/%s.html' % a, 'w', encoding='utf-8').write(h)
        print(a, len(h))
