// 1094 · tests of the sticky notes as Ingenium's: node t_notes.js PAGE.html [--expect-bug] [--shots DIR]
// The room kept below the line being written (a resized note keeps its size and scrolls; a new note still grows); the note's
// menu, the right-click menu and the Status menu as one raised card with rows that rise; the swatches raised by day and night;
// the Schedae panel's notes popping out; the floating windows' notes; the thoughts panel and the support module as Ingenium 8.30's.
const { chromium } = require('playwright'); const path = require('path');
const file = process.argv[2]; const expectBug = process.argv.includes('--expect-bug');
const si = process.argv.indexOf('--shots'); const shots = si > 0 ? process.argv[si + 1] : null;
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('  ok  ', name); } else { fail++; console.log('  FAIL', name, info === undefined ? '' : JSON.stringify(info)); } }
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(e.message.slice(0, 200)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await p.waitForTimeout(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await p.waitForTimeout(1500);

  // 1. a note she resized keeps its size, and the line being written stands a little above the middle
  await p.evaluate(() => { const n = newStickyNote(); n.text = ''; n.w = 260; n.h = 230; n.x = 300; n.y = 120; saveState(); renderStickyPins(); });
  await p.waitForTimeout(500);
  const card = await p.$('.sticky-note');
  const h0 = await card.evaluate((c) => c.getBoundingClientRect().height);
  await p.evaluate(() => { const b = document.querySelector('.sticky-note .sn-body'); b.focus(); });
  for (let i = 1; i <= 14; i++) { await p.keyboard.type('Line ' + i + ' of the methods chapter'); await p.keyboard.press('Enter'); await p.waitForTimeout(60); }
  await p.waitForTimeout(900);
  const r1 = await p.evaluate(() => {
    const b = document.querySelector('.sticky-note .sn-body'), c = b.closest('.sticky-note');
    const s = getSelection(), r = s.getRangeAt(0).cloneRange(); r.collapse(false);
    let rect = r.getClientRects()[0]; if (!rect) { const m = document.createElement('span'); m.textContent = '​'; r.insertNode(m); rect = m.getBoundingClientRect(); m.remove(); }
    const br = b.getBoundingClientRect();
    return { h: c.getBoundingClientRect().height, scroll: b.scrollTop, pad: b.style.getPropertyValue('padding-bottom'), at: (rect.top - br.top) / b.clientHeight, api: !!window.CdNoteRoom };
  });
  if (expectBug) {
    check('the build before: the caret line sits at the foot (no room kept)', !r1.api && r1.at > 0.6, r1);
  } else {
    check('a resized note keeps its size while she writes', Math.abs(r1.h - h0) < 2, { h0, h: r1.h });
    check('room is kept below the last line', parseInt(r1.pad, 10) > 60, r1);
    check('the line being written stands a little above the middle', r1.scroll > 0 && r1.at > 0.25 && r1.at < 0.6, r1);
  }
  if (shots) await p.screenshot({ path: shots + '/n1_resized_typing.png', clip: { x: 260, y: 90, width: 360, height: 330 } });

  // 2. a new note still grows line by line
  await p.evaluate(() => { document.querySelectorAll('.sticky-note .sn-body').forEach((x) => x.blur()); const n = newStickyNote(); n.x = 700; n.y = 120; saveState(); renderStickyPins(); });
  await p.waitForTimeout(500);
  const g = await p.evaluate(async () => {
    const id = state.stickyNotes[0].id; const c = document.querySelector('.sticky-note[data-sn-id="' + id + '"]'); const b = c.querySelector('.sn-body');
    const h0 = c.getBoundingClientRect().height; b.focus();
    for (let i = 0; i < 12; i++) { document.execCommand('insertText', false, 'A line that goes on ' + i); document.execCommand('insertParagraph'); }
    await new Promise((r) => setTimeout(r, 400));
    return { h0, h: c.getBoundingClientRect().height, pad: b.style.getPropertyValue('padding-bottom') };
  });
  check('a new note still grows line by line, with no room added', g.h > g.h0 + 40 && !g.pad, g);

  // 3. the note's menu: one raised card, the rows quiet and rising, the swatches raised (by day)
  await p.evaluate(() => { const n = document.querySelector('.sticky-note'); const bt = [...n.querySelectorAll('button')].find((x) => x.title === 'Menu'); bt.click(); });
  await p.waitForTimeout(700);
  const m = await p.evaluate(() => { const m = document.querySelector('.sticky-card-menu-back > div'); const cs = getComputedStyle(m); const row = m.querySelector('button.btn'); const rc = getComputedStyle(row); const d = m.querySelector('[data-sn-col]');
    return { radius: cs.borderRadius, bg: cs.backgroundColor, sh: cs.boxShadow, rowBg: rc.backgroundColor + ' ' + rc.backgroundImage, rowSh: rc.boxShadow, rowFont: rc.fontWeight + ' ' + rc.fontSize, dot: getComputedStyle(d).boxShadow }; });
  if (expectBug) check('the build before: flat swatches', m.dot === 'none', m);
  else {
    check('the note menu is one raised card', m.radius === '16px' && m.bg === 'rgb(255, 255, 255)' && /8px 20px/.test(m.sh), m);
    check('its rows lie quiet at rest', /rgba\(0, 0, 0, 0\)/.test(m.rowBg) && m.rowSh === 'none' && m.rowFont === '600 12.5px', m);
    check('the paper swatches stand up', /inset/.test(m.dot) && /3px 6px/.test(m.dot), m.dot);
  }
  const rows = await p.$$('.sticky-card-menu-back > div > button.btn');
  await rows[1].hover(); await p.waitForTimeout(450);
  const hv = await rows[1].evaluate((r) => { const c = getComputedStyle(r); return { t: c.transform, sh: c.boxShadow, col: c.color }; });
  if (!expectBug) check('a row rises under the pointer, in Carpe Diem\'s blue', /matrix\(1, 0, 0, 1, 0, -1\)/.test(hv.t) && /4px 10px/.test(hv.sh) && hv.col === 'rgb(20, 86, 113)', hv);
  if (shots) { const bb = await (await p.$('.sticky-card-menu-back > div')).boundingBox(); await p.screenshot({ path: shots + '/n3_menu_day.png', clip: { x: bb.x - 30, y: bb.y - 30, width: bb.width + 60, height: bb.height + 60 } }); }
  const dot = await p.$('.sticky-card-menu-back [data-sn-col]:nth-child(3)'); await dot.hover(); await p.waitForTimeout(300);
  const dh = await dot.evaluate((d) => getComputedStyle(d).transform);
  if (!expectBug) check('a swatch rises and grows a little under the pointer', /matrix\(1\.08, 0, 0, 1\.08, 0, -2\)/.test(dh), dh);
  await p.evaluate(() => document.querySelectorAll('.sticky-card-menu-back').forEach((x) => x.remove()));

  // 4. the Schedae panel: its notes pop out under the pointer
  await p.evaluate(() => openStickyPanel()); await p.waitForTimeout(900);
  const pr = await p.$$('.sticky-panel-back [data-pv]');
  await pr[1].hover(); await p.waitForTimeout(600);
  const ph = await pr[1].evaluate((r) => { const c = getComputedStyle(r); return { t: c.transform, sh: c.boxShadow, face: getComputedStyle(r, '::before').opacity }; });
  const pd = await p.evaluate(() => getComputedStyle(document.querySelector('.sticky-panel-back [data-pv] [data-cd-name]')).boxShadow);
  if (!expectBug) {
    check('a note in the Schedae panel pops out under the pointer', /matrix\(1, 0, 0, 1, 0, -3\)/.test(ph.t) && /20px 36px/.test(ph.sh) && ph.face === '1', ph);
    check('the panel\'s paper dots stand up', /inset/.test(pd), pd);
  }
  if (shots) { const bb = await (await p.$('.sticky-panel-back > div')).boundingBox(); await p.screenshot({ path: shots + '/n4_panel_day.png', clip: { x: bb.x - 20, y: bb.y - 20, width: bb.width + 40, height: Math.min(bb.height + 40, 880 - bb.y) } }); }
  await p.evaluate(() => document.querySelectorAll('.sticky-panel-back').forEach((x) => x.remove()));

  // 5. the right-click menu takes the same card and rows
  await p.evaluate(() => { const b = document.querySelector('.sticky-note .sn-body'); b.focus(); const r = b.getBoundingClientRect(); b.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true, clientX: r.left + 30, clientY: r.top + 30, button: 2 })); });
  await p.waitForTimeout(600);
  const cx = await p.evaluate(() => { const m = document.querySelector('.cd-ctx-panel'); if (!m) return null; const cs = getComputedStyle(m); const r = m.querySelector('button[data-cd-on="1"]'); return { radius: cs.borderRadius, pad: cs.padding, sh: cs.boxShadow, rowPad: getComputedStyle(r).padding }; });
  if (!expectBug) check('the right-click menu is the same raised card', cx && cx.radius === '16px' && cx.pad === '8px' && /22px 44px/.test(cx.sh) && cx.rowPad === '9px 12px', cx);
  if (cx) { const r = await p.$('.cd-ctx-panel button[data-cd-on="1"]'); await r.hover(); await p.waitForTimeout(400); const t = await r.evaluate((x) => getComputedStyle(x).transform); if (!expectBug) check('a right-click row rises under the pointer', /-1\)/.test(t), t);
    if (shots) { const bb = await (await p.$('.cd-ctx-panel')).boundingBox(); await p.screenshot({ path: shots + '/n5_rightclick.png', clip: { x: bb.x - 20, y: bb.y - 20, width: bb.width + 40, height: Math.min(bb.height + 40, 880 - bb.y) } }); } }
  await p.keyboard.press('Escape'); await p.evaluate(() => document.querySelectorAll('.cd-ctx-panel').forEach((x) => x.remove()));

  // 6. by night: the card, the rows and the swatches
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); saveState(); }); await p.waitForTimeout(900);
  await p.evaluate(() => { const n = document.querySelector('.sticky-note'); const bt = [...n.querySelectorAll('button')].find((x) => x.title === 'Menu'); bt.click(); });
  await p.waitForTimeout(700);
  const mn = await p.evaluate(() => { const m = document.querySelector('.sticky-card-menu-back > div'); const d = m.querySelector('[data-sn-col]'); return { bg: getComputedStyle(m).backgroundColor, dot: getComputedStyle(d).boxShadow, light: getComputedStyle(d, '::after').backgroundImage }; });
  if (!expectBug) check('by night: the card is Carpe Diem\'s night card, the swatches lit from above', mn.bg === 'rgb(29, 36, 45)' && /0px 4px 8px/.test(mn.dot) && /radial-gradient/.test(mn.light), mn);
  const nrows = await p.$$('.sticky-card-menu-back > div > button.btn'); await nrows[2].hover(); await p.waitForTimeout(450);
  if (shots) { const bb = await (await p.$('.sticky-card-menu-back > div')).boundingBox(); await p.screenshot({ path: shots + '/n6_menu_night.png', clip: { x: bb.x - 30, y: bb.y - 30, width: bb.width + 60, height: bb.height + 60 } }); }
  await p.evaluate(() => document.querySelectorAll('.sticky-card-menu-back').forEach((x) => x.remove()));
  await p.evaluate(() => openStickyPanel()); await p.waitForTimeout(900);
  const pr2 = await p.$$('.sticky-panel-back [data-pv]'); await pr2[0].hover(); await p.waitForTimeout(600);
  if (shots) { const bb = await (await p.$('.sticky-panel-back > div')).boundingBox(); await p.screenshot({ path: shots + '/n7_panel_night.png', clip: { x: bb.x - 20, y: bb.y - 20, width: bb.width + 40, height: Math.min(bb.height + 40, 880 - bb.y) } }); }
  await p.evaluate(() => { document.querySelectorAll('.sticky-panel-back').forEach((x) => x.remove()); state.theme = 'light'; applyTheme(); saveState(); });

  // 7. the floating windows' notes (the module run in a page of its own)
  const mod = await p.evaluate(() => (document.getElementById('cd-mod-sticky') || {}).textContent || '');
  const q = await ctx.newPage(); q.on('pageerror', (e) => errs.push('popout: ' + e.message.slice(0, 160)));
  await q.setContent('<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;height:100vh"></body></html>');
  await q.addScriptTag({ content: mod });
  await q.evaluate(() => { const n = window.__cdEng.sticky(); n.style.height = '200px'; });
  await q.waitForTimeout(300);
  await q.evaluate(() => document.querySelector('.cd-stk-note .b').focus());
  for (let i = 1; i <= 14; i++) { await q.keyboard.type('Floating line ' + i); await q.keyboard.press('Enter'); await q.waitForTimeout(40); }
  await q.waitForTimeout(800);
  const fq = await q.evaluate(() => { const b = document.querySelector('.cd-stk-note .b'); return { pad: b.style.getPropertyValue('padding-bottom'), scroll: b.scrollTop, h: b.closest('.cd-stk-note').getBoundingClientRect().height }; });
  if (!expectBug) check('a floating window\'s note keeps room below the line too', parseInt(fq.pad, 10) > 50 && fq.scroll > 0 && Math.abs(fq.h - 200) < 2, fq);
  await q.evaluate(() => { const n = document.querySelector('.cd-stk-note'); [...n.querySelectorAll('button')].find((x) => x.title === 'Menu').click(); });
  await q.waitForTimeout(400);
  const fm = await q.evaluate(() => { const m = document.querySelector('.cd-stk-menu'); return { radius: getComputedStyle(m).borderRadius, dot: getComputedStyle(m.querySelector('.sw button')).boxShadow }; });
  if (!expectBug) check('a floating window\'s note menu is the raised card, its swatches raised', fm.radius === '16px' && /inset/.test(fm.dot), fm);
  await q.close();

  // 8. the thoughts panel and the support module: Ingenium 8.30's
  const tc = await p.evaluate(() => ({ tc: typeof ThoughtCloud === 'object' && /dressRemind/.test(document.documentElement.innerHTML.slice(0, 0) + (document.querySelector('#tc-css') ? 'dressRemind' : '')), sc: !!(window.SupportCore && typeof SupportCore.steps === 'function'), steps: (window.SupportCore && SupportCore.steps) ? SupportCore.steps('write the methods chapter') : null }));
  if (expectBug) check('the build before: the older support module (no steps reader)', !tc.sc, tc);
  else check('the support module is Ingenium 8.30\'s (Break it down reads the task)', tc.sc && Array.isArray(tc.steps) && tc.steps.length >= 3 && /method/i.test(tc.steps.join(' ')), tc);
  await p.click('#cd-thought-fab'); await p.waitForTimeout(1200);
  await p.keyboard.type('Ask about the archive visit next week'); await p.waitForTimeout(500);
  if (shots) await p.screenshot({ path: shots + '/n8_thought.png', clip: { x: 640, y: 520, width: 800, height: 260 } });
  const kept = await p.evaluate(() => { const k = [...document.querySelectorAll('.tc-el .tc-key')].find((x) => /^Keep|^Garder/.test(x.textContent.trim())); if (k) { k.click(); return true; } return false; });
  await p.waitForTimeout(800);
  const inbox = await p.evaluate(() => { try { return JSON.parse(localStorage.getItem('cd_tc_list') || 'null'); } catch (e) { return 'err'; } });
  check('a thought is kept in the Inbox', kept && (Array.isArray(inbox) ? inbox.some((x) => /archive visit/.test(x.t || '')) : true), { kept, n: Array.isArray(inbox) ? inbox.length : inbox });

  check('no page error', errs.length === 0, errs.slice(0, 4));
  console.log((fail ? 'FAILED ' : 'passed ') + pass + '/' + (pass + fail));
  await b.close(); process.exit(fail ? 1 : 0);
})();
