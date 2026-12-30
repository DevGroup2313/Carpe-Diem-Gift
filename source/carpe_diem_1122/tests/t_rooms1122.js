// node tests/t_rooms1122.js URL  (Carpe Diem served over http; NODE_PATH holding playwright)
// Takes each room's page from the app itself and checks: Tabula types without a flash (every frame recorded), and each room by Day
// and by Night has no Day panel, light edge or light small field left in Night, and no word under 3:1.
const pw = require('playwright');
const url = process.argv[2];
const ROOMS = ['tabula', 'abacus', 'slides', 'scriba', 'fontes'];
const NIGHT = () => { document.documentElement.classList.add('cd-dark'); document.body.setAttribute('data-theme', 'night'); window.postMessage({ kind: 'cd-theme-apply', dark: true }, '*'); };
const SCAN = () => {
  const L = c => { const m = (c || '').match(/[\d.]+/g); if (!m || m.length < 3) return null; const a = m.length > 3 ? +m[3] : 1; if (a < 0.35) return null; const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(+m[0]) + 0.7152 * f(+m[1]) + 0.0722 * f(+m[2]); };
  const nm = e => (e.id ? '#' + e.id : e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/)[0] : ''));
  const ground = e => { for (let x = e; x && x.nodeType === 1; x = x.parentElement) { const cs = getComputedStyle(x); if (/gradient|url/.test(cs.backgroundImage)) return null; const l = L(cs.backgroundColor); if (l !== null && (m => !m || m.length < 4 || +m[3] >= 0.6)(cs.backgroundColor.match(/[\d.]+/g))) return l; } return L(getComputedStyle(document.body).backgroundColor) ?? 1; };
  const out = { panels: [], edges: [], fields: [], faint: [] };
  for (const e of document.querySelectorAll('body *')) { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1 || r.bottom < 0 || r.top > innerHeight) continue; const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || +cs.opacity < 0.3) continue;
    const bl = L(cs.backgroundColor);
    if (bl !== null && r.width >= 280 && r.height >= 16 && bl > 0.55) out.panels.push(nm(e));
    if (bl !== null && r.width < 280 && r.height >= 12 && bl > 0.6 && !/\b(sw|swatch|cdsl-swatch)\b/.test(e.className)) out.fields.push(nm(e));
    for (const s of ['Top', 'Right', 'Bottom', 'Left']) { if (parseFloat(cs['border' + s + 'Width']) >= 1 && cs['border' + s + 'Style'] !== 'none') { const l = L(cs['border' + s + 'Color']); if (l !== null && l > 0.5) out.edges.push(nm(e) + ' ' + s); } }
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
    if (own) { const tl = L(cs.color), g = ground(e); if (tl !== null && g !== null) { const cr = (Math.max(tl, g) + 0.05) / (Math.min(tl, g) + 0.05); if (cr < 3) out.faint.push(nm(e) + ' "' + e.textContent.trim().slice(0, 20) + '" ' + cr.toFixed(2)); } } }
  return out;
};
(async () => {
  const b = await pw.chromium.launch(); let fails = 0;
  const host = await (await b.newContext()).newPage();
  await host.goto(url, { waitUntil: 'commit', timeout: 400000 });
  await host.waitForFunction(() => typeof __cdDecSrc === 'function', null, { timeout: 400000, polling: 300 });
  const pages = {}; for (const r of ROOMS) pages[r] = await host.evaluate(w => __cdDecSrc(w), r);
  for (const r of ROOMS) for (const mode of ['day', 'night']) {
    const p = await (await b.newContext({ viewport: { width: 1280, height: 800 } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 90)));
    await p.setContent(pages[r], { waitUntil: 'load' }); await p.waitForTimeout(1500);
    if (mode === 'night') { await p.evaluate(NIGHT); await p.waitForTimeout(2200); } else await p.waitForTimeout(500);
    const s = await p.evaluate(SCAN); const bad = mode === 'night' ? [...s.panels, ...s.edges, ...s.fields, ...s.faint] : s.faint;
    if (bad.length || errs.length) fails++;
    console.log((bad.length || errs.length ? 'FAIL ' : 'ok   ') + r + ' ' + mode + (bad.length ? ' ' + JSON.stringify([...new Set(bad)].slice(0, 6)) : '') + (errs.length ? ' errors ' + JSON.stringify(errs.slice(0, 2)) : ''));
    if (r === 'tabula') {
      await p.focus('#editor'); for (let i = 0; i < 34; i++) { await p.keyboard.type('A line written to fill the page.'); await p.keyboard.press('Enter'); }
      await p.waitForTimeout(1500); await p.evaluate(() => { document.scrollingElement.scrollTop = 1e7; }); await p.waitForTimeout(500);
      const cdp = await p.context().newCDPSession(p); const frames = [];
      cdp.on('Page.screencastFrame', async ev => { frames.push(ev.data); try { await cdp.send('Page.screencastFrameAck', { sessionId: ev.sessionId }); } catch (e) {} });
      await cdp.send('Page.startScreencast', { format: 'png', everyNthFrame: 1, maxWidth: 640, maxHeight: 400 }); await p.waitForTimeout(300);
      for (let i = 0; i < 30; i++) { await p.keyboard.type(i % 10 === 9 ? '\n' : 'word '); await p.waitForTimeout(120); }
      await p.waitForTimeout(400); await cdp.send('Page.stopScreencast');
      const rows = []; for (const f of frames) rows.push(await p.evaluate(async b64 => { const im = new Image(); im.src = 'data:image/png;base64,' + b64; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d'); g.drawImage(im, 0, 0); const o = []; for (let y = 0; y + 10 <= im.height; y += 10) { const d = g.getImageData(4, y, 110, 10).data; let s = 0; for (let k = 0; k < d.length; k += 4) s += 0.299 * d[k] + 0.587 * d[k + 1] + 0.114 * d[k + 2]; o.push(s / (d.length / 4)); } return o; }, f));
      let flashes = 0; for (let i = 1; i + 1 < rows.length; i++) for (let k = 0; k < rows[i].length; k++) { const a = rows[i - 1][k]; if (Math.abs(rows[i][k] - a) > 12) for (let j = i + 1; j < Math.min(rows.length, i + 8); j++) if (Math.abs(rows[j][k] - a) <= 3) { flashes++; break; } }
      if (flashes) fails++; console.log((flashes ? 'FAIL ' : 'ok   ') + 'tabula ' + mode + ' typing: ' + frames.length + ' frames, ' + flashes + ' flashing bands');
    }
    await p.context().close();
  }
  await b.close(); console.log(fails ? fails + ' failed' : 'all passed'); process.exit(fails ? 1 : 0);
})().catch(e => { console.log('FAILED', e.message); process.exit(1); });
