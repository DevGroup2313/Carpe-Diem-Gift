// Pass 1098: the Quiet Screen 4.0 in Carpe Diem: it can be explored (a drag turns the view, the wheel comes closer, a key brings
// back the whole view), its corner key opens a panel (the light, the view, the city, the sky and the screen) in English and in
// French, a light chosen is kept; and as in 1097, its Day look, every press answered, the nine cities and Carpe Diem's wiring.
// usage: node t_quiet98.js PAGE [--shots DIR]
// The test machine has no graphics chip: its browser draws WebGL in software, which the screen refuses (it paints a still
// scene instead, as it should on a real device without one). So that the drawn scene can be tested here, the page's canvases
// are made to accept the software drawing (the flag failIfMajorPerformanceCaveat is dropped).
const { chromium } = require('playwright');
const path = require('path');
const file = process.argv[2];
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const IDS = ['alexandria', 'thebes', 'babylon', 'tenochtitlan', 'minoan', 'angkor', 'vale', 'isle', 'city'];

(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(() => {
    const gc = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (k, o) { if (/webgl/.test(k) && o) { o = Object.assign({}, o); delete o.failIfMajorPerformanceCaveat; } return gc.call(this, k, o); };
  });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await wait(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await wait(1500);
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); saveState(); });
  await wait(2000);

  const v = await p.evaluate((ids) => ({ v: window.QuietScreen && QuietScreen.v, rev: window.QuietScreen && QuietScreen.rev, wired: !!window.cdQuiet,
    ctl: !!(window.QuietScreen && QuietScreen.words && QuietScreen.words.lHour),
    build: window.CD_BUILD && CD_BUILD.pass, land: ids.filter((id) => document.getElementById('cd-quiet-place-' + id)).length,
    blocks: document.querySelectorAll('[id^="cd-quiet-place-"]').length }), IDS);
  check('the build is 1098, the shared screen is version 3 revision 3 with its panel (4.0), and Carpe Diem\'s wiring is in place',
    v.build === '1098' && v.v === 3 && v.rev === 3 && v.wired && v.ctl, v);
  check('the nine cities travel in the page, and no other', v.land === 9 && v.blocks === 9, v);
  const metas = await p.evaluate((ids) => ids.map((id) => { try { const n = document.getElementById('cd-quiet-place-' + id), L = JSON.parse(n.textContent);
    return { id, ok: /^data:image\/jpeg;base64,/.test(L.land) && /^data:image\/jpeg;base64,/.test(L.lights) && /^data:image\/png;base64,/.test(L.mask) && /^data:image\/jpeg;base64,/.test(L.glow)
      && !!(L.meta.az && L.meta.el && L.meta.size), bytes: n.textContent.length, json: n.type }; } catch (e) { return { id, err: String(e) }; } }), IDS);
  check('each city: four pictures and their measures, in a block that is not run, none over 1.5 MB', metas.every((m) => m.ok && m.json === 'application/json' && m.bytes < 1.5e6), metas.map((m) => [m.id, m.ok, m.bytes]));

  // the side key opens the screen
  const fab = await p.evaluate(() => { const k = document.getElementById('cd-quiet-fab'); if (!k) return null; const r = k.getBoundingClientRect();
    return { shown: getComputedStyle(k).display !== 'none' && r.width > 0, x: r.left + r.width / 2, y: r.top + r.height / 2, label: k.getAttribute('aria-label') }; });
  check('the side key is shown and named', fab && fab.shown && fab.label === 'Quiet screen', fab);
  await p.mouse.click(fab.x, fab.y);
  const S = () => p.evaluate(() => { const x = cdQuiet.screen.scene(), el = document.getElementById('cd-quiet');
    return { open: x.open, frames: x.frames, birds: x.birds, falling: x.falling, still: x.still, land: x.land && { ready: x.land.ready, fade: x.land.fade },
      day: el && el.getAttribute('data-qsc-day'), night: el && el.getAttribute('data-qsc-night'), place: cdQuiet.screen.place(), err: x.err || null }; });
  const ready = async (ms) => { const t0 = Date.now(); let s; do { await wait(250); s = await S(); } while (!(s.land && s.land.ready && s.land.fade >= 1) && Date.now() - t0 < ms); return s; };
  let s = await ready(25000);
  check('the screen opens at night on Alexandria, its city drawn and come in', s.open && s.place === 'alexandria' && s.night === '1' && s.day === '0' && s.land && s.land.ready, s);
  const f0 = s.frames; await wait(1200); s = await S();
  check('at night the scene is drawn and moving', s.frames > f0 + 5, { before: f0, after: s.frames });
  if (shots) await p.screenshot({ path: path.join(shots, 'q98_night.png') });
  // 4.0: the corner key, a drag, the wheel, the key back to the whole view
  const Q = () => p.evaluate(() => { const el = document.getElementById('cd-quiet'), k = el.querySelector('.qsc-open'), h = el.querySelector('.qsc-home'), c = el.querySelector('.qsc-ctl');
    return { nav: el.getAttribute('data-qsc-nav'), light: el.getAttribute('data-qsc-light'), key: k && k.getAttribute('aria-label'), keyShown: !!(k && k.offsetParent),
      home: !!(h && !h.hidden && getComputedStyle(h).display !== 'none' && h.getBoundingClientRect().width > 0), panel: !!(c && !c.hidden && getComputedStyle(c).display !== 'none' && c.getBoundingClientRect().width > 0), chips: c ? c.querySelectorAll('.qsc-chip').length : 0,
      hint: c && c.querySelector('.qsc-hint') ? c.querySelector('.qsc-hint').textContent : null, open: cdQuiet.isOpen() }; });
  let q = await Q();
  check('the corner key is shown and named (English)', q.keyShown && q.key === 'The view and its light', q);
  await p.mouse.move(760, 330); await p.mouse.down();
  for (let i = 1; i <= 12; i++) { await p.mouse.move(760 - i * 26, 332); await wait(30); }
  await p.mouse.up(); await wait(900); q = await Q();
  check('a drag over the land turns the view', q.nav === '1', q);
  await p.mouse.move(720, 330); for (let i = 0; i < 6; i++) { await p.mouse.wheel(0, -120); await wait(60); }
  await wait(900); q = await Q();
  check('the wheel comes closer, and the key back to the whole view shows', q.nav === '1' && q.home, q);
  await p.evaluate(() => document.querySelector('#cd-quiet .qsc-home').click()); await wait(1500); q = await Q();
  check('the key brings back the whole view', q.nav !== '1' && !q.home, q);
  // the panel at night: four lights; Deep night chosen and kept
  await p.evaluate(() => document.querySelector('#cd-quiet .qsc-open').click()); await wait(700); q = await Q();
  check('the corner key opens its panel: at night four lights (by the hour, moonrise, moonlight, deep night), and its hint', q.panel && q.chips === 4 && /Drag to look around/.test(q.hint || ''), q);
  if (shots) await p.screenshot({ path: path.join(shots, 'q98_panel_night.png') });
  await p.evaluate(() => { const c = [...document.querySelectorAll('#cd-quiet .qsc-ctl .qsc-chip')].find((x) => /Deep night/.test(x.textContent)); c.click(); });
  await wait(900); q = await Q();
  const kept = await p.evaluate(() => { try { return JSON.parse(localStorage.getItem('qsc-ctl-cd-quiet') || 'null'); } catch (e) { return null; } });
  check('Deep night chosen: the scene takes it, and it is kept', q.light === 'deep' && kept && kept.nl === 'deep', { q, kept });
  await p.keyboard.press('Escape'); await wait(600); q = await Q();
  check('Esc closes the panel and leaves the screen open', !q.panel && q.open, q);
  await p.evaluate(() => { const st = JSON.parse(localStorage.getItem('qsc-ctl-cd-quiet') || '{}'); st.nl = 'hour'; localStorage.setItem('qsc-ctl-cd-quiet', JSON.stringify(st)); });
  // a press on the sky at night: a falling star
  await p.mouse.click(1180, 90); await wait(300); s = await S();
  check('at night a press on the sky brings a falling star', s.falling === true, s);

  // the Day theme, followed at once while the screen is open
  await p.evaluate(() => { state.theme = 'day'; applyTheme(); saveState(); });
  await wait(1500); s = await ready(15000);
  check('in the Day theme the screen turns to its own Day look at once (the city in the sun)', s.day === '1' && s.night === '0', s);
  const keys = await p.evaluate(() => { const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
    return [...document.querySelectorAll('#cd-quiet .qsc-key')].filter((k) => k.offsetParent).map((k) => { const cs = getComputedStyle(k); return { t: k.textContent.trim().slice(0, 30), ink: +lum(cs.color).toFixed(3) }; }); });
  check('by day the keys carry dark words (each word\'s ink dark)', keys.length >= 2 && keys.every((k) => k.ink < 0.2), keys);
  if (shots) await p.screenshot({ path: path.join(shots, 'q98_day.png') });
  // a press on the sky by day: the birds
  await p.mouse.click(1180, 90); await wait(300); s = await S();
  const bl = await p.evaluate(() => { const g = document.querySelector('#cd-quiet .qsc-birds'); return g ? { paths: g.querySelectorAll('path').length } : null; });
  check('by day a press on the sky sends a flight of birds, drawn in their own layer', s.birds === true && bl && bl.paths === 5, { s, bl });
  if (shots) { await wait(1500); await p.screenshot({ path: path.join(shots, 'q98_day_birds.png') }); }

  // held still (Minimal motion): a press is still answered, then the scene rests again
  await p.evaluate(() => { document.body.setAttribute('data-motion', 'minimal'); try { cdQuiet.screen.dress(); } catch (e) {} });
  await wait(9000); const r0 = await S(); await wait(1500); const r1 = await S();
  check('with Minimal motion the scene rests', r0.still === true && r1.frames - r0.frames <= 2, { r0, r1 });
  // (the software drawing of the test machine gives only a few frames a second: the scene is counted over two and a half seconds)
  await p.mouse.click(420, 760); await wait(2500); const r2 = await S();
  check('with Minimal motion a press on the water is still answered (the scene moves)', r2.frames - r1.frames >= 5, { before: r1.frames, after: r2.frames });
  await wait(9000); const r3 = await S(); await wait(1500); const r4 = await S();
  check('and then it rests again', r4.frames - r3.frames <= 2, { r3: r3.frames, r4: r4.frames });
  await p.evaluate(() => { document.body.removeAttribute('data-motion'); try { cdQuiet.screen.dress(); } catch (e) {} });

  // the two cities new to Carpe Diem come in by day too
  for (const id of ['isle', 'vale']) {
    await p.evaluate((id) => cdQuiet.screen.choose(id), id); s = await ready(25000);
    check('the city ' + id + ' can be chosen and comes in by day', s.place === id && s.land && s.land.ready && s.day === '1', s);
  }
  await p.evaluate(() => cdQuiet.screen.choose('alexandria')); await ready(15000);
  // the way back
  await p.keyboard.press('Escape'); await wait(800);
  check('Esc closes the screen', !(await p.evaluate(() => cdQuiet.isOpen())));
  // 4.0: the panel in French, by day (six lights and the hour)
  await p.evaluate(() => { state.lang = 'fr'; saveState(); });
  await p.evaluate(() => cdQuiet.open()); await wait(2500);
  await p.evaluate(() => document.querySelector('#cd-quiet .qsc-open').click()); await wait(700); q = await Q();
  check('in French the corner key and the panel speak French (by day: the hour and six lights)', q.key === 'La vue et sa lumière' && q.panel && q.chips === 7 && /Faites glisser/.test(q.hint || ''), q);
  if (shots) await p.screenshot({ path: path.join(shots, 'q98_panel_day_fr.png') });
  await p.keyboard.press('Escape'); await wait(400); await p.keyboard.press('Escape'); await wait(600);
  await p.evaluate(() => { state.lang = 'en'; saveState(); });
  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close(); process.exit(fail ? 1 : 0);
})().catch((e) => { console.log('ERR', String(e).slice(0, 400)); process.exit(1); });
