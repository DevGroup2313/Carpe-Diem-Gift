// The Quiet Screen 3.2 by day. On a preview whose places folder holds a city's picture in the sun (PREFIX_day_land.jpg
// and PREFIX_day.json): by day that city is shown in the sun, under a day sky, blue overhead; by night, its night picture
// under the night sky; a city without a picture in the sun keeps its night picture by day; changing cities by day brings
// the sun with them; the words and the back key can be read over the day sky and its clouds (contrast 4.5 or more, at
// the lantern's dimmest, on a desk and on a phone, in three apps' colours); and no page errors.
//   node tests/t_day32.js PREVIEW.html DAY_PLACE OTHER_PLACE [--shots DIR]
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const args = process.argv.slice(2);
const FILE = args[0] && path.resolve(args[0]), DAY = args[1], OTHER = args[2];
const SHOTS = args.indexOf('--shots') >= 0 ? args[args.indexOf('--shots') + 1] : null;
if (!FILE || !fs.existsSync(FILE) || !DAY || !OTHER) { console.log('usage: node tests/t_day32.js PREVIEW.html DAY_PLACE OTHER_PLACE [--shots DIR]'); process.exit(2); }
if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });
let pass = 0, fail = 0;
const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (d !== undefined ? '  ' + String(typeof d === 'string' ? d : JSON.stringify(d)).slice(0, 400) : '')); c ? pass++ : fail++; };
const wait = ms => new Promise(z => setTimeout(z, ms));
const GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb'];
const st = p => p.evaluate(() => { const s = QS.scene(), r = document.querySelector('.qsc-screen');
  return { place: QS.place(), land: s.land, breath: s.breath, dayAttr: r.getAttribute('data-qsc-day'), night: r.getAttribute('data-qsc-night'),
    swap: document.getElementById('qp').classList.contains('qsc-swap') }; });
async function landIn(p, id, ms) { const t0 = Date.now(); let s; do { await wait(150); s = await st(p); } while (!(s.place === id && s.land && s.land.ready && !s.swap) && Date.now() - t0 < (ms || 8000)); return s; }
async function untilBreath(p, test, limit) { const t0 = Date.now(); while (Date.now() - t0 < (limit || 12000)) { const b = (await st(p)).breath; if (test(b)) return b; await wait(60); } return null; }

// the mean colour of a part of the screen, and the contrast of the words over what is drawn behind them (as t_quiet3)
let decoder = null;
async function measure(png, ink, op) {
  return decoder.evaluate(async ({ b64, ink, op }) => {
    const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height).data;
    const lin = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    const L = (r, g, b) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
    const rs = []; let lr = 0, lg = 0, lb = 0;
    for (let i = 0; i < d.length; i += 4) { const r = d[i], g = d[i + 1], b = d[i + 2]; lr += r; lg += g; lb += b;
      if (ink) { const a = L(ink[0] * op + r * (1 - op), ink[1] * op + g * (1 - op), ink[2] * op + b * (1 - op)), bb = L(r, g, b);
        rs.push((Math.max(a, bb) + 0.05) / (Math.min(a, bb) + 0.05)); } }
    const n = d.length / 4; rs.sort((a, b) => a - b);
    return { mean: [Math.round(lr / n), Math.round(lg / n), Math.round(lb / n)], p1: rs.length ? +rs[Math.floor(rs.length * 0.01)].toFixed(2) : null,
      worst: rs.length ? +rs[0].toFixed(2) : null };
  }, { b64: png.toString('base64'), ink, op });
}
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
  decoder = await (await b.newContext()).newPage();
  const errs = [];
  const page = async (ctx, q) => { const p = await ctx.newPage(); p.on('pageerror', e => errs.push(e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto('file://' + FILE + q, { waitUntil: 'load' }); await wait(1500); return p; };
  const desk = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const top = async p => (await measure(await p.screenshot({ clip: { x: 520, y: 4, width: 400, height: 30 } }))).mean;

  // ---------------- by day and by night, the city with a picture in the sun ----------------
  let p = await page(desk, '?place=' + DAY + '#carpe');
  let s = await landIn(p, DAY); await wait(1200);
  const dTop = await top(p);
  ok(s.land && s.land.ready && s.land.day === true && s.dayAttr === '1' && s.night === '0', 'by day, ' + DAY + ' is shown in the sun', s);
  ok(dTop[2] > dTop[0] + 25 && dTop[2] > 70, 'by day, the sky overhead is blue', dTop);
  if (SHOTS) await p.screenshot({ path: path.join(SHOTS, 'day_' + DAY + '.png') });
  // a city without one keeps its night picture by day; changing back brings the sun again
  await p.evaluate(id => QS.choose(id), OTHER);
  s = await landIn(p, OTHER);
  ok(s.land && s.land.ready && s.land.day === false && s.dayAttr === '0', 'by day, ' + OTHER + ' (no picture in the sun) keeps its night picture', s);
  await p.evaluate(id => QS.choose(id), DAY);
  s = await landIn(p, DAY); await wait(600);
  ok(s.land && s.land.day === true && s.dayAttr === '1', 'chosen again by day, ' + DAY + ' is in the sun again', s);
  await p.close();
  p = await page(desk, '?night&place=' + DAY + '#carpe');
  s = await landIn(p, DAY); await wait(1200);
  const nTop = await top(p);
  ok(s.land && s.land.ready && s.land.day === false && s.dayAttr === '0' && s.night === '1', 'by night, ' + DAY + ' is shown at night', s);
  ok(nTop[0] + nTop[1] + nTop[2] + 60 < dTop[0] + dTop[1] + dTop[2], 'and the night sky is darker than the day\'s', { night: nTop, day: dTop });
  if (SHOTS) await p.screenshot({ path: path.join(SHOTS, 'night_' + DAY + '.png') });
  await p.close();

  // ---------------- the words over the day sky, in three apps' colours, on a desk and on a phone ----------------
  const phone = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  for (const [ctx, size] of [[desk, '1440x900'], [phone, '390x844']]) {
    for (const app of ['carpe', 'forge', '']) {
      const nm = (app || 'ingenium') + ' by day ' + size;
      p = await page(ctx, '?place=' + DAY + '#' + app);
      s = await landIn(p, DAY); await wait(1300);
      const bAt = await untilBreath(p, x => x <= 0.735);
      if (SHOTS) await p.screenshot({ path: path.join(SHOTS, nm.replace(/ /g, '_') + '.png') });
      const parts = await partsOf(p);
      await p.addStyleTag({ content: HIDE }); await wait(60);
      const shot = async r => r && r.w > 4 && r.h > 4 ? p.screenshot({ clip: { x: r.x, y: r.y, width: r.w, height: r.h } }) : null;
      const pb = await shot(parts.big), ps = await shot(parts.small), pk = await shot(parts.back);
      const cb = pb && await measure(pb, parts.ink, 1), cs = ps && await measure(ps, parts.ink, parts.smallOp), ck = pk && await measure(pk, parts.keyInk, 1);
      ok(s.land && s.land.day === true && cb && cs && ck && cb.p1 >= 4.5 && cs.p1 >= 4.5 && ck.p1 >= 4.5,
        nm + ': the city in the sun, and the words and the back key can be read over the day sky (contrast 4.5 or more)',
        { day: s.land && s.land.day, breath: bAt, big: cb && [cb.p1, cb.worst], small: cs && [cs.p1, cs.worst], key: ck && [ck.p1, ck.worst] });
      await p.close();
    }
  }
  ok(errs.length === 0, 'no page errors and no errors written to the console', errs.slice(0, 5));
  await b.close();
  console.log('\n' + pass + ' passed, ' + fail + ' failed');
  process.exit(fail ? 1 : 0);
})();
