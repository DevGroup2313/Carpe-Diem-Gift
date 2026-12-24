// Carpe Diem 1111: the book cards by Day and by Night, compared with 1110 (pass 1108's check of the cards' Night look,
// carried, with the small gold labels darkened by Day in this pass).
//
// usage: node t_night111.js PAGE [--prev PREV_PAGE] [--shots DIR] [--size WxH]   (1440x900 unless given; 390x844 is an
//        iPhone's screen). With --prev (build 1110), every colour of every card is compared with the build before.
//
// What it checks, by Day and by Night, in English and in French, for four cards drawn on the book card's page: a Marathon
// book's card (Crime and Punishment, with its epigraph, terms and questions), the card of the French edition of Les
// Misérables (a companion, with its guiding questions), the Library's Hidden Architecture card (with its seal and its top
// line), and the reading card at the head of a Marathon book's study panel:
//  * by Night the card's page is dark (a warm umber page), by Day it is the cream page it was;
//  * by Day every word on the card reads at a contrast of 4.5 or more, scrolled from its head to its end (the empty rating
//    stars are a drawing, not words, and are reported apart); by Night every line, the stars included, as before;
//  * by Day the only colours that differ from 1110 are those of the small gold labels (the line above the title, the names
//    of the card's parts, the heading of the questions), the epigraph's source, the cards' two faintest inks, the words of
//    the full-entry key and the Hidden Architecture card's top line, each changed to its own deeper colour and to nothing
//    else; by Night every colour is the one it was in 1110;
//  * by Night the seal of the Hidden Architecture card is drawn in gold, by Day in its dark ink;
//  * the card follows the look at once: open by Day, the look turned to Night and back, the card is not drawn again, its
//    labels taking the Night gold and the deeper Day gold;
//  * no error on the page.
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');
const file = process.argv[2];
const ai = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const prev = ai('--prev'), shots = ai('--shots');
const size = (ai('--size') || '1440x900').split('x').map(Number);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let pass = 0, fail = 0;
const check = (what, ok, info) => { if (ok) { pass++; console.log('ok   ' + what); } else { fail++; console.log('FAIL ' + what + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 900) : '')); } };

const CARDS = {
  marathon: { name: 'a Marathon book\'s card', open: () => { const b = MBOOKS().find((x) => x.id === 'm3') || MBOOKS()[2]; openBookDetail(b); } },
  edition: { name: 'the French edition\'s card', open: () => { const secs = buildBookSections(); const bk = secs.find((s) => s.id === 'french-shelf').books.find((x) => x.id === 't4m9-c0'); openBookDetail(bk); } },
  arch: { name: 'the Hidden Architecture card', open: () => { showSection('books'); booksUI.archOpen = true; renderBooks(); } },
  study: { name: 'the study panel\'s reading card', open: () => { const b = MBOOKS().find((x) => x.id === 'm3') || MBOOKS()[2]; openBookStudy(b.id); } },
};
const ROOT = { marathon: '.lib-detail-page', edition: '.lib-detail-page', arch: '.lib-detail-page', study: '.bd2-inset' };

async function open(p) {
  const errs = [];
  p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  return errs;
}

async function boot(b, page) {
  const ctx = await b.newContext({ viewport: { width: size[0], height: size[1] }, hasTouch: size[0] < 600, isMobile: size[0] < 600 });
  const p = await ctx.newPage();
  const errs = await open(p);
  await p.goto('file://' + path.resolve(page), { waitUntil: 'load', timeout: 300000 });
  await wait(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await wait(1500);
  return { p, ctx, errs };
}

const setLook = (p, theme, lang) => p.evaluate(([t, l]) => { state.theme = t; state.lang = l; applyTheme(); try { applyLang(); } catch (e) {} saveState(); }, [theme, lang]);
const closeAll = async (p) => { await p.evaluate(() => { try { if (typeof booksUI !== 'undefined' && booksUI.archOpen) { booksUI.archOpen = false; renderBooks(); } } catch (e) {} try { closeModal(); } catch (e) {} }); await wait(300); };

// every element of the card with its colours, for the Day comparison
const colours = (p, root) => p.evaluate((root) => {
  const R = document.querySelector(root); if (!R) return null;
  const out = [];
  const TGT = '.bd2-eyebrow, .bd2-label, .bd2-gq-h, .bd2-epi .c, .bd2-fullbtn, [style*="cream-ink-3"], [style*="cream-ink-4"], #section-books .lib-detail-page div[style*="letter-spacing: 0.1em"][style*="text-transform: uppercase"], #section-books .lib-detail-page [style*="letter-spacing: 0.16em"], #section-books .lib-detail-page [style*="letter-spacing: 0.14em"]';
  for (const e of [R, ...R.querySelectorAll('*')]) {
    const cs = getComputedStyle(e);
    const own = [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ').replace(/\s+/g, ' ').trim().slice(0, 30);
    const fl = e instanceof SVGElement ? [cs.fill, cs.stroke] : [];
    out.push((e.closest(TGT) ? 'T ' : '  ') + [e.tagName.toLowerCase() + (e.getAttribute('class') ? '.' + e.getAttribute('class').split(/\s+/).join('.') : ''), cs.color, cs.backgroundColor, cs.backgroundImage.slice(0, 160), cs.borderTopColor + ' ' + cs.borderLeftColor + ' ' + cs.borderTopWidth, cs.boxShadow.slice(0, 120)].concat(fl).join(' | '));
  }
  const fl = getComputedStyle(R.querySelector('.bd2-body.lead') || R, '::first-letter').color;
  out.push('first letter | ' + fl);
  return out;
}, root);

// the colours this pass darkens by Day, from 1110's to 1111's (the text's colour, and the border colours drawn in it)
const DAY_MAP = [['rgb(154, 122, 44)', 'rgb(122, 90, 20)'], ['rgb(138, 111, 68)', 'rgb(107, 84, 51)'], ['rgb(154, 122, 63)', 'rgb(115, 93, 54)'], ['rgb(58, 44, 14)', 'rgb(44, 33, 8)'], ['rgb(218, 166, 88)', 'rgb(122, 90, 20)']];
const mapDay = (row) => row.split(' | ').map((f, i) => (i === 1 || i === 4) ? DAY_MAP.reduce((t, [o, n]) => t.split(o).join(n), f) : f).join(' | ');
const STARS = /^[\u2605\u2606\s]+$/;

// how each line reads: the line's colour against the ground drawn under it (the card shot with its words hidden)
async function contrast(p, root) {
  const boxes = await p.evaluate((root) => {
    const R = document.querySelector(root); if (!R) return null;
    const out = [];
    for (const e of R.querySelectorAll('*')) {
      const own = [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ').replace(/\s+/g, ' ').trim();
      if (own.length < 1 || !/[\p{L}\p{N}★☆]/u.test(own)) continue;
      const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') continue;
      const r = e.getBoundingClientRect();
      let top = Math.max(r.top, 0), bot = Math.min(r.bottom, innerHeight), left = Math.max(r.left, 0), right = Math.min(r.right, innerWidth);
      let op = 1;
      for (let n = e; n && n !== document.body; n = n.parentElement) {
        const c = getComputedStyle(n); op *= +c.opacity;
        if (n !== e && /(hidden|auto|scroll|clip)/.test(c.overflow + ' ' + c.overflowY)) { const pr = n.getBoundingClientRect(); top = Math.max(top, pr.top); bot = Math.min(bot, pr.bottom); left = Math.max(left, pr.left); right = Math.min(right, pr.right); }
      }
      if (bot - top < 6 || right - left < 6 || op < 0.05) continue;
      const cx = (left + right) / 2, cy = (top + bot) / 2, h = document.elementFromPoint(cx, cy);
      if (!(h && (h === e || e.contains(h) || h.contains(e)))) continue;
      out.push({ x: left, y: top, w: right - left, h: bot - top, fg: cs.color, op, t: own.slice(0, 50) });
    }
    return out;
  }, root);
  if (!boxes) return { worst: 0, at: 'no ' + root, lines: [] };
  const tag = await p.addStyleTag({ content: root + ' *, ' + root + '{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important} ' + root + ' .bd2-body.lead::first-letter{color:transparent!important}' });
  await wait(150);
  const png = (await p.screenshot({ type: 'png' })).toString('base64');
  await tag.evaluate((n) => n.remove());
  return p.evaluate(async ([b64, boxes]) => {
    const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0);
    const k = img.width / innerWidth;
    const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    const L = (rgb) => 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]);
    const lines = boxes.map((bx) => {
      const d = g.getImageData(Math.round(bx.x * k), Math.round(bx.y * k), Math.max(1, Math.round(bx.w * k)), Math.max(1, Math.round(bx.h * k))).data;
      const px = []; for (let i = 0; i < d.length; i += 4) px.push([d[i], d[i + 1], d[i + 2]]);
      px.sort((a, b) => L(a) - L(b));
      const bg = px[Math.floor(px.length / 2)];
      const f0 = bx.fg.match(/[\d.]+/g).map(Number); const sc = /^color\(srgb/.test(bx.fg) ? 255 : 1;
      const fa = (f0.length > 3 ? f0[3] : 1) * bx.op;
      const fg = [0, 1, 2].map((i) => f0[i] * sc * fa + bg[i] * (1 - fa));
      const a = L(fg), b = L(bg);
      return { t: bx.t, ratio: (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05), fg: fg.map(Math.round), bg, lumBg: b };
    });
    let worst = 99, at = '';
    for (const l of lines) if (l.ratio < worst) { worst = l.ratio; at = l.t + ' | ' + l.fg + ' on ' + l.bg; }
    return { worst, at, lines };
  }, [png, boxes]);
}

// the card's page ground: its brightness, sampled where no word is (the words hidden)
const ground = async (p, root) => {
  const tag = await p.addStyleTag({ content: root + ' *, ' + root + '{color:transparent!important;-webkit-text-fill-color:transparent!important} ' + root + ' *{visibility:hidden!important}' });
  await wait(120);
  const r = await p.evaluate((root) => { const R = document.querySelector(root); const b = R.getBoundingClientRect(); return { x: Math.max(0, b.left), y: Math.max(0, b.top), w: Math.min(innerWidth, b.right) - Math.max(0, b.left), h: Math.min(innerHeight, b.bottom) - Math.max(0, b.top) }; }, root);
  const png = (await p.screenshot({ type: 'png', clip: { x: r.x + 4, y: r.y + 4, width: Math.max(8, r.w - 8), height: Math.max(8, r.h - 8) } })).toString('base64');
  await tag.evaluate((n) => n.remove());
  return p.evaluate(async (b64) => {
    const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, img.width, img.height).data;
    const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    let s = 0, n = 0; for (let i = 0; i < d.length; i += 16) { s += 0.2126 * lin(d[i]) + 0.7152 * lin(d[i + 1]) + 0.0722 * lin(d[i + 2]); n++; }
    return s / n;
  }, png);
};

const scrollOn = (p, root) => p.evaluate((root) => { const R = document.querySelector(root); let sc = R; while (sc && !(/(auto|scroll)/.test(getComputedStyle(sc).overflowY) && sc.scrollHeight > sc.clientHeight + 4)) sc = sc.parentElement; if (!sc || sc === document.body || sc === document.documentElement) return false; if (sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 2) return false; sc.style.scrollBehavior = 'auto'; sc.scrollTop += Math.round(sc.clientHeight * 0.75); return true; }, root);

(async () => {
  const b = await chromium.launch();
  const { p, errs } = await boot(b, file);
  check('the build is 1111', await p.evaluate(() => window.CD_BUILD && CD_BUILD.pass === '1111'));
  let q = null;
  if (prev) { q = await boot(b, prev); check('the build before is 1110', await q.p.evaluate(() => window.CD_BUILD && CD_BUILD.pass === '1110')); }
  const dayStars = [];
  for (const theme of ['day', 'night']) for (const lang of ['en', 'fr']) {
    const tag = (theme === 'day' ? 'Day' : 'Night') + ', ' + (lang === 'en' ? 'English' : 'French') + ': ';
    await setLook(p, theme, lang); if (q) await setLook(q.p, theme, lang);
    await wait(500);
    for (const id of Object.keys(CARDS)) {
      const C = CARDS[id], root = ROOT[id];
      await p.evaluate(C.open); await wait(900);
      const here = await p.evaluate((root) => !!document.querySelector(root), root);
      check(tag + C.name + ' opens', here);
      if (!here) { await closeAll(p); continue; }
      const lum = await ground(p, root);
      check(tag + C.name + ': its page is ' + (theme === 'night' ? 'dark (a warm umber page)' : 'the cream page it was') + ' (brightness ' + lum.toFixed(3) + ')', theme === 'night' ? lum < 0.04 : lum > 0.6);
      if (shots) await p.screenshot({ path: path.join(shots, 'n111_' + id + '_' + size.join('x') + '_' + theme + '_' + lang + '.jpg'), type: 'jpeg', quality: 80 });
      let r = await contrast(p, root); let all = r.lines.slice();
      for (let k = 0; k < 12; k++) { if (!(await scrollOn(p, root))) break; await wait(160); const rr = await contrast(p, root); all = all.concat(rr.lines); if (rr.worst < r.worst) { r.worst = rr.worst; r.at = rr.at; } }
      if (shots && id !== 'study') await p.screenshot({ path: path.join(shots, 'n111_' + id + '_end_' + size.join('x') + '_' + theme + '_' + lang + '.jpg'), type: 'jpeg', quality: 80 });
      if (theme === 'night') {
        const low = all.filter((l) => l.ratio < 4.5);
        check(tag + C.name + ': every line reads at 4.5 or more (' + all.length + ' lines measured, the faintest ' + r.worst.toFixed(2) + ')', all.length > 4 && low.length === 0, low.slice(0, 8).map((l) => [l.t, +l.ratio.toFixed(2), l.fg, l.bg]));
      } else {
        const words = all.filter((l) => !STARS.test(l.t));
        const faint = words.reduce((m, l) => Math.min(m, l.ratio), 99);
        const low = words.filter((l) => l.ratio < 4.5);
        check(tag + C.name + ': every word reads at 4.5 or more (' + words.length + ' lines measured, the faintest ' + faint.toFixed(2) + ')', words.length > 4 && low.length === 0, low.slice(0, 8).map((l) => [l.t, +l.ratio.toFixed(2), l.fg, l.bg]));
        all.filter((l) => STARS.test(l.t)).forEach((l) => dayStars.push(tag + C.name + ': ' + l.ratio.toFixed(2)));
      }
      if (id === 'arch') {
        const seal = await p.evaluate(() => { const s = document.querySelector('.bd2-seal svg [fill="#3a2f1c"]'); return s ? getComputedStyle(s).fill : null; });
        check(tag + 'the seal of the Hidden Architecture card is drawn in ' + (theme === 'night' ? 'gold' : 'its dark ink') + ' (' + seal + ')', seal === (theme === 'night' ? 'rgb(212, 171, 82)' : 'rgb(58, 47, 28)'));
      }
      if (q) {
        const a = await colours(p, root);
        await q.p.evaluate(C.open); await wait(900);
        const z = await colours(q.p, root);
        const odd = [], darker = [];
        for (let i = 0; i < Math.max(a.length, z.length); i++) {
          if (a[i] === z[i]) continue;
          if (theme === 'day' && a[i] && z[i] && a[i].startsWith('T ') && z[i].startsWith('T ') && mapDay(z[i]) === a[i]) darker.push(a[i].split(' | ').slice(0, 2).join(' '));
          else odd.push([z[i], a[i]]);
        }
        if (theme === 'day') check(tag + C.name + ': by Day only the small labels and sepia lines differ from 1110, each in its deeper colour (' + a.length + ' parts compared, ' + darker.length + ' darker: ' + [...new Set(darker.map((d) => d.split(' ')[1].split('.').slice(1).join('.') || d.split(' ')[1]))].join(', ').slice(0, 160) + ')', a.length === z.length && odd.length === 0 && darker.length > 0, odd.slice(0, 6));
        else check(tag + C.name + ': by Night every colour is the one it was in 1110 (' + a.length + ' parts compared)', a.length === z.length && odd.length === 0, odd.slice(0, 6));
        await closeAll(q.p);
      }
      await closeAll(p);
    }
  }
  // the look followed at once: the card open by Day, the look turned to Night and back, the card not drawn again
  await setLook(p, 'day', 'en'); await wait(300);
  await p.evaluate(CARDS.marathon.open); await wait(800);
  const read = () => p.evaluate(() => { const R = document.querySelector('.lib-detail-page'); R.dataset.t108 = R.dataset.t108 || 'same'; const cs = getComputedStyle(R); return { bg: cs.backgroundImage, title: getComputedStyle(R.querySelector('.bd2-title')).color, star: getComputedStyle(R.querySelector('button')).color, label: getComputedStyle(R.querySelector('.bd2-eyebrow')).color, same: R.dataset.t108 }; });
  const d0 = await read();
  await p.evaluate(() => { state.theme = 'night'; applyTheme(); }); await wait(250);
  const n1 = await read();
  await p.evaluate(() => { state.theme = 'day'; applyTheme(); }); await wait(250);
  const d2 = await read();
  check('the card follows the look at once: turned to Night while open, its page and words take the Night look', /rgb\(36, 30, 23\)/.test(n1.bg) && n1.title === 'rgb(241, 232, 214)' && n1.label === 'rgb(212, 171, 82)' && n1.same === 'same', n1);
  check('and turned back to Day, the Day look again, the card not drawn again', d2.bg === d0.bg && d2.title === d0.title && d2.star === d0.star && d2.label === 'rgb(122, 90, 20)' && d0.label === d2.label && /rgb\(246, 239, 223\)/.test(d2.bg) && d2.same === 'same', [d0, d2]);
  await closeAll(p);
  if (dayStars.length) console.log('note: by Day the empty rating stars (a drawing, unchanged in this pass) read at ' + [...new Set(dayStars)].join('; '));
  check('no error on the page', errs.length === 0, errs);
  await b.close();
  console.log('\n' + pass + ' passed, ' + fail + ' failed');
  process.exit(fail ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
