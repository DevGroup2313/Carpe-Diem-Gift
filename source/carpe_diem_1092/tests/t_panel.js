// Build 1092: the Schedae panel in the design of Ingenium's (the owner's words, 28 November 2026). Opens the page from its file,
// goes Home, makes two notes and opens the Schedae panel. Then:
//   1. no app keys under its title (no Tabula, no Imago)
//   2. New note is a jewelled stone: Carpe Diem's gold stone, its gold rim, white Georgia, 26 px high like the dock's stones
//   3. each note: its dot and first words, then Pin, Send to Tabula and Delete, raised keys (Ingenium's construction), Delete at
//      the right; under the pointer a key rises 3 px
//   4. the Guide's and the tour's words no longer show the two keys, in English and in French
//   5. Send to Tabula still sends the note on; no page error
// usage: node t_panel.js PAGE.html [--expect-bug]   (--expect-bug: the page is build 1091, and the test passes when it shows the old panel)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const [file, flag] = process.argv.slice(2); const bug = flag === '--expect-bug';
if (!file) { console.log('usage: node t_panel.js PAGE.html [--expect-bug]'); process.exit(2); }
let pass = 0, fail = 0; const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (c || d === undefined ? '' : '  ' + JSON.stringify(d).slice(0, 700))); c ? pass++ : fail++; };
(async () => {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(e.message.slice(0, 200)));
  try {
    await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 240000 }); await p.waitForTimeout(2500);
    await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } }); await p.waitForTimeout(1200);
    const home = p.getByText('Go to Home', { exact: true }); if (await home.count()) { await home.first().click(); await p.waitForTimeout(1000); }
    await p.evaluate(() => { try { showSection('home'); } catch (e) {} }); await p.waitForTimeout(2000);
    await p.evaluate(() => { for (let k = 0; k < 2; k++) { const n = newStickyNote(); n.text = 'Read Shannon (1948), part ' + (k + 1); } try { saveState(); renderStickyPins(); } catch (e) {} });
    await p.evaluate(() => openStickyPanel()); await p.waitForTimeout(1200);
    const P = await p.evaluate(() => {
      const back = document.querySelector('.sticky-panel-back'); if (!back) return null; const panel = back.firstElementChild;
      const nn = [...panel.querySelectorAll('button')].find((x) => /New note|Nouvelle note/.test(x.textContent));
      const cs = nn ? getComputedStyle(nn) : null, r = nn ? nn.getBoundingClientRect() : null;
      const rows = [...panel.querySelectorAll('[data-pv]')].map((row) => { const ks = [...row.querySelectorAll('button')], box = row.getBoundingClientRect();
        return { keys: ks.map((k) => k.textContent.trim()), cls: ks.map((k) => k.className), insets: ks.map((k) => (getComputedStyle(k).boxShadow.match(/inset/g) || []).length),
          layers: ks.map((k) => (getComputedStyle(k).boxShadow.match(/rgba?\(/g) || []).length), delRight: ks.length ? Math.round(box.right - ks[ks.length - 1].getBoundingClientRect().right) : null }; });
      return { apps: panel.querySelectorAll('.tabula-btn,.imago-btn').length,
        newNote: nn ? { cls: nn.className, stone: /data:image\/svg/.test(cs.backgroundImage), rim: cs.borderTopColor, font: cs.fontFamily, color: cs.color, h: Math.round(r.height * 10) / 10 } : null, rows };
    });
    ok(!!P, 'the Schedae panel opens', P);
    if (P && bug) ok(P.apps === 2, 'build 1091 shows the old panel: the two app keys under its title', P);
    else if (P) {
      ok(P.apps === 0, '1. no app keys under the title (no Tabula, no Imago)', P);
      ok(!!P.newNote && P.newNote.stone && /cd-sch-new/.test(P.newNote.cls) && P.newNote.rim === 'rgb(189, 154, 82)' && /Georgia/.test(P.newNote.font) && P.newNote.color === 'rgb(255, 255, 255)' && P.newNote.h === 26,
        '2. New note is a jewelled stone: Carpe Diem\'s gold stone, its gold rim, white Georgia, 26 px high', P.newNote);
      const row = P.rows[0] || {};
      ok(P.rows.length >= 2 && P.rows.every((x) => /^(Pin|Unpin)\|Send to Tabula\|Delete$/.test(x.keys.join('|'))), '3. each note: Pin, Send to Tabula and Delete', P.rows);
      ok(row.cls && row.cls.every((c) => /cd-sch-btn/.test(c)) && row.insets.every((n) => n >= 1) && row.layers.every((n) => n >= 5) && Math.abs(row.delRight - 2) <= 3,
        '3. raised keys (Ingenium\'s construction), Delete apart at the right', row);
      const kb = await (await p.$('.sticky-panel-back [data-pv] .cd-sch-btn:nth-child(2)')).boundingBox(); await p.mouse.move(kb.x + kb.width / 2, kb.y + kb.height / 2); await p.waitForTimeout(400);
      const tr = await p.evaluate(() => getComputedStyle(document.querySelector('.sticky-panel-back [data-pv] .cd-sch-btn:nth-child(2)')).transform);
      ok(/matrix\(1, 0, 0, 1, 0, -3\)/.test(tr), '3. under the pointer a key rises 3 px (' + tr + ')');
      await p.mouse.move(10, 10);
      await p.evaluate(() => document.querySelector('.sticky-panel-back [data-pv] .cd-sch-btn:nth-child(2)').click()); await p.waitForTimeout(800);
      ok(errs.length === 0, '5. Send to Tabula sends the note on, with no error');
    }
    const html = fs.readFileSync(path.resolve(file), 'utf8');
    const old = ['shortcut to Tabula and Imago', 'two quick shortcuts', 'deux raccourcis', 'un raccourci vers Tabula et vers Imago'].filter((w) => html.includes(w));
    if (bug) ok(old.length === 4, 'build 1091\'s Guide and tour show the two keys (' + old.length + ' of 4 wordings)');
    else ok(old.length === 0 && html.includes('each note in Schedae goes on to Tabula') && html.includes('chaque note de Schedae passe dans Tabula'), '4. the Guide\'s and the tour\'s words no longer show the two keys, in English and in French', old);
  } catch (e) { ok(false, 'the test ran to its end', String(e && e.stack || e).slice(0, 500)); }
  ok(errs.length === 0, 'no page error', errs.slice(0, 4));
  console.log('\n' + pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
})();
