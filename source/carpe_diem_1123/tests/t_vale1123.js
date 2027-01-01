// node t_vale1123.js PAGE [--shots DIR]
// Pass 1123: the elven valley's waterfalls as the owner approved them, and its houses old and quiet. The owner's words (1 January 2027):
// "Approve the valley"; "The houses and their lights are way too bright on the elven valley, please fix it, it looks really modern and
// fake"; of the family's other apps: "Yes, all four".
// - the build is 1123; the screen draws up to six falls (screen_six.py's changes are in the page);
// - the valley's block carries six cuts, the quiet houses (dimmed), its filmed falls, its Day and its still pictures; the places'
//   blocks are still the ten cities and the lake;
// - the side key opens the screen; the valley chosen by Night and by Day: its land drawn, no error of the screen, no page error.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const file = process.argv[2];
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
if (shots) fs.mkdirSync(shots, { recursive: true });
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const CITIES = ['alexandria', 'thebes', 'babylon', 'tenochtitlan', 'minoan', 'angkor', 'citadelle', 'vale', 'isle', 'city'];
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
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); } });
  await wait(1500);
  await p.evaluate(() => { state.theme = 'night'; state.lang = 'en'; applyTheme(); saveState(); });
  await wait(2000);
  const v = await p.evaluate(() => {
    let va = null; try { va = JSON.parse(document.getElementById('cd-quiet-place-vale').textContent); } catch (e) {}
    const src = [...document.querySelectorAll('script')].map((x) => x.textContent).find((t) => t.indexOf('uFa[6],uFb[6],uFd[6],uFe[6],uFf[6]') >= 0);
    return { build: window.CD_BUILD && CD_BUILD.pass, wired: !!window.cdQuiet, six: !!src, four: !!(src && src.indexOf('uFa[4],uFb[4]') >= 0),
      slice6: !!(src && src.indexOf('c=(M.cuts||[]).slice(0,6)') >= 0),
      blocks: [...document.querySelectorAll('[id^="cd-quiet-place-"]')].map((e) => e.id.replace('cd-quiet-place-', '')),
      vale: va && { cuts: (va.meta.cuts || []).length, dimmed: !!va.meta.dimmed, cut: /^data:image\/webp/.test(va.cut || ''), day: !!va.day, still: !!va.still, dstill: !!va.dstill } };
  });
  check('the build is 1123, Carpe Diem\'s wiring in place', v.build === '1123' && v.wired, v);
  check('the screen draws up to six falls (its shader and its cuts)', v.six && !v.four && v.slice6, v);
  check('the places\' blocks are the ten cities and the lake, no other', JSON.stringify(v.blocks.slice().sort()) === JSON.stringify(CITIES.concat(['lake']).sort()), v.blocks);
  check('the valley carries six falls and the quiet houses, its filmed falls, its Day and its still pictures',
    v.vale && v.vale.cuts === 6 && v.vale.dimmed && v.vale.cut && v.vale.day && v.vale.still && v.vale.dstill, v.vale);
  const fab = await p.evaluate(() => { const k = document.getElementById('cd-quiet-fab'); if (!k) return null; const r = k.getBoundingClientRect();
    return { shown: getComputedStyle(k).display !== 'none' && r.width > 0, x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
  check('the side key is shown', fab && fab.shown, fab);
  await p.mouse.click(fab.x, fab.y);
  const S = () => p.evaluate(() => { const x = cdQuiet.screen.scene(), el = document.getElementById('cd-quiet');
    return { open: x.open, land: x.land && { ready: x.land.ready, fade: x.land.fade }, day: el && el.getAttribute('data-qsc-day'), night: el && el.getAttribute('data-qsc-night'),
      place: cdQuiet.screen.place(), err: x.err || null }; });
  const ready = async (id, ms) => { const t0 = Date.now(); let s; do { await wait(250); s = await S(); } while (!(s.place === id && s.land && s.land.ready && s.land.fade >= 1) && Date.now() - t0 < ms); return s; };
  let s = await ready('alexandria', 25000);
  check('the screen opens at night on Alexandria, as before', s.open && s.place === 'alexandria' && s.night === '1' && s.land && s.land.ready, s);
  for (const look of ['night', 'day']) {
    if (look === 'day') { await p.evaluate(() => { state.theme = 'day'; applyTheme(); saveState(); }); await wait(1500); }
    const before = errs.length;
    await p.evaluate(() => cdQuiet.screen.choose('vale')); s = await ready('vale', 30000); await wait(2500); s = await S();
    check(look + ', the valley: chosen, its land drawn' + (look === 'day' ? ' in its Day look' : ''), s.place === 'vale' && s.land && s.land.ready && (look === 'day' ? s.day === '1' : s.night === '1'), s);
    check(look + ', the valley: no error of the screen', !s.err, s.err);
    check(look + ', the valley: no page error', errs.length === before, errs.slice(before));
    if (shots) await p.screenshot({ path: path.join(shots, 'v1123_' + look + '.png') });
  }
  check('no page error at all', errs.length === 0, errs);
  await b.close();
  console.log((fail ? 'FAILED ' : 'PASSED ') + pass + '/' + (pass + fail));
  process.exit(fail ? 1 : 0);
})();
