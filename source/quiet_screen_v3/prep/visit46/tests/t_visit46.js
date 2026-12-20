// The Quiet Screen 4.6: the visit. On the preview page with every city and the visit's pictures
// (python3 make_preview.py PREVIEW.html places=DIR visit=DIR):
// the key is there only on a place that can be visited, beside the place's key, with its words in English, French and Haitian
// Creole; pressed, the cover comes, then the picture, by Day or by Night as the app is, and it follows the app's look at once;
// the back key and Esc give the screen back (Esc puts the card away first), focus comes back to the key, and nothing of the
// visit is left drawn; About opens and closes the card, whose words scroll with no bar; the keys and the wheel come closer and go
// back, a drag looks round and stays inside the picture, a double press comes closer; the grass moves and the sky does not; by
// Night the stars twinkle; held still, nothing moves; with nothing touched it rests, and a press wakes it; Tab stays inside it;
// without the graphics chip the picture still shows; on a phone everything is inside the screen; and no page errors.
//   node tests/t_visit46.js PREVIEW.html [--shots DIR]
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const args = process.argv.slice(2);
const FILE = args[0] && path.resolve(args[0]);
const SHOTS = args.indexOf('--shots') >= 0 ? args[args.indexOf('--shots') + 1] : null;
if (!FILE || !fs.existsSync(FILE)) { console.log('usage: node tests/t_visit46.js PREVIEW.html [--shots DIR]'); process.exit(2); }
if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });
let pass = 0, fail = 0;
const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (d !== undefined ? '  ' + String(typeof d === 'string' ? d : JSON.stringify(d)).slice(0, 400) : '')); c ? pass++ : fail++; };
const wait = ms => new Promise(z => setTimeout(z, ms));
const GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb'];
const VS = p => p.evaluate(() => QS.visit.state());
async function ready(p, ms) { const t0 = Date.now(); let s; do { await wait(150); s = await VS(p); } while (!(s && s.ready) && Date.now() - t0 < (ms || 9000)); return s; }
async function settle(p, ms) { const t0 = Date.now(); let s, a = null; do { await wait(120); s = await VS(p); if (a && Math.abs(s.z - s.tz) < 1e-3 && Math.abs(s.cx - a.cx) < 0.05 && Math.abs(s.cy - a.cy) < 0.05) break; a = s; } while (Date.now() - t0 < (ms || 3000)); return s; }
// the mean colour of a part of the screen, and how much two pictures of it differ (read in the page from two screenshots)
async function region(p, clip) { const b = (await p.screenshot({ clip })).toString('base64');
  return p.evaluate(async b64 => { const bl = await (await fetch('data:image/png;base64,' + b64)).blob(), im = await createImageBitmap(bl);
    const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height).data; let r = 0, g = 0, bb = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; bb += d[i + 2]; }
    const n = d.length / 4; return { mean: [r / n, g / n, bb / n].map(Math.round), b64: b64 }; }, b); }
async function differ(p, a, b) { return p.evaluate(async ([a, b]) => { async function px(b64) { const im = await createImageBitmap(await (await fetch('data:image/png;base64,' + b64)).blob());
    const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0); return x.getImageData(0, 0, c.width, c.height).data; }
  const A = await px(a), B = await px(b); let s = 0, n = 0; for (let i = 0; i < A.length; i += 4) { s += Math.abs(A[i] - B[i]) + Math.abs(A[i + 1] - B[i + 1]) + Math.abs(A[i + 2] - B[i + 2]); n++; } return s / n; }, [a, b]); }

(async () => {
  const b = await chromium.launch({ args: GL });
  const errs = [];
  const open = async (q, vp, extra) => { const ctx = await b.newContext(Object.assign({ viewport: vp || { width: 1200, height: 800 }, deviceScaleFactor: 1 }, extra || {}));
    const p = await ctx.newPage(); p.on('pageerror', e => errs.push(e.message)); await p.goto('file://' + FILE + q, { waitUntil: 'load' }); await wait(1800); return [ctx, p]; };
  const key = p => p.evaluate(() => { const k = document.getElementById('qp-visit'), pk = document.getElementById('qp-place');
    return k ? { text: k.textContent, shown: !!(k.offsetParent && !k.hidden), afterPlace: !!(pk && pk.parentNode.nextElementSibling === k), raised: /inset/.test(getComputedStyle(k).boxShadow) } : null; });

  // ---------------- the key: only where the place can be visited ----------------
  let [ctx, p] = await open('?place=alexandria');
  let k = await key(p);
  ok(k && !k.shown, 'on Alexandria, which cannot be visited, there is no visit key', k);
  await p.evaluate(() => QS.choose('citadelle')); await wait(900);
  k = await key(p);
  ok(k && k.shown && k.text === 'Visit La Citadelle' && k.afterPlace && k.raised, 'on La Citadelle the key says "Visit La Citadelle", beside the place\'s key, raised like the others', k);
  if (SHOTS) await p.screenshot({ path: SHOTS + '/1_key_day.png' });
  // ---------------- opening: the cover, then the picture by Day ----------------
  await p.click('#qp-visit');
  let w = await p.evaluate(() => { const l = document.getElementById('qp-vis'), s = l && l.querySelector('.qsc-vis-say'); return { here: !!l, say: s ? s.textContent : null, label: l ? l.getAttribute('aria-label') : null }; });
  ok(w.here && /^Opening La Citadelle/.test(w.say || '') && w.label === 'La Citadelle', 'pressed, the visit opens with its cover: "Opening La Citadelle…"', w);
  let s = await ready(p);
  ok(s.ready && !s.failed && s.look === 'day' && s.gl && s.place === 'citadelle', 'its Day picture is drawn by the graphics chip', s);
  const chrome = await p.evaluate(() => { const f = id => { const e = document.getElementById(id); if (!e) return null; const r = e.getBoundingClientRect(); return { t: e.textContent.trim(), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), vis: getComputedStyle(e).visibility }; };
    return { back: f('qp-vis-back'), about: f('qp-vis-about'), minus: f('qp-vis-minus'), plus: f('qp-vis-plus'), fit: f('qp-vis-fit'), hint: document.querySelector('.qsc-vis-hint').textContent,
      focus: document.activeElement && document.activeElement.id, labels: ['qp-vis-minus', 'qp-vis-plus', 'qp-vis-fit'].map(i => document.getElementById(i).getAttribute('aria-label')) }; });
  ok(chrome.back && chrome.back.t === 'Back to the Quiet screen' && chrome.back.x <= 20 && chrome.back.y <= 20, 'the back key, top left: "Back to the Quiet screen"', chrome.back);
  ok(chrome.about.t === 'About La Citadelle' && chrome.about.y > 700 && chrome.plus.w === 46 && chrome.plus.h === 46 && chrome.minus.x < chrome.plus.x && chrome.plus.x < chrome.fit.x && chrome.about.x < chrome.minus.x,
    'at the foot, in a row: About La Citadelle, then the round keys −, + and the whole view', [chrome.about, chrome.minus, chrome.plus, chrome.fit]);
  ok(chrome.labels.join('|') === 'Further|Closer|Back to the whole view', 'the round keys are named for those who hear the screen', chrome.labels);
  ok(chrome.hint === 'Drag to look around. Scroll or pinch to come closer.' && chrome.focus === 'qp-vis-back', 'the hint, and focus on the back key', chrome);
  const behind = await p.evaluate(() => [...document.getElementById('qp').children].filter(n => !n.classList.contains('qsc-vis')).map(n => n.hasAttribute('inert') && n.getAttribute('aria-hidden') === 'true'));
  ok(behind.length && behind.every(Boolean), 'the screen\'s own parts behind it are out of reach', behind);
  const sc = await p.evaluate(() => QS.scene());
  ok(sc.resting === true && !sc.breathing, 'the scene under it rests', { resting: sc.resting, breathing: sc.breathing });
  if (SHOTS) await p.screenshot({ path: SHOTS + '/2_visit_day.png' });
  // ---------------- the grass moves in the wind; the sky does not ----------------
  const grass = { x: 300, y: 560, width: 300, height: 140 }, skyR = { x: 900, y: 60, width: 220, height: 120 };
  await wait(1300); // the picture's own fade in is over
  const g1 = await region(p, grass), k1 = await region(p, skyR); await wait(700); const g2 = await region(p, grass), k2 = await region(p, skyR);
  const dg = await differ(p, g1.b64, g2.b64), dk = await differ(p, k1.b64, k2.b64);
  ok(dg > 1.2 && dk < 0.6, 'the grass moves in the wind, and the sky stays still', { grass: dg.toFixed(2), sky: dk.toFixed(2) });
  // ---------------- the keys: closer, further, the whole view; the wheel; a drag; a double press ----------------
  await p.click('#qp-vis-plus'); s = await settle(p);
  ok(Math.abs(s.tz - 1.25) < 1e-6 && s.z > 1.24, '+ comes closer (×1.25)', s.tz);
  await p.click('#qp-vis-plus'); await p.click('#qp-vis-plus'); s = await settle(p);
  ok(Math.abs(s.tz - 1.953125) < 1e-6, 'and again', s.tz);
  await p.click('#qp-vis-minus'); s = await settle(p);
  ok(Math.abs(s.tz - 1.5625) < 1e-6, '− goes back (×0.8)', s.tz);
  for (let i = 0; i < 12; i++) await p.click('#qp-vis-plus', { delay: 5 }); s = await settle(p);
  ok(Math.abs(s.tz - 4) < 1e-6, 'it comes no closer than four times', s.tz);
  await p.click('#qp-vis-fit'); s = await settle(p);
  ok(s.tz === 1 && Math.abs(s.cx - 825) < 1 && Math.abs(s.cy - 525) < 1, 'the whole view key brings it all back', s);
  await p.mouse.move(900, 200); await p.mouse.wheel(0, -400); s = await settle(p);
  ok(s.tz > 1.6 && s.cx > 825 && s.cy < 525, 'the wheel comes closer about the place under the pointer', { tz: s.tz, cx: s.cx, cy: s.cy });
  const before = s; await p.mouse.move(600, 400); await p.mouse.down(); await p.mouse.move(500, 360, { steps: 6 }); await p.mouse.move(400, 330, { steps: 6 }); await p.mouse.up(); s = await settle(p);
  ok(s.cx > before.cx + 50 && s.cy > before.cy + 10, 'a drag looks round', { from: [before.cx, before.cy], to: [s.cx, s.cy] });
  ok(!s.hint, 'the hint goes once she has looked round', s.hint);
  await p.mouse.move(600, 400); await p.mouse.down(); await p.mouse.move(2000, 2000, { steps: 10 }); await p.mouse.up(); s = await settle(p, 4000);
  const kz = s.k0 * s.z, hw = s.w / (2 * kz), hh = s.h / (2 * kz);
  ok(s.cx - hw >= -0.5 && s.cy - hh >= -0.5 && s.cx + hw <= s.iw + 0.5 && s.cy + hh <= s.ih + 0.5, 'it never looks past the picture\'s edges', { cx: s.cx, cy: s.cy, hw, hh });
  await p.click('#qp-vis-fit'); s = await settle(p);
  await p.mouse.dblclick(800, 300); s = await settle(p);
  ok(Math.abs(s.tz - 2) < 1e-6, 'a double press comes closer there (×2)', s.tz);
  await p.mouse.dblclick(800, 300); await p.mouse.dblclick(800, 300); s = await settle(p);
  ok(s.tz === 1, 'and, close already, back to the whole view', s.tz);
  // ---------------- the keyboard: arrows, + and − , 0; Tab stays inside ----------------
  await p.focus('#qp-vis-back');
  await p.keyboard.press('+'); s = await settle(p); const z1 = s.tz;
  await p.keyboard.press('ArrowRight'); s = await settle(p); const cx1 = s.cx;
  await p.keyboard.press('0'); s = await settle(p);
  ok(Math.abs(z1 - 1.25) < 1e-6 && cx1 > 825 && s.tz === 1, 'the keys + and 0, and the arrows, move the view', { z1, cx1, z: s.tz });
  const tabs = []; for (let i = 0; i < 9; i++) { await p.keyboard.press('Tab'); tabs.push(await p.evaluate(() => { const a = document.activeElement; return a ? (a.id || a.className) : null; })); }
  ok(tabs.every(t => /qp-vis/.test(t)) && new Set(tabs).size >= 5, 'Tab goes round the visit\'s own keys, never behind it', tabs);
  // ---------------- the card ----------------
  await p.click('#qp-vis-about'); await wait(500);
  let c = await p.evaluate(() => { const card = document.getElementById('qp-vis-card'), i = card.querySelector('.qsc-vis-in'), r = card.getBoundingClientRect();
    return { shown: !card.hidden, exp: document.getElementById('qp-vis-about').getAttribute('aria-expanded'), title: card.querySelector('h2').textContent, sub: card.querySelector('.qsc-vis-sub').textContent,
      paras: [...card.querySelectorAll('.qsc-vis-p')].map(x => x.textContent), notes: [...card.querySelectorAll('.qsc-vis-note')].map(x => x.textContent),
      scrolls: i.scrollHeight > i.clientHeight + 20, bar: i.offsetWidth - i.clientWidth, box: [r.left, r.top, r.right, r.bottom].map(Math.round), focus: document.activeElement === i,
      bg: getComputedStyle(card).backgroundImage }; });
  ok(c.shown && c.exp === 'true' && c.title === 'La Citadelle' && c.sub === 'Citadelle Laferrière, above Milot, in the north of Haiti', 'About opens the card: its title and the line under it', c);
  ok(c.paras.length === 8 && /^La Citadelle stands on the mountain called Bonnet à l’Évêque/.test(c.paras[0]) && /365 cannons/.test(c.paras[4]) && /World Heritage Site/.test(c.paras[7]),
    'its eight paragraphs, as checked at their source', c.paras.map(x => x.slice(0, 40)));
  ok(c.notes.length === 2 && /not a photograph/.test(c.notes[0]) && /Wikipedia/.test(c.notes[1]), 'its closing notes: an imagined view, and its sources', c.notes);
  ok(c.scrolls && c.bar === 0 && c.focus, 'its words scroll, with no bar, and the keys can scroll them', { scrolls: c.scrolls, bar: c.bar, focus: c.focus });
  ok(c.box[0] >= 12 && c.box[1] >= 70 && c.box[3] <= 800 - 76, 'the card sits under the back key and above the keys at the foot', c.box);
  const sb = await p.evaluate(() => { const i = document.querySelector('#qp-vis-card .qsc-vis-in'); i.scrollTop = 10000; return i.scrollTop > 0; });
  ok(sb, 'it scrolls to its end');
  if (SHOTS) await p.screenshot({ path: SHOTS + '/3_card_day.png' });
  await p.keyboard.press('Escape'); await wait(300);
  c = await p.evaluate(() => ({ card: !document.getElementById('qp-vis-card').hidden, open: QS.visit.isOpen(), focus: document.activeElement && document.activeElement.id }));
  ok(!c.card && c.open && c.focus === 'qp-vis-about', 'Esc puts the card away first; the visit stays, focus on About', c);
  await p.click('#qp-vis-about'); await wait(200); await p.click('#qp-vis-about'); await wait(200);
  c = await p.evaluate(() => ({ card: !document.getElementById('qp-vis-card').hidden, exp: document.getElementById('qp-vis-about').getAttribute('aria-expanded') }));
  ok(!c.card && c.exp === 'false', 'About opens and closes the card', c);
  // ---------------- Night, at once, while it is open ----------------
  const d1 = await region(p, { x: 0, y: 0, width: 1200, height: 800 });
  await p.evaluate(() => setNight(true)); await wait(1500); s = await VS(p);
  const n1 = await region(p, { x: 0, y: 0, width: 1200, height: 800 });
  ok(s.look === 'night' && s.ready && n1.mean[0] + n1.mean[1] + n1.mean[2] < (d1.mean[0] + d1.mean[1] + d1.mean[2]) * 0.6, 'the app\'s Night comes at once: the Night picture', { look: s.look, day: d1.mean, night: n1.mean });
  const nightKeys = await p.evaluate(() => { const r = document.getElementById('qp'); return { day: r.getAttribute('data-qsc-day'), back: getComputedStyle(document.getElementById('qp-vis-back')).color }; });
  ok(nightKeys.day === '0', 'and its keys take the Night look', nightKeys);
  const st1 = await region(p, { x: 760, y: 40, width: 400, height: 220 }); await wait(900); const st2 = await region(p, { x: 760, y: 40, width: 400, height: 220 });
  const dst = await differ(p, st1.b64, st2.b64);
  ok(dst > 0.05, 'by Night the stars twinkle', dst.toFixed(3));
  if (SHOTS) await p.screenshot({ path: SHOTS + '/4_visit_night.png' });
  await p.click('#qp-vis-about'); await wait(500);
  if (SHOTS) await p.screenshot({ path: SHOTS + '/5_card_night.png' });
  await p.evaluate(() => setNight(false)); await wait(1200); s = await VS(p);
  ok(s.look === 'day', 'and the Day comes back at once', s.look);
  // ---------------- held still; resting; waking ----------------
  await p.evaluate(() => setStill(true)); await wait(800);
  const h1 = await region(p, grass); await wait(600); const h2 = await region(p, grass);
  const dh = await differ(p, h1.b64, h2.b64);
  ok(dh < 0.3, 'held still, nothing moves', dh.toFixed(3));
  await p.evaluate(() => setStill(false));
  // ---------------- back: the key, and Esc ----------------
  await p.keyboard.press('Escape'); await wait(200); // the card, if open
  await p.click('#qp-vis-back'); await wait(400);
  let after = await p.evaluate(() => ({ open: QS.visit.isOpen(), layer: !!document.getElementById('qp-vis'), canvases: document.querySelectorAll('.qsc-vis-cv').length, screen: QS.isOpen(),
    focus: document.activeElement && document.activeElement.id, inert: [...document.getElementById('qp').children].some(n => n.hasAttribute('inert')) }));
  ok(!after.open && !after.layer && after.canvases === 0 && after.screen && after.focus === 'qp-visit' && !after.inert,
    'the back key gives the Quiet Screen back: nothing of the visit is left, focus on its key, the screen\'s keys in reach', after);
  await p.click('#qp-visit'); s = await ready(p);
  ok(s.ready, 'it opens again', s.ready);
  await p.keyboard.press('Escape'); await wait(400);
  after = await p.evaluate(() => ({ open: QS.visit.isOpen(), screen: QS.isOpen(), layer: !!document.getElementById('qp-vis') }));
  ok(!after.open && after.screen && !after.layer, 'Esc gives the Quiet Screen back (and leaves it open)', after);
  await p.click('#qp-visit'); await ready(p);
  await p.evaluate(() => QS.close()); await wait(300);
  after = await p.evaluate(() => ({ open: QS.visit.isOpen(), screen: QS.isOpen(), layer: !!document.getElementById('qp-vis') }));
  ok(!after.open && !after.screen && !after.layer, 'closing the Quiet Screen closes the visit too', after);
  await ctx.close();

  // ---------------- by Night from the first; resting and waking ----------------
  [ctx, p] = await open('?night&place=citadelle&rest=1500');
  await p.click('#qp-visit'); s = await ready(p);
  ok(s.look === 'night' && s.ready, 'opened by Night, it shows the Night picture', s.look);
  await wait(2600); s = await VS(p);
  ok(s.rested && !s.drawing, 'with nothing touched it rests, and draws no more', { rested: s.rested, drawing: s.drawing });
  await p.mouse.click(700, 300); await wait(200); s = await VS(p);
  ok(!s.rested && s.drawing, 'a press wakes it', { rested: s.rested, drawing: s.drawing });
  await ctx.close();

  // ---------------- French and Haitian Creole ----------------
  for (const [lang, kk, back, about, hint, title] of [
    ['fr', 'Visiter la Citadelle', 'Retour à l’écran calme', 'À propos de la Citadelle', 'Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher.', 'La Citadelle'],
    ['ht', 'Vizite Sitadèl la', 'Retounen nan ekran kalm', 'Konsènan Sitadèl la', 'Glise pou gade toupatou. Woule oswa pense pou pwoche.', 'Sitadèl la']]) {
    [ctx, p] = await open('?place=citadelle&lang=' + lang);
    k = await key(p);
    await p.click('#qp-visit'); await ready(p); await p.click('#qp-vis-about'); await wait(300);
    const t = await p.evaluate(() => ({ back: document.getElementById('qp-vis-back').textContent, about: document.getElementById('qp-vis-about').textContent,
      hint: document.querySelector('.qsc-vis-hint').textContent, title: document.querySelector('#qp-vis-card h2').textContent, paras: document.querySelectorAll('#qp-vis-card .qsc-vis-p').length,
      fit: document.getElementById('qp-vis-fit').getAttribute('aria-label') }));
    ok(k.text === kk && t.back === back && t.about === about && t.hint === hint && t.title === title && t.paras === 8, 'in ' + (lang === 'fr' ? 'French' : 'Haitian Creole') + ': the key, the back key, About, the hint and the card', { key: k.text, t });
    if (SHOTS && lang === 'ht') await p.screenshot({ path: SHOTS + '/6_card_ht.png' });
    await ctx.close();
  }

  // ---------------- each app's own look: Ingenium, Carpe Diem, the Forge, Phaistos, Clavis ----------------
  for (const app of ['', 'carpe', 'forge', 'phaistos', 'clavisWisteria']) {
    for (const night of [false, true]) {
      [ctx, p] = await open((night ? '?night&' : '?') + 'place=citadelle#' + app);
      await p.click('#qp-visit'); s = await ready(p); await p.click('#qp-vis-about'); await wait(450);
      const lookOf = await p.evaluate(() => { const c = getComputedStyle(document.getElementById('qp-vis-card')), k = getComputedStyle(document.getElementById('qp-vis-back'));
        return { card: c.backgroundImage.slice(0, 90), ink: c.color, key: k.backgroundImage.slice(0, 90), keyInk: k.color }; });
      ok(s.ready && s.look === (night ? 'night' : 'day') && lookOf.ink !== lookOf.card, (app || 'ingenium') + (night ? ' by Night' : ' by Day') + ': the visit in the app\'s own look', lookOf);
      if (SHOTS) await p.screenshot({ path: SHOTS + '/7_' + (app || 'ingenium') + (night ? '_night' : '_day') + '.png' });
      await ctx.close();
    }
  }

  // ---------------- a phone, upright; a phone's touch ----------------
  [ctx, p] = await open('?place=citadelle', { width: 390, height: 844 }, { hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
  await p.click('#qp-visit'); s = await ready(p); await p.click('#qp-vis-about'); await wait(450);
  const fitIn = await p.evaluate(() => ['qp-vis-back', 'qp-vis-about', 'qp-vis-minus', 'qp-vis-plus', 'qp-vis-fit', 'qp-vis-card'].map(id => { const r = document.getElementById(id).getBoundingClientRect(); return [id, Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; }));
  ok(fitIn.every(([id, l, t, r, bt]) => l >= 0 && t >= 0 && r <= 390 && bt <= 844), 'on a phone every part is inside the screen', fitIn);
  const ov = await p.evaluate(() => { const c = document.getElementById('qp-vis-card').getBoundingClientRect(), a = document.getElementById('qp-vis-about').getBoundingClientRect(); return c.bottom <= a.top; });
  ok(ov, 'and the card stays above the keys', ov);
  if (SHOTS) await p.screenshot({ path: SHOTS + '/8_phone.png' });
  await ctx.close();

  // ---------------- without the graphics chip ----------------
  [ctx, p] = await open('?nogl&place=citadelle');
  await p.click('#qp-visit'); s = await ready(p);
  const flat = await region(p, { x: 0, y: 0, width: 1200, height: 800 });
  ok(s.ready && !s.gl && flat.mean.some(v => v > 30), 'without the graphics chip the picture still shows (still)', { ready: s.ready, gl: s.gl, mean: flat.mean });
  await ctx.close();

  ok(errs.length === 0, 'no page errors', errs.slice(0, 5));
  await b.close();
  console.log('\n' + pass + ' passed, ' + fail + ' failed');
  process.exit(fail ? 1 : 0);
})();
