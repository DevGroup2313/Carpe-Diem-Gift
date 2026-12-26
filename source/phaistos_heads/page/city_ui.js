/* PHAISTOS · THE HEADS' CITIES: THEIR KEYS, THEIR NAMES, THEIR FULL VIEW (3.85, in preparation)
   The cities behind the heads of Mentes (Babylon), Concordia (the Roman Forum), the Guide (Alexandria) and Settings (Athens) are looked at
   freely (pool.js): dragged along, brought nearer with the keys, the wheel or a pinch, each great building pressed to come to it. This file
   gives them what stands over the picture: one small key in the card's top right corner, in the form of Adamas's colours key in the family's other app
   (a well holding one round key), which unfolds a panel down the card's right side with the city's name, its keys and its places, the
   page's words stepping aside meanwhile; a plate with the name of the building the eye has come to; the name under a resting pointer;
   and, over the whole window, the city's name, its places as keys and the way back. The owner's words (26 December 2026), of the keys
   that stood at the card's foot before: "I want you fold them into a sleek button on the top right corner of the headers like it is
   done on Ingeniu's Adamas page". */
(function (W) {
  "use strict";
  var D = W.document;
  var T = {
    en: { nearer: "Come closer", back: "Step back", whole: "See the whole view", open: "Open {c} over the whole window", close: "Close", look: "Look around: {c}", places: "Places", hint: "Drag to look along. Press a building to come closer.", walk: "Walk in Babylon", home: "Back to Phaistos" },
    fr: { nearer: "Se rapprocher", back: "Reculer", whole: "Voir la vue enti\u00e8re", open: "Ouvrir {c} sur toute la fen\u00eatre", close: "Fermer", look: "Regarder autour de soi\u00a0: {c}", places: "Lieux", hint: "Faites glisser pour regarder le long de la ville. Appuyez sur un b\u00e2timent pour vous en approcher.", walk: "Marcher dans Babylone", home: "Retour \u00e0 Phaistos" },
    ht: { nearer: "Vin pi pre", back: "F\u00e8 bak", whole: "W\u00e8 tout vi a", open: "Louvri {c} sou tout fen\u00e8t la", close: "F\u00e8men", look: "Gade toupatou: {c}", places: "Kote yo", hint: "Trennen pou gade sou tout lonj\u00e8 vil la. Peze yon bilding pou vin pi pre l.", walk: "Mache nan Babil\u00f2n", home: "Retounen nan Phaistos" },
    es: { nearer: "Acercarse", back: "Alejarse", whole: "Ver la vista completa", open: "Abrir {c} en toda la ventana", close: "Cerrar", look: "Mirar alrededor: {c}", places: "Lugares", hint: "Arrastra para recorrer la vista. Pulsa un edificio para acercarte.", walk: "Pasear por Babilonia", home: "Volver a Phaistos" },
    pt: { nearer: "Aproximar-se", back: "Afastar-se", whole: "Ver a vista inteira", open: "Abrir {c} na janela inteira", close: "Fechar", look: "Olhar ao redor: {c}", places: "Lugares", hint: "Arraste para percorrer a vista. Pressione um edif\u00edcio para se aproximar.", walk: "Passear pela Babil\u00f4nia", home: "Voltar ao Phaistos" },
    it: { nearer: "Avvicinati", back: "Allontanati", whole: "Vedi la veduta intera", open: "Apri {c} in tutta la finestra", close: "Chiudi", look: "Guardati intorno: {c}", places: "Luoghi", hint: "Trascina per guardare lungo la citt\u00e0. Premi un edificio per avvicinarti.", walk: "Passeggia per Babilonia", home: "Torna a Phaistos" },
    nl: { nearer: "Dichterbij komen", back: "Afstand nemen", whole: "Het hele uitzicht zien", open: "{c} in het hele venster openen", close: "Sluiten", look: "Rondkijken: {c}", places: "Plekken", hint: "Sleep om langs de stad te kijken. Druk op een gebouw om dichterbij te komen.", walk: "Door Babylon wandelen", home: "Terug naar Phaistos" },
    de: { nearer: "N\u00e4her kommen", back: "Zur\u00fccktreten", whole: "Die ganze Aussicht sehen", open: "{c} im ganzen Fenster \u00f6ffnen", close: "Schlie\u00dfen", look: "Umschauen: {c}", places: "Orte", hint: "Ziehe, um an der Stadt entlangzuschauen. Dr\u00fccke auf ein Geb\u00e4ude, um n\u00e4her zu kommen.", walk: "Durch Babylon spazieren", home: "Zur\u00fcck zu Phaistos" }
  };
  function lang() { try { return (W.IngLang && W.IngLang.lang && W.IngLang.lang()) || "en"; } catch (e) { return "en"; } }
  function t(k, c) { var w = T[lang()] || T.en; return (w[k] || T.en[k]).replace("{c}", c || ""); }
  function mk(tag, cls, txt) { var e = D.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  var I = { out: '<path d="M5 12h14"/>', in: '<path d="M12 5v14M5 12h14"/>', whole: '<path d="M4 12a8 8 0 1 1 2.6 5.9"/><path d="M4 19v-5h5"/>', open: '<path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/>', close: '<path d="M6 6l12 12M18 6L6 18"/>' };
  /* the corner key's sign: a compass rose drawn in line, for looking about the city */
  var ROSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6l2 7.4 7.4 2-7.4 2-2 7.4-2-7.4-7.4-2 7.4-2z"/><path d="M12 7.2v9.6M7.2 12h9.6" opacity=".55"/></svg>';
  function key(k) { var b = mk("button", "phx-cv-key"); b.type = "button"; b.setAttribute("data-k", k); b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + I[k] + "</svg>"; return b; }
  W.PhxCityUI = function (host, api, C, stage) {
    var say = W.PhxPool.say, name = say(C.name), row = mk("div", "phx-cv-keys"), plate = mk("div", "phx-cv-plate"), tip = mk("div", "phx-cv-tip"), list = null, over = null, seated = "", shown = null, tells = [];
    var corner = null, ck = null, panel = null, spacer = null, open = false;
    /* each word is said again when the app's language changes (these parts say their own words: the app's own translator leaves them alone) */
    function tell(f) { tells.push(f); f(); }
    function titled(b, k, c) { tell(function () { var w = t(k, c ? name : ""); b.title = w; b.setAttribute("aria-label", w); }); return b; }
    [row, plate, tip].forEach(function (e) { e.setAttribute("data-no-lang", ""); });
    row.setAttribute("role", "group"); tell(function () { row.setAttribute("aria-label", t("look", name)); }); plate.setAttribute("role", "status"); plate.hidden = true; tip.setAttribute("aria-hidden", "true"); tip.hidden = true;
    var out = titled(key("out"), "back"), inn = titled(key("in"), "nearer"), who = titled(key("whole"), "whole"), big = titled(key(stage ? "close" : "open"), stage ? "close" : "open", 1);
    [who, out, inn, big].forEach(function (b) { row.appendChild(b); });   /* the way back stands before the others: when it appears, − and + stay under the hand that presses them */
    out.addEventListener("click", function () { api.near(1 / 1.45); }); inn.addEventListener("click", function () { api.near(1.45); }); who.addEventListener("click", function () { api.whole(); });
    big.addEventListener("click", function () { stage ? api.close() : api.stage(); });
    var wk = null;
    if (C.walk && W.IngWalk && D.getElementById("ing-scene-babylon")) { wk = mk("button", "phx-cv-walk"); wk.type = "button"; tell(function () { wk.textContent = t("walk"); }); wk.addEventListener("click", function () { W.IngWalk.open(wk, { back: t("home") }); }); if (stage) { row.insertBefore(wk, row.firstChild.nextSibling); row.classList.add("phx-cv-haswalk"); } }
    function placeKeys() { var L = mk("div", "phx-cv-list"); L.setAttribute("data-no-lang", ""); L.setAttribute("role", "group"); tell(function () { L.setAttribute("aria-label", t("places")); });
      api.places().slice().sort(function (a, b) { return a.az - b.az; }).forEach(function (p) { var b = mk("button", "phx-cv-place"); b.type = "button"; tell(function () { b.textContent = say(p.n); }); b.setAttribute("data-p", p.id); b.addEventListener("click", function () { api.go(p); }); L.appendChild(b); });
      return L; }
    if (!stage) {
      /* the corner key, and the panel it unfolds: the city's name and how to look at it, its keys, Walk in Babylon where there is one, and its places */
      corner = mk("div", "phx-cv-corner"); corner.setAttribute("data-no-lang", ""); var well = mk("span", "phx-cv-well");
      ck = mk("button", "phx-cv-ck"); ck.type = "button"; ck.innerHTML = ROSE; ck.setAttribute("aria-expanded", "false"); ck.setAttribute("aria-haspopup", "true");
      tell(function () { var w = t("look", name); ck.title = w; ck.setAttribute("aria-label", w); }); well.appendChild(ck); corner.appendChild(well);
      panel = mk("div", "phx-cv-panel"); panel.setAttribute("data-no-lang", ""); panel.setAttribute("role", "group"); panel.hidden = true; tell(function () { panel.setAttribute("aria-label", t("look", name)); });
      var pt = mk("div", "phx-cv-ptitle"); tell(function () { pt.textContent = ""; pt.appendChild(mk("b", "", name)); pt.appendChild(mk("span", "", say(C.part))); pt.appendChild(mk("p", "", t("hint"))); });
      var ph = mk("div", "phx-cv-phead"); tell(function () { ph.textContent = t("places"); });
      list = placeKeys(); panel.appendChild(pt); panel.appendChild(row); if (wk) panel.appendChild(wk); panel.appendChild(ph); panel.appendChild(list);
      spacer = mk("div", "phx-cv-spacer"); spacer.setAttribute("aria-hidden", "true");
      ck.addEventListener("click", function () { openPanel(!open); });
      D.addEventListener("keydown", function (e) { if (open && e.key === "Escape" && host.isConnected) { openPanel(false); try { ck.focus(); } catch (x) {} } });
      host.appendChild(spacer); host.appendChild(corner); host.appendChild(panel);
    } else host.appendChild(row);
    host.appendChild(plate); host.appendChild(tip);
    function openPanel(v) {
      open = !!v; panel.hidden = !open; ck.setAttribute("aria-expanded", open ? "true" : "false"); host.classList.toggle("phx-cv-beside", open);
      if (open) { panel.classList.remove("phx-cv-unfold"); void panel.offsetWidth; panel.classList.add("phx-cv-unfold"); seatCorner(); fitPanel();
        /* the instrument glides left until it stands clear of the panel */
        /* the instrument steps aside by what is drawn of it (its case, not the square it stands in), the medallion only when there is none */
        var art = null; [".tr-scene", ".bx-move", ".phx-inst", ".phx-pl-art"].some(function (q) { var e = host.querySelector(q); if (e && e.offsetWidth > 0 && getComputedStyle(e).visibility !== "hidden") { art = e; return true; } return false; });
        var core = art && (art.querySelector(".skv-case,.phx-reg-core,.tq-case") || art), ar = core && core.getBoundingClientRect(), pr = panel.getBoundingClientRect();
        host.style.setProperty("--phx-cv-shift", (ar && ar.width ? Math.max(0, Math.round(ar.right - pr.left + 28)) : 0) + "px"); }
      api.again(); ui.state();
    }
    /* the corner key's seat: the card's top right corner; where another key holds that corner (the Guide's What's new), just under it;
       on a phone, the top right corner of the city's own strip */
    /* 3.87: on a phone the city stands in a strip beneath the words, too low for the panel: it opens upward over the words where it would
       not fit below, and scrolls inside itself where it would fit nowhere whole; it never runs past the card's foot */
    function fitPanel() {
      panel.style.maxHeight = ""; panel.style.overflowY = ""; panel.style.bottom = "";
      if (!host.classList.contains("phx-cv-phone")) return;
      var Hh = host.clientHeight, ct = parseFloat(corner.style.top) || 14, below = Hh - (ct + 42) - 10, above = ct - 12, ph = panel.scrollHeight;
      if (ph <= below) return;   /* (the sheet holds it between its top and the card's foot, 12 points above it) */
      if (above > below) { var hgt = Math.min(ph, above); panel.style.top = Math.max(10, Math.round(ct - 8 - hgt)) + "px"; panel.style.bottom = "auto"; panel.style.maxHeight = Math.round(hgt) + "px"; panel.style.overflowY = ph > above ? "auto" : "visible"; }
      else { panel.style.maxHeight = Math.max(120, Math.round(below)) + "px"; panel.style.overflowY = "auto"; }
    }
    function seatCorner() {
      if (!corner) return; var H = host.getBoundingClientRect(), phone = host.clientWidth < 600, top = 14, right = 14;
      if (phone) { var s = spacer.getBoundingClientRect(); top = Math.round(s.top - H.top + 8); }
      else { var scope = host.closest(".page") || host.parentNode || host;
        [].forEach.call(scope.querySelectorAll("button,a,[role=button]"), function (b) { if (corner.contains(b) || panel.contains(b)) return; var r = b.getBoundingClientRect();
          if (r.width && r.bottom > H.top + 4 && r.top < H.top + 52 && r.right > H.right - 260 && r.left < H.right - 4) top = Math.max(top, Math.round(r.bottom - H.top + 8)); }); }
      corner.style.top = top + "px"; corner.style.right = right + "px";
      panel.style.top = (top + 42) + "px"; host.classList.toggle("phx-cv-phone", phone); if (open) fitPanel();
    }
    if (stage) {
      var hd = mk("div", "phx-cv-title"); hd.setAttribute("data-no-lang", ""); tell(function () { hd.textContent = ""; hd.appendChild(mk("b", "", name)); hd.appendChild(mk("span", "", say(C.part))); hd.appendChild(mk("p", "", t("hint"))); }); host.appendChild(hd);
      list = placeKeys();
      host.appendChild(list);
    }
    /* the plate's seat: at the card's foot, on the left; while the panel is open, left of it */
    function settle() { if (stage || plate.hidden) return; var H = host.getBoundingClientRect(), x = open ? panel.getBoundingClientRect().left - H.left - 36 : H.width - 44;
      plate.style.maxWidth = Math.max(220, Math.min(430, Math.floor(x))) + "px"; plate.style.bottom = ""; }
    /* whether the name above the pointer would lie on the page's own words (it then stands beneath the pointer) */
    function onWords(q, w) { if (api.view().z > 1.06) return false; var hw = tip.offsetWidth / 2 + 6, x = Math.max(70, Math.min(w - 70, q[0])), y1 = Math.max(34, q[1] - 14), y0 = y1 - tip.offsetHeight; return api.words().some(function (b) { return b && b[0] < x + hw && b[2] > x - hw && b[1] < y1 && b[3] > y0; }); }
    var ui = {
      show: function (p) {
        /* 3.87: on a phone a place chosen is read on its plate, which the open panel would cover: the panel folds away first */
        if (p && open && host.classList.contains("phx-cv-phone")) openPanel(false);
        shown = p; if (!p) plate.hidden = true;
        else { plate.textContent = ""; plate.appendChild(mk("b", "", say(p.n))); if (p.l) plate.appendChild(mk("span", "", say(p.l))); plate.hidden = false; plate.classList.remove("phx-cv-in"); void plate.offsetWidth; plate.classList.add("phx-cv-in"); }
        tip.hidden = true; over = null; host.classList.remove("phx-over");
        if (list) [].forEach.call(list.children, function (b) { var on = !!p && b.getAttribute("data-p") === p.id; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on ? "true" : "false"); if (on && b.scrollIntoView) try { b.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" }); } catch (e) {} });
        ui.state(); settle();
      },
      hover: function (p, q) {
        if (p !== over) { over = p; host.classList.toggle("phx-over", !!p); if (p) tip.textContent = say(p.n); }
        tip.hidden = !p || (api.view().place === p); if (p && q) { var w = host.clientWidth; tip.style.left = Math.max(70, Math.min(w - 70, q[0])) + "px"; tip.style.top = Math.max(34, q[1] - 14) + "px"; tip.classList.toggle("phx-cv-under", !stage && !tip.hidden && onWords(q, w)); }
      },
      /* the corner key's seat (seatCorner); on a phone the city has a strip of its own beneath the words, which the spacer holds open */
      seat: function () {
        if (stage) return; var k = host.clientWidth + "|" + lang() + "|" + open; if (k === seated) return; seated = k;
        spacer.classList.toggle("phx-cv-strip", host.clientWidth < 600); seatCorner(); api.again();
      },
      /* on a phone: where the water's line stands at rest, near the foot of the city's own strip */
      line: function () { return !stage && spacer && spacer.classList.contains("phx-cv-strip") ? spacer.getBoundingClientRect().bottom - host.getBoundingClientRect().top - 48 : 0; },
      state: function () { ui.seat(); var v = api.view(), far = v.z > 1.06 || Math.abs(v.a) > 0.02; who.hidden = false; who.disabled = !far; out.disabled = v.z <= 1.001; settle(); },
      /* for tests: the panel opened or closed, and whether it is */
      panel: function (v) { if (v !== undefined && panel) openPanel(v); return open; }
    };
    ui.state(); setInterval(function () { if (host.isConnected && !D.hidden && host.clientWidth) ui.state(); }, 400);
    W.addEventListener("ing-lang", function () { if (!host.isConnected) return; name = say(C.name); tells.forEach(function (f) { f(); }); if (shown) ui.show(shown); tip.hidden = true; over = null; seated = ""; api.again(); if (host.clientWidth) ui.state(); });
    return ui;
  };
})(window);
