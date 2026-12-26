// Carpe Diem 1114: the app fits the screen it is on.
//   node t_fit114.js PAGE.html [--prev PAGE_1113.html]
// The window's own zoom (a Mac's) is imitated as the page sees it: a window of W by H points drawn at Z is a page W/Z by H/Z.
// Sizes: a 16-inch MacBook Pro's whole window (1728 by 1050 at 110%), a 34-inch curved screen's (3440 by 1400 at 150%), the same without
// the zoom (a browser, or Windows), 1920 by 1080 and 2560 by 1300. With --prev, up to 1440 pixels every page is 1113's, box for box.
const { chromium } = require('playwright');
const path = require('path');
const file = process.argv[2], pi = process.argv.indexOf('--prev'), prev = pi > 0 ? process.argv[pi + 1] : null;
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let ok = 0, bad = 0;
const check = (name, good, more) => { if (good) { ok++; console.log('ok   ' + name); } else { bad++; console.log('FAIL ' + name + (more !== undefined ? '  ' + JSON.stringify(more) : '')); } };
const NAV = ['Home', 'Vesta', 'Agenda', 'Curriculum', 'The Library', 'Assessments', 'Ascensus', 'Candidatus'];

async function open(b, f, w, h, z, o) {
  o = o || {};
  const ctx = await b.newContext({ viewport: { width: Math.round(w / z), height: Math.round(h / z) } });
  const p = await ctx.newPage(); p.errs = [];
  p.on('pageerror', (e) => p.errs.push(String(e).slice(0, 160)));
  if (o.init) await p.addInitScript(o.init, o.arg);
  await p.goto('file://' + path.resolve(f), { waitUntil: 'load', timeout: 300000 });
  await wait(4500);
  await p.evaluate((t) => { try { cdCloseDoor(); } catch (e) {} state.themeAuto = false; state.theme = t; saveState(); applyTheme(); }, o.theme || 'day');
  await wait(900);
  return p;
}
const goTo = async (p, i) => { await p.evaluate((i) => { const b = document.querySelectorAll('.nav-bar .nav-btn'); b[i].click(); }, i); await wait(1500); };
const measure = (p) => p.evaluate(() => {
  const r = (s) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e), q = e.getBoundingClientRect(); return c.display === 'none' || !q.width ? null : { l: q.left, r: q.right, t: q.top, b: q.bottom }; };
  const W = document.documentElement.clientWidth, sc = document.querySelector('#cd-scroll');
  const app = r('.app'), out = [];
  for (const e of document.querySelectorAll('.section *')) {
    const q = e.getBoundingClientRect();
    if (q.width < 2 || q.height < 2 || (q.right <= W + 1 && q.left >= -1)) continue;
    let h = e.parentElement, cut = false; while (h && h !== document.body) { const c = getComputedStyle(h); if (/hidden|auto|scroll|clip/.test(c.overflowX)) { cut = true; break; } h = h.parentElement; }
    if (!cut && getComputedStyle(e).visibility !== 'hidden') out.push(e.tagName + '.' + String(e.className).slice(0, 30));
  }
  return { W, app, side: r('.nav-bar'), key: r('#cd-theme-fab'), note: r('#sticky-fab'), glass: r('#horo-fab'), seal: r('#cd-seal-float'), top: r('#control-cluster'), wide: Math.max(document.documentElement.scrollWidth, sc ? sc.scrollWidth - (sc.offsetWidth - sc.clientWidth) + 0 : 0), out: out.slice(0, 4) };
});

(async () => {
  const b = await chromium.launch();
  const SCREENS = [['16-inch, whole window at 110%', 1728, 1050, 1.1], ['34-inch curved, whole window at 150%', 3440, 1400, 1.5], ['34-inch curved, no zoom', 3440, 1400, 1], ['1920 by 1080', 1920, 1080, 1], ['2560 by 1300', 2560, 1300, 1], ['16-inch, whole window at 100%', 1728, 1050, 1]];
  for (const [name, w, h, z] of SCREENS) {
    const p = await open(b, file, w, h, z);
    for (const side of [true, false]) {
      await p.evaluate((s) => { state.nav = s ? 'side' : 'top'; document.body.classList.toggle('nav-side', s); }, side);
      await wait(500);
      const off = [], over = [], keys = [], bars = [];
      for (let i = 0; i < 8; i++) {
        await goTo(p, i); const m = await measure(p);
        if (Math.abs((m.app.l + m.app.r) / 2 - m.W / 2) > 1) off.push([NAV[i], Math.round((m.app.l + m.app.r) / 2 - m.W / 2)]);
        if (m.wide > m.W + 1 || m.out.length) over.push([NAV[i], m.wide, m.W, m.out]);
        for (const k of ['key', 'note', 'glass']) if (m[k] && (m[k].l < m.app.r - 28 || m[k].r > m.W)) keys.push([NAV[i], k, m[k], m.app.r]);
        if (side && m.side && (m.side.r > m.app.l + 30 || m.side.l < 0 || m.app.l - m.side.l > 380)) bars.push([NAV[i], m.side, m.app.l]);
      }
      const n = name + (side ? ', side bar' : ', bar on top') + ': ';
      check(n + 'all eight pages stand in the middle', !off.length, off);
      check(n + 'nothing outside the window', !over.length, over);
      check(n + 'the side keys keep beside the page, never over it', !keys.length, keys);
      if (side) check(n + 'the side bar keeps beside the page', !bars.length, bars);
    }
    check(name + ': no error', !p.errs.length, p.errs.slice(0, 3));
    await p.context().close();
  }

  // the panels open beside the keys that open them, whole, in the window
  for (const [name, w, h, z] of SCREENS.slice(0, 3)) for (const theme of ['day', 'night']) {
    const p = await open(b, file, w, h, z, { theme });
    for (const [what, key, panel, back] of [['Status', '#status-dot-btn', '.presence-menu-back > div', '.presence-menu-back'], ['Display', '#display-btn', '.cluster-menu-back > .cd-display-menu', '.cluster-menu-back'], ['Schedae', '#sticky-fab', '.sticky-panel-back > div', '.sticky-panel-back']]) {
      await p.evaluate((k) => document.querySelector(k).click(), key); await wait(700);
      const r = await p.evaluate(({ key, panel }) => { const g = (s) => { const q = document.querySelector(s).getBoundingClientRect(); return { l: q.left, r: q.right, t: q.top, b: q.bottom }; }; return { k: g(key), p: g(panel), W: innerWidth, H: innerHeight }; }, { key, panel });
      check(`${name}, ${theme}: ${what} opens beside its key`, r.p.l < r.k.r + 40 && r.p.r > r.k.l - 40 && r.p.r <= r.W && r.p.t >= 0 && r.p.b <= r.H + 1 && r.p.r - r.p.l < 420, r);
      await p.evaluate((s) => document.querySelector(s).click(), back); await wait(300);
    }
    await p.context().close();
  }

  // a room open over the page fills the window, and the keys go back to the window's edge
  {
    const p = await open(b, file, 3440, 1400, 1.5);
    const before = await measure(p);
    await p.evaluate(() => { try { openExt('tabula'); } catch (e) { const t = [...document.querySelectorAll('button')].find((x) => x.textContent.trim() === 'Tabula'); if (t) t.click(); } });
    await wait(3500);
    const r = await p.evaluate(() => { const g = (s) => { const e = document.querySelector(s); if (!e) return null; const q = e.getBoundingClientRect(); return q.width ? { l: q.left, r: q.right } : null; }; return { open: document.body.classList.contains('ext-open'), W: innerWidth, note: g('#sticky-fab'), key: g('#cd-theme-fab'), page: getComputedStyle(document.body).getPropertyValue('--cdf-keys').trim() }; });
    check('Tabula open over the page: the page says so', r.open, r);
    check('Tabula open over the page: the keys stand at the edge of the window', r.page === '0px' && (!r.note || r.W - r.note.r < 60), r);
    check('and they stood beside the page before', before.W - before.note.r > 200, before.note);
    await p.context().close();
  }

  // the size of the window's own zoom, with the program stood in for: it draws the page at the size asked
  const standIn = (can) => { window.__asked = []; window.__Z = 1; window.pywebview = { api: { display_zoom: (f) => { if (!can) return Promise.resolve({ ok: false, why: 'no' }); if (f != null) { window.__asked.push(f); window.__Z = f; window.__resize(f); } return Promise.resolve({ ok: true, zoom: window.__Z }); } } }; };
  for (const [name, w, h, want] of [['a 16-inch screen', 1728, 1050, 1.1], ['a 34-inch curved screen', 3440, 1400, 1.5], ['a 1920 by 1080 screen', 1920, 1010, 1.2], ['a 27-inch screen', 2560, 1370, 1.5], ['a 14-inch screen', 1512, 900, 1], ['a small window on a large screen', 1180, 820, 1]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h } }); const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
    let size = [w, h];
    await p.exposeFunction('__resize', async (f) => { await p.setViewportSize({ width: Math.round(size[0] / f), height: Math.round(size[1] / f) }); });
    await p.addInitScript(standIn, true);
    await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await wait(4500);
    await p.evaluate(() => window.dispatchEvent(new Event('pywebviewready'))); await wait(1800);
    let r = await p.evaluate(() => ({ z: window.cdSize.zoom(), asked: window.__asked, can: window.cdSize.can() }));
    check(`${name}: Auto draws at ${want * 100}%`, r.can && Math.abs(r.z - want) < 0.001 && r.asked.length <= 1, r);
    await wait(1600); r = await p.evaluate(() => window.__asked.length); check(`${name}: and stays there`, r <= 1, r);
    if (name === 'a 34-inch curved screen') {
      await p.evaluate(() => { cdCloseDoor(); document.getElementById('display-btn').click(); }); await wait(900);
      const row = () => p.evaluate(() => { const r = document.getElementById('cd-dm-size'); if (!r) return null; const m = r.closest('.cd-display-menu'); const kids = [...m.children].filter((e) => e.offsetHeight); const nav = document.getElementById('cd-dm-nav'); return { label: r.querySelector('.cd-dm-label').textContent, keys: [...r.querySelectorAll('.cd-seg')].map((b) => b.textContent + (b.classList.contains('on') ? '*' : '')), tip: r.querySelector('.cd-dm-tip').textContent, above: r.compareDocumentPosition(nav) & 4 ? 'nav below' : 'nav above', n: kids.length, once: document.querySelectorAll('#cd-dm-size').length }; });
      let d = await row();
      check('Display has Size on this screen, above Navigation', d && /Size on this screen/.test(d.label) && d.above === 'nav below' && d.once === 1, d);
      check('its keys: Auto (150%) chosen, 100%, 110%, 125%, 150%', d && d.keys.join('|') === 'Auto (150%)*|100%|110%|125%|150%', d && d.keys);
      await p.evaluate(() => [...document.querySelectorAll('#cd-dm-size .cd-seg')].find((b) => b.textContent === '125%').click()); await wait(900);
      d = await row(); r = await p.evaluate(() => [window.cdSize.zoom(), localStorage.getItem('cd.size.v1')]);
      check('125% chosen: drawn at 125%, kept, and shown as chosen', r[0] === 1.25 && r[1] === '1.25' && d.keys[3] === '125%*' && !/\*/.test(d.keys[0]), [r, d.keys]);
      await p.evaluate(() => { const m = document.querySelector('.cd-display-menu'); [...m.querySelectorAll('#cd-dm-theme .cd-seg')].find((b) => /Dark/.test(b.textContent)).click(); }); await wait(700);
      d = await row(); check('the row is still there, once, after another choice in the panel', d && d.once === 1 && d.keys.length === 5, d);
      await p.evaluate(() => { document.querySelector('.cluster-menu-back').click(); }); await wait(300);
      size = [2200, 1200]; await p.setViewportSize({ width: 1760, height: 960 }); await wait(1300);
      r = await p.evaluate(() => window.cdSize.zoom()); check('a chosen size does not follow the window', r === 1.25, r);
      await p.evaluate(() => { document.getElementById('lang-btn') ? document.getElementById('lang-btn').click() : 0; }); await wait(1500);
      const fr = await p.evaluate(() => state.lang);
      await p.evaluate(() => document.getElementById('display-btn').click()); await wait(900);
      d = await row();
      check('in French: Taille sur cet \u00e9cran, 125\u00a0%', fr === 'fr' && d && /Taille sur cet \u00e9cran/.test(d.label) && d.keys.indexOf('125\u00a0%*') === 3 && /gard\u00e9 sur cet appareil/.test(d.tip), [fr, d]);
      await p.evaluate(() => [...document.querySelectorAll('#cd-dm-size .cd-seg')][0].click()); await wait(1300);
      r = await p.evaluate(() => [window.cdSize.zoom(), window.cdSize.pref()]);
      check('Auto again: the window of 2,200 is drawn at 140%', Math.abs(r[0] - 1.4) < 0.001 && r[1] === 'auto', r);
    }
    check(`${name}: no error`, !errs.length, errs.slice(0, 3));
    await ctx.close();
  }
  // a window dragged slowly over every width: the size never goes back and forth
  {
    const ctx = await b.newContext({ viewport: { width: 1600, height: 1100 } }); const p = await ctx.newPage(); let size = [1600, 1100];
    await p.exposeFunction('__resize', async (f) => { await p.setViewportSize({ width: Math.round(size[0] / f), height: Math.round(size[1] / f) }); });
    await p.addInitScript(standIn, true);
    await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await wait(4500);
    await p.evaluate(() => window.dispatchEvent(new Event('pywebviewready'))); await wait(900);
    const worst = await p.evaluate(() => {   // the rule alone, stepped a thousand times over a window's width: asked again at the size it gave, it gives that size
      const bad = []; const iw = Object.getOwnPropertyDescriptor(window, 'innerWidth'), ih = Object.getOwnPropertyDescriptor(window, 'innerHeight'); let w = 0, h = 1100, z = 1;
      Object.defineProperty(window, 'innerWidth', { configurable: true, get: () => Math.round(w / z) }); Object.defineProperty(window, 'innerHeight', { configurable: true, get: () => Math.round(h / z) });
      const rule = (Z) => { const W = window.innerWidth * Z, H = window.innerHeight * Z; if (W < (Z > 1 ? 1692 : 1700)) return 1; const q = Math.min(1.5, W / 1600, H / 820) * 20; if (Z > 1 && Math.abs(q - Z * 20) < 0.6) return Z; return Math.max(1, Math.round(q) / 20); };
      for (w = 1600; w <= 3600; w += 1) { const seen = [z]; for (let k = 0; k < 6; k++) { const n = rule(z); if (Math.abs(n - z) < 0.01) break; z = n; seen.push(z); if (k === 5) bad.push([w, seen]); } }
      Object.defineProperty(window, 'innerWidth', iw); Object.defineProperty(window, 'innerHeight', ih); return bad.slice(0, 5);
    });
    check('every width from 1,600 to 3,600 settles on one size', !worst.length, worst);
    await ctx.close();
  }
  // a window that cannot zoom (Windows), and a browser: no row, no change
  for (const [name, init, arg] of [['a window that cannot zoom', standIn, false], ['a browser', () => {}, null]]) {
    const ctx = await b.newContext({ viewport: { width: 1920, height: 1010 } }); const p = await ctx.newPage(); await p.addInitScript(init, arg);
    await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await wait(4500);
    await p.evaluate(() => { window.dispatchEvent(new Event('pywebviewready')); cdCloseDoor(); }); await wait(900);
    await p.evaluate(() => document.getElementById('display-btn').click()); await wait(900);
    const r = await p.evaluate(() => [window.cdSize.can(), window.cdSize.zoom(), !!document.getElementById('cd-dm-size'), !!document.getElementById('cd-dm-nav')]);
    check(name + ': Display shows no size to choose, and nothing changes', r.join() === 'false,1,false,true', r);
    await ctx.close();
  }

  if (prev) {   // up to 1440 pixels every page is 1113's: every box of the eight pages, and the keys and bars
    const boxes = (p) => p.evaluate(() => { const o = []; const add = (e) => { const r = e.getBoundingClientRect(); o.push([e.tagName + '#' + e.id + '.' + String(e.className && e.className.baseVal === undefined ? e.className : '').slice(0, 30), Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]); }; document.querySelectorAll('.nav-bar, .nav-bar *, #control-cluster, #control-cluster *, body > button, .section.active, .section.active *').forEach(add); return o; });
    for (const [w, h] of [[1440, 900], [1280, 800], [1024, 768], [820, 1180], [390, 844]]) {
      const a = await open(b, file, w, h, 1), c = await open(b, prev, w, h, 1); const diff = [];
      for (let i = 0; i < 8; i++) {
        await goTo(a, i); await goTo(c, i); await wait(900);
        const x = await boxes(a), y = await boxes(c);
        if (x.length !== y.length) { diff.push([NAV[i], 'elements', x.length, y.length]); continue; }
        let n = 0, first = null; x.forEach((v, k) => { const u = y[k]; if (v[0] !== u[0] || [1, 2, 3, 4].some((q) => Math.abs(v[q] - u[q]) > 2)) { n++; first = first || [v, u]; } });
        if (n) diff.push([NAV[i], n, first]);
      }
      check(`${w} by ${h}: every page is as in 1113`, !diff.length, diff.slice(0, 3));
      await a.context().close(); await c.context().close();
    }
  }
  await b.close();
  console.log(`${ok} of ${ok + bad}`); process.exit(bad ? 1 : 0);
})();
