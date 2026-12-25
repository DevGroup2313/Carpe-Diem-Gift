/* The door over the whole screen (Carpe Diem and the Forge), third design (1114 and 668): a still life rendered in Blender
   is the door's one emblem, on faint engraved linework, and it answers a press (Carpe Diem's hourglass turns over; sparks
   fly from the Forge's anvil). Nothing is removed and no key changes what it does: the same keys, words and choices are
   moved into their places (left: the emblem with the name beneath it; right: the welcome, the day's choices and the keys;
   the foot), and every colour and picture is the stylesheet's, its own by Day and by Night. Nothing moves at rest. */
(function () {
  'use strict';
  var D = document, W = window;
  function txt(e) { return ((e && e.textContent) || '').trim(); }
  function fr() { try { return !!(W.state && W.state.lang === 'fr'); } catch (e) { return false; } }
  function still() {
    try {
      var fg = D.body && D.body.getAttribute('data-fg-motion');   /* the Forge's own Motion setting, already resolved against the system's (669) */
      if (fg) return fg === 'reduced';
      var m = (W.state && W.state.motion) || (D.body && D.body.getAttribute('data-motion')) || '';
      if (m === 'minimal') return true;
      if (m === 'full') return false;
      return !!(W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches);
    } catch (e) { return false; }
  }
  function night() { try { return (D.body.getAttribute('data-theme') || '') === 'night'; } catch (e) { return false; } }

  function dressSkip(label) {
    var inp = label.querySelector('input[type="checkbox"]');
    if (!inp || label.querySelector('.cdx-track')) return;
    inp.classList.add('cdx-switch');
    var tr = D.createElement('span');
    tr.className = 'cdx-track';
    tr.setAttribute('aria-hidden', 'true');
    tr.appendChild(D.createElement('span')).className = 'cdx-knob';
    inp.parentNode.insertBefore(tr, inp.nextSibling);
  }

  function markChips(wx) {
    var bs = wx.querySelectorAll('button');
    for (var i = 0; i < bs.length; i++) {
      bs[i].classList.add('cdx-chip');
      if (bs[i].style.fontWeight === '600') bs[i].classList.add('cdx-on');
    }
  }

  /* the key's emoji, where it has one, sits in a small round plate of its own */
  function markIcons(key) {
    try {
      var row = key.querySelector('div > div:first-child');
      if (!row) return;
      var sp = row.querySelectorAll(':scope > span');
      if (sp.length > 1) { sp[0].classList.add('cdx-ico'); sp[sp.length - 1].classList.add('cdx-kt'); }
      else if (sp.length === 1) sp[0].classList.add('cdx-kt');
    } catch (e) {}
  }

  function seat(top) {
    try {
      var key = top.querySelector('.cdl-doorkey'), row = top.querySelector('.cd-door-cluster');
      if (key && row && key.parentNode !== row) { row.appendChild(key); key.classList.add('cdx-lock'); }
    } catch (e) {}
  }

  /* ---------- the emblem: its stage, its linework, and what a press does ---------- */
  function turn(st) {
    if (st.__busy) return;
    var up = st.classList.contains('cdx-up');
    var from = st.querySelector(up ? '.cdx-o3' : '.cdx-o2');
    if (still() || !from || !from.animate) { st.classList.toggle('cdx-up'); return; }
    st.__busy = 1;
    var a = from.animate([{ transform: 'rotate(0deg)' }, { transform: 'rotate(180deg)' }],
      { duration: 1050, easing: 'cubic-bezier(.62,0,.3,1)', fill: 'forwards' });
    var done = function () {
      st.classList.toggle('cdx-up');          /* the other picture, lit the right way up, fades in over the turned one */
      setTimeout(function () { try { a.cancel(); } catch (e) {} st.__busy = 0; }, 320);
    };
    a.onfinish = done;
  }

  function sparks(st, C) {
    var box = st.querySelector('.cdx-obj');
    if (!box) return;
    var flare = st.querySelector('.cdx-flare');
    if (still()) return;
    if (flare && flare.animate) flare.animate([{ opacity: 0, transform: 'translate(-50%,-50%) scale(.6)' }, { opacity: 1, transform: 'translate(-50%,-50%) scale(1)', offset: .18 },
      { opacity: 0, transform: 'translate(-50%,-50%) scale(1.25)' }], { duration: 900, easing: 'ease-out' });
    var cv = st.__cv;
    if (!cv) { cv = st.__cv = D.createElement('canvas'); cv.className = 'cdx-sparks'; cv.setAttribute('aria-hidden', 'true'); box.appendChild(cv); }
    var r = box.getBoundingClientRect(), dpr = Math.min(1.25, W.devicePixelRatio || 1);
    var cw = Math.max(1, Math.round(r.width * dpr)), ch = Math.max(1, Math.round(r.height * dpr));
    if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; }
    var g = cv.getContext('2d'); if (!g) return;
    var ox = C.origin[0] * cw, oy = C.origin[1] * ch, s = cw / 400;
    var P = st.__p || (st.__p = []);
    for (var i = 0; i < 70; i++) {
      var ang = -Math.PI / 2 + (Math.random() - .5) * 2.5, sp = (2.2 + Math.random() * 5.2) * s;
      P.push({ x: ox + (Math.random() - .5) * 18 * s, y: oy + (Math.random() - .5) * 6 * s, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp - 1.2 * s,
        life: 0, max: 34 + Math.random() * 40, w: (0.9 + Math.random() * 1.3) * s });
    }
    if (st.__run) return;
    st.__run = 1;
    var lighter = night();
    var step = function () {
      if (D.hidden) { P.length = 0; }
      g.clearRect(0, 0, cw, ch);
      g.globalCompositeOperation = lighter ? 'lighter' : 'source-over';
      g.lineCap = 'round';
      for (var j = P.length - 1; j >= 0; j--) {
        var p = P[j], px = p.x, py = p.y;
        p.vy += 0.16 * s; p.vx *= 0.985; p.x += p.vx; p.y += p.vy; p.life++;
        var k = p.life / p.max;
        if (k >= 1 || p.y > ch) { P.splice(j, 1); continue; }
        var hot = 1 - k;
        g.strokeStyle = 'rgba(255,' + Math.round(150 + 100 * hot) + ',' + Math.round(40 + 150 * hot * hot) + ',' + (0.95 * (1 - k * k)).toFixed(3) + ')';
        g.lineWidth = p.w * (1.2 - .6 * k);
        g.beginPath(); g.moveTo(px - p.vx * 1.6, py - p.vy * 1.6); g.lineTo(p.x, p.y); g.stroke();
      }
      if (P.length) W.requestAnimationFrame(step); else { g.clearRect(0, 0, cw, ch); st.__run = 0; }
    };
    W.requestAnimationFrame(step);
  }

  function stage(left) {
    var C = W.__cdxStage;
    if (!C) return null;
    var f = fr();
    var st = D.createElement('div');
    st.className = 'cdx-stage cdx-k-' + C.kind;
    st.setAttribute('role', 'button');
    st.tabIndex = 0;
    st.setAttribute('aria-label', f ? C.label.fr : C.label.en);
    st.title = f ? C.cap.fr : C.cap.en;   /* neater (25 December 2026): the hint is the emblem's tooltip, no longer a label drawn over the door */
    st.innerHTML = '<div class="cdx-cap">' + (f ? C.cap.fr : C.cap.en) + '</div>' +
      '<div class="cdx-obj" aria-hidden="true"><div class="cdx-plate">' + C.plate + '</div><i class="cdx-o cdx-o1"></i><i class="cdx-o cdx-o2"></i><i class="cdx-o cdx-o3"></i>' +
      (C.kind === 'sparks' ? '<i class="cdx-flare"></i>' : '') + '</div>';
    var act = function () { if (C.kind === 'turn') turn(st); else if (C.kind === 'sparks') sparks(st, C); };
    st.addEventListener('click', function (e) { e.stopPropagation(); act(); });
    st.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar') { e.preventDefault(); act(); } });
    left.appendChild(st);
    return st;
  }

  function dress(d) {
    try {
      if (!d || d.__cdx || d.id !== 'cd-door') return;
      var m = null;
      for (var k = 0; k < d.children.length; k++) if (d.children[k].classList.contains('modal')) { m = d.children[k]; break; }
      if (!m || m.children.length < 3) return;
      var top = m.children[0], hero = m.children[1], body = m.children[2];
      d.__cdx = 1;
      d.classList.add('cdx-full');
      D.body.classList.add('cdx-door-open');
      top.classList.add('cdx-top');
      hero.classList.add('cdx-hero');
      var hk = hero.children;
      if (hk[0]) hk[0].classList.add('cdx-seal');     /* the small seal stays in its place, unseen: the still life is the door's one emblem */
      if (hk[1]) hk[1].classList.add('cdx-name');
      if (hk[2]) hk[2].classList.add('cdx-sub');
      if (hk[3]) hk[3].classList.add('cdx-tag');

      var mk = function (c) { var e = D.createElement('div'); e.className = c; return e; };
      var left = mk('cdx-left'), rule = mk('cdx-rule'), right = mk('cdx-right'), foot = mk('cdx-foot');
      var enter = mk('cdx-enter'), shapes = mk('cdx-shapes'), welcome = mk('cdx-welcome');
      rule.setAttribute('aria-hidden', 'true');
      stage(left);
      left.appendChild(hero);

      var parts = [].slice.call(body.children);
      var isPlain = function (p) { return p.tagName === 'DIV' && !p.querySelector('button, input, select, a'); };
      var tail = [];
      while (parts.length && isPlain(parts[parts.length - 1]) && tail.length < 2) tail.unshift(parts.pop());
      var skip = null;
      if (parts.length && parts[parts.length - 1].tagName === 'LABEL' && parts[parts.length - 1].querySelector('input[type="checkbox"]')) skip = parts.pop();
      var seenWx = false, seenHead = false, head = null, more = null, tour = null;
      right.appendChild(welcome);
      parts.forEach(function (p, i) {
        var tag = p.tagName;
        if (!seenWx && tag === 'DIV' && p.querySelector('button')) { seenWx = true; p.classList.add('cdx-wx'); markChips(p); right.appendChild(p); return; }
        if (!seenWx) { p.classList.add(i === 0 ? 'cdx-intro' : 'cdx-greet'); welcome.appendChild(p); return; }
        if (tag === 'BUTTON' && p.classList.contains('glass')) {
          p.classList.add('cdx-key'); markIcons(p);
          if (/\ud83e\udded/.test(txt(p))) { p.classList.add('cdx-tour'); tour = p; return; }
          if (!seenHead) { if (!enter.children.length) p.classList.add('cdx-go'); enter.appendChild(p); return; }
          p.classList.add('cdx-shape'); shapes.appendChild(p); return;
        }
        if (tag === 'BUTTON') { p.classList.add('cdx-more'); more = p; return; }
        if (tag === 'DIV' && enter.children.length && !seenHead) { seenHead = true; p.classList.add('cdx-shapes-h'); head = p; return; }
        if (tag === 'DIV' && !enter.children.length) { p.classList.add('cdx-vibe'); right.appendChild(p); return; }
        right.appendChild(p);
      });
      if (tour) {
        if (enter.children.length % 2 === 1) enter.appendChild(tour);
        else { tour.classList.add('cdx-tour-wide'); enter.appendChild(tour); }
      }
      if (enter.children.length === 1) enter.classList.add('cdx-one');
      right.appendChild(enter);
      if (head) right.appendChild(head);
      right.appendChild(shapes);
      if (more) right.appendChild(more);
      if (skip) { skip.classList.add('cdx-skip'); dressSkip(skip); foot.appendChild(skip); }
      tail.forEach(function (p, n) { p.classList.add(n === tail.length - 1 && tail.length > 1 ? 'cdx-copy' : 'cdx-credit'); foot.appendChild(p); });
      m.appendChild(left); m.appendChild(rule); m.appendChild(right); m.appendChild(foot);
      seat(top);
      try { new MutationObserver(function () { seat(top); }).observe(top, { childList: true }); } catch (e) {}
      if (body.parentNode) body.parentNode.removeChild(body);
      m.scrollTop = 0;
    } catch (e) {}
  }

  function sweepOpen() {
    var d = D.getElementById('cd-door');
    if (d) dress(d); else D.body.classList.remove('cdx-door-open');
  }
  function start() {
    sweepOpen();
    try {
      new MutationObserver(function (list) {
        for (var i = 0; i < list.length; i++) {
          var a = list[i].addedNodes, r = list[i].removedNodes, j;
          for (j = 0; j < a.length; j++) if (a[j].id === 'cd-door') dress(a[j]);
          for (j = 0; j < r.length; j++) if (r[j].id === 'cd-door' && !D.getElementById('cd-door')) D.body.classList.remove('cdx-door-open');
        }
      }).observe(D.body, { childList: true });
    } catch (e) {}
  }
  if (D.body) start(); else D.addEventListener('DOMContentLoaded', start);
  W.__cdxDress = sweepOpen;
})();
