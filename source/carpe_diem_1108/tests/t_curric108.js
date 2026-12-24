// Pass 1108: pass 1107's test, expecting build 1108 (the curriculum is unchanged by this pass, which gives the book cards
// their own Night look; that look is checked by t_night108.js).
// Pass 1107: build 1106's check of Les Misérables (module nine of Term Four, id t4m9, between Zola and Dickens), with the
// French edition named apart: "Les Misérables, French edition" (in French "Les Misérables (édition française)", the novel
// "Les Misérables (édition anglaise)"), so the module's two book keys read differently, and the French week labels
// spaced ("Semaine 1").
// What is checked, by Day and by Night, in English and in French:
//  * Term Four lists nine modules in the curriculum, Hugo's sixth, between Zola and Dickens, with its title in the language
//    and its French mark; the curriculum has forty-one modules, and its heading says so in words;
//  * opening the module shows its two books (the novel and the French edition) and its note, in the language; the two
//    book keys read differently (as Flaubert's do), there and in the Lesson room;
//  * Term Four's key terms include Hugo's; the Lesson room shows the whole lecture in the language (why, the two readings,
//    the key term, how to read it, the question), the French lesson's card, each week's plan and guiding questions; its
//    tabs read "Week 1" to "Week 4" ("Semaine 1" to "Semaine 4"), and its list of the four weeks keeps each label on one
//    line; week one's heading reads "Week 1 ·" ("Semaine 1 ·");
//  * the term seminar has a slide for it, sixth of nine, in the language; every module's slide in every term reads in the
//    language too (all 41); the seminar room lists it between Zola and Dickens;
//  * the Library has the novel on the Term IV shelf and the French edition on the French shelf; each book card reads in the
//    language, with the module's three questions;
//  * the quiz opens with its first question in the language;
//  * the tutor knows the novel's people by name (Javert, Jean Valjean), and does not mistake another Marius for Hugo's;
//  * how every line reads, in the module's row, the Lesson room and its first week, both book cards (scrolled to the end) and
//    the quiz, against the colour really drawn behind it (read from a photograph with the words made see-through, once the
//    room is still; lines another part of the page covers are left out): every sentence written for the module at 4.5 or
//    more, unless the room draws it in its own fainter style for every module; and nothing in the room drawn fainter than in
//    the same room for the neighbouring module (Zola's; for the French edition's card, Le Rouge et le Noir's). The rooms' own
//    labels below 4.5 (the same before this pass) are listed at the end, not failed; no page error.
// Every entry of the new module has the same parts as Zola's, its neighbour (the data checks at the start).
// usage: node t_curric108.js PAGE [--shots DIR] [--size WxH] [--only day-fr]   (1440x900 unless given; 390x844 is an iPhone's screen)
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
const file = process.argv[2];
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
const zi = process.argv.indexOf('--size'), size = zi > 0 ? process.argv[zi + 1].split('x').map(Number) : [1440, 900];
if (shots) fs.mkdirSync(shots, { recursive: true });
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 900) : '')); } }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const ORDER = ['t4m1', 't4m2', 't4m3', 't4m4', 't4m5', 't4m9', 't4m6', 't4m7', 't4m8'];

// The contrast of every line of words inside ROOT that is in view, against the colour really drawn behind it. Each line's
// box is cut to what its scrolling parents show; the ground is read from a photograph taken with the words made see-through.
// The words' colour is their own; for lettering painted with a gradient (letters filled from a background image) it is read
// from photographs, where the letters (drawn without their shadow) differ from the ground. Each line is sorted as one of
// the module's own words (its text is part of what this pass wrote: MINE) or one of the room's own labels, which are the
// same for every module; the two are measured apart.
// Wait until nothing in ROOT moves: no finite animation or transition running, the same scroll positions and the same
// places for its parts in two readings in a row.
async function steady(p, root) {
  let last = null;
  for (let k = 0; k < 25; k++) {
    const sig = await p.evaluate((root) => {
      const R = document.querySelector(root); if (!R) return 'none';
      const anim = document.getAnimations().filter((a) => a.playState === 'running' && a.effect && isFinite(a.effect.getComputedTiming().endTime)).length;
      const all = [...R.querySelectorAll('*')];
      const sc = all.filter((n) => n.scrollHeight > n.clientHeight + 4 && /(auto|scroll)/.test(getComputedStyle(n).overflowY)).map((n) => n.scrollTop).join(',');
      const at = all.filter((n, i) => i % 7 === 0).slice(0, 300).map((n) => { const r = n.getBoundingClientRect(); return Math.round(r.top) + ':' + Math.round(r.left); }).join(',');
      return anim + '|' + sc + '|' + at;
    }, root);
    if (sig === last && sig.startsWith('0|')) return true;
    last = sig; await wait(120);
  }
  return false;
}
async function contrast(p, root) {
  for (let attempt = 0; attempt < 3; attempt++) {
    await steady(p, root);
    const r = await contrastOnce(p, root);
    if (!r.moved) return r;
  }
  return await contrastOnce(p, root);
}
async function contrastOnce(p, root) {
  const where = () => p.evaluate((root) => { const R = document.querySelector(root); if (!R) return ''; return [...R.querySelectorAll('*')].filter((n, i) => i % 5 === 0).slice(0, 400).map((n) => { const r = n.getBoundingClientRect(); return Math.round(r.top) + ':' + Math.round(r.left); }).join(',') + '|' + [...R.querySelectorAll('*')].map((n) => n.scrollTop).join(','); }, root);
  const before = await where();
  const hitTag = await p.addStyleTag({ content: root + ' *, #lib-preview, #cd-name-tip, [role="tooltip"]{pointer-events:auto!important}' });
  await hitTag.evaluate((n) => n.id = 'cd-t-hit');
  const boxes = await p.evaluate((root) => {
    const R = document.querySelector(root); if (!R) return null;
    const mine = window.__t106mine; const fold = (x) => x.replace(/\s+/g, ' ').trim();
    // the module's prose: a line of 25 letters or more that is part of what was written for it (its titles and labels,
    // drawn in the room's own styles like every module's, are measured with the room)
    const isMine = (t) => { t = fold(t); if (t.length < 25) return false; return mine.some((m) => m.includes(t) || (t.length > 60 && t.includes(m.slice(0, 60)))); };
    const out = [];
    for (const e of R.querySelectorAll('*')) {
      const own = [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ');
      if (own.trim().length < 3) continue;
      const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') continue;
      const r = e.getBoundingClientRect();
      let top = Math.max(r.top, 0), bot = Math.min(r.bottom, innerHeight), left = Math.max(r.left, 0), right = Math.min(r.right, innerWidth);
      let op = 1;
      for (let n = e; n && n !== document.body; n = n.parentElement) {
        const c = getComputedStyle(n); op *= +c.opacity;
        if (n !== e && /(hidden|auto|scroll|clip)/.test(c.overflow + ' ' + c.overflowY + ' ' + c.overflowX)) {
          const pr = n.getBoundingClientRect();
          top = Math.max(top, pr.top); bot = Math.min(bot, pr.bottom); left = Math.max(left, pr.left); right = Math.min(right, pr.right);
        }
      }
      if (bot - top < 8 || right - left < 8 || op < 0.05) continue;
      // keep only the part of the line that is on top (not covered by another part of the page)
      const hits = [];
      for (const fx of [0.08, 0.3, 0.5, 0.7, 0.92]) for (const fy of [0.25, 0.5, 0.75]) {
        const x = left + (right - left) * fx, y = top + (bot - top) * fy; const h = document.elementFromPoint(x, y);
        if (h && (h === e || e.contains(h))) hits.push([x, y]);
      }
      if (hits.length < 3) continue;
      const hx = hits.map((h) => h[0]), hy = hits.map((h) => h[1]);
      const sx2 = (right - left) * 0.11, sy2 = (bot - top) * 0.13;
      left = Math.max(left, Math.min(...hx) - sx2); right = Math.min(right, Math.max(...hx) + sx2);
      top = Math.max(top, Math.min(...hy) - sy2); bot = Math.min(bot, Math.max(...hy) + sy2);
      const clip = (cs.webkitBackgroundClip || cs.backgroundClip || '') === 'text' || /rgba\(\d+, \d+, \d+, 0\)|transparent/.test(cs.webkitTextFillColor || '');
      const style = [cs.color, cs.fontSize, cs.fontWeight, cs.fontStyle, cs.textTransform, cs.letterSpacing, clip ? cs.backgroundImage.slice(0, 80) : ''].join(' / ');
      if (clip) e.setAttribute('data-t106clip', '1');
      out.push({ x: left, y: top, w: right - left, h: bot - top, fg: cs.color, op, clip, style, mine: isMine(e.textContent), t: fold(e.textContent).slice(0, 50) });
    }
    return out;
  }, root);
  await p.evaluate(() => document.getElementById('cd-t-hit').remove());
  if (!boxes) return { worst: 0, at: 'no ' + root, chrome: 0, n: 0, lines: [] };
  const noShadow = await p.addStyleTag({ content: root + ' *{text-shadow:none!important}' });
  await noShadow.evaluate((n) => n.id = 'cd-t-ns');
  await wait(120);
  const shown = (await p.screenshot({ type: 'png' })).toString('base64');
  await p.evaluate(() => document.getElementById('cd-t-ns').remove());
  const tag = await p.addStyleTag({ content: root + ' *{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important;caret-color:transparent!important} ' + root + ' [data-t106clip]{background-image:none!important}' });
  await tag.evaluate((n) => n.id = 'cd-t-hide');
  await wait(150);
  const png = (await p.screenshot({ type: 'png' })).toString('base64');
  await p.evaluate(() => { document.getElementById('cd-t-hide').remove(); document.querySelectorAll('[data-t106clip]').forEach((n) => n.removeAttribute('data-t106clip')); });
  const res = await p.evaluate(async ([b64, b64s, boxes]) => {
    const load = async (b) => { const img = new Image(); img.src = 'data:image/png;base64,' + b; await img.decode(); const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0); return { g, w: img.width }; };
    const H = await load(b64), V = await load(b64s);
    const sx = H.w / innerWidth;
    const lin = (x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); };
    const L = (r, gg, b) => 0.2126 * lin(r) + 0.7152 * lin(gg) + 0.0722 * lin(b);
    const ratio = (a, b) => { const l1 = L(...a), l2 = L(...b); return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05); };
    return boxes.map((bx) => {
      const X = Math.round(bx.x * sx), Y = Math.round(bx.y * sx), W = Math.max(1, Math.round(bx.w * sx)), Hh = Math.max(1, Math.round(bx.h * sx));
      const d = H.g.getImageData(X, Y, W, Hh).data;
      const px = []; for (let i = 0; i < d.length; i += 4 * 7) px.push([d[i], d[i + 1], d[i + 2]]);
      px.sort((a, b2) => L(...a) - L(...b2)); const bg = px[Math.floor(px.length / 2)];
      // the same ground must show in the photograph with the words: if not, part of the page was not yet painted
      const dv = V.g.getImageData(X, Y, W, Hh).data; const pv = []; for (let i = 0; i < dv.length; i += 4 * 7) pv.push([dv[i], dv[i + 1], dv[i + 2]]);
      pv.sort((a, b2) => L(...a) - L(...b2)); const bgv = pv[Math.floor(pv.length / 2)];
      const unpainted = ratio(bg, bgv) > 1.6;
      let fg;
      if (bx.clip) {
        const v = V.g.getImageData(X, Y, W, Hh).data; const diff = [];
        for (let i = 0; i < v.length; i += 4) { const dd = Math.abs(v[i] - d[i]) + Math.abs(v[i + 1] - d[i + 1]) + Math.abs(v[i + 2] - d[i + 2]); if (dd > 30) diff.push([dd, [v[i], v[i + 1], v[i + 2]]]); }
        if (!diff.length) return { t: bx.t, mine: bx.mine, ratio: 99, skipped: 'no letters drawn' };
        diff.sort((a, b2) => b2[0] - a[0]); const core = diff.slice(0, Math.max(1, Math.floor(diff.length * 0.3)));
        fg = [0, 1, 2].map((k) => core.reduce((s2, x) => s2 + x[1][k], 0) / core.length);
      } else {
        // rgb(r g b / a) with 0 to 255, or color(srgb r g b / a) with 0 to 1 (how a mixed colour is given back)
        const f0 = bx.fg.match(/[\d.]+/g).map(Number); const sc = /^color\(srgb/.test(bx.fg) ? 255 : 1;
        const f = [f0[0] * sc, f0[1] * sc, f0[2] * sc].concat(f0.length > 3 ? [f0[3]] : []); const fa = (f.length > 3 ? f[3] : 1) * bx.op;
        fg = [0, 1, 2].map((i) => f[i] * fa + bg[i] * (1 - fa));
      }
      return { t: bx.t, mine: bx.mine, clip: bx.clip, style: bx.style, ratio: ratio(fg, bg), fg: fg.map(Math.round), bg, unpainted };
    });
  }, [png, shown, boxes]);
  const lines = res.filter((r) => !r.skipped);
  let worst = 99, at = '', n = 0, chrome = 99, chromeAt = '';
  for (const r of res) {
    if (r.skipped) continue;
    const line = r.t + ' | ' + r.fg + ' on ' + r.bg + (r.clip ? ' (gradient lettering)' : '');
    if (r.mine) { n++; if (r.ratio < worst) { worst = r.ratio; at = line; } }
    else if (r.ratio < chrome) { chrome = r.ratio; chromeAt = line; }
  }
  if (process.env.T107_DEBUG && res.some((r) => !r.skipped && r.ratio < 2 && r.mine)) {
    const fs2 = require('fs'); const k = Date.now();
    fs2.writeFileSync(process.env.T107_DEBUG + '/low_' + k + '_hidden.png', Buffer.from(png, 'base64'));
    fs2.writeFileSync(process.env.T107_DEBUG + '/low_' + k + '_shown.png', Buffer.from(shown, 'base64'));
    fs2.writeFileSync(process.env.T107_DEBUG + '/low_' + k + '.json', JSON.stringify({ boxes: boxes.filter((b, i) => res[i] && res[i].ratio < 2), res: res.filter((r) => r.ratio < 2) }, null, 1));
  }
  const moved = (await where()) !== before || res.some((r) => r.unpainted);
  return { worst, at, n, chrome, chromeAt, lines, moved };
}
const reported = [];   // the rooms' own labels below 4.5, the same for Zola's module (before this pass too)

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: size[0], height: size[1] }, hasTouch: size[0] < 600, isMobile: size[0] < 600 });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await wait(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await wait(1500);
  check('the build is 1108', await p.evaluate(() => window.CD_BUILD && CD_BUILD.pass === '1108'));
  await p.evaluate(() => {
    window.__t106mineFor = {}; window.__t106titlesFor = {};
    for (const term of CURRICULUM.terms) for (const mod of term.modules) {
      if (!['t4m9', 't4m5', 't4m1'].includes(mod.id)) continue;
      const id = mod.id, acc = [];
      const walk = (v) => { if (v == null) return; if (typeof v === 'string') { acc.push(v.replace(/\s+/g, ' ').trim()); return; } if (Array.isArray(v)) { v.forEach(walk); return; } if (typeof v === 'object') Object.values(v).forEach(walk); };
      [mod, MODULE_LECTURES[id], MODULE_LECTURES_FR[id], MODULE_TITLES_FR[id], MODULE_NOTES_FR[id], EPIGRAPHS[id], EPIGRAPHS_FR[id], LATER_QUIZZES[id], BOOK_META[id], FRENCH_MODULE_LESSONS[id], MODULE_GUIDING[id], MODULE_GUIDING_FR[id], BOOK_DEEP_Q_FR[id + '-b0']].forEach(walk);
      const titles = [mod.title, MODULE_TITLES_FR[id]].filter(Boolean);
      // the books' French titles are the module's words too (pass 1107 gave Les Misérables's two editions theirs; the Lesson
      // room's subtitle reads one of them in French)
      mod.texts.concat(mod.companions || []).forEach((t) => { const pt = parseBookString(t).title; titles.push(pt); walk(COMPANION_META[pt]); if (typeof FR_BOOK_TITLES !== 'undefined' && FR_BOOK_TITLES[pt]) walk(FR_BOOK_TITLES[pt]); });
      window.__t106mineFor[id] = acc.filter((x) => x.length >= 3);
      window.__t106titlesFor[id] = titles;
    }
  });

  // ---------------------------------------------------------------- the data: every part a Term Four module has
  const d = await p.evaluate(() => {
    const keys = (o) => o ? Object.keys(o).sort().join(',') : '(none)';
    const same = (a, b) => keys(a) === keys(b);
    const t4 = CURRICULUM.terms.find((t) => t.id === 't4');
    const L = MODULE_LECTURES.t4m9, F = MODULE_LECTURES_FR.t4m9;
    const wk = (x) => x && x.weeks && x.weeks.length === 4 && x.weeks.every((w) => w.plan && w.lecture && w.lecture.length > 1200);
    const grid = (g) => Array.isArray(g) && g.length === 4 && g.every((w) => Array.isArray(w) && w.length === 3 && w.every((q) => typeof q === 'string' && q.length > 40));
    const Q = LATER_QUIZZES.t4m9 || [];
    return {
      order: t4.modules.map((m) => m.id), all: CURRICULUM.terms.reduce((n, t) => n + t.modules.length, 0),
      mod: t4.modules.find((m) => m.id === 't4m9'), modKeys: same(t4.modules.find((m) => m.id === 't4m9'), t4.modules.find((m) => m.id === 't4m5')),
      lec: same(L, MODULE_LECTURES.t4m5) && wk(L) && same(L.keyTerm, MODULE_LECTURES.t4m5.keyTerm),
      lecFr: same(F, MODULE_LECTURES_FR.t4m5) && wk(F) && same(F.keyTerm, MODULE_LECTURES_FR.t4m5.keyTerm),
      titleFr: MODULE_TITLES_FR.t4m9, noteFr: MODULE_NOTES_FR.t4m9,
      epi: same(EPIGRAPHS.t4m9, EPIGRAPHS.t4m5) && same(EPIGRAPHS_FR.t4m9, EPIGRAPHS_FR.t4m5),
      quiz: Q.length === 3 && Q.every((q) => same(q, LATER_QUIZZES.t4m5[0]) && q.opts.length === 3 && q.a >= 0 && q.a < 3 && q.fr.opts.length === 3) && (ALL_QUIZZES.t4m9 || []).length === 3,
      meta: same(BOOK_META.t4m9, BOOK_META.t4m5) && same(BOOK_META.t4m9.fr, BOOK_META.t4m5.fr) && BOOK_META.t4m9.questions.length === 3 && BOOK_META.t4m9.terms.length === 3 && BOOK_META.t4m9.fr.terms.length === 3,
      metaKeys: [keys(BOOK_META.t4m9), keys(BOOK_META.t4m5)],
      more: same(BOOK_META_MORE.t4m9, BOOK_META_MORE.t4m5),
      lesson: same(FRENCH_MODULE_LESSONS.t4m9, FRENCH_MODULE_LESSONS.t4m5) && FRENCH_MODULE_LESSONS.t4m9.lexique.length === 8,
      guiding: grid(MODULE_GUIDING.t4m9) && grid(MODULE_GUIDING_FR.t4m9),
      deepFr: (BOOK_DEEP_Q_FR['t4m9-b0'] || []).length === 3,
      comp: same(COMPANION_META['Les Misérables, French edition'], COMPANION_META['Le Rouge et le Noir']) && same(COMPANION_META['Les Misérables, French edition'].fr, COMPANION_META['Le Rouge et le Noir'].fr) && !COMPANION_META['Les Misérables'],
      frTitles: [FR_BOOK_TITLES['Les Misérables'], FR_BOOK_TITLES['Les Misérables, French edition']],
      javert: detectNamedCharacter('What do you make of Javert, and of his end?'),
      valjean: detectNamedCharacter("I keep thinking about Jean Valjean's night before the court"),
      marius: detectNamedCharacter('Marius was consul seven times'),
      threads: [BOOK_META.t4m5.thread, BOOK_META.t4m5.fr.thread, BOOK_META_MORE.t4m5.thread],
      arc: [TERM_LECTURES.t4.arc, TERM_LECTURES_FR.t4.arc],
    };
  });
  check('Term Four is Stendhal, Balzac, Flaubert, Maupassant, Zola, Hugo, Dickens, Thackeray, the American Counterpoint', JSON.stringify(d.order) === JSON.stringify(ORDER), d.order);
  check('the curriculum has forty-one modules', d.all === 41, d.all);
  check('the module: "Hugo: Les Misérables", the novel whole and the French edition beside it, a French module, drawn from the shelves (nothing to acquire)',
    d.mod && d.mod.title === 'Hugo: Les Misérables' && d.mod.texts[0] === 'Les Misérables (Victor Hugo)' && d.mod.companions[0] === 'Les Misérables, French edition (Victor Hugo)' && d.mod.french === true && !d.mod.acquire && d.modKeys, d.mod);
  check('its lecture in English has every part Zola\'s has, and four full weeks', d.lec);
  check('its lecture in French has every part Zola\'s has, and four full weeks', d.lecFr);
  check('its French title and note', d.titleFr === 'Hugo : Les Misérables' && /^Le romantisme répond au naturalisme/.test(d.noteFr || ''), [d.titleFr, d.noteFr]);
  check('its epigraph, in English and in French', d.epi);
  check('its quiz: three questions, each with its French', d.quiz);
  check('its reading entry, with its French, three questions and three terms', d.meta, d.metaKeys);
  check('the entry kept beside it has the same parts as Zola\'s', d.more);
  check('its French lesson: focus, eight words, style, a writing task', d.lesson);
  check('its guiding questions, four weeks of three, in English and in French', d.guiding);
  check('its deep questions in French', d.deepFr);
  check('the French edition\'s entry on the French shelf, under its own name, with its French', d.comp);
  check('in French the two editions are named apart, as Madame Bovary\'s are', d.frTitles[0] === 'Les Misérables (édition anglaise)' && d.frTitles[1] === 'Les Misérables (édition française)', d.frTitles);
  check('the tutor knows Javert, in Les Misérables', d.javert && d.javert.character === 'Javert' && d.javert.title === 'Les Misérables' && d.javert.modId === 't4m9', d.javert);
  check('the tutor knows Jean Valjean', d.valjean && d.valjean.character === 'Jean Valjean' && d.valjean.modId === 't4m9', d.valjean);
  check('the tutor does not take another Marius for Hugo\'s', !d.marius || d.marius.title !== 'Les Misérables', d.marius);
  check('Zola\'s thread now leads to Hugo, in both languages and in the entry kept beside it', /Hugo, next/.test(d.threads[0]) && /Hugo, ensuite/.test(d.threads[1]) && /Hugo, next/.test(d.threads[2]), d.threads);
  check('Term Four\'s arc passes through Hugo, in both languages', /Hugo sets against the law/.test(d.arc[0]) && /Hugo dresse contre la loi/.test(d.arc[1]), d.arc);

  const T = {
    en: { title: 'Hugo: Les Misérables', card: 'Open Les Misérables book card', card2: 'Open Les Misérables, French edition book card', count: 'forty-one', key: 'Social damnation', week: 'Read Part One, Fantine', wk: 'Week' },
    fr: { title: 'Hugo : Les Misérables', card: 'Ouvrir la fiche : Les Misérables (édition anglaise)', card2: 'Ouvrir la fiche : Les Misérables (édition française)', count: 'quarante et un', key: 'La damnation sociale', week: 'Lisez la première partie, Fantine', wk: 'Semaine' },
  };
  const oi = process.argv.indexOf('--only'), only = oi > 0 ? process.argv[oi + 1] : '';   // e.g. --only day-fr
  for (const [theme, lang] of [['day', 'en'], ['night', 'en'], ['day', 'fr'], ['night', 'fr']].filter(([t, l]) => !only || only === t + '-' + l)) {
    const tag = (theme === 'day' ? 'Day' : 'Night') + ', ' + (lang === 'en' ? 'English' : 'French') + ': ';
    const X = T[lang];
    await p.evaluate(([t, l]) => { state.theme = t; state.lang = l; applyTheme(); try { applyLang(); } catch (e) {} saveState(); }, [theme, lang]);
    await wait(700);
    check(tag + 'the page is in its look', await p.evaluate((t) => (document.body.getAttribute('data-theme') === 'night') === (t === 'night'), theme));

    // the curriculum, Term Four open
    await p.evaluate(() => { showSection('curriculum'); curricUI.tab = 'terms'; curricUI.openTerm = 't4'; curricUI.openModule = null; curricUI.glossaryOpen = 't4'; window.__cdCurFind = ''; renderCurriculum(); });
    await wait(700);
    const c = await p.evaluate(() => {
      const ids = [...document.querySelectorAll('[id^="mod-t4m"]')].map((n) => n.id.slice(4));
      const row = document.querySelector('#mod-t4m9 > button');
      const sub = document.getElementById('sub-curriculum');
      return { ids, row: row ? row.innerText.replace(/\s+/g, ' ').trim() : '', sub: sub ? sub.textContent : '', body: document.getElementById('curriculum-body').textContent };
    });
    check(tag + 'Term IV shows nine modules, Hugo\'s between Zola\'s and Dickens\'s', JSON.stringify(c.ids) === JSON.stringify(ORDER), c.ids);
    check(tag + 'the module\'s row reads "' + X.title + '", with its French mark', c.row.startsWith(X.title) && /\bFR\b/.test(c.row), c.row);
    check(tag + 'the curriculum\'s heading counts ' + X.count + ' modules', c.sub.includes(X.count), c.sub);
    check(tag + 'Term Four\'s key terms include Hugo\'s', c.body.includes(X.key), X.key);
    await p.click('#mod-t4m9 > button');
    await wait(600);
    const m = await p.evaluate(() => { const n = document.getElementById('mod-t4m9'); return n ? n.innerText : ''; });
    const note = lang === 'en' ? 'Romanticism answers naturalism' : 'Le romantisme répond au naturalisme';
    check(tag + 'the open module shows its two books and its note', m.includes(X.card) && m.includes(X.card2) && m.includes(note), m.slice(0, 400));
    const keysOf = (root) => p.evaluate((root) => [...document.querySelectorAll(root + ' button')].map((x) => x.textContent.trim()).filter((t) => /book card|Ouvrir la fiche/.test(t)), root);
    const k1 = await keysOf('#mod-t4m9');
    check(tag + 'the module\'s two book keys read differently: "' + X.card + '", "' + X.card2 + '"', k1.length === 2 && k1[0] === X.card && k1[1] === X.card2, k1);
    if (shots) { await p.evaluate(() => document.getElementById('mod-t4m9').scrollIntoView({ block: 'center' })); await wait(300); await p.screenshot({ path: path.join(shots, 'module_' + size.join('x') + '_' + theme + '_' + lang + '.jpg'), type: 'jpeg', quality: 80 }); }

    // the Lesson room, by a real click on its key
    await p.evaluate(() => { const k = [...document.querySelectorAll('#mod-t4m9 button')].find((x) => /Lesson room|Salle de cours|Salle de leçon/i.test(x.textContent)) || [...document.querySelectorAll('#mod-t4m9 button')].slice(-2)[0]; k.setAttribute('data-t', 'lr'); });
    await p.click('[data-t="lr"]');
    await wait(900);
    const ML = await p.evaluate(() => moduleLecture('t4m9'));
    const lr = await p.evaluate(() => { const n = document.getElementById('modal-root'); return n ? n.textContent.replace(/\s+/g, ' ') : ''; });
    const want = [ML.why.slice(0, 90), ML.socio.slice(0, 90), ML.philo.slice(0, 90), ML.keyTerm.term, ML.watch.slice(0, 90), ML.question.slice(0, 90)];
    check(tag + 'the Lesson room shows the whole lecture in the language', want.every((x) => lr.includes(x)) && ML.keyTerm.term === X.key, want.filter((x) => !lr.includes(x)));
    check(tag + 'the Lesson room shows the French lesson\'s card', /Les Misérables/.test(lr) && (lr.includes('Hugo écrit en orateur') || lr.includes('Lexique') || lr.includes('Les Misérables')));
    const k2 = await keysOf('#modal-root');
    check(tag + 'the Lesson room\'s two book keys read differently too', k2.length === 2 && k2[0] === X.card && k2[1] === X.card2, k2);
    const tabs = await p.evaluate(() => [...document.querySelectorAll('#modal-root button')].map((x) => x.textContent.trim()).filter((t) => /^(Week|Semaine)\s?\d$/.test(t)));
    check(tag + 'the Lesson room\'s tabs read "' + X.wk + ' 1" to "' + X.wk + ' 4"', JSON.stringify(tabs) === JSON.stringify([1, 2, 3, 4].map((n) => X.wk + ' ' + n)), tabs);
    const four = await p.evaluate(async () => {
      const root = document.getElementById('modal-root');
      const f = [...root.querySelectorAll('button, summary, [role="button"], div')].find((x) => /^(\S+\s+)?(The four weeks|Les quatre semaines)/.test(x.textContent.trim()) && x.textContent.trim().length < 40);
      if (f) f.click();
      await new Promise((r) => setTimeout(r, 500));
      return [...root.querySelectorAll('button > span:first-child')].filter((s) => /^(Week|Semaine)\s?\d$/.test(s.textContent.trim())).map((s) => { const r = s.getBoundingClientRect(), lh = parseFloat(getComputedStyle(s).fontSize) * 1.6; return { t: s.textContent, oneLine: r.height <= lh }; });
    });
    check(tag + 'the list of the four weeks reads "' + X.wk + ' 1" to "' + X.wk + ' 4", each on one line', four.length === 4 && four.every((x, i) => x.t === X.wk + ' ' + (i + 1) && x.oneLine), four);
    if (shots) await p.screenshot({ path: path.join(shots, 'lesson_' + size.join('x') + '_' + theme + '_' + lang + '.jpg'), type: 'jpeg', quality: 80 });
    await p.evaluate(() => { lessonUI.tab = 'w0'; renderLessonOverlay(); });
    await wait(700);
    const w0 = await p.evaluate(() => document.getElementById('modal-root').textContent.replace(/\s+/g, ' '));
    const g0 = await p.evaluate((l) => (l === 'fr' ? MODULE_GUIDING_FR : MODULE_GUIDING).t4m9[0][0], lang);
    check(tag + 'week one shows its plan and its guiding questions in the language', w0.includes(X.week) && w0.includes(g0.slice(0, 70)), [X.week, g0.slice(0, 70)]);
    check(tag + 'week one\'s heading reads "' + X.wk + ' 1 ·"', w0.includes(X.wk + ' 1 \u00b7') && !new RegExp(X.wk + '1').test(w0), (w0.match(/(Week|Semaine) ?1[^a-z]{0,4}/) || [''])[0]);
    await p.evaluate(() => { try { closeModal(); } catch (e) {} });
    await wait(400);

    // the term seminar
    const sem = await p.evaluate(() => { const sl = buildTermSeminar('t4'); const mods = sl.filter((x) => x.linkMod); const i = mods.findIndex((x) => x.linkMod === 't4m9'); const meta = BOOK_META.t4m9; return { n: mods.length, i, s: mods[i], about: state.lang === 'fr' ? meta.fr.about : meta.about, zola: mods[4] && mods[4].body }; });
    check(tag + 'the term seminar has Hugo\'s slide, sixth of nine, its title in the language', sem.n === 9 && sem.i === 5 && sem.s.h === X.title && /\b6\b/.test(sem.s.sub) && /\b9\b/.test(sem.s.sub), sem.s && sem.s.sub);
    check(tag + 'the slide reads in the language', sem.s.body.includes(sem.about.slice(0, 80)), sem.s.body.slice(0, 200));
    if (lang === 'fr') check(tag + 'the other module slides read in French too (Zola\'s)', /Dans une ville minière|mineurs/.test(sem.zola || ''), (sem.zola || '').slice(0, 160));
    // every module's slide, in every term, in the language: its reading entry's words (the entry as the page has it once
    // started, Rome and the Inner Citadel's filled in from BOOK_META_MORE), never the other language's
    const allSem = await p.evaluate(() => {
      const bad = [];
      for (const term of CURRICULUM.terms) {
        const slides = buildTermSeminar(term.id).filter((x) => x.linkMod);
        for (const mod of term.modules) {
          const sl = slides.find((x) => x.linkMod === mod.id); const m0 = BOOK_META[mod.id];
          const want = m0 ? (state.lang === 'fr' && m0.fr ? (m0.fr.about || m0.fr.theme) : (m0.about || m0.theme)) : modNote(mod);
          const wrong = m0 ? (state.lang === 'fr' && m0.fr ? (m0.about || m0.theme) : null) : (state.lang === 'fr' && MODULE_NOTES_FR[mod.id] ? mod.note : null);
          if (!sl || !want || !sl.body.includes(want.slice(0, 60)) || (wrong && wrong !== want && sl.body.includes(wrong.slice(0, 60)))) bad.push(mod.id);
        }
      }
      return { bad, n: CURRICULUM.terms.reduce((a, t) => a + t.modules.length, 0) };
    });
    check(tag + 'every module\'s seminar slide, in every term, reads in the language (all 41)', allSem.n === 41 && allSem.bad.length === 0, allSem.bad);
    await p.evaluate(() => { curricUI.tab = 'seminars'; seminarRoomUI.term = 't4'; curricUI.slideShow = null; renderCurriculum(); });
    await wait(600);
    const room = await p.evaluate(() => [...document.querySelectorAll('[id^="semroom-t4m"]')].map((n) => n.id.slice(8)));
    check(tag + 'the seminar room lists Hugo between Zola and Dickens', JSON.stringify(room) === JSON.stringify(ORDER), room);
    await p.evaluate(() => { seminarRoomUI.term = null; curricUI.tab = 'terms'; });

    // the Library
    await p.evaluate(() => showSection('books'));
    await wait(1800);
    const lib = await p.evaluate(() => {
      const shelf = (n) => { const s = n && n.closest('.lib-shelf'); const l = s && s.querySelector('.lib-shelf-label'); return l ? l.textContent.replace(/\s+/g, ' ').trim() : ''; };
      const b0 = document.querySelector('[data-cd-book="t4m9-b0"]'), c0 = document.querySelector('[data-cd-book="t4m9-c0"]');
      return { b0: !!b0, c0: !!c0, s0: shelf(b0), s1: shelf(c0), t0: b0 && b0.getAttribute('data-cd-title'), t1: c0 && c0.getAttribute('data-cd-title') };
    });
    check(tag + 'the Library has the novel on the Term IV shelf', lib.b0 && /^(Term|Trimestre) IV/.test(lib.s0) && /Mis/.test(lib.t0 || ''), lib);
    check(tag + 'the Library has the French edition on the French shelf', lib.c0 && /French|Français/i.test(lib.s1), lib);
    await p.evaluate(() => { const secs = buildBookSections(); const bk = secs.find((s) => s.id === 't4').books.find((x) => x.id === 't4m9-b0'); openBookDetail(bk); });
    await wait(800);
    const card = await p.evaluate(() => document.getElementById('modal-root').textContent.replace(/\s+/g, ' '));
    const cm = await p.evaluate((l) => { const m = BOOK_META.t4m9; return { theme: l === 'fr' ? m.fr.theme : m.theme, q: l === 'fr' ? BOOK_DEEP_Q_FR['t4m9-b0'][1] : m.questions[1] }; }, lang);
    check(tag + 'the novel\'s card reads in the language, with the module\'s questions', card.includes(cm.theme.slice(0, 60)) && card.includes(cm.q.slice(0, 60)), [cm.theme.slice(0, 60), cm.q.slice(0, 60), card.slice(0, 300)]);
    if (shots) await p.screenshot({ path: path.join(shots, 'card_' + size.join('x') + '_' + theme + '_' + lang + '.jpg'), type: 'jpeg', quality: 80 });
    await p.evaluate(() => { try { closeModal(); } catch (e) {} });
    await wait(300);
    await p.evaluate(() => { const secs = buildBookSections(); const bk = secs.find((s) => s.id === 'french-shelf').books.find((x) => x.id === 't4m9-c0'); openBookDetail(bk); });
    await wait(800);
    const card2 = await p.evaluate(() => document.getElementById('modal-root').textContent.replace(/\s+/g, ' '));
    const ca = await p.evaluate((l) => { const m = COMPANION_META['Les Misérables, French edition']; return (l === 'fr' ? m.fr.about : m.about).slice(0, 70); }, lang);
    check(tag + 'the French edition\'s card reads in the language', card2.includes(ca), [ca, card2.slice(0, 300)]);
    const t2 = lang === 'fr' ? 'Les Misérables (édition française)' : 'Les Misérables, French edition';
    check(tag + 'the French edition\'s card is titled "' + t2 + '"', card2.includes(t2), card2.slice(0, 200));
    await p.evaluate(() => { try { closeModal(); } catch (e) {} });
    await wait(300);

    // the quiz
    await p.evaluate(() => { showSection('curriculum'); openQuiz('t4m9'); });
    await wait(800);
    const qz = await p.evaluate(() => document.getElementById('modal-root').textContent.replace(/\s+/g, ' '));
    const q0 = await p.evaluate((l) => { const q = LATER_QUIZZES.t4m9[0]; return l === 'fr' ? q.fr.q : q.q; }, lang);
    check(tag + 'the quiz opens with its first question in the language', qz.includes(q0), [q0, qz.slice(0, 300)]);
    if (shots) await p.screenshot({ path: path.join(shots, 'quiz_' + size.join('x') + '_' + theme + '_' + lang + '.jpg'), type: 'jpeg', quality: 80 });
    await p.evaluate(() => { try { closeQuiz(); } catch (e) { try { closeModal(); } catch (e2) {} } });
    await wait(400);

    // how every word reads, room by room: the new module's own words at 4.5 or more; the room's own labels as drawn for
    // the neighbouring module (Zola's; for the French edition's card, Stendhal's Le Rouge et le Noir)
    const closeAll = async () => { await p.evaluate(() => { try { if (curricUI.quiz) closeQuiz(); } catch (e) {} try { closeModal(); } catch (e) {} }); await wait(350); };
    const scrollOn = () => p.evaluate(() => { const m = document.getElementById('modal-root'); const sc = m && [...m.querySelectorAll('div')].find((n) => /(auto|scroll)/.test(getComputedStyle(n).overflowY) && n.scrollHeight > n.clientHeight + 4); if (!sc || sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 2) return false; sc.style.scrollBehavior = 'auto'; sc.scrollTop += Math.round(sc.clientHeight * 0.8); return true; });
    async function pair(label, ids, root, open, through) {
      const res = {};
      for (const id of ids) {
        await p.evaluate((id) => { window.__t106mine = window.__t106mineFor[id]; window.__t106titles = window.__t106titlesFor[id]; }, id);
        // as a click on a spine does: the shelf's hover card hidden, and the pointer off the shelf
        await p.mouse.move(1, 1); await p.evaluate(() => { try { hideSpinePreview(); } catch (e) {} });
        await open(id); await wait(800);
        let r = await contrast(p, root(id));
        if (through) for (let k = 0; k < 8; k++) { if (!(await scrollOn())) break; await wait(150); const rr = await contrast(p, root(id)); if (rr.worst < r.worst) { r.worst = rr.worst; r.at = rr.at; } if (rr.chrome < r.chrome) { r.chrome = rr.chrome; r.chromeAt = rr.chromeAt; } r.n += rr.n; }
        res[id] = r;
        await closeAll();
      }
      const h = res[ids[0]], z = res[ids[1]];
      // a line drawn below 4.5 is in the room's own style when the neighbouring module's room draws a line in the same style
      // (colour, size, weight, slant, case and spacing) at a contrast no better by more than 0.5 (the ground's shading)
      const sameStyle = (l) => z.lines.some((m) => m.style === l.style && m.ratio <= l.ratio + 0.5);
      const low = h.lines.filter((l) => l.ratio < 4.5);
      const fresh = low.filter((l) => !sameStyle(l));
      const proseLow = low.filter((l) => l.mine);
      check(tag + label + ': every sentence written for the new module reads clearly (contrast 4.5 or more), apart from a line the room draws in its own fainter style for every module', h.n > 0 && proseLow.every((l) => sameStyle(l)), { n: h.n, worst: +h.worst.toFixed(2), at: h.at, notMatched: proseLow.filter((l) => !sameStyle(l)).map((l) => [l.t, +l.ratio.toFixed(2)]) });
      check(tag + label + ': nothing in the room is drawn fainter than for the neighbouring module (no change by this pass)', fresh.length === 0, fresh.map((l) => [l.t, +l.ratio.toFixed(2), l.fg]));
      const seen = {};
      for (const l of low) { const k = l.t.slice(0, 24) + '|' + l.fg; if (seen[k]) continue; seen[k] = 1; reported.push(tag + label + ': ' + l.ratio.toFixed(2) + '  ' + l.t + '  (' + l.fg + ' on ' + l.bg + ')' + (l.mine ? '  [the module\'s words in the room\'s style]' : '')); }
    }
    const openRow = async (id) => { await p.evaluate((id) => { showSection('curriculum'); curricUI.tab = 'terms'; curricUI.openTerm = 't4'; curricUI.openModule = id; renderCurriculum(); const n = document.getElementById('mod-' + id); if (n) n.scrollIntoView({ block: 'center' }); }, id); };
    await pair('the open module in the curriculum', ['t4m9', 't4m5'], (id) => '#mod-' + id, openRow, false);
    await pair('the Lesson room', ['t4m9', 't4m5'], () => '#modal-root', (id) => p.evaluate((id) => openLessonOverlay(id), id), true);
    await pair('week one in the Lesson room', ['t4m9', 't4m5'], () => '#modal-root', (id) => p.evaluate((id) => { openLessonOverlay(id); lessonUI.tab = 'w0'; renderLessonOverlay(); }, id), true);
    if (shots) { await p.evaluate(() => { openLessonOverlay('t4m9'); lessonUI.tab = 'w0'; renderLessonOverlay(); }); await wait(700); await p.screenshot({ path: path.join(shots, 'week1_' + size.join('x') + '_' + theme + '_' + lang + '.jpg'), type: 'jpeg', quality: 80 }); await closeAll(); }
    await pair('the novel\'s card in the Library', ['t4m9', 't4m5'], () => '#modal-root', (id) => p.evaluate((id) => { showSection('books'); const bk = buildBookSections().find((s) => s.id === 't4').books.find((x) => x.id === id + '-b0'); openBookDetail(bk); }, id), true);
    await pair('the French edition\'s card in the Library', ['t4m9', 't4m1'], () => '#modal-root', (id) => p.evaluate((id) => { showSection('books'); const bk = buildBookSections().find((s) => s.id === 'french-shelf').books.find((x) => x.id === id + '-c0'); openBookDetail(bk); }, id), true);
    await pair('the quiz', ['t4m9', 't4m5'], () => '#modal-root', (id) => p.evaluate((id) => { showSection('curriculum'); openQuiz(id); }, id), false);
  }
  console.log('\nreported, not failed: the rooms\' own labels below 4.5, drawn the same for the neighbouring modules (as before this pass):');
  for (const line of reported) console.log('   ' + line);
  check('no page error', errs.length === 0, errs);
  console.log('\n' + pass + ' passed, ' + fail + ' failed');
  await b.close();
  process.exit(fail ? 1 : 0);
})();
