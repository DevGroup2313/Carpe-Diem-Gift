// node still.js PAGE OUT.png PLACE n|d WxH DPR [x,y,w,h] : one picture of the screen, its own points
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [page_, out, place, when, size, dpr, box] = process.argv.slice(2); const [w, h] = size.split('x').map(Number);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +dpr }); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://' + path.resolve(page_) + '?place=' + place + (when === 'n' ? '&night&light=' + (process.env.LIGHT || 'moonlight') : '&light=' + (process.env.LIGHT || 'afternoon'))); await p.waitForTimeout(8000);
  const o = { path: out }; if (box) { const [x, y, cw, ch] = box.split(',').map(Number); o.clip = { x, y, width: cw, height: ch }; }
  await p.screenshot(o); console.log('ok', await p.evaluate(() => window.__qscErr || ''), errs.join('|').slice(0, 300)); await b.close();
})();
