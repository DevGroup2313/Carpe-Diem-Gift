"""1095 · Vesta: Carpe Diem's Focus page, made as Ingenium's Vesta, in Carpe Diem's own dress.

The owner's words (3 December 2026): "please make the changes and also give Carpe Diem's Focus page the Vesta makeover redesign
and upgrade. I want Carpe Diem to have its own Vesta page with full and absolute parity with Ingenium's, please make the fix."
And, of every page: "I want you to give Carpe Diem its own 3D style pages looks and designs specifically curated and designed
for Carpe Diem and its theme and identity."

Read in Ingenium 8.30's sources: r290 (the head of a page: Blend's desk, the words and the keys), r291 (Vesta's head: stepping
stones across still water, drawn by the graphics chip), r295 (the stone meeting the water, as a sound) and r235 (the page in
parts, under four raised cards that are the tabs). Carpe Diem's page is drawn by the shared support module, which draws the
whole page again each minute and after each change; so the head and the tabs stand beside it, in the Focus section, before the
page the module draws, and the parts are given to its cards again each time it draws them.

- The page is named Vesta, as Ingenium's is: on the bar, in the guided tour, in the Guide and in what the app says of it (in
  French too: Vesta). The Focus room and the timer's Focus phase keep their names.
- The head: Ingenium's card, its size, its words and its keys (Open Today, Your routines), the line that says what the page
  is for, the hint in italics and the label that names the step in hand. Its window onto the water fills the card. The
  stones are the steps of the task in hand: the stone in the light is the step to do; a press of a stone and the water
  answers in one of six ways (never the same twice running; every seventh, the whole path), with the sound of a stone
  meeting water under Carpe Diem's own sound switch.
- Carpe Diem's dress, for its name (seize the day): by day a morning sky, clear blue overhead and warm cream at the horizon,
  a few clouds lit gold, over a lake of Carpe Diem's blue; the stones from darkest to lightest, as she asked of Ingenium's
  by day: Carpe Diem's deep blue first, pale blue grey, the pearl stone last, and the step in hand rimmed in gold. By night
  a deep navy sky full of stars, and the northern lights over the far shore in a pale gold hem, sea green and Carpe Diem's
  blue; the light stone first, the blue stone second and slate beyond, as she asked of Ingenium's by night. A short gold
  rule under the title, as under Carpe Diem's page titles. By night, in Folio and on a phone's width the head keeps the
  look of each.
- The page in parts, as Ingenium's: Today (Now, what today asks of you, your routines), Work (Steps, Time and the Inbox),
  Calm (Calm) and Supports (each support's switch). Each card-tab says what stands in its part now, read from the page
  itself; it rises in, lifts under the pointer, and pressed (or Enter, Space and the arrow keys) shows its part, whose cards
  rise in one after another. The part chosen last is kept on this device (cd.vesta.part.v1), only when she chooses it.
  Anything that scrolls to or focuses a card in another part (the guided tour, a key in Now) opens that part first. A
  low-energy day's card stays above the parts, in every one. When the module draws the page again, the part stays and
  nothing rises again.
- The scene draws only while it is in view and the window is shown: 20 frames a second at rest, 10 while the window is not
  in use, after two minutes with no touch or while she types, 60 under the pointer and in a flourish. Minimal motion, Calm
  mode and the system's reduced motion keep it still (Calm mode also keeps it silent). Without the graphics chip, a still
  picture of the sky and the water stands in its place.
"""

CSS = r"""<style id="cd-1095-vesta">
/* ============ 1095 · VESTA: Carpe Diem's Focus page as Ingenium's Vesta, in Carpe Diem's dress (see p_vesta95.py) ============ */
#section-focus.cdv-on{--cdv-ink1:#16242e;--cdv-ink2:#3b4e5b;--cdv-ink3:#556773;--cdv-acc:#1B6B93;--cdv-lacc:#145671;--cdv-hair:rgba(16,42,58,.12);
  --cdv-keyA:#ffffff;--cdv-keyB:#f0f5f8;--cdv-pa:#2b82ae;--cdv-pb:#1B6B93;--cdv-pedge:#0f4a66;
  --cdv-key:inset 0 -1.5px 0 rgba(16,42,58,.13),0 2px 0 rgba(16,42,58,.25),0 4px 5px rgba(16,42,58,.16),0 9px 14px rgba(16,42,58,.10);
  --cdv-keyhi:inset 0 -1.5px 0 rgba(16,42,58,.13),0 3px 0 rgba(16,42,58,.25),0 6px 8px rgba(16,42,58,.18),0 13px 20px rgba(16,42,58,.12);
  --cdv-press:inset 0 2px 5px rgba(16,42,58,.22),0 1px 1px rgba(16,42,58,.18);
  --cdv-pkey:inset 0 1px 0 rgba(255,255,255,.18),0 2px 0 var(--cdv-pedge),0 4px 6px rgba(16,42,58,.24),0 9px 16px rgba(16,42,58,.16);
  --cdv-pkeyhi:inset 0 1px 0 rgba(255,255,255,.18),0 3px 0 var(--cdv-pedge),0 6px 9px rgba(16,42,58,.26),0 13px 22px rgba(16,42,58,.18);
  --cdv-desk:radial-gradient(ellipse 75% 85% at 72% 42%,#ffffff 0%,#f4f1ea 52%,#e2eaef 100%);
  --cdv-ring:rgba(27,107,147,.14);--cdv-cast:0 1px 1px rgba(16,42,58,.04),0 4px 6px rgba(16,42,58,.05),0 14px 28px rgba(16,42,58,.08),0 34px 60px rgba(16,42,58,.09);
  --cdv-veil:linear-gradient(90deg,rgba(252,251,247,.84) 0%,rgba(252,251,247,.66) 28%,rgba(252,251,247,.26) 46%,rgba(252,251,247,0) 60%);
  --cdv-lsh:0 1px 2px rgba(255,255,255,.85),0 0 10px rgba(255,255,255,.45);
  --cdv-tabA:#ffffff;--cdv-tabB:#f1f5f8;--cdv-tabbd:rgba(16,42,58,.09);
  --cdv-tab:inset 0 1px 0 rgba(255,255,255,.9),0 1px 0 rgba(16,42,58,.10),0 3px 0 rgba(16,42,58,.05),0 6px 12px rgba(16,42,58,.08),0 14px 26px rgba(16,42,58,.07);
  --cdv-tabhi:inset 0 1px 0 rgba(255,255,255,.9),0 4px 0 rgba(16,42,58,.12),0 10px 17px rgba(16,42,58,.16),0 20px 36px rgba(16,42,58,.12);
  --cdv-tsel:inset 0 1px 0 rgba(255,255,255,.2),0 2px 0 var(--cdv-pedge),0 5px 9px rgba(16,42,58,.24),0 12px 22px rgba(16,42,58,.16);
  --cdv-icoBg:rgba(27,107,147,.10);--cdv-gold:#b88a3a;
  --cdv-serif:var(--cd-serif,Georgia,"Iowan Old Style","Times New Roman",serif);
  --cdv-sans:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
body[data-theme="night"] #section-focus.cdv-on{--cdv-ink1:#eef3f6;--cdv-ink2:#c9d6df;--cdv-ink3:#9fb2bf;--cdv-acc:#8fc4e6;--cdv-lacc:#a9d4ef;--cdv-hair:rgba(143,196,230,.14);
  --cdv-keyA:#25313c;--cdv-keyB:#1d2731;--cdv-pa:#4aa1cf;--cdv-pb:#2e7fab;--cdv-pedge:#123a52;
  --cdv-key:inset 0 1px 0 rgba(255,255,255,.07),inset 0 -2px 0 rgba(0,0,0,.45),0 2px 0 rgba(0,0,0,.75),0 4px 5px rgba(0,0,0,.5),0 9px 14px rgba(0,0,0,.36);
  --cdv-keyhi:inset 0 1px 0 rgba(255,255,255,.07),inset 0 -2px 0 rgba(0,0,0,.45),0 3px 0 rgba(0,0,0,.75),0 6px 8px rgba(0,0,0,.52),0 13px 20px rgba(0,0,0,.38);
  --cdv-press:inset 0 2px 6px rgba(0,0,0,.6),0 1px 1px rgba(0,0,0,.4);
  --cdv-pkey:inset 0 1px 0 rgba(255,255,255,.22),0 2px 0 var(--cdv-pedge),0 4px 6px rgba(0,0,0,.5),0 9px 16px rgba(0,0,0,.36);
  --cdv-pkeyhi:inset 0 1px 0 rgba(255,255,255,.22),0 3px 0 var(--cdv-pedge),0 6px 9px rgba(0,0,0,.52),0 13px 22px rgba(0,0,0,.4);
  --cdv-desk:radial-gradient(ellipse 75% 85% at 72% 42%,#172634 0%,#0f1922 52%,#090f15 100%);
  --cdv-ring:rgba(143,196,230,.13);--cdv-cast:0 14px 28px rgba(0,0,0,.45),0 34px 60px rgba(0,0,0,.4);
  --cdv-veil:linear-gradient(90deg,rgba(6,11,17,.62) 0%,rgba(6,11,17,.42) 28%,rgba(6,11,17,.14) 46%,rgba(6,11,17,0) 60%);
  --cdv-lsh:0 1px 3px rgba(2,6,12,.8),0 0 12px rgba(2,6,12,.45);
  --cdv-tabA:#232d37;--cdv-tabB:#1c252e;--cdv-tabbd:rgba(143,196,230,.12);
  --cdv-tab:inset 0 1px 0 rgba(255,255,255,.06),inset 0 -1px 0 rgba(0,0,0,.35),0 1px 0 rgba(0,0,0,.6),0 3px 0 rgba(0,0,0,.28),0 6px 12px rgba(0,0,0,.35),0 14px 26px rgba(0,0,0,.36);
  --cdv-tabhi:inset 0 1px 0 rgba(255,255,255,.08),0 4px 0 rgba(0,0,0,.6),0 10px 17px rgba(0,0,0,.45),0 20px 36px rgba(0,0,0,.4);
  --cdv-tsel:inset 0 1px 0 rgba(255,255,255,.24),0 2px 0 var(--cdv-pedge),0 5px 9px rgba(0,0,0,.5),0 12px 22px rgba(0,0,0,.36);
  --cdv-icoBg:rgba(143,196,230,.12);--cdv-gold:#d9b45a}
body.mode-folio:not([data-theme="night"]) #section-focus.cdv-on{--cdv-pa:#2a7aa2;--cdv-pb:#1f6f96;--cdv-pedge:#134b66;--cdv-ring:rgba(176,131,47,.24);
  --cdv-cast:0 1px 2px rgba(74,58,34,.16),0 6px 14px rgba(74,58,34,.14),0 16px 34px rgba(74,58,34,.12),0 34px 60px rgba(74,58,34,.08);
  --cdv-tabbd:rgba(176,131,47,.22);--cdv-tabB:#f7f4ee;
  --cdv-tab:inset 0 1.5px 0 rgba(255,255,255,.7),0 1px 2px rgba(74,58,34,.18),0 6px 14px rgba(74,58,34,.13),0 16px 30px rgba(74,58,34,.09);
  --cdv-tabhi:inset 0 1.5px 0 rgba(255,255,255,.7),0 4px 0 rgba(74,58,34,.12),0 10px 18px rgba(74,58,34,.16),0 22px 38px rgba(74,58,34,.12);
  --cdv-key:inset 0 1px 0 rgba(255,255,255,.7),inset 0 -1.5px 0 rgba(120,96,60,.14),0 1.5px 0 rgba(110,90,60,.22),0 3px 5px rgba(60,48,30,.12),0 8px 14px rgba(60,48,30,.07);
  --cdv-keyhi:inset 0 1px 0 rgba(255,255,255,.7),inset 0 -1.5px 0 rgba(120,96,60,.14),0 3px 0 rgba(110,90,60,.22),0 6px 9px rgba(60,48,30,.14),0 13px 20px rgba(60,48,30,.09)}
/* the module's own title and words give way to the head, which carries them */
html body #section-focus.cdv-on > #cd-focus-page .sc-top{display:none !important}
/* ---------- the head: Ingenium's card, its words and keys, in Carpe Diem's colours ---------- */
html body #section-focus .cdv-head{position:relative;height:470px;margin:6px 0 16px;border-radius:30px;overflow:hidden;isolation:isolate;background:var(--cdv-desk);color:var(--cdv-ink1);box-shadow:var(--cdv-cast)}
html body #section-focus .cdv-head::before{content:"";position:absolute;inset:0;z-index:4;pointer-events:none;background:var(--cdv-veil)}
html body #section-focus .cdv-head::after{content:"";position:absolute;inset:0;z-index:8;pointer-events:none;border-radius:inherit;box-shadow:inset 0 0 0 1px var(--cdv-ring),inset 0 1px 0 rgba(255,255,255,.28)}
html body #section-focus .cdv-words{position:absolute;left:40px;top:34px;z-index:5;width:470px;pointer-events:none}
html body #section-focus .cdv-words button{pointer-events:auto}
html body #section-focus .cdv-eyebrow{display:flex;gap:14px;font:600 11.5px/1 var(--cdv-sans);letter-spacing:.28em;text-transform:uppercase;color:var(--cdv-ink3)}
html body #section-focus .cdv-title{margin:12px 0 10px;padding:0;border:0;font:600 48px/1.04 var(--cdv-serif);letter-spacing:.004em;color:var(--cdv-ink1);background:none;text-shadow:none}
html body #section-focus .cdv-title::after{content:"";display:block;width:46px;height:2px;margin-top:12px;border-radius:2px;background:linear-gradient(90deg,var(--cdv-gold),rgba(184,138,58,0))}
html body #section-focus .cdv-lede{margin:0 0 16px;font:400 14px/1.55 var(--cdv-sans);color:var(--cdv-ink2)}
html body #section-focus .cdv-keys{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
html body:not(#cdv95) #section-focus .cdv-k{position:relative;display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:36px;padding:8px 16px;border-radius:12px !important;border:1px solid var(--cdv-hair) !important;
  background:linear-gradient(var(--cdv-keyA),var(--cdv-keyB)) !important;color:var(--cdv-ink1) !important;font:600 13px/1.2 var(--cdv-sans);cursor:pointer;box-shadow:var(--cdv-key) !important;transform:none;
  transition:transform .16s cubic-bezier(.34,1.35,.64,1),box-shadow .16s ease !important;-webkit-tap-highlight-color:transparent;text-shadow:none}
html body:not(#cdv95) #section-focus .cdv-k svg{width:16px;height:16px;flex:0 0 auto}
html body:not(#cdv95) #section-focus .cdv-k:hover{transform:translateY(-2px) !important;box-shadow:var(--cdv-keyhi) !important}
html body:not(#cdv95) #section-focus .cdv-k:active{transform:translateY(1px) !important;box-shadow:var(--cdv-press) !important;transition-duration:.06s !important}
html body:not(#cdv95) #section-focus .cdv-k.pri{background:linear-gradient(var(--cdv-pa),var(--cdv-pb)) !important;border-color:transparent !important;color:#fff !important;box-shadow:var(--cdv-pkey) !important;text-shadow:0 1px 1px rgba(8,30,44,.3)}
html body:not(#cdv95) #section-focus .cdv-k.pri:hover{box-shadow:var(--cdv-pkeyhi) !important}
html body:not(#cdv95) #section-focus .cdv-k.pri:active{box-shadow:var(--cdv-press) !important}
html body:not(#cdv95) #section-focus .cdv-k:focus-visible{outline:2.5px solid var(--cdv-acc);outline-offset:3px}
html body #section-focus .cdv-says{margin:12px 0 0;max-width:460px;font:400 12.5px/1.5 var(--cdv-sans);color:var(--cdv-ink3)}
html body #section-focus .cdv-hint{position:absolute;left:40px;bottom:24px;z-index:6;max-width:470px;margin:0;font:italic 500 16px/1.4 var(--cdv-serif);color:var(--cdv-ink3);pointer-events:none}
html body #section-focus .cdv-hint b{font-style:normal;font-weight:600;color:var(--cdv-ink1)}
/* the window onto the water fills the card; the words stand on its sky */
html body #section-focus .cdv-pool{position:absolute;left:0;top:0;right:0;bottom:0;z-index:2;overflow:hidden;touch-action:manipulation;-webkit-user-select:none;user-select:none}
html body #section-focus .cdv-cv{position:absolute;left:0;top:0;width:100%;height:100%;display:block}
html body #section-focus .cdv-pool[data-nogl]{background:linear-gradient(180deg,#a9cbe6 0%,#d8e6ef 22%,#f6efe0 33%,#b9d2e1 34%,#7fa9c2 70%,#5f8fab 100%)}
body[data-theme="night"] #section-focus .cdv-pool[data-nogl]{background:linear-gradient(180deg,#03070f 0%,#0b1a2c 26%,#173450 33%,#081422 34%,#050c15 100%)}
html body #section-focus .cdv-label{position:absolute;right:30px;bottom:24px;z-index:7;text-align:right;pointer-events:none;transition:opacity .3s ease}
html body #section-focus .cdv-label b{display:block;font:600 20px/1.1 var(--cdv-serif);letter-spacing:.03em;color:var(--cdv-ink1);text-shadow:var(--cdv-lsh)}
html body #section-focus .cdv-label small{display:block;max-width:340px;margin:3px 0 0 auto;font:600 11px/1.3 var(--cdv-sans);letter-spacing:.04em;color:var(--cdv-lacc);text-shadow:var(--cdv-lsh)}
html body #section-focus .cdv-label small:empty{display:none}
html body #section-focus .cdv-head.is-hold .cdv-label{opacity:.45}
/* ---------- the page in parts: four raised card-tabs (Ingenium's r235) ---------- */
html body #section-focus .cdv-bar{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:0 0 4px}
html body:not(#cdv95) #section-focus .cdv-tab{position:relative;display:flex;flex-direction:column;align-items:flex-start;gap:5px;min-width:0;min-height:88px;margin:0;padding:12px 14px;
  border-radius:14px !important;border:1px solid var(--cdv-tabbd) !important;background:linear-gradient(180deg,var(--cdv-tabA),var(--cdv-tabB)) !important;box-shadow:var(--cdv-tab) !important;
  color:var(--cdv-ink2) !important;font:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;transform:none;text-shadow:none;
  transition:transform .18s cubic-bezier(.34,1.35,.64,1),box-shadow .18s ease !important;animation:cdvRise .42s cubic-bezier(.2,.8,.2,1) backwards;animation-delay:calc(var(--i,0) * 60ms)}
html body:not(#cdv95) #section-focus .cdv-tab:hover{transform:translateY(-3px) !important;box-shadow:var(--cdv-tabhi) !important;color:var(--cdv-ink1) !important}
html body:not(#cdv95) #section-focus .cdv-tab:active{transform:translateY(1px) !important;transition-duration:.06s !important}
html body:not(#cdv95) #section-focus .cdv-tab:focus-visible{outline:2.5px solid var(--cdv-acc);outline-offset:3px}
html body #section-focus .cdv-top{display:flex;align-items:center;gap:8px;min-width:0;width:100%}
html body #section-focus .cdv-ico{display:inline-flex;width:30px;height:30px;flex:0 0 auto;align-items:center;justify-content:center;border-radius:9px;background:var(--cdv-icoBg);color:var(--cdv-acc)}
html body #section-focus .cdv-ico svg{width:18px;height:18px}
html body #section-focus .cdv-name{font:600 15px/1.2 var(--cdv-serif);letter-spacing:.03em;color:var(--cdv-ink1)}
html body #section-focus .cdv-chev{margin-left:auto;width:14px;height:14px;color:var(--cdv-ink3);transition:transform .18s ease}
html body #section-focus .cdv-tab:hover .cdv-chev{transform:translateX(2px)}
html body #section-focus .cdv-stat{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font:400 12.4px/1.45 var(--cdv-sans);color:var(--cdv-ink3);min-height:1.45em}
html body:not(#cdv95) #section-focus .cdv-tab[aria-selected="true"]{color:#fff !important;background:linear-gradient(180deg,var(--cdv-pa),var(--cdv-pb)) !important;border-color:var(--cdv-pedge) !important;box-shadow:var(--cdv-tsel) !important;text-shadow:0 1px 1px rgba(8,30,44,.32)}
html body #section-focus .cdv-tab[aria-selected="true"] .cdv-name{color:#fff}
html body #section-focus .cdv-tab[aria-selected="true"] .cdv-stat{color:rgba(255,255,255,.9)}
html body #section-focus .cdv-tab[aria-selected="true"] .cdv-ico{background:rgba(255,255,255,.18);color:#fff}
html body #section-focus .cdv-tab[aria-selected="true"] .cdv-chev{color:rgba(255,255,255,.85)}
html body #section-focus .cdv-says-bar{margin:8px 2px 14px;font:400 12.8px/1.5 var(--cdv-sans);color:var(--cdv-ink2);max-width:78ch}
html body #section-focus .sc-grid > .cdv-off{display:none !important}
html body #section-focus .sc-grid > .cdv-in{animation:cdvIn .38s cubic-bezier(.2,.8,.2,1) backwards;animation-delay:calc(var(--i,0) * 70ms)}
@keyframes cdvRise{from{opacity:0;transform:translateY(10px) scale(.985)}to{opacity:1;transform:none}}
@keyframes cdvIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
/* narrower: the words narrow as Ingenium's do; a phone keeps the words, then the water, then the hint */
@media (max-width:1180px){html body #section-focus .cdv-words{width:420px}}
@media (max-width:980px){html body #section-focus .cdv-words{width:360px}html body #section-focus .cdv-title{font-size:40px}html body #section-focus .cdv-hint{max-width:360px}}
@media (max-width:760px){html body #section-focus .cdv-head{height:auto;padding:24px 18px 22px}html body #section-focus .cdv-head::before{display:none}
  html body #section-focus .cdv-words{position:static;width:auto}
  html body #section-focus .cdv-pool{position:relative;left:auto;top:auto;right:auto;bottom:auto;height:270px;margin:14px -18px 0}
  html body #section-focus .cdv-hint{position:static;margin-top:14px;max-width:none}
  html body #section-focus .cdv-label{right:18px;bottom:14px}
  html body #section-focus .cdv-bar{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
  html body:not(#cdv95) #section-focus .cdv-tab{min-height:64px;padding:10px 11px}
  html body #section-focus .cdv-stat{-webkit-line-clamp:1}
  html body #section-focus .cdv-ico{width:26px;height:26px}html body #section-focus .cdv-ico svg{width:16px;height:16px}}
/* still: Minimal motion, Calm mode and the system's reduced motion */
body[data-motion="minimal"] #section-focus .cdv-tab,body[data-motion="minimal"] #section-focus .sc-grid > .cdv-in,body[data-motion="minimal"] #section-focus .cdv-k,
html[data-sc-calm] #section-focus .cdv-tab,html[data-sc-calm] #section-focus .sc-grid > .cdv-in,html[data-sc-calm] #section-focus .cdv-k{animation:none !important;transition:none !important}
html body[data-motion="minimal"]:not(#cdv95) #section-focus .cdv-tab:hover,html[data-sc-calm] body:not(#cdv95) #section-focus .cdv-tab:hover,
html body[data-motion="minimal"]:not(#cdv95) #section-focus .cdv-k:hover,html[data-sc-calm] body:not(#cdv95) #section-focus .cdv-k:hover{transform:none !important}
@media (prefers-reduced-motion:reduce){#section-focus .cdv-tab,#section-focus .sc-grid > .cdv-in,#section-focus .cdv-k{animation:none !important;transition:none !important}
  html body:not(#cdv95) #section-focus .cdv-tab:hover,html body:not(#cdv95) #section-focus .cdv-k:hover{transform:none !important}}
</style>"""

JS = r"""<script id="cd-1095-vesta-js">
/* 1095 · Vesta: Carpe Diem's Focus page as Ingenium's Vesta (r290, r291, r295, r235), in Carpe Diem's dress. See p_vesta95.py. window.CdVesta */
(function(){
"use strict";
if(window.CdVesta)return;
var W=window,D=document;
function $(id){return D.getElementById(id);}
function fr(){try{return state.lang==="fr";}catch(e){return false;}}
function T(en,f){return fr()?f:en;}
function mk(tag,cls,txt){var e=D.createElement(tag);if(cls)e.className=cls;if(txt!=null)e.textContent=txt;return e;}
function setText(e,s){if(e&&e.textContent!==s)e.textContent=s;}
function short(s,n){s=String(s==null?"":s).replace(/\s+/g," ").trim();if(s.length<=n)return s;var t=s.slice(0,n-1),sp=t.lastIndexOf(" ");return (sp>n*0.6?t.slice(0,sp):t)+"…";}
function colon(){return fr()?" : ":": ";}
function night(){return D.body.getAttribute("data-theme")==="night";}
function calm(){return D.documentElement.hasAttribute("data-sc-calm");}
function still(){return D.body.getAttribute("data-motion")==="minimal"||calm()||!!(W.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches);}
function SC(){return W.__cdSC||null;}
function sec(){return $("section-focus");}
function open(){var s=sec();return !!(s&&!s.classList.contains("hidden"));}
/* the pace: slower while the window is not in use, after two minutes with no touch, or while she types */
var lastAct=Date.now(),lastKey=0;
["pointerdown","pointermove","wheel","keydown","touchstart"].forEach(function(n){try{D.addEventListener(n,function(){lastAct=Date.now();if(n==="keydown")lastKey=lastAct;},{capture:true,passive:true});}catch(e){}});
function slow(){try{if(D.hasFocus&&!D.hasFocus())return true;}catch(e){}if(Date.now()-lastAct>120000)return true;var a=D.activeElement;return !!(a&&(/^(INPUT|TEXTAREA)$/.test(a.tagName)||a.isContentEditable)&&Date.now()-lastKey<1500);}

/* ---------- the stone meeting the water (Ingenium's r295), under Carpe Diem's sound switch; Calm mode keeps it silent ---------- */
var Snd=(function(){var ac=null,bus=null,NZ=null;
  function allowed(){try{if(calm())return false;if(W.cdSound&&typeof W.cdSound.on==="function")return !!W.cdSound.on();}catch(e){}return false;}
  function vol(){try{var v=Number(W.cdSound.volume());return isFinite(v)?Math.max(0,Math.min(1,v)):0.5;}catch(e){return 0.5;}}
  function room(c,sec,decay){var n=Math.floor(c.sampleRate*sec),b=c.createBuffer(2,n,c.sampleRate);for(var ch=0;ch<2;ch++){var d=b.getChannelData(ch);for(var i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,decay)*0.5;}return b;}
  function ctx(){var C=W.AudioContext||W.webkitAudioContext;if(!C)return null;if(!ac){try{ac=new C();}catch(e){ac=null;return null;}
      bus=ac.createGain();bus.gain.value=1;var cv=ac.createConvolver(),wet=ac.createGain();cv.buffer=room(ac,1.2,3.6);wet.gain.value=0.20;bus.connect(ac.destination);bus.connect(cv);cv.connect(wet);wet.connect(ac.destination);}
    if(ac.state!=="running"){try{ac.resume();}catch(e){}}return ac;}
  function nz(c){if(NZ&&NZ.__c===c)return NZ;var n=Math.floor(c.sampleRate*0.5),b=c.createBuffer(1,n,c.sampleRate),d=b.getChannelData(0);for(var k=0;k<n;k++)d[k]=Math.random()*2-1;b.__c=c;return NZ=b;}
  function voice(c,out,t,name,pan){var R=Math.random;
    function pn(node,p){if(c.createStereoPanner){var s=c.createStereoPanner();s.pan.value=Math.max(-1,Math.min(1,p));node.connect(s);s.connect(out);}else node.connect(out);}
    function slap(t0,amp,fc,dur,p){var n=c.createBufferSource();n.buffer=nz(c);var f=c.createBiquadFilter();f.type="bandpass";f.frequency.value=fc;f.Q.value=0.9;var h=c.createBiquadFilter();h.type="highpass";h.frequency.value=700;
      var g=c.createGain();g.gain.setValueAtTime(0.0001,t0);g.gain.exponentialRampToValueAtTime(amp,t0+0.002);g.gain.exponentialRampToValueAtTime(0.0001,t0+dur);n.connect(f);f.connect(h);h.connect(g);pn(g,p);n.start(t0,R()*0.4);n.stop(t0+dur+0.02);}
    function bub(t0,f0,rise,tau,amp,p){var o=c.createOscillator(),g=c.createGain();o.type="sine";o.frequency.setValueAtTime(f0,t0);o.frequency.exponentialRampToValueAtTime(f0*rise,t0+tau*3.2);
      g.gain.setValueAtTime(0.0001,t0);g.gain.exponentialRampToValueAtTime(amp,t0+0.003);g.gain.exponentialRampToValueAtTime(0.0001,t0+tau*5.0);o.connect(g);pn(g,p);o.start(t0);o.stop(t0+tau*5.0+0.03);}
    function drops(t0,n,amp,p){for(var k=0;k<n;k++){var tk=t0+0.06+R()*0.32,f=900+R()*1300;bub(tk,f,1.35+R()*0.3,0.010+R()*0.008,amp*(0.5+R()*0.6),p+(R()-0.5)*0.5);if(R()<0.5)slap(tk,amp*0.25,3200,0.012,p);}}
    function setDown(t0,p,k){slap(t0,0.020*k,2400,0.022,p);bub(t0+0.004,520+R()*160,1.7,0.020,0.045*k,p);}
    function plunk(t0,p,k){slap(t0,0.030*k,1900,0.035,p);bub(t0+0.006,240+R()*60,1.9,0.034,0.070*k,p);bub(t0+0.012,610+R()*120,1.5,0.012,0.020*k,p);drops(t0,3,0.018*k,p);}
    function skip(t0,p,n){var dt=0.20,a=1.0,tk=t0,pp=p;for(var k=0;k<n;k++){slap(tk,0.022*a,2700,0.016,pp);bub(tk+0.003,700+k*60,1.5,0.010,0.022*a,pp);tk+=dt;dt*=0.78;a*=0.78;pp+=0.16;}plunk(tk,pp,0.55);}
    if(name==="double"){setDown(t,pan,1.0);setDown(t+0.30,pan,0.8);}
    else if(name==="hop"){setDown(t,pan,0.45);plunk(t+0.43,pan,1.0);}
    else if(name==="swirl"){for(var k=0;k<5;k++)bub(t+k*0.16+R()*0.04,380+k*45,1.6,0.024,0.024*(1-k*0.12),pan+Math.sin(k*1.3)*0.35);}
    else if(name==="glint"){skip(t,pan-0.25,5);}
    else if(name==="chain"){for(var k2=0;k2<5;k2++)setDown(t+k2*0.32,(k2-2)*0.30,0.9-k2*0.08);}
    else if(name==="bloom"){plunk(t,pan,1.15);}
    else{plunk(t,pan,0.85);}}
  return {allowed:allowed,touch:function(name,i){if(!allowed())return false;var c=ctx();if(!c)return false;try{bus.gain.setValueAtTime(Math.max(0.0001,2*vol()),c.currentTime);}catch(e){}
    try{voice(c,bus,c.currentTime+0.01,name,i==null?0:(i-2)*0.22);}catch(e){return false;}return true;}};})();

/* ---------- the stones: stepping stones across still water (Ingenium's r291), in Carpe Diem's sky and water ---------- */
var Stones=(function(){
  var W0=0,H0=0,OX=0,host=null,cv=null,gl=null,pr=null,U={},raf=0,TMO=0,DUE=false,vis=true,shown=true,ok=false,q=1,lastDraw=0,slowN=0,t0=performance.now(),cur=0,N=5,cnt=5,overI=-1,
      lift=[0,0,0,0,0],dip=[0,0,0,0,0],rips=[],lastRing=-9,DRAWN=0;
  var CP=[0.12,1.12,5.7],TG=[0.32,0.55,-1.0],FOV=31*Math.PI/180;
  function sub(a,b){return [a[0]-b[0],a[1]-b[1],a[2]-b[2]];}function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
  function nrm(a){var l=Math.sqrt(dot(a,a))||1;return [a[0]/l,a[1]/l,a[2]/l];}function crs(a,b){return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];}
  var CF=nrm(sub(TG,CP)),CR=nrm(crs(CF,[0,1,0])),CU=crs(CR,CF),TAN=Math.tan(FOV/2);
  /* the path: x, z, the stone's half length, half width, half height, its turn; each rests with its centre a half height above the water */
  var S=[[-0.50,1.62,0.35,0.265,0.118,0.35],[0.02,0.36,0.33,0.25,0.112,-0.25],[0.52,-0.96,0.32,0.24,0.108,0.55],[0.94,-2.34,0.31,0.235,0.105,-0.1],[1.24,-3.75,0.30,0.23,0.102,0.4]],REST=0.5;
  var VS="attribute vec2 p;varying vec2 v;void main(){v=p*0.5+0.5;gl_Position=vec4(p,0.0,1.0);}";
  var FS=["precision highp float;varying vec2 v;",
  "uniform float uT,uN,uAsp,uTan,uOx;uniform vec3 uCP;uniform mat3 uCM;uniform vec4 uS[5];uniform vec4 uS2[5];uniform vec4 uRp[6];uniform vec4 uSw;uniform vec4 uGl;uniform float uCur,uOver;",
  "float h1(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}",
  "float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);",
  "  return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}",
  "float hn(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}",
  "float vn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(hn(i),hn(i+vec2(1.0,0.0)),f.x),mix(hn(i+vec2(0.0,1.0)),hn(i+vec2(1.0,1.0)),f.x),f.y);}",
  "float fbm(vec2 p){float s=0.0,a=0.5;for(int i=0;i<4;i++){s+=a*vn2(p);p=p*2.03+vec2(1.7,9.2);a*=0.5;}return s;}",
  "float hills(float az){float a=az+0.35;return 0.004+0.034*pow(vn2(vec2(a*1.7,1.0)),1.6)+0.016*vn2(vec2(a*4.8,3.0))+0.007*vn2(vec2(a*13.0,5.0))+0.003*vn2(vec2(a*31.0,7.0));}",
  "float stars(vec3 w){vec2 p=vec2(atan(w.x,-w.z)*70.0,asin(clamp(w.y,-1.0,1.0))*70.0);vec2 c=floor(p);vec2 f=fract(p)-0.5;float h=hn(c);if(h<0.84)return 0.0;",
  "  vec2 o=vec2(hn(c+3.1),hn(c+7.7))-0.5;float d=length(f-o*0.7);float tw=0.55+0.45*sin(uT*(0.8+h*3.0)+h*40.0);return smoothstep(0.10,0.0,d)*tw*(0.35+0.65*(h-0.84)/0.16);}",
  /* Carpe Diem's northern lights: a pale gold hem, sea green, and Carpe Diem's blue above */
  "vec3 auroraSky(vec3 w){float az=atan(w.x,-w.z);float el=asin(clamp(w.y,-1.0,1.0));vec3 col=vec3(0.0);",
  "  for(int L=0;L<3;L++){float fl=float(L);float x=az*(1.3+fl*0.35)+fl*3.1;",
  "    float base=0.06+fl*0.035+0.04*sin(x*1.2+uT*0.06+fl)+0.022*sin(x*3.0-uT*0.10+fl*2.0)+0.035*(vn2(vec2(x*0.7,uT*0.04+fl*5.0))-0.5);",
  "    float dy=el-base;float ry=vn2(vec2(x*16.0+uT*(0.20+fl*0.07),fl*7.0+uT*0.05));ry=pow(ry,1.6);",
  "    float wave=0.5+0.5*sin(x*2.2-uT*0.55+fl*1.7);wave=0.45+0.55*wave*wave;",
  "    float edge=smoothstep(-0.010,0.003,dy)*exp(-max(dy,0.0)/(0.075+0.03*fl));float a=edge*(0.30+0.70*ry)*wave*(0.66-fl*0.14);",
  "    float hh=clamp(smoothstep(0.010,0.200,dy)+0.14*sin(x*0.35+uT*0.03+fl*2.1),0.0,1.0);vec3 c=mix(vec3(0.34,1.0,0.76),vec3(0.36,0.64,1.0),hh);",
  "    c=mix(vec3(1.0,0.86,0.56),c,smoothstep(0.0,0.014,dy));col+=c*a;}",
  "  return col;}",
  /* the sky: by night deep navy, clear, full of stars; by day clear blue overhead and warm cream at the horizon, a few clouds lit gold */
  "vec3 skyBase(float up){vec3 c;if(uN>0.5){c=mix(vec3(0.09,0.20,0.36),vec3(0.012,0.025,0.065),pow(max(up,0.0),0.40));c+=vec3(0.14,0.32,0.52)*exp(-max(up,0.0)*12.0)*0.55;}",
  "  else{c=mix(vec3(1.0,0.955,0.88),vec3(0.26,0.55,0.96),smoothstep(0.0,0.17,max(up,0.0)))*1.22;c+=vec3(1.0,0.86,0.66)*exp(-max(up,0.0)*16.0)*0.22;}return c;}",
  "vec3 fogC(){return skyBase(0.07);}",
  "vec3 sky(vec3 w){float up=w.y;float el=asin(clamp(up,-1.0,1.0));float az=atan(w.x,-w.z);vec3 c=skyBase(up);",
  "  if(uN>0.5){c+=auroraSky(w)*1.65;c+=vec3(0.92,0.95,1.0)*stars(w)*smoothstep(0.035,0.12,up)*1.6;}",
  "  else{vec3 L=normalize(vec3(-0.5,0.35,-0.8));float s=max(dot(w,L),0.0);c+=vec3(1.0,0.93,0.78)*(pow(s,24.0)*0.55+pow(s,4.0)*0.16);",
  "    if(up>0.0){vec2 cp=w.xz/(up+0.10)*0.85+vec2(uT*0.006,0.0);float cl=fbm(cp*0.9);float m=smoothstep(0.46,0.66,cl)*smoothstep(0.0,0.08,up);",
  "      float lit=smoothstep(0.46,0.72,cl+0.08*vn2(cp*3.1));vec3 cc=mix(vec3(0.90,0.93,0.98)*1.30,vec3(1.0,0.985,0.95)*1.62,lit);c=mix(c,cc,m*0.95);}}",
  "  float hh=hills(az);if(el<hh&&el>-0.03){float k=clamp(el/max(hh,0.001),0.0,1.0);vec3 hc=uN>0.5?mix(vec3(0.07,0.13,0.22),vec3(0.045,0.08,0.15),k):mix(skyBase(0.0)*0.97,vec3(0.50,0.66,0.80)*1.10,0.35+0.4*k);",
  "    float hz=smoothstep(hh,hh-0.005,el);c=mix(c,hc,(uN>0.5?0.94:0.85)*hz);}",
  "  return c;}",
  "float mist(vec3 p){vec2 q=p.xz*vec2(0.85,0.55)+vec2(uT*0.045,uT*0.011);float m=vn(vec3(q,uT*0.02))*0.65+vn(vec3(q*2.3,uT*0.035+5.0))*0.35;return smoothstep(0.36,0.84,m)*exp(-max(p.y,0.0)*10.0);}",
  "vec3 mistC(){return mix(vec3(0.97,0.98,1.0),vec3(0.20,0.34,0.50),uN);}",
  "vec3 rL(vec3 d,float ang){float c=cos(ang),s=sin(ang);return vec3(c*d.x+s*d.z,d.y,-s*d.x+c*d.z);}",
  "vec3 rW(vec3 d,float ang){float c=cos(ang),s=sin(ang);return vec3(c*d.x-s*d.z,d.y,s*d.x+c*d.z);}",
  "float hitS(vec3 ro,vec3 rd,vec4 a,vec4 b,out vec3 nW,out vec3 pl){vec3 R=vec3(a.z,b.y,a.w);vec3 o=rL(ro-vec3(a.x,b.x,a.y),b.z)/R,d=rL(rd,b.z)/R;",
  "  float A=dot(d,d),B=dot(o,d),C=dot(o,o)-1.0,h=B*B-A*C;if(h<0.0)return 1e9;float t=(-B-sqrt(h))/A;if(t<0.0)return 1e9;vec3 pu=o+d*t;pl=pu*R;",
  "  vec3 nl=pu/R;nW=normalize(rW(nl,b.z));return t;}",
  "float hitStones(vec3 ro,vec3 rd,out vec3 n,out vec3 pl,out float id){float tb=1e9;id=-1.0;n=vec3(0.0,1.0,0.0);pl=vec3(0.0);",
  "  for(int i=0;i<5;i++){vec3 nn,pp;float t=hitS(ro,rd,uS[i],uS2[i],nn,pp);if(t<tb){vec3 pw=ro+rd*t;if(pw.y>-0.02){tb=t;n=nn;pl=pp;id=float(i);}}}return tb;}",
  /* each stone a smooth river pebble; its colours keep their places: by day Carpe Diem's deep blue first, pale blue grey, the pearl
     stone last; by night the light stone first, the blue stone second, slate beyond; the step in hand is rimmed in gold by day, in blue by night */
  "vec3 shadeStone(vec3 p,vec3 n,vec3 pl,float id,vec3 rd,float refl){",
  "  float g=vn(pl*9.0+id*7.0)*0.6+vn(pl*23.0+id*3.0)*0.4;n=normalize(n+(vec3(vn(pl*6.0+1.0),vn(pl*6.0+2.0),vn(pl*6.0+3.0))-0.5)*0.22);",
  "  float k=id<uCur-0.5?0.0:(abs(id-uCur)<0.5?1.0:2.0);vec3 al;",
  "  if(uN>0.5)al=id<0.5?vec3(0.88,0.90,0.93):(id<1.5?vec3(0.20,0.46,0.68):vec3(0.30,0.35,0.42));",
  "  else al=id<0.5?vec3(0.20,0.45,0.64):(id<3.5?vec3(0.60,0.76,0.90):vec3(0.96,0.93,0.86));",
  "  al*=0.80+0.40*g;al+=vec3(0.035)*step(0.80,vn(pl*88.0+id))-vec3(0.03)*step(0.82,vn(pl*67.0+id*5.0));",
  "  float wet=1.0-smoothstep(0.0,0.028,p.y);al*=1.0-0.42*wet;",
  "  vec3 L=normalize(vec3(-0.5,0.62,0.35));float di=max(dot(n,L),0.0);vec3 amb=mix(vec3(0.42,0.44,0.48),vec3(0.12,0.17,0.26),uN);float ao=0.50+0.50*smoothstep(-0.65,0.45,n.y);",
  "  vec3 c=al*(amb+di*mix(vec3(1.0,0.97,0.92)*1.02,vec3(0.72,0.84,1.0)*0.95,uN))*ao;float rim=pow(1.0-max(dot(-rd,n),0.0),3.0);c+=mix(vec3(1.0,0.96,0.88)*0.22,vec3(0.40,0.70,1.0)*0.55,uN)*rim*smoothstep(-0.2,0.6,n.y);",
  "  vec3 r=reflect(rd,n);float fz=0.04+0.96*pow(1.0-max(dot(-rd,n),0.0),5.0);float gl=mix(0.45,0.95,wet);",
  "  c+=sky(r)*fz*gl*1.3+pow(max(dot(r,L),0.0),mix(40.0,110.0,wet))*mix(0.45,0.85,wet)*mix(vec3(1.0),vec3(0.80,0.90,1.0),uN);",
  "  if(k>0.5&&k<1.5){c+=mix(vec3(0.22,0.16,0.05),vec3(0.10,0.24,0.36),uN)*pow(1.0-max(dot(-rd,n),0.0),2.0)*1.4;}",
  "  return c*refl;}",
  /* the water's surface: a slow swell, the lapping round each stone, and the rings */
  "float wh(vec2 p){float h=0.006*sin(p.x*2.1+uT*0.6)+0.005*sin(p.y*2.7-uT*0.5+p.x*0.6)+0.0035*sin((p.x+p.y)*4.3+uT*0.9);",
  "  h+=0.0016*sin(dot(p,vec2(9.0,4.0))+uT*1.6)+0.0013*sin(dot(p,vec2(-5.0,8.5))+uT*1.25)+0.0009*sin(dot(p,vec2(13.0,-6.0))+uT*2.1);",
  "  for(int i=0;i<5;i++){if(uS2[i].x<-1.0)continue;vec2 c=uS[i].xy;float yk=uS2[i].x/uS2[i].y;float wl=sqrt(max(0.05,1.0-yk*yk));float rr=length((p-c)/vec2(uS[i].z,uS[i].w))/wl;float r=length(p-c);",
  "    h+=0.005*sin(r*34.0-uT*2.2+float(i))*exp(-max(0.0,rr-1.0)*1.6)*step(1.0,rr);}",
  "  for(int j=0;j<6;j++){vec4 R=uRp[j];float age=uT-R.z;if(age>0.0&&age<6.0){float r=length(p-R.xy);float rad=age*0.55;",
  "    h+=R.w*exp(-pow((r-rad)/0.13,2.0))*sin((r-rad)*28.0)*exp(-age*0.5)*smoothstep(0.0,0.3,age);}}",
  "  {float age=uT-uSw.z;if(age>0.0&&age<7.0){vec2 d=p-uSw.xy;float r=length(d);h+=uSw.w*exp(-age*0.45)*sin(r*20.0-age*2.6+atan(d.y,d.x)*3.0)*exp(-max(0.0,r-0.32)*1.3)*smoothstep(0.0,0.4,age)*smoothstep(0.2,0.4,r);}}",
  "  return h;}",
  "vec3 tm(vec3 c){return 1.0-exp(-c*mix(1.75,1.38,uN));}",
  "void main(){vec2 sp=(v*2.0-1.0)*vec2(uAsp,1.0)*uTan+vec2(uOx,0.0);vec3 rd=normalize(uCM*vec3(sp,-1.0)),ro=uCP;",
  "  vec3 n,pl;float id;float ts=hitStones(ro,rd,n,pl,id);float tw=rd.y<0.0?-ro.y/rd.y:1e9;vec3 col;",
  "  if(ts<tw){vec3 p=ro+rd*ts;col=shadeStone(p,n,pl,id,rd,1.0);float dist=ts;col=mix(col,mistC(),mist(p)*mix(0.03,0.16,smoothstep(1.0,5.0,dist)));col=mix(col,fogC(),1.0-exp(-max(0.0,dist-5.0)*0.10));}",
  "  else if(tw<1e8){vec3 p=ro+rd*tw;float e=0.012;float hx=wh(p.xz+vec2(e,0.0))-wh(p.xz-vec2(e,0.0)),hz=wh(p.xz+vec2(0.0,e))-wh(p.xz-vec2(0.0,e));",
  "    vec3 wn=normalize(vec3(-hx/(2.0*e),1.0,-hz/(2.0*e)));vec3 r=reflect(rd,wn);",
  "    vec3 n2,pl2;float id2;float t2=hitStones(p+wn*0.002,r,n2,pl2,id2);vec3 rc=t2<1e8?shadeStone(p+r*t2,n2,pl2,id2,r,0.9):sky(r);float uw=uN*(1.0-smoothstep(0.30,0.50,v.x))*(1.0-smoothstep(0.50,0.72,v.y));rc*=1.0-0.5*uw;",
  "    float F=0.02+0.98*pow(1.0-max(dot(-rd,wn),0.0),5.0);vec3 deep=mix(vec3(0.16,0.42,0.60),vec3(0.015,0.035,0.06),uN);",
  "    float ao=1.0;for(int i=0;i<5;i++){if(uS2[i].x<-1.0)continue;float yk=uS2[i].x/uS2[i].y;float wl=sqrt(max(0.05,1.0-yk*yk));float rr=length((p.xz-uS[i].xy)/vec2(uS[i].z,uS[i].w));ao*=mix(0.5,1.0,smoothstep(wl,wl+0.5,rr));}",
  "    col=mix(deep*ao,rc,clamp(F*2.4+mix(0.42,0.12,uN),0.0,1.0))*mix(1.0,ao,0.5);",
  "    vec3 L=normalize(vec3(-0.5,0.35,-0.8));col+=pow(max(dot(r,L),0.0),140.0)*mix(vec3(1.0,0.97,0.90),vec3(0.78,0.88,1.0),uN)*1.4*(1.0-0.8*uw);",
  "    {float age=uT-uGl.z;if(age>0.0&&age<3.0){vec2 d=p.xz-uGl.xy;float rr=length(d);float g=exp(-pow((rr-0.3-age*0.85)/0.05,2.0))*exp(-age*0.9)*(0.55+0.45*sin(atan(d.y,d.x)*18.0+age*3.0));col+=mix(vec3(1.0,0.95,0.84),vec3(0.80,0.90,1.0),uN)*g*0.55;}}",
  "    float dist=tw;col=mix(col,mistC(),mist(p)*mix(0.03,0.16,smoothstep(1.0,5.0,dist)));float fog=1.0-exp(-max(0.0,dist-3.0)*0.085);col=mix(col,fogC(),fog);}",
  "  else{col=sky(rd);}",
  "  col=tm(col);gl_FragColor=vec4(col,1.0);}"].join("\n");
  function sh(type,src){var s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;}
  function cam(){if(!gl||!pr)return;gl.uniform1f(U.uAsp,W0/H0);gl.uniform1f(U.uOx,OX);gl.uniform1f(U.uTan,TAN);gl.uniformMatrix3fv(U.uCM,false,new Float32Array([CR[0],CR[1],CR[2],CU[0],CU[1],CU[2],-CF[0],-CF[1],-CF[2]]));}
  function init(){try{gl=cv.getContext("webgl",{premultipliedAlpha:true,alpha:true,antialias:false,powerPreference:"low-power"})||cv.getContext("experimental-webgl");}catch(e){gl=null;}if(!gl)return false;
    try{pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(pr));}catch(e){W.__cdvErr=String(e&&e.message||e);pr=null;return false;}
    gl.useProgram(pr);var b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
    var loc=gl.getAttribLocation(pr,"p");gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);U={};
    ["uT","uN","uAsp","uTan","uOx","uCP","uCM","uCur","uOver","uSw","uGl"].forEach(function(n){U[n]=gl.getUniformLocation(pr,n);});U.uS=gl.getUniformLocation(pr,"uS[0]");U.uS2=gl.getUniformLocation(pr,"uS2[0]");U.uRp=gl.getUniformLocation(pr,"uRp[0]");
    gl.uniform3fv(U.uCP,new Float32Array(CP));cam();return true;}
  /* a wide head brings the view closer (up to 1.55 times) and tilts it down a little, so the stones grow with the landscape (Ingenium 7.86);
     the stones stand to the right of the words; on a phone's width the water is under the words */
  function narrow(){return !!(W.matchMedia&&matchMedia("(max-width:760px)").matches);}
  function measure(){if(!host)return false;var w=Math.max(200,host.clientWidth||520),h=Math.max(160,host.clientHeight||424);if(w===W0&&h===H0)return false;W0=w;H0=h;
    var Z=Math.max(1,Math.min(1.55,(W0/H0)/2.6));TAN=Math.tan(FOV/2)/Z;var tg=[TG[0],TG[1]-0.42*(Z-1),TG[2]];CF=nrm(sub(tg,CP));CR=nrm(crs(CF,[0,1,0]));CU=crs(CR,CF);
    var vw=W.innerWidth||1440,L0=vw<=980?350:(vw<=1180?400:440);
    if(!narrow()&&W0>L0+200){var cx=L0+0.62*(W0-L0),s0=(cx-W0/2)/(W0/2);OX=-s0*(W0/H0)*TAN;}else OX=-0.24*(W0/H0)*TAN;
    cam();return true;}
  function size(){if(!cv||!W0||!H0)return;var d=Math.min(Math.min(2,Math.max(1,W.devicePixelRatio||1)),Math.sqrt(900000/(W0*H0)))*q;var w=Math.max(1,Math.round(W0*d)),h=Math.max(1,Math.round(H0*d));if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}}
  function proj(P){var vv=sub(P,CP),z=dot(vv,CF);var x=(dot(vv,CR)/z-OX)/TAN/(W0/H0),y=dot(vv,CU)/z/TAN;return [(x+1)/2*W0,(1-(y+1)/2)*H0,z];}
  function ring(i,amp,t){rips.push([S[i][0],S[i][1],t,amp]);if(rips.length>6)rips.shift();}
  /* a stone pressed answers in one of its ways (never the same twice running; every seventh, the whole path) */
  var FL=["ring","double","hop","swirl","glint","bloom"],lastF="",count=0,hop=[-9,-9,-9,-9,-9],SW=[0,0,-99,0],GL=[0,0,-99,0],SOUNDED=0;
  function now(){return (performance.now()-t0)/1000;}
  function flourish(i){var t=now();count++;var name=count%7===0?"chain":(function(){var c=FL.filter(function(n){return n!==lastF;});return c[Math.floor(Math.random()*c.length)];})();lastF=name;
    if(name==="ring"){dip[i]=0.02;ring(i,0.014,t);}
    else if(name==="double"){dip[i]=0.016;ring(i,0.011,t);setTimeout(function(){ring(i,0.009,now());},300);}
    else if(name==="hop"){hop[i]=t;setTimeout(function(){ring(i,0.016,now());},430);}
    else if(name==="swirl"){dip[i]=0.01;SW=[S[i][0],S[i][1],t,0.009];}
    else if(name==="glint"){GL=[S[i][0],S[i][1],t,1];ring(i,0.007,t);}
    else if(name==="bloom"){dip[i]=0.032;ring(i,0.012,t);setTimeout(function(){ring(i,0.006,now());},180);}
    else{for(var k=0;k<cnt;k++)(function(k){setTimeout(function(){dip[k]=0.018;ring(k,0.010,now());},Math.abs(k-i)*320);})(k);}
    try{if(Snd.touch(name,i))SOUNDED++;}catch(x){}host.setAttribute("data-flourish",name);kick();}
  function frame(ts){raf=0;if(!vis||!shown||!ok||!gl)return;
    var t=(ts-t0)/1000,st=still(),gap=(overI>=0||t-Math.max(SW[2],GL[2],Math.max.apply(null,hop))<3)?16:(slow()?100:50);if(!DUE&&ts-lastDraw<gap*0.85){later(gap);return;}DUE=false;
    if(lastDraw){if(ts-lastDraw>gap*1.9)slowN++;else slowN=Math.max(0,slowN-1);if(slowN>12&&q>0.7){q=Math.max(0.7,q*0.85);slowN=0;size();}}lastDraw=ts;
    /* the step in hand sends out a ring every seven seconds */
    if(!st&&t-lastRing>7){lastRing=t;ring(Math.max(0,Math.min(cnt-1,cur)),0.013,t);}
    var a=[],b=[],r=[];for(var i=0;i<N;i++){lift[i]+=((i===overI?0.016:0)-lift[i])*0.18;dip[i]*=0.88;var hp=t-hop[i],hl=hp>0&&hp<0.45?0.05*Math.sin(Math.PI*hp/0.45):0;var bob=st?0:Math.sin(t*2*Math.PI/7+i*0.9)*0.004;
      a.push(S[i][0],S[i][1],S[i][2],S[i][3]);b.push(i<cnt?S[i][4]*REST+lift[i]-dip[i]+bob+hl:-9,S[i][4],S[i][5],0);}
    for(var j=0;j<6;j++){var R=rips[j];if(R)r.push(R[0],R[1],R[2],R[3]);else r.push(0,0,-99,0);}
    gl.viewport(0,0,cv.width,cv.height);gl.uniform1f(U.uT,st?2.0:t);gl.uniform1f(U.uN,night()?1:0);gl.uniform1f(U.uCur,cur);gl.uniform1f(U.uOver,overI);
    gl.uniform4fv(U.uS,new Float32Array(a));gl.uniform4fv(U.uS2,new Float32Array(b));gl.uniform4fv(U.uRp,new Float32Array(r));gl.uniform4fv(U.uSw,new Float32Array(SW));gl.uniform4fv(U.uGl,new Float32Array(GL));gl.drawArrays(gl.TRIANGLE_STRIP,0,4);DRAWN++;
    if(!st||overI>=0||dip.some(function(x){return x>0.002;}))later(gap);}
  function later(gap){var wl=gap*0.85-(performance.now()-lastDraw);if(gap>=40&&wl>4){raf=-1;TMO=setTimeout(function(){TMO=0;raf=0;DUE=true;kick();},wl);}else raf=requestAnimationFrame(frame);}
  function kick(){if(raf===-1){clearTimeout(TMO);TMO=0;raf=0;}if(!raf)raf=requestAnimationFrame(frame);}
  function hit(p){for(var i=0;i<cnt;i++){var my=S[i][4]*(REST+0.3),c=proj([S[i][0],my,S[i][1]]),e=proj([S[i][0]+S[i][2],my,S[i][1]]),rw=Math.abs(e[0]-c[0])*1.05+6,rh=rw*0.52;
      var u=(p.x-c[0])/rw,vv=(p.y-c[1])/rh;if(u*u+vv*vv<1)return i;}return -1;}
  function mount(el){host=el;cv=D.createElement("canvas");cv.className="cdv-cv";cv.setAttribute("aria-hidden","true");host.appendChild(cv);if(W.matchMedia&&matchMedia("(pointer: coarse)").matches)q=0.75;measure();size();ok=init();
    if(!ok){host.setAttribute("data-nogl","1");return;}
    cv.addEventListener("webglcontextlost",function(e){try{e.preventDefault();}catch(x){}ok=false;},false);
    cv.addEventListener("webglcontextrestored",function(){ok=init();if(ok){host.removeAttribute("data-nogl");size();kick();}else host.setAttribute("data-nogl","1");},false);
    W.addEventListener("resize",function(){if(measure()){size();kick();}});
    function at(e){var r=cv.getBoundingClientRect();return {x:(e.clientX-r.left)/r.width*W0,y:(e.clientY-r.top)/r.height*H0};}
    host.addEventListener("pointermove",function(e){var i=hit(at(e));if(i!==overI){overI=i;cv.style.cursor=i>=0?"pointer":"default";kick();}});
    host.addEventListener("pointerleave",function(){overI=-1;kick();});
    host.addEventListener("pointerdown",function(e){var i=hit(at(e));if(i<0)return;if(e.pointerType!=="mouse"){overI=i;setTimeout(function(){overI=-1;kick();},420);}flourish(i);});
    try{new IntersectionObserver(function(es){var e=es[es.length-1];var hh=e.boundingClientRect.height,sn=e.isIntersecting&&!(hh>0&&e.intersectionRect.height<hh*0.3);vis=sn;if(vis)kick();},{threshold:[0,0.1,0.2,0.3,0.4,0.5,1],rootMargin:"-48px 0px 0px 0px"}).observe(host);}catch(e){}
    D.addEventListener("visibilitychange",function(){shown=!D.hidden;if(shown)kick();});kick();}
  return {mount:mount,kick:function(){if(ok)kick();},resize:function(){if(!host)return;if(measure())size();if(ok)kick();},
    setSteps:function(n,c){n=Math.max(1,Math.min(N,n|0));if(n===cnt&&c===cur)return;cnt=n;cur=c;if(ok)kick();},
    press:function(i){if(host&&i>=0&&i<cnt)flourish(i);},centre:function(i){if(!host||i<0||i>=N)return null;var my=S[i][4]*(REST+0.3),c=proj([S[i][0],my,S[i][1]]);return {x:c[0],y:c[1]};},
    state:function(){return {cnt:cnt,cur:cur,w:W0,h:H0,q:q,ok:ok,drawn:DRAWN,vis:vis,sounded:SOUNDED,flourish:host?host.getAttribute("data-flourish"):null};}};})();

/* ---------- the head, the parts and their words ---------- */
var HD=null,BAR=null,MOUNTED=false,LAST="",LANG="",CUR="",OBS=null,KEY="cd.vesta.part.v1",PREF="";
try{PREF=String(W.localStorage.getItem(KEY)||"");}catch(e){PREF="";}
function svg(d){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'+d+'</svg>';}
var SUN=svg('<circle cx="12" cy="12" r="4"/><path d="M12 2.8v2.4M12 18.8v2.4M2.8 12h2.4M18.8 12h2.4M5.5 5.5l1.7 1.7M16.8 16.8l1.7 1.7M5.5 18.5l1.7-1.7M16.8 7.2l1.7-1.7"/>');
var ROUT=svg('<path d="M5 7h14M5 12h14M5 17h9"/>');
var CHEV='<svg class="cdv-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M9 6l6 6-6 6"/></svg>';
/* the parts: which cards each holds (by the card's name in the support module); a card no part names goes to Today; a low-energy day's card stands above them all */
var PARTS=[
  {k:"today",t:["Today","Aujourd’hui"],i:SUN,m:["now","today","routines"],
    says:["What is in front of you now, what today asks of you, and your routines for starting and ending the study day.","Ce qui est devant vous maintenant, ce que la journée vous demande, et vos routines pour commencer et finir la journée d’étude."]},
  {k:"work",t:["Work","Travail"],i:svg('<path d="M9 6.5h10.5M9 12h10.5M9 17.5h10.5"/><path d="M4 6.2l1.2 1.2L7.4 5M4 11.7l1.2 1.2L7.4 10.5"/><circle cx="5.2" cy="17.5" r="1.3"/>'),m:["steps","time","inbox"],
    says:["Your task as small steps, time you can see, and the Inbox for the thoughts that come while you work.","Votre tâche en petites étapes, le temps visible, et la Boîte pour les pensées qui viennent pendant le travail."]},
  {k:"calm",t:["Calm","Calme"],i:svg('<path d="M5 19c8.5 0 14-5.5 14-14C10.5 5 5 10.5 5 19z"/><path d="M5 19l7.5-7.5"/>'),m:["calm"],
    says:["A quieter screen when things feel like too much, a low-energy day when you need one, and the Focus room.","Un écran plus calme quand tout semble trop, un jour à faible énergie quand il le faut, et la salle de concentration."]},
  {k:"supports",t:["Supports","Aides"],i:svg('<rect x="3" y="5" width="18" height="6" rx="3"/><circle cx="15" cy="8" r="1.8"/><rect x="3" y="13" width="18" height="6" rx="3"/><circle cx="9" cy="16" r="1.8"/>'),m:["supports"],
    says:["Each support has its own switch. Off, it leaves the page and the side buttons alone; on, it is here and in Display, under Support.","Chaque aide a son propre réglage. Désactivée, elle laisse la page et les boutons de côté tranquilles ; activée, elle est ici et dans Affichage, sous Soutien."]}];
function grid(){var h=$("cd-focus-page");return h?h.querySelector(".sc-page > .sc-grid"):null;}
function cardName(c){return c.getAttribute("data-sc-card")||"";}
function isCard(c){return !!(c&&c.nodeType===1&&c.hasAttribute("data-sc-card")&&cardName(c)!=="low");}
function partFor(c){var id=cardName(c);for(var i=0;i<PARTS.length;i++)if(PARTS[i].m.indexOf(id)>=0)return PARTS[i].k;return "today";}
/* the task in hand, read from the support module as it is; nothing is written */
function stepNow(){var S=SC(),t=null;try{t=S&&typeof S.current==="function"?S.current():null;}catch(e){t=null;}var n=t&&Array.isArray(t.steps)?t.steps.length:0,i=-1;
  if(n){for(var k=0;k<n;k++)if(!t.steps[k].done&&!t.steps[k].skip){i=k;break;}if(i<0)for(var j=0;j<n;j++)if(!t.steps[j].done){i=j;break;}}
  return {t:t,n:n,i:i};}
/* what each part holds at this moment, read from the page's own state; nothing here is guessed */
function status(k){try{var S=SC(),s=stepNow();
  if(k==="today"){if(S&&typeof S.lowToday==="function"&&S.lowToday())return T("A low-energy day: only what is essential","Un jour à faible énergie : seulement l’essentiel");
    if(s.n&&s.i>=0)return T("Step ","Étape ")+(s.i+1)+T(" of "," sur ")+s.n+colon()+short(s.t.steps[s.i].t,60);
    if(S&&typeof S.on==="function"&&S.on("routines")&&typeof S.suggestedRoutine==="function"){var r=S.suggestedRoutine();if(r){var nm=typeof S.rName==="function"?String(S.rName(r)).replace(/^\S+\s/,""):String(r.name||"");if(nm)return T("A good moment for: ","Un bon moment pour : ")+short(nm,48);}}
    if(s.n)return T("All steps of “"+short(s.t.title,40)+"” are done","Toutes les étapes de « "+short(s.t.title,40)+" » sont faites");
    return T("Nothing planned yet","Rien de prévu pour l’instant");}
  if(k==="work"){var out=[],p=(typeof pomo!=="undefined")?pomo:null,fmt=(typeof pomoFmt==="function")?pomoFmt:null,len=(typeof pomoPhaseLen==="function")?pomoPhaseLen:null;
    if(p&&p.running&&fmt)out.push((p.phase==="focus"?T("Focus","Concentration"):T("Break","Pause"))+colon()+fmt(p.remaining)+T(" left"," restantes"));
    else if(p&&fmt&&len&&p.remaining<len(p.phase))out.push(T("Paused","En pause")+colon()+fmt(p.remaining)+T(" left"," restantes"));
    else if(s.n&&s.i>=0)out.push(T("Next","Ensuite")+colon()+short(s.t.steps[s.i].t,52));
    else out.push(T("Steps, a timer and the Inbox","Les étapes, un minuteur et la Boîte"));
    var n=0;try{n=(state.support&&Array.isArray(state.support.box))?state.support.box.length:0;}catch(e){n=0;}var inbox=!(S&&typeof S.on==="function")||S.on("inbox");
    if(n&&inbox)out.push(n===1?T("1 thought in the Inbox","1 pensée dans la Boîte"):T(n+" thoughts in the Inbox",n+" pensées dans la Boîte"));
    return out.join(" · ");}
  if(k==="calm"){var on=!!(S&&typeof S.on==="function"&&S.on("calm")),low=!!(S&&typeof S.lowToday==="function"&&S.lowToday());
    return T("Calm mode "+(on?"on":"off")+" · "+(low?"a low-energy day":"a usual day"),"Mode calme "+(on?"activé":"désactivé")+" · "+(low?"un jour à faible énergie":"un jour ordinaire"));}
  if(k==="supports"){var c=D.querySelector('#cd-focus-page [data-sc-card="supports"]');if(!c)return T("Each support’s own switch","Le réglage de chaque aide");var rows=c.querySelectorAll(".sc-sw"),tot=0,ons=0;
    [].forEach.call(rows,function(r){var b=r.querySelector(".sc-seg button");if(!b)return;tot++;if(b.getAttribute("aria-pressed")==="true")ons++;});
    return tot?T(ons+" of "+tot+" on",ons+" sur "+tot+" activées"):T("Each support’s own switch","Le réglage de chaque aide");}
}catch(e){}return "";}
function lede(){var l=D.querySelector("#cd-focus-page .sc-lede"),t=l&&l.textContent.replace(/\s+/g," ").trim();
  return t||T("Support that fits how you study: one step at a time, time you can see, a calm screen when you need it, and a place for every stray thought.","Une aide qui suit votre façon d’étudier : une étape à la fois, le temps visible, un écran calme quand il le faut, et une place pour chaque pensée qui passe.");}
function hero(){var h=mk("section","cdv-head"),w=mk("div","cdv-words"),eb=mk("div","cdv-eyebrow"),ebs=mk("span");h.setAttribute("aria-labelledby","cdvTitle");eb.setAttribute("aria-hidden","true");eb.appendChild(ebs);w.appendChild(eb);
  var t=mk("h2","cdv-title","Vesta");t.id="cdvTitle";w.appendChild(t);var ld=mk("p","cdv-lede");w.appendChild(ld);
  var keys=mk("div","cdv-keys");function key(id,cls,ico,fn){var b=mk("button",cls);b.type="button";b.id=id;b.innerHTML=ico;var s=mk("span");b.appendChild(s);b.addEventListener("click",function(e){e.preventDefault();fn();});keys.appendChild(b);return s;}
  var k1=key("cdvToday","cdv-k pri",SUN,today),k2=key("cdvRoutines","cdv-k",ROUT,routines);w.appendChild(keys);
  var says=mk("p","cdv-says");w.appendChild(says);h.appendChild(w);
  var pool=mk("div","cdv-pool");pool.setAttribute("role","img");h.appendChild(pool);
  var tag=mk("div","cdv-label");tag.appendChild(mk("b"));tag.appendChild(mk("small"));pool.appendChild(tag);
  var hint=mk("p","cdv-hint");h.appendChild(hint);
  pool.addEventListener("pointerenter",function(){h.classList.add("is-hold");});pool.addEventListener("pointerleave",function(){h.classList.remove("is-hold");});
  return {el:h,eb:ebs,title:t,lede:ld,k1:k1,k2:k2,says:says,pool:pool,tag:tag,hint:hint};}
function bar(){var b=mk("div","cdv-bar");b.setAttribute("role","tablist");
  PARTS.forEach(function(P,i){var t=mk("button","cdv-tab");t.type="button";t.setAttribute("role","tab");t.id="cdvT-"+P.k;t.setAttribute("data-part",P.k);t.style.setProperty("--i",i);
    var top=mk("span","cdv-top"),ic=mk("span","cdv-ico");ic.innerHTML=P.i;top.appendChild(ic);var nm=mk("span","cdv-name");nm.id="cdvN-"+P.k;top.appendChild(nm);top.insertAdjacentHTML("beforeend",CHEV);
    var st=mk("span","cdv-stat");st.id="cdvS-"+P.k;t.appendChild(top);t.appendChild(st);t.setAttribute("aria-labelledby",nm.id);t.setAttribute("aria-describedby",st.id);t.setAttribute("aria-controls","cdvPanel");
    t.addEventListener("click",function(){show(P.k,true,true);});b.appendChild(t);});
  b.addEventListener("keydown",function(e){var k=e.key;if(k!=="ArrowLeft"&&k!=="ArrowRight"&&k!=="Home"&&k!=="End")return;var ts=[].slice.call(b.querySelectorAll(".cdv-tab")),i=ts.indexOf(D.activeElement);if(i<0)return;e.preventDefault();
    var j=k==="Home"?0:k==="End"?ts.length-1:(i+(k==="ArrowRight"?1:-1)+ts.length)%ts.length;show(ts[j].getAttribute("data-part"),true,true);ts[j].focus();});
  var says=mk("p","cdv-says-bar");says.id="cdvSays";says.setAttribute("aria-live","polite");return {el:b,says:says};}
function words(){if(!HD)return;LANG=fr()?"fr":"en";
  setText(HD.eb,T("One step at a time","Une étape à la fois"));setText(HD.lede,lede());
  setText(HD.k1,T("Open Today","Ouvrir Aujourd’hui"));setText(HD.k2,T("Your routines","Vos routines"));
  setText(HD.says,T("Time you can see, the day’s steps one at a time, and a calm sound when you need it.","Le temps visible, les étapes du jour une à une, et un son calme quand il le faut."));
  HD.hint.innerHTML=T("Your step is the stone in the light; the ones behind it are done. <b>Press a stone</b> and the water answers, a little differently each time.","Votre étape est la pierre dans la lumière ; celles d’avant sont faites. <b>Touchez une pierre</b> et l’eau répond, un peu autrement à chaque fois.");
  if(BAR){BAR.el.setAttribute("aria-label",T("Vesta, in parts","Vesta, en parties"));PARTS.forEach(function(P){setText($("cdvN-"+P.k),T(P.t[0],P.t[1]));});}
  LAST="";paint();paintStats();sayPart();}
function paint(){if(!HD)return;var s=stepNow(),cur=0,b=T("One step at a time","Une étape à la fois"),sm=T("Nothing planned yet","Rien de prévu pour l’instant");
  if(s.n&&s.i<0){cur=99;b=T("Every step done","Toutes les étapes sont faites");sm=short(s.t.title||T("Your task","Votre tâche"),40);}
  else if(s.n){var s0=Math.max(0,Math.min(s.i-1,s.n-5));cur=s.i-s0;b=T("Step "+(s.i+1)+" of "+s.n,"Étape "+(s.i+1)+" sur "+s.n);sm=short((s.t.steps[s.i]||{}).t||"",44);}
  /* the five stones always stand above the water (Ingenium 7.86); the step in hand is the one in the light */
  if(MOUNTED)Stones.setSteps(5,cur);var key=b+"|"+sm;if(key===LAST)return;LAST=key;
  setText(HD.tag.querySelector("b"),b);setText(HD.tag.querySelector("small"),sm);
  HD.pool.setAttribute("aria-label",T("Stepping stones across still water. ","Des pierres de gué sur l’eau calme. ")+b+(sm?colon()+sm:"")+".");}
function paintStats(){if(!BAR)return;PARTS.forEach(function(P){setText($("cdvS-"+P.k),status(P.k));});}
function sayPart(){if(!BAR)return;var P=PARTS.filter(function(x){return x.k===CUR;})[0];if(P)setText(BAR.says,T(P.says[0],P.says[1]));}
function show(k,mine,anim){if(!PARTS.some(function(P){return P.k===k;}))k=PARTS[0].k;var changed=CUR!==k;CUR=k;var s=sec();if(s)s.setAttribute("data-cdv-part",k);
  var g=grid();if(g){g.id="cdvPanel";g.setAttribute("role","tabpanel");g.setAttribute("aria-labelledby","cdvT-"+k);var n=0,go=!!anim&&changed&&!still();
    [].forEach.call(g.children,function(c){if(!isCard(c))return;var on=partFor(c)===k;c.classList.toggle("cdv-off",!on);
      if(on){if(go){c.classList.remove("cdv-in");void c.offsetWidth;c.style.setProperty("--i",n);c.classList.add("cdv-in");}n++;}else c.classList.remove("cdv-in");});}
  if(BAR)[].forEach.call(BAR.el.querySelectorAll(".cdv-tab"),function(t){var on=t.getAttribute("data-part")===k;t.setAttribute("aria-selected",on?"true":"false");t.tabIndex=on?0:-1;});
  sayPart();if(mine){PREF=k;try{W.localStorage.setItem(KEY,k);}catch(e){}}paintStats();}
/* a card reached from elsewhere (scrolled to or focused: the guided tour, a key in Now) opens its part first */
function reach(el){try{if(!HD||!el||el.nodeType!==1||!el.closest)return;var c=el.closest("#section-focus .sc-grid > .cdv-off");if(!c)return;show(partFor(c),false,true);}catch(e){}}
(function wrapReveal(){try{var EP=Element.prototype,HP=HTMLElement.prototype;
  function wrap(obj,name,pre){var o=obj[name];if(typeof o!=="function"||o.__cdv95)return;var n=function(){pre(this);return o.apply(this,arguments);};try{Object.keys(o).forEach(function(k){n[k]=o[k];});}catch(e){}n.__cdv95=1;obj[name]=n;}
  wrap(EP,"scrollIntoView",function(el){reach(el);});wrap(EP,"scrollIntoViewIfNeeded",function(el){reach(el);});wrap(HP,"focus",function(el){if(el.isConnected)reach(el);});}catch(e){}})();
/* the keys never move the page; what they open is said when it is out of sight */
function said(el,words){try{var r=el&&el.getBoundingClientRect();if(r&&(r.top>W.innerHeight-60||r.bottom<60)){var S=SC();if(S&&typeof S.toast==="function")S.toast(words);}}catch(e){}}
function today(){show("today",true,true);said(grid(),T("Today is open, below the stones.","Aujourd’hui est ouvert, sous les pierres."));}
function routines(){var r=D.querySelector('#cd-focus-page [data-sc-card="routines"]');
  if(!r){show("supports",true,true);var S=SC();if(S&&typeof S.toast==="function")S.toast(T("Your routines are switched off; they can be switched on here, in Supports.","Vos routines sont désactivées ; elles s’activent ici, dans Aides."));return;}
  show("today",true,true);said(r,T("Your routines are open, below the stones.","Vos routines sont ouvertes, sous les pierres."));}
function build(){var s=sec(),host=$("cd-focus-page");if(!s||!host)return false;if(HD&&HD.el.isConnected)return true;
  HD=hero();BAR=bar();s.insertBefore(HD.el,host);s.insertBefore(BAR.el,host);s.insertBefore(BAR.says,host);s.classList.add("cdv-on");words();return true;}
function apply(anim){if(!HD)return;if((fr()?"fr":"en")!==LANG)words();else setText(HD.lede,lede());show(CUR||PREF||PARTS[0].k,false,!!anim);paint();}
function on(){if(!open()||!$("cd-focus-page"))return;if(!build())return;
  if(!MOUNTED){MOUNTED=true;Stones.mount(HD.pool);}
  if(!OBS&&typeof MutationObserver==="function"){var q=0;OBS=new MutationObserver(function(){if(q)return;q=setTimeout(function(){q=0;apply(false);},0);});OBS.observe($("cd-focus-page"),{childList:true,subtree:true,characterData:true});}
  apply(!CUR);Stones.resize();}
/* the module draws the Focus page when the page is shown; the head and the parts follow it */
function hook(){var o=W.showSection;if(typeof o!=="function"||o.__cdv95)return;var n=function(id){var r=o.apply(this,arguments);try{if(id==="focus")setTimeout(on,0);}catch(e){}return r;};
  try{Object.keys(o).forEach(function(k){n[k]=o[k];});}catch(e){}n.__cdv95=1;W.showSection=n;}
(function wait(n){hook();if(open()&&SC()&&grid()){on();return;}if(n<300)setTimeout(function(){wait(n+1);},300);})(0);
setInterval(function(){try{hook();if(!HD||!open()||D.hidden)return;if((fr()?"fr":"en")!==LANG)words();paint();paintStats();}catch(e){}},1000);
try{new MutationObserver(function(){if(MOUNTED)Stones.kick();}).observe(D.body,{attributes:true,attributeFilter:["data-theme","data-motion"]});}catch(e){}
try{new MutationObserver(function(){if(MOUNTED)Stones.kick();}).observe(D.documentElement,{attributes:true,attributeFilter:["data-sc-calm"]});}catch(e){}
W.CdVesta={on:on,show:function(k,remember){if(k)show(k,!!remember,true);return CUR||null;},part:function(){return CUR||null;},
  parts:function(){return PARTS.map(function(P){return {key:P.k,name:T(P.t[0],P.t[1]),cards:P.m.slice()};});},status:status,paint:paint,
  press:function(i){Stones.press(i);},centre:function(i){return Stones.centre(i);},sound:function(){return Snd.allowed();},
  state:function(){return {head:!!(HD&&HD.el.isConnected),mounted:MOUNTED,part:CUR||null,stones:MOUNTED?Stones.state():null,label:HD?[HD.tag.querySelector("b").textContent,HD.tag.querySelector("small").textContent]:null};},
  kick:function(){Stones.kick();}};
})();
</script>"""

# The page is named Vesta, as Ingenium's is: (old, new, how many times the old wording stands in build 1094)
RENAMES = [
    ('const EN_NAV = { home: "Home", focus: "Focus",', 'const EN_NAV = { home: "Home", focus: "Vesta",', 1),
    ('"nav.focus": "Concentration",', '"nav.focus": "Vesta",', 1),
    ('if(b){var t=T("Focus","Concentration");if(b.textContent!==t)b.textContent=t;}', 'if(b){var t="Vesta";if(b.textContent!==t)b.textContent=t;}', 1),
    ('pageTitle:function(){return "\U0001F9ED "+T("Focus","Concentration");},', 'pageTitle:function(){return "Vesta";},', 1),
    ('SC.toast(T("A task with small steps, on the Focus page.","Une tâche en petites étapes, sur la page Concentration."));',
     'SC.toast(T("A task with small steps, on the Vesta page.","Une tâche en petites étapes, sur la page Vesta."));', 1),
    # the guided tour's chapter
    ("return { chap: 'Focus', chapFr: 'Concentration',", "return { chap: 'Vesta', chapFr: 'Vesta',", 1),
    ("card('The Focus page', 'La page Concentration',", "card('The Vesta page', 'La page Vesta',", 1),
    ("t: '\U0001F9ED The Focus page',", "t: '\U0001F9ED The Vesta page',", 1),
    ("b: 'Focus, beside Home on the bar,", "b: 'Vesta, beside Home on the bar,", 1),
    ("tip: 'When the day feels scattered, open Focus first.", "tip: 'When the day feels scattered, open Vesta first.", 1),
    ("t: '\U0001F9ED La page Concentration',", "t: '\U0001F9ED La page Vesta',", 1),
    ("b: 'Concentration, à côté de l’Accueil sur la barre,", "b: 'Vesta, à côté de l’Accueil sur la barre,", 1),
    ("ouvrez d’abord Concentration. Elle montre", "ouvrez d’abord Vesta. Elle montre", 1),
    ("Home and the Focus page keep only what is essential", "Home and the Vesta page keep only what is essential", 1),
    ("L’Accueil et la page Concentration ne gardent", "L’Accueil et la page Vesta ne gardent", 1),
    ("Each help you met on the Focus page has its own switch", "Each help you met on the Vesta page has its own switch", 1),
    ("Chaque aide rencontrée sur la page Concentration y a son réglage", "Chaque aide rencontrée sur la page Vesta y a son réglage", 1),
    ("if (api.find(/^\U0001F9ED The Focus page/)) return;", "if (api.find(/^\U0001F9ED The Vesta page/)) return;", 1),
    # Display, in the Guide (the English is also the key of its French)
    ("and the supports of the Focus page.", "and the supports of the Vesta page.", 2),
    ("et les aides de la page Concentration.", "et les aides de la page Vesta.", 1),
    # the Guide's chapter
    ("{ id: 'focus', n: 'II', en: 'Focus and small tools', fr: 'Concentration et petits outils',",
     "{ id: 'focus', n: 'II', en: 'Vesta and small tools', fr: 'Vesta et petits outils',", 1),
    ("s.chap === 'Focus' && s.en", "s.chap === 'Vesta' && s.en", 1),
    ("T('Focus, the supports', 'Concentration, les aides')", "T('Vesta, the supports', 'Vesta, les aides')", 1),
]


def apply(p, full):
    if not full:
        raise SystemExit("p_vesta95: made on the owner's edition only")
    for old, new, n in RENAMES:
        p.rep(old, new, count=n)
    if 'id="cd-1095-vesta"' in p.s:
        raise SystemExit("p_vesta95: already applied")
    p.before_body_end(CSS + "\n" + JS)
