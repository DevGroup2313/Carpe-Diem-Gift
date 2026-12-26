// node tests/t_671_self.js <url of the 671 full page> : the Forge 671 keeps the apps it carries, its own copy made whole from the page
// The own copy leaves its eleven places' blocks empty (data-from-host) and the library puts them back from the page (biHost): the copy
// kept must be the whole lean page, its size and fingerprint as the page names them, with every place's land in it.
const pw = require('playwright');
const [U] = process.argv.slice(2);
let pass = 0, fail = 0;
const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (d !== undefined && !c ? '  ' + JSON.stringify(d).slice(0, 700) : '')); c ? pass++ : fail++; };
async function ready(p) { await p.waitForFunction(() => { const b = document.getElementById('forge-boot'); return !b || b.classList.contains('fb-gone'); }, null, { timeout: 180000 }); await p.waitForTimeout(1500); }
const lib = p => p.evaluate(() => new Promise(res => { const r = indexedDB.open('forge-applib', 1); r.onsuccess = () => { const d = r.result; if (!d.objectStoreNames.contains('meta')) return res({});
  const out = {}, c = d.transaction('meta', 'readonly').objectStore('meta').openCursor(); c.onsuccess = () => { const k = c.result; if (k) { out[k.value.id] = { version: k.value.version, sha256: k.value.sha256, size: k.value.size, source: k.value.source }; k.continue(); } else res(out); }; c.onerror = () => res(out); }; r.onerror = () => res({}); }));
(async () => {
  const b = await pw.chromium.launch({ args: ['--js-flags=--max-old-space-size=8192'] }); const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(U, { timeout: 300000 }); await ready(p);
  const M = await p.evaluate(() => JSON.parse(document.getElementById('forge-bi-meta').textContent).apps);
  const self = M.find(a => a.self);
  ok(self && self.version === '671' && Array.isArray(self.host) && self.host.length === 11, 'the own copy is 671 and names the eleven places it takes from the page', self && { v: self.version, host: self.host });
  // (the library's code is the page's own and not reached from outside: what it keeps is checked below, by its fingerprint)
  await p.evaluate(() => { try { const k = [...document.querySelectorAll('[data-lib="seed"]')][0]; if (k) k.click(); else seed(true); } catch (e) { try { seed(true); } catch (x) {} } });
  let L = {}; for (let i = 0; i < 240; i++) { L = await lib(p); if (Object.keys(L).filter(k => /:newest$/.test(k)).length >= 4 && await p.evaluate(() => !!window.__forgeBiLast)) break; await p.waitForTimeout(1000); }
  const last = await p.evaluate(() => window.__forgeBiLast);
  ok(last && !last.failed, 'the library keeps the apps the Forge carries, none refused', last);
  for (const a of M) ok(L[a.key + ':newest'] && L[a.key + ':newest'].sha256 === a.sha256 && L[a.key + ':newest'].size === a.size && L[a.key + ':newest'].version === String(a.version), a.title + ' ' + a.version + ' is kept whole, its size and fingerprint the ones named' + (a.self ? ' (its places put back from the page)' : ''), L[a.key + ':newest']);
  ok(errs.length === 0, 'no page error', errs);
  await b.close(); console.log((fail ? 'FAILED ' : 'PASSED ') + pass + '/' + (pass + fail)); process.exit(fail ? 1 : 0);
})();
