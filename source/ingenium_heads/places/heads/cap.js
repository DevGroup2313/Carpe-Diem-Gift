// cap.js OUT : the four heads as the built app shows them: each text with its place and type, the keys, and every canvas and picture in them
const pw = require('playwright'), fs = require('fs'); const OUT = process.argv[2];
(async () => {
  const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }); ctx.setDefaultNavigationTimeout(240000); const p = await ctx.newPage();
  await p.goto('http://127.0.0.1:8193/ingenium.html'); await p.waitForFunction(() => window.__ingReady === true, null, { timeout: 240000, polling: 250 }); await p.waitForTimeout(800);
  await p.evaluate(() => { const k = document.getElementById('introEnter'); if (k) k.click(); try { tourEnd(); } catch (e) {} try { state.theme = 'day'; applyTheme(); } catch (e) {} }); const R = {};
  for (const [pg, sel] of [['guide', '#page-guide .ihx-plaque.ihx-guide'], ['settings', '#page-settings .ihx-plaque.ihx-settings'], ['instrumenta', '#page-instrumenta section.skh.oa-head'], ['build', '#page-build section.skh']]) {
    await p.evaluate((pg) => { try { tourEnd(); } catch (e) {} go(pg); window.scrollTo(0, 0); }, pg); await p.mouse.move(700, 860, { steps: 2 }); await p.waitForTimeout(3500);
    R[pg] = await p.evaluate((sel) => { const h = document.querySelector(sel); if (!h) return null; const B = h.getBoundingClientRect(), out = { box: [B.width, B.height], texts: [], media: [], cls: h.className };
      const vis = (e) => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return r.width > 2 && r.height > 2 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
      for (const e of h.querySelectorAll('*')) { const r = e.getBoundingClientRect(), s = getComputedStyle(e), rel = [Math.round(r.left - B.left), Math.round(r.top - B.top), Math.round(r.width), Math.round(r.height)];
        if (/^(CANVAS|IMG|SVG|svg)$/.test(e.tagName)) { if (vis(e) && r.width > 30) out.media.push({ tag: e.tagName, cls: String(e.className.baseVal || e.className), box: rel, w: e.width && e.width.baseVal ? 0 : e.width, h: e.height && e.height.baseVal ? 0 : e.height, par: e.parentElement.className }); continue; }
        const own = [...e.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => n.textContent.trim()).join(' '); if (own && vis(e)) out.texts.push({ t: own.slice(0, 300), tag: e.tagName, cls: e.className, box: rel, font: s.fontFamily.slice(0, 60), size: s.fontSize, weight: s.fontWeight, lh: s.lineHeight, ls: s.letterSpacing, tt: s.textTransform, color: s.color, bg: s.backgroundColor, bi: s.backgroundImage.slice(0, 120), br: s.borderRadius, pad: s.padding }); }
      return out; }, sel); }
  fs.writeFileSync(OUT, JSON.stringify(R, null, 1)); for (const k in R) console.log(k, R[k] && R[k].cls, '\n  ' + (R[k] ? R[k].texts.map((t) => JSON.stringify([t.t.slice(0, 120), t.cls && String(t.cls).slice(0, 30), t.box, t.size, t.weight])).join('\n  ') : ''), '\n  media', R[k] ? JSON.stringify(R[k].media).slice(0, 900) : ''); await b.close();
})();
