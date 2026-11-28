// Build 1093: the four wisteria papers, and Primrose's night in champagne taupe (the owner's words, 28 November 2026). Opens the
// page from its file, goes Home and makes a note. Then:
//   1. the paper menu holds ten swatches in two rows: the six she knows, then Hydrangea, Orchid, Lilac grey and Wisteria
//   2. each new paper, chosen, dresses the note in its own day shade (its top is Clavis's)
//   3. by night each new paper is its own deep night, and Primrose is champagne taupe (#423833), no longer the olive bronze
//   4. the six papers she knows keep their day shades and their other nights
//   5. the name over a new swatch, and its day words; the guide's tip and the tour's card, in English and in French
//   6. no page error
// usage: node t_papers.js PAGE.html [--expect-bug]   (--expect-bug: the page is build 1092, and the test passes when it shows six papers)
const { chromium } = require('playwright'); const path = require('path');
const [file, flag] = process.argv.slice(2); const bug = flag === '--expect-bug';
if (!file) { console.log('usage: node t_papers.js PAGE.html [--expect-bug]'); process.exit(2); }
let pass = 0, fail = 0; const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (c || d === undefined ? '' : '  ' + JSON.stringify(d).slice(0, 700))); c ? pass++ : fail++; };
const NEW = [['hydrangea', 'Hydrangea', 'rgb(223, 224, 246)', 'rgb(36, 38, 63)'], ['orchid', 'Orchid', 'rgb(241, 220, 239)', 'rgb(56, 33, 58)'],
  ['lilac', 'Lilac grey', 'rgb(232, 227, 238)', 'rgb(44, 40, 51)'], ['wisteria', 'Wisteria', 'rgb(228, 214, 243)', 'rgb(49, 35, 74)']];
const OLD = [['ivory', 'rgb(253, 250, 240)', 'rgb(51, 54, 58)'], ['gold', 'rgb(251, 243, 207)', 'rgb(66, 56, 51)'], ['sky', 'rgb(220, 239, 255)', 'rgb(31, 42, 61)'],
  ['rose', 'rgb(255, 224, 234)', 'rgb(56, 24, 31)'], ['sage', 'rgb(230, 244, 222)', 'rgb(28, 44, 27)'], ['violet', 'rgb(236, 226, 251)', 'rgb(39, 28, 51)']];
(async () => {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(e.message.slice(0, 200)));
  try {
    await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 240000 }); await p.waitForTimeout(2500);
    await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } }); await p.waitForTimeout(800);
    const home = p.getByText('Go to Home', { exact: true }); if (await home.count()) { await home.first().click(); await p.waitForTimeout(1000); }
    await p.evaluate(() => { try { state.theme = 'day'; applyTheme(); } catch (e) {} try { showSection('home'); } catch (e) {} }); await p.waitForTimeout(1500);
    await p.evaluate(() => { const n = newStickyNote(); n.text = 'Read Shannon (1948)'; try { saveState(); renderStickyPins(); } catch (e) {} });
    await p.waitForTimeout(800);
    const id = await p.evaluate(() => state.stickyNotes[0].id);
    // 1. the menu of papers
    await p.evaluate((id) => { const n = state.stickyNotes.find((x) => x.id === id); const a = document.querySelector('.sticky-note') || document.body; openStickyMenu(n, a); }, id);
    await p.waitForTimeout(500);
    const M = await p.evaluate(() => { const dots = [...document.querySelectorAll('.sticky-card-menu-back [data-sn-col]')];
      const tops = dots.map((d) => Math.round(d.getBoundingClientRect().top));
      return { ids: dots.map((d) => d.getAttribute('data-sn-col')), names: dots.map((d) => d.getAttribute('data-cd-name')), tops }; });
    if (bug) { ok(M.ids.length === 6, 'build 1092 shows six papers', M); }
    else {
      ok(M.ids.join() === 'ivory,gold,sky,rose,sage,violet,hydrangea,orchid,lilac,wisteria', '1. ten papers: the six she knows, then the four wisteria papers', M.ids);
      ok(M.names.slice(6).join() === 'Hydrangea,Orchid,Lilac grey,Wisteria', '1. named Hydrangea, Orchid, Lilac grey and Wisteria', M.names);
      ok(new Set(M.tops.slice(0, 6)).size === 1 && new Set(M.tops.slice(6)).size === 1 && M.tops[6] > M.tops[0], '1. in two rows: the six, then the four', M.tops);
      // 5. the name over a new swatch, and its day words
      const hb = await (await p.$('.sticky-card-menu-back [data-sn-col="hydrangea"]')).boundingBox();
      await p.mouse.move(hb.x + hb.width / 2, hb.y + hb.height / 2); await p.waitForTimeout(900);
      const tip = await p.evaluate(() => { const t = document.getElementById('cd-name-tip'); return t ? t.textContent : ''; });
      ok(/Hydrangea/.test(tip) && /periwinkle/.test(tip), '5. the name over the Hydrangea swatch, and its day words', tip);
    }
    await p.evaluate(() => document.querySelectorAll('.sticky-card-menu-back').forEach((x) => x.remove()));
    const dress = async (col, night) => p.evaluate(async ([id, col, night]) => {
      const n = state.stickyNotes.find((x) => x.id === id); n.color = col; state.theme = night ? 'night' : 'day'; applyTheme(); saveState(); renderStickyPins();
      await new Promise((r) => setTimeout(r, 450));
      const el = document.querySelector('.sticky-note'); if (!el) return null; const cs = getComputedStyle(el);
      return { bg: cs.backgroundColor, img: cs.backgroundImage.slice(0, 90) };
    }, [id, col, night]);
    if (!bug) {
      // 2 and 3. each new paper by day and by night
      for (const [col, name, day, nite] of NEW) {
        const d = await dress(col, false), n = await dress(col, true);
        ok(d && (d.bg === day || d.img.includes(day)), '2. ' + name + ' by day: its own shade', d);
        ok(n && (n.bg === nite || n.img.includes(nite)), '3. ' + name + ' by night: its own deep night', n);
      }
    }
    // 3 and 4. the six she knows: by day as before; by night as before, but Primrose in champagne taupe
    for (const [col, day, nite] of OLD) {
      const d = await dress(col, false), n = await dress(col, true);
      if (bug && col === 'gold') { ok(n && (n.bg === 'rgb(58, 58, 30)' || n.img.includes('rgb(58, 58, 30)')), 'build 1092: Primrose by night is the olive bronze', n); continue; }
      ok(d && (d.bg === day || d.img.includes(day)), '4. ' + col + ' by day as before', d);
      ok(n && (n.bg === nite || n.img.includes(nite)), (col === 'gold' ? '3. Primrose by night: champagne taupe' : '4. ' + col + ' by night as before'), n);
    }
    await p.evaluate(() => { state.theme = 'day'; applyTheme(); });
    if (!bug) {
      const W = await p.evaluate(() => { const h = document.documentElement.innerHTML;
        return { tipEn: h.includes('Laurel and Vespers, and the four wisteria papers, Hydrangea, Orchid, Lilac grey and Wisteria.'),
          tipFr: h.includes('Laurel et Vespers, et les quatre papiers glycine, Hydrangea, Orchid, Lilac grey et Wisteria.'),
          tourEn: h.includes('Primrose turns a champagne taupe, and the four wisteria papers have deep nights of their own.'),
          tourFr: h.includes('Primrose prend un champagne taupe, et les quatre papiers glycine ont leurs propres nuits profondes.'),
          old: h.includes('olive bronze') || h.includes('#3a3a1e') }; });
      ok(W.tipEn && W.tipFr && W.tourEn && W.tourFr && !W.old, '5. the guide\'s tip and the tour\'s card, in English and in French; nothing of the olive bronze', W);
    }
    ok(errs.length === 0, '6. no page error', errs);
  } catch (e) { ok(false, 'the test ran to its end', String(e).slice(0, 300)); }
  console.log(pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
})();
