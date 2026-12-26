// st.js PAGE JOBS.json : several pictures; a job {out,place,when,size,dpr,box,light,wx,q,touch}
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [page_, jobs] = process.argv.slice(2); const J = JSON.parse(fs.readFileSync(jobs, 'utf8'));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const j of J) {
    const [w, h] = j.size.split('x').map(Number); const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: j.dpr || 1, hasTouch: !!j.touch });
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 160)); });
    if (j.wx) await p.addInitScript(wx => { const g = Storage.prototype.getItem; Storage.prototype.getItem = function (k) { const v = g.call(this, k); if (/^qsc-ctl-/.test(k)) { let o = {}; try { o = JSON.parse(v || '{}') || {}; } catch (e) { } o.wx = wx; return JSON.stringify(o); } return v; }; }, j.wx);
    await p.goto('file://' + path.resolve(page_) + '?place=' + j.place + (j.when === 'n' ? '&night&light=' + (j.light || 'moonlight') : '&light=' + (j.light || 'afternoon')) + (j.q || '')); await p.waitForTimeout(j.wait || 8000);
    for (const c of j.click || []) { await p.click(c); await p.waitForTimeout(900); } const o = { path: j.out }; if (j.box) { const [x, y, cw, ch] = j.box; o.clip = { x, y, width: cw, height: ch }; }
    await p.screenshot(o); console.log(path.basename(j.out), await p.evaluate(() => window.__qscErr || 'ok'), errs.join('|').slice(0, 300)); await ctx.close();
  }
  await b.close();
})();
