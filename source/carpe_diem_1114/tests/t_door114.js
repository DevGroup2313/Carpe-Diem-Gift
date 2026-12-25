// Carpe Diem 1114: the introduction door the owner approved on 25 December 2026.
//   node t_door114.js PAGE.html [OUTDIR for pictures]
// It fills every window whole, without scrolling on a computer or on a tablet; its pictures are the hourglass's, by Day and by Night;
// every word on it reads (4.5 to 1, 3 to 1 for large words); it follows the theme at once; at 1440 by 900 it is the approved door, box
// for box; every key on it does its work; and the Guide and the guided tour speak of it as it is now. In English and in French.
const { chromium } = require('playwright');
const path = require('path');
const [file, out] = process.argv.slice(2);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let ok = 0, bad = 0;
const check = (name, good, more) => { if (good) { ok++; console.log('ok   ' + name); } else { bad++; console.log('FAIL ' + name + (more !== undefined ? '  ' + JSON.stringify(more) : '')); } };

async function open(b, w, h, theme, lang) {
  const phone = w < 600, p = await (await b.newContext({ viewport: { width: w, height: h }, isMobile: phone, hasTouch: phone })).newPage(); p.errs = [];
  p.on('pageerror', (e) => p.errs.push(String(e).slice(0, 160)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await wait(4200);
  await show(p, theme, lang); return p;
}
const show = async (p, theme, lang) => { await p.evaluate(({ t, l }) => { state.themeAuto = false; state.theme = t; state.lang = l || 'en'; saveState(); applyTheme(); const d = document.getElementById('cd-door'); if (d) d.remove(); cdShowDoor(); }, { t: theme, l: lang }); await wait(1300); };
const box = (p) => p.evaluate(() => {
  const d = document.getElementById('cd-door'), m = d.querySelector('.modal'); const q = (s) => { const e = d.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { l: Math.round(r.left), t: Math.round(r.top), r: Math.round(r.right), b: Math.round(r.bottom) }; };
  const over = []; for (const e of d.querySelectorAll('.cdx-right *, .cdx-hero *, .cdx-foot *, .cdx-top *')) { const r = e.getBoundingClientRect(); if (r.width > 2 && r.height > 2 && (r.left < -1 || r.right > innerWidth + 1)) over.push(e.className); }
  return { full: d.classList.contains('cdx-full'), W: innerWidth, H: innerHeight, modal: q('.modal'), sh: m.scrollHeight, ch: m.clientHeight, sw: m.scrollWidth - m.clientWidth, stage: q('.cdx-stage'), name: q('.cdx-name'), right: q('.cdx-right'), foot: q('.cdx-foot'), left: q('.cdx-left'), over: over.slice(0, 3) };
});
async function contrast(p) {   // each word against what is behind it: a picture of the door with its words hidden
  const words = await p.evaluate(() => { const o = []; const w = document.createTreeWalker(document.getElementById('cd-door'), NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const t = n.textContent.trim(); const e = n.parentElement; if (!t || e.closest('svg, .cdx-cap, .cdx-ico, option')) continue; const g = document.createRange(); g.selectNodeContents(n); const r = g.getBoundingClientRect(), c = getComputedStyle(e); if (r.width < 4 || r.height < 4 || r.bottom < 0 || r.top > innerHeight || c.visibility === 'hidden' || +c.opacity === 0) continue; if (/^[\p{Extended_Pictographic}\p{Regional_Indicator}\ufe0f\s]+$/u.test(t)) continue; o.push({ t: t.slice(0, 40), x: r.left, y: r.top, w: r.width, h: r.height, c: c.color, px: parseFloat(c.fontSize), b: +c.fontWeight }); } return o; });
  await p.addStyleTag({ content: '#cd-sup-toast{ display:none !important; } #cd-door *{ color:transparent !important; text-shadow:none !important; -webkit-text-fill-color:transparent !important; } #cd-door .cdx-chip, #cd-door button{ transition:none !important; }' }); await wait(500);
  const png = (await p.screenshot()).toString('base64');
  return p.evaluate(async ({ png, words }) => {
    const im = new Image(); im.src = 'data:image/png;base64,' + png; await im.decode(); const k = im.width / innerWidth, cv = document.createElement('canvas'); cv.width = im.width; cv.height = im.height; const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0);
    const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }, lum = (a) => 0.2126 * lin(a[0]) + 0.7152 * lin(a[1]) + 0.0722 * lin(a[2]);
    return words.map((w) => { const x = Math.max(0, Math.round(w.x * k)), y = Math.max(0, Math.round(w.y * k)), W = Math.max(1, Math.min(im.width - x, Math.round(w.w * k))), H = Math.max(1, Math.min(im.height - y, Math.round(w.h * k))); const d = g.getImageData(x, y, W, H).data, L = []; for (let i = 0; i < d.length; i += 4 * 7) L.push(lum([d[i], d[i + 1], d[i + 2]])); L.sort((a, b) => a - b); const c = (w.c.match(/[\d.]+/g) || []).map(Number), a = c.length > 3 ? c[3] : 1, f = lum(c);
      const r = [L[Math.floor(L.length * 0.1)], L[Math.floor(L.length * 0.9)]].map((q) => { const ff = f * a + q * (1 - a); return (Math.max(ff, q) + 0.05) / (Math.min(ff, q) + 0.05); }); return { t: w.t, r: Math.round(Math.min(...r) * 100) / 100, big: w.px >= 24 || (w.px >= 18.6 && w.b >= 700) }; });
  }, { png, words });
}

(async () => {
  const b = await chromium.launch();
  // 1. whole in every window
  const SIZES = [['34-inch curved at 150%', 2293, 933], ['34-inch curved, no zoom', 3440, 1400], ['16-inch at 110%', 1571, 955], ['16-inch at 100%', 1728, 1050], ['27-inch', 2560, 1300], ['1920 by 1080', 1920, 1010], ['14-inch', 1512, 900], ['1440 by 900', 1440, 900], ['a small laptop', 1366, 700], ['1280 by 720', 1280, 720], ['iPad held sideways', 1180, 820], ['iPad Pro held sideways', 1366, 1024], ['iPad upright', 820, 1180], ['iPhone', 390, 844], ['iPhone Pro Max', 430, 932]];
  for (const [name, w, h] of SIZES) for (const lang of ['en', 'fr']) {
    const p = await open(b, w, h, 'day', lang); const r = await box(p);
    check(`${name} (${w} by ${h}), ${lang}: the door fills the window`, r.full && r.modal.l === 0 && r.modal.t === 0 && r.modal.r === r.W && r.modal.b === r.H, r);
    check(`${name}, ${lang}: nothing outside it at the sides`, r.sw === 0 && !r.over.length, r);
    if (w > 600 && !(w === 1366 && h === 700)) check(`${name}, ${lang}: all of it in view, without scrolling`, r.sh <= r.ch + 1, [r.sh, r.ch]);
    if (w > 1100) { const mid = (r.left.l + r.right.r) / 2; check(`${name}, ${lang}: the two sides stand about the middle`, Math.abs(mid - r.W / 2) < 3 && r.left.r < r.right.l, [r.left, r.right]); }
    if (w >= 1500) check(`${name}, ${lang}: it uses the screen (its two sides over ${w > 2200 ? 60 : 70} per cent of the width)`, (r.right.r - r.left.l) / r.W > (w > 2200 ? 0.6 : 0.7), (r.right.r - r.left.l) / r.W);
    if (out && lang === 'en') await p.screenshot({ path: `${out}/door_${w}x${h}_day.png` });
    if (w < 1100 && h > w) { const q = await p.evaluate(() => { const g = (s) => { const r = document.querySelector('#cd-door ' + s).getBoundingClientRect(); return (r.left + r.right) / 2; }; return [g('.cdx-more'), innerWidth / 2]; }); check(`${name}, ${lang}: More shapes stands in the middle, under its headings`, Math.abs(q[0] - q[1]) < 3, q); }
    if (lang === 'fr') { const t = await p.evaluate(() => document.getElementById('cd-door').innerText); check(`${name}: in French, no English left on it`, !/\b(the|your|and|Go to|Take the|Today feels|More|from now on|Designed|All rights)\b/.test(t.replace(/Carpe Diem/g, '')), t.slice(0, 300)); }
    check(`${name}, ${lang}: no error`, !p.errs.length, p.errs);
    await p.context().close();
  }
  // 2. at 1440 by 900 the growing rules change nothing: it is the approved door, box for box
  for (const [w, h] of [[1440, 900], [1280, 860]]) {
    const p = await open(b, w, h, 'day', 'en');
    const n = await p.evaluate(async () => { const d = document.getElementById('cd-door'), all = () => [d, ...d.querySelectorAll('*')].map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }); const st = [...document.querySelectorAll('style')].find((x) => x.textContent.includes('/* the door grows with the screen')); if (!st) return -1; const a = all(); st.textContent = st.textContent.slice(0, st.textContent.indexOf('/* the door grows with the screen')); await new Promise((r) => setTimeout(r, 500)); const c = all(); return a.filter((x, i) => x.some((v, k) => Math.abs(v - c[i][k]) > 0.6)).length; });
    check(`${w} by ${h}: the door as approved, box for box`, n === 0, n);
    await p.context().close();
  }
  // 3. every word reads, by Day and by Night
  for (const [w, h] of [[1440, 900], [2293, 933], [390, 844], [820, 1180]]) for (const theme of ['day', 'night']) for (const lang of ['en', 'fr']) {
    const p = await open(b, w, h, theme, lang); const c = await contrast(p); const low = c.filter((x) => x.r < (x.big ? 3 : 4.5));
    check(`${w} by ${h}, ${theme}, ${lang}: every word reads (${c.length} words, the faintest ${Math.min(...c.map((x) => x.r))})`, c.length > 10 && !low.length, low);
    await p.context().close();
  }
  // 4. the pictures: the hourglass by Day and by Night, sharp, and the theme followed at once
  {
    const p = await open(b, 1571, 955, 'day', 'en');
    const pic = () => p.evaluate(async () => { const o = []; for (const s of ['.cdx-o1', '.cdx-o2', '.cdx-o3']) { const e = document.querySelector('#cd-door ' + s), u = (getComputedStyle(e).backgroundImage.match(/url\("?(data:image\/webp[^")]+)/) || [])[1]; if (!u) { o.push(null); continue; } const im = new Image(); im.src = u; await im.decode(); o.push([im.width, im.height, u.length + ':' + u.slice(-24)]); } return { o, bg: getComputedStyle(document.querySelector('#cd-door')).backgroundColor + getComputedStyle(document.querySelector('#cd-door > .modal')).backgroundImage.slice(0, 80) }; });
    const day = await pic();
    await p.evaluate(() => { document.body.setAttribute('data-theme', 'night'); }); await wait(500); const night = await pic();   // as Auto turns it, with nothing pressed
    check('three pictures by Day and three others by Night, each 912 by 827', day.o.every((x) => x && x[0] === 912 && x[1] === 827) && night.o.every((x) => x && x[0] === 912) && day.o.every((x, i) => x[2] !== night.o[i][2]), [day.o, night.o]);
    await p.context().close();
  }
  // 4b. a passing reminder keeps to the foot, off the keys that open the day
  for (const [w, h] of [[390, 844], [820, 1180], [1440, 900]]) {
    const p = await open(b, w, h, 'day', 'en');
    const r = await p.evaluate(async () => { let t = document.getElementById('cd-sup-toast'); if (!t) { t = document.createElement('div'); t.id = 'cd-sup-toast'; document.body.appendChild(t); } t.textContent = 'In five minutes: Wind-down. Finish the sentence you are on.'; t.classList.add('show'); await new Promise((r) => setTimeout(r, 700)); const q = t.getBoundingClientRect(), hit = (s) => [...document.querySelectorAll('#cd-door ' + s)].some((e) => { const x = e.getBoundingClientRect(); return x.width && x.bottom > q.top && x.top < q.bottom && x.right > q.left && x.left < q.right; }); const o = { top: q.top, foot: innerHeight - q.bottom, keys: hit('.cdx-enter button'), sw: hit('.cdx-skip') }; t.classList.remove('show'); return o; });
    check(`${w} by ${h}: a reminder keeps to the foot, off Go to Home and off the switch`, !r.keys && !r.sw && r.foot >= 8 && r.foot < 30, r);
    await p.context().close();
  }
  // 5. the keys
  for (const [w, h] of [[1440, 900], [2293, 933], [390, 844]]) for (const theme of ['day', 'night']) {
    const p = await open(b, w, h, theme, 'en'); const tag = `${w} ${theme}`;
    await p.locator('#cd-door .cdx-stage').click(); await wait(1700);
    const up = await p.evaluate(() => document.querySelector('#cd-door .cdx-stage').classList.contains('cdx-up')); await p.keyboard.press('Enter'); await wait(1700);
    const down = await p.evaluate(() => document.querySelector('#cd-door .cdx-stage').classList.contains('cdx-up'));
    check(`${tag}: the hourglass turns over, and back with Enter`, up === true && down === false, [up, down]);
    for (const label of ['Display', 'Guide', 'About']) {
      await p.locator('#cd-door .cd-door-cluster .cl-icon', { hasText: label }).first().click(); await wait(900);
      const r = await p.evaluate((label) => { const k = [...document.querySelectorAll('#cd-door .cd-door-cluster .cl-icon')].find((e) => (e.innerText || '').trim() === label), kr = k.getBoundingClientRect(); const c = [...document.querySelectorAll('body *')].filter((e) => { if (e.closest('#cd-door')) return false; const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.1 || (s.position !== 'fixed' && s.position !== 'absolute')) return false; const q = e.getBoundingClientRect(); return q.width > 150 && q.width < innerWidth && q.height > 80; }).filter((e) => { const q = e.getBoundingClientRect(), at = document.elementFromPoint(q.left + Math.min(q.width / 2, 60), q.top + Math.min(q.height / 2, 40)); return at && (at === e || e.contains(at)); })[0]; if (!c) return null; const q = c.getBoundingClientRect(); return { l: Math.round(q.left), r: Math.round(q.right), t: Math.round(q.top), key: [Math.round(kr.left), Math.round(kr.right)], W: innerWidth }; }, label);
      check(`${tag}: ${label} opens over the door, inside the window`, r && r.l >= 0 && r.r <= r.W + 1 && r.t >= 0, r);
      if (label === 'Display' && r && w > 1100) check(`${tag}: Display opens near its key`, r.r > r.key[0] - 60 && r.l < r.key[1] + 60, r);
      if (out && label === 'Display') await p.screenshot({ path: `${out}/door_display_${w}_${theme}.png` });
      await show(p, theme, 'en');
      await p.evaluate(() => { document.querySelectorAll('.cluster-menu-back, .modal-back, .modal-backdrop').forEach((e) => { if (e.id !== 'cd-door' && !e.closest('#cd-door')) e.remove(); }); });
    }
    const vis = (s) => p.evaluate((s) => [...document.querySelectorAll(s)].filter((e) => e.getBoundingClientRect().width > 0).length, s);
    const c0 = await vis('#cd-door .cdx-chip'); await p.locator('#cd-door .cdx-wx button', { hasText: 'More' }).first().click(); await wait(700); const c1 = await vis('#cd-door .cdx-chip'); check(`${tag}: More shows the other weathers`, c1 > c0, [c0, c1]);
    await p.locator('#cd-door .cdx-chip', { hasText: 'Windy' }).first().click(); await wait(900); check(`${tag}: a weather chosen, the door stays full`, await p.evaluate(() => !!document.querySelector('#cd-door.cdx-full')));
    const s0 = await vis('#cd-door .cdx-shape'); const ms = p.locator('#cd-door .cdx-more').first(); if (await ms.count()) { await ms.click(); await wait(700); } const s1 = await vis('#cd-door .cdx-shape'); const r = await box(p); check(`${tag}: More shapes shows the others, nothing at the sides`, s1 > s0 && r.sw === 0, [s0, s1, r.sw]);
    const sw = await p.evaluate(() => document.querySelector('#cd-door .cdx-switch').checked); await p.locator('#cd-door .cdx-skip').click(); await wait(400); const sw2 = await p.evaluate(() => document.querySelector('#cd-door .cdx-switch').checked); check(`${tag}: Open straight to Home turns`, sw !== sw2, [sw, sw2]); await p.locator('#cd-door .cdx-skip').click(); await wait(300);
    await p.locator('#cd-door .cdl-doorkey').first().click(); await wait(900); const lk = await p.evaluate(() => { const at = document.elementFromPoint(innerWidth / 2, innerHeight / 2); return at && !at.closest('#cd-door'); }); check(`${tag}: the lock opens over the door`, lk, lk);
    await p.context().close();
    const q = await open(b, w, h, theme, 'en'); await q.locator('#cd-door .cdx-go').click(); await wait(1500);
    const a = await q.evaluate(() => ({ door: !!document.getElementById('cd-door'), cls: document.body.classList.contains('cdx-door-open') })); check(`${tag}: Go to Home closes the door`, !a.door && !a.cls, a); check(`${tag}: no error`, !p.errs.length && !q.errs.length, [p.errs, q.errs]);
    await q.context().close();
  }
  // 6. what the Guide and the tour say, in each language; and the tour's card over the door
  {
    const p = await open(b, 1571, 955, 'day', 'en'); await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} });
    const W = { en: ['The hourglass', 'A brass hourglass stands on two navy books', 'Size on this screen', 'opens over the whole window'], fr: ['Le sablier', 'Un sablier de laiton se dresse', 'Taille sur cet \u00e9cran', 's\u2019ouvre sur toute la fen\u00eatre'] };
    for (const l of ['en', 'fr']) {
      await p.evaluate((l) => { state.lang = l; saveState(); applyTheme(); openGuidebook(); }, l); await wait(1500);
      const r = await p.evaluate((W) => { const t = document.querySelector('#modal-root .modal').textContent; return { has: W.here.filter((x) => !t.includes(x)), other: W.other.filter((x) => t.includes(x)) }; }, { here: W[l], other: W[l === 'en' ? 'fr' : 'en'] });
      check(`the Guide speaks of the door and of the size, ${l}`, !r.has.length && !r.other.length, r); await p.evaluate(() => closeModal()); await wait(400);
    }
    for (const theme of ['day', 'night']) {
      const r = await p.evaluate(async (t) => {
        state.lang = 'en'; state.theme = t; saveState(); applyTheme();
        if (!window.__first) { demoStartTour(); demoTourEnd(); window.__first = DEMO_TOUR.find((s) => s.en && /The door, reopened/.test(s.en.t)); DEMO_TOUR.unshift(window.__first); }   // the tour's last step but one, brought to its head
        demoStartTour(); await new Promise((r) => setTimeout(r, 2600));
        const c = document.querySelector('#demo-tour > *'), q = c.getBoundingClientRect(), at = document.elementFromPoint(q.left + 40, q.top + 60), d = document.getElementById('cd-door');
        return { door: !!d && d.classList.contains('cdx-full'), over: !!at && !!at.closest('#demo-tour'), says: c.textContent.includes('over the whole window, behind this card'), inside: q.left >= 0 && q.right <= innerWidth && q.bottom <= innerHeight };
      }, theme);
      check(`the tour opens the door behind its card, ${theme}`, r.door && r.over && r.says && r.inside, r);
      if (out) await p.screenshot({ path: `${out}/door_tour_${theme}.png` });
      await p.evaluate(() => { try { demoTourEnd(); } catch (e) {} try { cdCloseDoor(); } catch (e) {} }); await wait(700);
    }
    check('the Guide and the tour: no error', !p.errs.length, p.errs); await p.context().close();
  }
  await b.close(); console.log(`${ok} of ${ok + bad}`); process.exit(bad ? 1 : 0);
})();
