// Pass 1117: The page, Carpe Diem's own room in its Author Studio for the page itself (p_page117.py, page_cd.js, page_cd.css).
// The build is 1117; the room stands in Start here after The Editor; the Studio steps aside to the right; a part lifts under the
// pointer and is chosen on a press, with the ring in Carpe Diem's teal by Day; a heading the Interface room names is rewritten in the
// Interface room's own store; Larger enlarges; the Look panel never covers the bar and both stay clear of the Studio; an addition
// has words of its own; a key moves down and another is set aside; each change is in the Studio's log; after a reload every change
// is laid again; Take back removes one; by Night the ring and Gold are gold; the room, its rail and the bar read in French; no page
// error. Invented words only.
// usage: node t_page1117.js <page url> <out folder>
const { chromium } = require('playwright');
const URL0 = process.argv[2], OUT = (process.argv[3] || '.') + '/';
const R = {}; let pass = 0, fail = 0; const ok = (c, w, i) => { if (c) pass++; else fail++; console.log((c ? 'PASS ' : 'FAIL ') + w + (c ? '' : '  ' + (i || ''))); };
(async () => {
  const b = await chromium.launch(); const errs = [];
  const ctx = await b.newContext({ viewport: { width: 1366, height: 860 }, deviceScaleFactor: 2, locale: 'en-GB' });
  const p = await ctx.newPage(); p.on('pageerror', e => errs.push(String(e.message).slice(0, 200)));
  const boot = async () => {
    await p.goto(URL0, { timeout: 300000 });
    await p.waitForFunction(() => window.cdAuthor && document.getElementById('section-home'), null, { timeout: 240000 });
    await p.waitForTimeout(4000);
    await p.evaluate(() => { const k = [...document.querySelectorAll('#cd-door button, #cd-door [role=button], #cd-door .cd-door-card')].find(x => /Go to Home/.test(x.textContent)); if (k) k.click(); });
    await p.waitForTimeout(1500);
    await p.evaluate(() => { const d = document.getElementById('cd-door'); if (d && d.offsetParent !== null) d.remove(); });
    await p.waitForTimeout(500);
  };
  const night = async on => { await p.evaluate(n => { try { state.themeAuto = false; state.theme = n ? 'night' : 'light'; saveState(); applyTheme(); } catch (e) {} }, on); await p.waitForTimeout(900); };
  const barOpen = () => p.evaluate(() => { const b = document.getElementById('cd-pg-bar'); return !!(b && !b.hidden); });
  const pick = async sel => { if (await barOpen()) { await p.keyboard.press('Escape'); await p.waitForTimeout(250); }
    try { await p.locator(sel).first().scrollIntoViewIfNeeded({ timeout: 8000 }); await p.waitForTimeout(300); } catch (e) {}
    const bx = await p.locator(sel).first().boundingBox(); if (!bx) return false; const x = bx.x + Math.min(bx.width / 2, 120), y = bx.y + Math.min(bx.height / 2, 14);
    await p.mouse.move(x, y); await p.waitForTimeout(250); const up = await p.evaluate(s => document.querySelector(s).classList.contains('cd-pg-up'), sel); await p.mouse.click(x, y); await p.waitForTimeout(400); return up; };
  const key = async a => { await p.click('#cd-pg-bar .cd-pg-k[data-a="' + a + '"]'); await p.waitForTimeout(500); };
  const mark = (attr, fn) => p.evaluate(([a, f]) => { document.querySelectorAll('[' + a + ']').forEach(x => x.removeAttribute(a)); const e = (new Function('return (' + f + ')'))()(); if (!e) return null; e.setAttribute(a, '1'); return e.textContent.replace(/\s+/g, ' ').trim().slice(0, 60); }, [attr, fn.toString()]);

  await boot(); await night(false);
  ok(await p.evaluate(() => window.CD_BUILD && CD_BUILD.pass === '1117' && CD_BUILD.stamp === '528171117'), 'the build is 1117');
  await p.evaluate(() => cdAuthor.go('page')); await p.waitForTimeout(1500);
  await p.screenshot({ path: OUT + 'cd_room_day.png' });
  R.roomTitle = await p.evaluate(() => { const r = document.querySelector('#cd-author .au-railbtn.on'); return r ? r.textContent.trim() : ''; });
  ok(/The page/.test(R.roomTitle), 'the room is in the Studio, after The Editor', R.roomTitle);
  await p.evaluate(() => { const k = [...document.querySelectorAll('#cd-author .au-b')].find(x => /Choose parts on the page/.test(x.textContent)); if (k) k.click(); }); await p.waitForTimeout(1200);
  R.dock = await p.evaluate(() => { const r = document.getElementById('cd-author').getBoundingClientRect(); return { dock: document.body.classList.contains('cd-pg-dock'), left: Math.round(r.left), width: Math.round(r.width) }; });
  ok(R.dock.dock && R.dock.left > 700, 'the Studio steps aside to the right', JSON.stringify(R.dock));
  // a heading on Home
  R.h = await mark('data-t-h', () => [...document.querySelectorAll('#section-home h2')].find(x => /Current readings/.test(x.textContent)));
  ok(!!R.h, 'a part to work on', R.h);
  ok(await pick('[data-t-h]'), 'it lifts under the pointer');
  R.bar = await p.evaluate(() => { const b = document.getElementById('cd-pg-bar'); return b && !b.hidden ? b.querySelector('.cd-pg-what').textContent : ''; });
  ok(/\u201c/.test(R.bar), 'pressed, it is chosen and the bar names it', R.bar);
  R.ringDay = await p.evaluate(() => getComputedStyle(document.querySelector('.cd-pg-ch')).outlineColor);
  ok(R.ringDay === 'rgb(27, 107, 147)', 'by Day the ring is Carpe Diem\'s teal', R.ringDay);
  // Rewrite in place
  await key('rewrite'); await p.keyboard.press('Control+A'); await p.keyboard.type('A quiet hour, kept for the work that matters.'); await p.keyboard.press('Enter'); await p.waitForTimeout(900);
  R.h1 = await p.evaluate(() => { const h = document.querySelector('[data-t-h]'); return h ? h.textContent.trim() : ''; });
  ok(R.h1 === 'A quiet hour, kept for the work that matters.', 'rewritten where it stands', R.h1);
  // Look: larger
  const built = await p.evaluate(() => parseFloat(getComputedStyle(document.querySelector('[data-t-h]')).fontSize));
  await pick('[data-t-h]'); await key('look');
  R.clear = await p.evaluate(() => { const st = document.getElementById('cd-author').getBoundingClientRect(), b = document.getElementById('cd-pg-bar').getBoundingClientRect(), k = document.getElementById('cd-pg-look').getBoundingClientRect(); const off = (a, c) => a.right <= c.left + 1 || a.left >= c.right - 1; return off(b, st) && off(k, st); });
  R.panelOverBar = await p.evaluate(() => { const b = document.getElementById('cd-pg-bar').getBoundingClientRect(), k = document.getElementById('cd-pg-look').getBoundingClientRect(); return !(k.bottom <= b.top + 1 || k.top >= b.bottom - 1 || k.right <= b.left + 1 || k.left >= b.right - 1); });
  ok(!R.panelOverBar, 'the Look panel never covers the bar');
  ok(R.clear, 'the bar and the Look panel stay clear of the Studio');
  await p.click('#cd-pg-look .cd-pg-k:has-text("Larger")'); await p.waitForTimeout(600);
  const big = await p.evaluate(() => parseFloat(getComputedStyle(document.querySelector('[data-t-h]')).fontSize));
  ok(big > built * 1.05, 'Larger makes it larger', built + ' -> ' + big);
  await p.screenshot({ path: OUT + 'cd_day_look.png' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  // Add after, with words of its own
  await pick('[data-t-h]'); await key('add'); await p.keyboard.press('Control+A'); await p.keyboard.type('Everything kept here stays on this desk.'); await p.keyboard.press('Enter'); await p.waitForTimeout(900);
  R.adds = await p.evaluate(() => [...document.querySelectorAll('.cd-pg-add')].map(x => x.textContent.trim()));
  ok(R.adds.length === 1 && /stays on this desk/.test(R.adds[0]), 'an addition with its own words', JSON.stringify(R.adds));
  await pick('[data-t-h]'); await p.waitForTimeout(1200); await p.screenshot({ path: OUT + 'cd_day_bar.png' });
  // a card: delete; another: move
  R.card = await mark('data-t-c', () => [...document.querySelectorAll('#section-home button')].find(x => x.textContent.trim() === 'Editing Mode'));
  ok(!!R.card, 'a key on Home', R.card);
  if (R.card) {
    await pick('[data-t-c]');
    const before = await p.evaluate(() => { const c = document.querySelector('[data-t-c]'); return [...c.parentElement.children].indexOf(c); });
    await key('down');
    const after = await p.evaluate(() => { const c = document.querySelector('[data-t-c]'); return [...c.parentElement.children].indexOf(c); });
    ok(after === before + 1, 'moved down one place', before + ' -> ' + after);
    await mark('data-t-d', () => [...document.querySelectorAll('#section-home button')].find(x => x.textContent.trim() === 'Weekly synthesis'));
    await pick('[data-t-d]'); await key('delete');
    ok(await p.evaluate(() => document.querySelector('[data-t-d]').getAttribute('data-cd-pg-hidden')) === '1', 'deleted (set aside, kept to take back)');
  }
  R.ops = await p.evaluate(() => (cdAuthor.store().page || []).map(o => o.t).join(','));
  R.log = await p.evaluate(() => (cdAuthor.store().log || []).slice(0, 6).map(e => (e.rooms || []).join('+')).join(' | '));
  ok(/page/.test(R.log), 'each change is in the Studio\'s log', R.log);
  // kept over a reload
  await boot();
  await p.waitForTimeout(2500);
  R.after = await p.evaluate(() => ({ adds: document.querySelectorAll('.cd-pg-add').length, hidden: document.querySelectorAll('[data-cd-pg-hidden]').length, sized: document.querySelectorAll('[data-cd-pg-size]').length,
    text: [...document.querySelectorAll('#section-home h1,#section-home h2,#section-home h3,#section-home p')].some(x => x.textContent.trim() === 'A quiet hour, kept for the work that matters.'),
    order: [...document.querySelectorAll('#section-home button')].map(x => x.textContent.trim()).filter(t => /^(Editing Mode|Rhythm of the day)$/.test(t)).join(' > ') }));
  R.waiting = await p.evaluate(() => { cdAuthor.go('page'); return [...document.querySelectorAll('#cd-author .cd-pg-crow')].map(x => x.textContent.replace(/\s+/g, ' ').trim().slice(0, 80)); });
  ok(R.after.adds === 1 && R.after.sized === 1 && R.after.text && R.after.hidden === (R.card ? 1 : 0) && R.after.order === 'Rhythm of the day > Editing Mode', 'every change is laid again after a reload', JSON.stringify(R.after) + ' ops ' + R.ops + ' rows ' + JSON.stringify(R.waiting));
  // Take back the newest, from the room
  await p.evaluate(() => cdAuthor.go('page')); await p.waitForTimeout(1200);
  const n0 = await p.evaluate(() => cdAuthor.store().page.length);
  await p.evaluate(() => { const k = [...document.querySelectorAll('#cd-author .cd-pg-crow .cd-pg-k')].find(x => /Take back/.test(x.textContent)); if (k) k.click(); }); await p.waitForTimeout(1000);
  const n1 = await p.evaluate(() => cdAuthor.store().page.length);
  ok(n1 === n0 - 1, 'Take back removes one change', n0 + ' -> ' + n1);
  await p.evaluate(() => { const h = [...document.querySelectorAll('#cd-author .cd-pg-sec')].find(x => /Changes on this page/.test(x.textContent)); if (h) h.scrollIntoView({ block: 'start' }); }); await p.waitForTimeout(500);
  await p.screenshot({ path: OUT + 'cd_room_day_after.png' });
  // by Night
  await night(true);
  await p.evaluate(() => { const k = [...document.querySelectorAll('#cd-author .au-b')].find(x => /Choose parts on the page/.test(x.textContent)); if (k) k.click(); }); await p.waitForTimeout(1200);
  await mark('data-t-h', () => { const v = document.getElementById('section-home'); return [...v.querySelectorAll('h1,h2,h3,p')].find(x => x.textContent.trim() === 'A quiet hour, kept for the work that matters.'); });
  await pick('[data-t-h]'); await p.waitForTimeout(1200);
  R.ringNight = await p.evaluate(() => { const c = document.querySelector('.cd-pg-ch'); return c ? getComputedStyle(c).outlineColor : ''; });
  ok(R.ringNight === 'rgb(212, 178, 106)', 'by Night the ring is gold', R.ringNight);
  await p.screenshot({ path: OUT + 'cd_night_bar.png' });
  await key('look'); await p.waitForTimeout(400); await p.click('#cd-pg-look .cd-pg-k:has-text("Gold")'); await p.waitForTimeout(1200);
  R.goldNight = await p.evaluate(() => getComputedStyle(document.querySelector('[data-t-h]')).color);
  ok(R.goldNight === 'rgb(224, 187, 99)', 'by Night Gold is its own gold', R.goldNight);
  await p.screenshot({ path: OUT + 'cd_night_look.png' });
  await p.keyboard.press('Escape'); await p.keyboard.press('Escape'); await p.waitForTimeout(600);
  await p.evaluate(() => { const h = [...document.querySelectorAll('#cd-author .cd-pg-sec')].find(x => /Changes on this page/.test(x.textContent)); if (h) h.scrollIntoView({ block: 'start' }); }); await p.waitForTimeout(500);
  await p.screenshot({ path: OUT + 'cd_room_night.png' });
  R.names = await p.evaluate(() => [...document.querySelectorAll('#cd-author .cd-pg-outline .cd-pg-name')].map(x => x.textContent.slice(0, 50)).slice(0, 8));
  // in French: the rail, the room and the bar read as the Studio's French table writes them
  await night(false);
  await p.evaluate(() => { try { state.lang = 'fr'; saveState(); if (typeof applyLang === 'function') applyLang(); } catch (e) {} }); await p.waitForTimeout(1800);
  await p.evaluate(() => { const k = [...document.querySelectorAll('#cd-author .au-railbtn')].find(x => /La page|The page/.test(x.textContent)); if (k) k.click(); }); await p.waitForTimeout(1800);
  R.fr = await p.evaluate(() => { const r = document.getElementById('cd-author'); const t = r ? r.innerText.replace(/\s+/g, ' ') : ''; const rail = r ? [...r.querySelectorAll('.au-railbtn')].map(x => x.textContent).join('|') : '';
    return { rail: /La page/.test(rail), parts: /Les parties de cette page/.test(t), changes: /Changements sur cette page/.test(t), versions: /Garder cette version/.test(t) }; });
  ok(R.fr.rail && R.fr.parts && R.fr.changes && R.fr.versions, 'the room and its rail read in French', JSON.stringify(R.fr));
  if (!(await p.evaluate(() => document.body.classList.contains('cd-pg-on')))) await p.evaluate(() => { const k = [...document.querySelectorAll('#cd-author .au-b')].find(x => /Choisir des parties sur la page|Choose parts on the page/.test(x.textContent)); if (k) k.click(); });
  await p.waitForTimeout(1200);
  await mark('data-t-h', () => [...document.querySelectorAll('#section-home h1,#section-home h2,#section-home h3,#section-home p')].find(x => x.textContent.trim() === 'A quiet hour, kept for the work that matters.'));
  await pick('[data-t-h]'); await p.waitForTimeout(1500);
  R.frBar = await p.evaluate(() => { const b = document.getElementById('cd-pg-bar'); return b && !b.hidden ? b.innerText.replace(/\s+/g, ' ') : ''; });
  ok(/Réécrire/.test(R.frBar) && /Couper/.test(R.frBar) && /Autour/.test(R.frBar) && /Terminé/.test(R.frBar), "the bar's keys read in French", R.frBar);
  ok(/Titre : \u00ab /.test(R.frBar), "the part's words are quoted as French quotes them", R.frBar.slice(0, 60));
  await p.screenshot({ path: OUT + 'cd_fr_bar.png' });
  await p.keyboard.press('Escape'); await p.evaluate(() => { try { state.lang = 'en'; saveState(); if (typeof applyLang === 'function') applyLang(); } catch (e) {} }); await p.waitForTimeout(800);
  ok(errs.length === 0, 'no page errors', JSON.stringify(errs.slice(0, 4)));
  console.log(JSON.stringify(R));
  await b.close(); console.log(pass + ' passed, ' + fail + ' failed');
})().catch(e => { console.log('FAIL the check stopped: ' + e.message); process.exit(1); });
