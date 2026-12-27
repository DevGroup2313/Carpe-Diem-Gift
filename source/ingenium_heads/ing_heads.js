/* INGENIUM · THE HEADS' CITIES, MOUNTED (in preparation, 26 December 2026)
   The owner's words (26 December 2026): "I want for Ingenium's 3D headers to have their redesigned landscape 3D backgrounds as well", and
   of the Guide and Settings: "Ingenium's Settings and Guide pages need their own instruments and designs as well." So Mentes stands before
   Babylon, Concordia before the Roman Forum, and the Guide and Settings, which had no head, have one each, made with the heads' own kit
   (IngStudios.kit.hero, modules/r290.js), before Alexandria and Athens. Each city is drawn by ing_pool.js behind the words and the
   instrument; it is looked along with a drag, come nearer with the keys in the head's top right corner, a wheel or a pinch, and opened over
   the whole window. One loop draws the head in view, and none while the window is hidden. */
(function (W) {
  "use strict";
  var D = W.document;
  if (W.IngHeadCities) return;
  var KIND = { models: "summit", blend: "ridge2", guide: "sea", settings: "ridge" };
  /* the line over the new heads' titles (as every head has: what the page is for) */
  var EYE = {
    guide: { en: "Your way through the app", fr: "Votre chemin dans l\u2019app", ht: "Chemen ou nan app la", es: "Tu camino por la app", pt: "Seu caminho pelo app", it: "La tua strada nell\u2019app", nl: "Jouw weg door de app", de: "Dein Weg durch die App" },
    settings: { en: "Your own way of working", fr: "Votre fa\u00e7on de travailler", ht: "Fason pa w pou travay", es: "Tu propia forma de trabajar", pt: "Seu jeito de trabalhar", it: "Il tuo modo di lavorare", nl: "Jouw eigen manier van werken", de: "Deine eigene Arbeitsweise" } };
  function lang() { try { return (W.IngLang && W.IngLang.lang && W.IngLang.lang()) || "en"; } catch (e) { return "en"; } }
  function say(o) { return o[lang()] || o.en; }
  var made = {}, live = [], raf = 0;
  function plaque(pg) {
    var sec = D.getElementById("page-" + pg), K = W.IngStudios && W.IngStudios.kit; if (!sec || !K || !K.hero) return null;
    var h = sec.querySelector(":scope > .page-title"), l = sec.querySelector(":scope > .lede");
    var o = made[pg];
    if (!o) {
      o = made[pg] = K.hero({ eyebrow: say(EYE[pg]), title: h ? h.textContent.trim() : "", lede: l ? l.textContent.trim() : "", keys: [], hint: "" });
      o.el.classList.add("ihx-plaque", "ihx-" + pg); sec.insertBefore(o.el, h || sec.firstChild); sec.classList.add("sk-on", "ihx-on");
      /* 8.92: the head says what the page's own title and lede say, whenever they change (the Guide's first title, "Short guide", is
         put in the place of "Guide" when the page is first shown; the head had kept the first words). Any change in the page outside
         the head is enough to read them again, once a frame; words() writes only words that differ, so the head's own changes never
         call it back */
      if (W.MutationObserver) try { var q = 0, hd = o.el;
        new W.MutationObserver(function (rs) { for (var i = 0; i < rs.length; i++) if (!hd.contains(rs[i].target)) { if (!q) q = W.requestAnimationFrame(function () { q = 0; words(pg); }); return; } })
          .observe(sec, { childList: true, characterData: true, subtree: true }); } catch (e) {}
    }
    words(pg); return o.el;
  }
  function words(pg) { var o = made[pg], sec = D.getElementById("page-" + pg); if (!o || !sec) return;
    var h = sec.querySelector(":scope > .page-title"), l = sec.querySelector(":scope > .lede");
    var eb = o.el.querySelector(".skh-eyebrow span"), t = o.el.querySelector(".skh-title"), le = o.el.querySelector(".skh-lede");
    function put(n, v) { if (n && n.textContent !== v) n.textContent = v; }
    put(eb, say(EYE[pg])); if (h) put(t, h.textContent.trim()); if (l) put(le, l.textContent.trim());
    var al = h ? h.textContent.trim() : ""; if (o.el.getAttribute("aria-label") !== al) o.el.setAttribute("aria-label", al); }
  function hostOf(pg) {
    if (pg === "models") return D.querySelector("#page-models .tr-head");
    if (pg === "blend") return D.querySelector("#page-blend .bx-head");
    return plaque(pg);
  }
  function mount() {
    Object.keys(KIND).forEach(function (pg) {
      var host = hostOf(pg); if (!host) return; host.classList.add("ihx-head");
      if (!W.IngHeadPool || !W.ING_HX_CITIES || !W.ING_HX_CITIES[KIND[pg]] || host.querySelector(":scope > .ihx-pool")) return;
      host.classList.add("ihx-head");
      try { var hd = W.IngHeadPool.head(host, KIND[pg]); if (hd) { live.push(hd); calm(host, hd); ask(); } } catch (e) { try { console.warn("Ingenium: the city of a head could not be drawn", e); } catch (x) {} }
    });
  }
  /* 8.92, the owner's words (27 December 2026): "please also make sure that these new 3D animations and designs are not overheating my
     devices and making my fans go louder". A city is drawn at most 30 times a second while it is only looked at (a screen of 120 Hz drew
     it 120 times), as often as the screen allows for a moment and a half after a touch, a drag or a wheel over its head, and not at all
     while its head is out of view (scrolled away, or its page not shown); the rest after 30 s without a touch (IngGate) holds it as before */
  var t0 = Date.now(), LASTF = 0, HOT = 0;
  var IO = W.IntersectionObserver ? new W.IntersectionObserver(function (es) { es.forEach(function (e) { var x = e.target.__ihxCity; if (x) x.ihxSeen = e.isIntersecting; }); ask(); }) : null;
  function calm(host, hd) {
    if (IO) { host.__ihxCity = hd; IO.observe(host); }
    ["pointerdown", "pointermove", "wheel", "touchstart", "touchmove"].forEach(function (ev) { host.addEventListener(ev, function () { HOT = Date.now(); ask(); }, { passive: true }); });
  }
  function frame(ts) { raf = 0; if (D.hidden) return;
    var on = live.filter(function (x) { return x.ihxSeen !== false && x.cv && x.cv.offsetParent; });
    if (!on.length) { LASTF = 0; return; }   /* woken again when a head comes into view */
    if (Date.now() - HOT > 1500 && LASTF && ts - LASTF < 32) { ask(); return; }
    LASTF = ts; var t = (Date.now() - t0) / 1000;
    on.forEach(function (x) { try { x.draw(t); } catch (e) {} });
    ask(); }
  function ask() { if (!raf && !D.hidden) raf = W.requestAnimationFrame(frame); }
  D.addEventListener("visibilitychange", function () { if (!D.hidden) ask(); });
  W.addEventListener("ing-lang", function () { W.requestAnimationFrame(function () { words("guide"); words("settings"); }); });
  var tries = 0;
  function start() { mount(); var want = W.ING_HX_CITIES ? Object.keys(W.ING_HX_CITIES).length : 0; if ((live.length < want || !made.guide || !made.settings) && ++tries < 120) setTimeout(start, 700); }
  W.IngHeadCities = { mount: mount, heads: function () { return live; }, made: made };
  if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", function () { setTimeout(start, 300); }); else setTimeout(start, 300);
})(window);
