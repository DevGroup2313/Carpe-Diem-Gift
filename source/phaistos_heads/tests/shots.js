// node shots.js URL OUT WxH[@dpr] day|night 'JSON steps' : [{go:"blend"},{shot:"name"},{press:[x,y]},{key:"in"},{hover:[x,y]},{drag:[x0,y0,x1,y1]},{stage:1},{place:"concord"},{wait:ms},{crop:sel}]
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const [url, out, size, th, js] = process.argv.slice(2); const [wh, dp] = size.split('@'); const [w, h] = wh.split('x').map(Number); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +(dp || 1) })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message.slice(0, 300))); p.on('console', m => { if (/PhxPool/.test(m.text())) errs.push(m.text().slice(0, 600)); });
  await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForFunction(() => window.__ingReady === true, null, { timeout: 90000 }); await p.waitForTimeout(3500);
  const cb = await p.$('input[type=checkbox]:visible'); if (cb) { await cb.check(); await p.waitForTimeout(200); const g = await p.$('button:has-text("I agree")'); if (g) await g.click(); await p.waitForTimeout(2000); }
  const k = p.locator('button,[role=button]').filter({ hasText: 'Opens straight away' }).first(); if (await k.count()) await k.click(); await p.waitForTimeout(3500);
  await p.evaluate((t) => { state.theme = t; applyTheme(); try { tourEnd(); } catch (e) {} saveState(); }, th); await p.waitForTimeout(1500);
  if (!/coarse/.test(process.argv[7] || '')) await p.evaluate(() => { try { PhxPool.cost.best = 1; } catch (e) {} });   // the finest still picture: this machine has no graphics chip
  const HOST = () => { const s = document.querySelector('.phx-cityview'); if (s) return s; return [...document.querySelectorAll('.phx-free,.phx-pool-slot')].map(x => x.classList.contains('phx-free') ? x : x.parentNode).find(x => x.offsetParent); };
  const box = async () => p.evaluate((f) => { const e = eval('(' + f + ')')(); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }, HOST.toString());
  for (const s of JSON.parse(js)) {
    if (s.go) { await p.mouse.move(w - 5, 5 + (Date.now() % 9)); await p.waitForTimeout(150); await p.evaluate((n) => { go(n); }, s.go); for (let i = 0; i < 60; i++) { await p.waitForTimeout(400); const ok = await p.evaluate((f) => { const e = eval('(' + f + ')')(); return !!(e && e.classList.contains('phx-city')); }, HOST.toString()); if (ok) break; } await p.waitForTimeout(1500); }
    if (s.wait) await p.waitForTimeout(s.wait);
    const r = await box();
    if (s.press) { await p.mouse.click(r[0] + s.press[0], r[1] + s.press[1]); await p.waitForTimeout(s.t || 2600); }
    if (s.hover) { await p.mouse.move(r[0] + s.hover[0], r[1] + s.hover[1], { steps: 4 }); await p.waitForTimeout(600); }
    if (s.drag) { await p.mouse.move(r[0] + s.drag[0], r[1] + s.drag[1]); await p.mouse.down(); await p.mouse.move(r[0] + s.drag[2], r[1] + s.drag[3], { steps: 12 }); await p.mouse.up(); await p.waitForTimeout(s.t || 1800); }
    if (s.key) { await p.evaluate(([f, k]) => { const e = eval('(' + f + ')')(); e.querySelector('.phx-cv-key[data-k="' + k + '"]').click(); }, [HOST.toString(), s.key]); await p.waitForTimeout(s.t || 1800); }
    if (s.place) { await p.evaluate(([f, k]) => { const e = eval('(' + f + ')')(); const a = e.__phxCity; a.go(a.places().find(x => x.id === k)); }, [HOST.toString(), s.place]); await p.waitForTimeout(s.t || 2600); }
    if (s.stage) { await p.evaluate((f) => { eval('(' + f + ')')().__phxCity.stage(); }, HOST.toString()); await p.waitForTimeout(s.t || 2600); }
    if (s.eval) console.log(JSON.stringify(await p.evaluate(s.eval)));
    if (s.shot) { const q = await box(); const c = s.full || !q ? undefined : { x: Math.max(0, q[0] - 14), y: Math.max(0, q[1] - 14), width: Math.min(w, q[2] + 28), height: Math.min(h - Math.max(0, q[1] - 14), q[3] + 28) }; await p.screenshot({ path: out + '/' + s.shot + '.png', clip: c }); }
  }
  console.log(th, 'errors', JSON.stringify(errs.slice(0, 4))); await b.close(); })();
