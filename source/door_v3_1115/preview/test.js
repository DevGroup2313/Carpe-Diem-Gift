// test.js : the plain page works with scripts OFF (every combination, the lift, Actual size) and its extras work with scripts ON (Chromium)
const pw = require('/opt/node-tools/node_modules/playwright'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const F = 'file:///tmp/claude-0/-home-user/4dab8124-c003-56d5-b688-8a7e2cb5f5c3/scratchpad/door115/flat/doors_flat.html';
const BARS = { cd: ['objects', 'line', 'crown', 'tray'], fg: ['shelf', 'scale', 'sunrise', 'raised'] }; let fails = 0, oks = 0;
const ok = (c, m) => { if (c) oks++; else { fails++; console.log('FAIL', m); } };
(async () => { const b = await pw.chromium.launch();
  // ---- scripts OFF ----
  let ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, javaScriptEnabled: false }); let p = await ctx.newPage(); await p.goto(F); await sleep(800);
  const click = async id => p.click('label[for="' + id + '"]', { force: true });
  for (const app of ['cd', 'fg']) for (const sz of ['mac', 'phone']) for (const lang of ['en', 'fr']) for (const bar of BARS[app]) {
    await click('q-app-' + app); await click('q-' + app + '-' + bar); await click('q-' + lang); await click('q-' + sz);
    const r = await p.evaluate(() => [...document.querySelectorAll('.copy')].filter(c => c.offsetParent !== null).map(c => c.className));
    ok(r.length === 1 && r[0].includes(['C', app, sz, bar, lang].join('-')), 'shown for ' + [app, sz, bar, lang] + ': ' + JSON.stringify(r)); }
  await click('q-app-cd'); await click('q-cd-objects'); await click('q-en'); await click('q-mac'); await sleep(200);
  for (const look of [['classic', 'day'], ['folio', 'night']]) { await click('q-' + look[0]); await click('q-' + look[1]); await sleep(150);
    const k = await p.$('.copy.C-cd-mac-objects-en .cd-door-cluster button'); const before = await k.evaluate(e => getComputedStyle(e).transform + '|' + getComputedStyle(e).boxShadow.slice(0, 40));
    await k.hover(); await sleep(700); const after = await k.evaluate(e => getComputedStyle(e).transform + '|' + getComputedStyle(e).boxShadow.slice(0, 40));
    ok(before !== after, 'the key rises when pointed at (' + look + '): ' + before + ' -> ' + after); await p.mouse.move(2, 2); await sleep(400);
    const bg = await p.evaluate(() => getComputedStyle(document.querySelector('.copy.C-cd-mac-objects-en .vbox')).backgroundColor); ok(look[1] === 'night' ? bg === 'rgb(18, 16, 19)' : bg === 'rgb(245, 245, 247)', 'ground of the look ' + look + ': ' + bg); }
  const w0 = await p.evaluate(() => document.querySelector('.vwin.mac').getBoundingClientRect().width); await click('q-zoom-full'); await sleep(200);
  const w1 = await p.evaluate(() => [document.querySelector('.vwin.mac').getBoundingClientRect().width, document.querySelector('.vscroll').scrollWidth > document.querySelector('.vscroll').clientWidth]);
  ok(w0 < 1300 && Math.round(w1[0]) === 1728 && w1[1], 'Actual size: ' + w0 + ' -> ' + JSON.stringify(w1)); await click('q-zoom-fit');
  const hgt = await p.evaluate(() => [document.documentElement.scrollHeight, document.documentElement.scrollWidth, innerWidth]); ok(hgt[0] > 700 && hgt[0] < 1400 && hgt[1] <= hgt[2], 'the page flows: height ' + hgt[0] + ', width ' + hgt[1] + ' of ' + hgt[2]);
  await ctx.close();
  // ---- scripts ON ----
  ctx = await b.newContext({ viewport: { width: 1280, height: 900 } }); p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); await p.goto(F); await sleep(800);
  const k1 = await p.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--kmac')); ok(Math.abs(+k1 - (1280 - 32) / 1728) < .003, 'exact scale ' + k1);
  await p.click('.copy.C-cd-mac-objects-en .cdx-stage'); await sleep(1700); ok(await p.evaluate(() => document.querySelector('.copy.C-cd-mac-objects-en .cdx-stage').classList.contains('cdx-up')), 'the hourglass turned');
  await p.click('.copy.C-cd-mac-objects-en .cdx-flag'); await sleep(200); ok(await p.evaluate(() => document.getElementById('q-fr').checked), 'the flag switched to French');
  await p.click('label[for="q-en"]', { force: true }); await p.click('label[for="q-cd-line"]', { force: true }); await sleep(150);
  const keys = await p.$$('.copy.C-cd-mac-line-en .cd-door-cluster button'); await keys[1].hover(); await sleep(300);
  ok(await p.evaluate(() => !!document.querySelector('.copy.C-cd-mac-line-en .cdx-mark').style.getPropertyValue('--mx')), 'the mark of the Words bar glides');
  await p.click('label[for="q-app-fg"]', { force: true }); await sleep(150); await p.click('.copy.C-fg-mac-shelf-en .cdx-stage'); await sleep(300);
  ok(await p.evaluate(() => !!document.querySelector('.copy.C-fg-mac-shelf-en canvas.cdx-sparks')), 'sparks fly from the anvil');
  await p.click('.copy.C-fg-mac-shelf-en .cd-door-cluster button'); await sleep(200); ok(await p.evaluate(() => document.getElementById('tip').className === 'on' && /In the app/.test(document.getElementById('tip').textContent)), 'a key says what it does in the app');
  ok(errs.length === 0, 'no script errors: ' + errs.join(' | '));
  console.log('passed', oks, 'failed', fails); await b.close(); })().catch(e => { console.log('ERR', e.stack.slice(0, 500)); process.exit(1); });
