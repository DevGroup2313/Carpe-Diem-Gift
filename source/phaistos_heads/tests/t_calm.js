// node t_calm.js URL : how many pictures the heads draw each second: at rest, looked at, under Minimal motion, on another page, with the window hidden from use
const { chromium } = require('playwright');
(async () => { const url = process.argv[2]; const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message.slice(0, 300)));
  await p.addInitScript(() => { window.__n = {}; const f = WebGLRenderingContext.prototype.drawArrays; WebGLRenderingContext.prototype.drawArrays = function () { const c = this.canvas, k = c && c.classList && c.classList.contains('phx-pool-cv') ? 'pool' : 'other'; window.__n[k] = (window.__n[k] || 0) + 1; return f.apply(this, arguments); }; });
  await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForFunction(() => window.__ingReady === true, null, { timeout: 90000 }); await p.waitForTimeout(3500);
  const cb = await p.$('input[type=checkbox]:visible'); if (cb) { await cb.check(); await p.waitForTimeout(200); const g = await p.$('button:has-text("I agree")'); if (g) await g.click(); await p.waitForTimeout(2000); }
  const k = p.locator('button,[role=button]').filter({ hasText: 'Opens straight away' }).first(); if (await k.count()) await k.click(); await p.waitForTimeout(3000);
  await p.evaluate(() => { state.theme = 'day'; applyTheme(); try { tourEnd(); } catch (e) {} saveState(); });
  const rate = async (name, ms = 4000) => { await p.evaluate(() => { __n = {}; }); await p.waitForTimeout(ms); const n = await p.evaluate(() => __n); console.log(name.padEnd(52), 'pool ' + ((n.pool || 0) / ms * 1000).toFixed(2) + ' a second', 'others ' + ((n.other || 0) / ms * 1000).toFixed(2)); };
  const open = async pg => { await p.mouse.move(700, 5 + Math.random() * 3); await p.evaluate(n => go(n), pg); await p.waitForTimeout(6000); };
  await open('models'); await rate('Mentes at rest (this machine has no graphics chip)');
  // as a computer with a quick chip: a picture costs 3 thousandths of a second for a million points
  await p.evaluate(() => { PhxPool.cost.c = 3; PhxPool.cost.n = 9; PhxPool.cost.at = Date.now() + 1e9; }); console.log('pace for a quick chip', JSON.stringify(await p.evaluate(() => { const o = []; for (const c of [1, 3, 10, 25, 45, 80, 200, 600]) { PhxPool.cost.c = c; o.push([c, PhxPool.pace(false, false, false), PhxPool.pace(true, true, false)]); } PhxPool.cost.c = 600; return o.map(q => q[0] + ' ms: rest ' + Math.round(q[1].budget / 1000) + 'k points, one each ' + Math.round(q[1].gap) + ' ms' + (q[1].hold ? ' (held still)' : '') + '; moving ' + Math.round(q[2].budget / 1000) + 'k'); }), null, 1));
  await p.evaluate(() => { document.body.setAttribute('data-motion', 'minimal'); }); await p.waitForTimeout(1500); await rate('Mentes under Minimal motion');
  await p.evaluate(() => { document.body.removeAttribute('data-motion'); }); await open('chat'); await rate('on the Chat page'); await open('settings'); await rate('Settings at rest');
  console.log('errors', JSON.stringify(errs)); await b.close(); })();
