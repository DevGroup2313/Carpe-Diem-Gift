// Pass 1096: the Quiet Screen, version 3, in Carpe Diem: the scene drawn by the graphics chip, the elven night in Carpe Diem's
// colours, the landscape on the far shore, the sound key, and everything the app's wiring (pass 1062) did before.
// usage: node t_quiet96.js PAGE [--expect-bug] [--shots DIR]
// With --expect-bug (on build 1095) it checks the old state: version 2, no landscape, no sound key.
// The test machine has no graphics chip: its browser draws WebGL in software, which the screen refuses (it paints a still
// scene instead, as it should on a real device without one). So that the drawn scene can be tested here, the page's
// canvases are made to accept the software drawing (the flag failIfMajorPerformanceCaveat is dropped); --no-gl leaves it,
// and then the still painted scene is checked instead.
const { chromium } = require('playwright');
const path = require('path');
const file = process.argv[2];
const expectBug = process.argv.includes('--expect-bug');
const noGl = process.argv.includes('--no-gl');
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const DOVE = '\u{1F54A}';

(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  if (!noGl) await ctx.addInitScript(() => {
    const gc = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (k, o) { if (/webgl/.test(k) && o) { o = Object.assign({}, o); delete o.failIfMajorPerformanceCaveat; } return gc.call(this, k, o); };
  });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await p.waitForTimeout(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await p.waitForTimeout(1500);
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); saveState(); });
  await p.waitForTimeout(2500);

  const v = await p.evaluate(() => ({ v: window.QuietScreen && QuietScreen.v, wired: !!window.cdQuiet, land: !!document.getElementById('cd-quiet-land'),
    sound: !!(window.QuietScreen && QuietScreen.words && QuietScreen.words.sound) }));
  if (expectBug) {
    check('the old screen: version 2 of the shared module, wired', v.v === 2 && v.wired, v);
    check('the old screen: no landscape and no sound key', !v.land && !v.sound, v);
    check('no page error', errs.length === 0, errs);
    console.log(pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
  }
  check('the shared module is version 3, and Carpe Diem\'s wiring is in place', v.v === 3 && v.wired, v);
  const meta = await p.evaluate(() => { try { const L = JSON.parse(document.getElementById('cd-quiet-land').textContent);
    return { ok: /^data:image\/jpeg;base64,/.test(L.land) && /^data:image\/jpeg;base64,/.test(L.lights) && /^data:image\/png;base64,/.test(L.mask) && /^data:image\/jpeg;base64,/.test(L.glow),
      az: L.meta.az, el: L.meta.el, size: L.meta.size, bytes: document.getElementById('cd-quiet-land').textContent.length }; } catch (e) { return { err: String(e) }; } });
  check('the landscape travels in the page: four pictures and their measures', meta.ok && meta.az && meta.el && meta.size, meta);
  check('the landscape block is not heavy (under 2 MB)', meta.bytes > 100000 && meta.bytes < 2e6, meta.bytes);

  // the side key: the dove, and it opens the screen
  const fab = await p.evaluate(() => { const k = document.getElementById('cd-quiet-fab'); if (!k) return null; const r = k.getBoundingClientRect();
    return { g: k.textContent, shown: getComputedStyle(k).display !== 'none' && r.width > 0, x: r.left + r.width / 2, y: r.top + r.height / 2, label: k.getAttribute('aria-label') }; });
  check('the side key shows the dove and is named', fab && fab.shown && fab.g.indexOf(DOVE) >= 0 && fab.label === 'Quiet screen', fab);
  await p.mouse.click(fab.x, fab.y);
  await p.waitForTimeout(600);
  const o = await p.evaluate(() => { const el = document.getElementById('cd-quiet'); if (!el) return null;
    const t = (id) => { const n = document.getElementById(id); return n ? n.textContent : null; };
    return { open: cdQuiet.isOpen(), hidden: el.hasAttribute('hidden'), v: el.getAttribute('data-qsc-v'), world: el.getAttribute('data-qsc-world'), night: el.getAttribute('data-qsc-night'),
      label: el.getAttribute('aria-label'), big: t('cd-quiet-big'), back: t('cd-quiet-back'), sound: t('cd-quiet-sound'), focus: document.activeElement && document.activeElement.id,
      sky: el.style.getPropertyValue('--qsc-sky-hi'), light: el.style.getPropertyValue('--qsc-light'), z: getComputedStyle(el).zIndex }; });
  check('the side key opens the screen: version 3, the elven night, by night', o && o.open && !o.hidden && o.v === '3' && o.world === 'elven' && o.night === '1', o);
  check('the words are the same: its name, "Nothing needs doing right now.", the way back; focus on the way back',
    o && o.label === 'Quiet screen' && o.big === 'Nothing needs doing right now.' && o.back === 'I am ready to come back' && o.focus === 'cd-quiet-back', o);
  check('the sound key is there: "♪ Soft sound"', o && /Soft sound/.test(o.sound || ''), o && o.sound);
  check('Carpe Diem\'s colours for version 3 (the night sky in its navy, the lantern\'s light)', o && o.sky === '#040a14' && o.light === '#fff0cf', o);

  // the drawn scene: the graphics chip draws it, and the landscape comes in on the far shore
  let s = null;
  for (let i = 0; i < 30; i++) { s = await p.evaluate(() => cdQuiet.screen.scene()); if (noGl || (s.land && s.land.ready && s.land.fade >= 1)) break; await p.waitForTimeout(500); }
  if (noGl) {
    check('without the graphics chip: the still painted scene, no landscape', s && !s.gl, s);
  } else {
    check('the scene is drawn by the graphics chip', s && s.gl, s);
    check('the landscape is loaded and has come in', s && s.land && s.land.ready && !s.land.failed && s.land.fade >= 1, s && s.land);
    check('the landscape is drawn sharp over its band', s && s.overlay && s.overlay.ok && s.overlay.h > 20 && s.overlay.frames > 0, s && s.overlay);
  }
  if (shots) await p.screenshot({ path: shots + '/quiet96_night.png' });
  // what it looks like: the band of the landscape is not empty, and the screen is dim
  const px = await p.evaluate(async () => {
    const c = document.querySelector('#cd-quiet canvas'); if (!c) return null; return { w: c.width, h: c.height };
  });
  check('a canvas is there', !!px || noGl, px);
  const shot = await p.screenshot();
  const stat = await p.evaluate(async (b64) => {
    const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height).data; let sum = 0; for (let i = 0; i < d.length; i += 4) sum += 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2];
    return { mean: sum / (d.length / 4) };
  }, shot.toString('base64'));
  check('the screen is dim (mean brightness under 60 of 255)', stat.mean < 60, stat);

  // day: the same night at the blue hour
  await p.evaluate(() => { state.theme = 'light'; applyTheme(); saveState(); });
  await p.waitForTimeout(1500);
  const d = await p.evaluate(() => { const el = document.getElementById('cd-quiet'); return { night: el.getAttribute('data-qsc-night'), sky: el.style.getPropertyValue('--qsc-sky-hi') }; });
  check('by day: the blue hour, in Carpe Diem\'s colours', d.night === '0' && d.sky === '#0f2138', d);
  if (shots) await p.screenshot({ path: shots + '/quiet96_day.png' });

  // Esc: closed, focus back on the side key
  await p.keyboard.press('Escape');
  await p.waitForTimeout(400);
  const c = await p.evaluate(() => ({ open: cdQuiet.isOpen(), hidden: document.getElementById('cd-quiet').hasAttribute('hidden'), focus: document.activeElement && document.activeElement.id }));
  check('Esc closes it, and focus goes back to the side key', !c.open && c.hidden && c.focus === 'cd-quiet-fab', c);

  // French
  await p.evaluate(() => { state.lang = 'fr'; try { applyLanguage && applyLanguage(); } catch (e) {} saveState(); });
  await p.evaluate(() => cdQuiet.open());
  await p.waitForTimeout(500);
  const f = await p.evaluate(() => ({ big: document.getElementById('cd-quiet-big').textContent, back: document.getElementById('cd-quiet-back').textContent,
    sound: document.getElementById('cd-quiet-sound').textContent, label: document.getElementById('cd-quiet').getAttribute('aria-label') }));
  check('in French: its name, its words, its way back and the sound key', f.label === 'Écran calme' && /^Rien ne demande/.test(f.big) && f.back === 'Revenir au bureau' && /Son doux/.test(f.sound), f);
  await p.evaluate(() => cdQuiet.close());
  await p.evaluate(() => { state.lang = 'en'; try { applyLanguage && applyLanguage(); } catch (e) {} saveState(); });

  // Minimal motion holds the scene still
  await p.evaluate(() => document.body.setAttribute('data-motion', 'minimal'));
  await p.evaluate(() => cdQuiet.open());
  await p.waitForTimeout(800);
  const m = await p.evaluate(() => ({ still: document.getElementById('cd-quiet').getAttribute('data-qsc-still'), small: document.getElementById('cd-quiet-small').textContent }));
  check('Minimal motion: the scene holds still, and the words are the short ones', m.still === '1' && m.small === 'Stay as long as you like.', m);
  await p.evaluate(() => cdQuiet.close());
  await p.evaluate(() => document.body.removeAttribute('data-motion'));

  // the key in the Now card at Vesta opens it too
  // (Vesta's page draws its parts again now and then: the key must be back in the same frame each time)
  const way = await p.evaluate(() => { showSection('focus'); return new Promise((r) => { const seen = []; let n = 0;
    const t = setInterval(() => { const k = document.querySelector('.cd-quiet-way'); seen.push(k ? k.textContent : null); if (++n >= 40) { clearInterval(t); r(seen); } }, 100); }); });
  check('the Now card\'s key is there, with the dove, and stays there while Vesta draws its parts again', way.slice(5).every((x) => x && x.indexOf(DOVE) >= 0), way);

  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close();
  process.exit(fail ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
