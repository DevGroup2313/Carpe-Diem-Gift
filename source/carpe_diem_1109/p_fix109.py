"""1109 · two corrections found while checking build 1108.

1. The Hidden Architecture card above the side keys. The Library's Hidden Architecture card is drawn inside the Library's
   own section, which sits in the page's scrolling layer (#cd-scroll, stacked at 1). The side keys (the reminders bell, the
   Quiet Screen dove, the thought, the theme, the horoscope and the sticky notes keys, and the dock's handle) stand above
   that layer, at 9150, so they were drawn over the card: on a phone, where the card spans the screen, they covered the end
   of its lines; on a computer they stood bright over its dimmed ground. A book card is drawn in the page's modal layer,
   above them. While the Hidden Architecture card is open and the Library is shown, the scrolling layer is now raised to
   9500, under the modal layer (9600) and the pinned notes (9700), so the card covers the side keys as a book card does;
   when the card is closed, or the Library left, the layer is at 1 again. The card itself, its place in the page and its
   look are unchanged, by Day and by Night.

2. In French the line "Studied alongside" joins "de" to the book's own article: "Étudié aux côtés des Misérables (édition
   anglaise) dans ce module", not "de Les Misérables"; "du Rouge et le Noir", not "de Le Rouge et le Noir"; and elides it
   before a vowel or a mute h: "d’Histoires" (Herodotus), not "de Histoires". "de La" and "de L’" stay, as French writes
   them. It is written in one helper (cdStudiedAlongside) for the two places that write it, the book card and the Library's
   open card. English is unchanged.

Every edit is made at one exact place found the number of times given, or the pass stops."""

HELPER = r'''// 1109: "Studied alongside" and the primary book's title, in the language; in French "de" joins the title's own article
// ("des Misérables", "du Rouge et le Noir") and is elided before a vowel or a mute h ("d’Histoires"); "de La", "de L’" stay
function cdStudiedAlongside(primaryTitle) {
  var fr = (typeof state !== "undefined" && state.lang === "fr");
  var t = (fr && typeof FR_BOOK_TITLES !== "undefined" && FR_BOOK_TITLES[primaryTitle]) ? FR_BOOK_TITLES[primaryTitle] : primaryTitle;
  var lead = tr("bd.studiedAlong", "Studied alongside ");
  if (fr && / de $/.test(lead)) {
    if (/^Les /.test(t)) { lead = lead.replace(/ de $/, " des "); t = t.slice(4); }
    else if (/^Le /.test(t)) { lead = lead.replace(/ de $/, " du "); t = t.slice(3); }
    else if (/^([AEIOUÀÂÄÉÈÊËÎÏÔÖÙÛÜŒÆ]|Histoires?\b)/.test(t)) { lead = lead.replace(/ de $/, " d\u2019"); }
  }
  return lead + t;
}
'''

ALONG = ('tr("bd.studiedAlong", "Studied alongside ") + ((typeof state!=="undefined" && state.lang==="fr" && typeof '
         'FR_BOOK_TITLES!=="undefined" && FR_BOOK_TITLES[book.primaryTitle]) ? FR_BOOK_TITLES[book.primaryTitle] : '
         'book.primaryTitle)')

JS_EDITS = [
    ("the helper, before the Library's open card", 1,
     'function buildBookCard(book) {',
     HELPER + 'function buildBookCard(book) {'),
    ("the Studied alongside line (the book card and the Library's open card)", 2,
     ALONG,
     'cdStudiedAlongside(book.primaryTitle)'),
    ("the Hidden Architecture card's mark on the page", 1,
     'function renderArchModalIfOpen(root, isCompleted) {\n  if (!booksUI.archOpen) return;',
     'function renderArchModalIfOpen(root, isCompleted) {\n'
     '  try { document.body.classList.toggle("cd-arch-open", !!booksUI.archOpen); } catch (e) {}\n'
     '  if (!booksUI.archOpen) return;'),
]

ARCH_CSS_AFTER = '.book-cover.lib-arch-shell { border-left: 3px solid rgba(0,0,0,0.25) !important; }'
ARCH_CSS = ('\n/* 1109: while the Hidden Architecture card is open in the Library, the scrolling layer that holds it stands above '
            'the side keys (9150), under the modal layer (9600) and the pinned notes (9700) */\n'
            'body.cd-page-books.cd-arch-open #cd-scroll { z-index: 9500 !important; }')


def apply(p, full):
    if "cdStudiedAlongside" in p.s or "cd-arch-open" in p.s:
        raise SystemExit("fix 1109: the corrections are in the page already")
    i = p.s.index(".lib-detail-page {")
    sa = p.s.rindex("<style", 0, i)
    sb = p.s.index("</style>", i)
    css = p.s[sa:sb]
    if css.count(ARCH_CSS_AFTER) != 1 or p.s.count(ARCH_CSS_AFTER) != 1:
        raise SystemExit("fix 1109: the Hidden Architecture card's rule not found once")
    css = css.replace(ARCH_CSS_AFTER, ARCH_CSS_AFTER + ARCH_CSS)
    p.s = p.s[:sa] + css + p.s[sb:]
    a = p.s.index('<script>\n"use strict";')
    b = p.s.index("</script>", a)
    m = p.s[a:b]
    for what, n, old, new in JS_EDITS:
        if m.count(old) != n or p.s.count(old) != n:
            raise SystemExit("fix 1109: %s not found %d times (%d in the main script, %d in the page)"
                             % (what, n, m.count(old), p.s.count(old)))
        m = m.replace(old, new)
    if m.count("cdStudiedAlongside(") != 3 or 'tr("bd.studiedAlong"' in m.replace(HELPER, ""):
        raise SystemExit("fix 1109: the Studied alongside line is not written by its helper alone")
    p.s = p.s[:a] + m + p.s[b:]
    print("    fix: the Hidden Architecture card stands above the side keys; in French \"aux côtés des Misérables\"")
