// shot_card.js FILE OUT : the card stepped by hand (time under my control), pictured at rest, under the pointer, through a press's turn, by Day and Night
const { chromium } = require('playwright'); const [file, out, want] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: +(process.env.DPR || 1) }); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 300))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); });
  await p.addInitScript(() => { window.__q = []; window.requestAnimationFrame = f => { window.__q.push(f); return window.__q.length; }; window.step = (t0, n, dt) => { let t = t0; for (let i = 0; i < n; i++) { t += dt; const q = window.__q; window.__q = []; q.forEach(f => f(t)); } return t; }; });
  await p.goto('file://' + file); await p.waitForFunction(() => window.V && window.G, null, { timeout: 60000, polling: 150 }); let t = await p.evaluate(() => performance.now() + 100);
  const noscene = on => p.evaluate(o => { if (o) { window.__V = V; V = null; } else V = window.__V; }, on); const card = p.locator('#card'); await p.waitForFunction(() => G.ready(), null, { timeout: 30000, polling: 150 }); await p.addStyleTag({ content: '#nr{transition:none!important}' });
  await p.evaluate(t => step(t, 2, 40), t); t += 80; await p.waitForTimeout(700);
  const go = async (n, dt) => { await noscene(true); t = await p.evaluate(([t, n, dt]) => step(t, n, dt), [t, n, dt]); await noscene(false); t = await p.evaluate(t => step(t, 1, 32), t); };
  const snap = async n => { await card.screenshot({ path: out + '_' + n + '.png' }); };
  const W = (want || 'rest,hover,turn,night').split(',');
  await p.evaluate(() => G.set({ s: 4.3, next: 1e9 })); await go(3, 33); await p.waitForTimeout(400); await go(1, 33); if (W.includes('rest')) await snap('rest');
  if (W.includes('hover')) { const r = await p.locator('#hot').boundingBox(); await p.mouse.move(r.x + r.width * 0.8, r.y + r.height * 0.4); await go(50, 33); await snap('hover'); await p.mouse.move(5, 5); await go(60, 33); }
  if (W.includes('turn')) { await p.evaluate(() => { G.set({ s: 4.3 }); G.press(); }); for (let i = 1; i <= 9; i++) { await go(4, 31); await snap('t' + i); } console.log(JSON.stringify(await p.evaluate(() => G.state()))); await go(30, 33); await snap('t10'); console.log(JSON.stringify(await p.evaluate(() => G.state()))); }
  if (W.includes('night')) { await p.click('[data-l=night]'); await go(60, 33); await p.waitForTimeout(600); await go(2, 33); await snap('night'); await p.click('[data-s=natural]'); await go(2, 33); await p.waitForTimeout(600); await go(2, 33); await snap('night_nat'); await p.click('[data-l=day]'); await go(60, 33); await p.waitForTimeout(500); await go(2, 33); await snap('day_nat'); }
  if (W.includes('round')) { await p.evaluate(() => { G.set({ s: 6.2, next: 0 }); }); for (let i = 1; i <= 12; i++) { await go(6, 33); await snap('r' + i); } console.log(JSON.stringify(await p.evaluate(() => G.state()))); }
  if (W.includes('cost')) { const c = await p.evaluate(() => { G.press(); let t = performance.now(), o = []; for (let i = 0; i < 30; i++) { const a = performance.now(); G.draw(t / 1000 + i * 0.033, false, nt); nr.getContext('2d').getImageData(0, 0, 1, 1); o.push(performance.now() - a); } o.sort((x, y) => x - y); return [o[15], o[28]]; }); console.log('a frame of the turn costs', c.map(v => v.toFixed(1)).join(' and at most '), 'ms here'); }
  console.log('errors', errs.length, errs.slice(0, 3).join(' | ')); await b.close();
})();
