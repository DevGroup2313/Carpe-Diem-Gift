// 669 French check: the door in French at 1440 by 900 and 390 by 844, by Day and by Night; its Guide and About keys pressed as a
// person would (they were covered by the door's words in French before 669); the panels' words, the anvil's label and the tour key
// in French; no page errors. usage: node fr669.js THE_FORGE.html OUT_DIR
const path = require('path'); const { chromium } = require('playwright');
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const [file, out] = process.argv.slice(2);
(async () => {
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const b = await chromium.launch(); const phone = w < 600;
    const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: phone, hasTouch: phone }); const p = await ctx.newPage();
    const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
    await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await wait(4000);
    for (const t of ['light', 'night']) {
      const tag = (t === 'light' ? 'day' : 'night') + '_' + w;
      await p.evaluate((t) => { state.themeAuto = false; state.theme = t; state.lang = 'fr'; saveState(); applyTheme(); if (typeof applyLang === 'function') applyLang(); cdShowDoor(); }, t); await wait(1300);
      await p.locator('#cd-door .cd-door-cluster .cl-icon:visible', { hasText: /Guide/i }).first().click(); await wait(1300);
      const g = await p.evaluate(() => { const hd = document.querySelector('#forgeGuideBack .forge-modal-head'); const sub = hd.querySelector('.fp-sub'); const em = hd.querySelector('.fp-emblem');
        const over = [...hd.querySelectorAll('*')].filter((e) => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible').map((e) => e.className || e.tagName);
        const panel = document.querySelector('#forgeGuideBack .forge-modal').getBoundingClientRect();
        const tour = hd.querySelector('.gb-tour-btn'); const tr = tour ? tour.getBoundingClientRect() : null;
        return { sub: sub && sub.textContent, title: em && em.title, tour: tour && tour.textContent.trim(), tourInside: tr ? (tr.left >= panel.left && tr.right <= panel.right) : null, over }; });
      console.log(tag, 'guide', JSON.stringify(g));
      await p.screenshot({ path: `${out}/fr_guide_${tag}.png` });
      await p.evaluate(() => { const b = document.getElementById('guideModalClose'); if (b) b.click(); }); await wait(400);
      await p.evaluate(() => { cdShowDoor(); }); await wait(800);
      await p.locator('#cd-door .cd-door-cluster .cl-icon:visible', { hasText: /propos|About/i }).first().click(); await wait(1300);
      await p.screenshot({ path: `${out}/fr_about_${tag}.png` });
      await p.evaluate(() => { const b = document.getElementById('aboutClose'); if (b) b.click(); }); await wait(400);
    }
    console.log(w, 'errors', JSON.stringify(errs));
    await b.close();
  }
})();
