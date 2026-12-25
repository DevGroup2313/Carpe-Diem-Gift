/* The Forge 669: the Guidebook and About in the door's language (panels.css). When either opens, its head gets the door's anvil
   and, for the Guidebook, its line of what is inside; the Guidebook's tour key is put in then, no longer every 1.2 seconds.
   The anvil answers a press as it does on the door: it gives a little under the finger, the bar flares and sparks fly
   (nothing moves while motion is reduced, and nothing runs once the sparks have fallen). */
(function () {
  var W = window, D = document;
  var ORIGIN = {{spark}};      /* where the sparks leave the anvil, as fractions of its picture (door_v3/pack.json) */
  function fr() { try { return (typeof state !== 'undefined' && state && state.lang === 'fr') || D.documentElement.lang === 'fr'; } catch (e) { return false; } }
  function still() {
    try { return (W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches) || (D.body && (D.body.getAttribute('data-fg-motion') === 'reduced' || D.body.getAttribute('data-motion') === 'minimal')); }
    catch (e) { return false; }
  }
  function night() { return !!(D.body && D.body.getAttribute('data-theme') === 'night'); }
  function strike(e) {
    var flare = e.querySelector('.fp-flare');
    if (still()) return;
    if (flare && flare.animate) flare.animate([{ opacity: 0, transform: 'translate(-50%,-50%) scale(.6)' }, { opacity: 1, transform: 'translate(-50%,-50%) scale(1)', offset: .18 },
      { opacity: 0, transform: 'translate(-50%,-50%) scale(1.3)' }], { duration: 850, easing: 'ease-out' });
    var cv = e.querySelector('.fp-sparks'); if (!cv) return;
    var r = cv.getBoundingClientRect(), dpr = Math.min(1.25, W.devicePixelRatio || 1);
    var cw = Math.max(1, Math.round(r.width * dpr)), ch = Math.max(1, Math.round(r.height * dpr));
    if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; }
    var g = cv.getContext('2d'); if (!g) return;
    /* the canvas reaches past the anvil (panels.css: 60% to each side, 50% above and below), so the sparks can fly out of it */
    var ew = cw / 2.2, eh = ch / 2, ox = (0.6 + ORIGIN[0]) * ew, oy = (0.5 + ORIGIN[1]) * eh, s = ew / 220;
    var P = e.__p || (e.__p = []);
    for (var i = 0; i < 46; i++) {
      var ang = -Math.PI / 2 + (Math.random() - .5) * 2.6, sp = (2.0 + Math.random() * 4.4) * s;
      P.push({ x: ox + (Math.random() - .5) * 14 * s, y: oy + (Math.random() - .5) * 5 * s, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp - 1.0 * s,
        life: 0, max: 26 + Math.random() * 30, w: (0.9 + Math.random() * 1.1) * Math.max(.8, s) });
    }
    if (e.__run) return;
    e.__run = 1;
    var lighter = night(), last = 0;
    var step = function (now) {
      var dt = last ? Math.min(3, (now - last) / 16.667) : 1; last = now;      /* timed by the clock: about a second on any screen */
      if (D.hidden || !e.isConnected) P.length = 0;
      g.clearRect(0, 0, cw, ch);
      g.globalCompositeOperation = lighter ? 'lighter' : 'source-over';
      g.lineCap = 'round';
      for (var j = P.length - 1; j >= 0; j--) {
        var p = P[j], px = p.x, py = p.y;
        p.vy += 0.15 * s * dt; p.vx *= Math.pow(0.985, dt); p.x += p.vx * dt; p.y += p.vy * dt; p.life += dt;
        var k = p.life / p.max;
        if (k >= 1 || p.y > ch) { P.splice(j, 1); continue; }
        var hot = 1 - k;
        g.strokeStyle = 'rgba(255,' + Math.round(150 + 100 * hot) + ',' + Math.round(40 + 150 * hot * hot) + ',' + (0.95 * (1 - k * k)).toFixed(3) + ')';
        g.lineWidth = p.w * (1.2 - .6 * k);
        g.beginPath(); g.moveTo(px - p.vx * 1.6, py - p.vy * 1.6); g.lineTo(p.x, p.y); g.stroke();
      }
      if (P.length) W.requestAnimationFrame(step); else { g.clearRect(0, 0, cw, ch); e.__run = 0; }
    };
    W.requestAnimationFrame(step);
  }
  function words(e) {
    var f = fr();
    e.setAttribute('aria-label', f ? 'L\u2019enclume de la Forge. Appuyez pour faire jaillir des \u00e9tincelles.' : 'The Forge\u2019s anvil. Press to strike sparks.');
    e.title = f ? 'L\u2019enclume de la Forge\u00a0: appuyez pour faire jaillir des \u00e9tincelles' : 'The Forge\u2019s anvil: press to strike sparks';
  }
  function emblem(head) {
    var e = head.querySelector('.fp-emblem');
    if (e) { words(e); return; }
    e = D.createElement('span'); e.className = 'fp-emblem';
    e.setAttribute('role', 'button'); e.tabIndex = 0; words(e);
    e.innerHTML = '<i class="fp-flare" aria-hidden="true"></i><canvas class="fp-sparks" aria-hidden="true"></canvas>';
    e.addEventListener('click', function (ev) { ev.stopPropagation(); strike(e); });
    e.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' || ev.key === ' ' || ev.key === 'Spacebar') { ev.preventDefault(); ev.stopPropagation(); strike(e); } });
    head.insertBefore(e, head.firstChild);
  }
  function guide() {
    var back = D.getElementById('forgeGuideBack'); if (!back) return;
    try { if (typeof window.__forgePlaceTour === 'function') window.__forgePlaceTour(); } catch (e) {}
    var head = back.querySelector('.forge-modal-head'); if (!head) return;
    emblem(head);
    var sub = head.querySelector('.fp-sub');
    if (!sub) { sub = D.createElement('div'); sub.className = 'fp-sub'; var h = head.querySelector('h2'); head.insertBefore(sub, h ? h.nextSibling : null); }
    var t = fr() ? 'Chaque pi\u00e8ce, chaque commande, et les bases du code' : 'Every room, every control, and the basics of code';
    if (sub.textContent !== t) sub.textContent = t;
    /* the tour key in the app's language (it was put in with its English words only); the words are the app's own (gb.tourBtn) */
    var tb = head.querySelector('.gb-tour-btn');
    if (tb) {
      var en = '\ud83e\udded Take the guided tour', w = en;
      try { w = (typeof tr === 'function') ? tr('gb.tourBtn', en) : (fr() ? '\ud83e\udded Faire la visite guid\u00e9e' : en); } catch (x) {}
      if (tb.textContent !== w) tb.textContent = w;
    }
  }
  function about() {
    var back = D.getElementById('forgeAboutBack'); if (!back) return;
    var head = back.querySelector('.forge-modal-head'); if (head) emblem(head);
  }
  function watch(id, fn) {
    var e = D.getElementById(id); if (!e) return;
    try { fn(); } catch (x) {}
    try { new MutationObserver(function () { if (!e.hidden) { try { fn(); } catch (x) {} } }).observe(e, { attributes: true, attributeFilter: ['hidden'] }); } catch (x) {}
  }
  function start() { watch('forgeGuideBack', guide); watch('forgeAboutBack', about); }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
})();
