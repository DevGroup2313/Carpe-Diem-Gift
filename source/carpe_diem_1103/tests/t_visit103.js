// Pass 1103: La Citadelle up close in Carpe Diem, the Quiet Screen 4.6's visit with its pictures at last (the block
// cd-quiet-visit-citadelle: the two pictures the owner approved on 19 December 2026, by Day and by Night, and their motion map).
// The build is 1103; the block is carried, once; on Alexandria no key for a visit; on the Citadelle the key, in English and in
// French; it opens the visit over the whole screen, its pictures 1650 by 1050; by Night the Night picture and by Day the Day
// picture, the switch followed while it is open; the About key opens the card and closes it; the plus, minus and fit keys move the
// view; Esc and the back key close it, the Quiet Screen stays open and focus goes back to the key; no page error.
// usage: node t_visit103.js PAGE [--shots DIR]
// The test machine has no graphics chip: the page's canvases are made to accept the software drawing (the flag
// failIfMajorPerformanceCaveat is dropped), as in t_quiet102.js.
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
const file = process.argv[2];
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
if (shots) fs.mkdirSync(shots, { recursive: true });
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const KEY = { en: 'Visit La Citadelle', fr: 'Visiter la Citadelle' };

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
  await wait(1500);
  const v = await p.evaluate(() => ({ build: window.CD_BUILD && CD_BUILD.pass, wired: !!window.cdQuiet, visit: typeof QuietScreen !== 'undefined',
    blocks: document.querySelectorAll('[id^="cd-quiet-visit-"]').length, cit: !!document.getElementById('cd-quiet-visit-citadelle') }));
  check('the build is 1103, and the visit\'s block is carried once (cd-quiet-visit-citadelle)', v.build === '1103' && v.wired && v.blocks === 1 && v.cit, v);
  const keyOf = () => p.evaluate(() => { const n = document.getElementById('cd-quiet-visit'); return n ? { t: n.textContent.trim(), hidden: n.hidden } : null; });
  const vs = () => p.evaluate(() => cdQuiet.screen.visit.state());
  await p.evaluate(() => cdQuiet.open()); await wait(2500);
  await p.evaluate(() => cdQuiet.screen.choose('alexandria')); await wait(1200);
  let k = await keyOf();
  check('Alexandria: no key for a visit', !k || k.hidden, k);
  await p.evaluate(() => cdQuiet.screen.choose('citadelle')); await wait(1500);
  check('the Citadelle is the place shown', (await p.evaluate(() => cdQuiet.screen.place())) === 'citadelle');
  for (const l of ['fr', 'en']) {
    await p.evaluate(() => cdQuiet.close()); await p.evaluate((l) => { state.lang = l; applyTheme(); saveState(); }, l); await wait(800);
    await p.evaluate(() => cdQuiet.open()); await wait(1800);
    if ((await p.evaluate(() => cdQuiet.screen.place())) !== 'citadelle') { await p.evaluate(() => cdQuiet.screen.choose('citadelle')); await wait(1500); }
    k = await keyOf();
    check(l + ': the key names the visit in this language', k && !k.hidden && k.t === KEY[l], k);
  }
  // by Night
  await p.click('#cd-quiet-visit');
  await p.waitForFunction(() => { const s = cdQuiet.screen.visit.state(); return s && (s.ready || s.failed); }, null, { timeout: 60000 });
  let s = await vs();
  check('the key opens the visit, its pictures read from their block, 1650 by 1050', s.open && s.ready && !s.failed && s.place === 'citadelle' && s.iw === 1650 && s.ih === 1050, s);
  check('by Night: the Night picture', s.look === 'night', s.look);
  await wait(1200);
  if (shots) await p.screenshot({ path: path.join(shots, 'cd_visit_night.png') });
  await p.click('#cd-quiet-vis-about'); await wait(700);
  const card = await p.evaluate(() => { const c = document.getElementById('cd-quiet-vis-card'); return c ? { open: !c.hidden, text: c.textContent } : null; });
  check('the About key opens the card', card && card.open && card.text.includes('La Citadelle') && card.text.includes('Milot'), card && card.text.slice(0, 120));
  if (shots) await p.screenshot({ path: path.join(shots, 'cd_visit_night_card.png') });
  await p.click('#cd-quiet-vis-about'); await wait(600);
  check('and closes it', await p.evaluate(() => document.getElementById('cd-quiet-vis-card').hidden));
  const z0 = (await vs()).tz;
  await p.click('#cd-quiet-vis-plus'); await wait(500); const z1 = (await vs()).tz;
  check('the plus key comes closer', z1 > z0, { z0, z1 });
  await p.click('#cd-quiet-vis-minus'); await wait(500);
  check('the minus key goes further', (await vs()).tz < z1);
  await p.click('#cd-quiet-vis-plus'); await p.click('#cd-quiet-vis-plus'); await wait(300);
  await p.click('#cd-quiet-vis-fit'); await wait(800);
  check('the fit key brings back the whole picture', Math.abs((await vs()).tz - z0) < 1e-3);
  // the switch to Day, followed while it is open
  await p.evaluate(() => { state.theme = 'day'; applyTheme(); saveState(); }); await wait(1800);
  s = await vs();
  check('the switch to Day is followed while the visit is open', s.open && s.look === 'day', s.look);
  if (shots) await p.screenshot({ path: path.join(shots, 'cd_visit_day.png') });
  await p.click('#cd-quiet-vis-about'); await wait(700);
  if (shots) await p.screenshot({ path: path.join(shots, 'cd_visit_day_card.png') });
  await p.click('#cd-quiet-vis-about'); await wait(400);
  await p.keyboard.press('Escape'); await wait(800);
  check('Esc closes the visit', !(await vs()).open);
  check('and the Quiet Screen stays open', await p.evaluate(() => cdQuiet.isOpen()));
  check('focus goes back to the visit\'s key', await p.evaluate(() => document.activeElement && document.activeElement.id === 'cd-quiet-visit'),
    await p.evaluate(() => document.activeElement && document.activeElement.id));
  await p.click('#cd-quiet-visit');
  await p.waitForFunction(() => { const s = cdQuiet.screen.visit.state(); return s && s.open && s.ready; }, null, { timeout: 30000 });
  check('opened by Day: the Day picture', (await vs()).look === 'day');
  await p.click('#cd-quiet-vis-back'); await wait(800);
  check('the back key closes the visit', !(await vs()).open);
  check('no page error', errs.length === 0, errs);
  console.log('\n' + pass + ' passed, ' + fail + ' failed');
  await b.close();
  process.exit(fail ? 1 : 0);
})().catch((e) => { console.log('FAIL ' + e.message); process.exit(1); });
