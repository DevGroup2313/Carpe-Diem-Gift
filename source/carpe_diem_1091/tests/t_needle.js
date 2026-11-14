// Build 1091: the needle points of the Library's Thread. Opens the page from its file, goes to the Library, opens The thread,
// and waits for build 1070's resting step (cd-1070-still, a look every 1.5 s) to have looked several times. Then:
//   1. the knots on the thread in view have grown (a size of their own), are not held still (no data-cd-hush), and their
//      animations run; their twinkles show
//   2. what is out of view is still held still: with the Library left for Home, the knots are held again
//   3. no page error
// usage: node t_needle.js PAGE.html [--expect-bug]   (--expect-bug: the page is build 1090, and the test passes when it shows the fault)
const { chromium } = require('playwright'); const path = require('path');
const [file, flag] = process.argv.slice(2); const bug = flag === '--expect-bug';
if (!file) { console.log('usage: node t_needle.js PAGE.html [--expect-bug]'); process.exit(2); }
let pass = 0, fail = 0; const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (c || d === undefined ? '' : '  ' + JSON.stringify(d).slice(0, 600))); c ? pass++ : fail++; };
(async () => {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(e.message.slice(0, 200)));
  try {
    await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 240000 }); await p.waitForTimeout(2500);
    // a demonstration's entry card (closed as the earlier passes' tests close it), then Home
    await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } }); await p.waitForTimeout(1200);
    const home = p.getByText('Go to Home', { exact: true }); if (await home.count()) { await home.first().click(); await p.waitForTimeout(1000); }
    await p.click('.nav-btn[data-section="books"]'); await p.waitForTimeout(2600);
    await p.locator('#books-root button', { hasText: 'The thread' }).first().click(); await p.waitForTimeout(600);
    await p.evaluate(() => { const n = document.querySelectorAll('.thread-node')[1] || document.querySelector('.thread-node'); n.scrollIntoView({ block: 'center' }); });
    await p.waitForTimeout(7000);   // four looks of the resting step at least
    const look = () => p.evaluate(() => {
      const vh = innerHeight; const ks = [...document.querySelectorAll('.thread-node.sewn .thread-knot')];
      const inView = ks.filter((k) => { const r = k.parentElement.getBoundingClientRect(); return r.bottom > 0 && r.top < vh; });
      const one = (k) => { const r = k.getBoundingClientRect(); const an = k.getAnimations(); return { w: Math.round(r.width), hush: k.hasAttribute('data-cd-hush'), running: an.filter((a) => a.playState === 'running').length, paused: an.filter((a) => a.playState === 'paused').length }; };
      const tw = [...document.querySelectorAll('.thread-node.sewn .thread-twinkle')].filter((t) => { const r = t.parentElement.getBoundingClientRect(); return r.bottom > 0 && r.top < vh; });
      return { knots: ks.length, inView: inView.map(one), twinkles: tw.length, twinkleShown: tw.filter((t) => { const r = t.getBoundingClientRect(); return r.width > 0 && !t.hasAttribute('data-cd-hush'); }).length };
    });
    const a = await look();
    const grown = a.inView.filter((k) => k.w > 0 && !k.hush && k.running > 0).length;
    if (bug) ok(a.inView.some((k) => k.w === 0 && k.hush), 'build 1090 shows the fault: knots in view held still at nothing (' + a.inView.filter((k) => k.w === 0 && k.hush).length + ' of ' + a.inView.length + '; one that grew before the first look moves)', a);
    else {
      ok(a.inView.length > 0 && grown === a.inView.length, '1. every knot on the thread in view has grown, is not held still, and moves (' + grown + ' of ' + a.inView.length + ')', a);
      ok(a.twinkles === 0 || a.twinkleShown > 0, '1. their twinkles show (' + a.twinkleShown + ' of ' + a.twinkles + ')', a);
      await home.first().click().catch(async () => { await p.click('.nav-btn[data-section="home"]'); }); await p.waitForTimeout(4500);
      const h = await p.evaluate(() => { const ks = [...document.querySelectorAll('.thread-node.sewn .thread-knot')]; return { knots: ks.length, held: ks.filter((k) => k.hasAttribute('data-cd-hush') || !k.getClientRects().length).length, hushedAnywhere: document.querySelectorAll('[data-cd-hush]').length }; });
      ok(h.knots === 0 || h.held === h.knots, '2. with the Library left, what cannot be seen is held still as before', h);
    }
  } catch (e) { ok(false, 'the test ran to its end', String(e && e.stack || e).slice(0, 500)); }
  ok(errs.length === 0, '3. no page error', errs.slice(0, 4));
  console.log('\n' + pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
})();
