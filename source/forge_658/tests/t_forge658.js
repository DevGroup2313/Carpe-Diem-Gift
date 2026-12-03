// The Forge 658: the side bar's keys lie flat at rest in every look, as Ingenium's and Phaistos's rows do (the apps' keys at
// the foot stay raised, as Ingenium's), and the Quiet Screen's key shows a dove (its flat picture where pictures are shown).
// usage: node t_forge658.js THE_FORGE.html [--expect-bug] [--shots DIR]
// With --expect-bug (on the 657 page) it checks the old state: keys raised by night and in Folio, the leaf, build 657.
const { chromium } = require('playwright');
const path = require('path');
const file = process.argv[2];
const expectBug = process.argv.includes('--expect-bug');
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const DOVE = '\u{1F54A}', LEAF = '\u{1F33F}';
const KEYS = '.nav-bar .nav-inner .nav-btn:not(.forge-apps-key):not(.rail-stone)';

(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await p.waitForTimeout(9000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} });
  await p.waitForTimeout(1500);

  const look = async (name) => {
    await p.mouse.move(900, 600); await p.waitForTimeout(200);
    await p.evaluate((name) => { state.mode = /folio/.test(name) ? 'folio' : 'standard'; try { applyMode(); } catch (e) {} state.theme = /night/.test(name) ? 'night' : 'light'; applyTheme(); saveState(); }, name);
    await p.waitForTimeout(1300);
    const keys = await p.evaluate((sel) => [...document.querySelectorAll(sel)].filter((x) => x.getBoundingClientRect().width > 0).map((x) => { const cs = getComputedStyle(x);
      return { t: x.textContent.trim(), act: x.classList.contains('active'), sh: cs.boxShadow, bg: cs.backgroundColor, bgi: cs.backgroundImage, col: cs.color, fw: cs.fontWeight }; }), KEYS);
    const k = await p.evaluate((sel) => { const x = [...document.querySelectorAll(sel)].find((e) => !e.classList.contains('active') && /Agenda/.test(e.textContent)); const r = x.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, KEYS);
    await p.mouse.move(k.x, k.y); await p.waitForTimeout(600);
    const hov = await p.evaluate((sel) => { const x = [...document.querySelectorAll(sel)].find((e) => /Agenda/.test(e.textContent)); const cs = getComputedStyle(x); return { sh: cs.boxShadow, bg: cs.backgroundColor, tr: cs.transform }; }, KEYS);
    const apps = await p.evaluate(() => [...document.querySelectorAll('.nav-bar .rail-stone')].filter((x) => x.getBoundingClientRect().width > 0).map((x) => getComputedStyle(x).boxShadow));
    if (shots) await p.screenshot({ path: shots + '/forge_nav_' + name + '.png', clip: { x: 0, y: 40, width: 240, height: 560 } });
    await p.mouse.move(900, 600); await p.waitForTimeout(300);
    return { keys, hov, apps };
  };
  const flat = (k) => k.sh === 'none' && (k.bg === 'rgba(0, 0, 0, 0)' || k.bg === 'transparent') && k.bgi === 'none';
  const build = await p.evaluate(() => window.CD_BUILD);

  if (expectBug) {
    const n = await look('night'), f = await look('folio');
    check('the fault by night: the keys stand raised at rest', n.keys.filter((k) => !k.act).every((k) => /inset|rgba/.test(k.sh) && k.sh !== 'none'), n.keys[1]);
    check('the fault in Folio: the keys are raised paper keys at rest', f.keys.filter((k) => !k.act).every((k) => k.sh !== 'none'), f.keys[1]);
    const g = await p.evaluate(() => document.querySelector('#forge-quiet-fab .forge-quiet-glyph').textContent);
    check('the old key: a leaf on the Quiet Screen key, build 657', g.indexOf(LEAF) >= 0 && build.pass === '657', { g, build });
    check('no page error', errs.length === 0, errs);
    console.log(pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
  }

  check('the build is 658 (9s90)', build.pass === '658' && build.stamp === '9s90' && await p.evaluate(() => [...document.querySelectorAll('.build')].every((x) => x.textContent === 'Build 658 · 9s90')), build);
  const WANT = { light: ['rgba(23, 87, 122, 0.07)', 'rgb(23, 87, 122)'], night: ['rgba(79, 156, 200, 0.08)', 'rgb(79, 156, 200)'],
    folio: ['rgba(168, 139, 89, 0.09)', 'rgb(23, 87, 122)'], folionight: ['rgba(168, 139, 89, 0.09)', 'rgb(114, 165, 197)'] };
  for (const name of ['light', 'night', 'folio', 'folionight']) {
    const r = await look(name), act = r.keys.find((k) => k.act);
    check(name + ': every key lies flat at rest, the chosen one too', r.keys.length >= 10 && r.keys.every(flat), r.keys.filter((k) => !flat(k)).slice(0, 3));
    check(name + ': the chosen page in its colour and weight', act && act.col === WANT[name][1] && act.fw === '700', act);
    check(name + ': under the pointer a soft tint and one pixel up, no shadow', r.hov.sh === 'none' && r.hov.bg === WANT[name][0] && r.hov.tr === 'matrix(1, 0, 0, 1, 0, -1)', r.hov);
    check(name + ': the apps\' keys at the foot stay raised, as Ingenium\'s', r.apps.length >= 3 && r.apps.every((x) => x !== 'none'), r.apps.length);
  }
  await p.evaluate(() => { state.mode = 'standard'; try { applyMode(); } catch (e) {} state.theme = 'light'; applyTheme(); saveState(); }); await p.waitForTimeout(800);
  await p.evaluate(() => document.body.setAttribute('data-motion', 'minimal'));
  const k = await p.evaluate((sel) => { const x = [...document.querySelectorAll(sel)].find((e) => /Agenda/.test(e.textContent)); const r = x.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, KEYS);
  await p.mouse.move(k.x, k.y); await p.waitForTimeout(500);
  const still = await p.evaluate((sel) => getComputedStyle([...document.querySelectorAll(sel)].find((e) => /Agenda/.test(e.textContent))).transform, KEYS);
  check('Minimal motion: the key under the pointer stays in place', still === 'none', still);
  await p.mouse.move(900, 600); await p.evaluate(() => document.body.setAttribute('data-motion', 'full'));

  const q = await p.evaluate(() => document.querySelector('#forge-quiet-fab .forge-quiet-glyph').textContent);
  check('the Quiet Screen key shows the dove', q.indexOf(DOVE) >= 0 && q.indexOf(LEAF) < 0, q);
  const src = await p.evaluate(() => [...document.scripts].filter((s) => !s.type || s.type === 'text/javascript').map((s) => s.textContent).join('\n'));
  check('its "Quiet screen" and "I need quiet" keys and the Guide\'s entry say it with the dove; Calm mode keeps its leaf',
    src.indexOf('way("' + DOVE + '️ Quiet screen"') >= 0 && src.indexOf('way("' + DOVE + '️ I need quiet"') >= 0 && src.indexOf('{t:"' + DOVE + '️ The quiet screen",') >= 0
    && src.indexOf('["calm","' + LEAF + '",T("Calm mode"') >= 0 && src.indexOf('"' + LEAF + ' Quiet screen"') < 0);
  const pic = await p.evaluate(() => { const P = window.ForgeEmojiPics && window.ForgeEmojiPics._.pics; try { window.ForgeEmojiPics._.all(); } catch (e) {}
    const im = document.querySelector('#forge-quiet-fab .forge-quiet-glyph img.forge-emo'); return { has: !!(P && P['\u{1F54A}']), img: !!im, same: !!(im && P && im.getAttribute('src') === P['\u{1F54A}']) }; });
  check('where the side keys are shown as pictures, the Quiet key shows the dove\'s picture', pic.has && pic.img && pic.same, pic);
  if (shots) await p.screenshot({ path: shots + '/forge_keys.png', clip: { x: 1330, y: 420, width: 110, height: 470 } });
  check('no page error', errs.length === 0, errs);
  console.log(pass + ' passed, ' + fail + ' failed');
  await b.close();
  process.exit(fail ? 1 : 0);
})();
