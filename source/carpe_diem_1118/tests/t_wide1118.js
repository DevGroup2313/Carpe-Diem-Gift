// Carpe Diem 1118: the page across a large display and the seal across the page (p_wide118.py).
// usage: node t_wide1118.js URL_OF_CARPE_DIEM_HTML
// On a window laid out 2293 pixels wide (a 34-inch curved screen 3440 wide, drawn at 150 per cent) the page is 100vw - 400 wide and the
// seal 94 per cent of it; on 1571 (a 16-inch screen at 110 per cent) and 1440 nothing changes from 1117 (1171 and 1080 wide). Run on
// 28 December 2026: 2293: page 1893, seal 1779 (1117: 1400, 1075); 1571: 1171, 1101; 1440: 1080, 1015 (as 1117).
const { chromium } = require('playwright');
(async () => {
  const url = process.argv[2]; let bad = 0;
  const b = await chromium.launch();
  for (const [vw, vh, page, seal] of [[2293, 960, 1893, 1779], [1571, 1015, 1171, 1101], [1440, 900, 1080, 1015]]) {
    for (const theme of ['day', 'night']) {
      const p = await (await b.newContext({ viewport: { width: vw, height: vh } })).newPage();
      await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForTimeout(4000);
      const k = p.locator('button').filter({ hasText: 'Go to Home' }).first();
      if (await k.count() && await k.isVisible().catch(() => false)) { await k.click().catch(() => {}); await p.waitForTimeout(1500); }
      await p.evaluate(t => { try { state.theme = t; applyTheme(); } catch (e) {} }, theme); await p.waitForTimeout(1500);
      const got = await p.evaluate(() => ({ page: Math.round(document.querySelector('.app').getBoundingClientRect().width),
        seal: Math.round(document.getElementById('home-seal-bg').getBoundingClientRect().width) }));
      const ok = Math.abs(got.page - page) <= 2 && Math.abs(got.seal - seal) <= 2; if (!ok) bad++;
      console.log((ok ? 'right' : 'WRONG') + ': ' + vw + 'x' + vh + ' ' + theme + ': page ' + got.page + ' (' + page + '), seal ' + got.seal + ' (' + seal + ')');
      await p.close();
    }
  }
  await b.close(); console.log(bad ? bad + ' wrong' : 'all right'); process.exit(bad ? 1 : 0);
})();
