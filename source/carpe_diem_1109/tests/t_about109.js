// Pass 1109: pass 1107's About test, expecting build 1109 (the About panel is unchanged by passes 1108 and 1109).
// Pass 1107: the About panel is unchanged by this pass. The test of pass 1106 (tests/t_about106.js there), with the build
// it expects moved to 1107: the opening sentence reads with its two conditions (desktop alerts, the optional sign-in), in
// English and in French, and its earlier wording is gone; the rest of the panel is as build 1104 restored it (the five
// paragraphs as build 1059 had them, the headings, the quotation, the closing line); the build line names 1107; every
// paragraph and heading reads clearly by Day and by Night (its colour against the colour drawn behind it, read from a
// photograph of the panel); the panel scrolls to its last paragraph, the closing line in view below it, with no scroll
// bar showing; the close key shuts it; no page error.
// usage: node t_about109.js PAGE [--shots DIR] [--size WxH]   (1440x900 unless given; 390x844 is an iPhone's screen)
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
const file = process.argv[2];
const si = process.argv.indexOf('--shots'), shots = si > 0 ? process.argv[si + 1] : null;
const zi = process.argv.indexOf('--size'), size = zi > 0 ? process.argv[zi + 1].split('x').map(Number) : [1440, 900];   // --size 390x844: an iPhone's screen
if (shots) fs.mkdirSync(shots, { recursive: true });
let pass = 0, fail = 0;
function check(name, ok, info) { if (ok) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (info !== undefined ? '  ' + JSON.stringify(info).slice(0, 700) : '')); } }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// the opening words of each restored paragraph (build 1059), and of each shorter wording (builds 1060 to 1103)
const OLD = {
  en: ['Carpe Diem is a tranquil haven for philosophical exploration and literary immersion',
    'The seal that marks these pages was made to be remembered.',
    'Carpe Diem has no accounts and needs no connection; your work stays on this device. It has no AI, with one exception, named plainly: Scriba. Scriba can write out',
    'Every room is built on that line. Carpe Diem does not do your work for you',
    'Carpe Diem is designed and built by Yannie D. Forest, a researcher whose work moves between the social sciences and the humanities. The app grew out of a personal wish'],
  fr: ['Carpe Diem est un havre de tranquillité pour l\'exploration philosophique',
    'Le sceau qui marque ces pages a été conçu pour qu’on s’en souvienne.',
    'Il n’y a pas d’IA, à une exception près, nommée clairement : Scriba. Scriba peut transcrire',
    'Chaque salle repose sur cette phrase. Carpe Diem ne fait pas votre travail à votre place',
    'L\'application est née d\'un souhait personnel'],
};
const ENDS = {
  en: ['a well kept desk in a favourite corner of a library.', 'the imprint of a study of one’s own.', 'which you can switch off in Display.',
    'so that you learn by doing it yourself.', 'and to seize the day one page at a time.'],
  fr: ['un bureau bien tenu dans un coin préféré d\'une bibliothèque.', 'l’empreinte d’une étude à soi.', 'que vous pouvez désactiver dans Affichage.',
    'pour que vous appreniez en le faisant vous-même.', 'et cueillir le jour, une page à la fois.'],
};
const SHORT = {
  en: ['Carpe Diem is a quiet, offline study for deep reading', 'At its heart stands a fleur-de-lis', 'Carpe Diem needs no account and no connection',
    'Every room is built on that line: Carpe Diem never does your work', 'It grew from a wish for a study that respects attention'],
  fr: ['Carpe Diem est un cabinet d’étude discret', 'En son cœur, une fleur de lis, pour la moitié', 'Il n’a pas d’IA, à une exception près',
    'Chaque salle repose sur cette phrase : Carpe Diem ne fait jamais', 'né du souhait d’un espace d’étude'],
};
const KEEP = {
  en: ['About Carpe Diem', 'The seal', 'What runs on your device', 'How Carpe Diem teaches', 'Tell me and I forget. Teach me and I remember. Involve me and I learn.',
    'About the creator', 'Carpe Diem is the original work of Yannie D. Forest. © 2026. All rights reserved.'],
  fr: ['À propos de Carpe Diem', 'Le sceau', 'Ce qui fonctionne sur votre appareil', 'Comment Carpe Diem enseigne',
    'Dis-moi et j’oublie. Enseigne-moi et je me souviens. Implique-moi et j’apprends.', 'À propos de la créatrice',
    'Carpe Diem est l’œuvre originale de Yannie D. Forest. © 2026. Tous droits réservés.'],
};

const SENTENCE = {
  en: { now: 'There are no notifications unless you turn on desktop alerts, no accounts, and nothing to sign in to unless you choose to protect your copy with a password of your own; the app runs entirely on your own device and keeps your work with you.',
    was: 'There are no notifications, no accounts, and nothing to sign in to;' },
  fr: { now: 'Aucune notification, sauf si vous activez les alertes de bureau, aucun compte, et aucune connexion, sauf si vous choisissez de protéger votre exemplaire par un mot de passe bien à vous; l\'application fonctionne entièrement sur votre appareil et garde votre travail avec vous.',
    was: 'Aucune notification, aucun compte, aucune connexion;' },
};

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: size[0], height: size[1] }, hasTouch: size[0] < 600, isMobile: size[0] < 600 });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  await wait(4000);
  await p.evaluate(() => { try { cdCloseDoor(); } catch (e) {} const d = document.getElementById('demo-entry'); if (d) { const g = [...d.querySelectorAll('button')].find((x) => /Go to Home/.test(x.textContent)); if (g) g.click(); else d.remove(); } });
  await wait(1500);
  check('the build is 1109', await p.evaluate(() => window.CD_BUILD && CD_BUILD.pass === '1109'));

  for (const [theme, lang] of [['day', 'en'], ['night', 'en'], ['day', 'fr'], ['night', 'fr']]) {
    await p.evaluate(([t, l]) => { state.theme = t; state.lang = l; applyTheme(); saveState(); }, [theme, lang]);
    await wait(800);
    await p.click('#about-btn');   // a real click, as a person would: the page's timers run at their pace only when touched
    let build = '';
    for (let i = 0; i < 30 && !/1109/.test(build); i++) { await wait(500); build = await p.evaluate(() => { const t = document.querySelector('#modal-root .modal #cd-build-about'); return t ? t.textContent : ''; }); }
    const sc = await p.evaluateHandle(() => { const m = document.querySelector('#modal-root .modal'); return m && [...m.querySelectorAll('div')].find((n) => getComputedStyle(n).overflowY === 'auto'); });
    // the contrast of every heading and paragraph against the colour really drawn behind it: the panel is photographed with its
    // words made see-through, at four places down its scroll, and the ground under each line is read from the photograph
    let worst = 99, worstText = '';
    const steps = await p.evaluate((s) => s ? Math.max(1, Math.ceil(s.scrollHeight / s.clientHeight)) : 1, sc);
    for (let k = 0; k <= steps; k++) {
      const boxes = await p.evaluate(([s, k, n]) => {
        if (s) { s.style.scrollBehavior = 'auto'; s.scrollTop = Math.round((s.scrollHeight - s.clientHeight) * k / n); }
        const m = document.querySelector('#modal-root .modal'); const v = s ? s.getBoundingClientRect() : m.getBoundingClientRect(); const mr = m.getBoundingClientRect();
        const out = [];
        for (const e of m.querySelectorAll('p, div')) {
          if (e.childElementCount !== 0 || e.textContent.trim().length < 7) continue;
          const r = e.getBoundingClientRect(); const inScroll = s && s.contains(e); const lim = inScroll ? v : mr;
          const top = Math.max(r.top, lim.top), bot = Math.min(r.bottom, lim.bottom);
          if (bot - top < 8 || r.width < 8) continue;
          let op = 1; for (let n2 = e; n2 && n2 !== document.body; n2 = n2.parentElement) op *= +getComputedStyle(n2).opacity;
          out.push({ x: r.left, y: top, w: r.width, h: bot - top, fg: getComputedStyle(e).color, op, t: e.textContent.trim().slice(0, 50) });
        }
        return out;
      }, [sc, k, steps]);
      await p.addStyleTag({ content: '#modal-root .modal *{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}' }).then((h) => h.evaluate((n) => n.id = 'cd-t-hide'));
      await wait(150);
      const png = (await p.screenshot({ type: 'png' })).toString('base64');
      await p.evaluate(() => document.getElementById('cd-t-hide').remove());
      const res = await p.evaluate(async ([b64, boxes]) => {
        const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0);
        const sx = img.width / innerWidth;
        const lin = (x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); };
        const L = (r, gg, b) => 0.2126 * lin(r) + 0.7152 * lin(gg) + 0.0722 * lin(b);
        return boxes.map((bx) => {
          const d = g.getImageData(Math.round(bx.x * sx), Math.round(bx.y * sx), Math.max(1, Math.round(bx.w * sx)), Math.max(1, Math.round(bx.h * sx))).data;
          const px = []; for (let i = 0; i < d.length; i += 4 * 7) px.push([d[i], d[i + 1], d[i + 2]]);
          px.sort((a, b2) => L(...a) - L(...b2)); const bg = px[Math.floor(px.length / 2)];
          const f = bx.fg.match(/[\d.]+/g).map(Number); const fa = (f.length > 3 ? f[3] : 1) * bx.op;
          const fg = [0, 1, 2].map((i) => f[i] * fa + bg[i] * (1 - fa));
          const l1 = L(...fg), l2 = L(...bg); return { t: bx.t, ratio: (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05), fg: fg.map(Math.round), bg };
        });
      }, [png, boxes]);
      for (const r of res) if (r.ratio < worst) { worst = r.ratio; worstText = r.t + ' | ' + r.fg + ' on ' + r.bg; }
    }
    const r = await p.evaluate(async (s) => {
      const m = document.querySelector('#modal-root .modal'); if (!m) return null;
      if (s) { s.style.scrollBehavior = 'auto'; s.scrollTop = s.scrollHeight; }
      await new Promise((ok) => setTimeout(ok, 500));
      const end = [...m.querySelectorAll('p, div')].filter((n) => n.childElementCount === 0 && /seize the day one page at a time\.|cueillir le jour, une page à la fois\./.test(n.textContent))[0];
      const foot = [...m.querySelectorAll('p, div')].filter((n) => n.childElementCount === 0 && /original work|œuvre originale/.test(n.textContent))[0];
      const inBox = (e, box) => { if (!e) return false; const a = e.getBoundingClientRect(); return a.top >= box.top - 1 && a.bottom <= box.bottom + 1 && a.height > 0; };
      return { text: m.textContent.replace(/\s+/g, ' '), night: document.body.getAttribute('data-theme'),
        scroll: s ? { h: s.scrollHeight, c: s.clientHeight, bar: s.offsetWidth - s.clientWidth - (parseFloat(getComputedStyle(s).borderLeftWidth) || 0) - (parseFloat(getComputedStyle(s).borderRightWidth) || 0) } : null,
        endSeen: s ? inBox(end, s.getBoundingClientRect()) : false, footSeen: inBox(foot, m.getBoundingClientRect()) };
    }, sc);
    if (r) { r.worst = worst; r.worstText = worstText; r.build = build; }
    const tag = theme === 'day' ? 'Day' : 'Night'; const L = lang === 'en' ? 'English' : 'French';
    if (!r) { check(tag + ', ' + L + ': the About panel opens', false); continue; }
    const norm = (s) => s.replace(/\s+/g, ' ');
    const missing = OLD[lang].filter((x) => !r.text.includes(norm(x))).concat(ENDS[lang].filter((x) => !r.text.includes(norm(x))));
    check(tag + ', ' + L + ': the five paragraphs read as build 1059 had them, from their first words to their last', missing.length === 0, missing);
    const left = SHORT[lang].filter((x) => r.text.includes(norm(x)));
    check(tag + ', ' + L + ': none of the shorter wordings of builds 1060 to 1103 is left', left.length === 0, left);
    const gone = KEEP[lang].filter((x) => !r.text.includes(norm(x)));
    check(tag + ', ' + L + ': the title, headings, quotation and closing line are kept', gone.length === 0, gone);
    check(tag + ', ' + L + ': the build line names 1109', /1109/.test(r.build) && /528171109/.test(r.build), r.build);
    check(tag + ', ' + L + ': the opening sentence reads with its two conditions, as adjusted at the owner\'s word', r.text.includes(SENTENCE[lang].now), SENTENCE[lang].now.slice(0, 60));
    check(tag + ', ' + L + ': the sentence\'s earlier wording is gone', !r.text.includes(SENTENCE[lang].was), SENTENCE[lang].was);
    check(tag + ', ' + L + ': every heading, paragraph and the build line reads clearly against what is drawn behind it (contrast 4.5 or more)', r.worst >= 4.5, { worst: +r.worst.toFixed(2), at: r.worstText });
    check(tag + ', ' + L + ': the panel scrolls to the end of the creator\'s paragraph, with the closing line in view below it', r.scroll && r.scroll.h > r.scroll.c && r.endSeen && r.footSeen, r.scroll);
    check(tag + ', ' + L + ': no scroll bar shows beside the words', r.scroll && r.scroll.bar <= 0, r.scroll);
    check(tag + ', ' + L + ': the page is in its ' + tag + ' look', (theme === 'night') === (r.night === 'night'), r.night);
    if (shots) {
      await p.evaluate(() => { const m = document.querySelector('#modal-root .modal'); const sc = m && [...m.querySelectorAll('div')].find((n) => getComputedStyle(n).overflowY === 'auto'); if (sc) sc.scrollTop = 0; });
      await wait(300);
      await p.screenshot({ path: path.join(shots, 'about_' + size.join('x') + '_' + theme + '_' + lang + '.jpg'), type: 'jpeg', quality: 82 });
    }
    const closed = await p.evaluate(async () => { const m = document.querySelector('#modal-root .modal'); const x = [...m.querySelectorAll('button')].find((n) => n.textContent.trim() === '×'); x.click(); await new Promise((r) => setTimeout(r, 400)); return !document.querySelector('#modal-root .modal'); });
    check(tag + ', ' + L + ': the close key shuts the panel', closed);
  }
  check('no page error', errs.length === 0, errs);
  console.log('\n' + pass + ' passed, ' + fail + ' failed');
  await b.close();
  process.exit(fail ? 1 : 0);
})();
