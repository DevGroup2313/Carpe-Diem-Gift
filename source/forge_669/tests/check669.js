// 669 checks: the door's anvil (no square), the panels' anvil (no square; a press flares and throws sparks; nothing under reduced motion),
// the scroll fade, no page errors. Shots for review, Day and Night, laptop and phone.
const path = require('path'); const { chromium } = require('playwright');
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const [file, out] = process.argv.slice(2);
const res = []; const ok = (name, pass, info) => { res.push({ name, pass: !!pass, info }); };
(async () => {
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    for (const reduced of [false, true]) {
      if (reduced && w < 600) continue;
      const b = await chromium.launch(); const phone = w < 600;
      const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: phone, hasTouch: phone, reducedMotion: reduced ? 'reduce' : 'no-preference' });
      const p = await ctx.newPage(); const errs = [];
      p.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
      await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await wait(4000);
      for (const t of ['light', 'night']) {
        const tag = (t === 'light' ? 'day' : 'night') + '_' + w + (reduced ? '_still' : '');
        await p.evaluate((t) => { state.themeAuto = false; state.theme = t; state.lang = 'en'; saveState(); applyTheme(); cdShowDoor(); }, t); await wait(1200);
        // the door's anvil
        const stage = p.locator('#cd-door .cdx-stage').first();
        if (!reduced) { await stage.screenshot({ path: `${out}/door_${tag}.png` }); }
        await stage.click(); await wait(220);
        const doorSparks = await p.evaluate(() => { const c = document.querySelector('#cd-door .cdx-sparks'); if (!c) return -1; const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 40) n++; return n; });
        ok(`${tag}: the door's anvil ${reduced ? 'stays still' : 'throws sparks'} when pressed`, reduced ? doorSparks <= 0 : doorSparks > 30, doorSparks);
        await wait(1800);
        // the Guidebook's anvil
        await p.locator('#cd-door .cd-door-cluster .cl-icon', { hasText: 'Guide' }).first().click(); await wait(1300);
        const em = p.locator('#forgeGuideBack .fp-emblem');
        const info = await em.evaluate((e) => { const c = getComputedStyle(e); return { role: e.getAttribute('role'), tab: e.tabIndex, label: e.getAttribute('aria-label'), cursor: c.cursor, shadow: c.boxShadow, bgsize: c.backgroundSize, w: e.getBoundingClientRect().width, h: e.getBoundingClientRect().height }; });
        ok(`${tag}: the Guidebook's anvil is a key with its words, no box shadow`, info.role === 'button' && info.tab === 0 && /press to strike sparks/i.test(info.label) && info.cursor === 'pointer' && info.shadow === 'none', info);
        if (!reduced) await p.locator('#forgeGuideBack .forge-modal-head').screenshot({ path: `${out}/ghead_${tag}.png` });
        await em.click(); await wait(200);
        const n = await p.evaluate(() => { const c = document.querySelector('#forgeGuideBack .fp-sparks'); const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 40) n++; return n; });
        if (!reduced) await p.locator('#forgeGuideBack .forge-modal-head').screenshot({ path: `${out}/gsparks_${tag}.png` });
        ok(`${tag}: pressing the Guidebook's anvil ${reduced ? 'moves nothing' : 'throws sparks'}`, reduced ? n === 0 : n > 20, n);
        const open = await p.evaluate(() => !document.getElementById('forgeGuideBack').hidden);
        ok(`${tag}: the Guidebook stays open after the press`, open);
        await wait(1600);
        const after = await p.evaluate(() => { const e = document.querySelector('#forgeGuideBack .fp-emblem'); return !!e.__run; });
        ok(`${tag}: the sparks stop by themselves`, !after);
        // keyboard
        await em.focus(); await p.keyboard.press('Enter'); await wait(150);
        const nk = await p.evaluate(() => { const c = document.querySelector('#forgeGuideBack .fp-sparks'); const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 40) n++; return n; });
        ok(`${tag}: Enter on the anvil ${reduced ? 'moves nothing' : 'throws sparks too'}`, reduced ? nk === 0 : nk > 20, nk);
        await wait(1500);
        // the scroll fade
        const mask = await p.evaluate(() => getComputedStyle(document.getElementById('guideModalBody')).maskImage || getComputedStyle(document.getElementById('guideModalBody')).webkitMaskImage);
        ok(`${tag}: the Guidebook's text fades before its foot`, /linear-gradient/.test(mask), mask);
        await p.evaluate(() => { const b = document.getElementById('guideModalClose'); if (b) b.click(); }); await wait(400);
        // About
        await p.evaluate(() => { cdShowDoor(); }); await wait(800);
        await p.locator('#cd-door .cd-door-cluster .cl-icon', { hasText: 'About' }).first().click(); await wait(1300);
        if (!reduced) await p.screenshot({ path: `${out}/about_${tag}.png` });
        const ae = await p.evaluate(() => { const e = document.querySelector('#forgeAboutBack .fp-emblem'); return e ? { role: e.getAttribute('role'), shadow: getComputedStyle(e).boxShadow } : null; });
        ok(`${tag}: About's anvil is a key, no box shadow`, ae && ae.role === 'button' && ae.shadow === 'none', ae);
        await p.evaluate(() => { const b = document.getElementById('aboutClose'); if (b) b.click(); }); await wait(400);
      }
      ok(`${w}${reduced ? ' still' : ''}: no page errors`, errs.length === 0, errs);
      await b.close();
    }
  }
  const pass = res.filter((r) => r.pass).length;
  for (const r of res) if (!r.pass) console.log('FAIL', r.name, String(JSON.stringify(r.info)).slice(0, 300));
  console.log(`${pass}/${res.length} passed`);
  require('fs').writeFileSync(`${out}/results.json`, JSON.stringify(res, null, 1));
})();
