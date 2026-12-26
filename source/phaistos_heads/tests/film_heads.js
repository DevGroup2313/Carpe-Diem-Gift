// node film_heads.js URL OUT_DIR PAGE day|night PLAN : the head filmed on its own clock, one picture each twenty-fourth of a second, with the hand's pointer drawn
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const [url, out, page, th, plan] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message.slice(0, 300)));
  await p.clock.install(); await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForFunction(() => window.__ingReady === true, null, { timeout: 90000 }); await p.waitForFunction(() => { const e = document.getElementById('ing-boot'); return !e || !e.offsetParent && getComputedStyle(e).display === 'none' || +getComputedStyle(e).opacity < .02; }, null, { timeout: 90000 }).catch(() => {}); await p.waitForTimeout(3500);
  const cb = await p.$('input[type=checkbox]:visible'); if (cb) { await cb.check(); await p.waitForTimeout(200); const g = await p.$('button:has-text("I agree")'); if (g) await g.click(); await p.waitForTimeout(2000); }
  const k = p.locator('button,[role=button]').filter({ hasText: 'Opens straight away' }).first(); if (await k.count()) await k.click(); await p.waitForTimeout(3000);
  await p.evaluate(t => { state.theme = t; applyTheme(); try { tourEnd(); } catch (e) {} saveState(); }, th); await p.mouse.move(700, 8); await p.evaluate(n => go(n), page); await p.waitForTimeout(7000);
  const H = () => p.evaluate(() => { const e = [...document.querySelectorAll('.phx-free')].find(x => x.offsetParent), r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }); const r = await H(); const even = v => Math.round(v / 2) * 2;
  const clip = { x: Math.round(r[0]) - 12, y: Math.round(r[1]) - 8, width: even(r[2] + 24), height: even(r[3] + 20) };
  await p.evaluate(() => { PhxPool.cost.c = 0; PhxPool.cost.n = 99; PhxPool.cost.at = Date.now() + 1e9; const c = document.createElement('div'); c.id = '__hand'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;width:26px;height:26px;transition:none'; c.innerHTML = '<svg viewBox="0 0 24 24" width="26" height="26"><path d="M5 2.5l13 11.2-6.1.7 3.4 6.6-2.9 1.4-3.3-6.7L5 20z" fill="#fff" stroke="#1b2430" stroke-width="1.3" stroke-linejoin="round"/></svg>'; document.body.appendChild(c); });
  const cdp = await p.context().newCDPSession(p); await cdp.send('Animation.enable'); await p.clock.pauseAt(new Date(await p.evaluate(() => Date.now() + 30000)));
  let n = 0, x = r[0] + r[2] * .5, y = r[1] + r[3] * .72, spent = 1200; const ease = t => t * t * (3 - 2 * t);
  const frame = async () => { const t0 = Date.now(); await cdp.send('Animation.setPlaybackRate', { playbackRate: Math.min(1, 41.667 / spent) }); await p.evaluate(([x, y]) => { const c = document.getElementById('__hand'); c.style.transform = 'translate(' + (x - 5) + 'px,' + (y - 3) + 'px)'; }, [x, y]); await p.clock.fastForward(41.667); await p.screenshot({ path: out + '/f' + String(n++).padStart(4, '0') + '.png', clip }); spent = spent * .5 + (Date.now() - t0) * .5; };
  const keyAt = q => p.evaluate(q => { const e = [...document.querySelectorAll('.phx-free')].find(x => x.offsetParent).querySelector(q), r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, q);
  for (const s of JSON.parse(plan)) { const N = s.n || 1;
    if (s.rest) for (let i = 0; i < s.rest; i++) await frame();
    if (s.to || s.key) { const q = s.key ? await keyAt(s.key) : [r[0] + s.to[0] * r[2], r[1] + s.to[1] * r[3]], a = [x, y]; for (let i = 1; i <= N; i++) { const e = ease(i / N); x = a[0] + (q[0] - a[0]) * e; y = a[1] + (q[1] - a[1]) * e; await p.mouse.move(x, y); await frame(); } }
    if (s.down) await p.mouse.down(); if (s.up) await p.mouse.up(); if (s.click) { await p.mouse.down(); await frame(); await p.mouse.up(); }
  }
  console.log(page, th, n, 'pictures', JSON.stringify(clip), 'errors', JSON.stringify(errs)); await b.close(); })();
