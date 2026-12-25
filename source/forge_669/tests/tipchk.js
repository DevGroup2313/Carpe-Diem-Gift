// 669 touch check on a phone (390 by 844, touch, French): opening the Guidebook from the door by a tap shows no name tip over the
// panel, keeps the focus on the Guide key, and leaves the anvil its label. usage: node tipchk.js THE_FORGE.html
const path = require('path'); const { chromium } = require('playwright');
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const [file] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true }); const p = await ctx.newPage();
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 }); await wait(4000);
  await p.evaluate(() => { state.themeAuto = false; state.theme = 'light'; state.lang = 'fr'; saveState(); applyTheme(); if (typeof applyLang === 'function') applyLang(); cdShowDoor(); }); await wait(1200);
  const g = p.locator('#cd-door .cd-door-cluster .cl-icon:visible', { hasText: /Guide/i }).first();
  await g.tap({ force: true }); await wait(1500);
  const r1 = await p.evaluate(() => { const t = document.getElementById('cd-name-tip'); const e = document.querySelector('#forgeGuideBack .fp-emblem');
    return { tipShown: !!(t && t.offsetParent && getComputedStyle(t).opacity !== '0' && getComputedStyle(t).visibility !== 'hidden'), active: document.activeElement && (document.activeElement.className || document.activeElement.id || document.activeElement.tagName), title: e && e.getAttribute('title') }; });
  console.log('after tap open (touch):', JSON.stringify(r1));
  await p.evaluate(() => { const b = document.getElementById('guideModalClose'); if (b) b.click(); }); await wait(400);
  await b.close();
})();
