// The Forge 660: the Quiet Screen 3.5: its own Day look, every press answered (also while motion is held still), the birds by
// day and the falling star at night, the nine cities (Babylon first), the Guide's entry, and the Forge's wiring as before.
// usage: node t_forge660.js THE_FORGE.html [--shots DIR]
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
  await wait(9000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} });
  await wait(1500);
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); saveState(); });
  await wait(2000);

  const v = await p.evaluate((ids) => ({ v: window.QuietScreen && QuietScreen.v, rev: window.QuietScreen && QuietScreen.rev, wired: !!window.forgeQuiet,
    build: window.CD_BUILD && CD_BUILD.pass,
    guide: (() => { const L = (typeof DEMO_TOUR !== 'undefined' && Array.isArray(DEMO_TOUR)) ? DEMO_TOUR : (window.FORGE_TOUR || []); const c = L.find((x) => x && x.q644); return c ? c.en.b : null; })(), land: ids.filter((id) => document.getElementById('forge-quiet-place-' + id)).length,
    blocks: document.querySelectorAll('[id^="forge-quiet-place-"]').length }), IDS);
  check('the build is 660, the shared screen is version 3 revision 3 (3.5), and the Forge\'s wiring is in place', v.build === '660' && v.v === 3 && v.rev === 3 && v.wired, v);
  check('the Guide\'s entry says what the screen is now: Babylon first, nine cities, the Day look, every press answered',
    /Babylon first/.test(v.guide || '') && /nine/.test(v.guide || '') && /Day theme/.test(v.guide || '') && /birds/.test(v.guide || '') && /held still/.test(v.guide || ''), v.guide);
  check('the nine cities travel in the page, and no other', v.land === 9 && v.blocks === 9, v);
  const metas = await p.evaluate((ids) => ids.map((id) => { try { const n = document.getElementById('forge-quiet-place-' + id), L = JSON.parse(n.textContent);
    return { id, ok: /^data:image\/jpeg;base64,/.test(L.land) && /^data:image\/jpeg;base64,/.test(L.lights) && /^data:image\/png;base64,/.test(L.mask) && /^data:image\/jpeg;base64,/.test(L.glow)
      && !!(L.meta.az && L.meta.el && L.meta.size), bytes: n.textContent.length, json: n.type }; } catch (e) { return { id, err: String(e) }; } }), IDS);
  check('each city: four pictures and their measures, in a block that is not run, none over 1.5 MB', metas.every((m) => m.ok && m.json === 'application/json' && m.bytes < 1.5e6), metas.map((m) => [m.id, m.ok, m.bytes]));

  // the side key opens the screen
  const fab = await p.evaluate(() => { const k = document.getElementById('forge-quiet-fab'); if (!k) return null; const r = k.getBoundingClientRect();
    return { shown: getComputedStyle(k).display !== 'none' && r.width > 0, x: r.left + r.width / 2, y: r.top + r.height / 2, label: k.getAttribute('aria-label') }; });
  check('the side key is shown', fab && fab.shown, fab);
  await p.mouse.click(fab.x, fab.y);
  const S = () => p.evaluate(() => { const x = forgeQuiet.screen.scene(), el = document.getElementById('forge-quiet');
    return { open: x.open, frames: x.frames, birds: x.birds, falling: x.falling, still: x.still, land: x.land && { ready: x.land.ready, fade: x.land.fade },
      day: el && el.getAttribute('data-qsc-day'), night: el && el.getAttribute('data-qsc-night'), place: forgeQuiet.screen.place(), err: x.err || null }; });
  const ready = async (ms) => { const t0 = Date.now(); let s; do { await wait(250); s = await S(); } while (!(s.land && s.land.ready && s.land.fade >= 1) && Date.now() - t0 < ms); return s; };
  let s = await ready(25000);
  check('the screen opens at night on Babylon, its city drawn and come in', s.open && s.place === 'babylon' && s.night === '1' && s.day === '0' && s.land && s.land.ready, s);
  const f0 = s.frames; await wait(1200); s = await S();
  check('at night the scene is drawn and moving', s.frames > f0 + 5, { before: f0, after: s.frames });
  if (shots) await p.screenshot({ path: path.join(shots, 'f660_night.png') });
  // a press on the sky at night: a falling star
  await p.mouse.click(1180, 90); await wait(300); s = await S();
  check('at night a press on the sky brings a falling star', s.falling === true, s);

  // the Day theme, followed at once while the screen is open
  await p.evaluate(() => { state.theme = 'day'; applyTheme(); saveState(); });
  await wait(1500); s = await ready(15000);
  check('in the Day theme the screen turns to its own Day look at once (the city in the sun)', s.day === '1' && s.night === '0', s);
  const keys = await p.evaluate(() => { const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
    return [...document.querySelectorAll('#forge-quiet .qsc-key')].filter((k) => k.offsetParent).map((k) => { const cs = getComputedStyle(k); return { t: k.textContent.trim().slice(0, 30), ink: +lum(cs.color).toFixed(3) }; }); });
  check('by day the keys carry dark words (each word\'s ink dark)', keys.length >= 2 && keys.every((k) => k.ink < 0.2), keys);
  if (shots) await p.screenshot({ path: path.join(shots, 'f660_day.png') });
  // a press on the sky by day: the birds
  await p.mouse.click(1180, 90); await wait(300); s = await S();
  const bl = await p.evaluate(() => { const g = document.querySelector('#forge-quiet .qsc-birds'); return g ? { paths: g.querySelectorAll('path').length } : null; });
  check('by day a press on the sky sends a flight of birds, drawn in their own layer', s.birds === true && bl && bl.paths === 5, { s, bl });
  if (shots) { await wait(1500); await p.screenshot({ path: path.join(shots, 'f660_day_birds.png') }); }

  // held still (Minimal motion): a press is still answered, then the scene rests again
  await p.evaluate(() => { document.body.setAttribute('data-motion', 'minimal'); try { forgeQuiet.screen.dress(); } catch (e) {} });
  await wait(9000); const r0 = await S(); await wait(1500); const r1 = await S();
  check('with Minimal motion the scene rests', r0.still === true && r1.frames - r0.frames <= 2, { r0, r1 });
  // (the software drawing of the test machine gives only a few frames a second: the scene is counted over two and a half seconds)
  await p.mouse.click(420, 760); await wait(2500); const r2 = await S();
  check('with Minimal motion a press on the water is still answered (the scene moves)', r2.frames - r1.frames >= 5, { before: r1.frames, after: r2.frames });
  await wait(9000); const r3 = await S(); await wait(1500); const r4 = await S();
  check('and then it rests again', r4.frames - r3.frames <= 2, { r3: r3.frames, r4: r4.frames });
  await p.evaluate(() => { document.body.removeAttribute('data-motion'); try { forgeQuiet.screen.dress(); } catch (e) {} });

  // the two cities new to Carpe Diem come in by day too
  for (const id of ['isle', 'vale']) {
    await p.evaluate((id) => forgeQuiet.screen.choose(id), id); s = await ready(25000);
    check('the city ' + id + ' can be chosen and comes in by day', s.place === id && s.land && s.land.ready && s.day === '1', s);
  }
  await p.evaluate(() => forgeQuiet.screen.choose('babylon')); await ready(15000);
  // the way back
  await p.keyboard.press('Escape'); await wait(800);
  check('Esc closes the screen', !(await p.evaluate(() => forgeQuiet.isOpen())));
  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close(); process.exit(fail ? 1 : 0);
})().catch((e) => { console.log('ERR', String(e).slice(0, 400)); process.exit(1); });
