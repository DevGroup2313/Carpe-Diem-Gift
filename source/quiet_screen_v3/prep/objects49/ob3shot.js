// node ob3shot.js PAGE OUT name:query[:zoom[:press]] ...   a close look at the thing on the water, in the scene itself (DPR 2)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [page_, out, ...specs] = process.argv.slice(2);
  const W = 1280, H = 800;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const s of specs) {
    const [name, q, zoom, press] = s.split(':');
    const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto('file://' + path.resolve(page_) + '?' + (q || ''));
    await p.waitForTimeout(5500);
    const oy = await p.evaluate(() => { const r = document.querySelector('.qsc-screen'); return r ? parseFloat(getComputedStyle(r).getPropertyValue('--qsc-oy')) : 70; });
    const x = W / 2, y = H * oy / 100;
    if (zoom && +zoom > 1) { const zsteps = +zoom > 2 ? +zoom : 14; for (let i = 0; i < zsteps; i++) { await p.mouse.move(x, y); await p.mouse.wheel(0, -120); await p.waitForTimeout(60); } await p.waitForTimeout(1500); }
    const y2 = await p.evaluate(() => { const r = document.querySelector('.qsc-screen'); return r ? parseFloat(getComputedStyle(r).getPropertyValue('--qsc-oy')) : 70; });
    const box = await p.evaluate(() => { const c = document.querySelector('canvas.qsc-lamp'); if (!c) return null; const r = c.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, vis: getComputedStyle(c).visibility }; });
    let clip = box && box.w > 10 ? { x: Math.max(0, box.x - box.w * 0.6), y: Math.max(0, box.y - box.h * 0.25), width: Math.min(W, box.w * 2.2), height: Math.min(H, box.h * 1.5) } : undefined;
    if (clip) { clip.width = Math.min(clip.width, W - clip.x); clip.height = Math.min(clip.height, H - clip.y); }
    await p.screenshot({ path: path.join(out, name + '.png'), clip });
    if (press && box) {
      const cx = box.x + box.w / 2, cy = box.y + box.h * 0.42;
      await p.mouse.move(cx, cy); await p.mouse.down(); await p.waitForTimeout(160);
      await p.screenshot({ path: path.join(out, name + '_down.png'), clip });
      await p.mouse.up(); await p.waitForTimeout(260);
      await p.screenshot({ path: path.join(out, name + '_up.png'), clip });
    }
    const err = await p.evaluate(() => window.__qscErr || '');
    console.log(name, JSON.stringify(box), err ? 'QSCERR ' + err : '', errs.length ? 'ERRORS ' + errs.join(' | ').slice(0, 600) : 'ok');
    await ctx.close();
  }
  await b.close();
})();
