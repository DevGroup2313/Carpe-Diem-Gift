"""1108 · the book cards' own Night look.

Until now a book card, opened from the Library's shelves or from a module's book key, kept its cream page by Night: the
Night rule for the card's page (.lib-detail-page) set the page's inks back to the Day ones on purpose, so that the card
stayed one bright cream sheet in its leather frame over the dark Library. The owner's word (24 December 2026): "I want the
book cards to have a Night mode look instead of having the same cream and bright card colour on Night mode against a dark
screen".

By Night the card's page is now a dark page by lamplight, in the Library's dark academia: a warm umber ground (#241e17 to
#1a1611) with a faint glow of gold at its head and a fine gilt line inside its edge; the words in warm ivory and parchment;
the eyebrow, the labels, the rule and its ornament in gold leaf; the epigraph in parchment with a gilt edge; the drop cap in
copper rose; the questions in a box of translucent gold; the stars in gold; the Mark as read key edged in gold; the Close
the book key in leather with a gilt edge. The leather frame of each card is kept as it is, by Day and by Night.

The same Night look is given to the other two cards drawn on the same page: the card of the Library's Hidden Architecture
(its seal, drawn in dark ink by Day, is drawn in gold by Night, where dark ink would vanish), and the reading card set at the
head of a Marathon book's study panel (.bd2-inset).

By Day nothing changes: every colour by Day is the one it was. The colours written into the card's code are now read
through CSS variables whose fallback is the Day colour, and the variables are given only by Night, so the card changes at
once when the look changes (by hand, by Auto, or at rest), with no need to close and open it again.

Every edit is made at one exact place found exactly once (in the main style sheet or in the page's main script), or the
pass stops."""

# the Night look of the card's page: its ground, its inks (the --cream-* tokens the card's code draws with) and the colours
# its code used to write by hand (--bd2-*, read with the Day colour as fallback)
NIGHT_PAGE = (
    '[data-theme="night"] .lib-detail-page { background: radial-gradient(130% 70% at 50% 0%, rgba(212,171,82,0.07), '
    'rgba(212,171,82,0) 62%), linear-gradient(180deg,#241e17,#1a1611); color: #e4dac8; box-shadow: inset 0 0 44px '
    'rgba(0,0,0,0.42), inset 0 0 0 1px rgba(212,171,82,0.14); --cream-card: #2a241d; --cream-card-hi: #322a21; '
    '--cream-card-lo: #211c16; --cream-ink-1: #efe6d4; --cream-ink-2: #dccfb6; --cream-ink-3: #bba887; --cream-ink-4: '
    '#b9a172; --cream-body: #e4dac8; --cream-line-rgb: 212,171,82; --bd2-star-on: #e2b453; --bd2-star-off: #9d8c69; '
    '--bd2-key-ink: #e6d8bb; --bd2-key-line: #9a7d46; --bd2-key-on: #6a4824; --bd2-key-on-ink: #f6ead2; --bd2-along: '
    '#ccb68c; --bd2-close: #6a4824; --bd2-close-ink: #f6ead2; --bd2-close-line: 1px solid rgba(212,171,82,0.55); '
    '--bd2-arch-q: #f1e8d6; --bd2-arch-envoi: #e0b46a; --bd2-arch-close: #57482a; --bd2-arch-close-ink: #f3e7cd; }')

OLD_NIGHT_PAGE = ('[data-theme="night"] .lib-detail-page { --cream-ink-1: #3a2a16; --cream-ink-2: #5a4222; --cream-ink-3: '
                  '#8a6f44; --cream-ink-4: #9a7a3f; --cream-body: #3a2e20; --cream-line-rgb: 120,90,40; }')

FULLBTN = ('.bd2-fullbtn{margin-top:12px;background:linear-gradient(180deg,#caa24a,#9a7a2c);color:#3a2c0e;border:0;'
           'border-radius:8px;padding:8px 16px;font-family:var(--cd-serif);font-size:13px;font-weight:700;cursor:pointer;}')

# the Night look of the card's parts (the same classes draw the study panel's reading card)
NIGHT_PARTS = "\n".join([
    '[data-theme="night"] .bd2-eyebrow{color:#d4ab52;}',
    '[data-theme="night"] .bd2-title{color:#f1e8d6;}',
    '[data-theme="night"] .bd2-byline{color:#bfae8c;}',
    '[data-theme="night"] .bd2-rule{color:#c9a24e;}',
    '[data-theme="night"] .bd2-rule::before,[data-theme="night"] .bd2-rule::after{border-top-color:#9a7d46;}',
    '[data-theme="night"] .bd2-epi{color:#dccfb6;border-left-color:#9a7d46;}',
    '[data-theme="night"] .bd2-epi .c{color:#b5a27e;}',
    '[data-theme="night"] .bd2-label{color:#d4ab52;}',
    '[data-theme="night"] .bd2-label::before{color:#c9a24e;}',
    '[data-theme="night"] .bd2-body{color:#e4dac8;}',
    '[data-theme="night"] .bd2-body.lead::first-letter{color:#e0896a;}',
    '[data-theme="night"] .bd2-terms dt{color:#efe6d4;}',
    '[data-theme="night"] .bd2-terms dd{color:#d3c6ae;}',
    '[data-theme="night"] .bd2-gq{border-color:rgba(212,171,82,0.28);background:linear-gradient(180deg,'
    'rgba(255,236,200,0.055),rgba(255,236,200,0.02));}',
    '[data-theme="night"] .bd2-gq-h{color:#d4ab52;}',
    '[data-theme="night"] .bd2-gq li{color:#dccfb6;}',
    '[data-theme="night"] .bd2-inset{background:radial-gradient(130% 80% at 50% 0%,rgba(212,171,82,0.06),'
    'rgba(212,171,82,0) 60%),linear-gradient(180deg,#2b241c,#201b15);border-color:rgba(212,171,82,0.38);'
    'border-left-color:#a4432f;color:#e4dac8;box-shadow:0 6px 20px rgba(0,0,0,0.5);}',
    '[data-theme="night"] .bd2-fullbtn{color:#241a06;}',
    '[data-theme="night"] .bd2-seal svg [fill="#3a2f1c"]{fill:#d4ab52;}',
    '[data-theme="night"] .bd2-seal svg [stroke="#3a2f1c"]{stroke:#d4ab52;}',
])

CSS_EDITS = [
    ("the Night rule of the card's page (it kept the Day inks)", OLD_NIGHT_PAGE, NIGHT_PAGE),
    ("the card's parts by Night, after its gold key", FULLBTN, FULLBTN + "\n" + NIGHT_PARTS),
]

JS_EDITS = [
    ("the card's stars",
     'color: n <= (t.rating || 0) ? "#b07d2a" : "#c5b48f" }',
     'color: n <= (t.rating || 0) ? "var(--bd2-star-on, #b07d2a)" : "var(--bd2-star-off, #c5b48f)" }'),
    ("the Mark as read key",
     'const done = el("button", { style: { background: t.completed ? "#5a3a1f" : "transparent", color: t.completed ? '
     '"#f3e7cd" : "#5a4a34", border: "1px solid #8a6a3f",',
     'const done = el("button", { style: { background: t.completed ? "var(--bd2-key-on, #5a3a1f)" : "transparent", '
     'color: t.completed ? "var(--bd2-key-on-ink, #f3e7cd)" : "var(--bd2-key-ink, #5a4a34)", border: "1px solid '
     'var(--bd2-key-line, #8a6a3f)",'),
    ("the Studied alongside line",
     'page.appendChild(el("div", { style: { fontSize: "12px", fontStyle: "italic", color: "#7a5a2f", lineHeight: "1.5", '
     'margin: "8px 0 0" }, text: tr("bd.studiedAlong"',
     'page.appendChild(el("div", { style: { fontSize: "12px", fontStyle: "italic", color: "var(--bd2-along, #7a5a2f)", '
     'lineHeight: "1.5", margin: "8px 0 0" }, text: tr("bd.studiedAlong"'),
    ("the Close the book key",
     'const cb = el("button", { style: { background: "#5a3a1f", color: "#f3e7cd", border: "none",',
     'const cb = el("button", { style: { background: "var(--bd2-close, #5a3a1f)", color: "var(--bd2-close-ink, #f3e7cd)", '
     'border: "var(--bd2-close-line, none)",'),
    ("the Hidden Architecture card's seal",
     'const sealWrap = el("div", { style: { display: "flex", justifyContent: "center", marginBottom: "10px" } });\n'
     '  sealWrap.innerHTML = carpeSealSVG(40, true, false);',
     'const sealWrap = el("div", { class: "bd2-seal", style: { display: "flex", justifyContent: "center", marginBottom: '
     '"10px" } });\n  sealWrap.innerHTML = carpeSealSVG(40, true, false);'),
    ("the Hidden Architecture card's question",
     'fontSize: "22px", fontStyle: "italic", color: "#2a2018", textAlign: "center", lineHeight: "1.4", marginBottom: '
     '"18px" }, text: ARCH_L().question }));',
     'fontSize: "22px", fontStyle: "italic", color: "var(--bd2-arch-q, #2a2018)", textAlign: "center", lineHeight: "1.4", '
     'marginBottom: "18px" }, text: ARCH_L().question }));'),
    ("the Hidden Architecture card's envoi",
     'color: "#8a5a1f", textAlign: "center", lineHeight: "1.5", margin: "20px 0 6px" }, text: ARCH_L().envoi }));',
     'color: "var(--bd2-arch-envoi, #8a5a1f)", textAlign: "center", lineHeight: "1.5", margin: "20px 0 6px" }, text: '
     'ARCH_L().envoi }));'),
    ("the Hidden Architecture card's Close key",
     'const closeBtn = el("button", { style: { background: "#3a2f1c", color: "#f3e7cd", border: "none",',
     'const closeBtn = el("button", { style: { background: "var(--bd2-arch-close, #3a2f1c)", color: '
     '"var(--bd2-arch-close-ink, #f3e7cd)", border: "var(--bd2-close-line, none)",'),
]


def apply(p, full):
    if "--bd2-star-on" in p.s or "bd2-seal" in p.s:
        raise SystemExit("night 1108: the book cards' Night look is in the page already")
    # the main style sheet: the one that holds the card's page rule
    i = p.s.index(".lib-detail-page {")
    sa = p.s.rindex("<style", 0, i)
    sb = p.s.index("</style>", i)
    css = p.s[sa:sb]
    for what, old, new in CSS_EDITS:
        if css.count(old) != 1 or p.s.count(old) != 1:
            raise SystemExit("night 1108: %s not found once (%d in the style sheet, %d in the page)"
                             % (what, css.count(old), p.s.count(old)))
        css = css.replace(old, new)
    p.s = p.s[:sa] + css + p.s[sb:]
    # the main script
    a = p.s.index('<script>\n"use strict";')
    b = p.s.index("</script>", a)
    m = p.s[a:b]
    for what, old, new in JS_EDITS:
        if m.count(old) != 1 or p.s.count(old) != 1:
            raise SystemExit("night 1108: %s not found once (%d in the main script, %d in the page)"
                             % (what, m.count(old), p.s.count(old)))
        m = m.replace(old, new)
    p.s = p.s[:a] + m + p.s[b:]
    # what must hold afterwards: one Night rule for the card's page, the Day inks no longer forced by Night, every colour
    # the code writes by hand read through a variable with its Day colour as fallback
    if p.s.count('[data-theme="night"] .lib-detail-page {') != 1 or OLD_NIGHT_PAGE in p.s:
        raise SystemExit("night 1108: the card's Night rule is not alone")
    if m.count("var(--bd2-") != 15:
        raise SystemExit("night 1108: %d colours read through variables, not 15" % m.count("var(--bd2-"))
    for fn, days in (("function openBookDetail(", ['"#b07d2a"', '"#c5b48f"', '"#7a5a2f"', '"#5a3a1f"', '"#5a4a34"']),
                     ("function renderArchModalIfOpen(", ['"#2a2018"', '"#8a5a1f"', '"#3a2f1c"'])):
        f0 = m.index(fn)
        body = m[f0:m.index("\n}\n", f0)]
        for day in days:
            if day in body:
                raise SystemExit("night 1108: a Day colour written by hand is left in %s: %s" % (fn, day))
    print("    night: the book cards' Night look (a dark page by lamplight, gold leaf and ivory; the Hidden Architecture "
          "card and the study panel's reading card too); Day unchanged")
