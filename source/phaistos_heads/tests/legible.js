// node legible.js URL [WxH] [day,night] [pages] : how well each word of the heads reads over the city, wherever the city has been dragged.
// The ink is hidden, the picture behind each line of words is taken, and its contrast with the ink is measured point by point (WCAG's own formula).
// Shown: the contrast that 95 points in 100 reach, at the worst of nine bearings. (PY: a Python with numpy and Pillow, for legible.py.)
const { chromium } = require('playwright'); const { execFileSync } = require('child_process'); const fs = require('fs');
(async () => { const [url, size = '1440x900', looks = 'day,night', pages = 'models,blend,guide,settings'] = process.argv.slice(2); const [W, H] = size.split('x').map(Number);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await (await b.newContext({ viewport: { width: W, height: H } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message.slice(0, 300)));
  await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForFunction(() => window.__ingReady === true, null, { timeout: 90000 }); await p.waitForTimeout(3500);
  const cb = await p.$('input[type=checkbox]:visible'); if (cb) { await cb.check(); await p.waitForTimeout(200); const g = await p.$('button:has-text("I agree")'); if (g) await g.click(); await p.waitForTimeout(2000); }
  const k = p.locator('button,[role=button]').filter({ hasText: 'Opens straight away' }).first(); if (await k.count()) await k.click(); await p.waitForTimeout(3000);
  await p.addStyleTag({ content: 'html.__ink .phx-free .phx-eyebrow,html.__ink .phx-free .phx-title,html.__ink .phx-free .page-title,html.__ink .phx-free .lede,html.__ink .phx-free .phx-lede,html.__ink .phx-free .bx-hint,html.__ink .phx-free .phx-hint,html.__ink .phx-free .rm-hint,html.__ink .phx-free .bx-count,html.__ink .phx-free .rm-says,html.__ink .phx-free .eyebrow{color:transparent !important;-webkit-text-fill-color:transparent !important;text-shadow:none !important}' });
  let bad = 0, n = 0;
  for (const th of looks.split(',')) for (const page of pages.split(',')) {
    await p.evaluate(t => { state.theme = t; applyTheme(); try { tourEnd(); } catch (e) {} saveState(); }, th); await p.mouse.move(W / 2, 8 + Math.random() * 6); await p.evaluate(x => go(x), page); await p.waitForTimeout(6000);
    const worst = {};
    for (let i = 0; i < 9; i++) {
      await p.mouse.move(W / 2 + i * 3, 8); await p.evaluate(i => { const h = [...document.querySelectorAll('.phx-free')].find(x => x.offsetParent), a = h.__phxCity; a.look(-9, 0, 1, true); a.look(-9 + 0, 0, 1, true); if (!h.__span) { a.look(-9, 0, 1, true); const lo = a.view().a; a.look(9, 0, 1, true); h.__span = [lo, a.view().a]; } a.look(h.__span[0] + (h.__span[1] - h.__span[0]) * i / 8, 0, 1, true); }, i);
      await p.waitForTimeout(1300);
      const T = await p.evaluate(() => { const h = [...document.querySelectorAll('.phx-free')].find(x => x.offsetParent), out = []; h.querySelectorAll('.phx-eyebrow,.eyebrow,.phx-title,.page-title,.lede,.phx-lede,.bx-hint,.phx-hint,.rm-hint,.rm-says,.bx-count').forEach(e => { if (!e.offsetParent || !e.textContent.trim() || e.closest('.tr-now')) return; const r = document.createRange(); r.selectNodeContents(e); const c = getComputedStyle(e), q = [...r.getClientRects()].filter(q => q.width > 8 && q.height > 4).map(q => [q.left, q.top, q.width, q.height]); out.push({ n: (e.className || e.tagName).toString().split(' ')[0], ink: c.color, px: parseFloat(c.fontSize), op: +c.opacity, q }); }); document.documentElement.classList.add('__ink'); return out; });
      await p.waitForTimeout(260); const png = require('path').join(require('os').tmpdir(), 'phx_ink.png'); await p.screenshot({ path: png }); await p.evaluate(() => document.documentElement.classList.remove('__ink'));
      const R = JSON.parse(execFileSync(process.env.PY || 'python3', [__dirname + '/legible.py', png], { input: JSON.stringify(T) }).toString());
      R.forEach(x => { if (!worst[x.n] || x.c < worst[x.n].c) worst[x.n] = { ...x, i }; });
    }
    for (const x of Object.values(worst)) { const need = x.px >= 24 ? 3 : 4.5, ok = x.c >= need; n++; if (!ok) bad++; console.log((ok ? 'ok   ' : 'LOW  ') + th.padEnd(6) + page.padEnd(9) + x.n.padEnd(14) + ' contrast ' + x.c.toFixed(1) + ' (needs ' + need + ') at bearing ' + x.i + ' of 8, ink ' + x.ink); }
  }
  console.log(size, n - bad, 'read well,', bad, 'too faint; errors', JSON.stringify(errs)); await b.close(); })();
