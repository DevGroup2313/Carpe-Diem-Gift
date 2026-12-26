// cmp.js : the plain page (scripts OFF) against the live per-door pages, the same door in the same look, pixel by pixel (Chromium)
const pw = require('/opt/node-tools/node_modules/playwright'); const fs = require('fs'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const D = '/tmp/claude-0/-home-user/4dab8124-c003-56d5-b688-8a7e2cb5f5c3/scratchpad/door115', OUT = D + '/flat/cmp'; fs.mkdirSync(OUT, { recursive: true });
const CASES = [['cd', 'mac', 'objects', 'classic', 'day', 'en'], ['cd', 'mac', 'crown', 'folio', 'night', 'fr'], ['cd', 'mac', 'line', 'folio', 'day', 'en'], ['cd', 'mac', 'tray', 'classic', 'night', 'fr'],
  ['fg', 'mac', 'shelf', 'classic', 'night', 'en'], ['fg', 'mac', 'sunrise', 'folio', 'day', 'fr'], ['fg', 'mac', 'scale', 'classic', 'day', 'fr'], ['fg', 'mac', 'raised', 'folio', 'night', 'en'],
  ['cd', 'phone', 'tray', 'classic', 'day', 'en'], ['cd', 'phone', 'objects', 'folio', 'night', 'fr'], ['fg', 'phone', 'raised', 'folio', 'night', 'fr'], ['fg', 'phone', 'shelf', 'classic', 'day', 'en']];
const SZ = { mac: [1728, 1050], phone: [390, 844] };
(async () => { const b = await pw.chromium.launch();
  const flatCtx = await b.newContext({ viewport: { width: 1800, height: 1300 }, deviceScaleFactor: 1, javaScriptEnabled: false }); const fp = await flatCtx.newPage();
  await fp.goto('file://' + D + '/flat/doors_flat.html'); await sleep(1500);
  const res = [];
  for (const [app, sz, bar, mode, theme, lang] of CASES) {
    for (const id of ['q-app-' + app, 'q-' + app + '-' + bar, 'q-' + mode, 'q-' + theme, 'q-' + lang, 'q-' + sz]) await fp.click('label[for="' + id + '"]');
    await fp.mouse.move(5, 5); await sleep(350);
    const el = await fp.$('.vwin.' + sz); const name = [app, sz, bar, mode, theme, lang].join('_');
    const box = await el.boundingBox(); await el.screenshot({ path: OUT + '/' + name + '_flat.png' });
    const ctx = await b.newContext({ viewport: { width: SZ[sz][0], height: SZ[sz][1] }, deviceScaleFactor: 1, hasTouch: sz === 'phone', isMobile: sz === 'phone' }); const p = await ctx.newPage();
    await p.goto('file://' + D + '/pv/' + app + '.html'); await p.evaluate(() => document.fonts.ready); await sleep(300);
    await p.evaluate(q => window.__look(q), { mode, theme, lang, bar }); await sleep(500); await p.mouse.move(5, 5); await sleep(200);
    await p.screenshot({ path: OUT + '/' + name + '_live.png' }); await ctx.close();
    res.push([name, Math.round(box.width) + 'x' + Math.round(box.height)]);
  }
  console.log(JSON.stringify(res)); await b.close(); })().catch(e => { console.log('ERR', e.stack.slice(0, 500)); process.exit(1); });
