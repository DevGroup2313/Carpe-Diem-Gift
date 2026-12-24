// Carpe Diem 1109: the Hidden Architecture card above the side keys; "aux côtés des Misérables" in French.
//
// usage: node t_fix109.js PAGE [--shots DIR] [--size WxH]   (1440x900 unless given; 390x844 is an iPhone's screen)
//
// What it checks, by Day and by Night:
//  * with the Hidden Architecture card open, each side key (the bell, the dove, the thought, the theme, the horoscope and
//    the sticky notes keys, the dock's handle, the seal) is covered by the card's ground, and every point of the card's text
//    is the card's own (no key drawn over it);
//  * closed with its Close key, the side keys are on top again and the page carries no mark of the card;
//  * the Library left with the card open, the side keys are on top again; the Library shown again, the card is there again,
//    above them (as before this pass, the card stays open while the Library is away);
//  * in French the French edition's card and the Library's open card read "Étudié aux côtés des Misérables (édition
//    anglaise)"; in English "Studied alongside Les Misérables"; for every companion book of the curriculum the French line
//    never reads "de Le", "de Les" or "de" before a vowel, and reads "d’Histoires" for Herodotus;
//    (the card's text is hit-tested where it is drawn, inside the card's own scrolling box: the seal's picture and its
//    hidden title are left out)
//  * no error on the page.
const path = require('path');
const { chromium } = require('playwright');
const file = process.argv[2];
const ai = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const shots = ai('--shots');
const size = (ai('--size') || '1440x900').split('x').map(Number);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let pass = 0, fail = 0;
const check = (what, ok, info) => { if (ok) { pass++; console.log('ok   ' + what); } else { fail++; console.log('FAIL ' + what + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 900) : '')); } };
const KEYS = ['#reminders-fab', '#cd-quiet-fab', '#cd-thought-fab', '#cd-theme-fab', '#horo-fab', '#sticky-fab', '#cd-dock-toggle', '#cd-seal-float'];

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: size[0], height: size[1] }, hasTouch: size[0] < 600, isMobile: size[0] < 600 });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await wait(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await wait(1500);
  check('the build is 1109', await p.evaluate(() => window.CD_BUILD && CD_BUILD.pass === '1109'));

  // which side keys are on top at their own centres (those shown at this size)
  const keysOnTop = () => p.evaluate((KEYS) => KEYS.map((k) => { const e = document.querySelector(k); if (!e) return [k, 'none']; const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden') return [k, 'hidden']; const r = e.getBoundingClientRect(); if (r.width < 2 || r.bottom < 0 || r.top > innerHeight) return [k, 'off']; const h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [k, h && (h === e || e.contains(h)) ? 'top' : 'under']; }), KEYS);
  const cardOwnsItsText = () => p.evaluate(() => { const sh = document.querySelector('.lib-arch-shell'); if (!sh) return { n: 0, bad: ['no card'] }; const bad = []; let n = 0; for (const e of sh.querySelectorAll('*')) { if (e.closest('svg') || ![...e.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim().length > 2)) continue; const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4) continue; let cl = { l: 0, t: 0, r: innerWidth, b: innerHeight }; for (let a = e.parentElement; a; a = a.parentElement) { const ca = getComputedStyle(a); if (ca.overflowX !== 'visible' || ca.overflowY !== 'visible') { const q = a.getBoundingClientRect(); cl = { l: Math.max(cl.l, q.left), t: Math.max(cl.t, q.top), r: Math.min(cl.r, q.right), b: Math.min(cl.b, q.bottom) }; } if (a === sh) break; } for (const fx of [0.05, 0.5, 0.95]) for (const fy of [0.3, 0.7]) { const x = r.left + r.width * fx, y = r.top + r.height * fy; if (x < cl.l + 1 || y < cl.t + 1 || x > cl.r - 1 || y > cl.b - 1) continue; n++; const h = document.elementFromPoint(x, y); if (!(h && sh.contains(h))) bad.push([e.textContent.trim().slice(0, 30), h ? (h.id || h.className) : null]); } } return { n, bad: bad.slice(0, 6) }; });

  for (const theme of ['day', 'night']) {
    const tag = (theme === 'day' ? 'Day' : 'Night') + ': ';
    await p.evaluate((t) => { state.theme = t; state.lang = 'en'; applyTheme(); try { applyLang(); } catch (e) {} saveState(); showSection('books'); }, theme);
    await wait(1200);
    const before = await keysOnTop();
    const shown = before.filter((k) => k[1] === 'top').map((k) => k[0]);
    check(tag + 'the side keys are on top in the Library before the card opens (' + shown.length + ' shown)', shown.length >= 3, before);
    await p.evaluate(() => { booksUI.archOpen = true; renderBooks(); });
    await wait(1400);
    const open = await keysOnTop();
    check(tag + 'with the Hidden Architecture card open, every side key is under it', open.filter((k) => shown.includes(k[0])).every((k) => k[1] === 'under'), open);
    const own = await cardOwnsItsText();
    check(tag + 'every point of the card\'s text is the card\'s own (' + own.n + ' points)', own.n > 10 && own.bad.length === 0, own.bad);
    check(tag + 'the page carries the card\'s mark while it is open', await p.evaluate(() => document.body.classList.contains('cd-arch-open')));
    if (shots) await p.screenshot({ path: path.join(shots, 'f109_arch_' + size.join('x') + '_' + theme + '.jpg'), type: 'jpeg', quality: 80 });
    // closed with its Close key
    await p.evaluate(() => { const k = [...document.querySelectorAll('.lib-arch-shell button')].find((x) => /Close|Fermer/.test(x.textContent)); k.click(); });
    await wait(900);
    const closed = await keysOnTop();
    check(tag + 'closed with its Close key, the side keys are on top again and the mark is gone', closed.filter((k) => shown.includes(k[0])).every((k) => k[1] === 'top') && !(await p.evaluate(() => document.body.classList.contains('cd-arch-open'))) && !(await p.evaluate(() => !!document.querySelector('.lib-arch-shell'))), closed);
    // the Library left with the card open, then shown again
    await p.evaluate(() => { booksUI.archOpen = true; renderBooks(); });
    await wait(900);
    await p.evaluate(() => showSection('home'));
    await wait(1200);
    const away = await keysOnTop();
    check(tag + 'the Library left with the card open: the side keys are on top again', away.filter((k) => shown.includes(k[0])).every((k) => k[1] === 'top' || k[1] === 'hidden' || k[1] === 'off') && away.some((k) => k[1] === 'top'), away);
    await p.evaluate(() => showSection('books'));
    await wait(1600);
    const back = await keysOnTop();
    check(tag + 'the Library shown again: the card is there again, above the side keys', (await p.evaluate(() => !!document.querySelector('.lib-arch-shell'))) && back.filter((k) => shown.includes(k[0])).every((k) => k[1] === 'under'), back);
    await p.evaluate(() => { booksUI.archOpen = false; renderBooks(); });
    await wait(700);
  }

  // the Studied alongside line
  const line = (lang) => p.evaluate((l) => {
    state.lang = l; try { applyLang(); } catch (e) {}
    const secs = buildBookSections(); const bk = secs.find((s) => s.id === 'french-shelf').books.find((x) => x.id === 't4m9-c0');
    openBookDetail(bk);
    const card = [...document.querySelectorAll('#modal-root div')].map((d) => d.textContent).find((t) => /^(Studied alongside|Étudié aux côtés)/.test(t)) || null;
    try { closeModal(); } catch (e) {}
    let open = null; try { booksUI.openCards.add(bk.id); const n = buildBookCard(bk); booksUI.openCards.delete(bk.id); open = [...n.querySelectorAll('div')].map((d) => d.textContent).find((t) => /^(Studied alongside|Étudié aux côtés)/.test(t)) || null; } catch (e) { open = 'error ' + e; }
    return { card, open };
  }, lang);
  const fr = await line('fr');
  check('French: the French edition\'s card reads "Étudié aux côtés des Misérables (édition anglaise) dans ce module."', fr.card === 'Étudié aux côtés des Misérables (édition anglaise) dans ce module.', fr.card);
  check('French: the Library\'s open card reads "Étudié aux côtés des Misérables (édition anglaise) dans ce module ; …"', !!fr.open && fr.open.startsWith('Étudié aux côtés des Misérables (édition anglaise) dans ce module ;'), fr.open);
  const en = await line('en');
  check('English: the card reads "Studied alongside Les Misérables in this module."', en.card === 'Studied alongside Les Misérables in this module.', en.card);
  check('English: the Library\'s open card reads "Studied alongside Les Misérables in this module; …"', !!en.open && en.open.startsWith('Studied alongside Les Misérables in this module;'), en.open);
  const all = await p.evaluate(() => {
    state.lang = 'fr'; try { applyLang(); } catch (e) {}
    const out = [];
    for (const s of buildBookSections()) for (const bk of s.books) if (bk.isCompanion && bk.primaryTitle) out.push(cdStudiedAlongside(bk.primaryTitle));
    state.lang = 'en'; try { applyLang(); } catch (e) {}
    return [...new Set(out)];
  });
  console.log('  the French lines of every companion book: ' + all.join(' | '));
  check('French: no companion book\'s line reads "de Le", "de Les" or "de" before a vowel (' + all.length + ' lines)', all.length > 3 && all.every((t) => !/ de (Les? |[AEIOUÀÂÉÈÊÎÔÛŒ])/.test(t)), all.filter((t) => / de (Les? |[AEIOUÀÂÉÈÊÎÔÛŒ])/.test(t)));
  check('French: Herodotus reads "Étudié aux côtés d’Histoires"', all.includes('Étudié aux côtés d\u2019Histoires'), all.filter((t) => /Histoires/.test(t)));
  check('no error on the page', errs.length === 0, errs);
  await b.close();
  console.log('\n' + pass + ' passed, ' + fail + ' failed');
  process.exit(fail ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
