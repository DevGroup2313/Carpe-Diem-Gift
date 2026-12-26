// node t_quiet671.js PAGE [--shots DIR]
// Pass 671: the Quiet Screen 5.0 in the Forge (English only). The owner's words (26 December 2026): "The waterfalls are all still weirdly placed and
// also look really fake." Of the previews: "Release all four".
// - the build is 671; the screen's blocks (its birds, the 4.5 things, its clouds, its moon, its nine flowers and three boats); the old
//   film of the falls gone; the places' blocks: the ten cities and the lake, no other;
// - the elven valley and Velaris carry their filmed falls (cut), their Day pictures and their still pictures;
// - the four quiet scenes, in the Forge's English, each chosen (a place the list did not hold could not be chosen);
// - the side key opens the screen on Babylon, the Forge's own place, as before; each of the six places chosen by Night and by Day: its land drawn, its
//   breathing words said for a scene, no page error.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const file = process.argv[2];
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
if (shots) fs.mkdirSync(shots, { recursive: true });
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const CITIES = ['alexandria', 'thebes', 'babylon', 'tenochtitlan', 'minoan', 'angkor', 'citadelle', 'vale', 'isle', 'city'];
const SCENES = ['moonlake', 'mistlake', 'dusklake', 'lanternlake'];
const NAMES = { en: ['Moonlit lake', 'Moon in mist', 'Dusk', 'Lantern'], fr: ['Lac au clair de lune', 'Lune dans la brume', 'Crépuscule', 'Lanterne'] };
const HEAD = { en: 'Quiet scenes', fr: 'Scènes calmes' };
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
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await wait(1500);
  await p.evaluate(() => { state.theme = 'night'; state.lang = 'en'; applyTheme(); saveState(); });
  await wait(2000);
  const v = await p.evaluate(() => { const blk = (id) => { try { return JSON.parse(document.getElementById('forge-quiet-place-' + id).textContent); } catch (e) { return null; } };
    const va = blk('vale'), ci = blk('city'), la = blk('lake');
    return { build: window.CD_BUILD && CD_BUILD.pass, wired: !!window.forgeQuiet,
      data: ['qsc-bird-data', 'qsc-ob-data', 'qsc-clouds-data', 'qsc-moon-data', 'ing-scene-qsc-flowers'].filter((id) => document.getElementById(id)).length,
      film: !!document.getElementById('qsc-falls-data'),
      flowers: (function () { try { return Object.keys(JSON.parse(document.getElementById('ing-scene-qsc-flowers').textContent)).length; } catch (e) { return 0; } })(),
      blocks: [...document.querySelectorAll('[id^="forge-quiet-place-"]')].map((e) => e.id.replace('forge-quiet-place-', '')),
      vale: va && { cut: /^data:image\/webp/.test(va.cut || ''), day: !!va.day, still: !!va.still }, city: ci && { cut: /^data:image\/webp/.test(ci.cut || ''), day: !!ci.day, still: !!ci.still },
      lake: la && { land: !!la.land, day: !!la.day }, words: { scenes: QuietScreen.words.scenes, placeS: QuietScreen.words.placeS, placesS: QuietScreen.words.placesS } }; });
  check('the build is 671, the screen carries its birds, its things, its clouds, its moon and its twelve flowers and boats, the Forge\'s wiring in place',
    v.build === '671' && v.wired && v.data === 5 && v.flowers === 12, v);
  check('the film of the falls carried since 4.4 is gone', !v.film, v.film);
  check('the places\' blocks are the ten cities and the lake, no other', JSON.stringify(v.blocks.slice().sort()) === JSON.stringify(CITIES.concat(['lake']).sort()), v.blocks);
  check('the elven valley carries its filmed falls, its Day and its still pictures', v.vale && v.vale.cut && v.vale.day && v.vale.still, v.vale);
  check('Velaris carries its filmed fall, its Day and its still pictures', v.city && v.city.cut && v.city.day && v.city.still, v.city);
  check('the lake of the four scenes, by Night and by Day', v.lake && v.lake.land && v.lake.day, v.lake);
  for (const L of ['en']) {   // the Forge speaks English
    const r = await p.evaluate((L) => { state.lang = L; saveState(); try { applyLang && applyLang(); } catch (e) {} const pl = window.forgeQuietPlaces ? forgeQuietPlaces() : null;
      return { pl: pl && pl.map((x) => x.id), names: pl && pl.slice(-4).map((x) => x.name), w: forgeQuiet.screen.words ? { scenes: forgeQuiet.screen.words.scenes, placeS: forgeQuiet.screen.words.placeS, placesS: forgeQuiet.screen.words.placesS } : null }; }, L);
    if (r.pl) check(L + ': fourteen places, the four quiet scenes last', JSON.stringify(r.pl) === JSON.stringify(CITIES.concat(SCENES)), r.pl);
    if (r.names) check(L + ': the scenes are named ' + (r.names || []).join(', '), JSON.stringify(r.names) === JSON.stringify(NAMES[L]), r.names);
  }
  await p.evaluate(() => { state.lang = 'en'; saveState(); });
  const fab = await p.evaluate(() => { const k = document.getElementById('forge-quiet-fab'); if (!k) return null; const r = k.getBoundingClientRect();
    return { shown: getComputedStyle(k).display !== 'none' && r.width > 0, x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
  check('the side key is shown', fab && fab.shown, fab);
  await p.mouse.click(fab.x, fab.y);
  const S = () => p.evaluate(() => { const x = forgeQuiet.screen.scene(), el = document.getElementById('forge-quiet');
    return { open: x.open, land: x.land && { ready: x.land.ready, fade: x.land.fade }, day: el && el.getAttribute('data-qsc-day'), night: el && el.getAttribute('data-qsc-night'),
      place: forgeQuiet.screen.place(), small: ((el && el.querySelector('.qsc-small')) || {}).textContent || '', words: forgeQuiet.screen.words ? forgeQuiet.screen.words.scenes : null, err: x.err || null }; });
  const ready = async (id, ms) => { const t0 = Date.now(); let s; do { await wait(250); s = await S(); } while (!(s.place === id && s.land && s.land.ready && s.land.fade >= 1) && Date.now() - t0 < ms); return s; };
  let s = await ready('babylon', 25000);
  check('the screen opens at night on Babylon, the Forge\'s own place, as before', s.open && s.place === 'babylon' && s.night === '1' && s.land && s.land.ready, s);
  for (const look of ['night', 'day']) {
    if (look === 'day') { await p.evaluate(() => { state.theme = 'day'; applyTheme(); saveState(); }); await wait(1500); }
    for (const id of ['vale', 'city'].concat(SCENES)) {
      const before = errs.length;
      await p.evaluate((id) => forgeQuiet.screen.choose(id), id); s = await ready(id, 25000); await wait(1200); s = await S();
      check(look + ', ' + id + ': chosen, its land drawn' + (look === 'day' ? ' in its Day look' : ''), s.place === id && s.land && s.land.ready && (look === 'day' ? s.day === '1' : s.night === '1'), s);
      if (SCENES.indexOf(id) >= 0) check(look + ', ' + id + ': its breathing words are said (' + s.small.slice(0, 80) + ')', s.small.length > 20, s.small);
      check(look + ', ' + id + ': no page error', errs.length === before, errs.slice(before));
      if (shots) await p.screenshot({ path: path.join(shots, 'q671_' + look + '_' + id + '.png') });
    }
  }
  check('no page error at all', errs.length === 0, errs);
  await b.close();
  console.log((fail ? 'FAILED ' : 'PASSED ') + pass + '/' + (pass + fail));
  process.exit(fail ? 1 : 0);
})();
