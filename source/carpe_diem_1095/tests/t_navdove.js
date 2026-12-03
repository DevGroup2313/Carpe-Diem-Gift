// Pass 1095: the side bar's keys lie flat at rest in every look, as Ingenium's and Phaistos's rows do, and the Quiet Screen's
// key shows a dove (with its flat picture where Windows 10 shows pictures).
// usage: node t_navdove.js PAGE [--expect-bug] [--shots DIR]
// With --expect-bug (on build 1094) it checks the old state: keys raised at rest by night and in Folio, and the leaf.
const { chromium } = require('playwright');
const path = require('path');
const file = process.argv[2];
const expectBug = process.argv.includes('--expect-bug');
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const DOVE = '\u{1F54A}', LEAF = '\u{1F33F}';

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await p.waitForTimeout(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await p.waitForTimeout(1500);
  await p.evaluate(() => showSection('curriculum')); await p.waitForTimeout(1200);

  const look = async (name) => {
    await p.mouse.move(900, 600); await p.waitForTimeout(200);
    await p.evaluate((name) => { state.mode = /folio/.test(name) ? 'folio' : 'standard'; try { applyMode(); } catch (e) {} state.theme = /night/.test(name) ? 'night' : 'light'; applyTheme(); saveState(); }, name);
    await p.waitForTimeout(1300);
    const keys = await p.evaluate(() => [...document.querySelectorAll('.nav-bar .nav-btn')].filter((x) => x.getBoundingClientRect().width > 0).map((x) => { const cs = getComputedStyle(x);
      return { t: x.textContent.trim(), act: x.classList.contains('active'), sh: cs.boxShadow, bg: cs.backgroundColor, bgi: cs.backgroundImage, col: cs.color, fw: cs.fontWeight, mark: getComputedStyle(x, '::before').backgroundColor }; }));
    const k = await p.evaluate(() => { const x = [...document.querySelectorAll('.nav-bar .nav-btn')].find((e) => !e.classList.contains('active') && /Agenda/.test(e.textContent)); const r = x.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
    await p.mouse.move(k.x, k.y); await p.waitForTimeout(600);
    const hov = await p.evaluate(() => { const x = [...document.querySelectorAll('.nav-bar .nav-btn')].find((e) => /Agenda/.test(e.textContent)); const cs = getComputedStyle(x); return { sh: cs.boxShadow, bg: cs.backgroundColor, tr: cs.transform, col: cs.color }; });
    if (shots) await p.screenshot({ path: shots + '/nav_' + name + '.png', clip: { x: 0, y: 60, width: 240, height: 360 } });
    await p.mouse.move(900, 600); await p.waitForTimeout(300);
    return { keys, hov };
  };
  const flat = (k) => k.sh === 'none' && (k.bg === 'rgba(0, 0, 0, 0)' || k.bg === 'transparent') && k.bgi === 'none';

  if (expectBug) {
    const n = await look('night'), f = await look('folio');
    check('the fault by night: the keys stand raised at rest', n.keys.filter((k) => !k.act).every((k) => /inset/.test(k.sh)), n.keys[0]);
    check('the fault in Folio: the keys are raised paper cards at rest', f.keys.every((k) => /inset/.test(k.sh)), f.keys[0]);
    const g = await p.evaluate(() => document.querySelector('#cd-quiet-fab .cd-quiet-glyph').textContent);
    check('the old key: a leaf on the Quiet Screen key', g.indexOf('\u{1F33F}') >= 0, g);
    check('no page error', errs.length === 0, errs);
    console.log(pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
  }

  const WANT = { light: ['rgba(27, 107, 147, 0.06)', 'rgb(27, 107, 147)'], night: ['rgba(91, 174, 219, 0.08)', 'rgb(91, 174, 219)'],
    folio: ['rgba(176, 131, 47, 0.08)', 'rgb(27, 107, 147)'], folionight: ['rgba(176, 131, 47, 0.08)', 'rgb(91, 174, 219)'] };
  for (const name of ['light', 'night', 'folio', 'folionight']) {
    const r = await look(name), act = r.keys.find((k) => k.act);
    check(name + ': every key lies flat at rest, the chosen one too (no shadow, no face)', r.keys.length === 8 && r.keys.every(flat), r.keys.filter((k) => !flat(k)));
    check(name + ': the chosen page is marked by its colour, its weight and the mark on the rail', act && act.t === 'Curriculum' && act.col === WANT[name][1] && act.fw === '700' && act.mark !== 'rgba(0, 0, 0, 0)', act);
    check(name + ': under the pointer a soft tint and one pixel up, no shadow', r.hov.sh === 'none' && r.hov.bg === WANT[name][0] && r.hov.tr === 'matrix(1, 0, 0, 1, 0, -1)', r.hov);
  }
  await p.evaluate(() => { state.mode = 'standard'; try { applyMode(); } catch (e) {} state.theme = 'light'; applyTheme(); saveState(); }); await p.waitForTimeout(800);

  // Minimal motion: the key does not move under the pointer
  await p.evaluate(() => document.body.setAttribute('data-motion', 'minimal'));
  const k = await p.evaluate(() => { const x = [...document.querySelectorAll('.nav-bar .nav-btn')].find((e) => /Agenda/.test(e.textContent)); const r = x.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
  await p.mouse.move(k.x, k.y); await p.waitForTimeout(500);
  const still = await p.evaluate(() => getComputedStyle([...document.querySelectorAll('.nav-bar .nav-btn')].find((e) => /Agenda/.test(e.textContent))).transform);
  check('Minimal motion: the key under the pointer stays in place', still === 'none', still);
  await p.mouse.move(900, 600); await p.evaluate(() => document.body.setAttribute('data-motion', 'full'));

  // the page tabs are not the side bar: Curriculum's own tabs keep their look
  const tabs = await p.evaluate(() => [...document.querySelectorAll('#section-curriculum .nav-btn')].filter((x) => !x.closest('.nav-bar') && x.getBoundingClientRect().width > 0).length);
  check('the rules touch the side bar only (the Curriculum\'s own tabs are left as they were)', await p.evaluate(() => { const s = document.getElementById('cd-1095-navflat').textContent; return !/pagetabs|section-/.test(s) && /\.nav-bar \.nav-btn/.test(s); }), tabs);

  // the dove
  const q = await p.evaluate(() => { const g = document.querySelector('#cd-quiet-fab .cd-quiet-glyph'); return { text: g && g.textContent, title: document.getElementById('cd-quiet-fab').getAttribute('aria-label') || document.getElementById('cd-quiet-fab').title }; });
  check('the Quiet Screen key shows the dove', q.text && q.text.indexOf(DOVE) >= 0 && q.text.indexOf(LEAF) < 0, q);
  const src = await p.evaluate(() => [...document.scripts].map((s) => s.textContent).join('\n'));
  check('the Now card\'s key and the film say it with the dove too; Calm mode keeps its leaf',
    src.indexOf("T('\u{1F54A}\u{FE0F} Quiet screen', '\u{1F54A}\u{FE0F} Écran calme')") >= 0 && src.indexOf('"\u{1F514}","\u{1F54A}\u{FE0F}"],"style"') >= 0
    && src.indexOf("'cd-quiet-fab': '\u{1F54A}'") >= 0 && src.indexOf("['calm', '\u{1F33F}', 'Calm mode'") >= 0);
  // Windows 10: the side keys as the app's flat pictures
  const pic = await p.evaluate(() => { const P = window.cdEmojiPics && window.cdEmojiPics._.pics; document.documentElement.classList.add('cd-emoji-pics'); try { window.cdEmojiPics._.all(); } catch (e) {}
    const im = document.querySelector('#cd-quiet-fab .cd-quiet-glyph img.cd-emo'); return { has: !!(P && P['\u{1F54A}']), img: !!im, same: !!(im && P && im.getAttribute('src') === P['\u{1F54A}']), n: P ? Object.keys(P).length : 0 }; });
  check('where Windows 10 shows the keys as pictures, the Quiet key shows the dove\'s picture', pic.has && pic.img && pic.same && pic.n === 9, pic);
  await p.evaluate(() => { document.documentElement.classList.remove('cd-emoji-pics'); });
  if (shots) await p.screenshot({ path: shots + '/keys.png', clip: { x: 1330, y: 480, width: 110, height: 400 } });

  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close();
  process.exit(fail ? 1 : 0);
})();
