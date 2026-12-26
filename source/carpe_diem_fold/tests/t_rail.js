/* t_rail.js PAGE [--prev PAGE_BEFORE] [PICTURES_FOLDER]
   The key that folds Carpe Diem's side bar: where it stands on eight window sizes, what it does by pointer, by keyboard and by touch, that the choice
   comes back after a restart, that nothing else moved while the bar is open, that Navigation: Top and narrow windows have no key, the words in both
   languages, the four looks and their contrast, the guided tour, and Display's Flat. */
const { chromium } = require('playwright'); const path = require('path');
const args = process.argv.slice(2); let prev = ''; const k0 = args.indexOf('--prev'); if (k0 >= 0) { prev = args[k0 + 1]; args.splice(k0, 2); }
const [page, pics] = args; const wait = (ms) => new Promise((r) => setTimeout(r, ms)); let bad = 0, n = 0;
const ok = (c, t) => { n++; if (!c) { bad++; console.log('  FAILED  ' + t); } };
const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
const con = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
async function open(b, file, w, h, touch) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, hasTouch: !!touch }); const p = await ctx.newPage(); p.errs = [];
  p.on('pageerror', (e) => p.errs.push(String(e).slice(0, 200)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await wait(3500); await ready(p); return p;
}
async function ready(p) {
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home|l.accueil/i.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await wait(1200); await p.evaluate(() => { state.name = 'Nadège Augustin'; showSection('home'); saveState(); }); await wait(500);
}
const look = (p, th, mode, lang) => p.evaluate(([t, m, l]) => { state.theme = t; state.mode = m; state.lang = l; applyTheme(); try { applyMode(); } catch (e) {} applyLang(); saveState(); }, [th, mode, lang]);
const see = (p) => p.evaluate(() => { const r = (e) => { if (!e) return null; const q = e.getBoundingClientRect(), c = getComputedStyle(e); return { on: c.display !== 'none' && q.width > 0, l: q.left, t: q.top, r: q.right, b: q.bottom, w: q.width }; }; const k = document.getElementById('cd-navfold'), c = k && getComputedStyle(k);
  return { key: r(k), bar: r(document.querySelector('.nav-bar')), app: r(document.querySelector('.app')), rows: [...document.querySelectorAll('.nav-bar .nav-inner > .nav-btn')].map((e) => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect().right; }), rail: document.body.getAttribute('data-rail'), text: k && k.textContent, title: k && k.title, aria: k && k.getAttribute('aria-label'), exp: k && k.getAttribute('aria-expanded'), col: c && c.color, bg: c && c.backgroundColor, sh: c && c.boxShadow, tf: c && c.transform, w: innerWidth, sw: document.documentElement.scrollWidth, kept: localStorage.getItem('cd.rail.v1') }; });
const rgb = (s) => (s.match(/[\d.]+/g) || []).slice(0, 3).map(Number);
(async () => {
  const b = await chromium.launch();
  let p = await open(b, page, 1440, 900); const q = prev ? await open(b, prev, 1440, 900) : null;
  for (const [w, h] of [[981, 760], [1024, 768], [1180, 820], [1280, 800], [1440, 900], [1470, 920], [1728, 1000], [2294, 960]]) {
    await p.setViewportSize({ width: w, height: h }); await wait(350);
    let s = await see(p); const T = w + 'x' + h + ' ';
    ok(s.key.on && s.bar.on && s.exp === 'true', T + 'open: the key and the bar are seen');
    ok(s.key.l > Math.max(...s.rows) + 6, T + 'the key stands clear of the rows: ' + s.key.l + ' ' + Math.max(...s.rows));
    ok(s.key.r <= s.app.l + 28, T + 'the key stands clear of the page: ' + s.key.r + ' ' + s.app.l);
    if (q) { await q.setViewportSize({ width: w, height: h }); await wait(350); const o = await see(q); ok(Math.abs(o.app.l - s.app.l) < 0.6 && Math.abs(o.app.w - s.app.w) < 0.6 && Math.abs(o.bar.l - s.bar.l) < 0.6 && Math.abs(o.bar.t - s.bar.t) < 0.6, T + 'open: the page and the bar stand as before'); }
    await p.click('#cd-navfold'); await wait(420); const f = await see(p);
    ok(!f.bar.on && f.key.on && f.rail === 'folded' && f.exp === 'false' && f.kept === 'folded', T + 'folded: the bar is put away');
    ok(f.app.w > s.app.w + 40 || s.app.w >= 1399, T + 'folded: the page is wider: ' + s.app.w + ' to ' + f.app.w);
    ok(f.key.r + 8 <= f.app.l + 28, T + 'folded: the key stands clear of the page: ' + f.key.r + ' ' + f.app.l);
    ok(f.sw <= f.w, T + 'folded: nothing runs outside the window'); if (w >= 1368) ok(Math.abs(f.app.l - (f.w - f.app.r)) < 1.5, T + 'folded: the page is in the middle: ' + f.app.l + ' ' + (f.w - f.app.r));
    await p.click('#cd-navfold'); await wait(420); const g = await see(p); ok(g.bar.on && Math.abs(g.app.l - s.app.l) < 0.6 && Math.abs(g.app.w - s.app.w) < 0.6 && g.kept === 'open', T + 'open again: all as it was');
  }
  await p.setViewportSize({ width: 1440, height: 900 }); await wait(300);
  /* the keyboard */
  await p.evaluate(() => document.getElementById('cd-navfold').focus()); await p.keyboard.press('Enter'); await wait(300); ok((await see(p)).rail === 'folded', 'Enter folds it');
  await p.keyboard.press('Space'); await wait(300); ok((await see(p)).rail === 'open', 'Space opens it'); await p.keyboard.press('Tab'); ok(await p.evaluate(() => document.activeElement && document.activeElement.getAttribute('data-section') === 'home'), 'Tab goes on to the bar\'s first row');
  /* every page, folded */
  await p.click('#cd-navfold'); await wait(300);
  for (const s of ['home', 'focus', 'schedule', 'curriculum', 'books', 'assessments', 'ascent', 'applications']) { await p.evaluate((x) => showSection(x), s); await wait(500); const v = await see(p); ok(v.rail === 'folded' && !v.bar.on && v.key.on && v.sw <= v.w, 'folded on ' + s); }
  await p.evaluate(() => showSection('home'));
  /* a restart keeps it */
  await p.reload({ waitUntil: 'load' }); await wait(3500); await ready(p); let r = await see(p); ok(r.rail === 'folded' && !r.bar.on && r.key.on, 'a restart keeps it folded');
  /* the words, the looks, the contrast */
  for (const [th, mode, name] of [['day', 'classic', 'Day'], ['night', 'classic', 'Night'], ['day', 'folio', 'Folio by Day'], ['night', 'folio', 'Folio by Night']]) {
    for (const lang of ['en', 'fr']) {
      await look(p, th, mode, lang); await wait(500);
      for (const f of [true, false]) {
        await p.evaluate((x) => cdRail.fold(x), f); await wait(120); await p.mouse.move(700, 500); const v = await see(p);
        const want = lang === 'fr' ? (f ? 'Rouvrir la barre latérale' : 'Replier la barre latérale') : (f ? 'Open the side bar' : 'Fold the side bar away');
        ok(v.title === want && v.aria === want, name + ' ' + lang + ': its name is ' + v.title); ok(v.text === (f ? '›' : '‹'), name + ': its sign'); const c = con(rgb(v.col), rgb(v.bg)); ok(c >= 4.5, name + ': contrast ' + c.toFixed(2));
        if (pics && lang === 'en') await p.screenshot({ path: pics + '/' + th + '_' + mode + (f ? '_folded' : '_open') + '.png' });
      }
    }
  }
  await look(p, 'day', 'classic', 'en'); await wait(300);
  /* raised under the pointer, pressed in, flat when Display says Flat */
  const flat = (await see(p)).sh; await p.hover('#cd-navfold'); await wait(300); let v = await see(p); ok(v.tf !== 'none' && v.sh !== flat, 'it rises under the pointer'); await p.mouse.move(700, 500);
  await p.evaluate(() => document.body.toggleAttribute('data-cd-lift-off', true)); await wait(150); v = await see(p); ok(v.sh === 'none', 'Depth: Flat leaves no shadow: ' + v.sh); await p.evaluate(() => document.body.toggleAttribute('data-cd-lift-off', false));
  /* Navigation: Top, and a narrow window */
  await p.evaluate(() => { cdRail.fold(true); state.nav = 'top'; applyDisplayPrefs(); }); await wait(300); v = await see(p); ok(!v.key.on && v.bar.on, 'Navigation: Top: no key, and the bar is there'); if (q) { await q.setViewportSize({ width: 1440, height: 900 }); await q.evaluate(() => { state.nav = 'top'; applyDisplayPrefs(); }); await wait(300); const o = await see(q); ok(Math.abs(o.app.l - v.app.l) < 0.6 && Math.abs(o.app.w - v.app.w) < 0.6, 'Navigation: Top: the page as before'); }
  await p.evaluate(() => { state.nav = 'side'; applyDisplayPrefs(); }); await p.setViewportSize({ width: 900, height: 900 }); await wait(300); v = await see(p); ok(!v.key.on && v.bar.on, 'a narrow window: no key, and the bar lies down'); await p.setViewportSize({ width: 1440, height: 900 }); await wait(300);
  /* the guided tour has the bar open, and the choice comes back after it */
  await p.evaluate(() => { const c = document.createElement('div'); c.className = 'demo-tour-card'; c.id = 't-card'; document.body.appendChild(c); }); await wait(200); v = await see(p); ok(v.bar.on && v.rail === 'open', 'a card of the tour: the bar is open'); await p.evaluate(() => document.getElementById('t-card').remove()); await wait(200); v = await see(p); ok(v.rail === 'folded', 'after the tour: folded again');
  ok(!p.errs.length, 'no page errors: ' + p.errs.join(' | '));
  /* a finger on a tablet held sideways */
  const t = await open(b, page, 1180, 820, true); const at = await see(t); await t.touchscreen.tap(at.key.l - 6, at.key.b + 7); await wait(300); ok((await see(t)).rail === 'folded', 'a finger beside the key still presses it'); ok(!t.errs.length, 'tablet: no page errors');
  console.log((bad ? bad + ' of ' : 'all ') + n + ' checks ' + (bad ? 'FAILED' : 'passed')); await b.close(); process.exit(bad ? 1 : 0);
})();
