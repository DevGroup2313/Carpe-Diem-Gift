// rec.js PAGE QUERY OUT.mp4 [seconds] [fps] [warm]
// Records the Quiet Screen preview frame by frame on a virtual clock (so that a slow machine still gives a smooth film at the screen's
// own pace): the page's time, timers and animation frames are stepped by hand, each frame photographed, then joined by ffmpeg.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs'), cp = require('child_process');
(async () => {
  const [page_, query, out, secS, fpsS, warmS] = process.argv.slice(2);
  const SEC = +(secS || 8), FPS = +(fpsS || 20), WARM = +(warmS || 8);
  const W = +(process.env.W || 1280), H = +(process.env.H || 800);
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
  /* warm up: the pictures load (real time), the screen settles (virtual time) */
  for (let i = 0; i < WARM * FPS; i++) { await p.evaluate(d => window.__step(d), dt); if (i % 20 === 0) await p.waitForTimeout(60); }
  for (let i = 0; i < SEC * FPS; i++) {
    await p.evaluate(d => window.__step(d), dt);
    await p.screenshot({ path: path.join(dir, String(i).padStart(5, '0') + '.png') });
  }
  const st = await p.evaluate(() => { const s = QS.scene(); return { q: s.q, fps: s.fps, wx: s.wx, sky: s.sky47 }; });
  await b.close();
  cp.execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, '%05d.png'),
    '-vf', 'scale=' + (process.env.VW || 960) + ':-2:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', process.env.CRF || '24',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]);
  fs.rmSync(dir, { recursive: true, force: true });
  console.log(out, fs.statSync(out).size, 'bytes', JSON.stringify(st), errs.length ? 'ERRORS ' + errs.join(' | ').slice(0, 400) : 'no errors');
})();
