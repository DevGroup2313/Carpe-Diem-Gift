/* The key that folds Carpe Diem's side bar, as the Forge's does. The choice is kept on this device (cd.rail.v1), as the size on this
   screen is. The guided tour points at the bar's own rows, so the bar stands open while a card of the tour is on the page and goes
   back to the owner's choice after it. */
(function () {
  'use strict';
  if (window.__cdNavFold) return;
  window.__cdNavFold = 1;
  var D = document, B = D.body, KEY = 'cd.rail.v1', want = false, K = null, T = 0;

  function fr() { try { return state.lang === 'fr'; } catch (e) { return D.documentElement.lang === 'fr'; } }
  function read() { try { return localStorage.getItem(KEY) === 'folded'; } catch (e) { return false; } }
  function touring() { return !!D.querySelector('.demo-tour-card'); }
  function is() { return B.getAttribute('data-rail') === 'folded'; }

  function words() {
    if (!K) return;
    var f = is(), t = f ? (fr() ? 'Rouvrir la barre lat\u00e9rale' : 'Open the side bar') : (fr() ? 'Replier la barre lat\u00e9rale' : 'Fold the side bar away');
    var g = f ? '\u203a' : '\u2039';
    if (K.firstChild.nodeValue !== g) K.firstChild.nodeValue = g;
    if (K.title !== t) { K.title = t; K.setAttribute('aria-label', t); }
    K.setAttribute('aria-expanded', f ? 'false' : 'true');
  }
  function put(f, moved) {
    var was = is();
    B.setAttribute('data-rail', f ? 'folded' : 'open');
    words();
    if (was === f) return;
    if (moved) { B.setAttribute('data-railmove', ''); clearTimeout(T); T = setTimeout(function () { B.removeAttribute('data-railmove'); }, 260); }
    /* what measures the page (the seal behind Home, the charts) measures it again, as after a change of the window's size */
    try { window.dispatchEvent(new Event('resize')); } catch (e) {}
  }
  function press() {
    want = !is();
    try { localStorage.setItem(KEY, want ? 'folded' : 'open'); } catch (e) {}
    put(want, true);
  }

  function start() {
    var bar = D.querySelector('.nav-bar');
    if (!bar || K) return;
    if (!bar.id) bar.id = 'cd-navbar';
    K = D.createElement('button');
    K.type = 'button'; K.id = 'cd-navfold'; K.setAttribute('aria-controls', bar.id);
    K.appendChild(D.createTextNode('\u2039'));
    K.addEventListener('click', press);
    bar.parentNode.insertBefore(K, bar);
    want = read();
    put(want, false);
    try { new MutationObserver(words).observe(D.documentElement, { attributes: true, attributeFilter: ['lang'] }); } catch (e) {}
    try { new MutationObserver(function () { put(want && !touring(), false); }).observe(B, { childList: true }); } catch (e) {}
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
  window.cdRail = { folded: is, fold: function (f) { want = !!f; try { localStorage.setItem(KEY, want ? 'folded' : 'open'); } catch (e) {} put(want, false); } };
})();
