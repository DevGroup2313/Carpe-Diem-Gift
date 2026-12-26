// node film.js PAGE OUTDIR PLACE n|d WxH DPR x,y,w,h SECONDS [FPS] [fmt]: the screen, frame by frame, its clock moved by hand (so that a slow machine films it truly)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [page_, out, place, when, size, dpr, box, secs, fps_] = process.argv.slice(2); const [w, h] = size.split('x').map(Number); const fps = +(fps_ || 30); const [x, y, cw, ch] = box.split(',').map(Number);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +dpr }); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.clock.install({ time: new Date('2026-12-25T22:00:00') });
  await p.goto('file://' + path.resolve(page_) + '?place=' + place + (when === 'n' ? '&night&light=midnight' : '&light=afternoon'));
  for (let i = 0; i < 30; i++) { await p.clock.runFor(100); await new Promise(r => setTimeout(r, 60)); }
  const n = Math.round(+secs * fps); let t = 0; const t0 = Date.now();
  for (let i = 0; i < n; i++) { const to = Math.round((i + 1) * 1000 / fps); await p.clock.runFor(to - t); t = to;
    await p.screenshot({ path: path.join(out, 'f' + String(i).padStart(4, '0') + '.jpg'), type: 'jpeg', quality: 92, clip: { x, y, width: cw, height: ch } }); }
  console.log(n, 'frames', ((Date.now() - t0) / n).toFixed(0), 'ms each', await p.evaluate(() => window.__qscErr || ''), errs.join('|').slice(0, 300)); await b.close();
})();
