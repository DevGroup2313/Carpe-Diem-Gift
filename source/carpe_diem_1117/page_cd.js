  /* ---------- PASS 1117 · THE PAGE (27 December 2026; built on her word, "Build all three") ----------
     Her words (27 December 2026): "I want to be able to edit and update all of my apps in the same way as its done on the Offline
     Project's Author Studio", and "I want each app to have their own independant Author Studio that just works and behaves in the same
     manner". Carpe Diem's own: any part of the section in view lifts under the pointer (flat at rest, popped out under it, sinking when
     pressed); a press chooses it, and a raised bar beside it rewrites it where it stands, copies, cuts, pastes, deletes or moves it,
     chooses the part around it, adds after it, or changes its look. The Studio steps aside to the right while the room is on, so the
     page stays in view beside it. Each change is kept in the Studio's own store (page), written in its log with its Undo, held in its
     saved versions, and laid on the page again each time Carpe Diem draws it. A part is known by its section, its place there and the
     words it was built with (or its own name, where it has one), so a change never lands on another part: if the place no longer holds
     that part, the change waits. A heading or the line under it that the Interface room names is rewritten there, in the Interface
     room's own store, so the two rooms never pull against each other. Nothing she writes (a field, a note) is ever a part. ---------- */
  var PGX = { on: false, up: null, ch: null, bar: null, look: null, clip: null, mo: null, busy: false, rec: [], tried: 0 };
  var PGX_PART = 'h1,h2,h3,h4,h5,h6,p,li,blockquote,figure,section,article,aside,header,footer,button,[class*="card"],[class*="tile"],.cd-pg-add';
  var PGX_SECS = ['home', 'focus', 'schedule', 'curriculum', 'books', 'assessments', 'ascent', 'applications'];
  var PGX_ORIG = (typeof WeakMap === 'function') ? new WeakMap() : null;   /* a text node rewritten here: the words it was built with */
  function pgxOps() { if (!Array.isArray(store.page)) store.page = []; return store.page; }
  function pgxLang() { try { return (typeof state !== 'undefined' && state && state.lang === 'fr') ? 'fr' : 'en'; } catch (e) { return 'en'; } }
  function pgxReview() { try { return studioMode() === 'review'; } catch (e) { return false; } }
  /* the Studio's French (cd-studio-fr-1052) reads the panels hung on the page by their class au-: each is read the moment it is drawn */
  function pgxFr(e) { try { var F = window.__cdStudioFr; if (F && e) { F.tick(); F.scan(e); } } catch (x) {} }
  function pgxToast(t) {
    var n = document.getElementById('cd-pg-note');
    if (!n) { n = el('div', 'au-pg'); n.id = 'cd-pg-note'; n.setAttribute('role', 'status'); n.setAttribute('aria-live', 'polite'); document.body.appendChild(n); }
    n.textContent = t; n.hidden = false; n.style.left = Math.round(pgxRight() / 2) + 'px'; pgxFr(n);
    clearTimeout(PGX.nt); PGX.nt = setTimeout(function () { n.hidden = true; }, 2600);
  }
  function pgxSec(n) { var e = document.getElementById('section-' + n); return (e && !e.closest('#cd-author,#cd-au-screen')) ? e : null; }
  function pgxView() {
    for (var i = 0; i < PGX_SECS.length; i++) { var e = pgxSec(PGX_SECS[i]); if (e && !e.classList.contains('hidden')) return e; }
    return null;
  }
  function pgxRoom(v) { return v && v.id ? v.id.replace(/^section-/, '') : ''; }
  function pgxSecName(n) {
    try { var b = document.querySelector('.nav-btn[data-section="' + n + '"]'); var t = b ? b.textContent.replace(/\s+/g, ' ').trim() : ''; if (t) return t; } catch (e) {}
    return n ? n.charAt(0).toUpperCase() + n.slice(1) : '';
  }
  function pgxHers(e) { return !!(e && e.closest && e.closest('input,textarea,select,[contenteditable="true"],[contenteditable="plaintext-only"],[data-hers]')); }
  function pgxPart(t) {
    if (!t || !t.closest) return null;
    var v = pgxView();
    if (!v || !v.contains(t) || t.closest('#cd-pg-bar,#cd-pg-look,#cd-author')) return null;
    var e = t.closest(PGX_PART);
    return (e && e !== v && v.contains(e) && !pgxHers(e)) ? e : null;
  }
  function pgxPath(e, v) {
    v = v || pgxView(); var a = [];
    while (e && e !== v) {
      var p = e.parentElement; if (!p) return '';
      var i = 0, s = e.previousElementSibling; while (s) { i++; s = s.previousElementSibling; }
      a.unshift(e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ':' + i); e = p;
    }
    return e === v ? a.join('/') : '';
  }
  function pgxFind(path, v) {
    if (!v || !path) return null; var e = v, parts = path.split('/');
    for (var i = 0; i < parts.length; i++) {
      var m = /^([a-z0-9-]+)(#[^:]*)?:(\d+)$/.exec(parts[i]); if (!m) return null;
      var c = e.children[+m[3]];
      if (!c || c.tagName.toLowerCase() !== m[1] || (m[2] && '#' + c.id !== m[2])) return null;
      e = c;
    }
    return e;
  }
  function pgxSq(s) { return String(s || '').replace(/\s+/g, ' ').trim().slice(0, 80); }
  function pgxBuilt(e) {
    var s = '', tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT, null, false), t;
    while ((t = tw.nextNode())) { var o = PGX_ORIG ? PGX_ORIG.get(t) : undefined; s += (o != null) ? o : t.nodeValue; }
    return s;
  }
  /* who a part is: an addition by its own mark, a part with a name of its own by that name, any other by the words it was built with */
  function pgxSig(e) {
    if (!e) return '';
    var w = e.closest && e.closest('.cd-pg-add'); if (w) return 'add:' + (w.getAttribute('data-cd-pg-add') || '');
    if (e.id && !/\d{5,}/.test(e.id)) return 'id:' + e.id;
    return pgxSq(pgxBuilt(e));
  }
  function pgxMatch(o, e) {
    if (o.t === 'add' || o.sig == null) return true;
    if (pgxSig(e) === o.sig || pgxSq(e.textContent) === o.sig) return true;
    /* the page drawn in the other language: its words differ, so its place and its kind of part must do */
    return !!(o.lang && o.lang !== pgxLang() && o.tag === e.tagName.toLowerCase());
  }
  function pgxKind(e) {
    if (!e) return 'Part';
    var t = e.tagName.toLowerCase(), c = String(e.className || '');
    if (/^h[1-6]$/.test(t)) return 'Heading'; if (t === 'p') return 'Paragraph'; if (t === 'li') return 'Line'; if (t === 'button') return 'A key';
    if (/cd-pg-add/.test(c)) return 'Addition'; if (/card/.test(c)) return 'Card'; if (/tile/.test(c)) return 'Tile'; if (t === 'figure') return 'Picture';
    return 'Part';
  }
  function pgxShort(s, n) { s = String(s || '').replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1) + '\u2026' : s; }
  /* a part's words as the page shows them: words drawn in separate boxes (a book's title and its author) keep a space between them */
  function pgxText(e) {
    if (!e) return '';
    var out = '', last = null, tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT, null, false), t;
    while ((t = tw.nextNode())) {
      var v = t.nodeValue; if (!v.replace(/\s+/g, '')) continue;
      var p = t.parentElement; if (!p || p.closest('script,style') || (p !== e && !p.getClientRects().length)) continue;
      out += (last && last !== p ? ' ' : '') + v; last = p;
    }
    return out.replace(/\s+/g, ' ').trim();
  }
  /* a part's words quoted as the language quotes them: in French as the Studio's French table writes it, a space before the colon
     and « » with a space inside */
  function pgxMarks() { return pgxLang() === 'fr' ? [' : \u00ab ', ' \u00bb'] : [': \u201c', '\u201d']; }
  function pgxNameNode(kw, txt, n) {
    var f = el('span'), q = pgxMarks(); f.appendChild(el('span', 'cd-pg-kw', kw));
    if (txt) { f.appendChild(document.createTextNode(q[0])); f.appendChild(el('span', 'cd-pg-txt', pgxShort(txt, n || 44))); f.appendChild(document.createTextNode(q[1])); }
    return f;
  }
  function pgxAbout(e, act) { return { act: act, kw: pgxKind(e), text: pgxShort(pgxText(e), 60), tag: e.tagName.toLowerCase() }; }
  function pgxClean(html) {
    var tp = document.createElement('template'); tp.innerHTML = String(html || '');
    [].forEach.call(tp.content.querySelectorAll('script,iframe,object,embed,link,meta,style,base,form'), function (x) { x.remove(); });
    [].forEach.call(tp.content.querySelectorAll('*'), function (x) {
      [].slice.call(x.attributes).forEach(function (a) {
        var n = a.name.toLowerCase();
        if (/^on/.test(n) || n === 'id' || n === 'contenteditable' || /^data-cd-pg/.test(n) ||
            (/^(href|src|action|formaction|xlink:href|srcset)$/.test(n) && /^\s*(javascript|vbscript|data:text)/i.test(a.value))) x.removeAttribute(a.name);
      });
      x.classList.remove('cd-pg-up', 'cd-pg-ch'); if (!x.getAttribute('class')) x.removeAttribute('class');
    });
    var d = document.createElement('div'); d.appendChild(tp.content.cloneNode(true)); return d.innerHTML;
  }
  /* a grid or a row of keys puts a new block in a cell of its own, so an addition goes after the nearest part in the page's order */
  function pgxFlow(e, v) {
    v = v || pgxView(); var a = e;
    while (a && a.parentElement && a.parentElement !== v) {
      var cs = getComputedStyle(a.parentElement), d = cs.display;
      if (/grid/.test(d) || (/flex/.test(d) && !/column/.test(cs.flexDirection))) { a = a.parentElement; continue; }
      break;
    }
    return a || e;
  }
  function pgxFirstText(e) {
    var tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT, null, false), t;
    while ((t = tw.nextNode())) if (t.nodeValue.replace(/\s+/g, '')) return t;
    return null;
  }
  /* laying one change; its record keeps what taking it off again needs */
  function pgxLay1(o, v) {
    var e = pgxFind(o.path, v); if (!e || !pgxMatch(o, e)) return null;
    var r = { o: o, el: e };
    if (o.t === 'hide') { if (e.hasAttribute('data-cd-pg-hidden')) r.had = 1; else e.setAttribute('data-cd-pg-hidden', '1'); }
    else if (o.t === 'move') {
      var p = e.parentElement, s = o.dir < 0 ? e.previousElementSibling : e.nextElementSibling; if (!s) return null;
      r.sib = s; if (o.dir < 0) p.insertBefore(e, s); else p.insertBefore(s, e);
    }
    else if (o.t === 'add') {
      var w = el('div', 'cd-pg-add'); w.setAttribute('data-cd-pg-add', o.id || ''); w.innerHTML = pgxClean(o.html);
      e.parentElement.insertBefore(w, e.nextSibling); r.w = w;
    }
    else if (o.t === 'text') {
      var tn = pgxFirstText(e); if (!tn) return null;
      r.tn = tn; r.was = tn.nodeValue; if (PGX_ORIG && !PGX_ORIG.has(tn)) PGX_ORIG.set(tn, tn.nodeValue);
      var lead = r.was.match(/^\s*/)[0], tail = r.was.match(/\s*$/)[0]; tn.nodeValue = lead + o.words + tail; r.now = tn.nodeValue;
    }
    else if (o.t === 'look') {
      /* laid with its own priority, so Carpe Diem's firmer rules (its Night headings among them) never hide it; As built is the part's
         own look as Carpe Diem drew it, kept the first time a look touches it */
      var st = o.style || {}, f = parseFloat(st.size), KS = ['font-size', 'font-weight', 'text-align', 'color'];
      var B = e.__cdpgBuilt; if (!B) { B = {}; KS.forEach(function (k) { B[k] = [e.style.getPropertyValue(k), e.style.getPropertyPriority(k)]; }); e.__cdpgBuilt = B; }
      r.prev = {}; KS.forEach(function (k) { r.prev[k] = [e.style.getPropertyValue(k), e.style.getPropertyPriority(k)]; }); r.sz = e.getAttribute('data-cd-pg-size');
      var put = function (k, val) { if (val) e.style.setProperty(k, val, 'important'); else if (B[k][0]) e.style.setProperty(k, B[k][0], B[k][1]); else e.style.removeProperty(k); };
      put('font-size', ''); e.removeAttribute('data-cd-pg-size');
      if (f > 0.5 && f < 2.5) { var base = parseFloat(getComputedStyle(e).fontSize) || 16; put('font-size', (base * f).toFixed(1) + 'px'); e.setAttribute('data-cd-pg-size', String(st.size)); }
      put('font-weight', st.weight || ''); put('text-align', st.align || '');
      put('color', /^(gold|slate|soft)$/.test(st.color || '') ? 'var(--cdpg-' + st.color + ')' : '');
    }
    return r;
  }
  function pgxUnlay(r) {
    try {
      var o = r.o, e = r.el;
      if (o.t === 'hide') { if (!r.had) e.removeAttribute('data-cd-pg-hidden'); }
      else if (o.t === 'move') { var p = e.parentElement; if (!p || !r.sib || r.sib.parentElement !== p) return; if (o.dir < 0) p.insertBefore(r.sib, e); else p.insertBefore(e, r.sib); }
      else if (o.t === 'add') { if (r.w) r.w.remove(); }
      else if (o.t === 'text') { if (r.tn) { r.tn.nodeValue = r.was; if (PGX_ORIG && PGX_ORIG.get(r.tn) === r.was) PGX_ORIG.delete(r.tn); } }
      else if (o.t === 'look') {
        var q = r.prev || {}; Object.keys(q).forEach(function (k) { if (q[k][0]) e.style.setProperty(k, q[k][0], q[k][1]); else e.style.removeProperty(k); });
        if (r.sz) e.setAttribute('data-cd-pg-size', r.sz); else e.removeAttribute('data-cd-pg-size');
      }
    } catch (x) {}
  }
  function pgxTakeOff() { for (var i = PGX.rec.length - 1; i >= 0; i--) { var r = PGX.rec[i]; if (r && !r.waits) pgxUnlay(r); } PGX.rec = []; }
  /* every change, in the order it was made, on the section it was made on; called by applyAll, so an Undo, a saved version brought
     back or an import lays the page again as the store now holds it */
  function pgxLay() {
    if (PGX.busy) return; PGX.busy = true;
    var keep = PGX.ch;
    try {
      pgxUndress(); pgxTakeOff();
      pgxOps().forEach(function (o) { var v = pgxSec(o.room), r = null; if (v) { try { r = pgxLay1(o, v); } catch (e) {} } PGX.rec.push(r || { o: o, waits: true }); });
      pgxWatch();
    } finally { if (PGX.mo) { try { PGX.mo.takeRecords(); } catch (e) {} } PGX.busy = false; }
    if (PGX.on && keep && keep.isConnected) pgxChoose(keep);
  }
  /* Carpe Diem draws its sections again often: when a laid change's part leaves the page, every change is laid again on the new one */
  function pgxStale() {
    for (var i = 0; i < PGX.rec.length; i++) {
      var r = PGX.rec[i]; if (!r || r.waits) continue;
      if (!r.el.isConnected || (r.w && !r.w.isConnected) || (r.tn && (!r.tn.isConnected || r.tn.nodeValue !== r.now))) return true;
    }
    return false;
  }
  function pgxWatch() {
    if (!window.MutationObserver) return;
    if (!PGX.mo) PGX.mo = new MutationObserver(function (muts) {
      if (PGX.busy) return;
      if (pgxStale()) { pgxLay(); return; }
      var waiting = PGX.rec.some(function (r) { return r && r.waits; }); if (!waiting) return;
      if (!muts.some(function (m) { return m.addedNodes && m.addedNodes.length; })) return;
      /* a change waiting for its part is tried again when parts arrive: at once, or once the second since the last try has passed */
      var gap = 1000 - (Date.now() - PGX.tried);
      if (gap <= 0) { PGX.tried = Date.now(); pgxLay(); return; }
      if (!PGX.retryT) PGX.retryT = setTimeout(function () { PGX.retryT = 0; PGX.tried = Date.now(); pgxLay(); }, gap);
    });
    try { PGX.mo.disconnect(); } catch (e) {}
    var rooms = {}; pgxOps().forEach(function (o) { rooms[o.room] = 1; });
    Object.keys(rooms).forEach(function (n) { var v = pgxSec(n); if (v) PGX.mo.observe(v, { childList: true, subtree: true, characterData: true }); });
  }
  /* a change made now: kept, logged by the Studio's own record (its Undo), and laid; nothing else in Carpe Diem is drawn again */
  function pgxCommit(line) {
    try { record(); } catch (e) {}
    save(); pgxLay();
    try { if (cur === 'page') paintList(); } catch (e) {}
    try { cdAuSaveMark('The page'); } catch (e) {}
    if (line) pgxToast(line);
  }
  function pgxDid(o, line) {
    if (pgxReview()) return;
    var v = pgxView(); o.room = o.room || pgxRoom(v); o.at = Date.now(); o.lang = pgxLang();
    o.id = o.id || ('pg' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6));
    pgxOps().push(o); pgxCommit(line);
  }
  /* lifting and choosing */
  function pgxLift(e) { if (PGX.up === e) return; if (PGX.up) PGX.up.classList.remove('cd-pg-up'); PGX.up = e || null; if (e) e.classList.add('cd-pg-up'); }
  function pgxChoose(e) {
    if (PGX.ch) PGX.ch.classList.remove('cd-pg-ch'); PGX.ch = e || null;
    if (e) { e.classList.add('cd-pg-ch'); pgxBar(); pgxPlace(); } else if (PGX.bar) PGX.bar.hidden = true;
    pgxLookClose();
  }
  function pgxUndress() { pgxLift(null); if (PGX.ch) PGX.ch.classList.remove('cd-pg-ch'); PGX.ch = null; if (PGX.bar) PGX.bar.hidden = true; pgxLookClose(); }
  var PGX_KEYS = [['around', 'Around it', 'Choose the part around this one'], ['rewrite', 'Rewrite'], ['copy', 'Copy'], ['cut', 'Cut'], ['paste', 'Paste'],
    ['delete', 'Delete'], ['up', '\u2191', 'Move up'], ['down', '\u2193', 'Move down'], ['add', 'Add after'], ['look', 'Look'], ['done', 'Done']];
  function pgxBar() {
    if (!PGX.bar) {
      var b = el('div', 'au-pg'); b.id = 'cd-pg-bar'; b.setAttribute('role', 'toolbar'); b.setAttribute('aria-label', 'Change this part'); b.appendChild(el('span', 'cd-pg-what'));
      PGX_KEYS.forEach(function (k) {
        var x = el('button', 'cd-pg-k', k[1]); x.type = 'button'; x.setAttribute('data-a', k[0]); x.title = k[2] || k[1]; x.setAttribute('aria-label', k[2] || k[1]);
        x.addEventListener('click', function (ev) { ev.preventDefault(); ev.stopPropagation(); pgxAct(k[0]); }); b.appendChild(x);
      });
      document.body.appendChild(b); PGX.bar = b;
    }
    PGX.bar.hidden = false;
    var wt = PGX.bar.querySelector('.cd-pg-what'); wt.textContent = ''; wt.appendChild(pgxNameNode(pgxKind(PGX.ch), pgxText(PGX.ch), 28));
    pgxFr(PGX.bar);
    return PGX.bar;
  }
  function pgxRight() {
    var st = document.getElementById('cd-author');
    if (st && st.classList.contains('open') && document.body.classList.contains('cd-pg-dock')) { var r = st.getBoundingClientRect(); if (r.left > 240) return r.left; }
    return window.innerWidth;
  }
  function pgxPlace() {
    if (!PGX.bar || PGX.bar.hidden || !PGX.ch || !PGX.ch.isConnected) return;
    var lim = pgxRight(); PGX.bar.style.maxWidth = Math.max(240, lim - 24) + 'px';
    var r = PGX.ch.getBoundingClientRect(), bh = PGX.bar.offsetHeight || 48, bw = PGX.bar.offsetWidth || 520;
    var y = r.top - bh - 12; if (y < 8) y = Math.min(window.innerHeight - bh - 8, r.bottom + 12);
    var x = Math.max(8, Math.min(lim - bw - 12, r.left));
    PGX.bar.style.top = Math.round(y) + 'px'; PGX.bar.style.left = Math.round(x) + 'px';
  }
  function pgxAct(a) {
    var e = PGX.ch; if (a === 'done') { pgxOff(); return; }
    if (!e || !e.isConnected) { pgxToast('Choose a part first.'); return; }
    var v = pgxView(), path = pgxPath(e, v), sg = pgxSig(e); if (!path) return;
    if (a === 'around') {
      var up = e.parentElement ? e.parentElement.closest(PGX_PART) : null;
      if (!up || up === v || !v.contains(up) || pgxHers(up)) { pgxToast('This is the largest part here.'); return; }
      pgxChoose(up);
    }
    else if (a === 'rewrite') pgxRewrite(e, v);
    else if (a === 'copy' || a === 'cut') {
      PGX.clip = pgxClean(e.outerHTML);
      if (a === 'cut') { pgxDid(Object.assign({ t: 'hide', path: path, sig: sg }, pgxAbout(e, 'Cut out')), 'Cut.'); pgxChoose(null); } else pgxToast('Copied.');
    }
    else if (a === 'paste') {
      if (!PGX.clip) { pgxToast('Copy or cut a part first.'); return; }
      var fa = pgxFlow(e, v); pgxDid(Object.assign({ t: 'add', path: pgxPath(fa, v), sig: pgxSig(fa), html: PGX.clip }, pgxAbout(fa, 'Pasted after')), 'Pasted.');
    }
    else if (a === 'delete') { pgxDid(Object.assign({ t: 'hide', path: path, sig: sg }, pgxAbout(e, 'Deleted')), 'Deleted.'); pgxChoose(null); }
    else if (a === 'up' || a === 'down') {
      var s = a === 'up' ? e.previousElementSibling : e.nextElementSibling; if (!s) { pgxToast('It is already at the end.'); return; }
      pgxDid(Object.assign({ t: 'move', path: path, sig: sg, dir: a === 'up' ? -1 : 1 }, pgxAbout(e, a === 'up' ? 'Moved up' : 'Moved down')), a === 'up' ? 'Moved up.' : 'Moved down.');
    }
    else if (a === 'add') {
      var fb = pgxFlow(e, v);
      pgxDid(Object.assign({ t: 'add', path: pgxPath(fb, v), sig: pgxSig(fb), html: '<p>Your words here.</p>' }, pgxAbout(fb, 'Added after')), 'Added.');
      var n = fb.nextElementSibling; if (n && n.classList.contains('cd-pg-add') && n.firstElementChild) { pgxChoose(n.firstElementChild); pgxEdit(n.firstElementChild, n); }
    }
    else if (a === 'look') pgxLookOpen(e);
  }
  /* Rewrite: the words are written where they stand. A heading or its line that the Interface room names keeps its words there. */
  function pgxRewrite(e, v) {
    var w0 = e.closest('.cd-pg-add'); if (w0) { pgxEdit(e, w0); return; }
    var hid = e.id ? /^(head|sub)-(.+)$/.exec(e.id) : null;
    if (!hid && [].some.call(e.children, function (c) { return c.tagName !== 'BR'; })) { pgxToast('Choose the words themselves to rewrite them.'); return; }
    pgxEdit(e, null, function (now) {
      if (hid) {
        if (!store.ui) store.ui = { nav: {}, heads: {}, stones: {} }; if (!store.ui.heads) store.ui.heads = {};
        var rec = store.ui.heads[hid[2]] || (store.ui.heads[hid[2]] = {}); rec[hid[1] === 'head' ? 'title' : 'sub'] = now;
        commit('The page'); pgxToast('Rewritten.');
      } else pgxDid(Object.assign({ t: 'text', path: pgxPath(e, v), sig: pgxSig(e), words: now }, pgxAbout(e, 'Rewrote')), 'Rewritten.');
    });
  }
  /* writing in place: Enter keeps the words, Escape leaves them as they were */
  function pgxEdit(e, w, keepFn) {
    if (!w && !keepFn) return;
    if (w && e.children.length) { pgxToast('Choose the words themselves to rewrite them.'); return; }
    var was = e.textContent; e.setAttribute('contenteditable', 'plaintext-only'); e.focus(); pgxLift(null);
    try { var rg = document.createRange(); rg.selectNodeContents(e); var sl = getSelection(); sl.removeAllRanges(); sl.addRange(rg); } catch (x) {}
    var done = function (keep) {
      if (!e.hasAttribute('contenteditable')) return;
      PGX.edit = null; e.removeAttribute('contenteditable'); e.removeEventListener('keydown', kd, true); e.removeEventListener('blur', bl, true);
      var now = e.textContent.replace(/\s+/g, ' ').trim();
      if (!keep || !now || now === was.replace(/\s+/g, ' ').trim()) { e.textContent = was; return; }
      if (w) {
        e.textContent = now; var id = w.getAttribute('data-cd-pg-add'), o = pgxOps().filter(function (x) { return x.id === id; })[0]; if (!o) return;
        o.html = pgxClean(w.innerHTML); pgxCommit('Kept: the addition\u2019s own words.');
      } else { e.textContent = was; keepFn(now); }
    };
    var kd = function (ev) {
      if (ev.key === 'Enter' && !ev.shiftKey) { ev.preventDefault(); ev.stopPropagation(); done(true); }
      else if (ev.key === 'Escape') { ev.preventDefault(); ev.stopPropagation(); done(false); }
    };
    var bl = function () { setTimeout(function () { done(true); }, 0); };
    e.addEventListener('keydown', kd, true); e.addEventListener('blur', bl, true); PGX.edit = done;
  }
  /* its look: four choices; its colours are its own, each with a Day and a Night value */
  function pgxLookClose() { if (PGX.look) { PGX.look.remove(); PGX.look = null; } }
  function pgxLookOpen(e) {
    pgxLookClose();
    var now = { size: e.getAttribute('data-cd-pg-size') || '', weight: e.style.fontWeight || '', align: e.style.textAlign || '', color: (/var\(--cdpg-([a-z]+)\)/.exec(e.style.color || '') || [])[1] || '' };
    var box = el('div', 'au-pg'); box.id = 'cd-pg-look'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'The look of this part');
    [['size', 'Size', [['', 'As built'], ['0.9', 'Smaller'], ['1.15', 'Larger'], ['1.3', 'Largest']]], ['weight', 'Weight', [['', 'As built'], ['400', 'Regular'], ['650', 'Bold']]],
     ['align', 'Align', [['', 'As built'], ['left', 'Left'], ['center', 'Centre']]], ['color', 'Colour', [['', 'As built'], ['gold', 'Gold'], ['slate', 'Slate'], ['soft', 'Soft ink']]]].forEach(function (row) {
      var r = el('div', 'cd-pg-lrow'); r.appendChild(el('span', 'cd-pg-lname', row[1]));
      row[2].forEach(function (c) {
        var b = el('button', 'cd-pg-k', c[1]); b.type = 'button'; b.setAttribute('aria-pressed', now[row[0]] === c[0] ? 'true' : 'false');
        b.addEventListener('click', function (ev) {
          ev.preventDefault(); ev.stopPropagation(); var next = JSON.parse(JSON.stringify(now)); next[row[0]] = c[0]; var v = pgxView();
          pgxDid(Object.assign({ t: 'look', path: pgxPath(e, v), sig: pgxSig(e), style: next }, pgxAbout(e, 'New look')), 'Look changed.'); pgxLookOpen(e);
        });
        r.appendChild(b);
      });
      box.appendChild(r);
    });
    document.body.appendChild(box); PGX.look = box; pgxFr(box);
    var lim = pgxRight(); box.style.maxWidth = Math.max(240, lim - 24) + 'px';
    var r = PGX.bar ? PGX.bar.getBoundingClientRect() : e.getBoundingClientRect();
    /* below the bar where there is room, else above it, so it never covers the bar's keys */
    var hgt = box.offsetHeight, below = r.bottom + 8, above = r.top - hgt - 8;
    box.style.top = Math.round(below + hgt <= window.innerHeight - 8 ? below : (above >= 8 ? above : Math.max(8, window.innerHeight - hgt - 8))) + 'px';
    box.style.left = Math.round(Math.max(8, Math.min(lim - box.offsetWidth - 12, r.left))) + 'px';
  }
  /* on and off: the Studio steps aside to the right, so Carpe Diem stays in view beside it */
  function pgxStudioOpen() { var st = document.getElementById('cd-author'); return !!(st && st.classList.contains('open')); }
  function pgxMove(ev) {
    if (!PGX.on) return; if (!pgxStudioOpen()) { pgxOff(); return; }
    if (document.activeElement && document.activeElement.getAttribute && document.activeElement.getAttribute('contenteditable')) return;
    pgxLift(pgxPart(ev.target));
  }
  function pgxClick(ev) {
    if (!PGX.on) return; if (!pgxStudioOpen()) { pgxOff(); return; }
    if (ev.target.closest && ev.target.closest('#cd-pg-bar,#cd-pg-look,#cd-author,[contenteditable]')) return;
    var p = pgxPart(ev.target), v = pgxView();
    if (!p) { if (v && v.contains(ev.target)) { ev.preventDefault(); ev.stopImmediatePropagation(); pgxChoose(null); } return; }
    ev.preventDefault(); ev.stopImmediatePropagation(); pgxChoose(p);
  }
  /* Escape: Carpe Diem's own listener (cd-au-escape-670) closes the Studio on it. These listeners are set on the window as the Studio
     loads, before that one, so while The page is on, Escape first ends a rewrite, then closes the Look panel, then lets the part go,
     then ends the room; it never reaches the Studio's close. */
  function pgxKey(ev) {
    if ((ev.key !== 'Escape' && ev.key !== 'Esc') || !PGX.on) return;
    ev.preventDefault(); ev.stopImmediatePropagation();
    if (PGX.edit) { PGX.edit(false); return; }
    pgxEscape();
  }
  function pgxEscape() { if (!PGX.on) return false; if (PGX.look) pgxLookClose(); else if (PGX.ch) pgxChoose(null); else pgxOff(); return true; }
  function pgxOn() {
    if (PGX.on || pgxReview()) return; PGX.on = true;
    document.body.classList.add('cd-pg-on'); if (window.innerWidth > 900) document.body.classList.add('cd-pg-dock');
    window.addEventListener('scroll', pgxPlace, true); window.addEventListener('resize', pgxPlace);
    pgxToast('Point at any part of the page, then press it to change it.');
    try { if (cur === 'page') paintList(); } catch (e) {}
  }
  function pgxOff() {
    if (!PGX.on) return; PGX.on = false;
    document.body.classList.remove('cd-pg-on'); document.body.classList.remove('cd-pg-dock'); pgxUndress();
    window.removeEventListener('scroll', pgxPlace, true); window.removeEventListener('resize', pgxPlace);
    try { if (cur === 'page') paintList(); } catch (e) {}
  }
  try { window.addEventListener('keydown', pgxKey, true); window.addEventListener('click', pgxClick, true); window.addEventListener('pointermove', pgxMove, true); } catch (e) {}
  /* the room */
  function pgxRow(title, sub) { var r = el('div', 'au-row'), t = el('div', 't'); t.appendChild(title.nodeType ? title : el('div', null, title)); if (sub) t.appendChild(el('div', 'sub', sub)); r.appendChild(t); return r; }
  function pgxLive(o) {
    for (var i = 0; i < PGX.rec.length; i++) { var r = PGX.rec[i]; if (r && r.o === o && !r.waits && r.el && r.el.isConnected) return pgxText(r.el); }
    return '';
  }
  function pgxShown(e) { if (!e.getClientRects().length) return false; var cs = getComputedStyle(e); return cs.position !== 'fixed' && cs.visibility !== 'hidden'; }
  function pgxTops(c, depth) {
    var out = [];
    [].slice.call(c.children).forEach(function (k) {
      if (!pgxShown(k) && !k.hasAttribute('data-cd-pg-hidden')) return;
      var kids = [].filter.call(k.children, function (x) { return pgxShown(x); });
      var plain = !/card|tile/.test(String(k.className || '')) && !/^(H[1-6]|P|LI|BUTTON|FIGURE)$/.test(k.tagName) &&
        ![].some.call(k.childNodes, function (x) { return x.nodeType === 3 && x.nodeValue.replace(/\s+/g, ''); });
      if (plain && kids.length >= 2 && depth < 3) out = out.concat(pgxTops(k, depth + 1)); else out.push(k);
    });
    return out;
  }
  function pgxPaint() {
    var review = pgxReview(), v = pgxView(), sec = pgxRoom(v);
    body.appendChild(el('div', 'au-note', 'The Studio steps aside to the right while you work, so the page stays in view. Every change is kept, written in the log with its Undo, and held in your saved versions.'));
    if (review) body.appendChild(el('div', 'au-note', 'This copy is for review: the changes made on its pages are shown here, and none can be made.'));
    else {
      var r0 = pgxRow(PGX.on ? 'You are working on the page' : 'Work on the page itself',
        PGX.on ? 'Point at a part, press it, and use the bar beside it. Escape or Done when you have finished.' : 'Choose parts of the page in view and change them where they stand.');
      r0.appendChild(btn(PGX.on ? 'Stop working on the page' : 'Choose parts on the page', false, function () { if (PGX.on) pgxOff(); else pgxOn(); }));
      body.appendChild(r0);
    }
    /* the parts of the page in view, top to bottom */
    var h = el('div', 'cd-pg-sec'); h.appendChild(el('span', null, 'The parts of this page')); if (sec) h.appendChild(document.createTextNode(' \u00b7 ' + pgxSecName(sec))); body.appendChild(h);
    if (!v) body.appendChild(el('div', 'au-note', 'Open a page of Carpe Diem to see its parts here.'));
    else {
      var n = 0, box = el('div', 'cd-pg-outline');
      pgxTops(v, 0).forEach(function (top) {
        var kids = [top].concat([].slice.call(top.children).filter(function (k) { return k.matches && k.matches(PGX_PART); }));
        kids.forEach(function (e, ix) {
          if (n >= 40 || !e.matches || (ix > 0 && !e.matches(PGX_PART)) || pgxHers(e) || !pgxShown(e) || !pgxText(e)) return; n++;
          var hid = e.hasAttribute('data-cd-pg-hidden'), it = el('div', 'cd-pg-row' + (ix ? ' cd-pg-sub' : '') + (hid ? ' cd-pg-off' : ''));
          var nm = el('button', 'cd-pg-name'); nm.type = 'button'; nm.appendChild(pgxNameNode(pgxKind(e), pgxText(e)));
          nm.addEventListener('click', function () { try { e.scrollIntoView({ block: 'center' }); } catch (x) {} if (!PGX.on) pgxOn(); pgxChoose(e); });
          it.appendChild(nm);
          var ks = el('span', 'cd-pg-keys');
          if (!review) {
            [['\u2191', 'Move up', -1], ['\u2193', 'Move down', 1]].forEach(function (k) {
              var x = el('button', 'cd-pg-k', k[0]); x.type = 'button'; x.title = k[1]; x.setAttribute('aria-label', k[1]);
              x.addEventListener('click', function () {
                var s = k[2] < 0 ? e.previousElementSibling : e.nextElementSibling; if (!s) { pgxToast('It is already at the end.'); return; }
                pgxDid(Object.assign({ t: 'move', path: pgxPath(e, v), sig: pgxSig(e), dir: k[2] }, pgxAbout(e, k[2] < 0 ? 'Moved up' : 'Moved down')), k[2] < 0 ? 'Moved up.' : 'Moved down.');
              });
              ks.appendChild(x);
            });
            if (!hid) {
              var x2 = el('button', 'cd-pg-k', 'Set aside'); x2.type = 'button';
              x2.addEventListener('click', function () { pgxDid(Object.assign({ t: 'hide', path: pgxPath(e, v), sig: pgxSig(e) }, pgxAbout(e, 'Hidden')), 'Set aside.'); });
              ks.appendChild(x2);
            }
          }
          if (hid) ks.appendChild(el('span', 'cd-pg-gone', 'Hidden'));
          it.appendChild(ks); box.appendChild(it);
        });
      });
      body.appendChild(box);
    }
    /* the changes made on this page, newest first */
    var mine = pgxOps().filter(function (o) { return o.room === sec; });
    var h2 = el('div', 'cd-pg-sec'); h2.appendChild(el('span', null, 'Changes on this page')); h2.appendChild(document.createTextNode(' \u00b7 ' + mine.length)); body.appendChild(h2);
    body.appendChild(el('div', 'au-note', 'Newest first. Take one back, and the page is laid again without it. The log keeps every change, with its Undo.'));
    mine.slice().reverse().slice(0, 30).forEach(function (o) {
      var it = el('div', 'cd-pg-row cd-pg-crow'), wn = el('span', 'cd-pg-name');
      wn.appendChild(el('span', null, o.act || 'Changed')); wn.appendChild(document.createTextNode(' '));
      wn.appendChild(pgxNameNode(o.kw || 'Part', pgxLive(o) || o.text || '', 40));
      try { wn.appendChild(document.createTextNode(' \u00b7 ' + whenText(o.at))); } catch (x) {}
      if (PGX.rec.some(function (r) { return r && r.o === o && r.waits; })) wn.appendChild(el('span', 'cd-pg-gone', 'waiting for its part'));
      it.appendChild(wn);
      if (!review) {
        var x = el('button', 'cd-pg-k', 'Take back'); x.type = 'button';
        x.addEventListener('click', function () { var a = pgxOps(), i = a.indexOf(o); if (i < 0) return; a.splice(i, 1); pgxCommit('Took back.'); });
        it.appendChild(x);
      }
      body.appendChild(it);
    });
    /* versions: the Studio's own saved versions, which hold the page's changes with everything else */
    var h3 = el('div', 'cd-pg-sec'); h3.appendChild(el('span', null, 'Versions')); body.appendChild(h3);
    body.appendChild(el('div', 'au-note', 'Keep everything the Studio holds under a name, and come back to it whenever you like. The same versions are in Keeping it safe.'));
    if (!review) {
      var vr = el('div', 'au-row'), vn = el('input', 'cd-pg-field'); vn.type = 'text'; vn.placeholder = 'A name for this version'; vn.setAttribute('aria-label', 'A name for this version');
      vr.appendChild(vn); vr.appendChild(btn('Keep this version', false, function () { saveSnapshot(vn.value); pgxToast('Kept as a version.'); paintList(); }));
      body.appendChild(vr);
    }
    (store.snapshots || []).slice(0, 5).forEach(function (sn) {
      var r = pgxRow(sn.name || 'A version', (function () { try { return whenText(sn.at); } catch (x) { return ''; } })());
      if (!review) r.appendChild(btn('Come back to it', false, function () { if (restoreSnapshot(sn.id)) pgxToast('Back to the version you kept.'); paintList(); }));
      body.appendChild(r);
    });
  }
