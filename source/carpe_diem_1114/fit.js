/* Carpe Diem's size on the screen it is on (1114, 25 December 2026). The owner's words: "please make sure that it adjust to
   compliment every screen size that it is on", and "also adjust the display to better fit my 16 inch screen and larger mac mini
   curved screen display". On a Mac the app's window can zoom its page as a browser does (display_zoom, the program's side: the
   page is laid out for a narrower window and drawn larger, so everything keeps its proportions; Ingenium's recipe of 7.75).
   Auto, the default, keeps 100% in a window up to about 1,700 pixels wide and grows with a wider one: 110% for the whole of a
   16-inch screen, 150% for the whole of a 34-inch curved one. It follows the window as it is resized. Display has the choice
   (Size on this screen), kept on this device. Where the window cannot zoom (a browser, a phone or a tablet, and Windows for now)
   nothing is shown and nothing changes: there the page's own fit (fit.css) does its part alone. */
(function () {
  'use strict';
  if (window.__cdFit114) return;
  window.__cdFit114 = 1;
  var W = window, D = document, KEY = 'cd.size.v1', CHOICES = ['auto', '1', '1.1', '1.25', '1.5'];
  var Z = 1, CAN = false, T = 0;

  function fr() { try { return state.lang === 'fr'; } catch (e) { return D.documentElement.lang === 'fr'; } }
  function api() { try { var a = W.pywebview && W.pywebview.api; return a && typeof a.display_zoom === 'function' ? a : null; } catch (e) { return null; } }
  function pref() { try { var v = localStorage.getItem(KEY) || 'auto'; return CHOICES.indexOf(v) < 0 ? 'auto' : v; } catch (e) { return 'auto'; } }

  /* the window's own size, whatever the zoom now (the page sees it divided by the zoom). A window that stands between two sizes
     keeps the one it has, so that it never goes back and forth. */
  function auto() {
    var w = (W.innerWidth || 1440) * Z, h = (W.innerHeight || 900) * Z;
    if (w < (Z > 1 ? 1692 : 1700)) return 1;
    var z = Math.min(1.5, w / 1600, h / 820) * 20;
    if (Z > 1 && Math.abs(z - Z * 20) < 0.6) return Z;
    return Math.max(1, Math.round(z) / 20);
  }
  function apply() {
    var a = api();
    if (!a || !CAN) return;
    var p = pref(), t = p === 'auto' ? auto() : parseFloat(p) || 1;
    if (Math.abs(t - Z) < 0.01) { paint(); return; }
    Promise.resolve(a.display_zoom(t)).then(function (r) { if (r && r.ok) Z = +r.zoom || t; paint(); }, function () {});
  }

  function words(v) { return v === 'auto' ? (pref() === 'auto' ? 'Auto (' + Math.round(Z * 100) + (fr() ? '\u00a0%)' : '%)') : 'Auto') : Math.round(parseFloat(v) * 100) + (fr() ? '\u00a0%' : '%'); }
  function paint() {
    var row = D.getElementById('cd-dm-size');
    if (!row) return;
    [].forEach.call(row.querySelectorAll('.cd-seg'), function (b) {
      var v = b.getAttribute('data-v');
      b.classList.toggle('on', v === pref());
      if (b.textContent !== words(v)) b.textContent = words(v);
    });
  }
  function dress() {
    if (!CAN || D.getElementById('cd-dm-size')) return;
    var menu = D.querySelector('.cluster-menu-back > .cd-display-menu');
    if (!menu || !menu.querySelector('#cd-dm-theme')) return;
    if (!menu.__cdSize) {   /* the panel draws its rows again at each choice made in it: the row comes back with them */
      menu.__cdSize = 1;
      try { new MutationObserver(dress).observe(menu, { childList: true }); } catch (e) {}
    }
    var row = D.createElement('div'), lab = D.createElement('div'), g = D.createElement('div'), tip = D.createElement('div');
    row.id = 'cd-dm-size'; row.style.cssText = 'padding:7px 8px';
    lab.className = 'cd-dm-label'; lab.textContent = '\ud83d\udda5\ufe0f ' + (fr() ? 'Taille sur cet \u00e9cran' : 'Size on this screen');
    g.style.cssText = 'display:flex;gap:6px;flex-wrap:wrap';
    CHOICES.forEach(function (v) {
      var b = D.createElement('button');
      b.type = 'button'; b.className = 'cd-seg'; b.setAttribute('data-v', v); b.textContent = words(v);
      b.onclick = function () { try { localStorage.setItem(KEY, v); } catch (e) {} apply(); paint(); };
      g.appendChild(b);
    });
    tip.className = 'cd-dm-tip';
    tip.textContent = '\ud83d\udca1 ' + (fr() ? 'Auto dessine Carpe Diem plus grand sur un grand \u00e9cran. Le choix est gard\u00e9 sur cet appareil.'
      : 'Auto draws Carpe Diem larger on a large screen. The choice is kept on this device.');
    row.appendChild(lab); row.appendChild(g); row.appendChild(tip);
    var nav = menu.querySelector('#cd-dm-nav');
    if (nav) menu.insertBefore(row, nav); else menu.appendChild(row);
    paint();
  }

  function start() {
    var a = api();
    if (!a || start.done) return;
    start.done = 1;
    Promise.resolve(a.display_zoom()).then(function (r) {
      if (!r || !r.ok) return;
      CAN = true; Z = +r.zoom || 1;
      apply();
      W.addEventListener('resize', function () { clearTimeout(T); if (pref() === 'auto') T = setTimeout(apply, 400); });
      try {
        new MutationObserver(function (ms) {
          for (var i = 0; i < ms.length; i++) for (var j = 0; j < ms[i].addedNodes.length; j++) {
            var n = ms[i].addedNodes[j];
            if (n.classList && n.classList.contains('cluster-menu-back')) { dress(); return; }
          }
        }).observe(D.body, { childList: true });
      } catch (e) {}
    }, function () {});
  }
  W.addEventListener('pywebviewready', start);
  if (api()) start();
  W.cdSize = { zoom: function () { return Z; }, auto: auto, pref: pref, apply: apply, can: function () { return CAN; } };
})();
