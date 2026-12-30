"""The five rooms brought up to standard (her request of 30 December 2026: Tabula's flash, then Tabula, Abacus, Imago, Scriba and
Fontes troubleshot). Each part is applied only where its anchor is found, so the same patch serves each app's own copy; each call
returns (page, notes). Scriba and Fontes passed every check (no flash, no Day panel by Night, every word at 3:1 or more) and are left as
they are. Night colours are the family's own: bars #1f2226, lettering #f2f5f8 and #e8ecf1, edges #343a41."""
import tabfix

STYLE_ID = "cd-rooms-std-1122"
NIGHT = "html.cd-dark %s,html.cd-sdark %s"


def _night(sel):
    return ",".join(NIGHT % (s, s) for s in sel.split(","))


def _day(sel):
    return ",".join("html:not(.cd-dark):not(.cd-sdark) %s" % s for s in sel.split(","))


def _add_style(html, css):
    if 'id="%s"' % STYLE_ID in html:
        return html, False
    # the page's own head ends at the FIRST </head>, before <body>; later ones sit inside export templates in scripts
    i, b = html.find("</head>"), html.find("<body")
    if i < 0 or (b >= 0 and i > b):
        raise SystemExit("no head of its own found; nothing changed")
    tag = '<style id="%s">%s</style>' % (STYLE_ID, css)
    return html[:i] + tag + html[i:], True


def tabula(html):
    notes = []
    html, n = tabfix.fix(html); notes.append("page height: " + n)
    # a room in its own window has no parent: the theme script must not read its own page as the host and turn Night off
    old = 'function sync(){try{var d=window.parent&&window.parent.document.body.getAttribute("data-theme")==="night";'
    if old in html:
        html = html.replace(old, 'function sync(){try{if(!window.parent||window.parent===window)return;var d=window.parent.document.body.getAttribute("data-theme")==="night";', 1)
        notes.append("own window keeps its theme")
    # the sheets and the grey follow a change of theme at once, however the theme arrives
    old = "  if(d.readyState!=='loading') hook(); else d.addEventListener('DOMContentLoaded',hook);"
    if old in html and "cd-real-theme-watch" not in html:
        html = html.replace(old, old + "\n  try{ if(!window.__cdRealThemeWatch){ window.__cdRealThemeWatch=1; /*cd-real-theme-watch*/ new MutationObserver(schedule).observe(d.documentElement,{attributes:true,attributeFilter:['class','data-theme']}); var _wb=function(){ if(d.body) new MutationObserver(schedule).observe(d.body,{attributes:true,attributeFilter:['data-theme']}); }; if(d.body) _wb(); else d.addEventListener('DOMContentLoaded',_wb); } }catch(e){}", 1)
        notes.append("sheets follow the theme at once")
    css = (_night(".statusbar") + "{background:#1f2226 !important;color:#e8ecf1 !important;border-top-color:#343a41 !important;box-shadow:none !important;}"
           + _night(".statusbar span,.statusbar b,.statusbar label") + "{color:#e8ecf1 !important;}"
           + _day(".page-prompt") + "{color:#5f6672 !important;}"
           + _night(".page-prompt") + "{color:#c3cad3 !important;}")
    html, ok = _add_style(html, css)
    if ok:
        notes.append("status bar by Night; prompt readable")
    return html, notes


FOLD_OLD = "fold.style.setProperty('color','#8b93a0','important')"
FOLD_NEW = "fold.style.setProperty('color','var(--cd-fold-ink,#8b93a0)','important')"
FOLD_CSS = ("html:not(.cd-dark):not(.cd-sdark){--cd-fold-ink:#5b6370;}"
            "html.cd-dark,html.cd-sdark{--cd-fold-ink:#b4bcc8;}")


def _fold(html, notes):
    """The Fold rows key wrote one grey for Day and Night (2.85:1 by Day); it now takes its colour from the theme, at once."""
    if html.count(FOLD_OLD) == 1:
        html = html.replace(FOLD_OLD, FOLD_NEW)
        notes.append("Fold rows key in a Day and a Night colour")
    return html


def abacus(html):
    notes = []
    html = _fold(html, notes)
    css = (_night(".pn b") + "{color:#a3dcb8 !important;}" + FOLD_CSS
           + _night(".sheet-tab") + "{background:#2a2f36 !important;color:#a3dcb8 !important;border-color:#343a41 !important;}")
    html, ok = _add_style(html, css)
    if ok:
        notes.append("formula examples readable by Night")
    return html, notes


def imago(html):
    notes = []
    html = _fold(html, notes)
    css = (FOLD_CSS + _night("#ribTabs,.ribbon") + "{background:#1f2226 !important;border-bottom-color:#343a41 !important;}"
           + _night(".pn") + "{color:#e8ecf1 !important;}"
           + "html.cd-dark body,html.cd-sdark body{color:#f2f5f8;}"
           + _night(".tb,.tb span,#btnUndo,#btnRedo") + "{color:#eef2f7 !important;}"
           + "html.cd-dark,html.cd-sdark{--line:#343a41;--line-soft:#2a3038;}"
           + _night("select,.sel,#imLineSp") + "{background:#2a2f36 !important;color:#f2f5f8 !important;border-color:#3a424d !important;}"
           + _day(".rib-grp-label,.rail-head") + "{color:#5f6672 !important;}"
           )
    html, ok = _add_style(html, css)
    if ok:
        notes.append("ribbon and tab row by Night; labels readable by Day")
    return html, notes


PATCH = {"tabula": tabula, "abacus": abacus, "imago": imago}
