// The Quiet Screen, version 3, alone: the preview page that make_preview.py writes (the shared module and every app's colours).
// The scene is drawn by the graphics chip and breathes by its own clock (in four seconds, out six), and a ring spreads at each
// out-breath; it goes on breathing under an app's rest (Ingenium's held version 2's circle after 30 seconds untouched); it
// settles after the time with nothing touched and wakes at a touch; it holds still with Minimal motion, Calm or the device's
// reduced motion, and moves again when they are turned off; without the graphics chip it is painted and still breathes; it
// draws nothing while the window is hidden or the screen is closed; the colours an app's stylesheet sets are the ones drawn;
// focus stays inside, Esc and the back key close it and focus goes back; the words and the keys can be read, measured on the
// pixels drawn behind them, in every app's colours by day and by night, on a desk and on a phone; the light hangs between the
// words and the keys; it fits a phone upright and sideways; no page errors. With a landscape rendered in 3D in the page: it
// loads, comes in and is drawn sharp over its band, ten times a second at most; without it, the drawn shore.
//   node tests/t_quiet3.js PREVIEW.html [--shots DIR] [--long]
// (PREVIEW.html: python3 make_preview.py PREVIEW.html [starlit=PREFIX elven=PREFIX]. --long also waits 36 seconds untouched,
// as Ingenium's rest does.)
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const args = process.argv.slice(2);
const FILE = args[0] && path.resolve(args[0]);
const SHOTS = args.indexOf('--shots') >= 0 ? args[args.indexOf('--shots') + 1] : null;
const LONG = args.indexOf('--long') >= 0;
if (!FILE || !fs.existsSync(FILE)) { console.log('usage: node tests/t_quiet3.js PREVIEW.html [--shots DIR] [--long]'); process.exit(2); }
if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });
let pass = 0, fail = 0;
const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (d !== undefined ? '  ' + String(typeof d === 'string' ? d : JSON.stringify(d)).slice(0, 500) : '')); c ? pass++ : fail++; };
const info = (m, d) => console.log('INFO ' + m + (d !== undefined ? '  ' + JSON.stringify(d).slice(0, 500) : ''));
const wait = ms => new Promise(z => setTimeout(z, ms));
const URL0 = 'file://' + FILE;
const W = { big: 'Nothing needs doing right now.', breathe: 'Breathe in as the lantern brightens, and out as it dims. Stay as long as you like.',
  stay: 'Stay as long as you like.', back: 'I am ready to come back', cap: '💭 A thought came in', name: 'Quiet screen' };
// every app's look, by day and by night (Clavis's dark grounds are its night; '' is Ingenium's own)
const LOOKS = [['', 0], ['', 1], ['carpe', 0], ['carpe', 1], ['forge', 0], ['forge', 1], ['phaistos', 0], ['phaistos', 1],
  ['clavisWisteria', 0], ['clavisTan', 0], ['clavisAubergine', 1], ['clavisBlack', 1]];
const nameOf = (app, n) => (app || 'ingenium') + (n ? '-night' : '-day');
const GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb'];

const scene = p => p.evaluate(() => QS.scene());
const words = p => p.evaluate(() => ({ big: document.getElementById('qp-big').textContent, small: document.getElementById('qp-small').textContent,
  back: document.getElementById('qp-back').textContent, cap: (c => c && c.offsetParent ? c.textContent : null)(document.getElementById('qp-catch')) }));
async function openPage(ctx, q, app, errs) {
  const p = await ctx.newPage();
  p.on('pageerror', e => errs.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await p.goto(URL0 + (q ? '?' + q : '') + '#' + (app || ''));
  await p.waitForFunction(() => window.QS && QS.isOpen() && QS.scene().frames > 0 || (window.QS && QS.scene().gl === false), null, { timeout: 20000 });
  return p;
}
// the breath, read over a while: its lowest and highest, and when each came
async function breathe(p, ms, step) {
  const out = []; const t0 = Date.now();
  while (Date.now() - t0 < ms) { const s = await scene(p); out.push([Date.now() - t0, s.breath, s.frames]); await wait(step || 200); }
  let lo = out[0], hi = out[0]; out.forEach(x => { if (x[1] < lo[1]) lo = x; if (x[1] > hi[1]) hi = x; });
  return { lo: lo[1], hi: hi[1], tlo: lo[0], thi: hi[0], frames: out[out.length - 1][2] - out[0][2], n: out.length, distinct: new Set(out.map(x => x[1])).size };
}
async function framesOver(p, ms) { const a = (await scene(p)).frames; await wait(ms); return (await scene(p)).frames - a; }
async function untilBreath(p, test, limit) { const t0 = Date.now(); while (Date.now() - t0 < (limit || 12000)) { const b = (await scene(p)).breath; if (test(b)) return b; await wait(60); } return null; }

// contrast measured on the pixels drawn behind the words (the scene and the veil, the words themselves taken away)
let decoder = null;
async function contrastOn(png, ink, op) {
  return decoder.evaluate(async ({ b64, ink, op }) => {
    const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height).data;
    const lin = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    const L = (r, g, b) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
    const rs = []; let lr = 0, lg = 0, lb = 0;
    for (let i = 0; i < d.length; i += 4) { const r = d[i], g = d[i + 1], b = d[i + 2]; lr += r; lg += g; lb += b;
      const a = L(ink[0] * op + r * (1 - op), ink[1] * op + g * (1 - op), ink[2] * op + b * (1 - op)), bb = L(r, g, b);
      rs.push((Math.max(a, bb) + 0.05) / (Math.min(a, bb) + 0.05)); }
    rs.sort((a, b) => a - b); const n = rs.length;
    return { worst: +rs[0].toFixed(2), p1: +rs[Math.floor(n * 0.01)].toFixed(2), median: +rs[Math.floor(n / 2)].toFixed(2), n, mean: [Math.round(lr / n), Math.round(lg / n), Math.round(lb / n)] };
  }, { b64: png.toString('base64'), ink, op });
}
// where the words' lines and the back key's words are, and the colours they are written in
const partsOf = p => p.evaluate(() => {
  const box = el => { const r = document.createRange(); r.selectNodeContents(el); const rs = [...r.getClientRects()].filter(x => x.width > 1);
    if (!rs.length) return null; const x0 = Math.min(...rs.map(x => x.left)), y0 = Math.min(...rs.map(x => x.top)), x1 = Math.max(...rs.map(x => x.right)), y1 = Math.max(...rs.map(x => x.bottom));
    return { x: Math.max(0, Math.floor(x0) - 2), y: Math.max(0, Math.floor(y0) - 1), w: Math.ceil(x1 - x0) + 4, h: Math.ceil(y1 - y0) + 2 }; };
  const rgb = s => (s.match(/[\d.]+/g) || []).slice(0, 3).map(Number);
  const big = document.getElementById('qp-big'), small = document.getElementById('qp-small'), back = document.getElementById('qp-back');
  const br = back.getBoundingClientRect();
  return { big: box(big), small: box(small), back: { x: Math.floor(br.left + 10), y: Math.floor(br.top + 4), w: Math.floor(br.width - 20), h: Math.floor(br.height - 9) },
    ink: rgb(getComputedStyle(big).color), smallOp: +getComputedStyle(small).opacity, keyInk: rgb(getComputedStyle(back).color) }; });
const HIDE = '#qp .qsc-big,#qp .qsc-small,#qp .qsc-key{color:transparent !important;text-shadow:none !important}#qp .qsc-key:focus-visible{outline:none !important}';

(async () => {
  const b = await chromium.launch({ args: GL });
  const errs = [];
  decoder = await (await b.newContext()).newPage();

  // ---------------- the scene: drawn, breathing, ringed, paced ----------------
  const desk = await b.newContext({ viewport: { width: 1440, height: 900 } });
  let p = await openPage(desk, 'night', '', errs);
  let s = await scene(p);
  ok(s.gl === true && !s.err, 'the scene is drawn by the graphics chip (its program built)', { gl: s.gl, err: s.err });

  // ---------------- a landscape rendered in 3D, when the page carries one (make_preview.py OUT starlit=PREFIX) ----------------
  if (s.land) {
    let L0 = s; const t0 = Date.now();
    while (Date.now() - t0 < 15000) { L0 = await scene(p); if (L0.land.failed || (L0.land.ready && L0.land.fade >= 1 && L0.overlay)) break; await wait(200); }
    ok(L0.land.ready && !L0.land.failed && L0.land.small && L0.overlay && L0.overlay.ok && L0.overlay.h > 20 && !L0.err,
      'a rendered land: its pictures load, it comes in, and it is drawn sharp over the band of the screen it is in', { land: L0.land, overlay: L0.overlay, err: L0.err });
    const a = await scene(p); await wait(2000); const z = await scene(p);
    const of = z.overlay.frames - a.overlay.frames, mf = z.frames - a.frames;
    ok(of >= 6 && of <= 24 && of < mf, 'the land is drawn again ten times a second at most (the scene itself more often)', { land: of, scene: mf });
    if (SHOTS) await p.screenshot({ path: path.join(SHOTS, 'land-night_1440x900.png') });
    const q = await openPage(desk, 'night&noland', '', errs); const sq = await scene(q);
    ok(!sq.land && !sq.overlay && !q.isClosed() && (await q.evaluate(() => !document.querySelector('#qp .qsc-ov'))), 'without a land (?noland), the drawn shore and no second drawing', { land: sq.land, overlay: sq.overlay });
    await q.close();
  } else info('this page carries no rendered land: its tests were not run');
  const head = await p.evaluate(() => { const r = document.getElementById('qp'); return { v: r.getAttribute('data-qsc-v'), role: r.getAttribute('role'), modal: r.getAttribute('aria-modal'), label: r.getAttribute('aria-label'),
    cv: !!r.querySelector('canvas.qsc-cv'), cvHidden: r.querySelector('.qsc-stage').getAttribute('aria-hidden'), open: document.documentElement.getAttribute('data-qsc-open') }; });
  ok(head.v === '3' && head.role === 'dialog' && head.modal === 'true' && head.label === W.name && head.cv && head.cvHidden === 'true' && head.open === '1',
    'version 3: a dialog named "Quiet screen", its scene hidden from screen readers', head);
  const w0 = await words(p);
  ok(w0.big === W.big && w0.small === W.breathe && w0.back === W.back && w0.cap === W.cap, 'the words are Ingenium\'s, the same in every app', w0);
  const cvs = s.canvas; ok(cvs && cvs[0] * cvs[1] <= 0.42e6 && cvs[0] * cvs[1] > 0.25e6, 'on a desk it draws at most 400 thousand points a frame (the battery)', cvs);
  const br = await breathe(p, 10600, 150);
  ok(br.lo <= 0.74 && br.hi >= 0.985 && br.distinct > 30, 'the light breathes: from 0.72 to 1 of its size and back', br);
  const rise = ((br.thi - br.tlo) % 10600 + 10600) % 10600;
  ok(Math.abs(rise - 4000) < 700 || Math.abs(rise - 4000 - 10000) < 700, 'in for about four seconds, out for about six', { lowest: br.tlo, highest: br.thi, rise });
  s = await scene(p);
  ok(s.rings.some(t => t > 0), 'a ring spreads over the water at the turn of the breath', s.rings);
  const f2 = await framesOver(p, 2000);
  ok(f2 >= 10 && f2 <= 72, 'with nothing moving it draws about 30 times a second, not more', { framesIn2s: f2, q: s.q });

  // an app's rest: Ingenium holds running animations of the styles, and scripted ones, after 30 seconds untouched
  await p.addStyleTag({ content: 'body.ing-rest *,body.ing-rest *::before,body.ing-rest *::after{animation-play-state:paused !important}' });
  await p.evaluate(() => { document.body.classList.add('ing-rest'); try { document.getAnimations().forEach(a => a.pause()); } catch (e) { } });
  const ar = await breathe(p, 4500, 150);
  ok(ar.hi - ar.lo > 0.15 && ar.frames > 20, 'under an app\'s rest (its animations held) the light goes on breathing', ar);
  await p.evaluate(() => document.body.classList.remove('ing-rest'));
  if (LONG) {
    await wait(36000); const lr = await breathe(p, 5000, 150);
    ok(lr.hi - lr.lo > 0.15 && lr.frames > 20 && !(await scene(p)).resting, 'after 36 seconds untouched it still breathes', lr);
  } else info('--long not given: the 36 seconds untouched were not waited (the app\'s rest was shown above)');

  // hidden window: nothing drawn; back: drawing again
  await p.evaluate(() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange')); });
  await wait(300); const fh = await framesOver(p, 1500);
  await p.evaluate(() => { delete document.hidden; Object.defineProperty(document, 'hidden', { configurable: true, get: () => false }); document.dispatchEvent(new Event('visibilitychange')); });
  const fv = await framesOver(p, 1500);
  ok(fh === 0 && fv > 8, 'while the window is hidden it draws nothing, and draws again when it is shown', { hidden: fh, shown: fv });

  // the day and night switch, followed while it is open
  const top = async () => { const png = await p.screenshot({ clip: { x: 620, y: 4, width: 200, height: 30 } }); return (await contrastOn(png, [0, 0, 0], 1)).mean; };
  const nightTop = await top(); await p.evaluate(() => setNight(false)); await wait(500); const dayTop = await top();
  const att = await p.evaluate(() => document.getElementById('qp').getAttribute('data-qsc-night'));
  const sum = c => c.reduce((a, x) => a + x);
  ok(att === '0' && sum(nightTop) < 120 && sum(dayTop) > sum(nightTop) + 30, 'day and night: the sky follows the switch while it is open (by day the blue hour, never bright)', { nightTop, dayTop, att });
  await p.evaluate(() => setNight(true)); await wait(300);

  // an app's stylesheet sets the colours (as Phaistos does, marked important): those are the ones drawn
  await p.addStyleTag({ content: '#qp{--qsc-sky-hi:#c81414 !important;--qsc-sky-lo:#c81414 !important}' });
  await p.evaluate(() => QS.dress()); await wait(400); const red = await top();
  ok(red[0] > 120 && red[1] < 70 && red[2] < 70, 'colours set by an app\'s stylesheet (marked important) are the ones drawn', red);
  await p.evaluate(() => { document.querySelectorAll('style').forEach(st => { if (/c81414/.test(st.textContent)) st.remove(); }); QS.dress(); });

  // focus: on the back key; held inside; Esc closes; it goes back to where it was
  let a = await p.evaluate(() => document.activeElement && document.activeElement.id);
  ok(a === 'qp-back', 'focus is on "I am ready to come back" as it opens', a);
  const trail = [];
  for (let i = 0; i < 5; i++) { await p.keyboard.press('Tab'); trail.push(await p.evaluate(() => (document.getElementById('qp').contains(document.activeElement) ? 'in:' : 'OUT:') + document.activeElement.id)); }
  for (let i = 0; i < 3; i++) { await p.keyboard.press('Shift+Tab'); trail.push(await p.evaluate(() => (document.getElementById('qp').contains(document.activeElement) ? 'in:' : 'OUT:') + document.activeElement.id)); }
  ok(trail.every(t => t.indexOf('in:') === 0) && trail.some(t => /catch/.test(t)), 'focus stays inside while it is open (Tab and Shift+Tab go round its keys)', trail);
  a = await p.evaluate(() => { const o = document.createElement('button'); o.id = 'opener'; o.textContent = 'Quiet'; o.onclick = () => QS.open(); document.body.insertBefore(o, document.body.firstChild); o.focus(); return document.activeElement.id; });
  ok(a === 'qp-back' || a === 'qp-catch', 'focus cannot be taken out of it while it is open', a);
  await p.keyboard.press('Escape'); await wait(300);
  let c = await p.evaluate(() => ({ open: QS.isOpen(), hidden: document.getElementById('qp').hidden, flag: document.documentElement.getAttribute('data-qsc-open') }));
  ok(!c.open && c.hidden && c.flag === null, 'Esc closes it', c);
  const fc = await framesOver(p, 1200); ok(fc === 0, 'and once closed it draws nothing', { frames: fc });
  await p.focus('#opener'); await p.keyboard.press('Enter'); await wait(500);
  c = await p.evaluate(() => ({ open: QS.isOpen(), active: document.activeElement.id }));
  const fo = await framesOver(p, 1200);
  ok(c.open && c.active === 'qp-back' && fo > 8, 'opened again, it draws again', { open: c.open, active: c.active, frames: fo });
  await p.keyboard.press('Escape'); await wait(300);
  a = await p.evaluate(() => document.activeElement.id); ok(a === 'opener', 'focus goes back to the key that opened it', a);
  await p.click('#opener'); await wait(500); await p.click('#qp-back'); await wait(300);
  c = await p.evaluate(() => ({ open: QS.isOpen(), active: document.activeElement.id }));
  ok(!c.open && c.active === 'opener', '"I am ready to come back" closes it, and focus goes back', c);
  // the keys are raised, as every key is
  await p.click('#opener'); await wait(900);
  const key = await p.evaluate(() => { const k = document.getElementById('qp-back'), cs = getComputedStyle(k), r = k.getBoundingClientRect();
    return { shadows: (cs.boxShadow.match(/\)\s[^,]*px/g) || []).length, inset: /inset/.test(cs.boxShadow), bgImage: /gradient/.test(cs.backgroundImage), h: Math.round(r.height), radius: cs.borderTopLeftRadius }; });
  ok(key.shadows >= 3 && key.inset && key.bgImage && key.h >= 44, 'the keys are raised: a lit lip, an edge under them and a shadow, 44 px or more', key);
  await p.close();

  // ---------------- the rest: settles after the time with nothing touched; a touch wakes it ----------------
  p = await openPage(desk, 'night&rest=3000', 'carpe', errs);
  await wait(3600); s = await scene(p); let st = await p.evaluate(() => document.getElementById('qp').getAttribute('data-qsc-rest'));
  ok(s.resting && st === '1' && (await words(p)).small === W.stay, 'after the time with nothing touched the light settles, and the words say only "Stay as long as you like."', { resting: s.resting, attr: st });
  await wait(3200); s = await scene(p); const fr = await framesOver(p, 1500);
  ok(fr === 0 && Math.abs(s.breath - 0.86) < 0.01 && !s.breathing, 'then the scene rests: nothing is drawn, the light still', { frames: fr, breath: s.breath });
  await p.mouse.move(700, 400); await p.mouse.move(720, 420); await wait(200);
  // (the words are read at once: three seconds untouched and it rests again)
  s = await scene(p); const ww = (await words(p)).small; const fw = await framesOver(p, 1200); await p.mouse.move(700, 400); const wb = await breathe(p, 1600, 100);
  ok(!s.resting && fw > 8 && wb.hi - wb.lo > 0.02 && ww === W.breathe, 'the pointer brings the breathing back, and the breathing words', { resting: s.resting, frames: fw, breath: [wb.lo, wb.hi], words: ww });
  await p.evaluate(() => QS.restNow()); await wait(500); s = await scene(p);
  ok(s.resting && !s.breathing, 'restNow() settles it at once (for an app to use)', { resting: s.resting });
  await p.evaluate(() => QS.wake()); await wait(500); s = await scene(p);
  ok(!s.resting && s.breathing, 'and wake() brings it back', { resting: s.resting, breathing: s.breathing });
  await p.close();

  // ---------------- still: Minimal motion or Calm (the app says so), and the device's reduced motion ----------------
  p = await openPage(desk, 'still', 'forge', errs);
  await wait(1200); s = await scene(p); let fs1 = await framesOver(p, 1500);
  st = await p.evaluate(() => document.getElementById('qp').getAttribute('data-qsc-still'));
  ok(st === '1' && s.still && !s.breathing && fs1 === 0 && s.frames >= 1 && Math.abs(s.breath - 0.86) < 0.001, 'with Minimal motion or Calm the scene is drawn once and holds still', { still: st, frames: s.frames, after: fs1, breath: s.breath });
  ok((await words(p)).small === W.stay, 'and the words are the short ones', (await words(p)).small);
  await p.evaluate(() => setStill(false)); await wait(300); const sb = await breathe(p, 2500, 150);
  ok(sb.frames > 15 && sb.hi - sb.lo > 0.05 && (await words(p)).small === W.breathe, 'motion turned back on while it is open: it breathes again', sb);
  await p.evaluate(() => setStill(true)); await wait(300); fs1 = await framesOver(p, 1200);
  ok(fs1 === 0, 'and turned down again: it holds still again', { frames: fs1 });
  await p.close();
  const rm = await b.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
  p = await openPage(rm, '', '', errs); await wait(1300); s = await scene(p); fs1 = await framesOver(p, 1200);
  const tr = await p.evaluate(() => getComputedStyle(document.getElementById('qp')).transitionDuration);
  ok(s.still && fs1 === 0 && (await words(p)).small === W.stay, 'when the device asks for reduced motion it holds still too', { still: s.still, frames: fs1, transition: tr });
  await rm.close();

  // ---------------- without the graphics chip: painted, and the light breathes by the same clock ----------------
  p = await openPage(desk, 'nogl', 'carpe', errs);
  const ng = await p.evaluate(() => { const r = document.getElementById('qp'), o = r.querySelector('.qsc-orb'), pt = r.querySelector('.qsc-paint');
    return { gl: r.getAttribute('data-qsc-gl'), orb: getComputedStyle(o).display, paint: getComputedStyle(pt).display, w: Math.round(o.getBoundingClientRect().width) }; });
  const nb = []; for (let i = 0; i < 14; i++) { nb.push(await p.evaluate(() => +document.querySelector('#qp .qsc-orb').style.getPropertyValue('--qsc-b'))); await wait(250); }
  ok(ng.gl === '0' && ng.orb === 'block' && ng.paint === 'block' && ng.w > 40, 'without the graphics chip the sky, the water and the light are painted', ng);
  ok(Math.max(...nb) - Math.min(...nb) > 0.08, 'and the light breathes by the same clock', nb.map(x => +x.toFixed(3)));
  await p.close();

  // ---------------- every app's colours, by day and by night, on a desk and on a phone ----------------
  const phone = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  for (const [ctx, size] of [[desk, '1440x900'], [phone, '390x844']]) {
    for (const [app, n] of LOOKS) {
      const nm = nameOf(app, n) + ' ' + size;
      p = await openPage(ctx, n ? 'night' : '', app, errs);
      await wait(1300);   /* the scene and the words fade in */
      // the hardest moment for the words: by day the light at its dimmest (the breath's lowest), by night at its brightest
      const bAt = n ? await untilBreath(p, x => x >= 0.985) : await untilBreath(p, x => x <= 0.735);
      if (SHOTS) await p.screenshot({ path: path.join(SHOTS, nm.replace(' ', '_') + '.png') });
      const parts = await partsOf(p);
      await p.addStyleTag({ content: HIDE }); await wait(60);
      const shot = async r => r && r.w > 4 && r.h > 4 ? p.screenshot({ clip: { x: r.x, y: r.y, width: r.w, height: r.h } }) : null;
      const pb = await shot(parts.big), ps = await shot(parts.small), pk = await shot(parts.back);
      const cb = pb && await contrastOn(pb, parts.ink, 1), cs2 = ps && await contrastOn(ps, parts.ink, parts.smallOp), ck = pk && await contrastOn(pk, parts.keyInk, 1);
      ok(cb && cs2 && ck && cb.p1 >= 4.5 && cs2.p1 >= 4.5 && ck.p1 >= 4.5, nm + ': the words and the back key can be read over what is drawn behind them (contrast 4.5 or more)',
        { breath: bAt, big: cb && [cb.p1, cb.worst], small: cs2 && [cs2.p1, cs2.worst], key: ck && [ck.p1, ck.worst] });
      const lay = await p.evaluate(() => { const r = document.getElementById('qp'), w = r.querySelector('.qsc-words').getBoundingClientRect(), k = r.querySelector('.qsc-keys').getBoundingClientRect(),
        bk = document.getElementById('qp-back').getBoundingClientRect(), L = QS.scene().layout;
        return { wb: Math.round(w.bottom), kt: Math.round(k.top), oy: Math.round(L.oy), r: Math.round(L.r), hy: Math.round(L.hy), sw: r.scrollWidth, cw: r.clientWidth,
          back: { x: Math.round(bk.left), y: Math.round(bk.top), w: Math.round(bk.width), h: Math.round(bk.height) }, vw: innerWidth, vh: innerHeight }; });
      ok(lay.oy - lay.r >= lay.wb - 2 && lay.oy + lay.r <= lay.kt + 2 && lay.sw <= lay.cw + 1 && lay.back.x >= 0 && lay.back.x + lay.back.w <= lay.vw && lay.back.y + lay.back.h <= lay.vh && lay.back.h >= 44,
        nm + ': the light hangs between the words and the keys; it fits; the back key is in view and 44 px or more', lay);
      await p.close();
    }
  }
  s = null;
  p = await openPage(phone, '', 'carpe', errs); s = await scene(p);
  ok(s.restAfter === 180000 && s.canvas[0] * s.canvas[1] <= 0.57e6, 'on a phone: at most 0.56 million points a frame, and it settles after three minutes untouched', { canvas: s.canvas, restAfter: s.restAfter });
  await p.close();
  // small and sideways phones
  for (const [w, h] of [[360, 640], [844, 390]]) {
    const cx = await b.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true });
    p = await openPage(cx, 'night', 'phaistos', errs); await wait(1200);
    const f = await p.evaluate(() => { const r = document.getElementById('qp'), bk = document.getElementById('qp-back').getBoundingClientRect(), wd = r.querySelector('.qsc-words').getBoundingClientRect(), L = QS.scene().layout;
      return { sw: r.scrollWidth, cw: r.clientWidth, sh: r.scrollHeight, ch: r.clientHeight, back: [Math.round(bk.left), Math.round(bk.top), Math.round(bk.width), Math.round(bk.height)], wb: Math.round(wd.bottom), oy: Math.round(L.oy), r: Math.round(L.r) }; });
    if (SHOTS) await p.screenshot({ path: path.join(SHOTS, 'phaistos-night_' + w + 'x' + h + '.png') });
    ok(f.sw <= f.cw + 1 && f.back[3] >= 44 && f.back[0] >= 0 && f.back[0] + f.back[2] <= w && f.back[1] + f.back[3] <= h && f.oy - f.r >= f.wb - 2,
      w + ' x ' + h + ': it fits the width, the back key is in view and large enough to touch, the light under the words', f);
    await cx.close();
  }

  const mine = errs.filter(e => !/favicon/i.test(e));
  ok(!mine.length, 'no page errors and no errors written to the console', mine.slice(0, 5));
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close(); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL crashed ' + e.stack); console.log(pass + ' passed, ' + (fail + 1) + ' failed'); process.exit(1); });
