"""1114: Carpe Diem fits the screen it is on. fit.css sets the page in the middle of a wide window and widens it, with the side bar, the
keys and their panels beside it; fit.js asks the Mac's window to draw the whole page larger on a large screen (Auto, or a size
chosen in Display). Two edits in the page's own scripts go with them: the seal behind the Home page keeps to the window's height on
a wide screen, and Display puts its new row, Size on this screen, first under Layout."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _read(name):
    return open(os.path.join(HERE, name), encoding="utf-8").read()


def apply(p, full):
    css, js = _read("fit.css"), _read("fit.js")
    for t in (css, js):
        for bad in ("</style", "</script", "<!--"):
            if bad in t:
                raise SystemExit("fit: %r inside a block" % bad)
    # the seal behind Home: as wide as the page, but on a wide screen no taller than the window by more than it was on a laptop
    p.rep("Math.max(360,Math.min(Math.round(r.width*0.94),1180))",
          "Math.max(360,Math.min(Math.round(r.width*0.94),window.innerWidth>1440?Math.min(1180,Math.round(window.innerHeight*1.12)):1180))",
          where="core")
    # Display: the new row stands first under Layout
    p.rep("part('cd-dm-nav'); part('cd-dm-frame');", "part('cd-dm-size'); part('cd-dm-nav'); part('cd-dm-frame');")
    p.before_body_end('<style id="cd-fit-1114-css">\n' + css + '</style>\n<script id="cd-fit-1114">\n' + js + '</script>')
