// rec3.js PAGE QUERY OUT.mp4 seconds fps warm   (env: ZOOM=steps, PRESS="2.0:500,5.5:180" (second:held ms), VW, CRF)
// rec.js's virtual-clock recorder, with the thing on the water pressed at given moments (and the view brought closer first)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs'), cp = require('child_process');
(async () => {
  const [page_, query, out, secS, fpsS, warmS] = process.argv.slice(2);
  const SEC = +(secS || 8), FPS = +(fpsS || 25), WARM = +(warmS || 6);
  const W = +(process.env.W || 1280), H = +(process.env.H || 800);
  const presses = (process.env.PRESS || '').split(',').filter(Boolean).map(s => s.split(':').map(Number));
  const dir = out + '.frames'; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await ctx.addInitScript(() => {
    const t0 = Date.now(); window.__vt = { V: 0 };
    performance.now = () => window.__vt.V; Date.now = () => t0 + window.__vt.V;
    let rafQ = [], rafId = 1, toQ = [], toId = 1;
    window.requestAnimationFrame = (cb) => { const id = rafId++; rafQ.push({ id, cb }); return id; };
    window.cancelAnimationFrame = (id) => { rafQ = rafQ.filter(r => r.id !== id); };
    window.setTimeout = (fn, ms, ...a) => { const id = toId++; toQ.push({ id, due: window.__vt.V + Math.max(0, +ms || 0), fn, a, every: 0 }); return id; };
    window.setInterval = (fn, ms, ...a) => { const id = toId++; const e = Math.max(1, +ms || 1); toQ.push({ id, due: window.__vt.V + e, fn, a, every: e }); return id; };
    window.clearTimeout = window.clearInterval = (id) => { toQ = toQ.filter(t => t.id !== id); };
    window.__step = (dt) => {
      window.__vt.V += dt;
      for (let g = 0; g < 2000; g++) {
        toQ.sort((x, y) => x.due - y.due); const t = toQ[0];
        if (!t || t.due > window.__vt.V) break;
        if (t.every) t.due += t.every; else toQ.shift();
        try { if (typeof t.fn === 'function') t.fn(...t.a); } catch (e) { console.error(String(e)); }
      }
      const q = rafQ; rafQ = []; for (const r of q) { try { r.cb(window.__vt.V); } catch (e) { console.error(String(e)); } }
    };
  });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(page_) + '?' + query);
  const dt = 1000 / FPS;
  for (let i = 0; i < WARM * FPS; i++) { await p.evaluate(d => window.__step(d), dt); if (i % 20 === 0) await p.waitForTimeout(60); }
  const oy = await p.evaluate(() => { const r = document.querySelector('.qsc-screen'); return r ? parseFloat(getComputedStyle(r).getPropertyValue('--qsc-oy')) : 70; });
  const zs = +(process.env.ZOOM || 0);
  for (let i = 0; i < zs; i++) { await p.mouse.move(W / 2, H * oy / 100); await p.mouse.wheel(0, -120); for (let k = 0; k < 3; k++) await p.evaluate(d => window.__step(d), dt); }
  for (let i = 0; i < 2 * FPS; i++) await p.evaluate(d => window.__step(d), dt);
  await p.mouse.move(5, 5);
  let held = null;
  for (let i = 0; i < SEC * FPS; i++) {
    const tsec = i / FPS;
    for (const [at, ms] of presses) {
      if (Math.abs(tsec - at) < 0.5 / FPS) {
        const bx = await p.evaluate(() => { const c = document.querySelector('canvas.qsc-lamp'); if (!c) return null; const r = c.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height * 0.40 }; });
        if (bx) { await p.mouse.move(bx.x, bx.y); await p.mouse.down(); held = tsec + ms / 1000; }
      }
    }
    if (held != null && tsec >= held) { await p.mouse.up(); held = null; await p.mouse.move(5, 5); }
    await p.evaluate(d => window.__step(d), dt);
    await p.screenshot({ path: path.join(dir, String(i).padStart(5, '0') + '.png') });
  }
  await b.close();
  const args = ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, '%05d.png')];
  if (process.env.AUDIO) args.push('-i', process.env.AUDIO);
  args.push('-vf', 'scale=' + (process.env.VW || 1280) + ':-2:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', process.env.CRF || '20', '-pix_fmt', 'yuv420p');
  if (process.env.AUDIO) args.push('-c:a', 'aac', '-b:a', '128k', '-shortest');
  args.push('-movflags', '+faststart', out);
  cp.execFileSync('ffmpeg', args);
  fs.rmSync(dir, { recursive: true, force: true });
  console.log(out, fs.statSync(out).size, 'bytes', errs.length ? 'ERRORS ' + errs.join(' | ').slice(0, 400) : 'no errors');
})();
