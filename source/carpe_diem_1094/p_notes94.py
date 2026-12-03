"""1094 · the sticky notes as Ingenium's: the room kept below the line being written, the menus' raised rows, the raised swatches.

The owner's words (3 December 2026): "I want the automatic midscroll effect of the sticky notes from Ingenium added to Carpe Diem,
by that I mean the effect that autoscroll up to the middle of sticky notes in order to allow me to continue typing without the
text reaching the last [line] before moving slightly higher on the sticky notes which is tedious. I want that fixed. I want my
signature raised 3D popped out look upon hover of the sticky notes from Ingenium's sticky notes menu panel and its Live Preview
panel added to Carpe Diem's sticky notes menu and panel and applied throughout the app. I want the raised look of the colour
swatches of the sticky notes added to Carpe Diem as well, right now they all look flat and I hate that."

What Ingenium does, read in its sources (Ingenium 8.30):
- r370 (7.76): when the line being written comes within about three lines of a note's foot, the note scrolls gently so that line
  stands a little above the middle (42 per cent of the note's height), with blank room kept under the last line; for a note that
  keeps a size; the note keeps its size; Minimal motion and reduced motion scroll at once.
- r359 (7.69), her standard for a side menu, first made for the Live Preview panel's More and then given to the sticky note's
  menu: one raised card; its rows lie quietly in it and rise only under the pointer (a white face, a soft shadow, one pixel up,
  the accent's ink); a pressed row sinks to its seat.
- r398 (7.95, 7.97), her words: "Ingenium's signature popped out 2D lift from the sticky notes and the Live Preview panel": a
  card flat at rest; under the pointer its white face fades in, the raised shadow comes up and it rises 3 pixels with a spring;
  pressed, it sinks back.
- the paper swatches (and Schedae's dots): a lit lip, a shaded foot, a cast; under the pointer up 2 pixels and 8 per cent larger;
  pressed, down. By night a light falling from above on each, a bright lip, a shaded foot, a wall and a cast that read on the
  dark card (r359).

Carpe Diem now:
- a note's writing keeps room below the line being written (Ingenium's r370, its numbers unchanged). Carpe Diem grows a new note
  line by line up to four fifths of the window, which Ingenium does not; so a note that keeps a size is here one she has resized
  (its size kept with the note) or one grown to its tallest. A note she has resized keeps her size and no longer grows by
  itself: the writing scrolls inside it, as in Ingenium. A new note still grows line by line, as before, to its tallest;
- the note's menu takes Ingenium's standard for a side menu: one raised card, the rows quiet and rising under the pointer, in
  Carpe Diem's own colours (its blue on the row that rises, its navy in the shadows, its own card by night). Delete stays in
  Carpe Diem's quiet ink, as in pass 1092;
- the paper swatches stand up, by day and by night, in the note's menu, in the Schedae panel and in the floating windows' notes;
- the Schedae panel's notes lie flat and pop out under the pointer (r398's lift);
- through the app: the right-click menu (Cut, Copy, Paste and the rest), the Status menu at the top, and the floating windows'
  note menu take the same raised card and rising rows; and any menu later given the class cd-side-menu takes it.
What each key and row does is unchanged."""

CSS = r"""<style id="cd-1094-notes">
/* 1094 · the sticky notes as Ingenium's (the owner's words, 3 December 2026): see source/carpe_diem_1094. body:not(#cd94) gives these
   rules the weight of an id, over the page's older rules for keys (by day, in Folio, by night) that would raise every row at rest */
:root{--cd94-pop:inset 0 1px 0 rgba(255,255,255,.9),0 4px 0 rgba(16,42,58,.12),0 10px 17px rgba(16,42,58,.16),0 20px 36px rgba(16,42,58,.12);
  --cd94-row-hi:0 1px 1px rgba(16,42,58,.08),0 4px 10px rgba(16,42,58,.10);--cd94-face:linear-gradient(180deg,#fff,#f2f6f9);
  --cd94-card:#fff;--cd94-rim:rgba(16,42,58,.08);--cd94-card-sh:inset 0 1px 0 rgba(255,255,255,.5),0 8px 20px rgba(16,42,58,.16),0 22px 44px rgba(16,42,58,.14);
  --cd94-seat:inset 0 1px 3px rgba(16,42,58,.20),inset 0 0 0 1px rgba(16,42,58,.05)}
body[data-theme="night"]{--cd94-pop:inset 0 1px 0 rgba(255,255,255,.08),0 4px 0 rgba(0,0,0,.42),0 10px 17px rgba(0,0,0,.38),0 20px 36px rgba(0,0,0,.30);
  --cd94-row-hi:0 1px 1px rgba(0,0,0,.4),0 4px 10px rgba(0,0,0,.3);--cd94-face:linear-gradient(180deg,#2b3542,#242d38);
  --cd94-card:#1d242d;--cd94-rim:rgba(255,255,255,.08);--cd94-card-sh:inset 0 1px 0 rgba(255,255,255,.06),0 8px 20px rgba(0,0,0,.45),0 22px 44px rgba(0,0,0,.35);
  --cd94-seat:inset 0 1px 3px rgba(0,0,0,.55),inset 0 0 0 1px rgba(255,255,255,.04)}

/* the side menus: one raised card (Ingenium's r359) */
html body:not(#cd94) .sticky-card-menu-back > div,html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel,html body:not(#cd94) .cd-presence-menu.cd-presence-menu,html body:not(#cd94) .cd-side-menu.cd-side-menu{
  padding:8px !important;border-radius:16px !important;background:var(--cd94-card) !important;border:1px solid var(--cd94-rim) !important;
  -webkit-backdrop-filter:none !important;backdrop-filter:none !important;box-shadow:var(--cd94-card-sh) !important}
html body:not(#cd94) .sticky-card-menu-back > div{min-width:196px !important}
html body:not(#cd94) .cd-presence-menu.cd-presence-menu{border-color:rgba(27,107,147,.35) !important}
html body:not(#cd94)[data-theme="night"] .cd-presence-menu.cd-presence-menu{border-color:rgba(91,174,219,.32) !important}
html body:not(#cd94)[data-theme="night"] .cd-ctx-panel.cd-ctx-panel{color:#e8eef5 !important}
/* its rows quiet in it, each rising under the pointer */
html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn,html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"],
html body:not(#cd94) .cd-presence-menu.cd-presence-menu > button,html body:not(#cd94) .cd-side-menu.cd-side-menu > button{
  display:block;width:100% !important;box-sizing:border-box !important;text-align:left !important;margin:2px 0 0 !important;border:0 !important;
  background:transparent !important;box-shadow:none !important;border-radius:10px !important;animation:none !important;transform:none;filter:none !important;
  transition:transform .2s cubic-bezier(.34,1.3,.64,1),box-shadow .2s ease,background .14s ease,color .14s ease !important}
html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn,html body:not(#cd94) .cd-side-menu.cd-side-menu > button{padding:9px 12px !important;
  font:600 12.5px/1.35 -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",system-ui,sans-serif !important;color:var(--text-primary,#1d1d1f) !important}
html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"]{padding:9px 12px !important}
html body:not(#cd94) .cd-presence-menu.cd-presence-menu > button{display:flex}
html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn:hover,html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn:focus-visible,
html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:hover,html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:focus,
html body:not(#cd94) .cd-presence-menu.cd-presence-menu > button:hover,html body:not(#cd94) .cd-presence-menu.cd-presence-menu > button:focus-visible,
html body:not(#cd94) .cd-side-menu.cd-side-menu > button:hover,html body:not(#cd94) .cd-side-menu.cd-side-menu > button:focus-visible{
  background:var(--cd94-face) !important;box-shadow:var(--cd94-row-hi) !important;transform:translateY(-1px) !important;outline:none}
html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn:hover,html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn:focus-visible,
html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:hover,html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:focus,
html body:not(#cd94) .cd-side-menu.cd-side-menu > button:hover,html body:not(#cd94) .cd-side-menu.cd-side-menu > button:focus-visible{color:var(--accent-deep,#145671) !important}
html body:not(#cd94)[data-theme="night"] .sticky-card-menu-back > div > button.btn.btn:hover,html body:not(#cd94)[data-theme="night"] .sticky-card-menu-back > div > button.btn.btn:focus-visible,
html body:not(#cd94)[data-theme="night"] .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:hover,html body:not(#cd94)[data-theme="night"] .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:focus,
html body:not(#cd94)[data-theme="night"] .cd-side-menu.cd-side-menu > button:hover,html body:not(#cd94)[data-theme="night"] .cd-side-menu.cd-side-menu > button:focus-visible{color:var(--accent,#5BAEDB) !important}
html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn:active,html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:active,
html body:not(#cd94) .cd-presence-menu.cd-presence-menu > button:active,html body:not(#cd94) .cd-side-menu.cd-side-menu > button:active{
  transform:translateY(0) !important;transition-duration:.04s !important;box-shadow:var(--cd94-seat) !important}

/* the paper swatches stand up (Ingenium's, by day and by night) */
html body:not(#cd94) .sticky-card-menu-back [data-sn-col]{position:relative;
  box-shadow:inset 0 1.5px 1px rgba(255,255,255,.6),inset 0 -2px 2px rgba(16,42,58,.16),0 2px 0 rgba(16,42,58,.16),0 3px 6px rgba(16,42,58,.12) !important;
  transition:transform .14s cubic-bezier(.3,.9,.3,1),box-shadow .14s ease !important}
html body:not(#cd94) .sticky-card-menu-back [data-sn-col]:hover{transform:translateY(-2px) scale(1.08) !important;
  box-shadow:inset 0 1.5px 1px rgba(255,255,255,.65),inset 0 -2px 2px rgba(16,42,58,.14),0 3.5px 0 rgba(16,42,58,.15),0 6px 10px rgba(16,42,58,.14) !important}
html body:not(#cd94) .sticky-card-menu-back [data-sn-col]:active{transform:translateY(1px) !important;box-shadow:inset 0 2px 4px rgba(0,0,0,.3) !important}
html body:not(#cd94) .sticky-panel-back [data-pv] [data-cd-name]{
  box-shadow:inset 0 1.5px 1px rgba(255,255,255,.6),inset 0 -2px 2px rgba(16,42,58,.16),0 2px 0 rgba(16,42,58,.16),0 3px 6px rgba(16,42,58,.12) !important}
html body:not(#cd94)[data-theme="night"] .sticky-card-menu-back [data-sn-col],html body:not(#cd94)[data-theme="night"] .sticky-panel-back [data-pv] [data-cd-name]{
  box-shadow:inset 0 0 0 1px rgba(255,246,228,.26),inset 0 1.5px 1px rgba(255,255,255,.38),inset 0 -2px 3px rgba(0,0,0,.45),0 2px 0 rgba(0,0,0,.62),0 4px 8px rgba(0,0,0,.5),0 0 0 1px rgba(255,255,255,.05) !important}
html body:not(#cd94)[data-theme="night"] .sticky-card-menu-back [data-sn-col]:hover{
  box-shadow:inset 0 0 0 1px rgba(255,246,228,.32),inset 0 1.5px 1px rgba(255,255,255,.42),inset 0 -2px 3px rgba(0,0,0,.4),0 3.5px 0 rgba(0,0,0,.58),0 7px 12px rgba(0,0,0,.52),0 0 0 1px rgba(255,255,255,.07) !important}
html body:not(#cd94)[data-theme="night"] .sticky-card-menu-back [data-sn-col]:active{box-shadow:inset 0 0 0 1px rgba(255,246,228,.22),inset 0 2px 4px rgba(0,0,0,.6) !important}
html body:not(#cd94)[data-theme="night"] .sticky-card-menu-back [data-sn-col]::after,html body:not(#cd94)[data-theme="night"] .sticky-panel-back [data-pv] [data-cd-name]::after{
  content:"";position:absolute;left:0;top:0;right:0;bottom:0;border-radius:50%;pointer-events:none;
  background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.34) 0%,rgba(255,255,255,.10) 38%,rgba(255,255,255,0) 58%,rgba(0,0,0,.22) 100%)}
html body:not(#cd94)[data-theme="night"] .sticky-panel-back [data-pv] [data-cd-name]{position:relative}

/* the Schedae panel's notes: flat at rest, popping out under the pointer (Ingenium's r398) */
html body:not(#cd94) .sticky-panel-back [data-pv]{position:relative;z-index:0;margin:0 -8px !important;padding:9px 10px !important;border-radius:12px;
  transition:transform .32s cubic-bezier(.34,1.35,.64,1),box-shadow .22s ease,border-color .22s ease}
html body:not(#cd94) .sticky-panel-back [data-pv]::before{content:"";position:absolute;left:0;top:0;right:0;bottom:0;border-radius:inherit;z-index:-1;pointer-events:none;
  background:var(--cd94-face);opacity:0;transition:opacity .22s}
html body:not(#cd94) .sticky-panel-back [data-pv]::after{content:"";position:absolute;left:0;right:0;bottom:-7px;height:7px}
html body:not(#cd94) .sticky-panel-back [data-pv]:hover{z-index:1;transform:translateY(-3px) !important;box-shadow:var(--cd94-pop) !important;border-top-color:transparent !important}
html body:not(#cd94) .sticky-panel-back [data-pv]:hover::before{opacity:1}
html body:not(#cd94) .sticky-panel-back [data-pv]:hover + [data-pv]{border-top-color:transparent !important}

/* Minimal motion and reduced motion keep everything still (the face and the shadow still answer the pointer) */
html body:not(#cd94)[data-motion="minimal"] .sticky-card-menu-back [data-sn-col]:hover,html body:not(#cd94)[data-motion="minimal"] .sticky-card-menu-back > div > button.btn.btn:hover,
html body:not(#cd94)[data-motion="minimal"] .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:hover,html body:not(#cd94)[data-motion="minimal"] .cd-presence-menu.cd-presence-menu > button:hover,
html body:not(#cd94)[data-motion="minimal"] .cd-side-menu.cd-side-menu > button:hover,html body:not(#cd94)[data-motion="minimal"] .sticky-panel-back [data-pv]:hover{transform:none !important}
@media (prefers-reduced-motion:reduce){html body:not(#cd94) .sticky-card-menu-back [data-sn-col],html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn,
  html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"],html body:not(#cd94) .cd-presence-menu.cd-presence-menu > button,html body:not(#cd94) .cd-side-menu.cd-side-menu > button,html body:not(#cd94) .sticky-panel-back [data-pv]{transition:none !important}
  html body:not(#cd94) .sticky-card-menu-back [data-sn-col]:hover,html body:not(#cd94) .sticky-card-menu-back > div > button.btn.btn:hover,html body:not(#cd94) .cd-ctx-panel.cd-ctx-panel > button[role="menuitem"][data-cd-on="1"]:hover,
  html body:not(#cd94) .cd-presence-menu.cd-presence-menu > button:hover,html body:not(#cd94) .cd-side-menu.cd-side-menu > button:hover,html body:not(#cd94) .sticky-panel-back [data-pv]:hover{transform:none !important}}
</style>"""

# Ingenium's r370 (7.76), in Carpe Diem: the same numbers and the same steps; what a note "that keeps a size" is, in Carpe Diem
ROOM = r"""<script id="cd-1094-noteroom">
/* 1094 · a sticky note keeps room below the line being written (Ingenium's r370, 7.76): see source/carpe_diem_1094 */
(function(){
"use strict";
if(window.CdNoteRoom)return;
var W=window,D=document,AT=0.42;
function calm(){try{var m=D.body.getAttribute("data-motion");if(m==="minimal")return true;return !!(W.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches);}catch(e){return false;}}
/* where the caret stands, on the screen: a collapsed range has no box at a line's end, so a marker is put in for a moment */
function caretRect(body){var s=W.getSelection&&W.getSelection();if(!s||!s.rangeCount)return null;var r=s.getRangeAt(0);if(!body.contains(r.endContainer))return null;
  var q=r.cloneRange();q.collapse(false);var rs=q.getClientRects();if(rs.length&&rs[rs.length-1].height>0)return rs[rs.length-1];
  var m=D.createElement("span");m.textContent="​";try{q.insertNode(m);var b=m.getBoundingClientRect();var p=m.parentNode;p.removeChild(m);try{p.normalize();}catch(e){}
    try{s.removeAllRanges();s.addRange(r);}catch(e){}return b.height>0?b:null;}catch(e){try{if(m.parentNode)m.parentNode.removeChild(m);}catch(_){}return null;}}
/* the note behind a card, in the page's own list */
function noteOf(card){try{var id=card&&card.getAttribute("data-sn-id");return id&&typeof stickyById==="function"?stickyById(id):null;}catch(e){return null;}}
/* a note she has resized: its size is kept with it */
function kept(card){var n=noteOf(card);return !!(n&&n.h);}
/* Carpe Diem grows a new note line by line up to four fifths of the window: one at that height has grown to its tallest */
function tallest(card){try{return card.getBoundingClientRect().height>=Math.round((W.innerHeight||800)*0.8)-2;}catch(e){return false;}}
function sized(body){var card=body.closest(".sticky-note");if(!card)return false;
  return kept(card)||tallest(card)||body.scrollHeight>body.clientHeight+2+(body.__room>4?body.__room-4:0);}
function lineH(body){var cs=getComputedStyle(body),lh=parseFloat(cs.lineHeight);if(!(lh>0))lh=(parseFloat(cs.fontSize)||13)*1.45;return lh;}
/* room under the last line, so its end can rise to the middle: the note's own height is kept */
function room(body){var want=Math.round(body.clientHeight*(1-AT))-Math.round(lineH(body));if(want<0)want=0;
  if(body.__room!==want){body.__room=want;body.style.setProperty("padding-bottom",want+"px","important");}}
function keep(body){if(!body||!body.isConnected||D.activeElement!==body||!sized(body))return;var c=caretRect(body);if(!c)return;
  var br=body.getBoundingClientRect(),lh=lineH(body),foot=br.top+body.clientHeight;
  if(c.bottom<=foot-lh*3)return;   /* still more than three lines of room: nothing moves */
  room(body);var to=body.scrollTop+(c.top-br.top)-Math.round(body.clientHeight*AT);if(to<=body.scrollTop+1)return;
  try{body.scrollTo({top:to,behavior:calm()?"auto":"smooth"});}catch(e){body.scrollTop=to;}}
var T=0;function soon(body){if(T)cancelAnimationFrame(T);T=requestAnimationFrame(function(){T=0;try{keep(body);}catch(e){}});}
function isBody(t){return t&&t.nodeType===1&&t.classList&&t.classList.contains("sn-body")&&t.closest&&t.closest(".sticky-note");}
D.addEventListener("input",function(e){if(isBody(e.target))soon(e.target);},true);
D.addEventListener("keyup",function(e){if(!isBody(e.target))return;if(e.key==="Enter"||e.key==="ArrowDown"||e.key==="PageDown"||e.key==="End")soon(e.target);},true);
D.addEventListener("focusin",function(e){if(isBody(e.target)&&sized(e.target))room(e.target);},true);
/* a note resized by her keeps the right room */
if(typeof ResizeObserver!=="undefined"){var RO=new ResizeObserver(function(es){es.forEach(function(x){var b=x.target;if(b.__room!=null)room(b);});});
  new MutationObserver(function(){[].forEach.call(D.querySelectorAll(".sticky-note .sn-body"),function(b){if(!b.__cd94){b.__cd94=1;try{RO.observe(b);}catch(e){}}});}).observe(D.body||D.documentElement,{childList:true,subtree:true});}
W.CdNoteRoom={keep:keep,room:room,kept:kept,AT:AT};
})();
</script>"""

# the floating windows' notes (cd-mod-sticky, run in a room's own window): the same room below the line, the raised menu and swatches
POP = r"""
/* 1094 · the floating windows' notes as the main page's: the room kept below the line being written (Ingenium's r370), the note's
   menu one raised card with rows that rise under the pointer, and the paper swatches standing up (Ingenium's r359) */
(function(){'use strict';if(window.__cd94pop)return;window.__cd94pop=1;var D=document,W=window,AT=0.42;
function addCss(){if(D.getElementById('cd-stk-css94'))return;var s=D.createElement('style');s.id='cd-stk-css94';s.textContent=
'.cd-stk-menu{background:#fff !important;border:1px solid rgba(16,42,58,.08) !important;border-radius:16px !important;padding:8px !important;min-width:196px !important;box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 8px 20px rgba(16,42,58,.16),0 22px 44px rgba(16,42,58,.14) !important;}'
+'.cd-stk-menu .row{margin-top:2px !important;padding:9px 12px !important;border-radius:10px !important;font:600 12.5px/1.35 -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",system-ui,sans-serif !important;color:#1d1d1f !important;transition:transform .2s cubic-bezier(.34,1.3,.64,1),box-shadow .2s ease,background .14s ease,color .14s ease;}'
+'.cd-stk-menu .row:hover,.cd-stk-menu .row:focus-visible{background:linear-gradient(180deg,#fff,#f2f6f9) !important;box-shadow:0 1px 1px rgba(16,42,58,.08),0 4px 10px rgba(16,42,58,.10);transform:translateY(-1px);color:#145671 !important;outline:none;}'
+'.cd-stk-menu .row:active{transform:translateY(0);transition-duration:.04s;box-shadow:inset 0 1px 3px rgba(16,42,58,.20);}'
+'.cd-stk-menu .sw button{position:relative;box-shadow:inset 0 1.5px 1px rgba(255,255,255,.6),inset 0 -2px 2px rgba(16,42,58,.16),0 2px 0 rgba(16,42,58,.16),0 3px 6px rgba(16,42,58,.12);transition:transform .14s cubic-bezier(.3,.9,.3,1),box-shadow .14s ease;}'
+'.cd-stk-menu .sw button:hover{transform:translateY(-2px) scale(1.08);box-shadow:inset 0 1.5px 1px rgba(255,255,255,.65),inset 0 -2px 2px rgba(16,42,58,.14),0 3.5px 0 rgba(16,42,58,.15),0 6px 10px rgba(16,42,58,.14);}'
+'.cd-stk-menu .sw button:active{transform:translateY(1px);box-shadow:inset 0 2px 4px rgba(0,0,0,.3);}'
+'html.cd-dark .cd-stk-menu,body[data-theme="night"] .cd-stk-menu{background:#1d242d !important;border-color:rgba(255,255,255,.08) !important;box-shadow:inset 0 1px 0 rgba(255,255,255,.06),0 8px 20px rgba(0,0,0,.45),0 22px 44px rgba(0,0,0,.35) !important;}'
+'html.cd-dark .cd-stk-menu .row,body[data-theme="night"] .cd-stk-menu .row{color:#e8e8ea !important;}'
+'html.cd-dark .cd-stk-menu .row:hover,body[data-theme="night"] .cd-stk-menu .row:hover{background:linear-gradient(180deg,#2b3542,#242d38) !important;box-shadow:0 1px 1px rgba(0,0,0,.4),0 4px 10px rgba(0,0,0,.3);color:#5baedb !important;}'
+'html.cd-dark .cd-stk-menu .sw button,body[data-theme="night"] .cd-stk-menu .sw button{box-shadow:inset 0 0 0 1px rgba(255,246,228,.26),inset 0 1.5px 1px rgba(255,255,255,.38),inset 0 -2px 3px rgba(0,0,0,.45),0 2px 0 rgba(0,0,0,.62),0 4px 8px rgba(0,0,0,.5),0 0 0 1px rgba(255,255,255,.05);}'
+'html.cd-dark .cd-stk-menu .sw button::after,body[data-theme="night"] .cd-stk-menu .sw button::after{content:"";position:absolute;left:0;top:0;right:0;bottom:0;border-radius:50%;pointer-events:none;background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.34) 0%,rgba(255,255,255,.10) 38%,rgba(255,255,255,0) 58%,rgba(0,0,0,.22) 100%);}'
+'body[data-motion="minimal"] .cd-stk-menu .row:hover,body[data-motion="minimal"] .cd-stk-menu .sw button:hover{transform:none;}'
+'@media (prefers-reduced-motion:reduce){.cd-stk-menu .row,.cd-stk-menu .sw button{transition:none;}.cd-stk-menu .row:hover,.cd-stk-menu .sw button:hover{transform:none;}}';
(D.head||D.documentElement).appendChild(s);}
try{addCss();}catch(e){}
function calm(){try{if(D.body.getAttribute('data-motion')==='minimal')return true;return !!(W.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);}catch(e){return false;}}
function caretRect(body){var s=W.getSelection&&W.getSelection();if(!s||!s.rangeCount)return null;var r=s.getRangeAt(0);if(!body.contains(r.endContainer))return null;
  var q=r.cloneRange();q.collapse(false);var rs=q.getClientRects();if(rs.length&&rs[rs.length-1].height>0)return rs[rs.length-1];
  var m=D.createElement('span');m.textContent='​';try{q.insertNode(m);var b=m.getBoundingClientRect();var p=m.parentNode;p.removeChild(m);try{p.normalize();}catch(e){}
    try{s.removeAllRanges();s.addRange(r);}catch(e){}return b.height>0?b:null;}catch(e){try{if(m.parentNode)m.parentNode.removeChild(m);}catch(_){}return null;}}
function sized(body){var n=body.closest('.cd-stk-note');return !!(n&&(n.style.height||body.scrollHeight>body.clientHeight+2+(body.__room>4?body.__room-8:0)));}
function lineH(body){var cs=getComputedStyle(body),lh=parseFloat(cs.lineHeight);if(!(lh>0))lh=(parseFloat(cs.fontSize)||13)*1.45;return lh;}
function room(body){var want=Math.round(body.clientHeight*(1-AT))-Math.round(lineH(body));if(want<0)want=0;if(body.__room!==want){body.__room=want;body.style.setProperty('padding-bottom',want+'px','important');}}
function keep(body){if(!body||!body.isConnected||D.activeElement!==body||!sized(body))return;var c=caretRect(body);if(!c)return;
  var br=body.getBoundingClientRect(),lh=lineH(body),foot=br.top+body.clientHeight;if(c.bottom<=foot-lh*3)return;
  room(body);var to=body.scrollTop+(c.top-br.top)-Math.round(body.clientHeight*AT);if(to<=body.scrollTop+1)return;
  try{body.scrollTo({top:to,behavior:calm()?'auto':'smooth'});}catch(e){body.scrollTop=to;}}
var T=0;function soon(body){if(T)cancelAnimationFrame(T);T=requestAnimationFrame(function(){T=0;try{keep(body);}catch(e){}});}
function isBody(t){return t&&t.nodeType===1&&t.classList&&t.classList.contains('b')&&t.closest&&t.closest('.cd-stk-note');}
D.addEventListener('input',function(e){if(isBody(e.target))soon(e.target);},true);
D.addEventListener('keyup',function(e){if(!isBody(e.target))return;if(e.key==='Enter'||e.key==='ArrowDown'||e.key==='PageDown'||e.key==='End')soon(e.target);},true);
D.addEventListener('focusin',function(e){if(isBody(e.target)&&sized(e.target))room(e.target);},true);
})();"""

# Carpe Diem's own growth of a note (the page's script after cd-745): a note she resized keeps her size, and the room kept below the
# last line is not counted as writing to grow for
GROW_OLD = "var extra=body.scrollHeight-body.clientHeight;if(extra>2){"
GROW_NEW = ("if(window.CdNoteRoom&&CdNoteRoom.kept(note))return;"
            "var extra=body.scrollHeight-body.clientHeight-(body.__room>4?body.__room-4:0);if(extra>2){")


def apply(p, full):
    if not full:
        raise SystemExit("p_notes94: made on the owner's edition only")
    p.rep(GROW_OLD, GROW_NEW)
    # the floating windows' notes: the module's text ends with its own closing; ours is added after it
    a, b = p.block("cd-mod-sticky")
    blk = p.s[a:b]
    end = blk.rfind("</script>")
    if "__cd94pop" in blk:
        raise SystemExit("p_notes94: cd-mod-sticky already carries 1094")
    p.s = p.s[:a] + blk[:end] + POP + "\n" + blk[end:] + p.s[b:]
    # the night papers' painter laid a flat ring on each swatch, inline and important, so no raised look could show by night; the
    # raised night recipe above carries that same ring (inset 0 0 0 1px rgba(255,246,228,.26)) with its lip, foot, wall and cast
    p.rep("els[i].style.setProperty('box-shadow', 'inset 0 0 0 1px rgba(255,246,228,0.30)', 'important');", "", count=2)
    p.before_body_end(CSS + "\n" + ROOM)
