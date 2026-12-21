// The Forge 665: the Quiet Screen 4.10: 664's checks (below) with the three boats carried with the nine flowers, the Guide naming
// them, and each boat in its place (the Minoan town's ship, Babylon's reed boat, Numenor's white ship) offered in the panel's Water
// part, chosen, kept and drawn on the water by Night and by Day.
// The Forge 664: the Quiet Screen 4.9: version 4.9's blocks (its birds, its falls, the 4.5 things, its clouds and its nine
// flowers), the ten places with the Citadelle among them, the Guide's entry, the side key; by Night and by Day on the Citadelle,
// its own flower (the red hibiscus) drawn on the water, and each of the six choices for the middle of the water (the place's own,
// the lantern, a water lily, a glass float, a paper boat, nothing), kept and shown with its breathing words; the Forge's own last
// words; the panel's Water part (the hibiscus named first) and the Weather choice by Day and by Night; Esc; no page error.
// usage: node t_forge665.js THE_FORGE.html [--shots DIR]
// The test machine has no graphics chip: its browser draws WebGL in software, which the screen refuses (it paints a still scene
// instead, as it should on a real device without one). So that the drawn scene can be tested here, the page's canvases are made
// to accept the software drawing (the flag failIfMajorPerformanceCaveat is dropped), as in t_forge660.js.
const { chromium } = require('playwright');
const path = require('path');
const file = process.argv[2];
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const IDS = ['alexandria', 'thebes', 'babylon', 'tenochtitlan', 'minoan', 'angkor', 'citadelle', 'vale', 'isle', 'city'];
const OBS = ['place', 'lantern', 'none', 'lily', 'float', 'boat'];
const LAST = 'The fire is banked, and your work will keep.';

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
  await wait(9000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} });
  await wait(1500);
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); saveState(); });
  await wait(2000);

  const v = await p.evaluate((ids) => ({ v: window.QuietScreen && QuietScreen.v, rev: window.QuietScreen && QuietScreen.rev, wired: !!window.forgeQuiet,
    data: ['qsc-bird-data', 'qsc-falls-data', 'qsc-ob-data', 'qsc-clouds-data', 'ing-scene-qsc-flowers'].filter((id) => document.getElementById(id)).length,
    flowers: (function () { try { return Object.keys(JSON.parse(document.getElementById('ing-scene-qsc-flowers').textContent)).length; } catch (e) { return 0; } })(),
    names: QuietScreen.words && QuietScreen.words.thHibiscus,
    water: !!(QuietScreen.words && QuietScreen.words.waterL), build: window.CD_BUILD && CD_BUILD.pass,
    guide: (() => { const L = (typeof DEMO_TOUR !== 'undefined' && Array.isArray(DEMO_TOUR)) ? DEMO_TOUR : (window.FORGE_TOUR || []); const c = L.find((x) => x && x.q644); return c ? c.en.b : null; })(),
    land: ids.filter((id) => document.getElementById('forge-quiet-place-' + id)).length, blocks: document.querySelectorAll('[id^="forge-quiet-place-"]').length }), IDS);
  check('the build is 665, the shared screen is version 4.10 (its birds, its falls, the 4.5 things, its clouds, its nine flowers and three boats, named), and the Forge\'s wiring is in place',
    v.build === '665' && v.v === 3 && v.rev === 3 && v.wired && v.data === 5 && v.flowers === 12 && v.names === 'Red hibiscus' && v.water, v);
  check('the ten places travel in the page, the Citadelle among them, and no other', v.land === 10 && v.blocks === 10, v);
  check('the Guide\'s entry says what the screen is now: Babylon first, ten places with the Citadelle, and what floats in the middle',
    /Babylon first, or another of ten/.test(v.guide || '') && /Citadelle/.test(v.guide || '') && /water lily, a glass float, a paper boat, or nothing/.test(v.guide || '') && /each place's own flower or boat/.test(v.guide || '') && /a Minoan ship, Babylon a reed boat and Numenor a white sailing ship/.test(v.guide || '') && /the clouds and the weather/.test(v.guide || '')
    && !/another of nine/.test(v.guide || ''), v.guide);
  const lands = await p.evaluate((ids) => ids.map((id) => { try { const L = JSON.parse(document.getElementById('forge-quiet-place-' + id).textContent);
    return { id, land: /^data:image\/jpeg;base64,/.test(L.land || ''), day: !!L.day, sway: !!L.sway }; } catch (e) { return { id, err: String(e) }; } }), IDS);
  check('every place\'s block can be read and has its land', lands.every((x) => x.land), lands);
  const cit = lands.find((x) => x.id === 'citadelle');
  check('the Citadelle has its night, its own day and its sway in the wind', cit && cit.land && cit.day && cit.sway, cit);
  const fab = await p.evaluate(() => { const k = document.getElementById('forge-quiet-fab'); if (!k) return null; const r = k.getBoundingClientRect();
    return { shown: getComputedStyle(k).display !== 'none' && r.width > 0, x: r.left + r.width / 2, y: r.top + r.height / 2, label: k.getAttribute('aria-label') }; });
  check('the side key is shown and named', fab && fab.shown && fab.label === 'Quiet screen', fab);
  await p.mouse.click(fab.x, fab.y);
  const S = () => p.evaluate(() => { const Q = forgeQuiet.screen, x = Q.scene(), el = Q.el();
    return { open: x.open, frames: x.frames, land: x.land && { ready: x.land.ready, fade: x.land.fade }, ob: el && el.getAttribute('data-qsc-ob'),
      day: el && el.getAttribute('data-qsc-day'), night: el && el.getAttribute('data-qsc-night'), place: Q.place(),
      small: (el && el.querySelector('.qsc-small') || {}).textContent || '', set: Q.settings().obp, err: x.err || null,
      lamp: (function () { const c = el && el.querySelector('canvas.qsc-lamp'); return !!(c && c.getBoundingClientRect().width > 40 && getComputedStyle(c).visibility !== 'hidden'); })() }; });
  const ready = async (ms) => { const t0 = Date.now(); let s; do { await wait(250); s = await S(); } while (!(s.land && s.land.ready && s.land.fade >= 1) && Date.now() - t0 < ms); return s; };
  let s = await ready(25000);
  check('the screen opens at night on Babylon, as before', s.open && s.place === 'babylon' && s.night === '1' && s.land && s.land.ready, s);
  await p.evaluate(() => forgeQuiet.screen.choose('citadelle')); s = await ready(25000);
  check('the Citadelle can be chosen and comes in by night', s.place === 'citadelle' && s.land && s.land.ready && s.night === '1', s);

  const W = await p.evaluate(() => QuietScreen.words);
  for (const look of ['night', 'day']) {
    if (look === 'day') { await p.evaluate(() => { state.theme = 'day'; applyTheme(); saveState(); }); await wait(1500); s = await ready(15000);
      check('in the Day theme the Citadelle turns to its own Day look at once', s.day === '1' && s.night === '0' && s.place === 'citadelle', s); }
    for (const ob of OBS) {
      await p.evaluate((ob) => forgeQuiet.screen.set('obp', ob), ob); await wait(1800); s = await S();
      if (ob === 'place') check(look + ': the Citadelle\'s own flower, the red hibiscus, is drawn on the water', s.lamp && s.ob === 'place', s);
      const want = ob === 'lantern' ? W.breathe : W.breatheNone;
      check(look + ', ' + ob + ': the choice is kept and shown, and the breathing words follow it',
        s.set === ob && (s.ob === ob || (ob === 'lantern' && !s.ob)) && (s.small.indexOf(want.slice(0, 30)) >= 0 || s.small.indexOf(W.stay) >= 0), s);
      if (shots) await p.screenshot({ path: path.join(shots, 'f665_' + ob + '_' + look + '.png') });
    }
  }
  const kept = await p.evaluate(() => { try { return JSON.parse(localStorage.getItem('qsc-ctl-forge-quiet') || 'null'); } catch (e) { return null; } });
  check('the last choice is kept with the others', kept && kept.obp === 'boat', kept);
  check('the ring\'s breathing words end with the Forge\'s own last words, as the lantern\'s do',
    W.breatheNone.endsWith(' ' + LAST) && W.breathe.endsWith(' ' + LAST) && W.stay === LAST, { none: W.breatheNone, lantern: W.breathe });
  await p.evaluate(() => forgeQuiet.screen.set('obp', 'none')); await wait(1200); s = await S();
  check('with nothing in the middle, the small line shows the ring\'s words and the Forge\'s last words', /Breathe out as a ring spreads over the water/.test(s.small) && s.small.indexOf(LAST) >= 0, s.small);
  // the panel's Water part, by Day
  const P = () => p.evaluate(() => { const el = forgeQuiet.screen.el(), c = el && el.querySelector('.qsc-ctl'); const t = c ? c.textContent : '';
    return { shown: !!(c && !c.hidden && c.getBoundingClientRect().width > 0), text: t }; });
  await p.evaluate(() => forgeQuiet.screen.el().querySelector('.qsc-open').click()); await wait(800);
  let q = await P();
  check('the panel has its Water part, the hibiscus first and the five other choices, and the Weather choice', q.shown && ['Water', 'In the middle', 'Red hibiscus', 'Lantern', 'Water lily', 'Glass float', 'Paper boat', 'Nothing', 'Weather', 'Showers'].every((w) => q.text.indexOf(w) >= 0), q.text.slice(0, 400));
  if (shots) await p.screenshot({ path: path.join(shots, 'f665_panel_day.png') });
  await p.keyboard.press('Escape'); await wait(400);
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); saveState(); }); await wait(1500);
  q = await P();
  if (!q.shown) { await p.evaluate(() => forgeQuiet.screen.el().querySelector('.qsc-open').click()); await wait(800); q = await P(); }
  check('by Night the panel keeps its Water part', q.shown && ['Water', 'Water lily', 'Nothing'].every((w) => q.text.indexOf(w) >= 0), q.text.slice(0, 200));
  if (shots) await p.screenshot({ path: path.join(shots, 'f665_panel_night.png') });
  await p.keyboard.press('Escape'); await wait(400); await p.keyboard.press('Escape'); await wait(800);
  const closed = await p.evaluate(() => !forgeQuiet.isOpen());
  check('Esc brings the Forge back', closed);
  // the boats, each in its place: offered in the panel's Water part after the place's flowers, chosen, kept and drawn
  for (const look of ['night', 'day']) {
    await p.evaluate((look) => { state.theme = look; applyTheme(); saveState(); }, look); await wait(800);
    for (const [pid, idx, want] of [['minoan', 1, ['Madonna lily', 'Minoan ship']], ['babylon', 2, ['Pomegranate blossom', 'White water lily', 'Reed boat']], ['isle', 0, ['White sailing ship']]]) {
      await p.evaluate(() => { if (!forgeQuiet.isOpen()) forgeQuiet.open(); }); await wait(1200);
      await p.evaluate((pid) => { forgeQuiet.screen.set('obp', 'place'); forgeQuiet.screen.choose(pid); }, pid); s = await ready(25000);
      await p.evaluate(() => forgeQuiet.screen.el().querySelector('.qsc-open').click()); await wait(900);
      const keys = await p.evaluate(() => [...forgeQuiet.screen.el().querySelectorAll('.qsc-obgrid .qsc-key')].map((x) => x.textContent));
      check(look + ', ' + pid + ': the Water part offers ' + want.join(', '), JSON.stringify(keys.slice(0, want.length)) === JSON.stringify(want), keys);
      await p.evaluate((name) => { const k = [...forgeQuiet.screen.el().querySelectorAll('.qsc-obgrid .qsc-key')].find((x) => x.textContent === name); if (k) k.click(); }, want[idx]);
      await wait(600); await p.keyboard.press('Escape'); await wait(3500);
      s = await S();
      const kept = await p.evaluate((pid) => (forgeQuiet.screen.settings().obx || {})[pid], pid);
      check(look + ', ' + pid + ': ' + want[idx] + ' chosen, kept and drawn on the water', s.place === pid && s.ob === 'place' && s.lamp && (kept | 0) === idx, { s, kept });
      if (shots) await p.screenshot({ path: path.join(shots, 'f665_' + pid + '_' + look + '.png') });
    }
  }
  await p.evaluate(() => { forgeQuiet.screen.set('obp', 'place'); });
  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close(); process.exit(fail ? 1 : 0);
})().catch((e) => { console.log('ERR', String(e).slice(0, 400)); process.exit(1); });
