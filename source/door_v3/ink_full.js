/* Inkwell 7.55 (preview, third design): the door over the whole screen with a rendered still life as its one emblem:
   a brass and navy inkwell with its quill and a sealed letter, on a faint engraved rosette, which writes a flourish of
   ink when pressed. The door's own parts are moved, never copied, so every handler they carry is kept (the theme keys,
   Open the desk, New document, the tour, the switch; the small seal stays in the page, unseen). Left: the emblem with the
   name beneath it. Right: the welcome note, three keys and the switch. Foot: the credits. Nothing moves at rest. */
(function () {
  'use strict';
  var D = document, W = window;
  function el(tag, cls, html) { var e = D.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function still() {
    try {
      var r = D.documentElement, m = r.getAttribute('data-motion') || (D.body && D.body.getAttribute('data-motion')) || '';
      if (/min|still|none|reduce/.test(m)) return true;
      if (r.classList.contains('reduce-motion') || (D.body && D.body.classList.contains('reduce-motion'))) return true;
      return !!(W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches);
    } catch (e) { return false; }
  }
  var ICON = {
    desk: '<svg viewBox="0 0 28 28" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M6.2 16.2h13.6l1.5 7a1.8 1.8 0 0 1-1.76 2.2H6.46a1.8 1.8 0 0 1-1.76-2.2z"/><path d="M9.2 16.2v-2.7h7.6v2.7"/><path d="M7.9 13.5h10.2"/>' +
      '<path d="M13 13.4 24.6 1.9"/><path d="M24.6 1.9c-4.6.6-7.8 3.3-8.9 7.7 3.1-.2 6.2-2.3 8.9-7.7z"/></svg>',
    page: '<svg viewBox="0 0 28 28" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M7.5 3.5h9.5l5 5v16H7.5z"/><path d="M17 3.5v5h5"/><path d="M11 13.5h7.5M11 17h7.5M11 20.5h4.5"/></svg>',
    tour: '<svg viewBox="0 0 28 28" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<circle cx="14" cy="14" r="10.5"/><path d="M14 6.2 15.9 12.1 21.8 14 15.9 15.9 14 21.8 12.1 15.9 6.2 14 12.1 12.1z"/><circle cx="14" cy="14" r="1.1" fill="currentColor" stroke="none"/></svg>'
  };
  var DROP = '<svg viewBox="0 0 14 20" width="13" height="19" aria-hidden="true"><path d="M7 1.2C7 1.2 1.6 8.5 1.6 12.7a5.4 5.4 0 0 0 10.8 0C12.4 8.5 7 1.2 7 1.2z" fill="currentColor"/></svg>';
  /* the flourish the inkwell writes when pressed: a looped copperplate swash */
  var SWASH = '<svg class="ikx-swash" viewBox="0 0 700 130" aria-hidden="true" focusable="false"><path pathLength="1" d="M28 92C70 58 118 40 150 52c26 10 18 44-8 46-24 2-28-26-6-40 40-26 110 6 180 22 70 16 132 6 196-12 46-13 92-18 154-8"/>' +
    '<path pathLength="1" d="M560 70c22-10 48-14 70-6"/></svg>';

  function key(btn, kind, title, desc) {
    if (!btn || btn.__ikx) return;
    btn.__ikx = 1;
    btn.classList.add('ikx-card', 'ikx-' + kind);
    btn.setAttribute('aria-label', title);
    btn.innerHTML = '<span class="ikx-medal">' + ICON[kind] + '</span><span class="ikx-txt"><span class="ikx-t">' + title +
      '</span><span class="ikx-d">' + desc + '</span></span>';
  }

  function write(st) {
    var sw = st.querySelector('.ikx-swash');
    if (!sw) return;
    var ps = sw.querySelectorAll('path');
    if (still() || !ps[0].animate) { st.classList.add('ikx-wrote'); return; }
    st.classList.add('ikx-wrote');
    for (var i = 0; i < ps.length; i++) {
      ps[i].animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }],
        { duration: i ? 420 : 1500, delay: i ? 1350 : 0, easing: 'cubic-bezier(.45,.05,.35,1)', fill: 'both' });
    }
  }

  function stage() {
    var C = W.__ikxStage || {};
    var st = el('div', 'ikx-stage');
    st.setAttribute('role', 'button');
    st.tabIndex = 0;
    st.setAttribute('aria-label', C.label || 'Inkwell\u2019s inkwell. Press it to write a flourish.');
    st.innerHTML = '<div class="ikx-plate" aria-hidden="true">' + (C.plate || '') + '</div>' +
      '<div class="ikx-cap">' + (C.cap || 'Inkwell\u2019s inkwell: press it to write') + '</div>' +
      '<div class="ikx-obj" aria-hidden="true"><i class="ikx-o"></i></div>' + SWASH;
    st.addEventListener('click', function (e) { e.stopPropagation(); write(st); });
    st.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar') { e.preventDefault(); write(st); } });
    return st;
  }

  function dress() {
    var door = D.getElementById('door'), card = D.getElementById('doorCard');
    if (!door || !card || card.__ikx) return;
    card.__ikx = 1;
    door.classList.add('ikx-full');
    var corner = card.querySelector('.doorCorner'), grab = D.getElementById('doorGrab'), seal = D.getElementById('doorSeal');
    var note = card.querySelector('.doorNote'), tourBox = card.querySelector('.doorTour'), tour = tourBox && tourBox.querySelector('a');
    var row = card.querySelector('.doorRow'), open = D.getElementById('doorOpen');
    var newdoc = row ? [].filter.call(row.querySelectorAll('button'), function (b) { return b !== open; })[0] : null;
    var toggle = card.querySelector('.dtoggle'), foot = card.querySelector('.doorFoot');

    var top = el('div', 'ikx-top'); if (corner) top.appendChild(corner);

    /* left: the emblem, and beneath it the name and its rule (the small seal is kept, unseen, so nothing it does is lost) */
    var left = el('div', 'ikx-left');
    left.appendChild(stage());
    var keep = el('div', 'ikx-keep'); keep.setAttribute('aria-hidden', 'true');
    if (seal) keep.appendChild(seal);
    var namebox = el('div', 'ikx-namebox');
    if (grab) { while (grab.firstChild) namebox.appendChild(grab.firstChild); grab.appendChild(namebox); left.appendChild(grab); }
    left.appendChild(keep);

    var rule = el('div', 'ikx-rule', '<span></span><i>' + DROP + '</i><span></span>');

    var right = el('div', 'ikx-right');
    if (note) { var nb = el('div', 'ikx-note'); nb.appendChild(note); right.appendChild(nb); }
    right.appendChild(el('div', 'ikx-h', 'Where to begin'));
    var keys = el('div', 'ikx-keys');
    key(open, 'desk', (open && open.textContent.trim()) || 'Open the desk', 'Your documents, notes and rules, exactly where you left them.');
    key(newdoc, 'page', (newdoc && newdoc.textContent.trim()) || 'New document', 'A clean sheet, ready for ink.');
    key(tour, 'tour', (tour && tour.textContent.trim()) || 'Take the guided tour', 'Twelve short chapters with live demonstrations, about ten minutes.');
    if (open) keys.appendChild(open);
    if (newdoc) keys.appendChild(newdoc);
    if (tour) keys.appendChild(tour);
    right.appendChild(keys);
    if (toggle) right.appendChild(toggle);

    var main = el('div', 'ikx-main'); main.appendChild(left); main.appendChild(rule); main.appendChild(right);
    var bottom = el('div', 'ikx-foot'); if (foot) bottom.appendChild(foot);

    if (tourBox) tourBox.classList.add('ikx-spent');
    if (row) row.classList.add('ikx-spent');
    card.insertBefore(bottom, card.firstChild); card.insertBefore(main, bottom); card.insertBefore(top, main);
  }

  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', dress); else dress();
})();
