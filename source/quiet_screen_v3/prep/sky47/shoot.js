// shoot.js PAGE OUTDIR [spec ...]   spec: name:query  (e.g. bab_day:place=babylon  bab_night:place=babylon&night)
// Screenshots of the Quiet Screen preview, after it has settled. Working checks only (deviceScaleFactor 1).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [page_, out, ...specs] = process.argv.slice(2);
  const W = +(process.env.W || 1440), H = +(process.env.H || 900), WAIT = +(process.env.WAIT || 5000), DPR = +(process.env.DPR || 1);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const s of specs) {
    const [name, q] = s.split(':');
    const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DPR });
    const p = await ctx.newPage();
    const errs = [];
    p.on('pageerror', e => errs.push(String(e)));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto('file://' + path.resolve(page_) + '?' + (q || ''));
    await p.waitForTimeout(WAIT);
    if (process.env.EVAL) { try { console.log(name, 'eval:', JSON.stringify(await p.evaluate(process.env.EVAL))); } catch (e) { console.log(name, 'eval error', String(e)); } }
    await p.screenshot({ path: path.join(out, name + '.png') });
    console.log(name, errs.length ? 'ERRORS ' + errs.join(' | ').slice(0, 600) : 'ok');
    await ctx.close();
  }
  await b.close();
})();
