// The Quiet Screen 3.1: every city for the far shore, chosen from a raised key. On the preview page with every city
// (python3 make_preview.py PREVIEW.html places=DIR): each app shows its own first city and its own words; the key names
// the city and opens a list of all nine, the chosen one lit and focused; the arrows go up and down the list, Enter chooses,
// Esc puts the list away and leaves the screen open, a press elsewhere puts it away too; a new city brings its pictures, its
// night (the starlit city its starlit sky) and its line of words (the elven valley and the island kingdom among them), and the choice is kept when the page is opened again;
// held still, the city changes at once; without cities, no key; and no page errors.
//   node tests/t_places31.js PREVIEW.html [--shots DIR]
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const args = process.argv.slice(2);
const FILE = args[0] && path.resolve(args[0]);
const SHOTS = args.indexOf('--shots') >= 0 ? args[args.indexOf('--shots') + 1] : null;
if (!FILE || !fs.existsSync(FILE)) { console.log('usage: node tests/t_places31.js PREVIEW.html [--shots DIR]'); process.exit(2); }
if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });
let pass = 0, fail = 0;
const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (d !== undefined ? '  ' + String(typeof d === 'string' ? d : JSON.stringify(d)).slice(0, 400) : '')); c ? pass++ : fail++; };
const wait = ms => new Promise(z => setTimeout(z, ms));
const GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb'];
const IN = 'Breathe in as the lantern brightens, and out as it dims.';
// each app: its first city, its key's name for it, the line about it and the app's last words
const APPS = [
  ['carpe', 'alexandria', 'Alexandria', 'Across the harbour, the lighthouse of Alexandria keeps watch.', 'The day will wait for you.'],
  ['forge', 'babylon', 'Babylon', 'Across the river, the great tower of Babylon rises over its gardens.', 'The fire is banked, and your work will keep.'],
  ['phaistos', 'minoan', 'A Minoan town', 'Across the bay, a Minoan town sleeps below the mountain.', 'Stay as long as you like.'],
  ['', 'city', 'The starlit city', 'Across the water, the starlit city keeps its lamps lit.', 'Stay as long as you like.'],
  ['clavisBlack', 'city', 'The starlit city', 'Across the water, the starlit city keeps its lamps lit.', 'Stay as long as you like.']];
const st = p => p.evaluate(() => { const s = QS.scene(), k = document.getElementById('qp-place'), l = document.getElementById('qp-places');
  return { open: s.open, place: QS.place(), world: s.world, land: s.land, small: document.getElementById('qp-small').textContent,
    key: k ? k.textContent : null, keyShown: !!(k && k.offsetParent), expanded: k ? k.getAttribute('aria-expanded') : null,
    list: !!(l && !l.hidden && l.offsetParent), focus: document.activeElement ? (document.activeElement.getAttribute('data-qsc-place') || document.activeElement.id || document.activeElement.tagName) : null,
    swap: document.getElementById('qp').classList.contains('qsc-swap') }; });
async function landIn(p, id, ms) { const t0 = Date.now(); let s; do { await wait(150); s = await st(p); } while (!(s.place === id && s.land && s.land.ready && !s.swap) && Date.now() - t0 < (ms || 6000)); return s; }

(async () => {
  const b = await chromium.launch({ args: GL });
  const errs = [];
  const page = async (ctx, q) => { const p = await ctx.newPage(); p.on('pageerror', e => errs.push(e.message)); await p.goto('file://' + FILE + q, { waitUntil: 'load' }); await wait(1500); return p; };

  // ---------------- each app: its own first city and its own words ----------------
  for (const [app, id, name, line, last] of APPS) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
    const p = await page(ctx, '?night#' + app);
    const s = await landIn(p, id);
    ok(s.place === id && s.keyShown && s.key.indexOf(name) >= 0, (app || 'ingenium') + ': the key names its own first city, ' + name, { place: s.place, key: s.key });
    ok(s.small === line + ' ' + IN + ' ' + last, (app || 'ingenium') + ': the line about the city, the lantern, and the app\'s own last words', s.small);
    ok(s.land && s.land.ready && !s.land.failed && s.world === (id === 'city' ? 'starlit' : 'elven'), (app || 'ingenium') + ': its pictures are in, under its own night', { land: s.land, world: s.world });
    await ctx.close();
  }

  // ---------------- the key and its list ----------------
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
  let p = await page(ctx, '?night#carpe');
  await landIn(p, 'alexandria');
  await p.click('#qp-place'); await wait(300);
  let s = await st(p);
  const keys = await p.evaluate(() => [...document.querySelectorAll('#qp-places .qsc-key')].map(k => [k.getAttribute('data-qsc-place'), k.getAttribute('aria-pressed'), k.textContent]));
  ok(s.list && s.expanded === 'true' && keys.length === 9, 'the key opens a list of all nine cities', keys.map(k => k[2]));
  ok(keys.filter(k => k[1] === 'true').length === 1 && keys.find(k => k[1] === 'true')[0] === 'alexandria' && s.focus === 'alexandria', 'the city shown is the one lit, and focus is on it', { keys, focus: s.focus });
  const raised = await p.evaluate(() => { const k = document.querySelector('#qp-places .qsc-key'), cs = getComputedStyle(k); return { sh: cs.boxShadow, bg: cs.backgroundImage }; });
  ok(/inset/.test(raised.sh) && /rgba?\(/.test(raised.sh) && /gradient/.test(raised.bg), 'the list\'s keys are raised, like the others', raised);
  const note = await p.evaluate(() => { const n = document.querySelector('#qp-places .qsc-placenote'); return n ? n.textContent : null; });
  ok(/imagined/.test(note || ''), 'the list says the cities are imagined', note);
  const inside = await p.evaluate(() => { const r = document.getElementById('qp-places').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); });
  ok(inside[0] >= 0 && inside[1] >= 0 && inside[2] <= 1280 && inside[3] <= 800, 'the list is inside the screen', inside);
  if (SHOTS) await p.screenshot({ path: SHOTS + '/list.png' });
  // Esc puts the list away; the screen stays
  await p.keyboard.press('Escape'); await wait(250);
  s = await st(p);
  ok(!s.list && s.open && s.expanded === 'false' && s.focus === 'qp-place', 'Esc puts the list away, the screen stays open, and focus is back on the key', s);
  // the keyboard: open, down twice, Enter
  await p.keyboard.press('Enter'); await wait(250);
  await p.keyboard.press('ArrowDown'); await p.keyboard.press('ArrowDown'); await wait(100);
  s = await st(p);
  ok(s.list && s.focus === 'babylon', 'the arrows go down the list', s.focus);
  await p.keyboard.press('Enter');
  s = await landIn(p, 'babylon');
  ok(s.place === 'babylon' && !s.list && s.key.indexOf('Babylon') >= 0 && s.land.ready && s.world === 'elven', 'Enter chooses the city: its key, its pictures', { place: s.place, key: s.key, land: s.land });
  ok(s.small.indexOf('Babylon') >= 0, 'and its line of words', s.small);
  // a press elsewhere puts the list away
  await p.click('#qp-place'); await wait(250);
  await p.mouse.click(640, 400); await wait(250);
  s = await st(p);
  ok(!s.list && s.open, 'a press elsewhere puts the list away (the screen stays)', s);
  // the elven valley: under the elven night, with its own line
  await p.click('#qp-place'); await wait(250);
  await p.click('#qp-places [data-qsc-place="vale"]');
  s = await landIn(p, 'vale');
  ok(s.place === 'vale' && s.world === 'elven' && s.land.ready && !s.land.failed && s.key.indexOf('The elven valley') >= 0, 'the elven valley comes in, under the elven night', { place: s.place, world: s.world, key: s.key, land: s.land });
  ok(s.small.indexOf('Across the lake, the elven halls glow among the falls.') === 0, 'and its own line of words', s.small);
  if (SHOTS) await p.screenshot({ path: SHOTS + '/vale.png' });
  // the island kingdom: under the elven night, with its own line
  await p.click('#qp-place'); await wait(250);
  await p.click('#qp-places [data-qsc-place="isle"]');
  s = await landIn(p, 'isle');
  ok(s.place === 'isle' && s.world === 'elven' && s.land.ready && !s.land.failed && s.key.indexOf('The island kingdom') >= 0, 'the island kingdom comes in, under the elven night', { place: s.place, world: s.world, key: s.key, land: s.land });
  ok(s.small.indexOf('Across the harbour, the white tower keeps its silver light.') === 0, 'and its own line of words', s.small);
  if (SHOTS) await p.screenshot({ path: SHOTS + '/isle.png' });
  // the starlit city: its own night
  await p.click('#qp-place'); await wait(250);
  await p.click('#qp-places [data-qsc-place="city"]');
  s = await landIn(p, 'city');
  ok(s.world === 'starlit' && s.land.ready && !s.land.failed, 'the starlit city comes with its starlit sky', { world: s.world, land: s.land });
  if (SHOTS) await p.screenshot({ path: SHOTS + '/city.png' });
  // kept: the page opened again shows the city she chose
  await p.close();
  p = await page(ctx, '?night#carpe');
  s = await landIn(p, 'city');
  ok(s.place === 'city' && s.world === 'starlit', 'her choice is kept when the page is opened again', { place: s.place, world: s.world });
  // closed and chosen: the next opening shows it
  await p.evaluate(() => { QS.close(); QS.choose('angkor'); QS.open(); });
  s = await landIn(p, 'angkor');
  ok(s.place === 'angkor' && s.land.ready && s.world === 'elven', 'chosen while closed, it is there at the next opening', { place: s.place, land: s.land });
  await p.close();
  // held still: the city changes at once, with no dip
  p = await page(ctx, '?night&still#carpe');
  await landIn(p, 'angkor');
  await p.evaluate(() => QS.choose('minoan'));
  s = await st(p);
  ok(s.place === 'minoan' && !s.swap, 'held still, the city changes at once, without the dip', s);
  s = await landIn(p, 'minoan');
  ok(s.land && s.land.ready, 'and its pictures come in', s.land);
  await p.close();
  // without cities: no key
  p = await page(ctx, '?night&noland#carpe');
  s = await st(p);
  ok(!s.keyShown && s.place === null, 'without cities, no place key', s);
  await p.close();
  // a phone, upright: the list fits
  const ph = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 });
  p = await page(ph, '?night#forge');
  await landIn(p, 'babylon');
  await p.tap('#qp-place'); await wait(300);
  const pr = await p.evaluate(() => { const r = document.getElementById('qp-places').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); });
  ok(pr[0] >= 0 && pr[2] <= 390 && pr[1] >= 0, 'on a phone the list fits the screen', pr);
  if (SHOTS) await p.screenshot({ path: SHOTS + '/phone.png' });
  await ph.close();
  ok(errs.length === 0, 'no page errors', errs.slice(0, 3));
  await b.close();
  console.log('\n' + pass + ' passed, ' + fail + ' failed');
  process.exit(fail ? 1 : 0);
})();
