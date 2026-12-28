"""1118 · Carpe Diem across a large display, and its seal across the page (28 December 2026).

The owner asked for the apps to be fixed on larger displays ("Phaistos and Ingenium especially as well as Carpe Diem"). Since 1114 the
page stood in the middle of a wide window, at most 1,400 pixels wide (cd-fit-1114-css): on her 34-inch curved screen, which the Mac's
window draws at 150 per cent, that left wide empty bands at each side. Shown the page reaching across the window beside its side bar,
as Ingenium's pages do, by Day and by Night, she answered of the seal behind Home: "The seal should fill the page, it looks too small in
the background. Please fix it". The seal was held to 1,180 pixels and to a little over the window's height (cdCenterHomeSeal).

Now, in a window wider than 1,440 pixels: the page is as wide as the window beside its side bar (200 pixels each side at least, as
1114 kept), and the seal behind Home spans the page, 94 per cent of its width, as it does in a narrower window. In a window up to
1,800 pixels wide (a 16-inch screen at 110 per cent among them) the page is as before; below 1,441 pixels nothing changes."""

CSS = """<style id="cd-wide-1118-css">
/* Carpe Diem across a large display (1118, 28 December 2026): the page as wide as the window beside its side bar (p_wide118.py). */
@media (min-width: 1441px){ html body{ --cdf-page: calc(100vw - 400px) !important; } }
</style>
"""
SEAL_OLD = ("var __sz=Math.max(360,Math.min(Math.round(r.width*0.94),window.innerWidth>1440?"
            "Math.min(1180,Math.round(window.innerHeight*1.12)):1180));")
SEAL_NEW = ("var __sz=Math.max(360,window.innerWidth>1440?Math.round(r.width*0.94):"
            "Math.min(Math.round(r.width*0.94),1180));")


def apply(p, full=True):
    if 'id="cd-wide-1118-css"' in p.s:
        raise SystemExit("%s: 1118's width is already in this page" % p.label)
    p.rep('<script id="cd-fit-1114">', CSS + '<script id="cd-fit-1114">')
    p.rep(SEAL_OLD, SEAL_NEW)
    print("    the page across a large display; the seal across the page")
