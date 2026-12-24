// Carpe Diem 1112: the Library's shelf label (the label that names a book when the pointer rests on its spine) by Day and
// by Night: pass 1110's check, carried, with the label by Night in deep navy in this pass (PREV_PAGE is build 1111).
//
// usage: node t_label112.js PAGE --prev PREV_PAGE [--shots DIR] [--size WxH]   (1440x900 unless given; 390x844 is a phone)
//
// What it checks, with the pointer resting on a real spine of the shelf (the mouse moved there, as a person would):
//  * by Day the label is the book cards' cream page (#f6efdf to #efe6d0), its little arrow in the page's colour above and
//    below, the ornament without glow;
//  * by Day every word reads at 4.5 to 1 or more on both ends of the page (the title, the author, the note), and the
//    ornament at 3 to 1 or more (a small drawing);
//  * by Day every value of the label, its words, its ornament and both its arrows is PREV_PAGE's (unchanged in 1112);
//  * by Night the label is deep navy (#1e2d4e to #131e37), its arrow the navy's colour above and below, its note the
//    lighter gold (#b39d64); every other value (the gilt edge, the shadow, the ornament and its glow, the title, the author,
//    the shape, size, type and place) is PREV_PAGE's, value for value;
//  * by Night every word reads at 4.5 to 1 or more on both ends of the navy, and the ornament at 3 to 1 or more;
//  * no colour of the label is the same by Day and by Night;
//  * the label follows the look at once, while it is shown and nobody touches anything: by hand (Light, then Dark, as the
//    theme menu sets them), and by Auto when the device turns from light to dark and back;
//  * the label stays inside the screen; no error on the page.
const path = require('path');
const { chromium } = require('playwright');
const file = process.argv[2];
const ai = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const prev = ai('--prev');
const shots = ai('--shots');
const size = (ai('--size') || '1440x900').split('x').map(Number);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let pass = 0, fail = 0;
const check = (what, ok, info) => { if (ok) { pass++; console.log('ok   ' + what); } else { fail++; console.log('FAIL ' + what + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 900) : '')); } };
if (!file || !prev) { console.log('usage: node t_label112.js PAGE --prev PREV_PAGE [--shots DIR] [--size WxH]'); process.exit(2); }

const LABEL = ['background-image', 'background-color', 'border-top-color', 'border-right-color', 'border-bottom-color', 'border-left-color', 'border-top-width', 'border-top-style', 'box-shadow', 'border-radius', 'padding-top', 'padding-right', 'padding-bottom', 'padding-left', 'max-width', 'text-align', 'z-index', 'position', 'width', 'height', 'left', 'top'];
const TEXT = ['color', 'text-shadow', 'font-family', 'font-size', 'font-style', 'font-weight', 'line-height', 'letter-spacing', 'text-transform', 'margin-top', 'margin-bottom', 'width', 'height'];
const AFTER = ['content', 'background-color', 'background-image', 'border-top-color', 'border-right-color', 'border-bottom-color', 'border-left-color', 'border-top-width', 'border-right-width', 'border-bottom-width', 'border-left-width', 'border-top-style', 'border-right-style', 'border-bottom-style', 'border-left-style', 'width', 'height', 'top', 'bottom', 'left', 'transform'];
const COLOUR = /color|background-image|box-shadow|text-shadow/;

const rgb = (s) => { const m = /rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?\)/.exec(s || ''); return m ? [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]] : null; };
const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
const contrast = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
const ends = (img) => (String(img).match(/rgba?\([^)]*\)/g) || []).map(rgb);

async function open(page) {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: size[0], height: size[1] }, hasTouch: size[0] < 600, isMobile: size[0] < 600, deviceScaleFactor: shots ? 2 : 1, colorScheme: 'light' });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(page), { waitUntil: 'load', timeout: 300000 });
  await wait(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await wait(1500);
  return { b, p, errs };
}

// the theme as the theme menu sets it (Light or Dark), then the Library
const setTheme = (p, t) => p.evaluate((t) => { state.themeAuto = false; state.theme = t; state.lang = 'en'; saveState(); applyTheme(); try { applyLang(); } catch (e) {} }, t);

// the pointer brought to rest on a spine near the middle of the screen, with room above it for the label
async function restOnSpine(p) {
  await p.mouse.move(2, 2);
  await wait(200);
  const spot = await p.evaluate(() => {
    const all = [...document.querySelectorAll('.book-spine')].filter((e) => e.offsetParent);
    if (!all.length) return null;
    const pick = (list) => list.find((e) => { const r = e.getBoundingClientRect(); return r.top > 170 && r.bottom < innerHeight - 10 && r.left > 30 && r.right < innerWidth - 30; });
    let e = pick(all);
    if (!e) { all[Math.min(2, all.length - 1)].scrollIntoView({ block: 'center', inline: 'center' }); e = pick(all) || all[Math.min(2, all.length - 1)]; }
    const r = e.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height * 0.6, title: e.getAttribute('data-cd-title') || '', n: all.length };
  });
  if (!spot) return null;
  await wait(300);
  await p.mouse.move(spot.x, spot.y, { steps: 4 });
  await wait(450);
  spot.how = 'the mouse';
  if (!(await p.evaluate(() => { const l = document.getElementById('lib-preview'); return !!l && getComputedStyle(l).display !== 'none'; }))) {
    // a phone's touch screen gives no resting pointer: the spine's own mouseenter is sent, as a tap would send it
    await p.evaluate((s) => { const e = document.elementFromPoint(s.x, s.y); const sp = e && e.closest('.book-spine'); if (sp) sp.dispatchEvent(new MouseEvent('mouseenter')); }, spot);
    await wait(450);
    spot.how = 'the spine\'s mouseenter (no resting pointer at this size)';
  }
  return spot;
}

// every computed value of the label, its words and both its arrows
const probe = (p) => p.evaluate(({ LABEL, TEXT, AFTER }) => {
  const l = document.getElementById('lib-preview');
  if (!l) return null;
  const take = (cs, list) => { const o = {}; for (const k of list) o[k] = cs.getPropertyValue(k); return o; };
  const out = { shown: getComputedStyle(l).display !== 'none' && +getComputedStyle(l).opacity > 0.9, label: take(getComputedStyle(l), LABEL) };
  for (const k of ['motif', 'title', 'author', 'note']) { const e = l.querySelector('.libp-' + k); out[k] = e ? take(getComputedStyle(e), TEXT) : null; out[k + 'Text'] = e ? e.textContent : null; }
  const had = l.classList.contains('below');
  l.classList.remove('below'); out.after = take(getComputedStyle(l, '::after'), AFTER);
  l.classList.add('below'); out.afterBelow = take(getComputedStyle(l, '::after'), AFTER);
  if (!had) l.classList.remove('below');
  const r = l.getBoundingClientRect(); out.rect = { l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom), vw: innerWidth };
  out.theme = document.body.getAttribute('data-theme');
  return out;
}, { LABEL, TEXT, AFTER });

const diffs = (a, b, only) => { const d = []; for (const part of ['label', 'motif', 'title', 'author', 'note', 'after', 'afterBelow']) { const x = a[part] || {}, y = b[part] || {}; for (const k of Object.keys(x)) { if (only && !only(k)) continue; if (x[k] !== y[k]) d.push(part + ' ' + k + ': ' + x[k] + ' | ' + y[k]); } } return d; };

async function shoot(p, name) {
  if (!shots) return;
  const r = await p.evaluate(() => { const l = document.getElementById('lib-preview'); const q = l.getBoundingClientRect(); return { x: q.left, y: q.top, w: q.width, h: q.height }; });
  const x = Math.max(0, r.x - 110), y = Math.max(0, r.y - 60), w = Math.min(size[0] - x, r.w + 220), h = Math.min(size[1] - y, r.h + 190);
  await p.screenshot({ path: path.join(shots, name + '_' + size.join('x') + '.jpg'), type: 'jpeg', quality: 88, clip: { x, y, width: w, height: h } });
}

(async () => {
  // the earlier build: its label by Day and by Night, on the same spine
  const A = await open(prev);
  const was = {};
  check('the earlier build is 1111', await A.p.evaluate(() => window.CD_BUILD && CD_BUILD.pass === '1111'));
  for (const theme of ['light', 'night']) {
    await setTheme(A.p, theme); await A.p.evaluate(() => showSection('books')); await wait(1400);
    const s = await restOnSpine(A.p);
    was[theme] = await probe(A.p); was[theme].spot = s;
    await shoot(A.p, 'f112_label_1111_' + (theme === 'light' ? 'day' : 'night'));
  }
  await A.b.close();

  const B = await open(file);
  const p = B.p;
  check('the build is 1112', await p.evaluate(() => window.CD_BUILD && CD_BUILD.pass === '1112'));
  const now = {};
  for (const theme of ['light', 'night']) {
    const tag = (theme === 'light' ? 'Day' : 'Night') + ': ';
    await setTheme(p, theme); await p.evaluate(() => showSection('books')); await wait(1400);
    const s = await restOnSpine(p);
    check(tag + 'the label shows with the pointer on a spine (' + (s ? s.title + ', by ' + s.how : 'no spine') + ')', !!s && (await probe(p)).shown);
    const q = await probe(p); now[theme] = q;
    check(tag + 'the label names the spine\'s book ("' + q.titleText + '")', !!s && q.titleText && s.title && q.titleText.replace(/\s+/g, ' ').trim() === s.title.replace(/\s+/g, ' ').trim(), [q.titleText, s && s.title]);
    check(tag + 'the label stays inside the screen', q.rect.l >= 0 && q.rect.r <= q.rect.vw, q.rect);
    check(tag + 'the label rests on the same spine as in 1111', s && was[theme].spot && s.title === was[theme].spot.title, [s && s.title, was[theme].spot && was[theme].spot.title]);
    await shoot(p, 'f112_label_1112_' + (theme === 'light' ? 'day' : 'night'));
  }
  const D = now.light, N = now.night;
  const page = ends(D.label['background-image']);
  check('Day: the label is the book cards\' cream page (#f6efdf to #efe6d0)', page.length === 2 && page[0].slice(0, 3).join() === '246,239,223' && page[1].slice(0, 3).join() === '239,230,208', D.label['background-image']);
  check('Day: the ornament has no glow', D.motif['text-shadow'] === 'none', D.motif['text-shadow']);
  check('Day: the arrow is the page\'s colour, below the label and above it', D.after['background-color'] === 'rgb(239, 230, 208)' && D.afterBelow['background-color'] === 'rgb(246, 239, 223)', [D.after['background-color'], D.afterBelow['background-color']]);
  for (const [k, min] of [['title', 4.5], ['author', 4.5], ['note', 4.5], ['motif', 3]]) {
    if (!D[k]) { check('Day: the ' + k + ' is there', k === 'note'); continue; }
    const c = rgb(D[k].color); const lo = Math.min(...page.map((e) => contrast(c, e)));
    check('Day: the ' + (k === 'motif' ? 'ornament' : k) + ' reads at ' + lo.toFixed(2) + ' to 1 on the paler end of the page (' + min + ' or more)', lo >= min, D[k].color);
  }
  for (const k of ['title', 'author', 'note', 'motif']) {
    if (!N[k]) continue;
    const c = rgb(N[k].color); const lo = Math.min(...ends(N.label['background-image']).map((e) => contrast(c, e)));
    check('Night: the ' + (k === 'motif' ? 'ornament' : k) + ' reads at ' + lo.toFixed(2) + ' to 1 on the paler end of the navy (' + (k === 'motif' ? 3 : 4.5) + ' or more)', lo >= (k === 'motif' ? 3 : 4.5), N[k].color);
  }
  const dAll = diffs(was.light, D);
  check('Day: every value of the label, its words, ornament and arrows is 1111\'s (unchanged in this pass)', dAll.length === 0, dAll);
  const navy = ends(N.label['background-image']);
  check('Night: the label is deep navy (#1e2d4e to #131e37)', navy.length === 2 && navy[0].slice(0, 3).join() === '30,45,78' && navy[1].slice(0, 3).join() === '19,30,55', N.label['background-image']);
  check('Night: the arrow is the navy\'s colour, below the label and above it', N.after['background-color'] === 'rgb(19, 30, 55)' && N.afterBelow['background-color'] === 'rgb(30, 45, 78)', [N.after['background-color'], N.afterBelow['background-color']]);
  check('Night: the note is the lighter gold (#b39d64)', !!N.note && N.note.color === 'rgb(179, 157, 100)', N.note && N.note.color);
  const CHANGED = (part, k) => (part === 'label' && k === 'background-image') || (part === 'note' && k === 'color') || ((part === 'after' || part === 'afterBelow') && k === 'background-color');
  const nRest = []; for (const part of ['label', 'motif', 'title', 'author', 'note', 'after', 'afterBelow']) { const x = was.night[part] || {}, y = N[part] || {}; for (const k of Object.keys(x)) if (!CHANGED(part, k) && x[k] !== y[k]) nRest.push([part, k, x[k], y[k]]); }
  check('Night: every other value of the label is 1111\'s (the gilt edge, the shadow, the ornament and its glow, the title, the author, the shape, size, type and place)', nRest.length === 0, nRest);
  const nWas = ends(was.night.label['background-image']);
  check('Night: the label is no longer the brown leather of 1111', nWas.length === 2 && nWas[0].slice(0, 3).join() === '36,24,19' && navy.length === 2 && navy[0].slice(0, 3).join() !== nWas[0].slice(0, 3).join(), [was.night.label['background-image'], N.label['background-image']]);
  const sameKeys = []; for (const part of ['label', 'motif', 'title', 'author', 'note', 'after', 'afterBelow']) for (const k of Object.keys(D[part] || {})) if (COLOUR.test(k) && D[part][k] === N[part][k] && !/^(none|rgba\(0, 0, 0, 0\))$/.test(D[part][k])) sameKeys.push(part + ' ' + k + ' ' + D[part][k]);
  const wanted = sameKeys.filter((x) => /^(label (background-image|border-\w+-color|box-shadow)|motif color|title color|author color|note color|after (background-color|border-(right|bottom)-color)|afterBelow (background-color|border-(left|top)-color))/.test(x));
  check('no colour of the label is drawn the same by Day and by Night', wanted.length === 0, wanted);

  // the look followed at once, the label shown and nobody touching anything
  await setTheme(p, 'light'); await p.evaluate(() => showSection('books')); await wait(1200);
  await restOnSpine(p);
  const bg = async () => (await probe(p)).label['background-image'];
  const dayBg = await bg();
  await p.evaluate(() => { state.themeAuto = false; state.theme = 'night'; saveState(); applyTheme(); });
  await wait(300);
  const handNight = await probe(p);
  check('by hand: Dark chosen with the label shown, the label is the navy at once', handNight.theme === 'night' && handNight.label['background-image'] === N.label['background-image'] && handNight.title.color === N.title.color, [handNight.theme, handNight.label['background-image']]);
  await p.evaluate(() => { state.themeAuto = false; state.theme = 'light'; saveState(); applyTheme(); });
  await wait(300);
  check('by hand: Light chosen again, the label is the cream page at once', (await bg()) === dayBg);
  await p.evaluate(() => { if (typeof window.cdThemeAuto === 'function') window.cdThemeAuto(true); });
  await wait(400);
  await p.emulateMedia({ colorScheme: 'dark' });
  await wait(700);
  const autoNight = await probe(p);
  check('Auto: the device turned dark, the label is the navy at once', autoNight.theme === 'night' && autoNight.label['background-image'] === N.label['background-image'] && autoNight.title.color === N.title.color, [autoNight.theme, autoNight.label['background-image']]);
  await p.emulateMedia({ colorScheme: 'light' });
  await wait(700);
  const autoDay = await probe(p);
  check('Auto: the device turned light again, the label is the cream page at once', autoDay.theme === 'light' && autoDay.label['background-image'] === dayBg && autoDay.title.color === D.title.color, [autoDay.theme, autoDay.label['background-image']]);
  await p.evaluate(() => { if (typeof window.cdThemeAuto === 'function') window.cdThemeAuto(false); state.theme = 'light'; saveState(); applyTheme(); });

  check('no error on the page', B.errs.length === 0, B.errs);
  await B.b.close();
  console.log('\n' + pass + ' passed, ' + fail + ' failed (' + size.join('x') + ')');
  process.exit(fail ? 1 : 0);
})().catch((e) => { console.log('FAIL the test stopped: ' + String(e).slice(0, 600)); process.exit(1); });
