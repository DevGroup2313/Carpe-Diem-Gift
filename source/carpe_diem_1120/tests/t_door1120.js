// Carpe Diem 1120: the introduction door refined (p_door120.py).
// usage: node t_door1120.js URL_OF_CARPE_DIEM_HTML
// Checks, by Day and by Night, on the owner's Mac window (1000 x 625), a 16-inch screen (1728 x 1117) and a phone (390 x 844):
// the top bar stands clear of the greeting (on the frame line on a wide screen, in its own row above the shelf on a phone) and changes
// with the theme; the shape cards and their More shapes key are light blue by Day and deep blue slate by Night; every picture of the shelf
// has its Night twin, at once; the books are drawn left in front; a book under the pointer rises with its lifted picture and the shelf
// beneath it, and settles when the pointer leaves; pressed, it sinks to half its lift; no tooltip over the shelf; with reduced motion
// the books stay still; no errors.
const { chromium, devices } = require('playwright');
const lum = c => { const m = c.match(/[\d.]+/g).map(Number); const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
(async () => {
  const url = process.argv[2]; let bad = 0; const say = (ok, what) => { if (!ok) bad++; console.log((ok ? 'right' : 'WRONG') + ': ' + what); };
  const b = await chromium.launch();
  const sizes = [['Mac window', { viewport: { width: 1000, height: 625 } }], ['16-inch', { viewport: { width: 1728, height: 1117 } }], ['phone', devices['iPhone 13']]];
  for (const [name, ctx] of sizes) {
    const p = await (await b.newContext(ctx)).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForTimeout(5000);
    const set = t => p.evaluate(t => { state.themeAuto = false; state.theme = t; saveState(); applyTheme(); }, t);
    const look = () => p.evaluate(() => {
      const g = s => document.querySelector(s), cs = s => getComputedStyle(g(s));
      const bg = s => { const v = getComputedStyle(g(s)).backgroundImage; return v.length + ':' + v.slice(40, 70); };
      const r = s => { const e = g(s).getBoundingClientRect(); return [e.left, e.top, e.right, e.bottom]; };
      const keys = Array.from(document.querySelectorAll('#cd-door .cdx-top .cl-icon')).map(e => { const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom]; });
      const shape = g('#cd-door .cdx-key.cdx-shape');
      const pics = ['.cdx-shelf-rays3d', '.cdx-shelf-base'].concat([0, 1, 2, 3, 4].map(i => '.cdx-shelf-book[data-i="' + i + '"]'), [0, 1, 2, 3, 4].map(i => '.cdx-shelf-up[data-i="' + i + '"]'), [0, 1, 2, 3, 4].map(i => '.cdx-shelf-patch[data-i="' + i + '"]'));
      const order = Array.from(document.querySelectorAll('#cd-door .cdx-shelf-bk')).map(e => e.getAttribute('data-i')).join('');
      const stage = g('#cd-door .cdx-shelf').parentNode.parentNode;
      return { keys, intro: r('#cd-door .cdx-intro'), shelfTop: Math.min.apply(null, Array.from(document.querySelectorAll('#cd-door .cdx-shelf-hit')).map(e => e.getBoundingClientRect().top)),
        tab: getComputedStyle(g('#cd-door .cd-door-cluster')).backgroundColor, key: getComputedStyle(g('#cd-door .cdx-top .cl-icon')).color,
        shape: shape ? getComputedStyle(shape).backgroundImage : '', more: getComputedStyle(g('#cd-door .cdx-more')).backgroundImage, shapeTitle: shape ? getComputedStyle(shape.querySelector('.cdx-kt') || shape).color : '',
        pics: pics.map(s => bg('#cd-door ' + s)), order, title: stage.getAttribute('title') || '', label: stage.getAttribute('aria-label') || '' };
    });
    await set('light'); await p.waitForTimeout(500); const d = await look();
    await set('night'); await p.waitForTimeout(500); const n = await look();
    const below = Math.min.apply(null, d.keys.map(k => k[3]));
    if (name !== 'phone') {
      const clear = d.keys.every(k => k[3] <= d.intro[1] + 1 || k[0] >= d.intro[2] || k[2] <= d.intro[0]);
      say(clear && Math.max.apply(null, d.keys.map(k => k[3])) <= 27, name + ': the top bar sits on the frame line, clear of the greeting (keys end at ' + Math.round(Math.max.apply(null, d.keys.map(k => k[3]))) + ', the greeting begins at ' + Math.round(d.intro[1]) + ')');
    } else {
      say(Math.max.apply(null, d.keys.map(k => k[3])) <= d.shelfTop + 1, 'phone: the top bar in its own row above the books');
    }
    say(d.key !== n.key || d.tab !== n.tab, name + ': the top bar has its own Night look (' + d.key + ' / ' + n.key + ')');
    say(/233, 243, 250|223, 238, 248|242, 248, 252/.test(d.shape) && /30, 47, 62/.test(n.shape) && d.more === d.shape && n.more === n.shape,
      name + ': the shape cards and their More shapes key are light blue by Day and deep blue slate by Night');
    say(d.pics.every((v, i) => v !== n.pics[i] && v.length > 9), name + ': all 17 pictures of the shelf have their own Night twin');
    say(d.order === '43210', name + ': the book on the left is drawn in front of its neighbour (' + d.order + ')');
    say(d.title === '' && d.label.length > 20, name + ': no tooltip over the shelf; its spoken label stays');
    if (name === '16-inch' || name === 'Mac window') {
      await set('light');
      const h = await p.evaluate(() => { const e = document.querySelector('#cd-door .cdx-shelf-hit[data-i="3"]').getBoundingClientRect(); return [e.left + e.width / 2, e.top + e.height * 0.6]; });
      await p.mouse.move(h[0] - 60, h[1] + 200); await p.mouse.move(h[0], h[1], { steps: 6 }); await p.waitForTimeout(900);
      const up = await p.evaluate(() => { const r = document.querySelector('#cd-door .cdx-shelf'); const bk = r.querySelector('.cdx-shelf-bk[data-i="3"]');
        return { cls: Array.from(r.querySelectorAll('.cdx-shelf-bk')).map(e => /is-up/.test(e.className) ? 1 : 0).join(''), data: r.getAttribute('data-up'),
          tr: getComputedStyle(bk).transform, upOp: getComputedStyle(bk.querySelector('.cdx-shelf-up')).opacity, patch: getComputedStyle(r.querySelector('.cdx-shelf-patch[data-i="3"]')).opacity,
          h: r.getBoundingClientRect().height }; });
      const dy = up.tr.startsWith('matrix') ? +up.tr.split(',')[5].replace(')', '') : 0;
      say(up.cls === '01000' && up.data === '3' && up.upOp === '1' && up.patch === '1' && dy < -0.025 * up.h && dy > -0.04 * up.h,
        name + ': the green book rises whole (' + up.cls + ', ' + (dy / up.h * 100).toFixed(2) + '% of the shelf), its lifted picture and the shelf beneath it shown');
      await p.mouse.down(); await p.waitForTimeout(400);
      const pr = await p.evaluate(() => { const r = document.querySelector('#cd-door .cdx-shelf'); const bk = r.querySelector('.cdx-shelf-bk[data-i="3"]'); return { t: getComputedStyle(bk).transform, h: r.getBoundingClientRect().height }; });
      const pdy = pr.t.startsWith('matrix') ? +pr.t.split(',')[5].replace(')', '') : 0;
      say(Math.abs(pdy - dy / 2) < 1.5, name + ': pressed, the book sinks to half its lift (' + pdy.toFixed(1) + ' of ' + dy.toFixed(1) + ')');
      await p.mouse.up(); await p.mouse.move(5, ctx.viewport.height - 5, { steps: 4 }); await p.waitForTimeout(1100);
      const settled = await p.evaluate(() => { const r = document.querySelector('#cd-door .cdx-shelf'); const bk = r.querySelector('.cdx-shelf-bk[data-i="3"]');
        return r.querySelectorAll('.cdx-shelf-bk.is-up,.cdx-shelf-bk.is-press').length === 0 && !r.hasAttribute('data-up') && getComputedStyle(bk.querySelector('.cdx-shelf-up')).opacity === '0' && /none|matrix\(1, 0, 0, 1, 0, 0\)/.test(getComputedStyle(bk).transform); });
      say(settled, name + ': the book settles when the pointer leaves');
    }
    if (name === 'Mac window') {
      const q = await (await b.newContext({ viewport: { width: 1000, height: 625 }, reducedMotion: 'reduce' })).newPage();
      await q.goto(url, { waitUntil: 'load', timeout: 300000 }); await q.waitForTimeout(5000);
      const h = await q.evaluate(() => { const e = document.querySelector('#cd-door .cdx-shelf-hit[data-i="1"]').getBoundingClientRect(); return [e.left + e.width / 2, e.top + e.height * 0.6]; });
      await q.mouse.move(h[0] - 60, h[1] + 200); await q.mouse.move(h[0], h[1], { steps: 6 }); await q.waitForTimeout(700);
      say(await q.evaluate(() => document.querySelectorAll('#cd-door .cdx-shelf-bk.is-up').length === 0), 'reduced motion: the books stay where they stand');
      await q.close();
    }
    say(errs.length === 0, name + ': no errors' + (errs.length ? ' (' + errs[0] + ')' : ''));
    await p.close();
  }
  await b.close(); console.log(bad ? bad + ' wrong' : 'all right'); process.exit(bad ? 1 : 0);
})();
