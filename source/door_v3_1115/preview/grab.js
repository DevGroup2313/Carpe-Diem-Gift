// grab.js OUT.json : the dressed door of each app, bar and language, taken from the live per-door pages at each size (Chromium)
const pw = require('/opt/node-tools/node_modules/playwright'); const fs = require('fs'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const D = '/tmp/claude-0/-home-user/4dab8124-c003-56d5-b688-8a7e2cb5f5c3/scratchpad/door115';
const BARS = { cd: ['objects', 'line', 'crown', 'tray'], fg: ['shelf', 'scale', 'sunrise', 'raised'] }, SIZES = { mac: [1728, 1050], phone: [390, 844] };
(async () => { const b = await pw.chromium.launch(); const out = {};
  await Promise.all(Object.entries(SIZES).flatMap(([sz, [w, h]]) => ['cd', 'fg'].map(async app => {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, hasTouch: sz === 'phone', isMobile: sz === 'phone' }); const p = await ctx.newPage();
    await p.goto('file://' + D + '/pv/' + app + '.html'); await p.evaluate(() => document.fonts.ready); await sleep(400);
    for (const lang of ['en', 'fr']) for (const bar of BARS[app]) {
      await p.evaluate(([bar, lang]) => window.__look({ bar, lang }), [bar, lang]); await sleep(250); await p.evaluate(() => document.fonts.ready);
      const r = await p.evaluate(() => { const d = document.getElementById('cd-door'); d.querySelectorAll('canvas.cdx-sparks').forEach(c => c.remove());
        const o = document.documentElement.scrollWidth > innerWidth + 1; return { html: d.outerHTML, cls: d.className, over: o }; });
      out[[app, sz, bar, lang].join('.')] = r; }
    await ctx.close(); })));
  fs.writeFileSync(process.argv[2], JSON.stringify(out)); const ks = Object.keys(out); console.log(ks.length, 'doors;', 'sizes (KB):', ks.map(k => k + ' ' + Math.round(out[k].html.length / 1024) + (out[k].over ? ' OVER' : '')).join(', '));
  await b.close(); })().catch(e => { console.log('ERR', e.stack.slice(0, 400)); process.exit(1); });
