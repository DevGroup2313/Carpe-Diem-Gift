// Pass 1102: the Quiet Screen 4.10 in Carpe Diem: 1101's checks (below) with the three boats carried with the nine flowers, and
// each boat in its place (the Minoan town's ship, Babylon's reed boat, Numenor's white ship) offered in the panel, chosen, kept and
// drawn on the water by Night and by Day.
// Pass 1101: the Quiet Screen 4.9 in Carpe Diem: version 4.9's blocks (its birds, its falls, the 4.5 things, its clouds and its
// nine flowers), the ten cities with the Citadelle among them, the side key opening on Alexandria as before; on the Citadelle, by
// Night and by Day, its own flower (the red hibiscus) drawn on the water and named first in the panel, then each of the five other
// choices for the middle of the water, kept and shown, with the breathing words that go with it; the panel's Water part and the
// Weather choice in English and in French; no page error.
// usage: node t_quiet102.js PAGE [--shots DIR]
// The test machine has no graphics chip: its browser draws WebGL in software, which the screen refuses (it paints a still scene
// instead, as it should on a real device without one). So that the drawn scene can be tested here, the page's canvases are made
// to accept the software drawing (the flag failIfMajorPerformanceCaveat is dropped), as in t_quiet98.js.
const { chromium } = require('playwright');
const path = require('path');
const file = process.argv[2];
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const IDS = ['alexandria', 'thebes', 'babylon', 'tenochtitlan', 'minoan', 'angkor', 'citadelle', 'vale', 'isle', 'city'];
const OBS = ['place', 'lantern', 'none', 'lily', 'float', 'boat'];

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
  await p.evaluate(() => { state.theme = 'night'; state.lang = 'en'; applyTheme(); saveState(); });
  await wait(2000);

  const v = await p.evaluate((ids) => ({ v: window.QuietScreen && QuietScreen.v, rev: window.QuietScreen && QuietScreen.rev, wired: !!window.cdQuiet,
    data: ['qsc-bird-data', 'qsc-falls-data', 'qsc-ob-data', 'qsc-clouds-data', 'ing-scene-qsc-flowers'].filter((id) => document.getElementById(id)).length,
    flowers: (function () { try { return Object.keys(JSON.parse(document.getElementById('ing-scene-qsc-flowers').textContent)).length; } catch (e) { return 0; } })(),
    water: !!(QuietScreen.words && QuietScreen.words.waterL), build: window.CD_BUILD && CD_BUILD.pass,
    land: ids.filter((id) => document.getElementById('cd-quiet-place-' + id)).length, blocks: document.querySelectorAll('[id^="cd-quiet-place-"]').length }), IDS);
  check('the build is 1102, the shared screen is version 4.10 (its birds, its falls, the 4.5 things, its clouds, its nine flowers and three boats), and Carpe Diem\'s wiring is in place',
    v.build === '1102' && v.v === 3 && v.rev === 3 && v.wired && v.data === 5 && v.flowers === 12 && v.water, v);
  check('the ten cities travel in the page, the Citadelle among them, and no other', v.land === 10 && v.blocks === 10, v);
  const cit = await p.evaluate(() => { try { const L = JSON.parse(document.getElementById('cd-quiet-place-citadelle').textContent);
    return { day: /^data:image\/jpeg;base64,/.test(L.day || ''), sway: /^data:image\/png;base64,/.test(L.sway || ''), land: /^data:image\/jpeg;base64,/.test(L.land) }; } catch (e) { return { err: String(e) }; } });
  check('the Citadelle has its night, its own day and its sway in the wind', cit.land && cit.day && cit.sway, cit);
  const order = await p.evaluate(() => cdQuiet.screen && QuietScreen && (window.cdQuietPlaces ? cdQuietPlaces() : null));
  // the side key opens the screen, on Alexandria as before
  const fab = await p.evaluate(() => { const k = document.getElementById('cd-quiet-fab'); if (!k) return null; const r = k.getBoundingClientRect();
    return { shown: getComputedStyle(k).display !== 'none' && r.width > 0, x: r.left + r.width / 2, y: r.top + r.height / 2, label: k.getAttribute('aria-label') }; });
  check('the side key is shown and named', fab && fab.shown && fab.label === 'Quiet screen', fab);
  await p.mouse.click(fab.x, fab.y);
  const S = () => p.evaluate(() => { const x = cdQuiet.screen.scene(), el = document.getElementById('cd-quiet');
    return { open: x.open, frames: x.frames, land: x.land && { ready: x.land.ready, fade: x.land.fade }, ob: el && el.getAttribute('data-qsc-ob'),
      day: el && el.getAttribute('data-qsc-day'), night: el && el.getAttribute('data-qsc-night'), place: cdQuiet.screen.place(),
      small: (el && el.querySelector('.qsc-small') || {}).textContent || '', set: cdQuiet.screen.settings().obp, err: x.err || null,
      lamp: (function () { const c = el && el.querySelector('canvas.qsc-lamp'); return !!(c && c.getBoundingClientRect().width > 40 && getComputedStyle(c).visibility !== 'hidden'); })() }; });
  const ready = async (ms) => { const t0 = Date.now(); let s; do { await wait(250); s = await S(); } while (!(s.land && s.land.ready && s.land.fade >= 1) && Date.now() - t0 < ms); return s; };
  let s = await ready(25000);
  check('the screen opens at night on Alexandria, as before', s.open && s.place === 'alexandria' && s.night === '1' && s.land && s.land.ready, s);
  await p.evaluate(() => cdQuiet.screen.choose('citadelle')); s = await ready(25000);
  check('the Citadelle can be chosen and comes in by night', s.place === 'citadelle' && s.land && s.land.ready && s.night === '1', s);

  const W = await p.evaluate(() => QuietScreen.words);
  for (const look of ['night', 'day']) {
    if (look === 'day') { await p.evaluate(() => { state.theme = 'day'; applyTheme(); saveState(); }); await wait(1500); s = await ready(15000);
      check('in the Day theme the Citadelle turns to its own Day look at once', s.day === '1' && s.night === '0' && s.place === 'citadelle', s); }
    for (const ob of OBS) {
      await p.evaluate((ob) => cdQuiet.screen.set('obp', ob), ob); await wait(1800); s = await S();
      if (ob === 'place') check(look + ': the Citadelle\'s own flower, the red hibiscus, is drawn on the water', s.lamp && s.ob === 'place', s);
      const want = ob === 'lantern' ? W.breathe : W.breatheNone;
      check(look + ', ' + ob + ': the choice is kept and shown, and the breathing words follow it',
        s.set === ob && (s.ob === ob || (ob === 'lantern' && !s.ob)) && (s.small.indexOf(want.slice(0, 30)) >= 0 || s.small.indexOf(W.stay) >= 0), s);
      if (shots) await p.screenshot({ path: path.join(shots, 'q101_' + ob + '_' + look + '.png') });
    }
  }
  const kept = await p.evaluate(() => { try { return JSON.parse(localStorage.getItem('qsc-ctl-cd-quiet') || 'null'); } catch (e) { return null; } });
  check('the last choice is kept with the others', kept && kept.obp === 'boat', kept);
  check('the ring\'s breathing words end with Carpe Diem\'s own last words', /The day will wait for you\.$/.test(W.breatheNone), W.breatheNone);
  // the panel's Water part in English, then in French
  const P = () => p.evaluate(() => { const c = document.querySelector('#cd-quiet .qsc-ctl'); const t = c ? c.textContent : '';
    return { shown: !!(c && !c.hidden && c.getBoundingClientRect().width > 0), text: t }; });
  await p.evaluate(() => document.querySelector('#cd-quiet .qsc-open').click()); await wait(800);
  let q = await P();
  check('the panel has its Water part, the Citadelle\'s own flower first and the five other choices, and the Weather choice, in English', q.shown && ['Water', 'In the middle', 'Red hibiscus', 'Lantern', 'Water lily', 'Glass float', 'Paper boat', 'Nothing', 'Weather', 'Showers'].every((w) => q.text.indexOf(w) >= 0), q.text.slice(0, 400));
  if (shots) await p.screenshot({ path: path.join(shots, 'q101_panel_day.png') });
  await p.keyboard.press('Escape'); await wait(400); await p.keyboard.press('Escape'); await wait(600);
  await p.evaluate(() => { state.lang = 'fr'; state.theme = 'night'; applyTheme(); saveState(); });
  await p.evaluate(() => cdQuiet.open()); await wait(2500);
  await p.evaluate(() => document.querySelector('#cd-quiet .qsc-open').click()); await wait(800);
  q = await P();
  check('in French the Water part and the Weather choice speak French', q.shown && ['Eau', 'Au milieu', 'Hibiscus rouge', 'Lanterne', 'Nénuphar', 'Flotteur en verre', 'Bateau en papier', 'Rien', 'Temps', 'Averses'].every((w) => q.text.indexOf(w) >= 0), q.text.slice(0, 400));
  if (shots) await p.screenshot({ path: path.join(shots, 'q101_panel_night_fr.png') });
  await p.keyboard.press('Escape'); await wait(400);
  s = await S();
  check('in French the ring\'s breathing words are French and end with Carpe Diem\'s own', /Expirez quand un anneau/.test(s.small) && /La journée vous attendra\.$/.test(s.small), s.small);
  await p.keyboard.press('Escape'); await wait(600);
  await p.evaluate(() => { state.lang = 'en'; saveState(); });
  // the boats, each in its place: offered in the panel's Water part after the place's flowers, chosen, kept and drawn
  for (const look of ['night', 'day']) {
    await p.evaluate((look) => { state.theme = look; state.lang = 'en'; applyTheme(); saveState(); }, look); await wait(800);
    for (const [pid, idx, want] of [['minoan', 1, ['Madonna lily', 'Minoan ship']], ['babylon', 2, ['Pomegranate blossom', 'White water lily', 'Reed boat']], ['isle', 0, ['White sailing ship']]]) {
      await p.evaluate(() => { if (!cdQuiet.screen.scene().open) cdQuiet.open(); }); await wait(1200);
      await p.evaluate((pid) => { cdQuiet.screen.set('obp', 'place'); cdQuiet.screen.choose(pid); }, pid); s = await ready(25000);
      await p.evaluate(() => document.querySelector('#cd-quiet .qsc-open').click()); await wait(900);
      const keys = await p.evaluate(() => [...document.querySelectorAll('#cd-quiet .qsc-obgrid .qsc-key')].map((x) => x.textContent));
      check(look + ', ' + pid + ': the Water part offers ' + want.join(', '), JSON.stringify(keys.slice(0, want.length)) === JSON.stringify(want), keys);
      await p.evaluate((name) => { const k = [...document.querySelectorAll('#cd-quiet .qsc-obgrid .qsc-key')].find((x) => x.textContent === name); if (k) k.click(); }, want[idx]);
      await wait(600); await p.keyboard.press('Escape'); await wait(3500);
      s = await S();
      const kept = await p.evaluate((pid) => (cdQuiet.screen.settings().obx || {})[pid], pid);
      check(look + ', ' + pid + ': ' + want[idx] + ' chosen, kept and drawn on the water', s.place === pid && s.ob === 'place' && s.lamp && (kept | 0) === idx, { s, kept });
      if (shots) await p.screenshot({ path: path.join(shots, 'q102_' + pid + '_' + look + '.png') });
    }
  }
  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close(); process.exit(fail ? 1 : 0);
})().catch((e) => { console.log('ERR', String(e).slice(0, 400)); process.exit(1); });
