// The Forge 659: the Quiet Screen, version 3.1: the scene drawn by the graphics chip, the elven night in the Forge's colours, the
// seven cities for the far shore (Babylon first, the others from the place key, the choice kept), the Forge's own words, the
// sound key, the Guide's entry, and everything the wiring (pass 644) did before.
// usage: node t_forge659.js THE_FORGE.html [--expect-bug] [--no-gl] [--shots DIR]
// With --expect-bug (on the 658 page) it checks the old state: version 2, no landscape, the leaf named in the Guide's entry.
// The test machine has no graphics chip: its browser draws WebGL in software, which the screen refuses (it paints a still
// scene instead). So that the drawn scene can be tested here, the page's canvases are made to accept the software drawing
// (the flag failIfMajorPerformanceCaveat is dropped); --no-gl leaves it.
const { chromium } = require('playwright');
const path = require('path');
const file = process.argv[2];
const expectBug = process.argv.includes('--expect-bug');
const noGl = process.argv.includes('--no-gl');
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const DOVE = '\u{1F54A}';
const IDS = ['alexandria', 'thebes', 'babylon', 'tenochtitlan', 'minoan', 'angkor', 'city'];

(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  if (!noGl) await ctx.addInitScript(() => {
    const gc = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (k, o) { if (/webgl/.test(k) && o) { o = Object.assign({}, o); delete o.failIfMajorPerformanceCaveat; } return gc.call(this, k, o); };
  });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await p.waitForTimeout(9000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} });
  await p.waitForTimeout(1500);
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); saveState(); });
  await p.waitForTimeout(2000);

  const v = await p.evaluate(() => ({ build: window.CD_BUILD && CD_BUILD.pass, v: window.QuietScreen && QuietScreen.v, rev: window.QuietScreen && QuietScreen.rev, wired: !!window.forgeQuiet,
    land: !!document.getElementById('forge-quiet-land') || !!document.querySelector('[id^="forge-quiet-place-"]'),
    guide: (() => { const L = (typeof DEMO_TOUR !== 'undefined' && Array.isArray(DEMO_TOUR)) ? DEMO_TOUR : (window.FORGE_TOUR || []); const c = L.find((x) => x && x.q644); return c ? c.en.b : null; })() }));
  if (expectBug) {
    check('the old screen: version 2 of the shared module, wired, build 658', v.v === 2 && v.wired && v.build === '658', v);
    check('the old screen: no landscape; the Guide\'s entry names the leaf', !v.land && /the leaf/.test(v.guide || ''), v);
    check('no page error', errs.length === 0, errs);
    console.log(pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
  }
  check('build 659; the shared module is version 3.1, and the Forge\'s wiring is in place', v.build === '659' && v.v === 3 && v.rev === 1 && v.wired, v);
  check('the Guide\'s entry names the dove and says what the screen is now: the lantern, Babylon first, seven cities, each imagined',
    /the dove/.test(v.guide || '') && /lantern/.test(v.guide || '') && /Babylon/.test(v.guide || '') && /seven/.test(v.guide || '') && /imagined/.test(v.guide || '') && !/the leaf/.test(v.guide || ''), v.guide);
  const metas = await p.evaluate((ids) => ids.map((id) => { try { const n = document.getElementById('forge-quiet-place-' + id), L = JSON.parse(n.textContent);
    return { id, ok: /^data:image\/jpeg;base64,/.test(L.land) && /^data:image\/jpeg;base64,/.test(L.lights) && /^data:image\/png;base64,/.test(L.mask) && /^data:image\/jpeg;base64,/.test(L.glow)
      && !!(L.meta.az && L.meta.el && L.meta.size), bytes: n.textContent.length, json: n.type }; } catch (e) { return { id, err: String(e) }; } }), IDS);
  check('each of the seven cities travels in the page: four pictures and their measures, in a block that is not run', metas.every((m) => m.ok && m.json === 'application/json'), metas);
  check('each city\'s block is not heavy (under 1.5 MB), and all seven under 4.5 MB', metas.every((m) => m.bytes > 100000 && m.bytes < 1.5e6) && metas.reduce((a, m) => a + m.bytes, 0) < 4.5e6, metas.map((m) => m.bytes));
  const old = await p.evaluate(() => !!document.getElementById('forge-quiet-land'));
  check('no landscape block of the old kind (one city only)', !old, old);

  const fab = await p.evaluate(() => { const k = document.getElementById('forge-quiet-fab'); if (!k) return null; const r = k.getBoundingClientRect();
    return { g: k.textContent, shown: getComputedStyle(k).display !== 'none' && r.width > 0, x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
  check('the side key shows the dove', fab && fab.shown && fab.g.indexOf(DOVE) >= 0, fab);
  await p.mouse.click(fab.x, fab.y);
  await p.waitForTimeout(600);
  const o = await p.evaluate(() => { const el = document.getElementById('forge-quiet'); if (!el) return null;
    const t = (id) => { const n = document.getElementById(id); return n ? n.textContent : null; };
    return { open: forgeQuiet.isOpen(), v: el.getAttribute('data-qsc-v'), world: el.getAttribute('data-qsc-world'), night: el.getAttribute('data-qsc-night'),
      big: t('forge-quiet-big'), back: t('forge-quiet-back'), sound: t('forge-quiet-sound'), focus: document.activeElement && document.activeElement.id,
      sky: el.style.getPropertyValue('--qsc-sky-hi'), light: el.style.getPropertyValue('--qsc-light') }; });
  check('the side key opens the screen: version 3, the elven night, by night', o && o.open && o.v === '3' && o.world === 'elven' && o.night === '1', o);
  check('the words and the way back as before, focus on the way back; the sound key', o && o.big === 'Nothing needs doing right now.' && o.back === 'I am ready to come back'
    && o.focus === 'forge-quiet-back' && /Soft sound/.test(o.sound || ''), o);
  check('the Forge\'s colours for version 3 (deep teal night, ember light)', o && o.sky === '#030b10' && o.light === '#ffe9c2', o);
  const pk = await p.evaluate(() => { const k = document.getElementById('forge-quiet-place'); return { place: forgeQuiet.screen.place(), key: k && k.textContent, shown: !!(k && k.offsetParent),
    small: document.getElementById('forge-quiet-small').textContent }; });
  check('Babylon is on the far shore first, and the place key names it', pk.place === 'babylon' && pk.shown && /Babylon/.test(pk.key), pk);
  check('the words speak of the tower, the lantern and the banked fire', pk.small === 'Across the river, the great tower of Babylon rises over its gardens. Breathe in as the lantern brightens, and out as it dims. The fire is banked, and your work will keep.', pk.small);

  let s = null;
  for (let i = 0; i < 30; i++) { s = await forgeScene(); if (noGl || (s.land && s.land.ready && s.land.fade >= 1)) break; await p.waitForTimeout(500); }
  async function forgeScene() { return p.evaluate(() => forgeQuiet.screen.scene()); }
  if (noGl) check('without the graphics chip: the still painted scene', s && !s.gl, s);
  else {
    check('the scene is drawn by the graphics chip', s && s.gl, s);
    check('the landscape is loaded, has come in and is drawn sharp over its band', s && s.land && s.land.ready && s.land.fade >= 1 && s.overlay && s.overlay.ok && s.overlay.frames > 0, s && [s.land, s.overlay]);
  }
  if (shots) await p.screenshot({ path: shots + '/forge659_night.png' });
  // the place key: the list of the seven, and another city
  if (!noGl) {
    await p.click('#forge-quiet-place'); await p.waitForTimeout(400);
    const li = await p.evaluate(() => [...document.querySelectorAll('#forge-quiet-places .qsc-key')].map((k) => k.textContent + (k.getAttribute('aria-pressed') === 'true' ? '*' : '')));
    check('the place key opens the list of the seven cities, Babylon lit', li.length === 7 && li[2] === 'Babylon*' && li.filter((x) => /\*$/.test(x)).length === 1, li);
    const note = await p.evaluate(() => { const n = document.querySelector('#forge-quiet-places .qsc-placenote'); return n ? n.textContent : null; });
    check('the list says the cities are imagined', /imagined/.test(note || ''), note);
    if (shots) await p.screenshot({ path: shots + '/forge659_list.png' });
    for (const [id, world] of [['thebes', 'elven'], ['city', 'starlit']]) {
      if (id === 'city') { await p.click('#forge-quiet-place'); await p.waitForTimeout(400); }
      await p.click('#forge-quiet-places [data-qsc-place="' + id + '"]');
      let t = null; for (let i = 0; i < 30; i++) { await p.waitForTimeout(300); t = await p.evaluate(() => { const s = forgeQuiet.screen.scene(); return { place: forgeQuiet.screen.place(), world: s.world, land: s.land, swap: document.getElementById('forge-quiet').classList.contains('qsc-swap'), small: document.getElementById('forge-quiet-small').textContent }; }); if (t.place === id && t.land && t.land.ready && t.land.fade >= 1 && !t.swap) break; }
      check('another city comes in: ' + id + ', under its ' + world + ' night, with its own line and the Forge\'s last words', t.place === id && t.world === world && t.land && t.land.ready && !t.land.failed
        && /The fire is banked, and your work will keep\.$/.test(t.small) && t.small.indexOf(id === 'city' ? 'starlit city' : 'Thebes') >= 0, t);
      if (shots) await p.screenshot({ path: shots + '/forge659_' + id + '.png' });
    }
    const kept = await p.evaluate(() => { try { return localStorage.getItem('qsc-place-forge-quiet'); } catch (e) { return String(e); } });
    check('her choice is kept for the next time', kept === 'city', kept);
    await p.evaluate(() => forgeQuiet.screen.choose('babylon')); await p.waitForTimeout(1500);
  }
  await p.evaluate(() => { state.theme = 'light'; applyTheme(); saveState(); });
  await p.waitForTimeout(1500);
  const d = await p.evaluate(() => { const el = document.getElementById('forge-quiet'); return { night: el.getAttribute('data-qsc-night'), sky: el.style.getPropertyValue('--qsc-sky-hi') }; });
  check('by day: the blue hour, in the Forge\'s colours', d.night === '0' && d.sky === '#0d222c', d);
  if (shots) await p.screenshot({ path: shots + '/forge659_day.png' });
  await p.keyboard.press('Escape');
  await p.waitForTimeout(400);
  const c = await p.evaluate(() => ({ open: forgeQuiet.isOpen(), focus: document.activeElement && document.activeElement.id }));
  check('Esc closes it, and focus goes back to the side key', !c.open && c.focus === 'forge-quiet-fab', c);
  await p.evaluate(() => document.body.setAttribute('data-motion', 'minimal'));
  await p.evaluate(() => forgeQuiet.open());
  await p.waitForTimeout(800);
  const m = await p.evaluate(() => ({ still: document.getElementById('forge-quiet').getAttribute('data-qsc-still') }));
  check('Minimal motion: the scene holds still', m.still === '1', m);
  await p.evaluate(() => forgeQuiet.close());
  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close();
  process.exit(fail ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
