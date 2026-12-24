"""1111 · the small gold labels on the book cards by Day, at the owner's word (24 December 2026): asked whether the small
gold labels on the book cards, which read at 3.1 to 3.6 to 1 by Day where 4.5 is the guide for words, should be made
darker, the owner answered "Darken the labels".

By Day, on the cards' cream page:
 * the line above each title (.bd2-eyebrow), the names of the card's parts such as Theme and About (.bd2-label) and the
   heading of the questions to carry (.bd2-gq-h) were #9a7a2c; they are now a deeper gold, #7a5a14;
 * the source under each epigraph (.bd2-epi .c) was #8a6f44; it is now a deeper sepia, #6b5433;
 * the cards' two faintest inks (--cream-ink-3 and --cream-ink-4 on .lib-detail-page), which draw their small sepia lines
   and the heading and numbers of the guiding questions, were #8a6f44 and #9a7a3f; they are now #6b5433 and #735d36, the
   fourth still the paler of the two;
 * the words of the key that opens the full reading entry (.bd2-fullbtn) were #3a2c0e on the gold key; they are now
   #2c2108;
 * the Hidden Architecture card's top line was drawn in the pale gold that the Library gives its headings on the dark
   shelf (rgb 218,166,88, by the Library's rules for lines spaced at 0.16em, 0.14em, or 0.1em in capitals), in both
   looks; inside the cards, on their cream page, such lines are now the deeper gold by Day, #7a5a14.
By Night every one of these is as it was: the Night rules already give the labels, the epigraph's source and the key their
own colours, the cards' Night inks are set by the cards' own Night rule, and the Library's pale gold for the card's top
line is restated for Night. The colours are given by the theme's rules, so the cards follow the look at once.

Each edit is made at one exact place, found once, or the pass stops."""

GOLD, SEPIA, INK4, KEY = '#7a5a14', '#6b5433', '#735d36', '#2c2108'
MARK = '/* 1111: the Hidden Architecture card\'s top line by Day'

TOP = '#section-books div[style*="letter-spacing: 0.1em"][style*="text-transform: uppercase"]'

EDITS = [
    ('.bd2-eyebrow{font-size:11px;letter-spacing:0.2em;text-transform:uppercase;color:#9a7a2c;font-weight:700;}',
     '.bd2-eyebrow{font-size:11px;letter-spacing:0.2em;text-transform:uppercase;color:' + GOLD + ';font-weight:700;}'),
    ('.bd2-epi .c{display:block;font-size:11px;font-style:normal;color:#8a6f44;margin-top:4px;letter-spacing:0.02em;}',
     '.bd2-epi .c{display:block;font-size:11px;font-style:normal;color:' + SEPIA + ';margin-top:4px;letter-spacing:0.02em;}'),
    ('.bd2-label{font-size:11px;font-weight:700;letter-spacing:0.15em;text-transform:uppercase;color:#9a7a2c;margin:17px 0 4px;'
     'display:flex;align-items:center;gap:7px;}',
     '.bd2-label{font-size:11px;font-weight:700;letter-spacing:0.15em;text-transform:uppercase;color:' + GOLD + ';margin:17px 0 '
     '4px;display:flex;align-items:center;gap:7px;}'),
    ('.bd2-gq-h{font-size:11px;font-weight:700;letter-spacing:0.15em;text-transform:uppercase;color:#9a7a2c;margin-bottom:7px;}',
     '.bd2-gq-h{font-size:11px;font-weight:700;letter-spacing:0.15em;text-transform:uppercase;color:' + GOLD + ';margin-bottom:'
     '7px;}'),
    ('.bd2-fullbtn{margin-top:12px;background:linear-gradient(180deg,#caa24a,#9a7a2c);color:#3a2c0e;border:0;border-radius:8px;'
     'padding:8px 16px;font-family:var(--cd-serif);font-size:13px;font-weight:700;cursor:pointer;}',
     '.bd2-fullbtn{margin-top:12px;background:linear-gradient(180deg,#caa24a,#9a7a2c);color:' + KEY + ';border:0;border-radius:'
     '8px;padding:8px 16px;font-family:var(--cd-serif);font-size:13px;font-weight:700;cursor:pointer;}'),
    ('.lib-detail-page { background: linear-gradient(180deg,#f6efdf,#efe6d0); color: #2a2018; border-radius: 6px; box-shadow: '
     'inset 0 0 40px rgba(120,90,40,0.12); --cream-card: #fbf6ea; --cream-card-hi: #fffdf6; --cream-card-lo: #f3e9d4; '
     '--cream-ink-1: #3a2a16; --cream-ink-2: #5a4222; --cream-ink-3: #8a6f44; --cream-ink-4: #9a7a3f; --cream-body: #3a2e20; '
     '--cream-line-rgb: 120,90,40; }',
     '.lib-detail-page { background: linear-gradient(180deg,#f6efdf,#efe6d0); color: #2a2018; border-radius: 6px; box-shadow: '
     'inset 0 0 40px rgba(120,90,40,0.12); --cream-card: #fbf6ea; --cream-card-hi: #fffdf6; --cream-card-lo: #f3e9d4; '
     '--cream-ink-1: #3a2a16; --cream-ink-2: #5a4222; --cream-ink-3: ' + SEPIA + '; --cream-ink-4: ' + INK4 + '; --cream-body: '
     '#3a2e20; --cream-line-rgb: 120,90,40; }'),
]

LIBRARY = TOP + '{\n  color:rgb(var(--cd-lib-ink-dim,218,166,88)) !important;\n}'
SPACED = ('#section-books [style*="letter-spacing: 0.16em"],\n#section-books [style*="letter-spacing: 0.14em"]{\n'
          '  color:rgb(var(--cd-lib-ink-dim)) !important;\n}')
IN_CARD = lambda sel: sel.replace('#section-books ', '#section-books .lib-detail-page ')
SEL16 = IN_CARD('#section-books [style*="letter-spacing: 0.16em"]')
SEL14 = IN_CARD('#section-books [style*="letter-spacing: 0.14em"]')
ADDED = (MARK + ' and the cards\' other lines that the Library colours as its headings are the deeper gold of the '
         'cards\' labels; by Night the Library\'s pale gold, as it was */\n'
         + SEL16 + ',\n' + SEL14 + ',\n' + IN_CARD(TOP) + '{\n  color:' + GOLD + ' !important;\n}\n'
         + 'body[data-theme="night"] ' + SEL16 + ',\nbody[data-theme="night"] ' + SEL14
         + '{\n  color:rgb(var(--cd-lib-ink-dim)) !important;\n}\n'
         + 'body[data-theme="night"] ' + IN_CARD(TOP) + '{\n  color:rgb(var(--cd-lib-ink-dim,218,166,88)) !important;\n}')


def apply(p, full):
    if MARK in p.s:
        raise SystemExit("labels 1111: the pass is in the page already")
    for old, new in EDITS:
        if p.s.count(old) != 1:
            raise SystemExit("labels 1111: a card rule not found once (%d): %s" % (p.s.count(old), old[:60]))
        p.s = p.s.replace(old, new)
    if p.s.count(LIBRARY) != 1 or p.s.count(SPACED) != 1:
        raise SystemExit("labels 1111: the Library's rules for its headings not found once (%d, %d)" % (p.s.count(LIBRARY), p.s.count(SPACED)))
    p.s = p.s.replace(LIBRARY, LIBRARY + '\n' + ADDED)
    for old, new in EDITS:
        if old in p.s or p.s.count(new) != 1:
            raise SystemExit("labels 1111: a card rule is not as written: " + new[:60])
    if (p.s.count(ADDED) != 1 or p.s.count(LIBRARY) != 1 or p.s.count(SPACED) != 1 or p.s.count(LIBRARY + '\n' + ADDED) != 1
            or p.s.count(MARK) != 1):
        raise SystemExit("labels 1111: the card's top line rules are not as written")
    for name in ('.bd2-eyebrow{', '.bd2-label{', '.bd2-gq-h{', '.bd2-epi .c{', '.bd2-fullbtn{'):
        if p.s.count('[data-theme="night"] ' + name) != 1:
            raise SystemExit("labels 1111: the Night rule for %s is not there once" % name)
    print("    labels: the book cards' small gold labels and sepia lines deeper by Day; by Night as they were")
