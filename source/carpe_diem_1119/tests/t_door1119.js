// Carpe Diem 1119: the introduction door in Carpe Diem's own colours, type and top bar, with the logo's shelf and its books (p_door119.py).
// usage: node t_door1119.js URL_OF_CARPE_DIEM_HTML
// Checks, by Day and by Night, on a 16-inch screen (1728 x 1117) and a phone (390 x 844): the shelf is on the door and the hourglass gone;
// the shelf's pictures change at once with the theme; the top bar is the app's own (white by Day, dark by Night) and, on the phone, in its own
// row above the shelf; the book under the pointer lifts and settles when the pointer leaves; the shelf stands clear of the name; no errors.
const { chromium, devices } = require('playwright');
(async () => {
  const url = process.argv[2]; let bad = 0; const say = (ok, what) => { if (!ok) bad++; console.log((ok ? 'right' : 'WRONG') + ': ' + what); };
  const b = await chromium.launch();
  for (const [name, ctx] of [['16-inch', { viewport: { width: 1728, height: 1117 } }], ['phone', devices['iPhone 13']]]) {
    const p = await (await b.newContext(ctx)).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForTimeout(5000);
    const set = t => p.evaluate(t => { state.themeAuto = false; state.theme = t; saveState(); applyTheme(); }, t);
    const look = () => p.evaluate(() => { const g = s => document.querySelector(s); const bg = s => g(s) ? getComputedStyle(g(s)).backgroundImage.length + ':' + getComputedStyle(g(s)).backgroundImage.slice(30, 60) : '';
      return { shelf: !!g('#cd-door .cdx-stage .cdx-shelf'), hour: document.querySelectorAll('#cd-door .cdx-o').length, base: bg('#cd-door .cdx-shelf-base'), rays: bg('#cd-door .cdx-shelf-rays3d'),
        bar: g('#cd-door .cd-door-cluster') ? getComputedStyle(g('#cd-door .cd-door-cluster')).backgroundColor : '', top: g('#cd-door .cdx-top').getBoundingClientRect().bottom,
        shelfTop: Math.min.apply(null, Array.from(document.querySelectorAll('#cd-door .cdx-shelf-hit')).map(e => e.getBoundingClientRect().top)), shelfBottom: g('#cd-door .cdx-shelf').getBoundingClientRect().bottom, name: g('#cd-door .cdx-name').getBoundingClientRect().top }; });
    await set('light'); await p.waitForTimeout(500); const d = await look();
    await set('night'); await p.waitForTimeout(500); const n = await look();
    say(d.shelf && d.hour === 0, name + ': the shelf on the door, the hourglass gone');
    say(d.base !== n.base && d.rays !== n.rays && d.base.length > 9, name + ': the shelf and its rays have their own Night pictures, at once');
    say(d.bar === 'rgb(255, 255, 255)' && n.bar !== d.bar, name + ': the top bar is the app\'s own, by Day (' + d.bar + ') and by Night (' + n.bar + ')');
    say(d.shelfBottom <= d.name + 2, name + ': the shelf stands clear of the name (' + Math.round(d.shelfBottom) + ' / ' + Math.round(d.name) + ')');
    if (name === 'phone') say(d.top <= d.shelfTop + 1, 'phone: the top bar in its own row above the books ('  + Math.round(d.top) + ' / ' + Math.round(d.shelfTop) + ')');
    if (name === '16-inch') {
      await set('light');
      const h = await p.evaluate(() => { const e = document.querySelector('#cd-door .cdx-shelf-hit[data-i="3"]').getBoundingClientRect(); return [e.left + e.width / 2, e.top + e.height * 0.6]; });
      await p.mouse.move(h[0] - 50, h[1]); await p.mouse.move(h[0], h[1], { steps: 5 }); await p.waitForTimeout(600);
      const up = await p.evaluate(() => Array.from(document.querySelectorAll('#cd-door .cdx-shelf-book')).map(e => /is-up/.test(e.className) ? 1 : 0).join(''));
      await p.mouse.move(5, 1110); await p.waitForTimeout(600);
      const settled = await p.evaluate(() => document.querySelectorAll('#cd-door .cdx-shelf-book.is-up').length === 0);
      say(up === '00010' && settled, '16-inch: the green book lifts under the pointer (' + up + ') and settles when it leaves');
    }
    say(errs.length === 0, name + ': no errors' + (errs.length ? ' (' + errs[0] + ')' : ''));
    await p.close();
  }
  await b.close(); console.log(bad ? bad + ' wrong' : 'all right'); process.exit(bad ? 1 : 0);
})();
