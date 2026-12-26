// node walk.js URL OUT day|night : from Mentes into the walkable Babylon and back
const { chromium } = require('playwright');
(async () => { const [url, out, th] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message.slice(0, 300)));
  await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForFunction(() => window.__ingReady === true, null, { timeout: 90000 }); await p.waitForTimeout(3500);
  const cb = await p.$('input[type=checkbox]:visible'); if (cb) { await cb.check(); await p.waitForTimeout(200); const g = await p.$('button:has-text("I agree")'); if (g) await g.click(); await p.waitForTimeout(2000); }
  const k = p.locator('button,[role=button]').filter({ hasText: 'Opens straight away' }).first(); if (await k.count()) await k.click(); await p.waitForTimeout(3000);
  await p.evaluate(t => { state.theme = t; applyTheme(); try { tourEnd(); } catch (e) {} saveState(); }, th); await p.mouse.move(700, 8); await p.evaluate(() => go('models')); await p.waitForTimeout(5000);
  await p.locator('.phx-cv-walk:visible').first().click();
  const seen = async () => p.evaluate(() => { const w = document.getElementById('ingWalk'); if (!w) return null; const r = w.getBoundingClientRect(), bk = [...w.querySelectorAll('button')].map(x => (x.textContent || '').trim().slice(0, 40)).filter(Boolean); return { at: [r.left, r.top, r.width, r.height].map(Math.round), open: !!(window.IngWalk && IngWalk.isOpen && IngWalk.isOpen()), z: getComputedStyle(w).zIndex, pos: getComputedStyle(w).position, bk, quiet: !!(document.getElementById('ingQuiet') || {}).offsetParent, fr: [...w.querySelectorAll('iframe')].length }; });
  for (const ms of [1500, 30000]) { await p.waitForTimeout(ms); console.log(ms, JSON.stringify(await seen())); }
  await p.screenshot({ path: out + '/walk_' + th + '.png' });
  const fr = p.frames().filter(f => f !== p.mainFrame()); console.log('frames', fr.length); for (const f of fr) { try { const t = await f.evaluate(() => [...document.querySelectorAll('button')].filter(x => x.offsetParent).map(x => (x.getAttribute('aria-label') || x.textContent || '').trim().slice(0, 40))); console.log('keys', JSON.stringify(t)); } catch (e) { console.log('frame', e.message.slice(0, 80)); } }
  // back
  let done = false; for (const f of fr) { const q = f.locator('button', { hasText: 'Back to Phaistos' }).first(); if (await q.count()) { await q.evaluate(e => e.click()); done = true; break; } }
  if (!done) { const q = p.locator('#ingWalk button', { hasText: 'Back to Phaistos' }).first(); if (await q.count()) { await q.click({ timeout: 8000 }).catch(e => console.log(e.message.slice(0, 120))); done = true; } }
  await p.waitForTimeout(6000); console.log('back pressed', done, JSON.stringify(await seen()), 'page', await p.evaluate(() => (document.querySelector('.section.active') || {}).id)); await p.screenshot({ path: out + '/walk_back_' + th + '.png' });
  console.log('errors', JSON.stringify(errs)); await b.close(); })();
