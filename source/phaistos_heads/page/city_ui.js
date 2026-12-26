/* PHAISTOS · THE HEADS' CITIES: THEIR KEYS, THEIR NAMES, THEIR FULL VIEW (3.85, in preparation)
   The cities behind the heads of Mentes (Babylon), Concordia (the Roman Forum), the Guide (Alexandria) and Settings (Athens) are looked at
   freely (pool.js): dragged along, brought nearer with the keys, the wheel or a pinch, each great building pressed to come to it. This file
   gives them what stands over the picture: a small capsule of raised keys at the card's foot, a plate with the name of the building the eye
   has come to, the name under a resting pointer, and, over the whole window, the city's name, its places as keys and the way back. */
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
  function key(k) { var b = mk("button", "phx-cv-key"); b.type = "button"; b.setAttribute("data-k", k); b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + I[k] + "</svg>"; return b; }
  W.PhxCityUI = function (host, api, C, stage) {
    var say = W.PhxPool.say, name = say(C.name), row = mk("div", "phx-cv-keys"), plate = mk("div", "phx-cv-plate"), tip = mk("div", "phx-cv-tip"), list = null, over = null, seated = "", shown = null, tells = [];
    /* each word is said again when the app's language changes (these parts say their own words: the app's own translator leaves them alone) */
    function tell(f) { tells.push(f); f(); }
    function titled(b, k, c) { tell(function () { var w = t(k, c ? name : ""); b.title = w; b.setAttribute("aria-label", w); }); return b; }
    [row, plate, tip].forEach(function (e) { e.setAttribute("data-no-lang", ""); });
    row.setAttribute("role", "group"); tell(function () { row.setAttribute("aria-label", t("look", name)); }); plate.setAttribute("role", "status"); plate.hidden = true; tip.setAttribute("aria-hidden", "true"); tip.hidden = true;
    if (!stage) { var nm = mk("button", "phx-cv-name"); nm.type = "button"; nm.innerHTML = "<b></b><i></i>"; tell(function () { nm.title = t("open", name); nm.firstChild.textContent = name; nm.lastChild.textContent = say(C.part); }); nm.addEventListener("click", function () { api.stage(); }); row.appendChild(nm); }
    var out = titled(key("out"), "back"), inn = titled(key("in"), "nearer"), who = titled(key("whole"), "whole"), big = titled(key(stage ? "close" : "open"), stage ? "close" : "open", 1);
    [who, out, inn, big].forEach(function (b) { row.appendChild(b); });   /* the way back stands before the others: when it appears, − and + stay under the hand that presses them */
    out.addEventListener("click", function () { api.near(1 / 1.45); }); inn.addEventListener("click", function () { api.near(1.45); }); who.addEventListener("click", function () { api.whole(); });
    big.addEventListener("click", function () { stage ? api.close() : api.stage(); });
    if (C.walk && W.IngWalk && D.getElementById("ing-scene-babylon")) { var wk = mk("button", "phx-cv-walk"); wk.type = "button"; tell(function () { wk.textContent = t("walk"); }); wk.addEventListener("click", function () { W.IngWalk.open(wk, { back: t("home") }); }); row.insertBefore(wk, row.firstChild.nextSibling); row.classList.add("phx-cv-haswalk"); }
    host.appendChild(row); host.appendChild(plate); host.appendChild(tip);
    if (stage) {
      var hd = mk("div", "phx-cv-title"); hd.setAttribute("data-no-lang", ""); tell(function () { hd.textContent = ""; hd.appendChild(mk("b", "", name)); hd.appendChild(mk("span", "", say(C.part))); hd.appendChild(mk("p", "", t("hint"))); }); host.appendChild(hd);
      list = mk("div", "phx-cv-list"); list.setAttribute("data-no-lang", ""); list.setAttribute("role", "group"); tell(function () { list.setAttribute("aria-label", t("places")); });
      api.places().slice().sort(function (a, b) { return a.az - b.az; }).forEach(function (p) { var b = mk("button", "phx-cv-place"); b.type = "button"; tell(function () { b.textContent = say(p.n); }); b.setAttribute("data-p", p.id); b.addEventListener("click", function () { api.go(p); }); list.appendChild(b); });
      host.appendChild(list);
    }
    /* the plate's seat: at the left of the capsule, as wide as the room there; in a narrow head, above it */
    function settle() { if (stage || plate.hidden) return; var H = host.getBoundingClientRect(), r = row.getBoundingClientRect(), x = r.left - H.left - 36, up = x < 300;
      plate.style.maxWidth = up ? "min(430px,calc(100% - 28px))" : Math.min(430, Math.floor(x)) + "px"; plate.style.bottom = up ? Math.round(H.bottom - r.top + 10) + "px" : ""; }
    /* whether the name above the pointer would lie on the page's own words (it then stands beneath the pointer) */
    function onWords(q, w) { if (api.view().z > 1.06) return false; var hw = tip.offsetWidth / 2 + 6, x = Math.max(70, Math.min(w - 70, q[0])), y1 = Math.max(34, q[1] - 14), y0 = y1 - tip.offsetHeight; return api.words().some(function (b) { return b && b[0] < x + hw && b[2] > x - hw && b[1] < y1 && b[3] > y0; }); }
    var ui = {
      show: function (p) {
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
      /* the capsule's seat: at the head's foot, where no word and no medallion stands: in the right corner, else beside the medallion, else in
         two rows, else in a row of its own under the words (each language's words are as long as they are). On a phone the words fill the card's
         width, so the city has a strip of its own beneath them, with the capsule at its foot: the words stand in the sky, the city under them */
      seat: function () {
        if (stage) return; var words = host.querySelector(".phx-pl-words,.tr-words,.bx-words"), k = host.clientWidth + "|" + lang() + "|" + (words ? words.textContent.length : 0) + "|" + row.childNodes.length; if (k === seated) return; seated = k;
        row.classList.remove("phx-cv-flow", "phx-cv-stack", "phx-cv-strip"); row.style.right = ""; if (host.clientWidth < 600) { row.classList.add("phx-cv-flow", "phx-cv-strip"); api.again(); return; } var W0 = host.clientWidth, B = api.words(), art = B[B.length - 1], H = host.getBoundingClientRect();
        var free = function () { var r = row.getBoundingClientRect(), x0 = r.left - H.left - 10, x1 = r.right - H.left + 10, y0 = r.top - H.top - 8, y1 = r.bottom - H.top + 8; return x0 > 12 && !B.some(function (b) { return b && b[0] < x1 && b[2] > x0 && b[1] < y1 && b[3] > y0; }); };
        var beside = art && art[0] > W0 * 0.5 ? Math.round(W0 - art[0] + 20) + "px" : "";
        if (free()) return; if (beside) { row.style.right = beside; if (free()) return; }
        row.classList.add("phx-cv-stack"); if (free()) return; row.style.right = ""; if (free()) return;
        row.classList.remove("phx-cv-stack"); row.classList.add("phx-cv-flow"); api.again();
      },
      /* on a phone: where the water's line stands at rest, just above the capsule */
      line: function () { return !stage && row.classList.contains("phx-cv-strip") ? row.getBoundingClientRect().top - host.getBoundingClientRect().top - 14 : 0; },
      state: function () { ui.seat(); var v = api.view(), far = v.z > 1.06 || Math.abs(v.a) > 0.02; var kept = row.classList.contains("phx-cv-stack") || row.classList.contains("phx-cv-strip"); who.hidden = !far && !kept; who.disabled = !far; out.disabled = v.z <= 1.001; settle(); }
    };
    ui.state(); setInterval(function () { if (host.isConnected && !D.hidden && host.clientWidth) ui.state(); }, 400);
    W.addEventListener("ing-lang", function () { if (!host.isConnected) return; name = say(C.name); tells.forEach(function (f) { f(); }); if (shown) ui.show(shown); tip.hidden = true; over = null; seated = ""; api.again(); if (host.clientWidth) ui.state(); });
    return ui;
  };
})(window);
