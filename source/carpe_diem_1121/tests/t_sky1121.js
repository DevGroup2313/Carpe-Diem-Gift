// Carpe Diem 1121: the Quiet Screen's real sky (sky/patch_qs52_sky.py) on Carpe Diem's own page.
// usage: node t_sky1121.js URL_OF_CARPE_DIEM_HTML OUT_DIR
// Checks, by Day and by Night: the screen opens and carries the real sky; by Day the panel's Day sky choice takes both ways; no errors.
const pw = require('/opt/node-tools/node_modules/playwright');
const [URL0, OUT] = process.argv.slice(2);
let bad = 0, good = 0; const say = (ok, what, d) => { if (ok) good++; else bad++; console.log((ok ? 'right' : 'WRONG') + ': ' + what + (ok ? '' : '  ' + (d || ''))); };
(async () => {
  const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
  await ctx.addInitScript(() => { const gc = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, o) { if (o && typeof o === 'object') { o = Object.assign({}, o); delete o.failIfMajorPerformanceCaveat; } return gc.call(this, t, o); }; });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await p.goto(URL0, { waitUntil: 'load', timeout: 300000 }); await p.waitForTimeout(8000);
  const set = t => p.evaluate(t => { try { state.themeAuto = false; state.theme = t; saveState(); applyTheme(); } catch (e) {} }, t);
  for (const t of ['day', 'night']) {
    await set(t); await p.waitForTimeout(2500);
    await p.evaluate(() => { try { window.cdQuiet.close(); } catch (e) {} window.cdQuiet.open(); }); await p.waitForTimeout(9000);
    const st = await p.evaluate(() => ({ open: window.cdQuiet.isOpen(), sky: !!document.getElementById('qsc-sky-data') }));
    say(st.open && st.sky, 'by ' + t + ': the Quiet Screen opens and carries the real sky', JSON.stringify(st));
    await p.screenshot({ path: OUT + '/cd_qs_' + t + '.png' });
    if (t === 'day') for (const v of ['true', 'app']) {
      await p.evaluate(() => { const k = [...document.querySelectorAll('button')].find(x => /view and its light/i.test((x.getAttribute('aria-label') || '') + ' ' + (x.title || '') + ' ' + x.textContent)); if (k) k.click(); });
      await p.waitForTimeout(1200);
      const r = await p.evaluate((v) => { const k = document.querySelector('[data-qsc-cfg="ds"][data-qsc-v="' + v + '"]'); if (!k) return 'none'; k.click(); return k.getAttribute('aria-pressed'); }, v);
      say(r === 'true', 'by day: the panel takes the Day sky ' + v, r);
      await p.evaluate(() => { const c = [...document.querySelectorAll('button')].find(x => /^close$/i.test(x.getAttribute('aria-label') || '')); if (c) c.click(); });
      await p.waitForTimeout(3500); await p.screenshot({ path: OUT + '/cd_qs_day_' + v + '.png' });
    }
    await p.evaluate(() => { try { window.cdQuiet.close(); } catch (e) {} }); await p.waitForTimeout(800);
  }
  say(errs.length === 0, 'no page error', errs.slice(0, 3).join(' | '));
  console.log(good + ' right, ' + bad + ' wrong'); await b.close(); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
