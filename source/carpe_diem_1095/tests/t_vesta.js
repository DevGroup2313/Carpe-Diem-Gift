// Pass 1095: Vesta, Carpe Diem's Focus page made as Ingenium's Vesta (the head of stepping stones drawn in 3D, the page in four
// parts under raised card-tabs), the renames, and Home's masthead staying on Home after the day and night key.
// usage: node t_vesta.js PAGE [--expect-bug] [--shots DIR]
// With --expect-bug (on build 1094) it checks that the fault and the old page are there: no head, no parts, the page named
// Focus, and Home's masthead over another page after the theme is changed.
const { chromium } = require('playwright');
const path = require('path');
const zlib = require('zlib');
const file = process.argv[2];
const expectBug = process.argv.includes('--expect-bug');
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 600) : '')); } }

// a small PNG reader (8-bit RGB or RGBA, not interlaced): Playwright's screenshots
function png(buf) {
  let o = 8, w = 0, h = 0, ct = 0; const idat = [];
  while (o < buf.length) {
    const len = buf.readUInt32BE(o), type = buf.toString('ascii', o + 4, o + 8), d = buf.slice(o + 8, o + 8 + len);
    if (type === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); ct = d[9]; if (d[8] !== 8 || d[12] !== 0) throw new Error('png form'); }
    else if (type === 'IDAT') idat.push(d); else if (type === 'IEND') break;
    o += 12 + len;
  }
  const bpp = ct === 6 ? 4 : ct === 2 ? 3 : 0; if (!bpp) throw new Error('png colour type ' + ct);
  const raw = zlib.inflateSync(Buffer.concat(idat)), stride = w * bpp, out = Buffer.alloc(h * stride);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], src = y * (stride + 1) + 1, dst = y * stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? out[dst + x - bpp] : 0, b = y ? out[dst - stride + x] : 0, c = (x >= bpp && y) ? out[dst - stride + x - bpp] : 0; let v = raw[src + x];
      if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v += (pa <= pb && pa <= pc) ? a : (pb <= pc ? b : c); }
      out[dst + x] = v & 255;
    }
  }
  return { w, h, at: (x, y) => { const i = (Math.max(0, Math.min(h - 1, y)) * w + Math.max(0, Math.min(w - 1, x))) * bpp; return [out[i], out[i + 1], out[i + 2]]; } };
}
function mean(img, x0, y0, x1, y1) { let r = 0, g = 0, b = 0, n = 0, l2 = 0; for (let y = Math.round(y0); y < y1; y += 2) for (let x = Math.round(x0); x < x1; x += 2) { const p = img.at(x, y); r += p[0]; g += p[1]; b += p[2]; const L = 0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]; l2 += L * L; n++; }
  r /= n; g /= n; b /= n; const L = 0.2126 * r + 0.7152 * g + 0.0722 * b; return { r: Math.round(r), g: Math.round(g), b: Math.round(b), L: Math.round(L), sd: Math.round(Math.sqrt(Math.max(0, l2 / n - L * L))) }; }

(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await p.waitForTimeout(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await p.waitForTimeout(1500);
  const src = await p.evaluate(() => [...document.scripts].map((s) => s.textContent).join('\n'));
  const navName = () => p.evaluate(() => document.querySelector('.nav-bar .nav-btn[data-section="focus"]').textContent.trim());

  // 0. Home's masthead stays on Home when the theme is changed on another page
  await p.evaluate(() => showSection('curriculum')); await p.waitForTimeout(1000);
  await p.click('#cd-theme-fab'); await p.waitForTimeout(1500);
  const mast = await p.evaluate(() => ({ hero: document.body.classList.contains('cd-hero'), shown: getComputedStyle(document.getElementById('cd-masthead')).display !== 'none', theme: document.body.getAttribute('data-theme') }));
  await p.click('#cd-theme-fab'); await p.waitForTimeout(1200);
  await p.evaluate(() => showSection('home')); await p.waitForTimeout(800);
  const mastHome = await p.evaluate(() => getComputedStyle(document.getElementById('cd-masthead')).display !== 'none');
  if (expectBug) {
    check('the fault: after the day and night key on the Curriculum, Home\'s masthead stands over it', mast.hero && mast.shown, mast);
    await p.evaluate(() => showSection('focus')); await p.waitForTimeout(2000);
    check('the old page: named Focus on the bar', (await navName()) === 'Focus', await navName());
    check('the old page: no head, no parts', await p.evaluate(() => !document.querySelector('.cdv-head') && !document.querySelector('.cdv-bar') && !window.CdVesta));
    check('the old page: every card one under another', await p.evaluate(() => [...document.querySelectorAll('#section-focus .sc-grid > [data-sc-card]')].every((c) => getComputedStyle(c).display !== 'none')));
    check('the old wording: the tour\'s chapter is Focus', /chap: 'Focus'/.test(src) && !/chap: 'Vesta'/.test(src));
    check('no page error', errs.length === 0, errs);
    console.log(pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
  }
  check('Home\'s masthead stays on Home: the day and night key on the Curriculum leaves it away', !mast.hero && !mast.shown && mast.theme === 'night', mast);
  check('Home still shows its masthead', mastHome, mastHome);

  // 1. the name
  check('the bar names the page Vesta', (await navName()) === 'Vesta', await navName());
  check('the guided tour, the Guide and Display name it Vesta, in English and French',
    /chap: 'Vesta', chapFr: 'Vesta'/.test(src) && /t: '🧭 The Vesta page'/.test(src) && /t: '🧭 La page Vesta'/.test(src) && /en: 'Vesta and small tools', fr: 'Vesta et petits outils'/.test(src)
    && /s\.chap === 'Vesta'/.test(src) && /and the supports of the Vesta page\./.test(src) && /et les aides de la page Vesta\./.test(src) && !/The Focus page/.test(src) && !/page Concentration/.test(src));

  // 2. the head
  await p.evaluate(() => showSection('focus')); await p.waitForTimeout(3500);
  const head = await p.evaluate(() => {
    const h = document.querySelector('#section-focus > .cdv-head'), r = h && h.getBoundingClientRect(), t = document.querySelector('.cdv-title');
    return h && { w: Math.round(r.width), h: Math.round(r.height), rad: getComputedStyle(h).borderRadius, title: t.textContent, tfont: getComputedStyle(t).fontFamily, eb: document.querySelector('.cdv-eyebrow').textContent,
      keys: [...document.querySelectorAll('.cdv-k')].map((k) => k.textContent), says: document.querySelector('.cdv-says').textContent, hint: document.querySelector('.cdv-hint').textContent,
      lede: document.querySelector('.cdv-lede').textContent, oldTop: getComputedStyle(document.querySelector('#cd-focus-page .sc-top')).display, st: CdVesta.state(), before: h.nextElementSibling && h.nextElementSibling.className };
  });
  check('the head stands before the page, Ingenium\'s card: 470 pixels tall, rounded 30', head && head.h === 470 && head.rad === '30px' && head.before === 'cdv-bar', head);
  check('its words: "One step at a time", Vesta in Carpe Diem\'s serif, the page\'s own lede, the two keys, what it is for and the hint',
    head && head.eb === 'One step at a time' && head.title === 'Vesta' && /Georgia/.test(head.tfont) && /^Support that fits how you study/.test(head.lede) && head.keys.join('|') === 'Open Today|Your routines'
    && /^Time you can see/.test(head.says) && /Press a stone/.test(head.hint) && head.oldTop === 'none', head);
  check('the stones are drawn by the graphics chip', head && head.st.stones && head.st.stones.ok && head.st.stones.drawn > 0 && head.st.label.join('|') === 'One step at a time|Nothing planned yet', head && head.st);

  // the scene, read from the screen: by day a blue sky and Carpe Diem's deep blue first stone
  async function scene() {
    const poolBox = await (await p.$('.cdv-pool')).boundingBox();
    const buf = await p.screenshot({ clip: poolBox }); const img = png(buf);
    const c0 = await p.evaluate(() => CdVesta.centre(0)), c4 = await p.evaluate(() => CdVesta.centre(4));
    return { all: mean(img, 0, 0, img.w, img.h), sky: mean(img, img.w * 0.78, img.h * 0.04, img.w * 0.97, img.h * 0.12), stone0: mean(img, c0.x - 6, c0.y - 2, c0.x + 6, c0.y + 6), stone4: mean(img, c4.x - 3, c4.y - 1, c4.x + 3, c4.y + 3), water: mean(img, img.w * 0.42, img.h * 0.80, img.w * 0.58, img.h * 0.95) };
  }
  const day = await scene();
  check('by day: the sky is blue, the scene is not flat', day.sky.b > day.sky.r + 25 && day.all.sd > 12, day);
  check('by day: the first stone is Carpe Diem\'s deep blue, the last the pearl one', day.stone0.b > day.stone0.r + 40 && day.stone4.L > day.stone0.L + 40, { s0: day.stone0, s4: day.stone4 });
  if (shots) await p.screenshot({ path: shots + '/v_day.png' });

  // 3. the parts
  const parts = await p.evaluate(() => {
    const tabs = [...document.querySelectorAll('.cdv-bar .cdv-tab')];
    const shown = [...document.querySelectorAll('#section-focus .sc-grid > [data-sc-card]')].filter((c) => getComputedStyle(c).display !== 'none').map((c) => c.getAttribute('data-sc-card'));
    const t = tabs[0], cs = getComputedStyle(t), t2 = getComputedStyle(tabs[1]);
    return { names: tabs.map((x) => x.querySelector('.cdv-name').textContent), sel: tabs.map((x) => x.getAttribute('aria-selected')), shown, selBg: cs.backgroundImage, selCol: cs.color, rad: t2.borderRadius, sh: t2.boxShadow, says: document.getElementById('cdvSays').textContent, role: document.querySelector('.cdv-bar').getAttribute('role'), panel: document.querySelector('#section-focus .sc-grid').getAttribute('role') };
  });
  check('four raised card-tabs: Today, Work, Calm, Supports; Today chosen first', parts.names.join('|') === 'Today|Work|Calm|Supports' && parts.sel.join('|') === 'true|false|false|false' && parts.role === 'tablist' && parts.panel === 'tabpanel', parts);
  check('the chosen tab wears Carpe Diem\'s blue, the others are raised cards', /rgb\(43, 130, 174\).*rgb\(27, 107, 147\)/.test(parts.selBg) && parts.selCol === 'rgb(255, 255, 255)' && parts.rad === '14px' && /0px 14px 26px/.test(parts.sh), parts);
  check('Today holds Now, what today asks and the routines', parts.shown.join('|') === 'now|routines|today', parts.shown);
  await p.click('#cdvT-work'); await p.waitForTimeout(900);
  const work = await p.evaluate(() => ({ shown: [...document.querySelectorAll('#section-focus .sc-grid > [data-sc-card]')].filter((c) => getComputedStyle(c).display !== 'none').map((c) => c.getAttribute('data-sc-card')),
    sel: document.getElementById('cdvT-work').getAttribute('aria-selected'), kept: localStorage.getItem('cd.vesta.part.v1'), rising: document.querySelectorAll('#section-focus .sc-grid > .cdv-in').length, says: document.getElementById('cdvSays').textContent }));
  check('Work shows Steps, Time and the Inbox; the cards rise in; the choice is kept', work.shown.join('|') === 'steps|time|inbox' && work.sel === 'true' && work.kept === 'work' && work.rising === 3 && /^Your task as small steps/.test(work.says), work);
  await p.evaluate(() => window.__cdSC.render()); await p.waitForTimeout(400);
  const again = await p.evaluate(() => ({ shown: [...document.querySelectorAll('#section-focus .sc-grid > [data-sc-card]')].filter((c) => getComputedStyle(c).display !== 'none').map((c) => c.getAttribute('data-sc-card')), rising: document.querySelectorAll('#section-focus .sc-grid > .cdv-in').length, top: getComputedStyle(document.querySelector('#cd-focus-page .sc-top')).display }));
  check('when the module draws the page again, the part stays and nothing rises again', again.shown.join('|') === 'steps|time|inbox' && again.rising === 0 && again.top === 'none', again);
  await p.focus('#cdvT-work'); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(500);
  const key = await p.evaluate(() => ({ part: CdVesta.part(), focus: document.activeElement && document.activeElement.id }));
  check('the arrow keys move between the parts', key.part === 'calm' && key.focus === 'cdvT-calm', key);
  await p.evaluate(() => CdVesta.show('today', false)); await p.waitForTimeout(300);
  await p.evaluate(() => { const i = document.querySelector('#cd-focus-page [data-sc-card="inbox"] input, #cd-focus-page [data-sc-card="inbox"] textarea'); i.focus(); }); await p.waitForTimeout(400);
  check('a card reached from elsewhere opens its part first (the Inbox, focused from Today, opens Work)', (await p.evaluate(() => CdVesta.part())) === 'work', await p.evaluate(() => CdVesta.part()));
  await p.evaluate(() => document.activeElement && document.activeElement.blur());

  // 4. the stones follow the task in hand
  await p.evaluate(() => { const S = window.__cdSC; S.newTask('Write the methods chapter', ['Open the draft', 'Write one paragraph on sampling', 'Read it aloud once', 'Note what is missing']); S.refresh(); });
  await p.waitForTimeout(1500);
  const t1 = await p.evaluate(() => ({ label: CdVesta.state().label, cur: CdVesta.state().stones.cur, today: document.getElementById('cdvS-today').textContent, work: document.getElementById('cdvS-work').textContent }));
  check('a task in four steps: the label names step 1, the first stone is in the light, the tabs say it', t1.label.join('|') === 'Step 1 of 4|Open the draft' && t1.cur === 0 && t1.today === 'Step 1 of 4: Open the draft' && t1.work === 'Next: Open the draft', t1);
  await p.evaluate(() => CdVesta.show('work', false)); await p.waitForTimeout(300);
  await p.evaluate(() => { const c = document.querySelector('#cd-focus-page [data-sc-card="steps"]'); const d = [...c.querySelectorAll('button')].find((x) => x.textContent.trim() === 'Done'); d.click(); });
  await p.waitForTimeout(1500);
  const t2 = await p.evaluate(() => ({ label: CdVesta.state().label, cur: CdVesta.state().stones.cur }));
  check('Done moves the light to the second stone and the label to step 2', t2.label.join('|') === 'Step 2 of 4|Write one paragraph on sampling' && t2.cur === 1, t2);

  // 5. a stone pressed: the water answers
  await p.evaluate(() => document.querySelector('.cdv-head').scrollIntoView({ block: 'start' })); await p.waitForTimeout(800);
  const pb = await (await p.$('.cdv-pool')).boundingBox(), cc = await p.evaluate(() => CdVesta.centre(0));
  await p.mouse.move(pb.x + cc.x, pb.y + cc.y + 4); await p.waitForTimeout(200); await p.mouse.down(); await p.mouse.up(); await p.waitForTimeout(600);
  const fl = await p.evaluate(() => CdVesta.state().stones.flourish);
  check('a stone pressed: the water answers in one of its ways', ['ring', 'double', 'hop', 'swirl', 'glint', 'bloom', 'chain'].indexOf(fl) >= 0, fl);
  const snd = await p.evaluate(() => { const was = window.cdSound.on(); window.cdSound.setOn(true); const n0 = CdVesta.state().stones.sounded; CdVesta.press(1); const n1 = CdVesta.state().stones.sounded; document.documentElement.setAttribute('data-sc-calm', ''); CdVesta.press(1); const n2 = CdVesta.state().stones.sounded; document.documentElement.removeAttribute('data-sc-calm'); window.cdSound.setOn(was); return { n0, n1, n2 }; });
  check('with Carpe Diem\'s sounds on, the stone sounds; Calm mode keeps it silent', snd.n1 === snd.n0 + 1 && snd.n2 === snd.n1, snd);

  // 6. by night
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); saveState(); document.querySelector('.cdv-head').scrollIntoView({ block: 'start' }); }); await p.waitForTimeout(2500);
  const night = await scene();
  const nh = await p.evaluate(() => ({ title: getComputedStyle(document.querySelector('.cdv-title')).color, sel: getComputedStyle(document.querySelector('.cdv-tab[aria-selected="true"]')).backgroundImage, tab: getComputedStyle(document.getElementById('cdvT-today')).backgroundImage }));
  check('by night: a dark scene under the northern lights, the first stone the light one over the dark water', night.all.L < 90 && night.sky.g > night.sky.r + 20 && night.stone0.L > night.water.L + 60 && day.all.L > night.all.L + 60, { sky: night.sky, s0: night.stone0, water: night.water, all: night.all, dayAll: day.all });
  check('by night: light words, the night tabs and the night blue', nh.title === 'rgb(238, 243, 246)' && /rgb\(74, 161, 207\)/.test(nh.sel) && /rgb\(35, 45, 55\)/.test(nh.tab), nh);
  if (shots) { await p.screenshot({ path: shots + '/v_night.png' }); }
  await p.evaluate(() => { state.theme = 'light'; applyTheme(); saveState(); }); await p.waitForTimeout(1000);

  // 7. still: Minimal motion
  await p.mouse.move(5, 890); await p.waitForTimeout(600);
  await p.evaluate(() => document.body.setAttribute('data-motion', 'minimal')); await p.waitForTimeout(1500);
  const d0 = await p.evaluate(() => CdVesta.state().stones.drawn); await p.waitForTimeout(1500);
  const still = await p.evaluate(() => ({ d1: CdVesta.state().stones.drawn, anim: getComputedStyle(document.getElementById('cdvT-work')).animationName }));
  check('Minimal motion: the water is still (no frame drawn at rest) and the tabs do not rise', still.d1 === d0 && still.anim === 'none', { d0, still });
  await p.evaluate(() => document.body.setAttribute('data-motion', 'full')); await p.waitForTimeout(400);

  // 8. French
  await p.evaluate(() => { state.lang = 'fr'; try { renderAll(); } catch (e) {} saveState(); showSection('focus'); }); await p.waitForTimeout(3000);
  const frv = await p.evaluate(() => ({ nav: document.querySelector('.nav-bar .nav-btn[data-section="focus"]').textContent.trim(), eb: document.querySelector('.cdv-eyebrow').textContent, keys: [...document.querySelectorAll('.cdv-k')].map((k) => k.textContent).join('|'),
    tabs: [...document.querySelectorAll('.cdv-name')].map((x) => x.textContent).join('|'), label: CdVesta.state().label[0], lede: document.querySelector('.cdv-lede').textContent }));
  check('in French: Vesta, its words, its keys, its parts and its label', frv.nav === 'Vesta' && frv.eb === 'Une étape à la fois' && frv.keys === 'Ouvrir Aujourd’hui|Vos routines' && frv.tabs === 'Aujourd’hui|Travail|Calme|Aides' && frv.label === 'Étape 2 sur 4' && /^Une aide qui suit/.test(frv.lede), frv);
  await p.evaluate(() => { state.lang = 'en'; try { renderAll(); } catch (e) {} saveState(); }); await p.waitForTimeout(1200);

  // 9. a phone's width: the words, then the water, then the hint; the tabs two by two
  await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(1500);
  const phone = await p.evaluate(() => { const h = document.querySelector('.cdv-head'), w = document.querySelector('.cdv-words').getBoundingClientRect(), pl = document.querySelector('.cdv-pool').getBoundingClientRect(), hi = document.querySelector('.cdv-hint').getBoundingClientRect(), t = [...document.querySelectorAll('.cdv-tab')].map((x) => x.getBoundingClientRect());
    return { poolH: Math.round(pl.height), order: w.bottom <= pl.top + 1 && pl.bottom <= hi.top + 1, cols: Math.round(t[1].top) === Math.round(t[0].top) && Math.round(t[2].top) > Math.round(t[0].top), over: h.scrollWidth <= h.clientWidth + 1 }; });
  check('on a phone: the water under the words (270 pixels), the hint below, the tabs two by two', phone.poolH === 270 && phone.order && phone.cols && phone.over, phone);
  if (shots) await p.screenshot({ path: shots + '/v_phone.png' });
  await p.setViewportSize({ width: 1440, height: 900 }); await p.waitForTimeout(800);

  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close();
  process.exit(fail ? 1 : 0);
})();
